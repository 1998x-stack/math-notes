"""Pi process adapter. No repo mount, no shell/tool execution by the model."""
import json, os, re, shutil, subprocess, tempfile, uuid
from pathlib import Path
from .core import HERE, SKILL, STATE, ROOT, Blocked, Retryable

CONTAINER_SKILL="/task/.pi/skills/math-note-design"
FLAGS=["--no-session","--no-extensions","--no-mcp","--no-skills","--no-context-files","--no-prompt-templates","--no-tools"]

def parse_events(raw):
    """Use the last completed assistant message, never thinking/tool text."""
    final=None
    for line in raw.split("\n"):
        if not line.strip(): continue
        try: event=json.loads(line)
        except json.JSONDecodeError: continue
        if event.get("type")=="message_end":
            m=event.get("message",{})
            if m.get("role")=="assistant": final=m
        if event.get("type")=="agent_end":
            messages=event.get("messages",[])
            for m in reversed(messages):
                if m.get("role")=="assistant":
                    final=m; break
    if not final: raise Retryable("no completed Pi assistant message")
    if final.get("stopReason") in ("error","aborted","length","toolUse"):
        raise Retryable("Pi stopReason="+str(final["stopReason"]))
    s="".join(b.get("text","") for b in final.get("content",[]) if b.get("type")=="text").strip()
    match=re.fullmatch(r"\x60{3}(?:json)?\s*(.*?)\s*\x60{3}",s,re.S|re.I)
    if match: s=match.group(1)
    try: out=json.loads(s)
    except (ValueError,TypeError) as e: raise Retryable("Pi did not return a single JSON object") from e
    if not isinstance(out,dict): raise Retryable("Pi result must be object")
    return out, final.get("usage",{})

class Pi:
    def __init__(self,c,models):
        self.c=c
        self.models=Path(models).expanduser().resolve()
        if not self.models.is_file(): raise Blocked("provide a minimal Pi models.json with iagent/standard")
        self.validate_models()

    def validate_models(self):
        from .core import read
        providers=read(self.models).get("providers",{})
        provider=providers.get("iagent",{})
        model=next((m for m in provider.get("models",[]) if isinstance(m,dict) and m.get("id")=="standard"),None)
        if model is None: raise Blocked("models.json must declare providers.iagent.models[].id=standard")
        if model.get("reasoning") is not True: raise Blocked("iagent/standard must declare reasoning:true; verify provider support")
        if self.c["visual"]=="agent" and "image" not in model.get("input",[]):
            raise Blocked("visual agent mode requires model input image; configure visual:manual otherwise")
        # Reject credential literals and shell substitution. Pass only nominated env names.
        key=provider.get("apiKey")
        if key and (not isinstance(key,str) or key not in self.c["credential_env"]):
            raise Blocked("use a named API-key environment variable in models.json, not literal credentials or shell commands")
        # Do not send other providers or configuration into a task.
        self.model_config={"providers":{"iagent":provider}}

    def docker(self, temp, name, network=None):
        c=self.c
        cmd=["docker","run","--rm","--name",name,"--init","--read-only","--cap-drop","ALL",
             "--security-opt","no-new-privileges","--pids-limit","128","--memory","2g",
             "--network",network or c["network"],"--tmpfs","/tmp:rw,nosuid,nodev,size=256m",
             "--tmpfs","/agent:rw,nosuid,nodev,size=32m",
             "--mount",f"type=bind,src={temp},dst=/task/input,readonly",
             "--mount",f"type=bind,src={SKILL},dst={CONTAINER_SKILL},readonly",
             "-e","HOME=/tmp","-e","PI_CODING_AGENT_DIR=/agent","-e","PI_OFFLINE=1","-w","/task"]
        for var in c["credential_env"]:
            if var in os.environ: cmd += ["-e",var]
        return cmd+[c["image"]]

    def call(self, role, payload, logdir, images=()):
        from .core import atomic_json
        logdir.mkdir(parents=True,exist_ok=True)
        name="mathnotes-"+uuid.uuid4().hex
        with tempfile.TemporaryDirectory(prefix="pi-",dir=logdir) as d:
            t=Path(d)
            atomic_json(t/"models.json",self.model_config)
            atomic_json(t/"packet.json",payload)
            # Always include actual Skill text AND explicitly register the exact same Skill.
            # No read tool: all required references and schema are supplied as text.
            sections=[(ROOT/"AGENTS.md").read_text(encoding="utf-8"),
                      (SKILL/"SKILL.md").read_text(encoding="utf-8")]
            for p in sorted((SKILL/"references").glob("*.md")):
                sections.append("## "+p.name+"\n"+p.read_text(encoding="utf-8"))
            for n in ("content.schema.json","profiles.json"):
                sections.append(n+"\n"+(SKILL/"assets"/n).read_text(encoding="utf-8"))
            sections.append((HERE/"prompts"/(role+".md")).read_text(encoding="utf-8"))
            (t/"instructions.md").write_text("\n\n".join(sections),encoding="utf-8")
            args=["@/task/input/instructions.md","@/task/input/packet.json"]
            for n,p in enumerate(images):
                target=t/f"image-{n+1:03d}.png"
                shutil.copyfile(p,target); args.append("@/task/input/"+target.name)
            # Fixed shell command copies only the sanitized model registry into ephemeral config.
            # The model never receives a shell tool or a host filesystem mount.
            command=self.docker(t,name)+["sh","-c",
                'cp /task/input/models.json /agent/models.json; exec pi "$@"',
                "pi", "--model",self.c["model"],"--thinking",self.c["thinking"],
                "--mode","json","-p",*FLAGS,"--skill",CONTAINER_SKILL+"/SKILL.md",
                *args,"Follow the supplied role instructions. Return exactly one JSON object."]
            try:
                p=subprocess.run(command,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=self.c["timeout"])
            except subprocess.TimeoutExpired as e:
                raise Retryable("Pi timeout") from e
            finally:
                subprocess.run(["docker","rm","-f",name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=20,check=False)
            ident=role+"-"+uuid.uuid4().hex[:10]
            (logdir/(ident+".jsonl")).write_text(p.stdout,encoding="utf-8")
            # Do not persist raw stderr, which may contain provider credentials.
            if p.returncode: raise Retryable("Pi process failed (exit "+str(p.returncode)+"); inspect local provider/CLI setup")
            result, usage=parse_events(p.stdout)
            atomic_json(logdir/(ident+".usage.json"),usage)
            return result

    def doctor(self):
        with tempfile.TemporaryDirectory() as d:
            from .core import atomic_json
            t=Path(d); atomic_json(t/"models.json",self.model_config)
            n="mathnotes-doctor-"+uuid.uuid4().hex
            cmd=self.docker(t,n,"none")+["sh","-c",
                'cp /task/input/models.json /agent/models.json; pi --version && pi --help && pi --list-models iagent']
            try:
                p=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
            finally:
                subprocess.run(["docker","rm","-f",n],capture_output=True,timeout=20,check=False)
            if p.returncode or not all(x in p.stdout for x in ("--skill","--no-tools","--no-mcp","--thinking","--mode","standard")):
                raise Blocked("Pi doctor failed: image/CLI/model registry incompatible")
            if not all(v in os.environ for v in self.c["credential_env"]):
                raise Blocked("missing configured API-key environment variable")

"""Pi process adapter. No repo mount, no shell/tool execution by the model."""
import json, os, re, shutil, subprocess, tempfile, uuid, time, hashlib
from datetime import datetime, timezone
from pathlib import Path
from .core import HERE, SKILL, STATE, ROOT, Blocked, Retryable, UnsafeRuntime, digest

CONTAINER_SKILL="/task/.pi/skills/math-note-design"
FLAGS=["--no-session","--no-extensions","--no-skills","--no-context-files","--no-prompt-templates","--no-tools"]
LABEL="mathnotes.runner="+hashlib.sha256(str(ROOT).encode()).hexdigest()[:24]
MAX_EVENTS=64*1024*1024

def parse_events(raw, expected_model=None):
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
    if expected_model:
        provider,model=expected_model.split("/",1)
        if final.get("provider")!=provider or final.get("model")!=model: raise Retryable("Pi response model identity mismatch or absent")
    if any(b.get("type") in ("toolCall","tool_use") for b in final.get("content",[])): raise Retryable("unexpected tool call")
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
        self.flags=list(FLAGS)
        self.image=self.c["image"]
        self.identity=None
        self.journal=None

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
        self.model_config={"providers":{"iagent":{**provider,"models":[model]}}}

    def docker(self, temp, name, network=None):
        c=self.c
        if c["network"]=="host" or c["network"].startswith("container:"): raise Blocked("host/container network prohibited")
        if any("," in str(x) for x in (temp,SKILL)): raise Blocked("Docker mount path cannot contain comma")
        cmd=["docker","run","--rm","--name",name,"--label",LABEL,"--init","--read-only","--cap-drop","ALL",
             "--security-opt","no-new-privileges","--pids-limit","128","--memory","2g",
             "--network",network or c["network"],"--tmpfs","/tmp:rw,nosuid,nodev,size=256m",
             "--tmpfs","/agent:rw,nosuid,nodev,size=32m",
             "--mount",f"type=bind,src={temp},dst=/task/input,readonly",
             "--mount",f"type=bind,src={SKILL},dst={CONTAINER_SKILL},readonly",
             "-e","HOME=/tmp","-e","PI_CODING_AGENT_DIR=/agent","-e","PI_OFFLINE=1","-w","/task"]
        for var in c["credential_env"]:
            if var in os.environ: cmd += ["-e",var]
        return cmd+[self.image]

    def call(self, role, payload, logdir, images=()):
        """One durable Git receipt for each finished Pi invocation (including failures)."""
        if self.journal is None: raise UnsafeRuntime("Git journal required before Pi invocation")
        self.journal.before_call()
        task=payload["task"]; call_id=uuid.uuid4().hex
        event={"schema_version":1,"topic_id":task["topic_id"],"fingerprint":task["fingerprint"],
               "call_id":call_id,"role":role,"model":self.c["model"],"thinking":self.c["thinking"],
               "input_sha256":digest(payload),"image_sha256":[hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in images]}
        if role=="review_visual": event.update(edition=payload["edition"],page=payload["page"])
        if role=="generate": event["repair_round"]=payload.get("repair_round",0)
        try:
            result=self._call(role,payload,logdir,images)
        except Exception as e:
            event.update(outcome="error",error_type=type(e).__name__,completed_at=datetime.now(timezone.utc).isoformat())
            self.journal.record(event)
            raise
        event.update(outcome="completed",output_sha256=digest(result),completed_at=datetime.now(timezone.utc).isoformat())
        # Only schema-validated deck content or validated structured review data is tracked.
        # No raw JSONL, model reasoning, prompts, credentials or provider stderr.
        try:
            if role=="generate":
                from .bundle import validate_bundle
                validate_bundle(result,task)
            else:
                from .workflow import check_review
                count=len(payload["bundle"]["zh-CN"]["cards"]) if role=="review_math" else 30
                check_review(result,count)
                allowed={"verdict","issues","evidence","checked_languages","checked_pages","edition","seen_pages","cross_edition_consistency"}
                result_for_commit={k:v for k,v in result.items() if k in allowed}
            if len(json.dumps(result,ensure_ascii=False).encode())<=512*1024:
                event["result"]=result if role=="generate" else result_for_commit
        except Exception:
            event["result_status"]="not_schema_validated_or_blocked"
        self.journal.record(event)
        return result

    def _call(self, role, payload, logdir, images=()):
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
                "--mode","json","-p",*self.flags,"--skill",CONTAINER_SKILL+"/SKILL.md",
                *args,"Follow the supplied role instructions. Return exactly one JSON object."]
            ident=role+"-"+uuid.uuid4().hex[:10]
            logfile=logdir/(ident+".jsonl")
            # Stream events directly to disk; enforce wall clock and output cap.
            # Raw stderr is not saved because a provider can print credentials.
            process=None
            try:
                with logfile.open("wb") as stream:
                    process=subprocess.Popen(command,stdout=stream,stderr=subprocess.DEVNULL,stdin=subprocess.DEVNULL)
                    deadline=time.monotonic()+self.c["timeout"]
                    while process.poll() is None:
                        if time.monotonic()>=deadline: raise Retryable("Pi timeout")
                        if logfile.stat().st_size>MAX_EVENTS: raise Retryable("Pi event output exceeded cap")
                        time.sleep(.25)
                    if process.returncode: raise Retryable("Pi process failed (exit "+str(process.returncode)+"); inspect local provider/CLI setup")
                if logfile.stat().st_size>MAX_EVENTS: raise Retryable("Pi event output exceeded cap")
            finally:
                if process is not None and process.poll() is None:
                    process.kill(); process.wait(timeout=10)
                self.remove_container(name)
            result,usage=parse_events(logfile.read_text(encoding="utf-8",errors="replace"),self.c["model"])
            atomic_json(logdir/(ident+".usage.json"),usage)
            return result

    def remove_container(self,name):
        # --rm may already have removed the container; inspect any failed removal.
        try:
            r=subprocess.run(["docker","rm","-f",name],capture_output=True,text=True,timeout=20)
        except (OSError,subprocess.TimeoutExpired) as e: raise UnsafeRuntime("Docker removal unavailable") from e
        if r.returncode and "No such container" not in r.stderr and "No such object" not in r.stderr:
            raise UnsafeRuntime("could not confirm container removal; stop controller and inspect Docker")

    def cleanup_orphans(self):
        # Only controller for this checkout may invoke cleanup, under its flock.
        p=subprocess.run(["docker","ps","-aq","--filter","label="+LABEL],capture_output=True,text=True,timeout=20,check=True)
        for name in p.stdout.split():
            if not re.fullmatch(r"[0-9a-f]{12,64}",name): raise Blocked("unexpected Docker container ID")
            self.remove_container(name)

    def doctor(self):
        image=subprocess.run(["docker","image","inspect","--format","{{.Id}}",self.c["image"]],capture_output=True,text=True,timeout=30)
        if image.returncode or not re.fullmatch(r"sha256:[0-9a-f]{64}",image.stdout.strip()): raise Blocked("Docker image missing; build it first")
        self.image=image.stdout.strip()
        if not all(os.environ.get(v) for v in self.c["credential_env"]):
            raise Blocked("missing configured API-key environment variable")
        with tempfile.TemporaryDirectory() as d:
            from .core import atomic_json
            t=Path(d); atomic_json(t/"models.json",self.model_config)
            n="mathnotes-doctor-"+uuid.uuid4().hex
            cmd=self.docker(t,n,"none")+["sh","-c",
                'cp /task/input/models.json /agent/models.json; pi --version && pi --help && pi --list-models iagent']
            try:
                p=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
            finally:
                self.remove_container(n)
            required=FLAGS+["--skill","--thinking","--mode","--model","--list-models"]
            missing=[f for f in required if f not in p.stdout]
            if p.returncode or missing or not re.search(r"\biagent\b[^\n]*\bstandard\b",p.stdout):
                raise Blocked("Pi doctor failed: image/CLI/model registry incompatible; missing flags="+str(missing))
            # Older Pi releases have no MCP subsystem; with a clean agent dir,
            # no extensions and no tools, absence of --no-mcp is safe.
            if "--no-mcp" in p.stdout: self.flags.append("--no-mcp")
            self.identity={"image":self.image,"pi_version":p.stdout.splitlines()[0],"registry_digest":digest(self.model_config)}
            print("Pi CLI:",self.identity["pi_version"],flush=True)

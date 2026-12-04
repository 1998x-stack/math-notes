"""Pi process adapter. No repo mount, no shell/tool execution by the model."""
from __future__ import annotations
import hashlib, json, os, re, shutil, subprocess, tempfile, time, uuid
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from .core import (HERE, SKILL, STATE, ROOT, AuthFailure, Blocked, ContentFailure,
                   InfraFailure, LengthFailure, UnsafeRuntime, digest, parse_model,
                   safe_usage, check_stop)
from . import usage

CONTAINER_SKILL="/task/.pi/skills/math-note-design"
FLAGS=["--no-session","--no-extensions","--no-skills","--no-context-files","--no-prompt-templates","--no-tools"]
LABEL="mathnotes.runner="+hashlib.sha256(str(ROOT).encode()).hexdigest()[:24]
MAX_EVENTS=64*1024*1024
AUTH_RE=re.compile(r"(?i)(\b401\b|\b403\b|unauthori[sz]ed|forbidden|invalid api key|authentication failed|permission denied|insufficient permissions)")

def credential_name(value,approved):
    """Accept only bare NAME, $NAME or ${NAME} for an approved environment variable."""
    if not isinstance(value,str) or not value.strip():
        raise Blocked("models.json apiKey must be an approved environment-variable reference")
    m=(re.fullmatch(r"\$\{([A-Z_][A-Z0-9_]*)\}",value)
       or re.fullmatch(r"\$([A-Z_][A-Z0-9_]*)",value)
       or re.fullmatch(r"([A-Z_][A-Z0-9_]*)",value))
    if not m:
        raise Blocked("models.json apiKey must be NAME, $NAME or ${NAME}; literals and shell commands are forbidden")
    name=next(x for x in m.groups() if x)
    if name not in approved:
        raise Blocked("models.json apiKey variable is not listed in credential_env")
    return name

def redact(text,secrets=()):
    s=str(text or "")
    for secret in secrets:
        if secret: s=s.replace(str(secret),"<redacted>")
    s=re.sub(r"(?i)(api[_-]?key|authorization|bearer|token)\s*[:=]\s*\S+",r"\1=<redacted>",s)
    s=re.sub(r"\b(?:sk|pk)-[A-Za-z0-9_-]{8,}\b","<redacted>",s)
    return s[-1200:]

def _error_texts(event):
    if not isinstance(event,dict): return
    for key in ("error","errorMessage"):
        value=event.get(key)
        if isinstance(value,str): yield value
        elif isinstance(value,dict): yield json.dumps(value,ensure_ascii=False)
    msg=event.get("message")
    if isinstance(msg,dict):
        for key in ("error","errorMessage"):
            value=msg.get(key)
            if isinstance(value,str): yield value
    if event.get("type") in ("error","agent_error"):
        yield json.dumps(event,ensure_ascii=False)

def detect_auth(raw):
    """Only inspect error-bearing event fields; never return provider text."""
    for line in raw.split("\n"):
        if not line.strip(): continue
        try: event=json.loads(line)
        except json.JSONDecodeError: continue
        for text in _error_texts(event):
            if AUTH_RE.search(text): return True
    return False

def detect_stderr_auth(stderr):
    """Plain stderr is an error-only channel, so HTTP 401/403 text is safe to classify."""
    return bool(AUTH_RE.search(str(stderr or "")))

def classify_process_failure(raw,stderr,returncode):
    """Raise a safe, category-only error; never echo provider stderr or secrets."""
    if detect_auth(raw) or detect_stderr_auth(stderr):
        raise AuthFailure("Pi authentication/permission failure (401/403); check provider credential configuration")
    raise InfraFailure("Pi process failed (exit "+str(returncode)+"); inspect local provider/CLI setup")

def parse_events(raw, expected_model=None):
    """Use the last completed assistant message, never thinking/tool text."""
    if detect_auth(raw):
        raise AuthFailure("Pi authentication/permission failure (401/403); check provider credential configuration")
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
    if not final: raise InfraFailure("no completed Pi assistant message")
    if expected_model:
        provider,model=expected_model.split("/",1)
        if final.get("provider")!=provider or final.get("model")!=model:
            raise UnsafeRuntime("Pi response model identity mismatch or absent")
    if any(b.get("type") in ("toolCall","tool_use") for b in final.get("content",[])):
        raise ContentFailure("unexpected tool call; model tools are disabled")
    reason=final.get("stopReason")
    if reason=="length":
        raise LengthFailure("Pi output reached max_output_tokens; shorten cards/text or repair within the remaining budget",
                            final.get("usage",{}))
    if reason in ("error","aborted"):
        raise InfraFailure("Pi stopReason="+str(reason))
    if reason=="toolUse":
        raise ContentFailure("Pi stopReason=toolUse; tools are disabled")
    s="".join(b.get("text","") for b in final.get("content",[]) if b.get("type")=="text").strip()
    match=re.fullmatch(r"\x60{3}(?:json)?\s*(.*?)\s*\x60{3}",s,re.S|re.I)
    if match: s=match.group(1)
    try: out=json.loads(s)
    except (ValueError,TypeError) as e: raise ContentFailure("Pi did not return a single JSON object") from e
    if not isinstance(out,dict): raise ContentFailure("Pi result must be object")
    return out, safe_usage(final.get("usage",{}))

class Pi:
    def __init__(self,c,models):
        self.c=c
        try:
            self.provider,self.model_id=parse_model(c["model"])
        except ValueError as e:
            raise Blocked(str(e)) from e
        self.models=Path(models).expanduser().resolve()
        if not self.models.is_file(): raise Blocked("provide a minimal Pi models.json declaring "+c["model"])
        self.validate_models()
        self.flags=list(FLAGS)
        self.image=self.c["image"]
        self.identity=None
        self.journal=None
        self.stop_event=None

    def validate_models(self):
        from .core import read
        providers=read(self.models).get("providers",{})
        provider=providers.get(self.provider)
        if not isinstance(provider,dict): raise Blocked("models.json has no configured provider "+self.provider)
        matches=[m for m in provider.get("models",[]) if isinstance(m,dict) and m.get("id")==self.model_id]
        if len(matches)!=1: raise Blocked("models.json must declare exactly one configured model "+self.c["model"])
        model=matches[0]
        if model.get("reasoning") is not True:
            raise Blocked("configured model must declare reasoning:true; verify provider support")
        inputs=model.get("input",[])
        if not isinstance(inputs,list): raise Blocked("configured model input must be a list")
        if self.c["visual"]=="agent" and "image" not in inputs:
            raise Blocked("visual agent mode requires model input image; configure visual:skip or visual:manual otherwise")
        # Reject credential literals and shell substitution. Pass only nominated env names.
        key=provider.get("apiKey")
        if not key: raise Blocked("models.json provider apiKey must reference an approved environment variable")
        name=credential_name(key,self.c["credential_env"])
        provider=deepcopy(provider)
        provider["apiKey"]="${"+name+"}"
        model=deepcopy(model)
        max_out=self.c["max_output_tokens"]
        context=model.get("contextWindow")
        if type(context) is int and max_out>context:
            raise Blocked("max_output_tokens exceeds declared contextWindow")
        model["maxTokens"]=max_out
        # Do not send other providers or configuration into a task.
        self.model_config={"providers":{self.provider:{**provider,"models":[model]}}}
        self.identity_model={"provider":self.provider,"model_id":self.model_id,
                             "max_output_tokens":max_out,"context_window":context,
                             "registry_digest":digest(self.model_config)}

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
        # Never interrupt an in-flight call before its usage and Git receipt are
        # durable. A requested stop prevents the NEXT invocation instead.
        check_stop(self.stop_event)
        if self.journal is None: raise UnsafeRuntime("Git journal required before Pi invocation")
        self.journal.before_call()
        task=payload["task"]; call_id=uuid.uuid4().hex
        event={"schema_version":1,"topic_id":task["topic_id"],"fingerprint":task["fingerprint"],
               "call_id":call_id,"role":role,"model":self.c["model"],"thinking":self.c["thinking"],
               "input_sha256":digest(payload),"image_sha256":[hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in images]}
        if role=="review_visual": event.update(edition=payload["edition"],page=payload["page"])
        if role=="generate": event["repair_round"]=payload.get("repair_round",0)
        try:
            result,reported=self._call(role,payload,logdir,images)
            if role=="probe" and result!={"ok":True,"answer":2}:
                raise ContentFailure("probe returned unexpected JSON",reported)
        except Exception as e:
            used=safe_usage(getattr(e,"usage",{}) or {})
            if used: event["usage"]=used
            event.update(outcome="error",error_type=type(e).__name__,completed_at=datetime.now(timezone.utc).isoformat())
            usage.record(key=task["topic_id"],role=role,outcome=("failed_length" if isinstance(e,LengthFailure) else "error"),
                         call_id=call_id,usage=used,error_type=type(e).__name__)
            self.journal.record(event)
            raise
        if reported: event["usage"]=reported
        event.update(outcome="completed",output_sha256=digest(result),completed_at=datetime.now(timezone.utc).isoformat())
        usage.record(key=task["topic_id"],role=role,outcome="completed",call_id=call_id,usage=reported)
        # Only schema-validated deck content or validated structured review data is tracked.
        # No raw JSONL, model reasoning, prompts, credentials or provider stderr.
        try:
            if role=="probe":
                result_for_commit={"ok":result["ok"],"answer":result["answer"]}
            elif role=="generate":
                from .bundle import validate_bundle, resolve_generation
                materialized=resolve_generation(result,payload.get("previous"),payload.get("feedback"))
                validate_bundle(materialized,task)
                if "patch" in result:
                    event["result_kind"]="repair_patch"
                    event["materialized_sha256"]=digest(materialized)
            else:
                from .workflow import check_review
                count=len(payload["bundle"]["zh-CN"]["cards"]) if role=="review_math" else 30
                check_review(result,count)
                allowed={"verdict","issues","evidence","checked_languages","checked_pages","edition","seen_pages","cross_edition_consistency"}
                result_for_commit={k:v for k,v in result.items() if k in allowed}
            if len(json.dumps(result,ensure_ascii=False).encode())<=512*1024:
                event["result"]=result if role in ("generate","probe") else result_for_commit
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
            # Role instructions are supplied as text. Probe deliberately stays tiny.
            if role=="probe":
                sections=[(HERE/"prompts"/"probe.md").read_text(encoding="utf-8")]
            else:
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
            stderr_file=t/"stderr.log"
            # Stream events directly to disk; enforce wall clock and output cap.
            # Provider stderr stays in the ephemeral task directory and is never committed.
            process=None
            try:
                with logfile.open("wb") as stream, stderr_file.open("wb") as errstream:
                    process=subprocess.Popen(command,stdout=stream,stderr=errstream,stdin=subprocess.DEVNULL)
                    deadline=time.monotonic()+self.c["timeout"]
                    while process.poll() is None:
                        if time.monotonic()>=deadline: raise InfraFailure("Pi timeout")
                        if logfile.stat().st_size>MAX_EVENTS: raise InfraFailure("Pi event output exceeded cap")
                        time.sleep(.25)
                    if logfile.stat().st_size>MAX_EVENTS: raise InfraFailure("Pi event output exceeded cap")
                    if process.returncode:
                        raw=logfile.read_text(encoding="utf-8",errors="replace")
                        errstream.flush()
                        err=stderr_file.read_text(encoding="utf-8",errors="replace")[:65536]
                        classify_process_failure(raw,err,process.returncode)
            finally:
                if process is not None and process.poll() is None:
                    process.kill(); process.wait(timeout=10)
                self.remove_container(name)
            result,reported=parse_events(logfile.read_text(encoding="utf-8",errors="replace"),self.c["model"])
            if reported: atomic_json(logdir/(ident+".usage.json"),reported)
            return result,reported

    def remove_container(self,name):
        # --rm may already have removed the container; inspect any failed removal.
        try:
            r=subprocess.run(["docker","rm","-f",name],capture_output=True,text=True,timeout=20)
        except (OSError,subprocess.TimeoutExpired) as e: raise UnsafeRuntime("Docker removal unavailable") from e
        if r.returncode and "No such container" not in r.stderr and "No such object" not in r.stderr:
            raise UnsafeRuntime("could not confirm container removal; stop controller and inspect Docker")

    def cleanup_orphans(self):
        # Only controller for this checkout may invoke cleanup, under its flock.
        try:
            p=subprocess.run(["docker","ps","-aq","--filter","label="+LABEL],capture_output=True,text=True,timeout=20,check=True)
        except (OSError,subprocess.TimeoutExpired,subprocess.CalledProcessError) as e:
            raise Blocked("Docker cleanup failed: "+redact(str(e))) from e
        for name in p.stdout.split():
            if not re.fullmatch(r"[0-9a-f]{12,64}",name): raise Blocked("unexpected Docker container ID")
            self.remove_container(name)

    def doctor(self):
        secrets=[os.environ.get(v) for v in self.c["credential_env"] if os.environ.get(v)]
        try:
            image=subprocess.run(["docker","image","inspect","--format","{{.Id}}",self.c["image"]],capture_output=True,text=True,timeout=30)
        except (OSError,subprocess.TimeoutExpired) as e:
            raise Blocked("Docker unavailable: "+redact(str(e),secrets)) from e
        if image.returncode or not re.fullmatch(r"sha256:[0-9a-f]{64}",image.stdout.strip()):
            raise Blocked("Docker image missing; build it first: "+redact(image.stderr,secrets))
        self.image=image.stdout.strip()
        missing=[v for v in self.c["credential_env"] if not os.environ.get(v)]
        if missing: raise Blocked("missing configured API-key environment variable(s): "+", ".join(missing))
        STATE.mkdir(parents=True,exist_ok=True)
        # Colima/Docker Desktop must share this STATE path; /var/folders is often not shared.
        with tempfile.TemporaryDirectory(prefix="doctor-",dir=STATE) as d:
            from .core import atomic_json
            t=Path(d); atomic_json(t/"models.json",self.model_config)
            n="mathnotes-doctor-"+uuid.uuid4().hex
            cmd=self.docker(t,n,"none")+["sh","-c",
                'cp /task/input/models.json /agent/models.json; pi --version && pi --help && pi --list-models '+self.provider]
            try:
                try: p=subprocess.run(cmd,capture_output=True,text=True,timeout=60)
                except (OSError,subprocess.TimeoutExpired) as e:
                    raise Blocked("Docker doctor unavailable: "+redact(str(e),secrets)) from e
            finally:
                self.remove_container(n)
            if p.returncode:
                detail=redact((p.stderr or "")+"\n"+(p.stdout or ""),secrets)
                if re.search(r"(?i)(mount|bind source|shared|permission denied|operation not permitted)",detail):
                    raise Blocked("Docker cannot mount the STATE doctor directory; ensure Docker/Colima shares this checkout path. "+detail)
                raise Blocked("Pi doctor failed (offline CLI check only). "+detail)
            required=FLAGS+["--skill","--thinking","--mode","--model","--list-models"]
            missing_flags=[f for f in required if f not in p.stdout]
            if missing_flags or self.model_id not in p.stdout or self.provider not in p.stdout:
                raise Blocked("Pi doctor failed: image/CLI/model registry incompatible; missing flags="+str(missing_flags)+" model="+self.c["model"]+"; "+redact(p.stderr,secrets))
            # Older Pi releases have no MCP subsystem; with a clean agent dir,
            # no extensions and no tools, absence of --no-mcp is safe.
            if "--no-mcp" in p.stdout: self.flags.append("--no-mcp")
            self.identity={"image":self.image,"pi_version":p.stdout.splitlines()[0],
                           **self.identity_model}
            print("Pi CLI:",self.identity["pi_version"],flush=True)
            print("doctor: offline CLI/model-registry check only; no API call and no high/image support claim",flush=True)

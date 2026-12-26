#!/usr/bin/env python3
"""Provider-independent state coordination, standard library + Git; no API spend."""
import argparse, datetime as dt, json, os, re, secrets, subprocess, tempfile
from pathlib import Path

STATE = ".aihq/PROJECT_STATE.json"
PROVIDERS = {"codex", "claude-code", "chatgpt", "claude"}
SHA = re.compile(r"^[0-9a-f]{40}$")
TASK = re.compile(r"^[A-Z0-9][A-Z0-9-]{0,63}$")
class Error(RuntimeError): pass

def git(*args, cwd=None, env=None, data=None):
    p = subprocess.run(["git", *args], cwd=cwd, env=env, input=data, text=True, capture_output=True)
    if p.returncode: raise Error(f"git {args[0]} failed: {p.stderr.strip()}")
    return p.stdout.strip()

def now(): return dt.datetime.now(dt.timezone.utc).isoformat()
def require(ok, msg):
    if not ok: raise Error(msg)

def branch_ok(b):
    require(b.startswith("aihq/") or b.startswith("feat/"), "use a dedicated aihq/ or feat/ branch")
    git("check-ref-format", "refs/heads/"+b)
    return b

def overlaps(a,b):
    return a == "." or b == "." or a == b or a.startswith(b+"/") or b.startswith(a+"/")

def valid_scope(p):
    return isinstance(p,str) and (p=="." or (p and not p.startswith("/") and not any(x in (".","..","") for x in p.split("/")) and not any(x in p for x in "*?[]\\") and not p.startswith(".aihq")))

def validate(s):
    require(s.get("schema_version")==1 and isinstance(s.get("revision"),int) and s["revision"]>=0, "invalid state schema")
    require(isinstance(s.get("project"),str) and s["project"] and isinstance(s.get("objective"),str), "missing project/objective")
    require(isinstance(s.get("integration_branch"),str) and s["integration_branch"].startswith("feat/"), "missing dedicated integration branch")
    require(isinstance(s.get("tasks"),dict) and isinstance(s.get("events"),list), "invalid tasks/events")
    active=[]
    for key,t in s["tasks"].items():
        require(TASK.fullmatch(key) and isinstance(t.get("title"),str) and t["title"], "invalid task")
        require(t.get("status") in {"READY","ACTIVE","PAUSED","REVIEW","VERIFIED"}, "invalid task status")
        require(isinstance(t.get("scopes"),list) and t["scopes"] and all(valid_scope(p) for p in t["scopes"]), "invalid scope")
        require(isinstance(t.get("depends_on"),list) and all(d in s["tasks"] and d!=key for d in t["depends_on"]), "invalid dependencies")
        if t["status"] in {"ACTIVE","REVIEW"}:
            require(t.get("owner") in PROVIDERS and t.get("token") and t.get("branch"), "missing ownership")
            active.append((key,t))
        if t["status"] in {"PAUSED","REVIEW","VERIFIED"}:
            c=t.get("checkpoint") or {}
            require(SHA.fullmatch(c.get("commit","")) and c.get("branch") and c.get("next_action") and isinstance(c.get("tests"),str), "missing checkpoint")
        if t["status"]=="VERIFIED":
            r=t.get("review") or {}
            require(r.get("provider") in PROVIDERS and ((r["provider"] in {"codex","chatgpt"}) != (t.get("owner") in {"codex","chatgpt"})) and r.get("commit")==t["checkpoint"]["commit"] and r.get("evidence"), "invalid independent review")
    for i,(k,t) in enumerate(active):
        for l,u in active[i+1:]:
            require(t["branch"]!=u["branch"] and not any(overlaps(a,b) for a in t["scopes"] for b in u["scopes"]),f"overlapping active tasks {k}/{l}")
    return s

def event(s, action, tid, provider, **details):
    s["revision"]+=1
    s["events"].append(dict(revision=s["revision"],at=now(),action=action,task=tid,provider=provider,**details))

def task(s, tid):
    require(tid in s["tasks"],"unknown task")
    return s["tasks"][tid]

def claim(s,tid,provider,branch,token=None,base=None):
    t=task(s,tid); require(provider in PROVIDERS,"unknown provider")
    require(t["status"] in {"READY","PAUSED"},"task already reserved or completed")
    require(all(s["tasks"][d]["status"]=="VERIFIED" for d in t["depends_on"]),"dependency not verified")
    if t["status"]=="PAUSED": require(branch==t["checkpoint"]["branch"],"resume saved branch; do not abandon checkpoint")
    for k,u in s["tasks"].items():
        if k!=tid and u["status"] in {"ACTIVE","REVIEW","PAUSED"}:
            require(branch!=u.get("branch") and not any(overlaps(a,b) for a in t["scopes"] for b in u["scopes"]),f"conflict with {k}")
    t.update(status="ACTIVE",owner=provider,branch=branch,token=token or secrets.token_hex(16))
    if base: t["base_commit"]=base
    t.pop("review",None); event(s,"CLAIM",tid,provider,branch=branch)
    return validate(s)

def checkpoint(s,tid,provider,token,commit,next_action,tests,mode, evidence):
    t=task(s,tid)
    require(t["status"]=="ACTIVE" and t["owner"]==provider and t["token"]==token,"stale or foreign ownership token")
    require(SHA.fullmatch(commit) and next_action.strip() and tests.strip() and evidence.strip(),"checkpoint fields required")
    require(mode in {"ACTIVE","PAUSED","REVIEW"},"invalid checkpoint mode")
    require(mode!="REVIEW" or tests=="PASS","review requires passing producer tests")
    t["checkpoint"]=dict(commit=commit,branch=t["branch"],next_action=next_action,tests=tests,evidence=evidence,author=provider,at=now())
    t["status"]=mode
    if mode=="PAUSED": t.pop("token",None)
    event(s,"CHECKPOINT",tid,provider,commit=commit,status=mode)
    return validate(s)

def review(s,tid,provider,commit,evidence,passed):
    t=task(s,tid); require(t["status"]=="REVIEW","not ready for review")
    # Chat and coding surfaces of same vendor are not independent.
    family=lambda p:"openai" if p in {"codex","chatgpt"} else "anthropic"
    require(provider in PROVIDERS and family(provider)!=family(t["owner"]),"different provider family required")
    require(commit==t["checkpoint"]["commit"] and evidence.strip(),"review must bind exact commit and evidence")
    t["review"]=dict(provider=provider,commit=commit,evidence=evidence,passed=passed,at=now())
    t["status"]="VERIFIED" if passed else "PAUSED"
    t.pop("token",None)
    if not passed: t["checkpoint"]["next_action"]="Address independent review: "+evidence
    event(s,"REVIEW",tid,provider,commit=commit,passed=passed)
    return validate(s)

def recover(s,tid,provider,reason):
    t=task(s,tid); require(t["status"]=="ACTIVE","only interrupted active task recoverable")
    require(t.get("checkpoint"),"no published checkpoint; inspect task branch and reconstruct manually")
    require(reason.strip(),"record reason and confirm old session stopped")
    t["status"]="PAUSED"; t.pop("token",None)
    event(s,"RECOVER",tid,provider,reason=reason)
    return validate(s)

def read_remote(remote,branch):
    branch_ok(branch)
    git("fetch","--no-tags",remote,"refs/heads/"+branch)
    sha=git("rev-parse","FETCH_HEAD")
    return sha

def load_remote(remote,branch):
    sha=read_remote(remote,branch)
    return sha,validate(json.loads(git("show",sha+":"+STATE)))

def write_remote(remote,branch,parent,s):
    # Isolated temporary index, no checkout or working-tree modifications.
    with tempfile.TemporaryDirectory() as d:
        env=dict(os.environ,GIT_INDEX_FILE=str(Path(d)/"index"))
        git("read-tree",parent,env=env)
        blob=git("hash-object","-w","--stdin",data=json.dumps(s,indent=2,ensure_ascii=False)+"\n")
        git("update-index","--add","--cacheinfo","100644",blob,STATE,env=env)
        tree=git("write-tree",env=env)
        sha=git("commit-tree",tree,"-p",parent,"-m",f"aihq: coordination revision {s['revision']}")
        # Non-force push: two writers with same parent cannot both succeed.
        git("push",remote,sha+":refs/heads/"+branch)
        return sha

def verify_checkpoint(remote,t,commit,coord):
    require(t["branch"]!=coord,"work branch must differ from coordination")
    require(read_remote(remote,t["branch"])==commit,"checkpoint must be exact current remote task head")
    base=t.get("base_commit"); require(base and SHA.fullmatch(base),"missing task base")
    git("merge-base","--is-ancestor",base,commit)
    paths=git("diff","--name-only",base,commit).splitlines()
    require(all(any(p==a or a=="." or p.startswith(a+"/") for a in t["scopes"]) for p in paths),"task changed files outside reserved scopes")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--remote",default="origin"); p.add_argument("--state-branch",required=True)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("status")
    q=sub.add_parser("add"); q.add_argument("task"); q.add_argument("--provider",choices=sorted(PROVIDERS),required=True); q.add_argument("--title",required=True); q.add_argument("--scope",action="append",required=True); q.add_argument("--depends-on",action="append",default=[])
    for cmd in ("claim","checkpoint","recover","review"):
        q=sub.add_parser(cmd); q.add_argument("task"); q.add_argument("--provider",choices=sorted(PROVIDERS),required=True)
        if cmd=="claim": q.add_argument("--branch",required=True)
        if cmd=="checkpoint":
            q.add_argument("--token",required=True); q.add_argument("--commit",required=True)
            q.add_argument("--next",required=True); q.add_argument("--tests",choices=["PASS","FAIL","NOT_RUN"],required=True)
            q.add_argument("--evidence",required=True); q.add_argument("--mode",choices=["ACTIVE","PAUSED","REVIEW"],default="ACTIVE")
        if cmd=="recover": q.add_argument("--reason",required=True); q.add_argument("--confirm-stopped",action="store_true",required=True)
        if cmd=="review": q.add_argument("--commit",required=True); q.add_argument("--evidence",required=True); q.add_argument("--result",choices=["PASS","FAIL"],required=True)
    a=p.parse_args(argv)
    try:
        # Coordination branch is restricted, never master/main.
        require(a.state_branch.startswith("aihq/"),"state branch must start aihq/")
        parent,s=load_remote(a.remote,a.state_branch)
        if a.cmd=="status": print(json.dumps(s,indent=2,ensure_ascii=False)); return 0
        if a.cmd=="add":
            require(a.task not in s["tasks"],"task already exists")
            s["tasks"][a.task]=dict(title=a.title,scopes=a.scope,depends_on=a.depends_on,status="READY")
            event(s,"ADD",a.task,a.provider); validate(s)
        else: t=task(s,a.task)
        if a.cmd=="claim":
            branch_ok(a.branch); require(a.branch.startswith("feat/") and a.branch!=a.state_branch,"use distinct feat/ task branch")
            if t["status"]=="PAUSED": verify_checkpoint(a.remote,t,t["checkpoint"]["commit"],a.state_branch)
            base=None
            if t["status"]=="READY":
                base=read_remote(a.remote,s["integration_branch"])
                require(a.branch!=s["integration_branch"] and read_remote(a.remote,a.branch)==base,"new task branch must start at current integration head")
            claim(s,a.task,a.provider,a.branch,base=base)
        elif a.cmd=="checkpoint":
            verify_checkpoint(a.remote,t,a.commit,a.state_branch)
            checkpoint(s,a.task,a.provider,a.token,a.commit,a.next,a.tests,a.mode,a.evidence)
        elif a.cmd=="review":
            verify_checkpoint(a.remote,t,a.commit,a.state_branch)
            review(s,a.task,a.provider,a.commit,a.evidence,a.result=="PASS")
        elif a.cmd=="recover":
            require(t.get("checkpoint"),"no published checkpoint")
            verify_checkpoint(a.remote,t,t["checkpoint"]["commit"],a.state_branch)
            recover(s,a.task,a.provider,a.reason)
        sha=write_remote(a.remote,a.state_branch,parent,s)
        print(json.dumps({"state_commit":sha,"revision":s["revision"],"task":s["tasks"][a.task]},indent=2)); return 0
    except (Error,ValueError,KeyError,TypeError) as e:
        print("STOP: "+str(e)+"; refresh remote state before retrying.",file=__import__("sys").stderr); return 1

if __name__=="__main__": raise SystemExit(main())

#!/usr/bin/env python3
"""Generate provider adapters from pinned canonical skill and selected AI-HQ charters."""
import argparse, hashlib, json, re
from pathlib import Path
MARK="<!-- AI-HQ GENERATED; do not edit -->"
def digest(b): return hashlib.sha256(b).hexdigest()
def render(source, dest, roles):
    source, dest=Path(source),Path(dest)
    skill=(source/"interop/skills/aihq-continuity/SKILL.md").read_text()
    files={f"{p}/skills/aihq-continuity/SKILL.md":skill for p in (".agents",".claude")}
    for role in sorted(set(roles)):
        if not re.fullmatch(r"[a-z0-9-]+",role): raise ValueError("invalid role")
        charter=(source/"agents"/role/"charter.md").read_text()
        # Native agent formats differ; same charter is embedded in each adapter.
        desc=f"AI-HQ {role} specialist; activate only when selected by the Team Composer."
        files[f".claude/agents/aihq-{role}.md"]=f"---\nname: aihq-{role}\ndescription: {desc}\n---\n{MARK}\n{charter}"
        # TOML literal strings safely encoded as JSON basic string (JSON escapes supported).
        files[f".codex/agents/aihq-{role}.toml"]=f"# AI-HQ GENERATED; do not edit\nname = {json.dumps('aihq-'+role)}\ndescription = {json.dumps(desc)}\ndeveloper_instructions = {json.dumps(charter,ensure_ascii=False)}\n"
    return {p:v.encode() for p,v in files.items()}

def sync(source,dest,roles,check=False):
    dest=Path(dest)
    files=render(source,dest,roles)
    lock=dest/".aihq/ADAPTERS_LOCK.json"
    previous=json.loads(lock.read_text()) if lock.exists() else {}
    desired={p:digest(v) for p,v in files.items()}
    for p,v in files.items():
        f=dest/p
        if f.exists() and digest(f.read_bytes()) not in {previous.get(p),digest(v)}:
            raise ValueError(f"unmanaged or modified adapter: {p}")
    for p,h in previous.items():
        if p not in desired:
            f=dest/p
            if f.exists() and digest(f.read_bytes())!=h: raise ValueError(f"modified old adapter: {p}")
    if check:
        if previous!=desired or any(not (dest/p).exists() or digest((dest/p).read_bytes())!=h for p,h in desired.items()): raise ValueError("adapter drift")
        return desired
    for p in previous.keys()-desired.keys():
        (dest/p).unlink(missing_ok=True)
    for p,v in files.items():
        f=dest/p; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(v)
    lock.parent.mkdir(parents=True,exist_ok=True); lock.write_text(json.dumps(desired,indent=2,sort_keys=True)+"\n")
    return desired
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--source",required=True); p.add_argument("--dest",required=True); p.add_argument("--roles",nargs="*",default=[]); p.add_argument("--check",action="store_true"); a=p.parse_args()
    print(json.dumps(sync(a.source,a.dest,a.roles,a.check),indent=2))

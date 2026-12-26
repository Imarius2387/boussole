#!/usr/bin/env python3
"""Read-only local tool discovery; does not authenticate, install, or call model APIs."""
import json, shutil, sys, subprocess
def inspect():
    report={"python":sys.version.split()[0],"tools":{},"account_auth":"NOT_TESTED","quota":"NOT_TESTED","connector_access":"NOT_TESTED"}
    for name in ("git","codex","claude","node","blender"):
        exists=bool(shutil.which(name)); report["tools"][name]={"executable_found":exists,"runtime_verified":False}
        if exists and name in {"git","node"}:
            r=subprocess.run([name,"--version"],capture_output=True,text=True); report["tools"][name].update(runtime_verified=r.returncode==0,version=r.stdout.strip())
    return report
if __name__=="__main__": print(json.dumps(inspect(),indent=2))

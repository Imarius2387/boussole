import copy, json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import continuity as c
from sync import sync

def seed():
    return dict(schema_version=1,revision=0,project="DEMO",objective="fictional",integration_branch="feat/demo",events=[],tasks={
      "A":dict(title="one",scopes=["src/a"],depends_on=[],status="READY"),
      "B":dict(title="two",scopes=["src/b"],depends_on=[],status="READY"),
      "C":dict(title="conflict",scopes=["src"],depends_on=[],status="READY"),
      "D":dict(title="next",scopes=["docs"],depends_on=["A"],status="READY")})
SHA="a"*40
class StateTests(unittest.TestCase):
    def setUp(self): self.s=seed()
    def test_parallel(self):
        c.claim(self.s,"A","codex","feat/a","a"); c.claim(self.s,"B","claude-code","feat/b","b"); self.assertEqual(self.s["revision"],2)
    def test_conflicts(self):
        c.claim(self.s,"A","codex","feat/a","a")
        for task,branch in [("A","feat/x"),("C","feat/c"),("B","feat/a"),("D","feat/d")]:
            with self.assertRaises(c.Error): c.claim(self.s,task,"claude-code",branch)
    def test_switch(self):
        c.claim(self.s,"A","codex","feat/a","old"); c.checkpoint(self.s,"A","codex","old",SHA,"next","PASS","PAUSED","test log")
        with self.assertRaises(c.Error): c.claim(self.s,"A","claude-code","feat/wrong")
        c.claim(self.s,"A","claude-code","feat/a","new")
        with self.assertRaises(c.Error): c.checkpoint(self.s,"A","codex","old",SHA,"next","PASS","ACTIVE","log")
        c.checkpoint(self.s,"A","claude-code","new",SHA,"review","PASS","REVIEW","test log")
        for provider,commit in [("claude",SHA),("codex","b"*40)]:
            with self.assertRaises(c.Error): c.review(self.s,"A",provider,commit,"evidence",True)
        c.review(self.s,"A","codex",SHA,"rerun tests",True)
        c.claim(self.s,"D","codex","feat/d")
        self.assertEqual(self.s["tasks"]["A"]["status"],"VERIFIED")
    def test_recover(self):
        c.claim(self.s,"A","codex","feat/a","old")
        with self.assertRaises(c.Error): c.recover(self.s,"A","claude-code","stopped")
        c.checkpoint(self.s,"A","codex","old",SHA,"next","NOT_RUN","ACTIVE","not run")
        c.recover(self.s,"A","claude-code","confirmed old session stopped")
        c.claim(self.s,"A","claude-code","feat/a","new")
        self.assertEqual(self.s["tasks"]["A"]["token"],"new")
    def test_review_fail(self):
        c.claim(self.s,"A","codex","feat/a","a")
        with self.assertRaises(c.Error): c.checkpoint(self.s,"A","codex","a",SHA,"next","FAIL","REVIEW","failed")
        c.checkpoint(self.s,"A","codex","a",SHA,"next","PASS","REVIEW","log")
        c.review(self.s,"A","claude-code",SHA,"regression",False)
        self.assertEqual(self.s["tasks"]["A"]["status"],"PAUSED")
    def test_invalid_scope(self):
        self.s["tasks"]["A"]["scopes"]=["../secret"]
        with self.assertRaises(c.Error): c.validate(self.s)
    def test_adapter_sync_drift(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"src"; dest=Path(d)/"dst"
            skill=root/"interop/skills/aihq-continuity/SKILL.md"; skill.parent.mkdir(parents=True); skill.write_text("---\nname: aihq-continuity\n---\ncommon")
            charter=root/"agents/qa-testing/charter.md"; charter.parent.mkdir(parents=True); charter.write_text("QA common")
            h=sync(root,dest,["qa-testing"]); self.assertEqual(len(h),4); sync(root,dest,["qa-testing"],True)
            self.assertEqual((dest/".agents/skills/aihq-continuity/SKILL.md").read_bytes(),(dest/".claude/skills/aihq-continuity/SKILL.md").read_bytes())
            (dest/".claude/agents/aihq-qa-testing.md").write_text("manual edit")
            with self.assertRaises(ValueError): sync(root,dest,["qa-testing"])
class RemoteTests(unittest.TestCase):
    def test_real_git_cas_and_scope(self):
        cwd=os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            try:
                root=Path(d); bare=root/"remote.git"; w=root/"work"; c.git("init","--bare",str(bare)); c.git("init",str(w)); os.chdir(w)
                c.git("config","user.email","test@example.invalid"); c.git("config","user.name","Test")
                Path(".aihq").mkdir(); Path(c.STATE).write_text(json.dumps(seed()))
                c.git("add","."); c.git("commit","-m","seed"); base=c.git("rev-parse","HEAD")
                c.git("remote","add","origin",str(bare)); c.git("push","origin","HEAD:refs/heads/aihq/test-state","HEAD:refs/heads/feat/demo","HEAD:refs/heads/feat/a")
                parent,s=c.load_remote("origin","aihq/test-state"); other=copy.deepcopy(s)
                c.claim(s,"A","codex","feat/a","a",base); c.claim(other,"A","claude-code","feat/a","b",base)
                c.write_remote("origin","aihq/test-state",parent,s)
                with self.assertRaises(c.Error): c.write_remote("origin","aihq/test-state",parent,other)
                _,actual=c.load_remote("origin","aihq/test-state"); self.assertEqual(actual["tasks"]["A"]["owner"],"codex")
                Path("src/a").mkdir(parents=True); Path("src/a/file").write_text("allowed"); c.git("add","src"); c.git("commit","-m","work"); commit=c.git("rev-parse","HEAD"); c.git("push","origin","HEAD:refs/heads/feat/a")
                c.verify_checkpoint("origin",actual["tasks"]["A"],commit,"aihq/test-state")
                with self.assertRaises(c.Error): c.verify_checkpoint("origin",actual["tasks"]["A"],base,"aihq/test-state")
                Path("outside").write_text("bad"); c.git("add","outside"); c.git("commit","-m","outside scope"); c.git("push","origin","HEAD:refs/heads/feat/a")
                with self.assertRaises(c.Error): c.verify_checkpoint("origin",actual["tasks"]["A"],c.git("rev-parse","HEAD"),"aihq/test-state")
            finally: os.chdir(cwd)
    def test_cli_roundtrip_two_clones(self):
        tool=str(Path(c.__file__).resolve())
        original=os.getcwd()
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); bare=root/"remote.git"; w=root/"first"; v=root/"second"
            c.git("init","--bare",str(bare)); c.git("init",str(w))
            try:
                os.chdir(w); c.git("config","user.email","test@example.invalid"); c.git("config","user.name","Test")
                Path(".aihq").mkdir(); Path(c.STATE).write_text(json.dumps(seed()))
                c.git("add","."); c.git("commit","-m","seed")
                c.git("remote","add","origin",str(bare)); c.git("push","origin","HEAD:refs/heads/aihq/test-state","HEAD:refs/heads/feat/demo","HEAD:refs/heads/feat/a")
                c.git("clone","--branch","feat/a",str(bare),str(v)); c.git("config","user.email","test@example.invalid",cwd=v); c.git("config","user.name","Test",cwd=v)
                def cli(folder,*args,ok=True):
                    r=subprocess.run([sys.executable,tool,"--state-branch","aihq/test-state",*args],cwd=folder,text=True,capture_output=True)
                    self.assertEqual(r.returncode,0 if ok else 1,r.stderr)
                    return json.loads(r.stdout) if ok else r.stderr
                a=cli(w,"claim","A","--provider","codex","--branch","feat/a")["task"]
                cli(v,"claim","A","--provider","claude-code","--branch","feat/a",ok=False)
                Path("src/a").mkdir(parents=True); Path("src/a/file").write_text("first checkpoint"); c.git("add","src"); c.git("commit","-m","first"); sha=c.git("rev-parse","HEAD"); c.git("push","origin","HEAD:refs/heads/feat/a")
                cli(w,"checkpoint","A","--provider","codex","--token",a["token"],"--commit",sha,"--next","continue","--tests","PASS","--evidence","fixture","--mode","PAUSED")
                b=cli(v,"claim","A","--provider","claude-code","--branch","feat/a")["task"]
                self.assertEqual(b["checkpoint"]["commit"],sha)
                c.git("pull","--ff-only","origin","feat/a",cwd=v)
                (v/"src/a/file").write_text("second checkpoint"); c.git("add","src",cwd=v); c.git("commit","-m","second",cwd=v); sha2=c.git("rev-parse","HEAD",cwd=v); c.git("push","origin","HEAD:refs/heads/feat/a",cwd=v)
                cli(v,"checkpoint","A","--provider","claude-code","--token",b["token"],"--commit",sha2,"--next","review","--tests","PASS","--evidence","fixture","--mode","REVIEW")
                cli(w,"review","A","--provider","codex","--commit",sha,"--result","PASS","--evidence","stale",ok=False)
                cli(w,"review","A","--provider","codex","--commit",sha2,"--result","PASS","--evidence","fixture cross-review")
                self.assertEqual(cli(w,"status")["tasks"]["A"]["status"],"VERIFIED")
                cli(w,"add","E","--provider","codex","--title","new","--scope","new")
                self.assertEqual(cli(v,"status")["tasks"]["E"]["status"],"READY")
            finally: os.chdir(original)
if __name__=="__main__": unittest.main()

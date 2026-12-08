import json, os, shutil, subprocess, sys, tempfile, unittest, urllib.request
os.environ['FORGELOOP_HOME']=tempfile.mkdtemp(prefix='forgeloop-home-')  # never touch the user's real project registry
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
class V02(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)/'project';self.root.mkdir()
        self.run_at(ROOT,'.forgeloop/scripts/install.py',str(self.root),'--apply')
    def tearDown(self):self.tmp.cleanup()
    def run_at(self,root,script,*args,data=None,ok=True):
        r=subprocess.run([sys.executable,str(root/script),*args],cwd=root,input=json.dumps(data) if data else None,capture_output=True,text=True,timeout=20)
        self.assertEqual(r.returncode==0,ok,r.stdout+r.stderr);return r.stdout
    def hook(self,kind,session='s1',agent=None,typ='rust-engineer',**extra):
        d={'hook_event_name':kind,'session_id':session,'cwd':str(self.root),**extra}
        if agent:d.update(agent_id=agent,agent_type=typ)
        return self.run_at(self.root,'.forgeloop/integrations/claude/hooks/lifecycle.py',data=d)
    def agents(self):return json.loads(self.run_at(self.root,'.forgeloop/scripts/main.py','answer','agents'))
    def test_native_payload_lifecycle(self):
        self.hook('SessionStart');self.hook('SubagentStart',agent='a1');self.hook('SubagentStart',session='s2',agent='a1');self.hook('PreToolUse',agent='a1',tool_name='Bash',tool_input={'secret':'DO_NOT_STORE'});
        a=self.agents();self.assertEqual(len(a),2);self.assertEqual({x['status'] for x in a},{'running'});self.assertEqual(next(x for x in a if x['session_id']=='s1')['tool'],'Bash');self.hook('SubagentStop',agent='a1');self.hook('SessionEnd',session='s2');a=self.agents();self.assertEqual({x['status'] for x in a},{'stopped','interrupted'});self.assertNotIn(b'DO_NOT_STORE',(self.root/'.forgeloop/runtime/state.db').read_bytes())
    def test_install_three_entries_and_conflicts(self):
        self.assertEqual({x.name for x in self.root.iterdir()},{'.forgeloop','.claude','forgeloop.cmd','AGENTS.md'});(self.root/'.claude/CLAUDE.md').write_text('custom');self.run_at(ROOT,'.forgeloop/scripts/install.py',str(self.root),'--apply',ok=False);self.assertEqual((self.root/'.claude/CLAUDE.md').read_text(),'custom')
    def test_dashboard_sse_and_live_state(self):
        self.hook('SubagentStart',agent='a1');p=subprocess.Popen([sys.executable,str(self.root/'.forgeloop/scripts/main.py'),'dashboard','--port','0','--no-browser'],cwd=self.root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            url=p.stdout.readline().strip().split()[-1];self.assertTrue(url.startswith('http://127.0.0.1:'));state=json.load(urllib.request.urlopen(url+'/api/state',timeout=5));self.assertEqual(state['live']['agents'][0]['id'],'a1')
            with urllib.request.urlopen(url+'/api/events',timeout=5) as r:self.assertEqual(r.readline().strip(),b'data: changed')
            self.hook('SubagentStop',agent='a1');state=json.load(urllib.request.urlopen(url+'/api/state',timeout=5));self.assertEqual(state['live']['agents'][0]['status'],'stopped')
        finally:
            # Dispatcher starts child server: terminate server PID from runtime metadata first.
            meta=self.root/'.forgeloop/runtime/dashboard.json'
            if meta.exists():
                try:os.kill(json.loads(meta.read_text())['pid'],15)
                except OSError:pass
            p.terminate();p.communicate(timeout=10)
    def test_legacy_upgrade_keeps_state(self):
        dest=Path(self.tmp.name)/'legacy';dest.mkdir();old=dest/'.claude/.project/state';old.mkdir(parents=True)
        plan=json.loads((ROOT/'.forgeloop/project/plan.json').read_text());plan['project']['name']='Legacy project';(old/'plan.json').write_text(json.dumps(plan));shutil.copy2(ROOT/'.forgeloop/config/environment.json',dest/'.claude/environment.json');(dest/'user.txt').write_text('keep')
        self.run_at(ROOT,'.forgeloop/scripts/install.py',str(dest),'--upgrade-v01','--apply');self.assertEqual(json.loads((dest/'.forgeloop/project/plan.json').read_text())['project']['name'],'Legacy project');self.assertFalse((dest/'.claude/.project').exists());self.assertEqual((dest/'user.txt').read_text(),'keep');self.assertTrue(list((dest/'.forgeloop/archive').glob('upgrade-*')))
if __name__=='__main__':unittest.main()

"""v0.4 behaviour: scope-based agent install, autonomous grants, no-prompt settings, Stop continuation, migrate-import."""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]


class V04(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name) / 'p'; self.root.mkdir()
        (self.root / 'Cargo.toml').write_text('[package]\nname="x"\n')
        (self.root / 'templates').mkdir()
        self.env = {**os.environ, 'FORGELOOP_HOME': str(Path(self.tmp.name) / 'home')}
        self.env.pop('FORGELOOP_MODE', None)
        self.install = self.sh('.forgeloop/scripts/install.py', str(self.root), '--apply', cwd=ROOT)

    def tearDown(self): self.tmp.cleanup()

    def sh(self, script, *args, cwd=None, ok=True, stdin=None):
        cwd = cwd or self.root
        r = subprocess.run([sys.executable, str(cwd / script), *args], cwd=cwd, capture_output=True, text=True, timeout=60, env=self.env, input=stdin)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr); return r.stdout + r.stderr

    def p(self, *args, ok=True): return self.sh('.forgeloop/scripts/project.py', *args, ok=ok)

    def onboard(self):
        prof = self.root / 'profile.json'
        prof.write_text(json.dumps({'name': 'X', 'scope': 'demo', 'stack': ['Rust']})); self.p('onboard', str(prof))

    def test_installs_only_matching_agents(self):
        agents = {p.stem for p in (self.root / '.claude/agents').iterdir()}
        skills = {p.name for p in (self.root / '.claude/skills').iterdir()}
        self.assertIn('coordinator', agents); self.assertIn('performance-engineer', agents); self.assertIn('frontend-engineer', agents)
        self.assertNotIn('data-engineer', agents); self.assertNotIn('integration-engineer', agents)
        self.assertIn('rust-workflow', skills); self.assertNotIn('laravel-workflow', skills); self.assertNotIn('go-workflow', skills)
        self.assertIn('"rust"', self.install)

    def test_autonomous_requires_grants_and_never_asks(self):
        out = self.sh('.forgeloop/scripts/configure.py', '--mode', 'autonomous', '--apply', ok=False)
        self.assertIn('grant', out)
        self.sh('.forgeloop/scripts/autonomy.py', 'request')
        self.assertTrue((self.root / '.forgeloop/project/autonomy-request.md').is_file())
        self.sh('.forgeloop/scripts/autonomy.py', 'grant', 'edit', 'shell', 'agents', 'git-commit')
        self.sh('.forgeloop/scripts/configure.py', '--mode', 'autonomous', '--apply')
        st = json.loads((self.root / '.claude/settings.json').read_text())
        perm = st['permissions']
        self.assertEqual(perm['ask'], []); self.assertIn('Bash', perm['allow'])
        self.assertIn('Bash(git push --force*)', perm['deny']); self.assertIn('Bash(git push *)', perm['deny'])
        self.assertNotIn('Bash(git commit *)', perm['deny'])
        self.assertEqual(st['env']['FORGELOOP_MODE'], 'autonomous')
        doc = json.loads(self.sh('.forgeloop/scripts/doctor.py'))
        self.assertFalse([x for x in doc['problems'] if x['check'] == 'autonomy'], doc['problems'])
        # PermissionRequest is refused, never left waiting
        hook = '.forgeloop/integrations/claude/hooks/lifecycle.py'
        out = self.sh(hook, stdin=json.dumps({'hook_event_name': 'PermissionRequest', 'session_id': 's1', 'tool_name': 'Bash'}))
        self.assertIn('"behavior": "deny"', out)
        # back to standard: blanket allows removed
        self.sh('.forgeloop/scripts/configure.py', '--mode', 'standard', '--apply')
        self.assertNotIn('Bash', json.loads((self.root / '.claude/settings.json').read_text())['permissions']['allow'])

    def test_stop_continues_while_work_remains_then_lets_go(self):
        self.onboard()
        f = self.root / 't.json'
        f.write_text(json.dumps([{'id': 'FL-001', 'title': 'One', 'acceptance': ['ok'], 'files': ['a.rs'], 'deps': []}])); self.p('import', str(f))
        self.sh('.forgeloop/scripts/autonomy.py', 'grant', '--all')
        self.sh('.forgeloop/scripts/configure.py', '--mode', 'autonomous', '--apply')
        hook = '.forgeloop/integrations/claude/hooks/lifecycle.py'
        stop = json.dumps({'hook_event_name': 'Stop', 'session_id': 's1'})
        self.assertIn('"decision": "block"', self.sh(hook, stdin=stop))
        self.assertIn('"decision": "block"', self.sh(hook, stdin=stop))
        self.assertIn('"decision": "block"', self.sh(hook, stdin=stop))
        self.assertNotIn('"decision"', self.sh(hook, stdin=stop))  # no progress after 3 pushes: allowed to stop

    def test_two_projects_never_share_a_dashboard_port(self):
        import socket, time, urllib.request
        other = Path(self.tmp.name) / 'q'; other.mkdir()
        self.sh('.forgeloop/scripts/install.py', str(other), '--apply', cwd=ROOT)
        s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
        procs, urls = [], []
        try:
            for root in (self.root, other):
                pr = subprocess.Popen([sys.executable, '.forgeloop/scripts/dashboard.py', '--port', str(port), '--no-browser'], cwd=root,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=self.env)
                procs.append(pr); urls.append(pr.stdout.readline().strip().split()[-1])
            self.assertNotEqual(urls[0], urls[1])
            for root, url in zip((self.root, other), urls):
                got = json.loads(urllib.request.urlopen(url + '/api/identity', timeout=5).read())['root']
                self.assertEqual(Path(got).resolve(), root.resolve())
            listed = json.loads(self.sh('.forgeloop/scripts/projects.py'))
            self.assertEqual(sorted(x['url'] for x in listed if x['online']), sorted(urls))
        finally:
            for pr in procs: pr.terminate(); pr.wait(10); pr.stdout.close(); pr.stderr.close()

    def test_migrate_import_relaxes_done_on_unfinished(self):
        f = self.root / 'm.json'
        f.write_text(json.dumps({'tasks': [
            {'id': 'FL-001', 'title': 'Base', 'acceptance': ['ok'], 'files': ['a'], 'deps': [], 'status': 'review'},
            {'id': 'FL-002', 'title': 'Top', 'acceptance': ['ok'], 'files': ['b'], 'deps': ['FL-001'], 'status': 'done'}],
            'decisions': [{'text': 'kept'}]}))
        self.p('migrate-import', str(f), ok=False)
        out = json.loads(self.p('migrate-import', str(f), '--approved'))
        self.assertEqual(out['relaxed_deps'], [['FL-002', ['FL-001']]])
        self.assertIn('"valid": true', self.p('validate'))


if __name__ == '__main__':
    unittest.main()

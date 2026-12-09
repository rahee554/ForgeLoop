"""0.6 behaviour: global engine (setup), launcher resolution, engine-free install, vendor, 0.5 -> global migration."""
import io, json, shutil, subprocess, sys, tarfile, tempfile, unittest
from pathlib import Path
import support

LEGACY_REF = '42c044e'  # ForgeLoop 0.5.1, engine code inside .forgeloop/


class V06(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.base = Path(self.tmp.name)
        self.root = self.base / 'p'; self.root.mkdir()
        support.install(self.root)

    def tearDown(self): self.tmp.cleanup()

    def version(self, env=None):
        r = support.fl(self.root, 'version', env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); return json.loads(r.stdout), r.stderr

    def test_setup_writes_engine_bin_and_current(self):
        self.assertEqual((support.HOME / 'engines/current.txt').read_text().strip(), support.VERSION)
        for f in ('forgeloop.cmd', 'forgeloop', 'forgeloop.py'):
            self.assertTrue((support.HOME / 'bin' / f).is_file(), f)
        info = json.loads((support.HOME / 'engines' / support.VERSION / 'source.json').read_text())
        self.assertEqual(Path(info['source']).resolve(), support.REPO.resolve())

    def test_launcher_uses_pinned_engine(self):
        v, err = self.version()
        self.assertEqual(Path(v['engine_path']).resolve(), (support.HOME / 'engines' / support.VERSION / 'forgeloop').resolve())
        self.assertEqual(v['pinned'], support.VERSION); self.assertEqual(err, '')

    def test_launcher_falls_back_to_newest_compatible(self):
        major_minor = '.'.join(support.VERSION.split('.')[:2])
        (self.root / '.forgeloop/VERSION').write_text(major_minor + '.999\n')
        v, err = self.version()
        self.assertEqual(v['engine'], support.VERSION)
        self.assertIn('not installed; using ' + support.VERSION, err)

    def test_launcher_without_engine_names_setup(self):
        empty = self.base / 'empty-home'; empty.mkdir()
        r = support.fl(self.root, 'status', env=support.proj_env(empty))
        self.assertNotEqual(r.returncode, 0); self.assertIn('setup', r.stderr)
        (self.root / '.forgeloop/VERSION').write_text('9.9.9\n')
        r = support.fl(self.root, 'status')
        self.assertNotEqual(r.returncode, 0); self.assertIn('setup', r.stderr)

    def test_install_copies_no_engine_code(self):
        f = self.root / '.forgeloop'
        for d in ('core', 'scripts', 'dashboard', 'integrations', 'templates', 'tests', 'engine'):
            self.assertFalse((f / d).exists(), d)
        self.assertEqual([p.name for p in f.rglob('*.py')], ['fl.py'])
        for rel in ('VERSION', 'config/environment.json', 'project/plan.json', 'docs/protocols/commands.md', 'source.json', 'installed.json'):
            self.assertTrue((f / rel).is_file(), rel)
        st = (self.root / '.claude/settings.json').read_text()
        self.assertIn('.forgeloop/fl.py\\" hook lifecycle', st); self.assertIn('hook bash-guard', st)
        self.assertNotIn('.forgeloop/scripts/', (self.root / 'AGENTS.md').read_text())
        self.assertIn('fl.py', (self.root / 'forgeloop.cmd').read_text())
        import os  # this test checks the background update check, which the suite opts out of by default
        saved = os.environ.pop('FORGELOOP_NO_AUTO_UPDATE', None)
        try:
            r = support.fl(self.root, 'hook', 'lifecycle', stdin=json.dumps({'hook_event_name': 'SessionStart', 'session_id': 's1'}))
        finally:
            if saved is not None: os.environ['FORGELOOP_NO_AUTO_UPDATE'] = saved
        self.assertIn('ForgeLoop:', r.stdout, r.stderr)
        import time  # the daily update check runs in the background from this folder: let it finish
        for _ in range(80):
            if (self.root / '.forgeloop/runtime/update.json').is_file(): break
            time.sleep(0.25)
        time.sleep(0.5)
        self.assertTrue((self.root / '.forgeloop/runtime/update.json').is_file())

    def test_vendor_runs_without_global_engine(self):
        r = support.fl(self.root, 'vendor'); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.root / '.forgeloop/engine/forgeloop/cli.py').is_file())
        empty = self.base / 'empty-home'; empty.mkdir()
        v, _ = self.version(env=support.proj_env(empty))
        self.assertEqual(Path(v['engine_path']).resolve(), (self.root / '.forgeloop/engine/forgeloop').resolve())
        dest = self.base / 'v'; dest.mkdir(); support.install(dest, '--vendored')
        self.assertTrue((dest / '.forgeloop/engine/forgeloop/cli.py').is_file())

    def legacy_project(self):
        """A real 0.5.1 install, made by that version's own install.py from git history."""
        old = self.base / 'old'; old.mkdir()
        tar = subprocess.run(['git', '-C', str(support.REPO), 'archive', '--format=tar', LEGACY_REF], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(old)
        dest = self.base / 'legacy'; dest.mkdir()
        r = subprocess.run([sys.executable, str(old / '.forgeloop/scripts/install.py'), str(dest), '--apply'], cwd=old, capture_output=True, text=True, env=support.proj_env())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return dest

    def test_legacy_05_migrates_to_global_engine(self):
        dest = self.legacy_project()
        self.assertTrue((dest / '.forgeloop/core/task_manager.py').is_file())
        old_py = lambda *a: subprocess.run([sys.executable, *a], cwd=dest, capture_output=True, text=True, env=support.proj_env())
        prof = dest / 'profile.json'; prof.write_text(json.dumps({'name': 'Legacy app', 'scope': 'demo', 'stack': ['Rust']}))
        self.assertEqual(old_py('.forgeloop/scripts/project.py', 'onboard', str(prof)).returncode, 0)
        # project edits: one engine file, one shipped agent, one custom agent
        (dest / '.forgeloop/scripts/doctor.py').write_text('# local patch\n', encoding='utf-8')
        edited = dest / '.claude/agents/coordinator.md'
        edited.write_text(edited.read_text(encoding='utf-8') + '\nRun `python .forgeloop/scripts/answer.py summary` first.\n', encoding='utf-8')
        (dest / '.claude/agents/custom-agent.md').write_text('---\nname: custom-agent\ndescription: mine\nmodel: haiku\n---\nUse python .forgeloop/scripts/project.py show X\n')
        env = support.dev_env(FORGELOOP_PROJECT=str(dest))
        r = support.dev('update', 'apply', cwd=dest, env=env, check=False)
        self.assertNotEqual(r.returncode, 0); self.assertIn('--mode global', r.stdout + r.stderr)
        dry = json.loads(support.dev('update', 'apply', '--mode', 'global', '--dry-run', cwd=dest, env=env).stdout)
        self.assertIn('.forgeloop/scripts', dry['legacy_engine']['archived']); self.assertTrue((dest / '.forgeloop/core').is_dir())
        out = json.loads(support.dev('update', 'apply', '--mode', 'global', cwd=dest, env=env).stdout)
        self.assertEqual(out['mode'], 'global-migration'); self.assertTrue(out['settings_regenerated'], out)
        for d in ('core', 'dashboard', 'integrations', 'templates', 'tests'):
            self.assertFalse((dest / '.forgeloop' / d).exists(), d)
        self.assertIn('.forgeloop/core', out['legacy_engine']['removed'])
        arch = list((dest / '.forgeloop/archive').glob('legacy-engine-*/scripts/doctor.py'))
        self.assertTrue(arch); self.assertFalse((dest / '.forgeloop/scripts').exists())
        self.assertTrue((dest / '.forgeloop/fl.py').is_file())
        self.assertEqual((dest / '.forgeloop/VERSION').read_text().strip(), support.VERSION)
        st = (dest / '.claude/settings.json').read_text()
        self.assertIn('fl.py\\" hook lifecycle', st); self.assertNotIn('integrations/claude/hooks', st); self.assertNotIn('.forgeloop/scripts/', st)
        self.assertIn('.claude/agents/coordinator.md', out['kept_edited'])
        self.assertIn('python .forgeloop/fl.py answer summary', edited.read_text(encoding='utf-8'))
        self.assertIn('python .forgeloop/fl.py project show X', (dest / '.claude/agents/custom-agent.md').read_text())
        self.assertIn('fl.py', (dest / 'forgeloop.cmd').read_text())
        r = support.fl(dest, 'status'); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)['project']['name'], 'Legacy app')
        self.assertTrue(json.loads(support.fl(dest, 'doctor').stdout)['ok'])


class SetupPrune(unittest.TestCase):
    def test_prune_keeps_pinned_current_and_removes_rest(self):
        with tempfile.TemporaryDirectory() as t:
            home = Path(t) / 'home'; live = Path(t) / 'live'; gone = Path(t) / 'gone'; other = home / 'engines' / 'notes'
            for v in ('0.6.1', '0.6.2', '0.6.3'):
                (home / 'engines' / v / 'forgeloop').mkdir(parents=True); (home / 'engines' / v / 'forgeloop/cli.py').write_text('')
            other.mkdir(); (other / 'keep.txt').write_text('x')  # not an engine install: untouched
            (live / '.forgeloop').mkdir(parents=True); (live / '.forgeloop/VERSION').write_text('0.6.2\n')
            (gone / '.forgeloop').mkdir(parents=True); (gone / '.forgeloop/VERSION').write_text('0.6.3\n'); shutil.rmtree(gone)
            (home / 'projects.json').write_text(json.dumps({str(live): {'name': 'live'}, str(gone): {'name': 'gone'}}))
            env = support.dev_env(FORGELOOP_HOME=str(home))
            plain = json.loads(support.dev('setup', env=env).stdout)
            self.assertNotIn('pruned', plain); self.assertIn('0.6.1', plain['installed'])
            out = json.loads(support.dev('setup', '--prune', env=env).stdout)
            self.assertEqual(out['pruned'], ['0.6.1', '0.6.3'])
            kept = {k['version']: k['reasons'] for k in out['kept']}
            self.assertEqual(sorted(kept), sorted(['0.6.2', support.VERSION]))
            self.assertTrue(any('pinned by' in r for r in kept['0.6.2']))
            self.assertIn('current', kept[support.VERSION])
            self.assertEqual(sorted(out['installed']), sorted(['0.6.2', support.VERSION]))
            self.assertTrue((other / 'keep.txt').is_file()); self.assertTrue((live / '.forgeloop/VERSION').is_file())
            self.assertEqual((home / 'engines/current.txt').read_text().strip(), support.VERSION)


if __name__ == '__main__':
    unittest.main()

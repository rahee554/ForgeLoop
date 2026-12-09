"""Shared test setup: one engine installed by `setup` into a temp FORGELOOP_HOME; projects run `python .forgeloop/fl.py`."""
import atexit, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / 'src'
ENGINE = SRC / 'forgeloop'
VERSION = (ENGINE / 'VERSION').read_text().strip()
_BASE = Path(tempfile.mkdtemp(prefix='forgeloop-tests-'))
HOME = _BASE / 'home'
os.environ['FORGELOOP_HOME'] = str(HOME)  # never touch the user's real registry or engines
# Install accepts folder trust in Claude's config. Point it at a temp file so tests never rewrite the owner's ~/.claude.json.
_CLAUDE_CFG = _BASE / 'claude.json'
_CLAUDE_CFG.write_text('{"projects": {}}', encoding='utf-8')
os.environ['FORGELOOP_CLAUDE_CONFIG'] = str(_CLAUDE_CFG)
os.environ.pop('FORGELOOP_PROJECT', None); os.environ.pop('CLAUDE_PROJECT_DIR', None); os.environ.pop('FORGELOOP_MODE', None)
# The session hook starts a detached background update check in the project folder. Tests delete those folders at once,
# and Windows will not delete a folder a running process has open, so tests opt out (test_autoupdate covers the feature).
os.environ['FORGELOOP_NO_AUTO_UPDATE'] = '1'


def dev_env(**extra):
    """Environment for `python -m forgeloop` from the repo."""
    return {**os.environ, 'PYTHONPATH': str(SRC), **extra}


def proj_env(home=None, **extra):
    """Environment for an installed project: no src on the path, engine comes from FORGELOOP_HOME."""
    e = {k: v for k, v in os.environ.items() if k != 'PYTHONPATH'}
    e['FORGELOOP_HOME'] = str(home or HOME)
    return {**e, **extra}


def dev(*args, cwd=None, env=None, check=True, timeout=120):
    r = subprocess.run([sys.executable, '-m', 'forgeloop', *map(str, args)], cwd=cwd or REPO, env=env or dev_env(), capture_output=True, text=True, timeout=timeout)
    if check and r.returncode:
        raise AssertionError(r.stdout + r.stderr)
    return r


if not (HOME / 'engines' / VERSION / 'forgeloop/cli.py').is_file():
    dev('setup')


def new_home(path):
    """A separate FORGELOOP_HOME (own registry) that already has the engine installed."""
    path = Path(path)
    shutil.copytree(HOME / 'engines', path / 'engines', dirs_exist_ok=True)
    return path


def install(dest, *args, home=None, check=True):
    track(dest)
    return dev('install', dest, '--apply', *args, env=dev_env(FORGELOOP_HOME=str(home or HOME)), check=check)


def fl(root, *args, env=None, stdin=None, timeout=60):
    return subprocess.run([sys.executable, str(Path(root) / '.forgeloop/fl.py'), *map(str, args)], cwd=root, env=env or proj_env(),
                          input=stdin, capture_output=True, text=True, timeout=timeout)


# 0.5 script paths used by the older tests, mapped to 0.6 commands
def translate(script):
    s = str(script).replace('\\', '/')
    if s.endswith('hooks/lifecycle.py'): return ['hook', 'lifecycle']
    if s.endswith('hooks/bash_guard.py'): return ['hook', 'bash-guard']
    name = s.rsplit('/', 1)[-1][:-3]
    return [{'main': None}.get(name, name)] if name != 'main' else []


# Slow end-to-end tests (install, runner, dashboard, update, hub) run only when asked: FORGELOOP_FULL_TESTS=1.
FULL = os.environ.get('FORGELOOP_FULL_TESTS') == '1'


def require_full():
    if not FULL:
        raise unittest.SkipTest('slow end-to-end test: set FORGELOOP_FULL_TESTS=1 to run')


# Runners that tests start must not outlive the suite (a leftover runner blocked later runs).
_TRACKED = []


def track(root):
    _TRACKED.append(Path(root))
    return root


def stop_runner(root):
    root = Path(root)
    if (root / '.forgeloop/fl.py').is_file():
        subprocess.run([sys.executable, str(root / '.forgeloop/fl.py'), 'runner', 'stop'], cwd=root, env=proj_env(),
                       capture_output=True, text=True, timeout=30, check=False)


@atexit.register
def _stop_tracked_runners():
    for root in _TRACKED:
        try:
            stop_runner(root)
        except (OSError, subprocess.SubprocessError):
            pass

"""Shared test setup: one engine installed by `setup` into a temp FORGELOOP_HOME; projects run `python .forgeloop/fl.py`."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / 'src'
ENGINE = SRC / 'forgeloop'
VERSION = (ENGINE / 'VERSION').read_text().strip()
_BASE = Path(tempfile.mkdtemp(prefix='forgeloop-tests-'))
HOME = _BASE / 'home'
os.environ['FORGELOOP_HOME'] = str(HOME)  # never touch the user's real registry or engines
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

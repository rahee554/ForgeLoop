"""Where things are: the engine (this package) and the project it works on.

ENGINE  the forgeloop package directory: code, frontend, templates, catalog, protocol sources.
ROOT    the project root: FORGELOOP_PROJECT, else CLAUDE_PROJECT_DIR, else the nearest ancestor of the
        working directory holding .forgeloop/fl.py, .forgeloop/project or .forgeloop/config (else the cwd).
P       ROOT/.forgeloop: project data only (project/, config/, runtime/, logs/, archive/, backups/, docs/, VERSION).
"""
import os, sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
VERSION = (ENGINE / 'VERSION').read_text(encoding='utf-8').strip()
MARKERS = ('fl.py', 'project', 'config')


def is_project(d):
    f = Path(d) / '.forgeloop'
    return any((f / m).exists() for m in MARKERS)


def find_root(start=None):
    for var in ('FORGELOOP_PROJECT', 'CLAUDE_PROJECT_DIR'):
        v = os.environ.get(var)
        if v and Path(v).is_dir() and (var == 'FORGELOOP_PROJECT' or is_project(v)):
            return Path(v).resolve()
    cur = Path(start or os.getcwd()).resolve()
    for d in (cur, *cur.parents):
        if is_project(d):
            return d
    return cur


ROOT = find_root()
P = ROOT / '.forgeloop'


def home():
    return Path(os.environ.get('FORGELOOP_HOME') or Path.home() / '.forgeloop')


def boot_argv(engine=ENGINE):
    """argv prefix that runs the forgeloop CLI of `engine` in a fresh interpreter."""
    code = 'import sys;sys.path.insert(0,sys.argv.pop(1));from forgeloop.cli import main;sys.exit(main(sys.argv[1:]))'
    return [sys.executable, '-c', code, str(Path(engine).parent)]


def cli_argv(*args, root=None):
    """Command that runs a ForgeLoop CLI command for a project: its own launcher if present (pinned version)."""
    root = Path(root or ROOT)
    fl = root / '.forgeloop/fl.py'
    if fl.is_file() and root.resolve() != ROOT.resolve():
        return [sys.executable, str(fl), *args]
    return [*boot_argv(), *args]


def cli_env(root=None):
    return {**os.environ, 'FORGELOOP_PROJECT': str(Path(root or ROOT))}

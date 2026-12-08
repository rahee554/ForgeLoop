"""Machine-wide `forgeloop` command (~/.forgeloop/bin): inside a 0.6+ project it defers to the project's own
.forgeloop/fl.py (its pinned version); elsewhere it runs the engine named in engines/current.txt."""
import os, runpy, sys
from pathlib import Path

HOME = Path(__file__).resolve().parents[1]
os.environ.setdefault('FORGELOOP_HOME', str(HOME))
cwd = Path.cwd().resolve()
for d in (cwd, *cwd.parents):
    fl = d / '.forgeloop/fl.py'
    if fl.is_file() and not os.environ.get('FORGELOOP_GLOBAL'):
        sys.argv[0] = str(fl)
        runpy.run_path(str(fl), run_name='__main__')
        raise SystemExit(0)
cur = (HOME / 'engines/current.txt').read_text(encoding='utf-8').strip() if (HOME / 'engines/current.txt').is_file() else ''
engine = HOME / 'engines' / cur / 'forgeloop'
if not (engine / 'cli.py').is_file():
    sys.exit('No ForgeLoop engine installed in ' + str(HOME / 'engines') + ': run `forgeloop.cmd setup` from the ForgeLoop repo.')
sys.path.insert(0, str(engine.parent))
from forgeloop.cli import main
sys.exit(main(sys.argv[1:]))

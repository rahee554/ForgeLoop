"""ForgeLoop launcher: runs the engine version this project pins (.forgeloop/VERSION). Standard library only.

Engine order: .forgeloop/engine/forgeloop (vendored), $FORGELOOP_HOME|~/.forgeloop/engines/<pin>/forgeloop,
the newest installed engine with the same major.minor, then an importable `forgeloop` package.
"""
import os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIN = (HERE / 'VERSION').read_text(encoding='utf-8').strip() if (HERE / 'VERSION').is_file() else ''
ENGINES = Path(os.environ.get('FORGELOOP_HOME') or Path.home() / '.forgeloop') / 'engines'


def vt(v):
    try:
        return tuple(int(x) for x in v.split('.')[:3])
    except ValueError:
        return ()


engine = next((e for e in [HERE / 'engine/forgeloop'] + [ENGINES / PIN / 'forgeloop'] * bool(PIN) if (e / 'cli.py').is_file()), None)
if engine is None and vt(PIN):
    found = [e for e in ENGINES.glob('*/forgeloop') if (e / 'cli.py').is_file() and vt(e.parent.name)[:1] == vt(PIN)[:1]]
    same = [e for e in found if vt(e.parent.name)[:2] == vt(PIN)[:2]]  # same major.minor first, else the newest of the same major
    engine = max(same or found, key=lambda e: vt(e.parent.name), default=None)
    if engine:
        print(f'ForgeLoop {PIN} is not installed; using {engine.parent.name}.' + ('' if same else ' Run `python .forgeloop/fl.py update apply` to move this project to it.'), file=sys.stderr)
if engine:
    sys.path.insert(0, str(engine.parent))
os.environ['FORGELOOP_PROJECT'] = str(HERE.parent)
try:
    from forgeloop.cli import main
except ImportError:
    sys.exit(f'ForgeLoop: no engine found for {PIN or "(no .forgeloop/VERSION)"} (it is not installed). Install it once per machine: '
             'clone the ForgeLoop repo and run `forgeloop.cmd setup` (or `python -m forgeloop setup` with src on PYTHONPATH); '
             'on CI, commit a vendored engine with `fl.py vendor`.')
sys.exit(main(sys.argv[1:]))

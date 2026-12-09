"""Open this project's dashboard.

Default: one hub port for every project (http://127.0.0.1:8765/p/<key>/). The hub starts each project's own
server on a private port when it is first opened.
  --internal / --port N   run only this project's server (used by the hub, tests and scripts)
"""
import runpy, sys
from pathlib import Path
F = Path(__file__).resolve().parents[1]
args = sys.argv[1:]
if '-h' in args or '--help' in args:
    print(__doc__.strip() + '\n  --host H       bind address (default 127.0.0.1; any other host requires the token printed at start)\n  --no-browser   do not open a browser')
    raise SystemExit(0)
if '--internal' in args or ('--port' in args and '--host' not in args):
    sys.argv = [sys.argv[0]] + [a for a in args if a != '--internal'] + (['--no-browser'] if '--internal' in args and '--no-browser' not in args else [])
    runpy.run_path(str(F / 'dashboard/server.py'), run_name='__main__')
else:
    sys.path[:0] = [str(F / 'scripts'), str(F / 'core'), str(F / 'dashboard')]
    import registry, hub
    from project import read, ROOT, load, ENV
    pj = read()['project']
    registry.register(ROOT, pj.get('name') if pj.get('onboarded') else ROOT.name)
    port = int(args[args.index('--port') + 1]) if '--port' in args else load(ENV)['dashboard'].get('preferred_port', 8765)
    host = args[args.index('--host') + 1] if '--host' in args and args.index('--host') + 1 < len(args) else '127.0.0.1'
    raise SystemExit(hub.main(ROOT, port, browser='--no-browser' not in args, host=host))

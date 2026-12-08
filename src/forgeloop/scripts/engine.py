"""Engine installs.

  setup     copy this engine to $FORGELOOP_HOME|~/.forgeloop/engines/<VERSION>/forgeloop, mark it current and write
            ~/.forgeloop/bin/forgeloop(.cmd). Versions sit side by side; projects pick theirs via .forgeloop/fl.py.
  vendor    copy this engine into the project's .forgeloop/engine/forgeloop (CI, cloud agents, no global install)
  version   engine version and path, project pin
"""
import json, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from forgeloop.paths import ENGINE, VERSION, ROOT, P, home, is_project

IGNORE = shutil.ignore_patterns('__pycache__', '*.pyc')


def copy_engine(target):
    target = Path(target)
    if target.resolve() == ENGINE:
        return target
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(ENGINE, target, ignore=IGNORE)
    return target


def setup():
    h = home(); dest = h / 'engines' / VERSION / 'forgeloop'
    copy_engine(dest)
    src = ENGINE.parent.parent if ENGINE.parent.name == 'src' and (ENGINE.parent.parent / 'pyproject.toml').is_file() else None
    if src:
        try:
            remote = subprocess.run(['git', '-C', str(src), 'remote', 'get-url', 'origin'], capture_output=True, text=True, timeout=10).stdout.strip() or None
        except (OSError, subprocess.SubprocessError):
            remote = None
        (dest.parent / 'source.json').write_text(json.dumps({'source': str(src.resolve()), 'repo': remote, 'version': VERSION}, indent=2) + '\n', encoding='utf-8')
    (h / 'engines/current.txt').write_text(VERSION + '\n', encoding='utf-8')
    b = h / 'bin'; b.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ENGINE / 'launcher/global.py', b / 'forgeloop.py')
    (b / 'forgeloop.cmd').write_text('@echo off\r\npython "%~dp0forgeloop.py" %*\r\nexit /b %errorlevel%\r\n', encoding='utf-8')
    sh = b / 'forgeloop'; sh.write_text('#!/bin/sh\nexec python3 "$(dirname "$0")/forgeloop.py" "$@"\n', encoding='utf-8', newline='\n')
    try:
        sh.chmod(0o755)
    except OSError:
        pass
    installed = sorted(p.parent.name for p in (h / 'engines').glob('*/forgeloop') if (p / 'cli.py').is_file())
    return {'engine': str(dest), 'version': VERSION, 'current': VERSION, 'installed': installed, 'bin': str(b),
            'next': f'add {b} to PATH, then: forgeloop install <project> --apply'}


def vendor():
    if not is_project(ROOT):
        sys.exit('Not a ForgeLoop project: ' + str(ROOT))
    dest = copy_engine(P / 'engine/forgeloop')
    return {'vendored': str(dest.relative_to(ROOT)), 'version': VERSION,
            'note': '.forgeloop/fl.py prefers this copy; commit it for CI, delete it to use the global engine again'}


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'version'
    if cmd == 'setup':
        out = setup()
    elif cmd == 'vendor':
        out = vendor()
    elif cmd == 'version':
        pin = (P / 'VERSION').read_text(encoding='utf-8').strip() if (P / 'VERSION').is_file() else None
        out = {'engine': VERSION, 'engine_path': str(ENGINE), 'project': str(ROOT) if is_project(ROOT) else None, 'pinned': pin}
    else:
        sys.exit(__doc__)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

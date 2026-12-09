"""Engine installs.

  setup [--path] [--prune]  copy this engine to $FORGELOOP_HOME|~/.forgeloop/engines/<VERSION>/forgeloop, mark it current and write
            ~/.forgeloop/bin/forgeloop(.cmd). Versions sit side by side; projects pick theirs via .forgeloop/fl.py.
            --path also adds the bin folder to your user PATH (Windows: user-level registry PATH); otherwise it prints how.
            --prune then deletes engines/<version> dirs that no registered project pins (.forgeloop/VERSION of every registry
            entry whose folder still exists). Kept always: pinned, current, just installed, running engine; vendored projects
            still count as pinning. Output lists "pruned" and "kept" (with reasons). Nothing outside engines/<version> is touched.
  vendor          copy this engine into the project's .forgeloop/engine/forgeloop (CI, cloud agents, no global install)
  version         engine version and path, project pin
"""
import json, os, shutil, subprocess, sys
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


def on_path(b):
    return os.path.normcase(str(b)) in [os.path.normcase(p.rstrip('\\/')) for p in os.environ.get('PATH', '').split(os.pathsep) if p]


def add_to_path(b):
    """Add the bin folder to the user's PATH. Windows: HKCU\\Environment (user level, never the machine PATH). Elsewhere: print only."""
    if os.name != 'nt':
        return f'Add to your shell profile: export PATH="{b}:$PATH"'
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment', 0, winreg.KEY_READ | winreg.KEY_WRITE) as k:
        try:
            cur, kind = winreg.QueryValueEx(k, 'Path')
        except FileNotFoundError:
            cur, kind = '', winreg.REG_EXPAND_SZ
        parts = [p for p in cur.split(';') if p]
        if os.path.normcase(str(b)) in [os.path.normcase(p.rstrip('\\')) for p in parts]:
            return 'Already on your user PATH. Open a new terminal if `forgeloop` is not found yet.'
        winreg.SetValueEx(k, 'Path', 0, kind, ';'.join(parts + [str(b)]))
    try:  # tell running programs (Explorer, new terminals) the environment changed
        import ctypes
        ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x1A, 0, 'Environment', 2, 3000, ctypes.byref(ctypes.c_ulong()))
    except Exception:
        pass
    return 'Added to your user PATH. Open a new terminal to use `forgeloop`.'


def prune(h, keep_now):
    """Delete installed engines/<version> dirs that no registered project pins. Always keeps pinned, current and just-installed
    versions (and the engine running this code). Vendored projects still count as pinning: when unsure, keep."""
    from forgeloop.core import registry
    eng = (h / 'engines').resolve()
    why = {keep_now: ['just installed']}
    cur = (h / 'engines/current.txt').read_text(encoding='utf-8').strip() if (h / 'engines/current.txt').is_file() else ''
    if cur:
        why.setdefault(cur, []).append('current')
    for root in registry._load():
        if not Path(root, '.forgeloop').is_dir():
            continue  # folder gone: does not pin
        try:
            pin = Path(root, '.forgeloop/VERSION').read_text(encoding='utf-8').strip()
        except OSError:
            continue
        if pin:
            why.setdefault(pin, []).append('pinned by ' + str(root) + (' (vendored too)' if Path(root, '.forgeloop/engine').is_dir() else ''))
    pruned, kept = [], []
    for d in sorted(eng.iterdir()) if eng.is_dir() else []:
        if d.is_symlink() or not d.is_dir() or not (d / 'forgeloop/cli.py').is_file():
            continue  # not an engine install: never touch
        reasons = list(why.get(d.name, []))
        if ENGINE.is_relative_to(d.resolve()):
            reasons.append('running engine')
        if reasons:
            kept.append({'version': d.name, 'reasons': reasons})
        elif d.resolve().parent == eng:
            shutil.rmtree(d)
            pruned.append(d.name)
    return {'pruned': pruned, 'kept': kept}


def setup(add_path=False, do_prune=False):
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
    out = {'engine': str(dest), 'version': VERSION, 'current': VERSION, 'installed': installed, 'bin': str(b), 'on_path': on_path(b)}
    if do_prune:
        out.update(prune(h, VERSION))
        out['installed'] = sorted(p.parent.name for p in (h / 'engines').glob('*/forgeloop') if (p / 'cli.py').is_file())
    if add_path:
        out['path'] = add_to_path(b)
        out['next'] = 'forgeloop install <project> --apply (in a new terminal)'
    elif out['on_path']:
        out['next'] = 'forgeloop install <project> --apply'
    else:
        how = f'add {b} under Environment Variables > User > Path' if os.name == 'nt' else f'export PATH="{b}:$PATH"'
        out['next'] = f'{b} is not on PATH. Re-run setup with --path to add it to your user PATH, or {how}. Then: forgeloop install <project> --apply'
    return out


def vendor():
    if not is_project(ROOT):
        sys.exit('Not a ForgeLoop project: ' + str(ROOT))
    dest = copy_engine(P / 'engine/forgeloop')
    return {'vendored': str(dest.relative_to(ROOT)), 'version': VERSION,
            'note': '.forgeloop/fl.py prefers this copy; commit it for CI, delete it to use the global engine again'}


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'version'
    if cmd == 'setup':
        out = setup('--path' in sys.argv[2:], '--prune' in sys.argv[2:])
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

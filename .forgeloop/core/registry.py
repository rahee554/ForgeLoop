"""Per-user registry of ForgeLoop projects, so one person can run many projects side by side.

Stored at ~/.forgeloop/projects.json (override with FORGELOOP_HOME). Each project keeps its
own plan, state and dashboard port; the registry only stores root, name, URL and last-seen time.
"""
import json, os, time, socket, tempfile
from pathlib import Path
from urllib.parse import urlsplit

HOME = Path(os.environ.get('FORGELOOP_HOME') or Path.home() / '.forgeloop')
FILE = HOME / 'projects.json'


def _load():
    try:
        data = json.loads(FILE.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(data):
    HOME.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=HOME, prefix='.projects-', suffix='.json')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, FILE)


def register(root, name, url=None):
    data = _load()
    key = str(Path(root).resolve())
    entry = data.get(key, {})
    entry.update(name=name, seen=time.time())
    if url is not None:
        entry['url'] = url
    data[key] = entry
    try:
        _save(data)
    except OSError:
        pass  # registry is a convenience; never break the dashboard over it


def _listening(url, root=None):
    """True only if a dashboard answers on url and, when root is given, it is that project's dashboard."""
    try:
        parts = urlsplit(url)
        with socket.create_connection((parts.hostname, parts.port), timeout=0.15):
            pass
    except (OSError, ValueError, TypeError):
        return False
    if root is None:
        return True
    try:
        import urllib.request
        with urllib.request.urlopen(url.rstrip('/') + '/api/identity', timeout=0.5) as r:
            got = json.loads(r.read().decode('utf-8')).get('root')
        return bool(got) and str(Path(got).resolve()).casefold() == str(Path(root).resolve()).casefold()
    except Exception:
        return False


def projects(current=None):
    out = []
    cur = str(Path(current).resolve()) if current else None
    for root, e in _load().items():
        exists = Path(root, '.forgeloop').is_dir()
        if not exists:
            continue  # folder gone (deleted or a temp test project); `projects.py --prune` removes it for good
        url = e.get('url')
        out.append({'root': root, 'name': e.get('name') or Path(root).name, 'url': url,
                    'online': bool(url) and _listening(url, root), 'exists': exists,
                    'current': root == cur, 'seen': e.get('seen', 0)})
    out.sort(key=lambda x: (not x['current'], not x['online'], -x['seen']))
    return out


def forget(root):
    data = _load()
    if data.pop(str(Path(root).resolve()), None) is not None:
        _save(data)
        return True
    return False

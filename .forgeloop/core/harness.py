"""Which files ForgeLoop manages in a project, and the install record used for safe updates.

.forgeloop/source.json     where this copy came from: source path, git remote, version, dates
.forgeloop/installed.json  sha256 of every managed file as installed; a file whose hash differs was edited by the project
"""
import hashlib, json, subprocess, time
from pathlib import Path

# Project-owned: never overwritten by an update.
PROJECT_OWNED = {'.forgeloop/config/environment.json', '.claude/settings.json', '.claude/settings.local.json',
                 '.claude/settings.backup.json', 'AGENTS.md', '.forgeloop/source.json', '.forgeloop/installed.json'}
SKIP_DIRS = {'runtime', 'logs', 'backups', 'archive', 'artifacts', 'project'}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def version(root):
    try:
        return (Path(root) / '.forgeloop/VERSION').read_text(encoding='utf-8').strip()
    except OSError:
        return ''


def vtuple(v):
    try:
        return tuple(int(x) for x in v.lstrip('v').split('.')[:3])
    except ValueError:
        return (0,)


def managed(src_root, agents=None, skills=None):
    """Relative paths of harness files in src_root. agents/skills: names to include (None = all)."""
    src_root = Path(src_root)
    out = []
    for src in sorted(src_root.rglob('*')):
        rel = src.relative_to(src_root); parts = rel.parts
        if parts[0] not in ('.forgeloop', '.claude', 'forgeloop.cmd', 'AGENTS.md') or not src.is_file() or src.is_symlink():
            continue
        if '__pycache__' in parts or src.suffix == '.pyc':
            continue
        if parts[0] == '.forgeloop' and len(parts) > 1 and parts[1] in SKIP_DIRS:
            continue
        if parts[0] == '.forgeloop' and len(parts) > 2 and parts[1] == 'docs' and parts[2] == 'project':
            continue  # project-written docs
        if len(parts) > 2 and parts[0] == '.claude' and parts[1] == 'agents' and agents is not None and src.stem not in agents:
            continue
        if len(parts) > 2 and parts[0] == '.claude' and parts[1] == 'skills' and skills is not None and parts[2] not in skills:
            continue
        out.append(rel.as_posix())
    return out


def git_remote(src_root):
    try:
        r = subprocess.run(['git', '-C', str(src_root), 'remote', 'get-url', 'origin'], capture_output=True, text=True, timeout=10)
        return r.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def record(dest, src_root, files):
    """Write source.json and installed.json after an install or update. files: rel paths now matching the source."""
    dest = Path(dest); src_root = Path(src_root)
    prev = load_json(dest / '.forgeloop/installed.json') or {}
    hashes = {**prev.get('files', {}), **{rel: sha(dest / rel) for rel in files if (dest / rel).is_file()}}
    hashes = {k: v for k, v in hashes.items() if (dest / k).is_file()}
    # Catalog core agents/skills the project does not have were removed on purpose: updates never re-add them.
    cat = load_json(src_root / '.forgeloop/templates/catalog.json') or {}
    declined = sorted(set(prev.get('declined', [])) |
                      {'agents/' + a for a in cat.get('agents', {}).get('core', []) if not (dest / '.claude/agents' / (a + '.md')).is_file()} |
                      {'skills/' + s for s in cat.get('skills', {}).get('core', []) if not (dest / '.claude/skills' / s).is_dir()})
    write_json(dest / '.forgeloop/installed.json', {'version': version(src_root), 'files': hashes, 'declined': declined})
    old = load_json(dest / '.forgeloop/source.json') or {}
    write_json(dest / '.forgeloop/source.json', {'source': str(src_root.resolve()), 'repo': git_remote(src_root) or old.get('repo'),
                                                 'version': version(src_root), 'installed_at': old.get('installed_at') or time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                                                 'updated_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())})


def load_json(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def write_json(p, data):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp'); tmp.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8'); tmp.replace(p)

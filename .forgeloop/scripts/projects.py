"""List or prune the ForgeLoop projects registered on this machine.

  python .forgeloop/scripts/projects.py            # list projects and dashboard status
  python .forgeloop/scripts/projects.py --prune    # forget projects whose folder is gone
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from registry import projects, forget


def main() -> int:
    items = projects(Path(__file__).resolve().parents[2])
    if '--prune' in sys.argv[1:]:
        import registry
        gone = [r for r in registry._load() if not Path(r, '.forgeloop').is_dir()]
        for root in gone:
            forget(root)
        print(json.dumps({'pruned': gone}))
        return 0
    print(json.dumps(items, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

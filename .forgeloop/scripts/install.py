"""Preview/install only managed files; explicit upgrade archives unchanged legacy files."""
import argparse,hashlib,json,shutil,sys,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
F=ROOT/'.forgeloop'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def safe(dest,rel):
    return not any((dest/Path(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1))
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('destination');ap.add_argument('--apply',action='store_true');ap.add_argument('--upgrade-v01',action='store_true');a=ap.parse_args();dest=Path(a.destination).resolve()
    if dest==ROOT or not dest.is_dir():sys.exit('Choose a different existing project directory')
    baseline=json.loads((F/'templates/legacy-v0.1.0-hashes.json').read_text());legacy=dest/'.claude/.project';has_old=legacy.exists();conflicts=[];merge=[];actions=[];retire=[];preserve=[]
    if has_old and not a.upgrade_v01:sys.exit('Legacy installation detected. Stop Claude/dashboard and preview with --upgrade-v01.')
    if a.upgrade_v01 and not has_old:sys.exit('No v0.1.0 project found.')
    if a.upgrade_v01:
        oldplan=legacy/'state/plan.json';oldenv=dest/'.claude/environment.json'
        if not oldplan.is_file() or not oldenv.is_file():sys.exit('Missing legacy plan or environment.')
        old=json.loads(oldplan.read_text());env=json.loads(oldenv.read_text());
        if any(t.get('status')=='running' for t in old.get('tasks',{}).values()):sys.exit('Stop/recover running tasks before migrating.')
        if (legacy/'state/plan.lock').exists():sys.exit('Legacy state is locked.')
        if env.get('mode')=='dev':sys.exit('Switch legacy project to standard mode first, then upgrade.')
        for p in (legacy,oldenv):
            if not safe(dest,p.relative_to(dest)):sys.exit('Legacy symlink refused.')
        if (dest/'.forgeloop').exists():sys.exit('Existing .forgeloop directory: resolve manually before upgrade.')
    for src in sorted(ROOT.rglob('*')):
        rel=src.relative_to(ROOT);parts=rel.parts
        if parts[0] not in ('.forgeloop','.claude','forgeloop.cmd','AGENTS.md') or not src.is_file() or src.is_symlink() or '__pycache__' in parts or src.suffix=='.pyc':continue
        if parts[0]=='.forgeloop' and parts[1] in ('runtime','logs','backups','archive','artifacts'):continue
        if rel.as_posix() in ('.claude/settings.local.json','.claude/settings.backup.json'):continue
        target=dest/rel
        if not safe(dest,rel):conflicts.append(str(rel)+' (symlink)');continue
        if target.exists():
            if target.is_file() and sha(target)==sha(src):continue
            if rel.as_posix()=='AGENTS.md' and target.is_file():
                # Never overwrite a user's AGENTS.md: stage ours for a reviewed merge (project-migrate).
                merge.append('AGENTS.md -> merge .forgeloop/AGENTS.forgeloop.md');actions.append((src,dest/'.forgeloop/AGENTS.forgeloop.md'));continue
            if a.upgrade_v01 and target.is_file() and baseline.get(rel.as_posix())==sha(target):pass
            else:conflicts.append(str(rel));continue
        actions.append((src,target))
    if a.upgrade_v01:
        # Preserve state, logs and backups; only retire unchanged known legacy assets.
        for name in ['CLAUDE.md','project-dashboard.cmd','project-dashboard.sh','project-claude.cmd','project-claude.sh','project-setup.cmd','install.py','.claude/hooks/lifecycle.py','.claude/hooks/README.md','.claude/environment.json']:
            p=dest/name
            if not p.exists():continue
            if not safe(dest,Path(name)):conflicts.append(name+' (symlink)');continue
            if name=='.claude/environment.json' or p.is_file() and baseline.get(name)==sha(p):retire.append(p)
            else:preserve.append(name)
        # A modified root contract must be explicitly merged; don't shadow it.
        if 'CLAUDE.md' in preserve:conflicts.append('CLAUDE.md (merge existing instructions first)')
    print(json.dumps({'apply':a.apply,'files_to_install':len(actions),'conflicts':conflicts,'legacy_retire':[str(p.relative_to(dest)) for p in retire],'legacy_preserve':preserve,'merge_required':merge},indent=2))
    if conflicts:return 2
    if not a.apply:return 0
    archive=dest/'.forgeloop/archive'/('upgrade-'+uuid.uuid4().hex)
    if a.upgrade_v01:
        for p in [legacy,*retire,*[t for _,t in actions if t.exists()]]:
            out=archive/p.relative_to(dest);out.parent.mkdir(parents=True,exist_ok=True)
            if p.is_dir():shutil.copytree(p,out,symlinks=True,dirs_exist_ok=True)
            else:shutil.copy2(p,out)
    for src,target in actions:target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
    if a.upgrade_v01:
        target=dest/'.forgeloop';shutil.copy2(oldplan,target/'project/plan.json');shutil.copy2(oldenv,target/'config/environment.json')
        if (legacy/'backups').is_dir():shutil.copytree(legacy/'backups',target/'backups',dirs_exist_ok=True,symlinks=True)
        if (legacy/'local').is_dir():shutil.copytree(legacy/'local',target/'archive',dirs_exist_ok=True,symlinks=True)
        if (dest/'.log').is_dir() and not (dest/'.log').is_symlink():shutil.copytree(dest/'.log',target/'logs',dirs_exist_ok=True,symlinks=True)
        # All legacy files including customized project-only artifacts are kept in archive.
        shutil.rmtree(legacy)
        for p in retire:p.unlink()
        print('Legacy archive: '+str(archive.relative_to(dest)))
    print('Installed. Review Claude settings and run forgeloop.cmd doctor. Existing user files were not overwritten without a verified legacy match.');return 0
if __name__=='__main__':raise SystemExit(main())

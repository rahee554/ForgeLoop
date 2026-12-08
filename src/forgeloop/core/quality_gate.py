"""Task test registry, real execution, scoped snapshots, commits and log retention."""
import argparse, datetime, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, uuid
from pathlib import Path
from project import ROOT,P,ENV,read,transaction,event,require,load,atomic,now,ID
LOG=P/'logs'; BACK=P/'backups'
def git(*args):
    p=subprocess.run(['git',*args],cwd=ROOT,capture_output=True,text=True,check=False)
    require(p.returncode==0,'Git failed: '+p.stderr.strip());return p.stdout.strip()
def scoped(value):
    p=Path(value); require(not p.is_absolute() and p.parts and '..' not in p.parts,'Use an explicit relative file path')
    q=ROOT/p;require(q.resolve().is_relative_to(ROOT.resolve()),'Path escapes repository')
    require(not any((ROOT/Path(*p.parts[:i])).is_symlink() for i in range(1,len(p.parts)+1)),'Symlink not supported')
    require(p.parts[0] not in ('.git','.log') and not any(p.as_posix().startswith('.forgeloop/'+d) for d in ('backups','runtime','logs','archive','artifacts')),'Protected path')
    require(p.name!='.env' and not p.name.startswith('.env.') and p.suffix.lower() not in ('.pem','.key','.pfx'),'Sensitive file excluded');return q

def digest(paths):
    h=hashlib.sha256()
    for path in sorted(set(paths)):
        q=scoped(path);h.update(path.encode());require(not q.is_dir(),'Use explicit files for test fingerprints')
        if q.is_file():h.update(q.read_bytes())
        else:h.update(b'\x00missing')
    return h.hexdigest()
def assert_test_gate(s,t):
    require(not any(t['id'] in f['tasks'] and f['status'] not in ('verified','dismissed') for f in s['findings'].values()),'Unresolved findings require triage/verification')
    tests=[x for x in s['tests'].values() if t['id'] in x['tasks'] and x['required']]
    if load(ENV)['testing']['require_registered_test']:require(tests,'No required test registered')
    for x in tests:
        require(x['runs'] and x['runs'][-1]['status']=='pass','Required test not passing: '+x['id'])
        run=x['runs'][-1];require(run['fingerprint']==digest(x['paths']),'Test stale: '+x['id'])
        # Every required test must run after the latest submitted evidence or task claim is not sufficient.
        require(run['at']>=t.get('started_at',''),'Test predates task claim: '+x['id'])
def register(s,x):
    require(ID.fullmatch(x['id']),'Invalid test ID');require(x['id'] not in s['tests'],'Duplicate test')
    require(x['tasks'] and all(t in s['tasks'] for t in x['tasks']),'Unknown linked task')
    require(isinstance(x['argv'],list) and x['argv'] and all(isinstance(z,str) and z for z in x['argv']),'argv required')
    require(x['paths'] and all(isinstance(z,str) for z in x['paths']),'Explicit fingerprint files required');digest(x['paths'])
    s['tests'][x['id']]={**x,'required':x.get('required',True),'runs':[]};event(s,'test-register',test=x['id'])
def run_test(testid):
    x=read()['tests'][testid];fp=digest(x['paths']);LOG.mkdir(exist_ok=True);name='test-'+uuid.uuid4().hex+'.log';start=time.monotonic();status='fail';rc=None
    with (LOG/name).open('wb') as f:
        try:
            # Never run arbitrary test commands from dashboard. CLI invocation is intentional.
            result=subprocess.run(x['argv'],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=load(ENV)['testing']['timeout_seconds'],shell=False);rc=result.returncode;status='pass' if rc==0 else 'fail'
        except (OSError,subprocess.TimeoutExpired) as exc:f.write(('\n'+type(exc).__name__).encode());status='error'
    if fp!=digest(x['paths']):status='stale'
    run={'id':name.removesuffix('.log'),'at':now(),'status':status,'exit_code':rc,'seconds':round(time.monotonic()-start,3),'fingerprint':fp,'log':name}
    with transaction() as s:
        s['tests'][testid]['runs'].append(run);event(s,'test-run',test=testid,status=status,run=run['id'])
        if status!='pass':
            import lessons;lessons.capture(f"Test {testid} {status} (exit {rc}); see log {name}",'testing',tags='test,'+testid.lower(),task=x['tasks'][0],kind='failed',confidence=0.4,days=45)
            from findings import record
            record(s,title='Test did not pass: '+testid,evidence=f'{status}; exit={rc}; log={name}',tasks=x['tasks'],source='test:'+testid,severity='medium',run_id=run['id'])
    return run

def snapshot(taskid,paths):
    t=read()['tasks'][taskid];require(t['status']=='running','Claim task before snapshot');require(paths,'Explicit files required');require(len(paths)==len(set(paths)),'Duplicate paths')
    for path in paths:require(any(a in ('.','*') or path==a or path.startswith(a.rstrip('/')+'/') for a in t['files']),'File not owned by task: '+path)
    backupid=taskid+'-'+uuid.uuid4().hex[:12];dest=BACK/backupid;dest.mkdir(parents=True);files=[]
    try:
        for path in paths:
            q=scoped(path);require(not q.is_dir(),'Snapshot explicit files, not directories');exists=q.is_file();files.append({'path':path,'existed':exists})
            if exists:
                out=dest/'files'/path;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(q,out)
        with transaction() as s:s['backups'][backupid]={'task':taskid,'files':files,'created':now(),'status':'retained'};event(s,'backup-create',taskid,backup=backupid)
    except BaseException:shutil.rmtree(dest);raise
    return backupid

def commit(ids,message):
    require(ids and len(ids)==len(set(ids)),'Unique tasks required');s=read();policy=load(ENV);require(policy['git']['commit_mode']!='manual','Manual commit policy');require(policy['git']['commit_mode']!='task' or len(ids)==1,'Task commit mode requires one task');require(not any(t['status']=='running' for t in s['tasks'].values()),'Wait for active writers before committing')
    paths=[]
    for k in ids:
        t=s['tasks'][k];require(t['status']=='done','Task not done: '+k);assert_test_gate(s,t)
        for b in s['backups'].values():
            if b['task']==k and b['status']=='retained':paths.extend(z['path'] for z in b['files'])
    paths=sorted(set(paths));require(paths,'No scoped backup manifests; explicit changed-file snapshot required');[scoped(p) for p in paths]
    require(not git('diff','--cached','--name-only'),'Existing staged changes; coordinator must preserve them')
    from maintenance import run as maintain
    if policy['maintenance']['before_commit']:maintain(force=True,precommit=True,protect=paths)
    # Add only existing paths or tracked deletions. Missing never-created files are excluded.
    paths=[p for p in paths if scoped(p).exists() or subprocess.run(['git','ls-files','--error-unmatch','--',p],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0]
    if len(paths)>policy['git'].get('max_commit_files',40):print(f'WARNING: commit touches {len(paths)} files; prefer smaller task-scoped commits',file=sys.stderr)
    require(paths,'No committable files');git('add','--',*paths);git('commit','-m',message,'--',*paths);sha=git('rev-parse','HEAD')
    with transaction() as s:s['commits'].append({'at':now(),'sha':sha,'tasks':ids,'message':message,'paths':paths});event(s,'commit',sha=sha)
    if policy['backups']['delete_after_verified_commit']:cleanup_backups()
    return sha

def cleanup_backups():
    removed=[]
    with transaction() as s:
        for bid,b in s['backups'].items():
            if b['status']!='retained':continue
            t=s['tasks'][b['task']]
            if t['status']!='done':continue
            commits=[c for c in s['commits'] if b['task'] in c['tasks'] and c['at']>=b['created']]
            if not commits:continue
            try:
                assert_test_gate(s,t);sha=commits[-1]['sha'];git('merge-base','--is-ancestor',sha,'HEAD')
                paths=[x['path'] for x in b['files']];require(set(paths)<=set(commits[-1]['paths']),'Backup includes files not in commit');require(not git('status','--porcelain','--',*paths),'Files changed after commit')
            except (ValueError,OSError):continue
            shutil.rmtree(BACK/bid,ignore_errors=False);b.update(status='deleted',deleted_at=now(),commit=sha);removed.append(bid);event(s,'backup-delete',b['task'],backup=bid)
    return removed

def clean_logs(apply=False):
    s=read();days=load(ENV)['logs']['retention_days'];cut=time.time()-days*86400;LOG.mkdir(exist_ok=True)
    keep={x['runs'][-1]['log'] for x in s['tests'].values() if x['runs']}; candidates=[]
    for q in LOG.iterdir():
        if q.is_symlink() or not q.is_file() or q.name in keep or not re.fullmatch(r'(test|activity|setup)-[a-zA-Z0-9-]+\.(log|json)',q.name):continue
        if q.stat().st_mtime<cut:
            candidates.append(q.name)
            if apply:q.unlink()
    scratch=P/'runtime/scratch'
    if scratch.is_dir():
        # Agent scratch (one-off reviews, punch lists, probe scripts) never reaches Git and expires like logs.
        for q in scratch.rglob('*'):
            if q.is_file() and not q.is_symlink() and q.stat().st_mtime<cut:
                candidates.append('scratch/'+q.relative_to(scratch).as_posix())
                if apply:q.unlink()
    return {'applied':apply,'files':candidates,'retention_days':days}
def main():
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest='cmd',required=True)
    for name,args in {'register':['file'],'run':['id'],'snapshot':['id','paths'],'commit':['ids','message'],'cleanup-backups':[],'clean-logs':[],'status':[]}.items():
        p=sub.add_parser(name)
        for k in args:p.add_argument(k,nargs='+' if k=='paths' else None)
        if name=='clean-logs':p.add_argument('--apply',action='store_true')
    x=a.parse_args()
    if x.cmd=='register':
        with transaction() as s:register(s,load(Path(x.file)))
        result={'ok':True}
    elif x.cmd=='run':result=run_test(x.id)
    elif x.cmd=='snapshot':result={'backup':snapshot(x.id,x.paths)}
    elif x.cmd=='commit':result={'sha':commit(x.ids.split(','),x.message)}
    elif x.cmd=='cleanup-backups':result=cleanup_backups()
    elif x.cmd=='clean-logs':result=clean_logs(x.apply)
    else:
        s=read();result={k:s[k] for k in ('tests','commits','backups')}
    print(json.dumps(result,indent=2));return 1 if x.cmd=='run' and result['status']!='pass' else 0
if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError,KeyError,TypeError) as e:print('ERROR: '+str(e),file=sys.stderr);sys.exit(1)

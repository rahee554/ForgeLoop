#!/usr/bin/env python3
"""Project OS: standard-library JSON store, transactional task/lease operations."""
import argparse, contextlib, datetime, json, os, re, secrets, sys, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = ROOT / '.forgeloop'; STATE = P / 'project' / 'plan.json'; ENV = P / 'config/environment.json'
ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$')
MODELS = ('haiku','sonnet','opus')
STATUSES = ('planned','running','blocked','review','done','cancelled')

def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def atomic(p, data):
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=p.parent, prefix='.tmp-')
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            json.dump(data,f,indent=2,ensure_ascii=False); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(name,p)
    finally:
        if os.path.exists(name): os.unlink(name)

def require(ok,msg):
    if not ok: raise ValueError(msg)

def initial(): return {'version':1,'revision':0,'project':{'name':'Unconfigured project','scope':'','stack':[],'onboarded':False},'tasks':{},'events':[],'decisions':[],'tests':{},'commits':[],'backups':{},'findings':{}}
def read():
    s=load(STATE) if STATE.exists() else initial()
    for key in ('tests','commits','backups','findings'):s.setdefault(key,initial()[key])
    for t in s['tasks'].values():t.setdefault('priority',50)
    return s
@contextlib.contextmanager
def transaction():
    # SQLite serializes writers and releases the lock automatically on process exit.
    import sqlite3
    db=P/'runtime/plan-lock.db';db.parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(db,timeout=15,isolation_level=None)
    try:
        conn.execute('BEGIN IMMEDIATE')
        s=read();yield s;validate(s);s['revision']+=1;atomic(STATE,s)
        conn.commit()
    finally:conn.close()

def event(s,action,task=None,**details):
    s['events'].append(dict(at=now(),action=action,task=task,**details))

def validate(s):
    ts=s['tasks']; visiting=set(); done=set()
    def visit(k):
        require(k not in visiting,'Dependency cycle: '+k)
        if k in done:return
        visiting.add(k)
        for d in ts[k]['deps']:
            require(d in ts,'Missing dependency: '+d); visit(d)
        visiting.remove(k); done.add(k)
    for k,t in ts.items():
        require(ID.fullmatch(k) and t['id']==k,'Invalid task ID')
        require(t['status'] in STATUSES,'Invalid status'); require(t['model'] in MODELS,'Invalid model')
        if t['status']=='done': require(all(ts[d]['status']=='done' for d in t['deps']),'Completed task has unfinished dependency')
        visit(k)

def task_from(x):
    require(isinstance(x,dict),'Task must be an object'); k=x['id']; require(isinstance(k,str) and ID.fullmatch(k),'Invalid ID')
    require(isinstance(x.get('title'),str) and x['title'].strip(),'Title required')
    require(x.get('risk','normal') in ('normal','high','critical'),'Invalid risk')
    require(x.get('model','sonnet') in MODELS,'Invalid model')
    for field in ('deps','acceptance','files'):
        require(isinstance(x.get(field,[]),list) and all(isinstance(z,str) and z.strip() for z in x.get(field,[])),field+' must be a string array')
    require(x.get('acceptance'),'Acceptance criteria required')
    require(x.get('files'),'Declare owned files or directories; use . for exclusive whole-project ownership')
    require(type(x.get('priority',50)) is int and 0<=x.get('priority',50)<=100,'Priority must be 0..100')
    return dict(id=k,title=x['title'],description=x.get('description',''),why=x.get('why',''),phase=x.get('phase','implementation'),deps=list(dict.fromkeys(x.get('deps',[]))),files=x.get('files',[]),acceptance=x['acceptance'],model=x.get('model','sonnet'),risk=x.get('risk','normal'),priority=x.get('priority',50),status='planned',owner=None,lease=None,evidence=[],reviews=[],blockers=[],updated=now())

def ready(s,t):return t['status']=='planned' and all(s['tasks'][d]['status']=='done' for d in t['deps'])
def active(s):return [t for t in s['tasks'].values() if t['status']=='running']
def capacity(s, model):
    c=load(ENV)['limits']; a=active(s)
    return len(a)<c['total'] and sum(t['model']==model for t in a)<c['models'][model]
def conflict(a,b):
    for x in a:
        for y in b:
            x=x.replace('\\','/').rstrip('/').casefold(); y=y.replace('\\','/').rstrip('/').casefold()
            if x==y or x.startswith(y+'/') or y.startswith(x+'/') or x in ('.','*') or y in ('.','*'):return True
    return False

def stats(s):
    ts=list(s['tasks'].values()); counts={k:sum(t['status']==k for t in ts) for k in STATUSES}
    return {'project':s['project'],'revision':s['revision'],'counts':counts,'ready':sum(ready(s,t) for t in ts),'waiting':sum(t['status']=='planned' and not ready(s,t) for t in ts),'active_models':{m:sum(t['model']==m for t in active(s)) for m in MODELS},'limits':load(ENV)['limits']}
def brief(s,t):return {k:t[k] for k in ('id','title','phase','model','risk','status','deps','files','acceptance','why','owner','blockers','priority')}
def scan():
    skip={'.git','.claude','.project','node_modules','vendor','target','dist','build','.venv','venv','__pycache__','.idea','.next','coverage'}
    signals={'Cargo.toml':'Rust','go.mod':'Go','composer.json':'PHP','artisan':'Laravel','package.json':'JavaScript/TypeScript','pyproject.toml':'Python','requirements.txt':'Python','pom.xml':'Java','build.gradle':'JVM','Dockerfile':'Docker','CMakeLists.txt':'C/C++','Gemfile':'Ruby','mix.exs':'Elixir','pubspec.yaml':'Flutter'}
    files=[]; stacks=set(); manifests=[]; count=0; truncated=False
    for base,dirs,names in os.walk(ROOT,followlinks=False):
        dirs[:]=sorted(d for d in dirs if d not in skip and not d.startswith('.') and not (Path(base)/d).is_symlink())
        for n in sorted(names):
            if n.startswith('.') or n.endswith(('.pem','.key','.pfx')):continue
            p=Path(base)/n
            if p.is_symlink():continue
            rel=p.relative_to(ROOT).as_posix();count+=1
            if len(files)<500:files.append(rel)
            if n in signals or n.endswith(('.sln','.csproj')):
                manifests.append(rel);stacks.add(signals.get(n,'.NET'))
            if count>=20000:truncated=True;break
        if truncated:break
    return {'stack':sorted(stacks),'manifests':manifests[:100],'sample_files':files,'files_scanned':count,'truncated':truncated or count>500}

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='cmd',required=True)
    def cmd(n,*args):
        a=sub.add_parser(n)
        for x in args:a.add_argument(x)
        return a
    cmd('priority','id','value');cmd('status');cmd('ready');cmd('scan');cmd('validate');cmd('list');cmd('show','id');cmd('onboard','file');cmd('import','file');cmd('decision','text');cmd('claim','id','owner');cmd('release','id','lease','reason');cmd('submit','id','lease','evidence');cmd('review','id','reviewer','verdict','evidence');cmd('complete','id');cmd('block','id','lease','reason');cmd('unblock','id','reason');cmd('recover','id','reason');cmd('attach-dep','id','dependency');cmd('reopen','id','reason');cmd('cancel','id','reason')
    a=p.parse_args(); c=a.cmd
    if c=='scan':result=scan()
    elif c in ('status','ready','list','show','validate'):
        s=read();validate(s)
        if c=='status':result=stats(s)
        elif c=='ready':result=[brief(s,t) for t in sorted(s['tasks'].values(),key=lambda z:(-z.get('priority',50),z['id'])) if ready(s,t) and capacity(s,t['model']) and not any(conflict(t['files'],r['files']) for r in active(s))]
        elif c=='list':result=[brief(s,t) for t in s['tasks'].values()]
        elif c=='show':result=s['tasks'][a.id]
        else:result={'valid':True,'revision':s['revision']}
    else:
        with transaction() as s:
            ts=s['tasks']; result={'ok':True}
            if c=='onboard':
                x=load(Path(a.file));require(isinstance(x.get('name'),str) and x['name'].strip() and isinstance(x.get('scope'),str) and x['scope'].strip(),'Name and scope required');s['project']={**x,'onboarded':True};event(s,c)
            elif c=='import':
                xs=load(Path(a.file));require(isinstance(xs,list),'Import a JSON array')
                for x in xs:
                    t=task_from(x);require(t['id'] not in ts,'Duplicate task: '+t['id']);ts[t['id']]=t
                event(s,c,count=len(xs));result['count']=len(xs)
            elif c=='decision':s['decisions'].append({'at':now(),'text':a.text});event(s,c)
            else:
                t=ts[a.id];status=t['status'];t['updated']=now()
                if c=='priority':
                    priority=int(a.value);require(0<=priority<=100,'Priority must be 0..100');t['priority']=priority
                elif c=='claim':
                    require(ready(s,t),'Task not ready');require(capacity(s,t['model']),'Model/total quota exhausted');require(not any(conflict(t['files'],r['files']) for r in active(s)),'File ownership conflict')
                    t.update(status='running',owner=a.owner,lease=secrets.token_hex(16),started_at=now());result['lease']=t['lease']
                elif c in ('release','submit','block'):
                    require(status=='running' and secrets.compare_digest(t['lease'],a.lease),'Invalid running lease')
                    if c=='submit':require(a.evidence.strip(),'Evidence required');t['evidence'].append({'at':now(),'text':a.evidence});t['reviews']=[];t['status']='review'
                    elif c=='block':t['blockers'].append({'at':now(),'reason':a.reason,'resolved':False});t['status']='blocked'
                    else:t['status']='planned'
                    t['lease']=None
                    if c=='release':t['owner']=None
                elif c=='review':
                    require(status=='review','Task not in review');require(a.reviewer!=t['owner'],'Owner cannot review own work');require(a.verdict in ('pass','fail') and a.evidence.strip(),'Review needs verdict and evidence');t['reviews'].append({'at':now(),'reviewer':a.reviewer,'verdict':a.verdict,'evidence':a.evidence})
                elif c=='complete':
                    require(status=='review' and t['evidence'],'Submit evidence first');latest={r['reviewer']:r for r in t['reviews']};needed=load(ENV)['review_quorum'][t['risk']];require(len(latest)>=needed and all(r['verdict']=='pass' for r in latest.values()),'Review quorum not met or failed review remains');require(all(ts[d]['status']=='done' for d in t['deps']),'Unfinished dependency');
                    from quality import assert_test_gate
                    assert_test_gate(s,t);t['status']='done'
                elif c=='unblock':
                    require(status=='blocked','Not blocked');require(all(ts[d]['status']=='done' for d in t['deps']),'Dependencies unfinished');
                    for b in t['blockers']:b.update(resolved=True,resolution=a.reason)
                    t.update(status='planned',owner=None)
                elif c=='recover':require(status=='running','Not running');t.update(status='planned',lease=None,owner=None)
                elif c=='attach-dep':require(status in ('planned','blocked'),'Only planned/blocked tasks can change deps');require(a.dependency in ts,'Unknown dependency');t['deps']=list(dict.fromkeys(t['deps']+[a.dependency]))
                elif c=='reopen':require(status=='review','Only review tasks may reopen');t.update(status='planned',owner=None,reviews=[])
                elif c=='cancel':require(status in ('planned','blocked'),'Only planned/blocked tasks may cancel');require(not any(a.id in z['deps'] and z['status']!='cancelled' for z in ts.values()),'Active dependent exists');t['status']='cancelled'
                event(s,c,a.id,actor=getattr(a,'owner',getattr(a,'reviewer',None)),reason=getattr(a,'reason',None));result['status']=t['status']
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,TypeError) as e:print('ERROR: '+str(e),file=sys.stderr);sys.exit(1)

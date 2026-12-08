"""Compact task context for agents: bounded JSON, no giant documents."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"core"))
from agent_manager import snapshot
from project import read,stats,ready,load,ENV,brief,scan,capacity,conflict,active
p=argparse.ArgumentParser();p.add_argument('query',choices=['next','task','blockers','testing','policy','tree','summary','findings','fixers','runs','changelog','agents','sessions']);p.add_argument('id',nargs='?');p.add_argument('--limit',type=int,default=10);a=p.parse_args();s=read();limit=max(1,min(a.limit,100));ts=s['tasks']
if a.query=='next':out=[brief(s,t) for t in sorted(ts.values(),key=lambda z:(-z['priority'],z['id'])) if ready(s,t) and capacity(s,t['model']) and not any(conflict(t['files'],r['files']) for r in active(s))][:limit]
elif a.query=='task':
    t=ts[a.id];out={'task':{k:v for k,v in t.items() if k!='lease'},'dependencies':[{k:ts[d][k] for k in ('id','title','status')} for d in t['deps']],'dependents':[x['id'] for x in ts.values() if a.id in x['deps']],'tests':[{k:v for k,v in x.items() if k!='runs'}|{'last':x['runs'][-1] if x['runs'] else None} for x in s['tests'].values() if a.id in x['tasks']]}
elif a.query=='blockers':out=[brief(s,t) for t in ts.values() if t['status']=='blocked'][:limit]
elif a.query=='testing':out=[{'id':x['id'],'tasks':x['tasks'],'required':x['required'],'last':x['runs'][-1] if x['runs'] else None} for x in s['tests'].values() if not a.id or a.id in x['tasks']][:limit]
elif a.query=='findings':out=[f for f in s['findings'].values() if (not a.id or a.id in f['tasks']) and f['status'] not in ('verified','dismissed')][:limit]
elif a.query=='fixers':out=[brief(s,t)|{'finding':t['finding']} for t in ts.values() if 'finding' in t][:limit]
elif a.query=='runs':out=sorted([{'test':t['id'],**r} for t in s['tests'].values() if not a.id or a.id==t['id'] for r in t['runs']],key=lambda r:r['at'],reverse=True)[:limit]
elif a.query=='changelog':out=[e for e in reversed(s['events']) if e['action'] in ('commit','complete','reopen','fix-planned','finding-verified','decision','settings-update')][:limit]
elif a.query in ('agents','sessions'):out=snapshot(limit)[a.query]
elif a.query=='policy':out=load(ENV)
elif a.query=='tree':out=scan();out['sample_files']=out['sample_files'][:limit]
else:out=stats(s)
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))

"""Generate real Claude settings from project policy; run before a new session."""
import argparse,json,sys
from project import ROOT,ENV,load,atomic,require
p=argparse.ArgumentParser();p.add_argument('--mode',choices=['standard','dev']);p.add_argument('--isolated',action='store_true');p.add_argument('--total',type=int);p.add_argument('--haiku',type=int);p.add_argument('--sonnet',type=int);p.add_argument('--opus',type=int);p.add_argument('--depth',type=int);p.add_argument('--teams',action='store_true');p.add_argument('--apply',action='store_true');a=p.parse_args()
try:
    e=load(ENV);l=e['limits'];
    if a.mode:e['mode']=a.mode
    if e['mode']=='dev':require(a.isolated,'Dev mode requires explicit --isolated confirmation; use a disposable VM/container')
    for m in ('haiku','sonnet','opus'):
        if getattr(a,m) is not None:l['models'][m]=getattr(a,m)
    if a.total is not None:l['total']=a.total
    if a.depth is not None:l['spawn_depth']=a.depth
    if a.teams:e['execution']['experimental_agent_teams']=True
    require(l['total']>0 and all(v>=0 for v in l['models'].values()) and sum(l['models'].values())>=l['total'],'Model quotas must cover positive total')
    require(1<=l['spawn_depth']<=3,'Depth must be 1..3')
    cfg=load(ROOT/'.forgeloop/integrations/claude/profiles'/f"{e['mode']}.json")
    cfg['env']={'CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS':str(l['total']),'CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH':str(l['spawn_depth']),'CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS':'1' if e['execution']['experimental_agent_teams'] else '0'}
    target=ROOT/'.claude/settings.json'
    if target.exists():
        current=load(target)
        permissions=current.get('permissions',{})
        for k in ('allow','ask','deny'):
            if k in permissions or k in cfg['permissions']:
                cfg['permissions'][k]=list(dict.fromkeys(permissions.get(k,[])+cfg['permissions'].get(k,[])))
        hooks=current.get('hooks',{})
        for k,v in hooks.items():
            extra=[h for h in v if not any('forgeloop/integrations/claude/hooks/' in x.get('command','') for x in h.get('hooks',[]))]
            cfg['hooks'][k]=extra+cfg['hooks'].get(k,[])
        cfg={**current,**cfg,'env':{**current.get('env',{}),**cfg['env']},'permissions':{**permissions,**cfg['permissions']}}
    if a.apply:
        if target.exists():atomic(ROOT/'.claude/settings.backup.json',load(target))
        atomic(ENV,e);atomic(target,cfg)
    print(json.dumps({'applied':a.apply,'policy':e,'settings':cfg},indent=2))
except (ValueError,OSError,KeyError) as exc:print(exc,file=sys.stderr);sys.exit(1)

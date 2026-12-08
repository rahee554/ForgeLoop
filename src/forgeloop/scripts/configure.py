"""Generate real Claude settings from project policy; run before a new session."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from project import ROOT,ENV,load,atomic,require
from forgeloop.paths import ENGINE
p=argparse.ArgumentParser();p.add_argument('--mode',choices=['standard','dev','autonomous']);p.add_argument('--isolated',action='store_true');p.add_argument('--total',type=int);p.add_argument('--haiku',type=int);p.add_argument('--sonnet',type=int);p.add_argument('--opus',type=int);p.add_argument('--depth',type=int);p.add_argument('--teams',action='store_true');p.add_argument('--apply',action='store_true');a=p.parse_args()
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
    auto=e['mode']=='autonomous'
    if auto:
        import autonomy
        miss=[n for n in autonomy.REQUIRED if n not in autonomy.granted(e)]
        require(not miss,'Autonomous mode needs the owner grants first: python .forgeloop/fl.py autonomy request, then grant '+' '.join(miss))
    cfg=load(ENGINE/'integrations/claude/profiles'/f"{'standard' if auto else e['mode']}.json")
    if auto:cfg['permissions']=autonomy.permissions(e)
    cfg['env']={'CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS':str(l['total']),'CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH':str(l['spawn_depth']),'CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS':'1' if e['execution']['experimental_agent_teams'] else '0'}
    target=ROOT/'.claude/settings.json'
    if target.exists():
        current=load(target)
        permissions=current.get('permissions',{})
        for k in ('allow','ask','deny'):
            if auto and k=='ask':cfg['permissions']['ask']=[];continue  # autonomous: nothing is asked, ungranted is denied
            if k in permissions or k in cfg['permissions']:
                cfg['permissions'][k]=list(dict.fromkeys(permissions.get(k,[])+cfg['permissions'].get(k,[])))
        hooks=current.get('hooks',{})
        ours=lambda c:'forgeloop/integrations/claude/hooks/' in c or '.forgeloop/fl.py" hook' in c
        # The ForgeLoop source repo runs its hooks from src/ (forgeloop/__main__.py hook ...): keep those, add none.
        dev=any('forgeloop/__main__.py" hook' in x.get('command','') for v in hooks.values() for h in v for x in h.get('hooks',[]))
        if dev:cfg['hooks']={}
        for k,v in hooks.items():
            extra=[h for h in v if not any(ours(x.get('command','')) for x in h.get('hooks',[]))]
            cfg['hooks'][k]=extra+cfg['hooks'].get(k,[])
        for k in ('allow','ask','deny'):
            if k in cfg['permissions']:cfg['permissions'][k]=[r for r in cfg['permissions'][k] if '.forgeloop/scripts/' not in r]  # 0.5 paths
        cfg={**current,**cfg,'env':{**current.get('env',{}),**cfg['env']},'permissions':{**permissions,**cfg['permissions']}}
    P=cfg['permissions']
    if auto:
        lift={r for n,rs in autonomy.DENY_UNLESS.items() if n in autonomy.granted(e) for r in rs}
        P['deny']=[r for r in P.get('deny',[]) if r not in lift];P['defaultMode']='acceptEdits'
    else:
        # leaving autonomous mode: drop its blanket allows so prompts come back
        P['allow']=[r for r in P.get('allow',[]) if r not in ('Bash','PowerShell','Edit','Write','NotebookEdit','Agent','Task','WebFetch')]
        if P.get('defaultMode')=='acceptEdits':P['defaultMode']='default'
    try:mcp_ok='forgeloop' in (load(ROOT/'.mcp.json').get('mcpServers') or {})
    except (OSError,ValueError):mcp_ok=False
    if mcp_ok:cfg['enabledMcpjsonServers']=list(dict.fromkeys([*cfg.get('enabledMcpjsonServers',[]),'forgeloop']))  # approve the project's own server without a prompt
    if auto:cfg['env']['FORGELOOP_MODE']='autonomous'
    else:cfg['env'].pop('FORGELOOP_MODE',None)
    if a.apply:
        if target.exists():atomic(ROOT/'.claude/settings.backup.json',load(target))
        atomic(ENV,e);atomic(target,cfg)
    print(json.dumps({'applied':a.apply,'policy':e,'settings':cfg},indent=2))
except (ValueError,OSError,KeyError) as exc:print(exc,file=sys.stderr);sys.exit(1)

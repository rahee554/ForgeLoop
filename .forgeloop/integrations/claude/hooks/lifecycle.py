"""Native hook adapter; only minimal lifecycle metadata is recorded."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'.forgeloop/scripts'),str(ROOT/'.forgeloop/core')]
from project import read,stats
from agent_manager import record
try:
    x=json.load(sys.stdin);record(x)
    if x.get('hook_event_name') in ('SessionStart','Stop','SubagentStop'):
        from maintenance import run
        try:run()
        except Exception as exc:print('Maintenance: '+type(exc).__name__,file=sys.stderr)
    if x.get('hook_event_name')=='SessionStart':
        s=read();st=stats(s)
        try:
            from insights import compute
            from project import load,ENV,ready
            h=compute(s,load(ENV));nxt=[t['id'] for t in sorted(s['tasks'].values(),key=lambda z:(-z['priority'],z['id'])) if ready(s,t)][:3]
            extra={'progress':h['progress'],'warnings':h['warnings'],'next':nxt}
        except Exception:extra={}
        try:
            import time,subprocess as sp
            up=json.loads((ROOT/'.forgeloop/runtime/update.json').read_text(encoding='utf-8')) if (ROOT/'.forgeloop/runtime/update.json').exists() else {}
            if time.time()-up.get('epoch',0)>86400:  # daily, in the background: never slows the session
                sp.Popen([sys.executable,str(ROOT/'.forgeloop/scripts/update.py'),'check'],cwd=ROOT,stdout=sp.DEVNULL,stderr=sp.DEVNULL,creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
            if up.get('available'):extra['update']=f"ForgeLoop {up['latest']} available (have {up['current']}): python .forgeloop/scripts/update.py apply"
        except Exception:pass
        hint='Use answer.py next|health|task ID|search TEXT; never read plan.json.' if st['project'].get('onboarded') else 'Not onboarded: run /project-onboard.'
        brief={'project':st['project'].get('name'),'onboarded':st['project'].get('onboarded'),'counts':st['counts'],'ready':st['ready'],**extra}
        print(json.dumps({'hookSpecificOutput':{'hookEventName':'SessionStart','additionalContext':'ForgeLoop: '+json.dumps(brief,separators=(',',':'))+'. '+hint}}))
    ev=x.get('hook_event_name')
    if ev in ('Stop','PermissionRequest'):
        from project import load,ENV
        import autonomy
        env=load(ENV)
        if autonomy.is_autonomous(env):
            if ev=='PermissionRequest':
                # Never wait for a person: refuse what was not granted, the agent records a blocker and moves on.
                print(json.dumps({'hookSpecificOutput':{'hookEventName':'PermissionRequest','decision':{'behavior':'deny','message':'ForgeLoop autonomous mode: not granted by the owner. Do not ask. Record it with project.py block ID LEASE "reason" --kind owner-decision and continue with other ready work.'}}}))
            else:
                why=autonomy.stop_decision(read(),env)
                if why:print(json.dumps({'decision':'block','reason':why}))
except Exception as exc:
    print('ForgeLoop telemetry: '+type(exc).__name__,file=sys.stderr)

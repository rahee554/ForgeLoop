"""Native hook adapter (`fl.py hook lifecycle`); only minimal lifecycle metadata is recorded. Never fails the session."""
import json, sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[3]
try:
    sys.path[:0] = [str(ENGINE.parent), str(ENGINE / 'scripts'), str(ENGINE / 'core')]
    from forgeloop.paths import ROOT, P, cli_argv, cli_env, is_project
    if not is_project(ROOT):
        sys.stdin.read(); raise SystemExit(0)  # not a ForgeLoop project (yet): stay silent
    from project import read, stats
    from agent_manager import record
    x = json.load(sys.stdin); record(x)
    if x.get('hook_event_name') in ('SessionStart', 'SessionEnd', 'SubagentStart', 'SubagentStop', 'Stop', 'PermissionRequest'):
        from runlog import append
        append('hooks.log', f"{x.get('hook_event_name')} session={str(x.get('session_id', ''))[:12]} agent={str(x.get('agent_type') or x.get('agent_id') or '')[:40]}")
    if x.get('hook_event_name') in ('SessionStart', 'Stop', 'SubagentStop'):
        from maintenance import run
        try: run()
        except Exception as exc: print('Maintenance: ' + type(exc).__name__, file=sys.stderr)
    if x.get('hook_event_name') == 'SessionStart':
        s = read(); st = stats(s)
        try:
            from insights import compute
            from project import load, ENV, ready
            h = compute(s, load(ENV)); nxt = [t['id'] for t in sorted(s['tasks'].values(), key=lambda z: (-z['priority'], z['id'])) if ready(s, t)][:3]
            extra = {'progress': h['progress'], 'warnings': h['warnings'], 'next': nxt}
        except Exception: extra = {}
        try:
            import time, subprocess as sp
            uf = P / 'runtime/update.json'
            up = json.loads(uf.read_text(encoding='utf-8')) if uf.exists() else {}
            if time.time() - up.get('epoch', 0) > (3600 if up.get('offline') else 86400) or up.get('pending_repin'):
                # daily (hourly when offline), in the background: never slows the session. Installs new tagged releases side by side
                # and, in patch mode, re-pins to a newer patch (`update auto off` opts out); see docs/INSTALL.md.
                sp.Popen(cli_argv('update', 'auto-run'), cwd=ROOT, env=cli_env(), stdout=sp.DEVNULL, stderr=sp.DEVNULL, creationflags=getattr(sp, 'CREATE_NO_WINDOW', 0))
            if up.get('available'): extra['update'] = f"ForgeLoop {up['latest']} available (have {up['current']}): python .forgeloop/fl.py update apply"
        except Exception: pass
        hint = 'Use `python .forgeloop/fl.py answer next|health|task ID|search TEXT`; never read plan.json.' if st['project'].get('onboarded') else 'Not onboarded: run /project-onboard.'
        brief = {'project': st['project'].get('name'), 'onboarded': st['project'].get('onboarded'), 'counts': st['counts'], 'ready': st['ready'], **extra}
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': 'ForgeLoop: ' + json.dumps(brief, separators=(',', ':')) + '. ' + hint}}))
    ev = x.get('hook_event_name')
    if ev in ('Stop', 'PermissionRequest'):
        from project import load, ENV
        import autonomy
        env = load(ENV)
        if autonomy.is_autonomous(env):
            if ev == 'PermissionRequest':
                # Never wait for a person: refuse what was not granted, the agent records a blocker and moves on.
                print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PermissionRequest', 'decision': {'behavior': 'deny', 'message': 'ForgeLoop autonomous mode: not granted by the owner. Do not ask. Record it with `python .forgeloop/fl.py project block ID LEASE "reason" --kind owner-decision` and continue with other ready work.'}}}))
            else:
                why = autonomy.stop_decision(read(), env)
                if why: print(json.dumps({'decision': 'block', 'reason': why}))
except SystemExit:
    pass
except Exception as exc:
    print('ForgeLoop telemetry: ' + type(exc).__name__, file=sys.stderr)
    try:
        from runlog import append
        append('hooks.log', 'ERROR ' + type(exc).__name__ + ': ' + str(exc)[:200])
    except Exception:
        pass

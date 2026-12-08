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
        print(json.dumps({'hookSpecificOutput':{'hookEventName':'SessionStart','additionalContext':'ForgeLoop: '+json.dumps(stats(read()),separators=(',',':'))+'. Use .forgeloop/scripts/answer.py next or /project-onboard.'}}))
except Exception as exc:
    print('ForgeLoop telemetry: '+type(exc).__name__,file=sys.stderr)

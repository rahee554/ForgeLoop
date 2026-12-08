"""Durable, metadata-only Claude lifecycle registry; no prompt or credential storage."""
import sqlite3, datetime, time
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
DB=BASE/'runtime/state.db'
SCHEMA='''CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, status TEXT NOT NULL, started REAL, updated REAL);
CREATE TABLE IF NOT EXISTS agents(session_id TEXT, id TEXT, type TEXT, status TEXT, started REAL, updated REAL, tool TEXT, PRIMARY KEY(session_id,id));
CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT, at REAL, session_id TEXT, agent_id TEXT, kind TEXT, tool TEXT);
CREATE INDEX IF NOT EXISTS events_time ON events(at);'''
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=10);c.row_factory=sqlite3.Row;c.execute('PRAGMA busy_timeout=10000');c.execute('PRAGMA journal_mode=WAL');c.executescript(SCHEMA);return c

def record(payload):
    sid=str(payload.get('session_id') or '')[:128]; aid=str(payload.get('agent_id') or '')[:128]; kind=str(payload.get('hook_event_name') or '')[:64]; typ=str(payload.get('agent_type') or '')[:128]; tool=str(payload.get('tool_name') or '')[:80]; t=time.time()
    if not sid:return
    with connect() as c:
        c.execute('INSERT INTO events(at,session_id,agent_id,kind,tool) VALUES(?,?,?,?,?)',(t,sid,aid,kind,tool))
        c.execute('INSERT OR IGNORE INTO sessions VALUES(?,?,?,?)',(sid,'observed',t,t))
        c.execute('UPDATE sessions SET updated=? WHERE id=?',(t,sid))
        if kind=='SessionStart':
            c.execute("UPDATE sessions SET status='running',started=? WHERE id=?",(t,sid));c.execute("UPDATE agents SET status='interrupted' WHERE session_id=? AND status='running'",(sid,))
        if kind=='SessionEnd':
            c.execute("UPDATE sessions SET status='ended' WHERE id=?",(sid,));c.execute("UPDATE agents SET status='interrupted',updated=? WHERE session_id=? AND status='running'",(t,sid))
        if aid and kind=='SubagentStart':
            c.execute('INSERT INTO agents VALUES(?,?,?,?,?,?,?) ON CONFLICT(session_id,id) DO UPDATE SET type=excluded.type,status=excluded.status,started=excluded.started,updated=excluded.updated,tool=excluded.tool',(sid,aid,typ,'running',t,t,''))
        elif aid and kind=='SubagentStop':
            c.execute('INSERT INTO agents VALUES(?,?,?,?,?,?,?) ON CONFLICT(session_id,id) DO UPDATE SET status=excluded.status,updated=excluded.updated',(sid,aid,typ,'stopped',t,t,''))
        elif aid:
            c.execute('UPDATE agents SET updated=?,tool=? WHERE session_id=? AND id=?',(t,tool,sid,aid))
        c.execute('DELETE FROM events WHERE at<?',(t-30*86400,))

def snapshot(limit=200):
    t=time.time()
    with connect() as c:
        sessions=[dict(x) for x in c.execute('SELECT * FROM sessions ORDER BY updated DESC LIMIT ?',(limit,))]
        agents=[dict(x) for x in c.execute("SELECT * FROM agents ORDER BY CASE status WHEN 'running' THEN 0 ELSE 1 END,updated DESC LIMIT ?",(limit,))]
        events=[dict(x) for x in c.execute('SELECT * FROM events ORDER BY seq DESC LIMIT 100')]
        counts={x['status']:x['n'] for x in c.execute('SELECT status,COUNT(*) n FROM agents GROUP BY status')}
    for x in agents:
        x['configured_model']=None
        if x['type'] and all(ch.isalnum() or ch in '-_' for ch in x['type']):
            definition=BASE.parent/'.claude/agents'/(x['type']+'.md')
            if definition.is_file():
                for line in definition.read_text(encoding='utf-8').splitlines()[1:]:
                    if line=='---':break
                    if line.startswith('model:'):x['configured_model']=line.split(':',1)[1].strip();break
        x['elapsed_seconds']=int(max(0,(t if x['status']=='running' else x['updated'])-x['started']));x['display_status']='unconfirmed' if x['status']=='running' and t-x['updated']>900 else x['status']
    return {'agents':agents,'sessions':sessions,'counts':counts,'events':events,'note':'Hook-observed lifecycle, not OS process proof; silent agents become unconfirmed after 15 min.'}

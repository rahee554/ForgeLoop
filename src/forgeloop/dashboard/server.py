"""Localhost dashboard, no third-party dependencies."""
import argparse,json,os,shutil,socket,webbrowser,threading,secrets,subprocess,sys,time,hashlib
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"core"))
from agent_manager import snapshot
import registry, insights
from project import P,ROOT,ENV,read,stats,load,atomic,ready,transaction,event,require
TOKEN=secrets.token_urlsafe(32)
from forgeloop.paths import ENGINE,cli_argv,cli_env
UI=ENGINE/'dashboard/frontend'; LOG=P/'logs'
def telemetry():
    if not LOG.exists():return []
    result=[]
    for f in sorted(LOG.glob('activity-*.json'),reverse=True)[:150]:
        try:result.append(load(f))
        except (ValueError,OSError):pass
    return result
def frontmatter(path):
    meta={}
    try:lines=path.read_text(encoding='utf-8').splitlines()
    except OSError:return meta
    if not lines or lines[0].strip()!='---':return meta
    for line in lines[1:40]:
        if line.strip()=='---':break
        if ':' in line:
            k,v=line.split(':',1);meta[k.strip()]=v.strip().strip('"')
    return meta
INTEGRATIONS=[('Claude Code','.claude/CLAUDE.md','agents, skills, hooks, permissions'),('Shared contract (Codex, Cursor, Copilot, Jules, Amp…)','AGENTS.md','reads AGENTS.md natively'),('Gemini CLI','GEMINI.md','or set contextFileName to AGENTS.md'),('Cursor rules','.cursor/rules','optional project rules'),('GitHub Copilot','.github/copilot-instructions.md','optional'),('Codex config','.codex','optional local config')]
def roster():
    agents=[]
    for f in sorted((ROOT/'.claude/agents').glob('*.md')):
        m=frontmatter(f);name=m.get('name',f.stem)
        group='critic' if name.startswith('critic-') else 'worker' if name.startswith('worker-') else 'specialist'
        agents.append({'name':name,'description':m.get('description',''),'model':m.get('model','inherit'),'effort':m.get('effort',''),'group':group})
    skills=[]
    for f in sorted((ROOT/'.claude/skills').glob('*/SKILL.md')):
        m=frontmatter(f);skills.append({'name':m.get('name',f.parent.name),'description':m.get('description','')})
    integrations=[{'name':n,'path':p,'note':d,'present':(ROOT/p).exists()} for n,p,d in INTEGRATIONS]
    return {'agents':agents,'skills':skills,'integrations':integrations}
STATIC_TYPES={'.html':'text/html','.js':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.png':'image/png','.woff2':'font/woff2'}
def static_file(path):
    """Map a URL path to a whitelisted file under frontend/ or assets/, or None. No listings, no escapes."""
    if path=='/':path='/index.html'
    parts=path[1:].split('/')
    if not path.startswith('/') or any(not x or x.startswith('.') or any(c in x for c in ':\\\x00') for x in parts):return None
    roots=[ENGINE/'dashboard/assets'] if parts[0]=='assets' else [UI,ENGINE/'dashboard/assets']
    if parts[0]=='assets':parts=parts[1:]
    for base in roots:
        base=base.resolve();file=base.joinpath(*parts).resolve() if parts else base
        if file.suffix.lower() in STATIC_TYPES and file.is_relative_to(base) and file.is_file():return file
    return None
def runner_state():
    try:
        st=json.loads((P/'runtime/runner/runner.json').read_text(encoding='utf-8'))
    except (OSError,ValueError):
        st={}
    pid=st.get('supervisor_pid')
    if pid:
        try:
            import runner as _r;st['running']=_r.alive(pid)
        except Exception:st['running']=False
    else:st['running']=False
    log=Path(st['log']) if st.get('log') else None
    if log and log.is_file():
        try:
            import runner as _r
            with open(log,'rb') as f:
                f.seek(max(0,log.stat().st_size-60000));lines=f.read().decode('utf-8','replace').splitlines()[1:]
            st['log_tail']=[_r._short(l) for l in lines if l.strip()][-30:]
        except Exception:pass
    st['clis']={c:bool(shutil.which(c)) for c in ('claude','codex')}
    try:
        import runner as _r;st['trusted'],st['trust_note']=_r.trusted('claude')
    except Exception:st['trusted'],st['trust_note']=None,''
    return st
class Server(ThreadingHTTPServer):
    # One port, one project. Python's default SO_REUSEADDR lets a second process bind the same port on Windows,
    # so two projects' dashboards would silently share a URL.
    allow_reuse_address=False
    def server_bind(self):
        if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        from urllib.parse import urlsplit
        host=self.headers.get('Host','');allowed={f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'}
        if host not in allowed:self.send_error(403);return
        path=urlsplit(self.path).path
        if path=='/api/identity':  # lets the registry confirm which project answers on a port
            body=json.dumps({'root':str(ROOT)}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
        try:
            if path=='/api/events':
                self.send_response(200);self.send_header('Content-Type','text/event-stream');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();last=None
                try:
                    while True:
                        files=[P/'project/plan.json',ENV,P/'runtime/environment-report.json',P/'runtime/maintenance.json',P/'runtime/runner/runner.json',P/'runtime/update.json']
                        def fingerprint(p):
                            try:
                                st=p.stat();return (st.st_mtime_ns,st.st_size)
                            except FileNotFoundError:return (0,0)
                        import agent_manager as _am
                        stamp=(tuple(fingerprint(p) for p in files),_am.stamp())
                        if stamp!=last:self.wfile.write(b'data: changed\n\n');last=stamp
                        else:self.wfile.write(b': heartbeat\n\n')
                        self.wfile.flush();time.sleep(2)
                except (OSError,ConnectionError):pass
                return
            elif path=='/api/state':
                s=read();_st=stats(s);_ins=insights.compute(s,load(ENV))
                registry.write_summary(ROOT,{'counts':_st['counts'],'progress':_ins.get('progress'),'warnings':len(_ins.get('warnings',[])),'onboarded':s['project'].get('onboarded'),'updated':time.time()})
                data=json.dumps({'stats':stats(s),'tasks':[{**{k:v for k,v in t.items() if k!='lease'},'ready':ready(s,t)} for t in s['tasks'].values()],'events':s['events'][-100:][::-1],'decisions':s['decisions'][-300:][::-1],'questions':s.get('questions',{}),'activity':telemetry(),'live':snapshot(),'policy':load(ENV),'tests':s['tests'],'findings':s['findings'],'changelog':[e for e in reversed(s['events']) if e['action'] in ('commit','complete','reopen','fix-planned','finding-verified','decision','settings-update')][:100],'commits':s['commits'],'backups':s['backups'],'environment':load(P/'runtime/environment-report.json') if (P/'runtime/environment-report.json').exists() else {},'token':TOKEN,'roster':roster(),'insights':_ins,'update':load(P/'runtime/update.json') if (P/'runtime/update.json').exists() else {},'runner':runner_state(),'root':str(ROOT),'projects':registry.projects(ROOT),'version':(P/'VERSION').read_text().strip() if (P/'VERSION').exists() else '','maintenance':load(P/'runtime/maintenance.json') if (P/'runtime/maintenance.json').exists() else {},'logs':{'count':sum(1 for f in LOG.glob('*') if f.is_file()),'bytes':sum(f.stat().st_size for f in LOG.glob('*') if f.is_file())}},ensure_ascii=False).encode();mime='application/json'
            else:
                file=static_file(path)
                if file is None:self.send_error(404);return
                data=file.read_bytes();mime=STATIC_TYPES[file.suffix.lower()]
            self.send_response(200);self.send_header('Content-Type',mime if mime in ('image/png','font/woff2') else mime+'; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'");self.end_headers();self.wfile.write(data)
        except (OSError,ValueError,KeyError):self.send_error(500,'Project state unavailable')
    def do_POST(self):
        expected=f'http://127.0.0.1:{self.server.server_port}'
        if self.headers.get('Host')!=expected.removeprefix('http://') or self.headers.get('Origin')!=expected or not secrets.compare_digest(self.headers.get('X-Project-Token',''),TOKEN):self.send_error(403);return
        try:
            require(self.headers.get('Content-Type')=='application/json','JSON required');n=int(self.headers.get('Content-Length',0));require(0<n<=8192,'Invalid length');x=json.loads(self.rfile.read(n))
            if self.path in ('/api/runner','/api/unblock','/api/decision','/api/answer'):
                if self.path=='/api/runner':
                    require(x.get('action') in ('start','stop'),'action must be start or stop');args=[x['action']]
                    if x['action']=='start':
                        require(x.get('runtime','claude') in ('claude','codex'),'Invalid runtime');args+=['--runtime',x.get('runtime','claude')]
                        focus=x.get('focus') or []
                        require(isinstance(focus,list) and len(focus)<=10 and all(isinstance(i,str) and i in read()['tasks'] for i in focus),'Unknown focus task')
                        if focus:args+=['--focus',','.join(focus)]
                    r=subprocess.run(cli_argv('runner',*args),cwd=ROOT,env=cli_env(),capture_output=True,text=True,timeout=60)
                else:
                    if self.path=='/api/unblock':
                        require(isinstance(x.get('id'),str) and isinstance(x.get('resolution'),str) and 3<=len(x['resolution'].strip())<=2000,'Give the task and a resolution (3..2000 chars)')
                        if x.get('decision'):
                            require(isinstance(x['decision'],str) and len(x['decision'])<=2000,'Invalid decision')
                            subprocess.run(cli_argv('project','decision',x['decision'],'--task',x['id'],'--by','owner'),cwd=ROOT,env=cli_env(),capture_output=True,text=True,timeout=60)
                        args=['unblock',x['id'],x['resolution'].strip()]
                    elif self.path=='/api/answer':
                        require(isinstance(x.get('id'),str),'Question id required');args=['answer',x['id'],'--by','owner']
                        if x.get('choice') is not None:require(type(x['choice']) is int,'Invalid choice');args+=['--choice',str(x['choice'])]
                        if x.get('text'):require(isinstance(x['text'],str) and len(x['text'])<=2000,'Answer too long');args+=['--text',x['text']]
                    else:
                        require(isinstance(x.get('text'),str) and 3<=len(x['text'].strip())<=2000,'Decision text 3..2000 chars');args=['decision',x['text'].strip(),'--by','owner']
                        tids=x.get('tasks') or [];require(isinstance(tids,list) and len(tids)<=20 and all(isinstance(i,str) for i in tids),'Invalid tasks')
                        if tids:args+=['--task',','.join(tids)]
                        if x.get('topic'):require(isinstance(x['topic'],str) and len(x['topic'])<=200,'Invalid topic');args+=['--topic',x['topic']]
                    r=subprocess.run(cli_argv('project',*args),cwd=ROOT,env=cli_env(),capture_output=True,text=True,timeout=60)
                require(r.returncode==0,(r.stderr or r.stdout).strip()[-400:] or 'Command failed')
                body=(r.stdout.strip() or '{"ok":true}').encode()
                self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
            if self.path in ('/api/projects/open','/api/projects/forget','/api/update/check'):
                if self.path=='/api/update/check':
                    r=subprocess.run(cli_argv('update','check','--force'),cwd=ROOT,env=cli_env(),capture_output=True,text=True,timeout=60);body=r.stdout.encode() or b'{}'
                else:
                    root=Path(str(x.get('root','')));require(registry.known(root) and ((root/'.forgeloop/fl.py').is_file() or (root/'.forgeloop/scripts/dashboard.py').is_file()),'Unknown project')
                    if self.path.endswith('forget'):require(root.resolve()!=ROOT.resolve(),'Cannot forget the current project');registry.forget(root);body=b'{"ok":true}'
                    else:
                        flags=getattr(subprocess,'CREATE_NO_WINDOW',0)|getattr(subprocess,'DETACHED_PROCESS',0)
                        subprocess.Popen((cli_argv('dashboard','--no-browser',root=root) if (root/'.forgeloop/fl.py').is_file() else [sys.executable,str(root/'.forgeloop/scripts/dashboard.py'),'--no-browser']),cwd=root,env=cli_env(root),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=flags,start_new_session=os.name!='nt')
                        url=None
                        for _ in range(40):
                            time.sleep(0.25);e=[p for p in registry.projects(ROOT) if Path(p['root']).resolve()==root.resolve()]
                            if e and e[0]['online']:url=e[0]['url'];break
                        require(url,'Dashboard did not start');body=json.dumps({'url':url}).encode()
                self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
            if self.path=='/api/priority':
                require(type(x['priority']) is int and 0<=x['priority']<=100,'Priority must be 0..100')
                with transaction() as s:s['tasks'][x['id']]['priority']=x['priority'];event(s,'priority',x['id'],priority=x['priority'])
            elif self.path=='/api/profile':
                require(isinstance(x.get('name'),str) and 0<len(x['name'])<=200 and isinstance(x.get('scope'),str) and len(x['scope'])<=4000,'Invalid project profile')
                with transaction() as s:
                    s['project'].update(name=x['name'],scope=x['scope']);event(s,'profile-update')
            elif self.path=='/api/settings':
                with transaction() as s:
                    e=load(ENV);l=e['limits'];require(type(x['total']) is int and 1<=x['total']<=100,'Total must be 1..100');require(all(type(x[m]) is int and 0<=x[m]<=100 for m in ('haiku','sonnet','opus')),'Invalid quota');require(sum(x[m] for m in ('haiku','sonnet','opus'))>=x['total'],'Model quotas must cover total');require(x['commit_mode'] in ('task','batch','manual'),'Invalid commit mode');require(type(x['retention_days']) is int and 1<=x['retention_days']<=365,'Invalid retention');require(type(x['depth']) is int and 1<=x['depth']<=3,'Invalid depth')
                    l.update(total=x['total'],models={m:x[m] for m in ('haiku','sonnet','opus')},spawn_depth=x['depth']);e['git']['commit_mode']=x['commit_mode'];e['logs']['retention_days']=x['retention_days'];require(x['stray_mode'] in ('report','delete','off'),'Invalid cleaner mode');e['maintenance']['stray_mode']=x['stray_mode'];
                    if 'build_preferred' in x:
                        require(x['build_preferred'] in ('host','wsl','docker','vm','auto'),'Invalid build target');e['build']['preferred']=x['build_preferred']
                        require(type(x['min_free_gib']) is int and 1<=x['min_free_gib']<=10000,'Invalid disk limit');e['build']['min_free_gib']=x['min_free_gib']
                        require(type(x['rust_incremental']) is bool,'Invalid incremental setting');e['build']['rust_incremental']=x['rust_incremental']
                        require(type(x['test_timeout']) is int and 10<=x['test_timeout']<=86400,'Invalid test timeout');e['testing']['timeout_seconds']=x['test_timeout']
                        require(type(x['max_retries']) is int and 1<=x['max_retries']<=20,'Invalid retries');e['budget']['max_retries_per_task']=x['max_retries']
                    atomic(ENV,e);event(s,'settings-update')
            else:self.send_error(404);return
            self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b'{"ok":true}')
        except (ValueError,TypeError,KeyError,OSError) as exc:self.send_error(400,str(exc))
    def log_message(self,*args):pass
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--port',type=int);p.add_argument('--no-browser',action='store_true');a=p.parse_args();port=a.port if a.port is not None else load(ENV)['dashboard']['preferred_port']
    server=None
    for cand in ([port] if port==0 else [port+i for i in range(20)])+[0]:
        try:server=Server(('127.0.0.1',cand),Handler);break
        except OSError:continue
    url=f'http://127.0.0.1:{server.server_port}';atomic(P/'runtime/dashboard.json',{'url':url,'pid':os.getpid()});_pj=read()['project'];registry.register(ROOT,_pj.get('name') if _pj.get('onboarded') else ROOT.name,url);print('Project dashboard: '+url,flush=True)
    def maintain_loop():
        from maintenance import run
        while True:
            try:run()
            except Exception as exc:print('Maintenance:',type(exc).__name__,file=sys.stderr)
            threading.Event().wait(60)
    threading.Thread(target=maintain_loop,daemon=True).start()
    if not a.no_browser:threading.Timer(.25,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

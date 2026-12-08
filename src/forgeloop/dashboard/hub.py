"""One port for every project: http://127.0.0.1:8765/p/<key>/ serves that project's dashboard.

Each project still runs its own small server (its own ForgeLoop version, plan, locks and token) on a private
port chosen by the OS. The hub starts it on demand and proxies to it; people only ever use the hub's port.
"""
import argparse, hashlib, http.client, json, os, select, socket, subprocess, sys, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parents[1] / 'core'), str(HERE.parent)]
import registry, wsproto
from forgeloop.paths import cli_argv, cli_env

HOP = {'connection', 'keep-alive', 'proxy-authenticate', 'proxy-authorization', 'te', 'trailers', 'transfer-encoding', 'upgrade', 'host', 'origin', 'content-length'}
_start_lock = threading.Lock()


def key_of(root):
    return hashlib.sha1(str(Path(root).resolve()).casefold().encode()).hexdigest()[:10]


_cache = {'at': 0, 'items': []}


def find(key, fresh=False):
    """Registry lookup, cached for 3 s: a page load fetches ~30 files and must not re-probe every project each time."""
    if fresh or time.time() - _cache['at'] > 3:
        _cache.update(at=time.time(), items=registry.projects())
    for p in _cache['items']:
        if key_of(p['root']) == key:
            return p
    return None


def ensure(p):
    """URL of the project's own server, starting it if needed."""
    if p['online'] and p.get('url'):
        return p['url']
    with _start_lock:
        cur = find(key_of(p['root']), fresh=True)
        if cur and cur['online']:
            return cur['url']
        root = Path(p['root'])
        flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
        # 0.6+: the project's own launcher (its pinned engine); older projects: their own server.py
        legacy = root / '.forgeloop/dashboard/server.py'
        argv = [sys.executable, str(legacy), '--port', '0', '--no-browser'] if legacy.is_file() and not (root / '.forgeloop/fl.py').is_file()             else cli_argv('dashboard', '--port', '0', '--no-browser', root=root)
        subprocess.Popen(argv, cwd=root, env=cli_env(root), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags, start_new_session=os.name != 'nt')
        for _ in range(60):
            time.sleep(0.25)
            cur = find(key_of(p['root']), fresh=True)
            if cur and cur['online']:
                return cur['url']
    raise OSError('project dashboard did not start')


class Hub(ThreadingHTTPServer):
    allow_reuse_address = False
    daemon_threads = True

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def _host_ok(self):
        port = self.server.server_port
        return self.headers.get('Host', '') in (f'127.0.0.1:{port}', f'localhost:{port}')

    def _json(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)

    def _redirect(self, to):
        self.send_response(302); self.send_header('Location', to); self.send_header('Content-Length', '0'); self.end_headers()

    def do_GET(self): self._route()
    def do_POST(self): self._route()

    def _route(self):
        if not self._host_ok():
            self.send_error(403); return
        path = urlsplit(self.path).path
        if path == '/hub/projects':
            return self._json(200, [{**p, 'key': key_of(p['root']), 'hub_url': f'/p/{key_of(p["root"])}/'} for p in registry.projects(self.server.current)])
        if path == '/api/identity':
            return self._json(200, {'hub': True})
        if path in ('/', '/index.html'):
            ps = registry.projects(self.server.current)
            if not ps:
                return self._json(404, {'error': 'No ForgeLoop projects registered. Run forgeloop.cmd dashboard inside a project.'})
            return self._redirect(f'/p/{key_of(ps[0]["root"])}/')
        parts = path.split('/', 3)
        if len(parts) < 3 or parts[1] != 'p':
            # Dashboards older than 0.5 use root-absolute URLs (/css/.., /api/..): route them by the page that asked.
            ref = urlsplit(self.headers.get('Referer', '')).path.split('/')
            if len(ref) > 2 and ref[1] == 'p' and find(ref[2]):
                parts = ['', 'p', ref[2], path.lstrip('/')]
            else:
                self.send_error(404); return
        if len(parts) == 3:
            return self._redirect(path + '/')
        p = find(parts[2])
        if not p:
            self.send_error(404, 'Unknown project'); return
        try:
            target = ensure(p)
        except OSError as exc:
            self.send_error(502, str(exc)); return
        rest = '/' + parts[3] + (('?' + urlsplit(self.path).query) if urlsplit(self.path).query else '')
        if self.command == 'GET' and wsproto.is_upgrade(self.headers):
            return self._proxy_ws(target, rest)
        self._proxy(target, rest)

    def _proxy_ws(self, target, rest):
        """Pass a WebSocket upgrade through to the project's own server and relay bytes both ways until either side closes."""
        u = urlsplit(target)
        try:
            up = socket.create_connection((u.hostname, u.port), timeout=10)
        except OSError:
            self.send_error(502, 'project dashboard unreachable'); return
        head = [f'GET {rest} HTTP/1.1', f'Host: {u.netloc}', f'Origin: {target.rstrip("/")}']
        head += [f'{k}: {v}' for k, v in self.headers.items() if k.lower() not in ('host', 'origin')]
        self.close_connection = True
        client = self.connection
        try:
            up.sendall(('\r\n'.join(head) + '\r\n\r\n').encode('latin-1'))
            up.settimeout(None)
            while True:
                ready, _, _ = select.select([client, up], [], [], 30)
                for s in ready:
                    data = s.recv(65536)
                    if not data:
                        return
                    (up if s is client else client).sendall(data)
        except (OSError, ValueError):
            pass
        finally:
            up.close()

    def _proxy(self, target, rest):
        u = urlsplit(target)
        n = int(self.headers.get('Content-Length') or 0)
        body = self.rfile.read(n) if n else None
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        headers['Host'] = u.netloc
        if self.headers.get('Origin'):
            headers['Origin'] = target.rstrip('/')  # the child checks its own origin; the hub already checked Host
        if body is not None:
            headers['Content-Length'] = str(len(body))
        conn = http.client.HTTPConnection(u.hostname, u.port, timeout=None if rest.startswith('/api/events') else 30)
        try:
            conn.request(self.command, rest, body=body, headers=headers)
            r = conn.getresponse()
            stream = 'text/event-stream' in (r.getheader('Content-Type') or '')
            self.send_response(r.status)
            for k, v in r.getheaders():
                if k.lower() not in HOP:
                    self.send_header(k, v)
            if stream:
                self.send_header('Connection', 'close'); self.end_headers()
                while True:
                    chunk = r.read1(65536) if hasattr(r, 'read1') else r.read(1)
                    if not chunk:
                        break
                    self.wfile.write(chunk); self.wfile.flush()
                self.close_connection = True
            else:
                data = r.read()
                self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
        except (OSError, http.client.HTTPException):
            self.close_connection = True
        finally:
            conn.close()

    def log_message(self, *args):
        pass


def running(port):
    try:
        with socket.create_connection(('127.0.0.1', port), timeout=0.3) as s:
            s.sendall(f'GET /api/identity HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\n\r\n'.encode())
            return b'"hub": true' in s.recv(4096)
    except OSError:
        return False


def main(root=None, port=8765, browser=True):
    from forgeloop.paths import ROOT
    root = Path(root or ROOT).resolve()
    url = f'http://127.0.0.1:{port}/p/{key_of(root)}/'
    if running(port):
        print('ForgeLoop hub already running: ' + url, flush=True)
        if browser:
            webbrowser.open(url)
        return 0
    srv = Hub(('127.0.0.1', port), Handler); srv.current = root
    print('ForgeLoop hub: ' + url, flush=True)
    if browser:
        threading.Timer(0.6, webbrowser.open, [url]).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--port', type=int, default=8765); ap.add_argument('--no-browser', action='store_true')
    a = ap.parse_args(); raise SystemExit(main(port=a.port, browser=not a.no_browser))

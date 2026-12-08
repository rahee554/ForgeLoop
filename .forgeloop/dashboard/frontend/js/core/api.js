// Network layer: state fetch, token-authenticated POSTs and the SSE change feed.
let token = '';

/** Under the hub every project lives at /p/<key>/; standalone dashboards use the site root. */
export const BASE = (/^\/p\/[0-9a-f]{6,40}(?=\/)/.exec(location.pathname) || [''])[0];
export const inHub = BASE !== '';
/** Where to open another project: its hub path when served by the hub, else its own server. */
export const projectHref = (p) => (inHub && p.key ? `/p/${p.key}/` : p.url);

export async function fetchState() {
  // A hung request must fail so the poll loop can retry instead of waiting forever.
  const res = await fetch(BASE + '/api/state', { cache: 'no-store', signal: AbortSignal.timeout(12000) });
  if (!res.ok) throw new Error(`Dashboard API returned HTTP ${res.status}`);
  const state = await res.json();
  token = state.token || '';
  return state;
}

function serverMessage(body) {
  const match = /<p>Message: ([\s\S]*?)<\/p>/.exec(body);
  if (!match) return '';
  // DOMParser never executes scripts; used only to decode HTML entities.
  return new DOMParser().parseFromString(match[1], 'text/html').body.textContent.trim();
}

export async function post(path, body) {
  const res = await fetch(path.startsWith('/') ? BASE + path : path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'X-Project-Token': token },
    body: JSON.stringify(body),
  });
  if (res.ok) return res.json();
  if (res.status === 403) {
    throw new Error(`Request refused. Open the dashboard at http://127.0.0.1:${location.port} and reload to edit.`);
  }
  throw new Error(serverMessage(await res.text()) || `Request failed (HTTP ${res.status})`);
}

/** Subscribe to change pings. onStatus receives 'live' | 'reconnecting'. Returns a disconnect function. */
export function watch(onChange, onStatus) {
  if (!('EventSource' in window)) { onStatus('reconnecting'); return () => {}; }
  const source = new EventSource(BASE + '/api/events');
  source.onopen = () => onStatus('live');
  source.onmessage = () => { onStatus('live'); onChange(); };
  source.onerror = () => onStatus('reconnecting');
  return () => source.close();
}

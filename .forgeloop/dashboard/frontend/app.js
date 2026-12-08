'use strict';
/* ForgeLoop dashboard — dependency-free, CSP-safe (no inline HTML/JS). */
const $ = id => document.getElementById(id);
let state = null, view = (location.hash.slice(1) || 'overview'), detailId = null;
const ui = { q: '', status: 'all', rosterQ: '', rosterGroup: 'all', timeline: 'all' };

/* ---------- tiny DOM helpers ---------- */
function h(tag, attrs, ...kids) {
  const n = document.createElement(tag);
  if (attrs) for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === 'class') n.className = v;
    else if (k.startsWith('on')) n.addEventListener(k.slice(2), v);
    else if (k === 'text') n.textContent = v;
    else n.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) n.append(k instanceof Node ? k : document.createTextNode(String(k)));
  return n;
}
const ICONS = {
  overview: 'M3 13h8V3H3zm10 8h8V11h-8zM3 21h8v-6H3zm10-18v6h8V3z',
  tasks: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01',
  findings: 'M12 9v4m0 4h.01M10.3 3.9 2 18a2 2 0 0 0 1.7 3h16.6a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z',
  testing: 'M9 3h6M10 3v6L4.5 18.5A2 2 0 0 0 6.2 21h11.6a2 2 0 0 0 1.7-2.5L14 9V3',
  agents: 'M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm13 10v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8',
  skills: 'M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5zM4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5',
  timeline: 'M12 8v4l3 3M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z',
  git: 'M6 3v12M18 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm12-12a9 9 0 0 1-9 9',
  decisions: 'M9 11l3 3L22 4M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11',
  projects: 'M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z',
  integrations: 'M12 2v4m0 12v4M4.9 4.9l2.8 2.8m8.6 8.6 2.8 2.8M2 12h4m12 0h4M4.9 19.1l2.8-2.8m8.6-8.6 2.8-2.8',
  settings: 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm7.4-3a7.4 7.4 0 0 0-.1-1.2l2-1.6-2-3.4-2.4 1a7.5 7.5 0 0 0-2-1.2L14.5 3h-5l-.4 2.6a7.5 7.5 0 0 0-2 1.2l-2.4-1-2 3.4 2 1.6a7.4 7.4 0 0 0 0 2.4l-2 1.6 2 3.4 2.4-1a7.5 7.5 0 0 0 2 1.2l.4 2.6h5l.4-2.6a7.5 7.5 0 0 0 2-1.2l2.4 1 2-3.4-2-1.6c.1-.4.1-.8.1-1.2z',
  search: 'M21 21l-4.3-4.3M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14z'
};
function icon(name) {
  const ns = 'http://www.w3.org/2000/svg', s = document.createElementNS(ns, 'svg'), p = document.createElementNS(ns, 'path');
  s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('fill', 'none'); s.setAttribute('stroke', 'currentColor');
  s.setAttribute('stroke-width', '1.8'); s.setAttribute('stroke-linecap', 'round'); s.setAttribute('stroke-linejoin', 'round'); s.setAttribute('aria-hidden', 'true');
  p.setAttribute('d', ICONS[name] || ''); s.append(p); return s;
}
const badge = (t, cls) => h('span', { class: 'badge ' + (cls || String(t).toLowerCase()) }, t);
const model = m => m ? h('span', { class: 'model ' + String(m).toLowerCase() }, m) : '';
function empty(title, hint) { return h('div', { class: 'empty' }, h('b', null, title), hint ? h('span', null, hint) : ''); }
function panel(title, sub, ...kids) {
  return h('section', { class: 'panel' }, h('div', { class: 'panel-head' }, h('div', null, h('h2', null, title), sub ? h('p', null, sub) : '')), ...kids);
}
function panelX(title, sub, action, ...kids) {
  return h('section', { class: 'panel' }, h('div', { class: 'panel-head' }, h('div', null, h('h2', null, title), sub ? h('p', null, sub) : ''), action || ''), ...kids);
}
function ago(t) {
  if (!t) return '—';
  const ms = typeof t === 'number' ? t * 1000 : Date.parse(t); if (isNaN(ms)) return String(t);
  const s = Math.max(0, (Date.now() - ms) / 1000);
  if (s < 45) return 'just now'; if (s < 3600) return Math.round(s / 60) + 'm ago';
  if (s < 86400) return Math.round(s / 3600) + 'h ago'; return Math.round(s / 86400) + 'd ago';
}
function dur(s) { s = Math.round(s || 0); return s < 60 ? s + 's' : s < 3600 ? Math.floor(s / 60) + 'm ' + (s % 60) + 's' : Math.floor(s / 3600) + 'h ' + Math.floor(s % 3600 / 60) + 'm'; }
let toastTimer;
function toast(msg, bad) { const t = $('toast'); t.textContent = msg; t.className = 'toast show' + (bad ? ' bad' : ''); clearTimeout(toastTimer); toastTimer = setTimeout(() => t.className = 'toast', 3200); }
function copyCmd(text) {
  return h('div', { class: 'cmd' }, h('code', null, text), h('button', { class: 'copy', onclick: async () => { try { await navigator.clipboard.writeText(text); toast('Copied'); } catch { toast('Copy failed — select the text manually', true); } } }, 'Copy'));
}
async function mutate(path, data) {
  try {
    const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Project-Token': state.token }, body: JSON.stringify(data) });
    if (!r.ok) { const txt = await r.text(); const m = /<p>Message: (.*?)\.?<\/p>/.exec(txt); throw Error(m ? m[1] : 'Rejected (' + r.status + ')'); }
    toast('Saved'); poll(); return true;
  } catch (e) { toast(e.message, true); return false; }
}

/* ---------- derived data ---------- */
const runtimeOf = sid => (sid && sid.includes(':')) ? sid.split(':')[0] : 'claude';
const sessionLabel = sid => { const raw = String(sid || ''); const id = raw.includes(':') ? raw.split(':').slice(1).join(':') : raw; return id.length > 12 ? '…' + id.slice(-8) : id; };
const tasksBy = st => state.tasks.filter(t => st === 'ready' ? t.ready : t.status === st);
function liveAgents() { return (state.live.agents || []).filter(a => a.display_status === 'running' || a.display_status === 'unconfirmed'); }
function liveSessions() { return (state.live.sessions || []).filter(s => s.status === 'running' || s.status === 'observed'); }

/* ---------- navigation ---------- */
const NAV = [
  ['Work', [['overview', 'Overview'], ['tasks', 'Tasks'], ['findings', 'Findings'], ['testing', 'Testing']]],
  ['Agents', [['agents', 'Agents'], ['skills', 'Skills']]],
  ['History', [['timeline', 'Timeline'], ['git', 'Commits & backups'], ['decisions', 'Decisions']]],
  ['Workspace', [['projects', 'Projects'], ['integrations', 'Integrations'], ['settings', 'Settings']]]
];
const TITLES = Object.fromEntries(NAV.flatMap(g => g[1]));
function renderNav() {
  const counts = {
    tasks: state.tasks.filter(t => !['done', 'cancelled'].includes(t.status)).length || '',
    findings: Object.values(state.findings).filter(f => !['fixed', 'verified', 'closed', 'dismissed'].includes(f.status)).length || '',
    agents: liveAgents().length || '', projects: (state.projects || []).length > 1 ? state.projects.length : ''
  };
  const nav = $('nav'); nav.replaceChildren();
  for (const [group, items] of NAV) {
    nav.append(h('div', { class: 'nav-group' }, group));
    for (const [id, label] of items) {
      const hot = (id === 'findings' && counts.findings) || (id === 'agents' && counts.agents);
      nav.append(h('button', { class: view === id ? 'active' : '', 'aria-current': view === id ? 'page' : null, onclick: () => go(id) },
        icon(id), label, counts[id] ? h('span', { class: 'count' + (hot && id === 'findings' ? ' hot' : '') }, counts[id]) : ''));
    }
  }
}
function go(id) { view = id; if (location.hash.slice(1) !== id) history.replaceState(null, '', '#' + id); render(); $('content').focus({ preventScroll: true }); window.scrollTo(0, 0); }
window.addEventListener('hashchange', () => { const v = location.hash.slice(1); if (v && v !== view && TITLES[v]) { view = v; render(); } });

/* ---------- shared widgets ---------- */
function taskTable(tasks, opts = {}) {
  if (!tasks.length) return empty(opts.empty || 'No tasks here', opts.hint);
  const body = h('tbody');
  for (const t of [...tasks].sort((a, b) => b.priority - a.priority || a.id.localeCompare(b.id))) {
    const st = t.ready ? 'ready' : t.status;
    body.append(h('tr', { tabindex: 0, onclick: () => showTask(t.id), onkeydown: e => { if (e.key === 'Enter') showTask(t.id); } },
      h('td', { class: 'id' }, t.id),
      h('td', { class: 'title' }, t.title, t.phase ? h('div', { class: 'small muted' }, t.phase) : ''),
      h('td', null, badge(st)),
      h('td', null, model(t.model)),
      h('td', null, prio(t.priority)),
      opts.compact ? '' : h('td', { class: 'deps' }, (t.deps || []).join(', ') || '—')));
  }
  const head = ['ID', 'Task', 'Status', 'Model', 'Priority'].concat(opts.compact ? [] : ['Depends on']);
  return h('div', { class: 'tablewrap' }, h('table', null, h('thead', null, h('tr', null, head.map(x => h('th', null, x)))), body));
}
function prio(p) { const bar = h('i'); bar.style.width = Math.max(2, (p || 0) * 0.6) + 'px'; return h('span', { class: 'prio' }, bar, h('span', { class: 'small muted' }, p ?? 0)); }
function capacity() {
  const s = state.stats, colors = { haiku: 'var(--teal)', sonnet: 'var(--blue)', opus: 'var(--violet)' }, wrap = h('div', { class: 'cap' });
  for (const m of ['haiku', 'sonnet', 'opus']) {
    const used = s.active_models[m] || 0, max = s.limits.models[m] || 0, meter = h('div', { class: 'meter' });
    meter.style.setProperty('--c', colors[m]);
    for (let i = 0; i < Math.max(max, 1); i++) meter.append(h('i', { class: i < used ? 'on' : '' }));
    wrap.append(h('div', { class: 'cap-row' }, h('div', null, model(m), h('span', { class: 'muted' }, used + ' / ' + max)), meter));
  }
  wrap.append(h('div', { class: 'small muted' }, 'Total ceiling ' + s.limits.total + ' · spawn depth ' + s.limits.spawn_depth + ' · ' + (s.limits.reserve_for_blockers || 0) + ' reserved for blockers'));
  return wrap;
}
function agentCard(a) {
  const st = a.display_status, rt = runtimeOf(a.session_id);
  return h('div', { class: 'card' + (st === 'running' ? ' live' : '') },
    h('div', { class: 'card-head' }, h('b', null, a.type || 'agent'), badge(st)),
    h('div', { class: 'meta' }, h('span', { class: 'dot ' + st }), [rt, dur(a.elapsed_seconds), a.tool].filter(Boolean).join(' · '), a.configured_model ? model(a.configured_model) : ''),
    h('div', { class: 'small muted' }, 'agent ' + String(a.id).slice(0, 14) + ' · session ' + sessionLabel(a.session_id)));
}

/* ---------- views ---------- */
function vOverview(c) {
  const s = state.stats, onboarded = s.project.onboarded || state.tasks.length > 0;
  if (!onboarded) c.append(hero());
  const M = [['Ready', s.ready, 'var(--green)', 'ready'], ['Running', s.counts.running, 'var(--blue)', 'running'], ['Review', s.counts.review, 'var(--amber)', 'review'],
    ['Blocked', s.counts.blocked, 'var(--red)', 'blocked'], ['Waiting', s.waiting, 'var(--faint)', 'planned'], ['Done', s.counts.done, 'var(--teal)', 'done']];
  const metrics = h('div', { class: 'metrics' });
  for (const [k, v, col, st] of M) { const m = h('button', { class: 'metric', onclick: () => { ui.status = st; go('tasks'); } }, h('span', null, k), h('b', null, v)); m.style.setProperty('--c', col); metrics.append(m); }
  c.append(metrics);
  const live = liveAgents();
  const left = h('div', { class: 'stack' },
    panel('Ready to start', 'Unblocked work, highest priority first', taskTable(state.tasks.filter(t => t.ready).slice(0, 10), { compact: true, empty: 'Nothing ready', hint: onboarded ? 'All tasks are running, blocked or done.' : 'Tasks appear after onboarding.' })),
    panel('Needs attention', 'Blocked or waiting for review', taskTable(state.tasks.filter(t => ['blocked', 'review'].includes(t.status)).slice(0, 10), { compact: true, empty: 'All clear' })));
  const right = h('div', { class: 'stack' },
    panelX('Live agents', live.length + ' running across ' + liveSessions().length + ' session(s)', h('button', { class: 'btn', onclick: () => go('agents') }, 'View all'),
      live.length ? h('div', { class: 'list' }, live.slice(0, 6).map(a => h('div', { class: 'row' }, h('span', { class: 'dot ' + a.display_status }), h('div', { class: 'main' }, h('b', null, a.type || 'agent'), h('span', null, runtimeOf(a.session_id) + (a.tool ? ' · ' + a.tool : ''))), h('time', null, dur(a.elapsed_seconds)))))
        : empty('No agents running', 'Start Claude Code, Codex or another agent in this folder.')),
    panel('Capacity', 'Claimed tasks per model tier', capacity()),
    panel('Recent activity', null, recent(6)));
  c.append(h('div', { class: 'grid cols-2' }, left, right));
}
function hero() {
  const steps = h('ol', { class: 'steps' },
    h('li', null, h('div', null, h('b', null, 'Open your AI agent in this folder'), h('span', null, 'Claude Code reads .claude/CLAUDE.md. Codex, Cursor, Copilot and others read AGENTS.md.'), copyCmd('claude'))),
    h('li', null, h('div', null, h('b', null, 'Ask it to onboard the project'), h('span', null, 'It inspects the code, asks a few questions and drafts a dependency-ordered plan.'), copyCmd('Read AGENTS.md and run the project-onboard workflow.'))),
    h('li', null, h('div', null, h('b', null, 'Approve the plan, then let it run'), h('span', null, 'Progress, tests, findings and commits appear here as they happen.'), copyCmd('Run the project-run workflow.'))));
  return h('section', { class: 'hero' },
    h('div', null, h('h2', null, 'Set up this project'), h('p', null, 'ForgeLoop is installed but no plan exists yet. Your AI agent does the setup; this dashboard tracks it live. Nothing here runs commands on your machine.'),
      h('p', { class: 'small muted' }, (state.roster.agents.length) + ' agents and ' + state.roster.skills.length + ' skills are available in this folder.')),
    steps);
}
function recent(n) {
  const items = [];
  for (const e of state.events.slice(0, 40)) items.push({ at: Date.parse(e.at) / 1000, title: e.action.replaceAll('-', ' '), sub: e.task || e.sha || e.finding || '' });
  for (const e of (state.live.events || []).slice(0, 40)) items.push({ at: e.at, title: e.kind.replace(/([a-z])([A-Z])/g, '$1 $2'), sub: [runtimeOf(e.session_id), e.tool].filter(Boolean).join(' · ') });
  items.sort((a, b) => b.at - a.at);
  if (!items.length) return empty('No activity yet');
  return h('div', { class: 'list' }, items.slice(0, n).map(i => h('div', { class: 'row' }, h('div', { class: 'main' }, h('b', null, i.title), h('span', null, i.sub)), h('time', null, ago(i.at)))));
}
function vTasks(c) {
  const counts = { all: state.tasks.length };
  for (const st of ['ready', 'planned', 'running', 'review', 'blocked', 'done', 'cancelled']) counts[st] = tasksBy(st).length;
  const results = h('div');
  const search = h('input', { type: 'search', placeholder: 'Search by ID, title or phase  ( / )', value: ui.q, id: 'tasksearch', 'aria-label': 'Search tasks' });
  const chips = h('div', { class: 'chips' });
  const update = () => {
    const q = ui.q.toLowerCase();
    results.replaceChildren(taskTable(state.tasks.filter(t => (ui.status === 'all' || (ui.status === 'ready' ? t.ready : t.status === ui.status)) && [t.id, t.title, t.phase].join(' ').toLowerCase().includes(q)), { empty: state.tasks.length ? 'No matching tasks' : 'No tasks yet', hint: state.tasks.length ? 'Try another filter.' : 'Your agent creates tasks during onboarding.' }));
    chips.replaceChildren(...Object.entries(counts).map(([k, v]) => h('button', { class: 'chip' + (ui.status === k ? ' on' : ''), onclick: () => { ui.status = k; update(); } }, k, h('em', null, v))));
  };
  search.addEventListener('input', () => { ui.q = search.value; update(); });
  c.append(panel('Tasks', 'Dependency-aware plan. Select a task for details, dependents and priority.', h('div', { class: 'toolbar' }, h('div', { class: 'search' }, icon('search'), search)), chips, h('div', { class: 'small muted' }, ' '), results));
  update();
}
function showTask(id) {
  detailId = id; const t = state.tasks.find(x => x.id === id); if (!t) return;
  $('detailtitle').replaceChildren(h('span', { class: 'small muted' }, t.id), h('br'), t.title);
  const dependents = state.tasks.filter(x => (x.deps || []).includes(id)).map(x => x.id);
  const links = ids => ids.length ? h('div', { class: 'linkchips' }, ids.map(d => h('button', { onclick: () => showTask(d) }, d))) : h('span', { class: 'muted' }, 'None');
  const input = h('input', { type: 'number', min: 0, max: 100, value: t.priority });
  const kv = h('dl', { class: 'kv' });
  const add = (k, v) => kv.append(h('dt', null, k), h('dd', null, v));
  add('Status', badge(t.ready ? 'ready' : t.status)); add('Model', model(t.model) || '—'); if (t.phase) add('Phase', t.phase); if (t.risk) add('Risk', badge(t.risk));
  if (t.owner) add('Owner', t.owner); add('Depends on', links(t.deps || [])); add('Unblocks', links(dependents));
  add('Priority', h('div', { class: 'inline' }, input, h('button', { class: 'btn primary', onclick: () => mutate('/api/priority', { id: t.id, priority: Number(input.value) }) }, 'Save')));
  const body = $('detailbody'); body.replaceChildren(kv);
  const listy = (label, v) => { if (Array.isArray(v) && v.length) body.append(h('h3', null, label), h('ul', { class: 'small' }, v.map(x => h('li', null, typeof x === 'string' ? x : JSON.stringify(x))))); };
  if (t.description) body.append(h('p', { class: 'muted' }, t.description));
  listy('Acceptance criteria', t.acceptance); listy('Files', t.files);
  body.append(h('details', null, h('summary', null, 'Raw task JSON'), h('pre', null, JSON.stringify(t, null, 2))));
  if (!$('detail').open) $('detail').showModal();
}
function vFindings(c) {
  const f = Object.values(state.findings);
  c.append(panel('Findings', 'Failed tests and review issues. Each goes through critique, then a fix task.',
    f.length ? h('div', { class: 'list' }, f.map(x => h('div', { class: 'row' }, badge(x.severity || 'medium'), h('div', { class: 'main' }, h('b', null, x.id + ' · ' + x.title), h('span', null, [x.task, x.source].filter(Boolean).join(' · '))), badge(x.status)))) : empty('No findings', 'Failed tests create findings automatically.')));
  c.append(panel('Fix tasks', null, taskTable(state.tasks.filter(t => t.finding), { empty: 'No fix tasks' })));
}
function vTesting(c) {
  const tests = Object.values(state.tests);
  const rows = tests.map(t => { const last = (t.runs || []).at(-1); return h('div', { class: 'row' }, badge(last ? last.status : 'not run', last ? last.status : 'pending'), h('div', { class: 'main' }, h('b', null, t.id), h('span', null, (t.argv || []).join(' '))), h('time', null, last ? dur(last.seconds) + ' · ' + ago(last.at) : (t.tasks || []).join(', '))); });
  c.append(panel('Registered tests', 'Commands, latest result and duration. Only real exit codes are recorded.', tests.length ? h('div', { class: 'list' }, rows) : empty('No tests registered', 'Onboarding generates the test inventory.')));
  const untested = state.tasks.filter(t => !tests.some(x => (x.tasks || []).includes(t.id)));
  c.append(panel('Coverage gaps', 'Tasks without a registered test', taskTable(untested, { compact: true, empty: 'Every task has a test' })));
}
function vAgents(c) {
  const agents = state.live.agents || [], sessions = state.live.sessions || [];
  const bySession = new Map();
  for (const a of agents.filter(a => ['running', 'unconfirmed'].includes(a.display_status))) { if (!bySession.has(a.session_id)) bySession.set(a.session_id, []); bySession.get(a.session_id).push(a); }
  const active = sessions.filter(s => s.status === 'running' || bySession.has(s.id));
  const liveBox = h('div', { class: 'stack' });
  if (!active.length) liveBox.append(empty('No live sessions', 'Claude Code reports through hooks. Other runtimes report with: forgeloop agent start --runtime codex …'));
  for (const s of active) {
    const list = bySession.get(s.id) || [];
    liveBox.append(h('div', null, h('div', { class: 'panel-head' }, h('div', null, h('h3', null, runtimeOf(s.id) + ' · session ' + sessionLabel(s.id)), h('p', { class: 'small muted' }, list.length + ' agent(s) · updated ' + ago(s.updated))), badge(s.status === 'observed' ? 'running' : s.status)),
      list.length ? h('div', { class: 'cards' }, list.map(agentCard)) : h('p', { class: 'small muted' }, 'Main session only, no subagents running.')));
  }
  c.append(panel('Live now', 'Observed lifecycle across every session and runtime working in this folder. ' + (state.live.note || ''), liveBox));
  c.append(panel('Capacity', null, capacity()));
  const recentDone = agents.filter(a => !['running', 'unconfirmed'].includes(a.display_status)).slice(0, 12);
  if (recentDone.length) c.append(panel('Recently finished', null, h('div', { class: 'cards' }, recentDone.map(agentCard))));
  c.append(roster());
}
function roster() {
  const all = state.roster.agents, grid = h('div', { class: 'cards' }), chips = h('div', { class: 'chips' });
  const search = h('input', { type: 'search', placeholder: 'Filter agents', value: ui.rosterQ, 'aria-label': 'Filter agents' });
  const groups = { all: all.length, specialist: 0, critic: 0, worker: 0 }; all.forEach(a => groups[a.group]++);
  const update = () => {
    const q = ui.rosterQ.toLowerCase(), list = all.filter(a => (ui.rosterGroup === 'all' || a.group === ui.rosterGroup) && (a.name + ' ' + a.description).toLowerCase().includes(q));
    grid.replaceChildren(...(list.length ? list.map(a => h('div', { class: 'card' }, h('div', { class: 'card-head' }, h('b', null, a.name), model(a.model)), h('p', null, a.description), h('div', { class: 'meta' }, [a.group, a.effort && 'effort ' + a.effort].filter(Boolean).join(' · ')))) : [empty('No agents match')]));
    chips.replaceChildren(...Object.entries(groups).map(([k, v]) => h('button', { class: 'chip' + (ui.rosterGroup === k ? ' on' : ''), onclick: () => { ui.rosterGroup = k; update(); } }, k, h('em', null, v))));
  };
  search.addEventListener('input', () => { ui.rosterQ = search.value; update(); }); update();
  return panel('Agent roster', 'Role definitions in .claude/agents/. Claude spawns them natively; other runtimes read them as role briefs.', h('div', { class: 'toolbar' }, h('div', { class: 'search' }, icon('search'), search), chips), grid);
}
function vSkills(c) {
  const s = state.roster.skills;
  c.append(panel('Skills', 'Procedures in .claude/skills/<name>/SKILL.md. Any agent can follow one by reading the file.',
    s.length ? h('div', { class: 'cards' }, s.map(x => h('div', { class: 'card' }, h('div', { class: 'card-head' }, h('b', null, x.name)), h('p', null, x.description)))) : empty('No skills found')));
}
function vTimeline(c) {
  const chips = h('div', { class: 'chips' }), list = h('div');
  const update = () => {
    const items = [];
    if (ui.timeline !== 'agents') for (const e of state.events) items.push({ at: Date.parse(e.at) / 1000, title: e.action.replaceAll('-', ' '), sub: [e.task, e.sha && e.sha.slice(0, 10), e.finding].filter(Boolean).join(' · '), kind: 'task' });
    if (ui.timeline !== 'tasks') for (const e of state.live.events || []) items.push({ at: e.at, title: e.kind.replace(/([a-z])([A-Z])/g, '$1 $2'), sub: [runtimeOf(e.session_id), e.agent_id && String(e.agent_id).slice(0, 10), e.tool].filter(Boolean).join(' · '), kind: 'agent' });
    items.sort((a, b) => b.at - a.at);
    list.replaceChildren(items.length ? h('div', { class: 'list' }, items.slice(0, 200).map(i => h('div', { class: 'row' }, badge(i.kind, i.kind === 'task' ? 'planned' : 'low'), h('div', { class: 'main' }, h('b', null, i.title), h('span', null, i.sub || '—')), h('time', { title: new Date(i.at * 1000).toLocaleString() }, ago(i.at))))) : empty('Nothing recorded yet'));
    chips.replaceChildren(...['all', 'tasks', 'agents'].map(k => h('button', { class: 'chip' + (ui.timeline === k ? ' on' : ''), onclick: () => { ui.timeline = k; update(); } }, k)));
  };
  update();
  c.append(panel('Timeline', 'Task transactions and agent lifecycle, newest first.', h('div', { class: 'toolbar' }, chips), list));
}
function vGit(c) {
  c.append(panel('Verified commits', 'Created only after tests and review pass.', state.commits.length ? h('div', { class: 'list' }, [...state.commits].reverse().map(x => h('div', { class: 'row' }, h('code', { class: 'small' }, x.sha.slice(0, 10)), h('div', { class: 'main' }, h('b', null, x.message), h('span', null, (x.tasks || []).join(', '))), h('time', null, ago(x.at))))) : empty('No commits yet')));
  const b = Object.entries(state.backups);
  c.append(panel('Scoped backups', 'Kept until required tests pass and Git verifies the commit.', b.length ? h('div', { class: 'list' }, b.map(([id, x]) => h('div', { class: 'row' }, h('div', { class: 'main' }, h('b', null, id), h('span', null, x.files.length + ' file(s)')), badge(x.status)))) : empty('No backups')));
}
function vDecisions(c) {
  c.append(panel('Decisions', 'Architecture and scope decisions recorded during the project.', state.decisions.length ? h('div', { class: 'list' }, state.decisions.map(d => h('div', { class: 'row' }, h('div', { class: 'main' }, h('b', null, d.text)), h('time', null, ago(d.at))))) : empty('No decisions recorded')));
}
function vProjects(c) {
  const ps = state.projects || [];
  c.append(panel('Projects on this machine', 'Every ForgeLoop project registers here when its dashboard starts. Each keeps its own plan, agents and port.',
    ps.length ? h('div', { class: 'list' }, ps.map(p => h('div', { class: 'row' },
      h('span', { class: 'dot ' + (p.online ? 'running' : '') }),
      h('div', { class: 'main' }, h('b', null, p.name + (p.current ? '  (this project)' : '')), h('span', null, p.root)),
      p.exists ? '' : badge('missing'),
      p.online && !p.current ? h('a', { class: 'btn', href: p.url, target: '_blank', rel: 'noopener' }, 'Open') : h('time', null, p.online ? 'online' : 'last seen ' + ago(p.seen))))) : empty('Registry is empty')));
  c.append(panel('Open another project', 'Start its dashboard from that project folder. A free port is chosen automatically when 8765 is taken.', copyCmd('forgeloop.cmd dashboard'), h('p', { class: 'small muted' }, 'Linux/macOS: python .forgeloop/scripts/main.py dashboard · prune stale entries: forgeloop.cmd projects --prune')));
}
function vIntegrations(c) {
  const it = state.roster.integrations;
  c.append(panel('AI runtimes', 'ForgeLoop is runtime-neutral: the plan, CLI and dashboard work with any agent that can run shell commands.',
    h('div', null, it.map(i => h('div', { class: 'integ' }, badge(i.present ? 'present' : 'missing'), h('div', null, h('b', null, i.name), h('div', null, h('code', null, i.path), h('span', { class: 'small muted' }, '  ' + i.note))), '')))));
  c.append(panel('Report activity from any runtime', 'Claude Code reports automatically through hooks. Other agents can report their sessions and subagents so they show up under Agents.',
    copyCmd('python .forgeloop/scripts/agents.py session-start --runtime codex --session S1'),
    copyCmd('python .forgeloop/scripts/agents.py start --runtime codex --session S1 --agent A1 --type backend-engineer'),
    copyCmd('python .forgeloop/scripts/agents.py stop --runtime codex --session S1 --agent A1')));
}
function vSettings(c) {
  const p = state.policy, err = h('span', { class: 'err' }), F = {};
  const num = (k, label, v, min, max, help) => { F[k] = h('input', { type: 'number', min, max, value: v, id: 'f-' + k }); return h('div', { class: 'field' }, h('label', { for: 'f-' + k }, label), F[k], help ? h('small', null, help) : ''); };
  const sel = (k, label, v, opts, help) => { F[k] = h('select', { id: 'f-' + k }, opts.map(o => h('option', { value: o, selected: o === v }, o))); return h('div', { class: 'field' }, h('label', { for: 'f-' + k }, label), F[k], help ? h('small', null, help) : ''); };
  const sw = (k, label, v, help) => { F[k] = h('input', { type: 'checkbox', id: 'f-' + k, checked: !!v }); return h('div', { class: 'field' }, h('label', { class: 'switch', for: 'f-' + k }, F[k], label), help ? h('small', null, help) : ''); };
  const sec = (title, sub, ...fields) => h('div', null, h('h3', null, title), h('p', { class: 'small muted' }, sub), h('div', { class: 'form' }, ...fields), h('br'));
  const save = h('button', { class: 'btn primary' }, 'Save settings');
  const form = h('div', null,
    sec('Agent capacity', 'Ceilings, not targets. The task store enforces these for claimed tasks.',
      num('total', 'Total concurrent', p.limits.total, 1, 100), num('haiku', 'Haiku', p.limits.models.haiku, 0, 100, 'Inventory, mechanical and visual checks'),
      num('sonnet', 'Sonnet', p.limits.models.sonnet, 0, 100, 'Implementation'), num('opus', 'Opus', p.limits.models.opus, 0, 100, 'Architecture, UI and security'),
      num('depth', 'Spawn depth', p.limits.spawn_depth, 1, 3, 'How deep agents may delegate')),
    sec('Workflow', 'How work is committed and retried.',
      sel('commit_mode', 'Commit mode', p.git.commit_mode, ['task', 'batch', 'manual'], 'Batch groups verified tasks into one commit'),
      num('max_retries', 'Retries per task', p.budget.max_retries_per_task, 1, 20), num('test_timeout', 'Test timeout (s)', p.testing.timeout_seconds, 10, 86400)),
    sec('Build', 'Where heavy compilation runs.',
      sel('build_preferred', 'Build target', p.build.preferred, ['auto', 'host', 'wsl', 'docker', 'vm']), num('min_free_gib', 'Minimum free disk (GiB)', p.build.min_free_gib, 1, 10000),
      sw('rust_incremental', 'Rust incremental compilation', p.build.rust_incremental)),
    sec('Maintenance', 'Logs and stray zero-byte files.',
      num('retention_days', 'Log retention (days)', p.logs.retention_days, 1, 365), sel('stray_mode', 'Stray-file cleaner', p.maintenance.stray_mode, ['report', 'delete', 'off'], 'Delete is opt-in; tracked files are never touched')));
  const check = () => {
    const v = k => Number(F[k].value), sum = v('haiku') + v('sonnet') + v('opus');
    const msg = sum < v('total') ? `Model quotas (${sum}) must cover the total (${v('total')}).` : '';
    err.textContent = msg; save.disabled = !!msg; return !msg;
  };
  form.addEventListener('input', check);
  save.onclick = () => { if (!check()) return; const n = k => Number(F[k].value);
    mutate('/api/settings', { total: n('total'), haiku: n('haiku'), sonnet: n('sonnet'), opus: n('opus'), depth: n('depth'), retention_days: n('retention_days'), commit_mode: F.commit_mode.value, stray_mode: F.stray_mode.value, build_preferred: F.build_preferred.value, min_free_gib: n('min_free_gib'), rust_incremental: F.rust_incremental.checked, test_timeout: n('test_timeout'), max_retries: n('max_retries') }); };
  c.append(panel('Policy', 'Saved to .forgeloop/config/environment.json. Run forgeloop.cmd configure --apply and restart your agent to sync native concurrency. Permission bypass cannot be enabled from here.', form, h('div', { class: 'formbar' }, err, save)));
  check();
  const name = h('input', { value: state.stats.project.name, id: 'f-name' }), scope = h('textarea', { id: 'f-scope' }); scope.value = state.stats.project.scope || '';
  c.append(panel('Project profile', null, h('div', { class: 'form' }, h('div', { class: 'field wide' }, h('label', { for: 'f-name' }, 'Name'), name), h('div', { class: 'field wide' }, h('label', { for: 'f-scope' }, 'Scope'), scope)),
    h('div', { class: 'formbar' }, h('span'), h('button', { class: 'btn primary', onclick: () => mutate('/api/profile', { name: name.value, scope: scope.value }) }, 'Save profile'))));
  c.append(h('div', { class: 'grid cols-even' },
    panel('Environment', 'Detected toolchains', h('details', null, h('summary', null, Object.keys(state.environment).length ? 'Show report' : 'Not generated yet (forgeloop.cmd setup)'), h('pre', null, JSON.stringify(state.environment, null, 2)))),
    panel('Housekeeping', state.logs.count + ' log file(s) · ' + Math.round(state.logs.bytes / 1024) + ' KB', h('details', null, h('summary', null, 'Last maintenance run'), h('pre', null, JSON.stringify(state.maintenance, null, 2))), h('details', null, h('summary', null, 'Full policy JSON'), h('pre', null, JSON.stringify(state.policy, null, 2))))));
}
const VIEWS = { overview: vOverview, tasks: vTasks, findings: vFindings, testing: vTesting, agents: vAgents, skills: vSkills, timeline: vTimeline, git: vGit, decisions: vDecisions, projects: vProjects, integrations: vIntegrations, settings: vSettings };

function render() {
  if (!state) return;
  if (!VIEWS[view]) view = 'overview';
  const s = state.stats, pname = (s.project.onboarded || state.tasks.length) ? s.project.name : (String(state.root).split(/[\\/]/).filter(Boolean).pop() || s.project.name);
  $('name').textContent = view === 'overview' ? pname : TITLES[view];
  $('crumb').textContent = view === 'overview' ? 'Project' : pname;
  $('root').textContent = state.root; $('root').title = state.root;
  $('scope').textContent = view === 'overview' ? (s.project.scope || 'Not onboarded yet.') : '';
  $('ver').textContent = 'v' + (state.version || '') + ' · agent workspace';
  $('mode').textContent = (state.policy.mode || 'standard') + ' mode';
  document.title = pname + ' · ForgeLoop';
  renderNav();
  const c = $('content'); c.replaceChildren(); VIEWS[view](c);
}

/* ---------- detail sheet & shortcuts ---------- */
$('close').onclick = () => $('detail').close();
$('detail').addEventListener('close', () => detailId = null);
$('detail').addEventListener('click', e => { if (e.target === $('detail')) $('detail').close(); });
document.addEventListener('keydown', e => {
  if (e.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) { e.preventDefault(); if (view !== 'tasks') go('tasks'); setTimeout(() => $('tasksearch')?.focus(), 0); }
});

/* ---------- live data ---------- */
let refreshing = false, lastJson = '';
async function poll() {
  if (refreshing) return; refreshing = true;
  try {
    const r = await fetch('/api/state', { cache: 'no-store' }); if (!r.ok) throw Error();
    const txt = await r.text(), changed = txt !== lastJson; lastJson = txt; state = JSON.parse(txt);
    $('live').className = 'live ok'; $('livetext').textContent = 'Live · rev ' + state.stats.revision;
    if (changed) {
      const f = document.activeElement, editing = ['INPUT', 'SELECT', 'TEXTAREA'].includes(f.tagName) && !$('detail').contains(f);
      if (!editing && view !== 'settings') render(); else if (!editing && !$('content').childElementCount) render();
      if (detailId && $('detail').open && !$('detail').contains(document.activeElement)) showTask(detailId);
    }
    if (!$('content').childElementCount) render();
  } catch { $('live').className = 'live bad'; $('livetext').textContent = 'Disconnected · retrying'; }
  finally { refreshing = false; }
}
poll();
const stream = new EventSource('/api/events');
stream.onmessage = () => poll();
stream.onerror = () => { $('live').className = 'live bad'; $('livetext').textContent = 'Reconnecting…'; };
setInterval(poll, 15000);

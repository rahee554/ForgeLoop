// Tasks: searchable, sortable table.
import { h } from '../core/dom.js';
import { taskStatus, modelChip, riskChip } from '../components/badges.js';
import { pageHead, select, empty } from '../components/ui.js';
import { taskFilters } from './board.js';
import { filterTasks, viewStatus, STATUS_LABEL } from '../core/model.js';
import { ago, toMs } from '../core/format.js';

const STATUS_RANK = { running: 0, review: 1, blocked: 2, ready: 3, waiting: 4, done: 5, cancelled: 6 };
const RISK_RANK = { critical: 0, high: 1, normal: 2 };
const COLUMNS = [
  { key: 'id', label: 'ID', value: (t) => t.id, num: true },
  { key: 'title', label: 'Title', value: (t) => t.title.toLowerCase() },
  { key: 'status', label: 'Status', value: (t) => STATUS_RANK[viewStatus(t)] },
  { key: 'phase', label: 'Phase', value: (t) => t.phase || '' },
  { key: 'model', label: 'Model', value: (t) => t.model },
  { key: 'risk', label: 'Risk', value: (t) => RISK_RANK[t.risk] ?? 3 },
  { key: 'priority', label: 'Priority', value: (t) => -(t.priority ?? 50) },
  { key: 'deps', label: 'Deps', value: (t) => t.deps.length },
  { key: 'owner', label: 'Owner', value: (t) => t.owner || '~' },
  { key: 'updated', label: 'Updated', value: (t) => -(toMs(t.updated) || 0) },
];

export default function tasks(ctx) {
  const { state: s, ui } = ctx;
  ui.sort ||= { key: 'status', dir: 1 };
  const results = h('div', { class: 'table-results' });
  const draw = () => {
    const col = COLUMNS.find((c) => c.key === ui.sort.key) || COLUMNS[0];
    const rows = filterTasks(s.tasks, ui).sort((a, b) => {
      const x = col.value(a); const y = col.value(b);
      const c = typeof x === 'string' ? x.localeCompare(y, undefined, { numeric: true }) : x - y;
      return (c || a.id.localeCompare(b.id, undefined, { numeric: true })) * ui.sort.dir;
    });
    if (!rows.length) {
      results.replaceChildren(empty(s.tasks.length ? 'No matching tasks' : 'No tasks yet', s.tasks.length ? 'Clear the search or filters.' : 'Tasks appear once the plan is imported.', 'tasks'));
      return;
    }
    const head = h('tr', {}, COLUMNS.map((c) => {
      const active = c.key === ui.sort.key;
      return h('th', { scope: 'col', 'aria-sort': active ? (ui.sort.dir === 1 ? 'ascending' : 'descending') : null },
        h('button', { type: 'button', class: 'th-sort', 'data-key': `sort-${c.key}`, onClick: () => {
          ui.sort = { key: c.key, dir: active ? -ui.sort.dir : 1 }; draw();
          results.querySelector(`[data-key="sort-${c.key}"]`)?.focus();
        } }, c.label, h('span', { class: 'sort-arrow', 'aria-hidden': 'true' }, active ? (ui.sort.dir === 1 ? '▲' : '▼') : '')));
    }));
    const body = rows.map((t) => h('tr', { class: ctx.d.criticalSet.has(t.id) ? 'is-critical' : null, onClick: (e) => { if (!e.target.closest('button')) ctx.openTask(t.id); } },
      h('td', {}, h('button', { type: 'button', class: 'task-ref', 'data-key': `row-${t.id}`, onClick: () => ctx.openTask(t.id) }, h('span', { class: 'mono' }, t.id))),
      h('td', { class: 'td-title' }, t.title),
      h('td', {}, taskStatus(t)), h('td', {}, t.phase || '—'), h('td', {}, modelChip(t.model)),
      h('td', {}, riskChip(t.risk) || h('span', { class: 'muted' }, 'normal')), h('td', { class: 'num' }, t.priority ?? 50),
      h('td', { class: 'num' }, t.deps.length || '—'), h('td', { class: 'td-owner' }, t.owner || '—'),
      h('td', { class: 'muted nowrap' }, ago(t.updated))));
    results.replaceChildren(h('p', { class: 'muted small', role: 'status' }, `${rows.length} of ${s.tasks.length} tasks`),
      h('div', { class: 'table-wrap', 'data-keep-scroll': 'tasks-table', role: 'region', 'aria-label': 'Task table', tabindex: 0 },
        h('table', { class: 'table' }, h('caption', { class: 'sr-only' }, 'Tasks, sortable by column'), h('thead', {}, head), h('tbody', {}, body))));
  };
  draw();
  const statuses = [{ value: '', label: 'All statuses' }, ...Object.keys(STATUS_RANK).map((k) => ({ value: k, label: STATUS_LABEL[k] }))];
  return h('div', { class: 'page page-wide' },
    pageHead('Tasks', 'Every task in the plan. Sort by any column.'),
    taskFilters(ctx, ui, draw, [select('Filter by status', statuses, ui.status || '', (v) => { ui.status = v; draw(); }, 'status')]),
    results);
}

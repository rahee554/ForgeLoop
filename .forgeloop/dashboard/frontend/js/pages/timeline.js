// Timeline: Gantt chart and dependency graph.
import { h } from '../core/dom.js';
import { gantt, ZOOMS, autoZoom } from '../components/gantt.js';
import { dag } from '../components/dag.js';
import { pageHead, segmented, empty } from '../components/ui.js';
import { STATUS_LABEL } from '../core/model.js';

const LEGEND = ['done', 'review', 'running', 'blocked', 'ready', 'waiting'];

export default function timeline(ctx) {
  const { state: s, ui, route } = ctx;
  if (route.params.get('view') === 'deps') ui.view = 'deps';
  const view = ui.view || 'gantt';
  const rows = s.insights?.timeline || [];
  const rerender = () => ctx.rerender();
  const legend = h('ul', { class: 'legend' }, LEGEND.map((k) => h('li', {}, h('span', { class: `dot st-${k}`, 'aria-hidden': 'true' }), STATUS_LABEL[k])),
    view === 'deps' ? h('li', {}, h('span', { class: 'legend-line crit', 'aria-hidden': 'true' }), 'Critical path')
      : h('li', {}, h('span', { class: 'legend-line now', 'aria-hidden': 'true' }), 'Now'));
  const switcher = segmented('Timeline view', [{ value: 'gantt', label: 'Gantt', icon: 'timeline' }, { value: 'deps', label: 'Dependencies', icon: 'link' }], view,
    (v) => { ui.view = v; if (route.params.get('view')) ctx.go('timeline'); else rerender(); });

  let body; let tools = null;
  if (!rows.length) {
    body = empty('Nothing to chart yet', 'The timeline fills in as tasks are planned and claimed.', 'timeline');
  } else if (view === 'gantt') {
    const zoom = ui.zoom || autoZoom(rows);
    const chart = gantt(rows, ctx, zoom);
    tools = segmented('Zoom', Object.entries(ZOOMS).map(([value, z]) => ({ value, label: z.label })), chart.zoom, (v) => { ui.zoom = v; ui.scrolledToNow = false; rerender(); });
    body = h('div', { class: 'stack-s' }, chart.note ? h('p', { class: 'muted small', role: 'status' }, chart.note) : null, chart.node);
    if (!ui.scrolledToNow) {
      ui.scrolledToNow = true;
      requestAnimationFrame(() => { const wrap = document.querySelector('.gantt-wrap'); if (wrap) wrap.scrollLeft = Math.max(0, chart.nowX - wrap.clientWidth * 0.55); });
    }
  } else {
    body = h('div', { class: 'dag-wrap', 'data-keep-scroll': 'dag', role: 'region', 'aria-label': 'Dependency graph, scrollable', tabindex: 0 }, dag(s.tasks, ctx));
  }
  return h('div', { class: 'page page-wide' },
    pageHead('Timeline', view === 'gantt' ? 'When work started, how long it ran, and what is queued next.' : 'Columns are dependency depth; arrows point from a dependency to the task it unblocks.'),
    h('div', { class: 'toolbar' }, switcher, tools, h('div', { class: 'spacer' }), legend),
    h('div', { class: 'card card-flush' }, body));
}

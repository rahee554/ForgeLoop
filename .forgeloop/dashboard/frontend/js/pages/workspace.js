// Workspace: projects on this machine, AI runtime integrations, profile, settings, environment.
import { h } from '../core/dom.js';
import { icon } from '../components/icons.js';
import { pill } from '../components/badges.js';
import { pageHead, card, empty, code, jsonDetails, dl } from '../components/ui.js';
import { settingsCard, profileCard } from './settings-form.js';
import { ago, bytes } from '../core/format.js';

function projects(s) {
  const list = [...(s.projects || [])].sort((a, b) => (b.current - a.current) || (b.online - a.online) || (b.seen || 0) - (a.seen || 0));
  return card('Projects on this machine', list.length ? h('ul', { class: 'projects' }, list.map((p) => h('li', { class: ['project-row', p.current && 'is-current'] },
    h('span', { class: 'project-icon', 'aria-hidden': 'true' }, icon('folder', { size: 18 })),
    h('div', { class: 'project-main' },
      h('div', { class: 'row gap-s wrap' }, h('strong', {}, p.name),
        p.current ? pill('This dashboard', 'accent') : p.online ? pill('Online', 'live') : pill(p.exists ? 'Offline' : 'Missing', p.exists ? '' : 'warn')),
      h('code', { class: 'project-root', title: p.root }, p.root),
      h('span', { class: 'muted small' }, `Last seen ${ago(p.seen)}`)),
    p.online && !p.current && p.url ? h('a', { class: 'btn sm', href: p.url, target: '_blank', rel: 'noopener noreferrer' }, 'Open', icon('external', { size: 14 })) : null)))
    : empty('No other projects', 'Each ForgeLoop dashboard registers itself here.', 'folder'),
  { cls: 'span-2', sub: 'Registry at ~/.forgeloop/projects.json. Each project keeps its own plan and port.' });
}

function integrations(s) {
  const list = s.roster?.integrations || [];
  const cmds = [
    'python .forgeloop/scripts/agents.py session-start --runtime codex --session S1',
    'python .forgeloop/scripts/agents.py start --runtime codex --session S1 --agent A1 --type backend-engineer',
    'python .forgeloop/scripts/agents.py beat --runtime codex --session S1 --agent A1 --tool edit',
    'python .forgeloop/scripts/agents.py stop --runtime codex --session S1 --agent A1',
    'python .forgeloop/scripts/agents.py session-end --runtime codex --session S1',
  ].join('\n');
  return card('AI runtimes', h('div', { class: 'stack' },
    h('ul', { class: 'plain-list divided' }, list.map((x) => h('li', { class: 'integration' },
      h('span', { class: x.present ? 'ok-icon' : 'missing-icon' }, icon(x.present ? 'check' : 'x', { size: 15, label: x.present ? 'Present' : 'Missing' })),
      h('div', {}, h('strong', {}, x.name), h('div', { class: 'muted small' }, h('code', {}, x.path), ` · ${x.note}`))))),
    h('div', { class: 'stack-s' }, h('h4', { class: 'mini-title' }, 'Report activity from non-Claude runtimes'),
      h('p', { class: 'muted small' }, 'Claude Code reports through hooks automatically. Other runtimes call these so their agents show up on the Agents page:'),
      code(cmds, { label: 'Copy agent reporting commands' }))), { sub: 'Instruction files each runtime reads.' });
}

function environment(s) {
  const m = s.maintenance || {};
  return card('Environment', h('div', { class: 'stack' },
    dl([
      ['Project root', h('code', { class: 'break' }, s.root)],
      ['ForgeLoop version', s.version || '—'],
      ['Mode', s.policy?.mode || 'standard'],
      ['Logs', `${s.logs?.count ?? 0} files · ${bytes(s.logs?.bytes || 0)}`],
      ['Last maintenance', m.epoch ? ago(m.epoch) : 'never'],
      ['Stray candidates', String(m.strays?.candidates?.length ?? 0)],
    ]),
    jsonDetails('Environment report', s.environment || {}),
    jsonDetails('Policy (environment.json)', s.policy || {})));
}

export default function workspace(ctx) {
  const { state: s } = ctx;
  return h('div', { class: 'page' }, pageHead('Workspace', 'Projects, runtimes and configuration.'),
    h('div', { class: 'grid' }, projects(s), integrations(s), environment(s), profileCard(ctx), settingsCard(ctx)));
}

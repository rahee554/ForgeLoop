# Repository structure (v0.2.0)

Installed projects receive exactly three top-level entries (existing files are preserved):

```text
forgeloop.cmd
.claude/
  CLAUDE.md
  settings.json
  agents/
  skills/
.forgeloop/
  VERSION
  manifest.json
  config/environment.json
  scripts/                 CLI, provisioning, diagnostics, cleanup, installer
  core/                    task manager, quality gate, findings, agent registry
  project/plan.json        authoritative project, tasks, decisions, test/finding history
  dashboard/server.py
  dashboard/frontend/      local HTML, CSS and JavaScript
  dashboard/assets/        branding
  integrations/claude/    native hook adapter and permission profiles
  library/sources.json     reviewed external skill discovery sources
  docs/protocols/          concise agent-only commands and quality rules
  templates/               input examples and legacy upgrade hashes
  tests/                   regression and integration checks
  runtime/                 SQLite telemetry, transaction mutex, local reports (ignored)
  logs/                    generated logs (ignored)
  artifacts/               browser screenshots and generated results (ignored)
  backups/                 scoped local snapshots (ignored)
  archive/                 reversible adoption/upgrade archives (ignored)
```

The public source release also includes README, CONTRIBUTING, CHANGELOG, human docs and GitHub CI; these are not installed into user projects. Optional extension directories (other agent adapters, environment stacks, schemas, workflows, and additional testing suites) can be created as needed. Do not scatter generated files into application directories.

## Storage decision

The existing transactional plan and environment policy are retained as single authoritative JSON documents, not many duplicate config/task files. Writers are serialized by a SQLite transaction mutex that automatically releases on process exit; JSON writes use atomic replacement. Runtime Claude lifecycle records are in a separate SQLite database in WAL mode. This avoids duplicate task truth while preserving migration compatibility. Use CLI or dashboard to mutate tasks and settings; do not hand-edit a live plan. Runtime is local, not intended for shared network filesystems or distributed orchestration.

## Telemetry

Native Claude hooks -> metadata-only SQLite events and session/agent records -> localhost dashboard state API -> SSE change notification. An observed start is not a guaranteed process inventory; an agent that has not emitted events for 15 minutes is marked unconfirmed. Stop and session-end events reconcile known records. Model labels come from local agent definitions, not actual billing data. Raw prompts, tool inputs and tool outputs are not collected. Current process control, exact token/cost attribution and cloud/remote agents require additional verified integrations.

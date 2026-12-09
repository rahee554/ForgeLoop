# Changelog

## 0.7.2

- **Superseding a claimed task:** `project supersede OLD NEW --reason "why"` cancels OLD even while it is claimed, releases its lease, and moves its dependents to NEW. A late submit from OLD's lease is refused. Projects that renamed or split work by re-creating tasks can now finish the swap without asking the agent to release it.
- **Follow-ups:** `project followup ID "note"` turns a non-blocking review note into a planned task (`ID-F1`), so it is not lost.
- **Test lock:** only one `quality run` executes at a time across agents. A second run is refused with the holder's name. `quality run ID --background` starts a long run detached; `quality status` shows `running_test`; `quality stop` ends only the run ForgeLoop recorded.
- **Review evidence:** a review needs a file:line reference or raw run output (exit code or test counts). A bare verdict is refused.
- **Clearer error:** "Test predates task claim" now says to claim, run `quality run`, then complete.
- **Protocols:** `docs/protocols/review.md` and `testing.md` cover read-only reviewers, one test runner, background runs, follow-ups and not stopping other agents' processes. Projects receive these through the update adapter.
- **Runner chat:** the chat follows the newest message as text arrives, and stays at the bottom unless the owner scrolls up to read earlier messages.
- **Install and trust:** install no longer rewrites the owner's real `~/.claude.json` from tests, and a locked config is reported as a trust problem with the fix, instead of crashing the install.
- **Test suite:** the default run is fast unit tests (about 10 seconds). The slow end-to-end tests (install, runner, dashboard, update, hub) run only with `FORGELOOP_FULL_TESTS=1`.

## 0.7.1

- **CI:** the offline `pip install` test now installs `setuptools` and `wheel` before running. Windows 3.10 failed with `invalid command 'bdist_wheel'`. The test skips with a clear reason when `wheel` is missing, instead of failing.

## 0.7.0

- **Owner decisions:** every open question has an **Accept recommendation** button, and `fl.py project answer ID --recommended` records the recommended option without anyone picking it. The dashboard API accepts `recommended: true`. A question can only be answered once. Answered questions leave the open list at once and move into the history section; the decision is logged.
- **Tests:** the suite no longer starts the background update check in test projects (`FORGELOOP_NO_AUTO_UPDATE=1`), which had kept temp folders locked on Windows. The dashboard test helpers stop the whole server tree. New `tests/test_owner_answer.py` covers answering through the dashboard API.
- **Concurrency:** the plan allows 5 agents at a time (haiku 2, sonnet 2, opus 1), and the same limit is written to Claude's settings.
- **Docs:** `docs/SCREENSHOTS.md` (dashboard pages), README links to it, and the release notes for 0.6.10 remain below.

## 0.6.10

- **Automatic updates (FL-066):** `update auto-run` checks the recorded repo once a day and installs new engines side by side. Patch releases re-pin a project on its own, at a safe moment, with `previous` kept for rollback. Minor and major releases show as "available" until you run `update apply`. Off switches: `update.auto`, `FORGELOOP_NO_AUTO_UPDATE=1`, `CI`. Fixes the update check that read the wrong `source.json`.
- **Hub access:** this computer never needs the token. Other machines need the token from the hub, and the dashboard's switcher has "Share access with another machine" to show the LAN links (loopback only).
- **Pip install from git (FL-061):** `pip install .` from a clone or `pip install git+<repo>`, then `forgeloop setup`. A test installs into a clean venv.
- **Tests:** dashboard test helpers now stop the whole server process tree, so Windows no longer keeps temp folders locked.
- **Project:** MIT license (`LICENSE`), README badges, MCP and control section, author details.

## 0.6.9

- **Hub shows engine versions:** the project switcher shows each project's pinned engine and the engine its server runs (`pin 0.6.7 · engine 0.6.8` when they differ, `0.5 legacy` for old servers). `/api/identity` reports `engine`. The hub now always starts a 0.6 project through its own `.forgeloop/fl.py`, so its pin is honored even when the hub runs inside that project.
- **`forgeloop setup --prune`:** removes installed engines that no registered project pins. Pinned, current, just-installed and running versions are always kept; output lists `pruned` and `kept` with reasons.
- **Linux launcher:** the `forgeloop` sh shim is executable in git again, and CI runs `./forgeloop setup`, a project install and `fl.py status` on Ubuntu.

## 0.6.8

- **Keep every slot full:** the runner prompt tells the coordinator to launch sub-agents in parallel and refill from `answer next` as each finishes, instead of waiting for a whole batch.

## 0.6.7

- **Network hub:** `fl.py hub --host 0.0.0.0 [--port N]` serves the dashboard on the LAN. Any non-loopback host requires a token on every request: the `?token=` link sets an HttpOnly cookie, or send `Authorization: Bearer`. The token is created once in `~/.forgeloop/hub-token`, and the LAN URLs are printed at start.
- **Fix:** `fl.py hub --help` / `dashboard --help` print help instead of starting a server.

## 0.6.6

- **`runner start --bypass on|off`:** an owner opt-in, saved as `runner.bypass_permissions` in environment.json. Unattended Claude runs use `--permission-mode bypassPermissions`, and Codex runs `--dangerously-bypass-approvals-and-sandbox`. Deny rules and hooks still apply.

## 0.6.5

- **Self-unblocking work:** a refused claim returns `next_action` (review cap: the review tasks, oldest first; quota/file conflict: the running tasks; deps: the dependency tasks). `fl.py answer next` / MCP `next_work` give one prioritized queue (reviews, stale recovery, self-fixable blockers, ready tasks by critical path) with reasons and a parallel batch size within quotas.
- **Autonomy rules:** in autonomous mode agents never ask about plan matters. Over the review cap they run one reviewer per review task, which reruns the tests and then completes or reopens it. "Launch N" fills N agents from the queue. Owners are asked only about protected actions, and work continues meanwhile.
- **`project.py list --status --limit --brief --owner`.**
- **Docs:** `docs/FEATURES.md` (every feature: agent command, MCP tool, dashboard page, data location) and `docs/MCP.md` (registration, verification, tool table, troubleshooting). The repo registers its own MCP server in `.mcp.json`.

## 0.6.4

- **Task-based agent names:** sub-agents are named `<TASK-ID> <3-5 word title>`, never "Work ForgeLoop task". The worker-<model>-<effort> agents are replaced by role names: implementer-quick and implementer (Sonnet) and implementer-deep (Opus). `update` deletes unedited old workers and archives edited ones. The dashboard shows `<ID> <title>` for generic labels.

## 0.6.3

- **Setup guide:** `docs/INSTALL.md` (also shipped to projects as `.forgeloop/docs/protocols/install.md`): global setup on Windows, Linux and macOS, adding a project, migrating, and a symptom-to-fix troubleshooting table, with the expected output of every command.
- **forgeloop-setup skill:** agents self-heal by following the guide. The catalog AGENTS.md says what to do when the engine is missing, and the README points to the guide and lists what is global and what is per project.
- **`doctor` prints the exact fix** for every problem, and checks the engine pin, the MCP registration, PATH and folder trust.
- **`setup --path`** adds `~/.forgeloop/bin` to your user PATH (Windows: user-level registry only); without it, setup prints how.
- **Launcher:** a project pinned to an older version of the same major finds the newest installed engine (same major.minor first) and is told to run `update apply`. With no engine it says "no engine found" and names `forgeloop setup` and `fl.py vendor`.

## 0.6.2

- **Learning loop:** `fl.py learn` with a required category (workflow, owner-style, project, structure, errors, testing, performance, tooling), `summary` (cached per-category lines, counts and trend), per-category `distill`, `confirm`/`refute`/`delete`. Failed tests, resolved blockers and owner answers or decisions are captured automatically; maintenance prunes expired lessons.
- **Lessons page** in the dashboard: category summary cards, filter chips, confirm/refute/delete and add, live over the WebSocket. MCP: `learn_add`, `learn_list`, `learn_summary`, `learn_distill`.
- **Skills and docs:** project-architect, project-ponytail, project-docs and project-skill-scout; design and skills protocols; `docs/COVERAGE.md`; README refresh. The lean-engineering and readme-maintenance skills are replaced.

## 0.6.1

- **Live updates over WebSocket:** `/api/ws` (RFC 6455, standard library): a full snapshot on connect, then small deltas with a sequence number; reconnect with `?since=SEQ&epoch=E` to replay what was missed. The hub proxies `/p/<key>/api/ws`. The UI reconnects with backoff, falls back to SSE after three failures, and shows a live/offline dot that says which transport is in use.
- **MCP server:** `forgeloop mcp` (stdio JSON-RPC): plan (plan_goal, split_task, estimate, critical_path, forecast), organize (prioritize, merge_duplicates, rephase, assign, review_backlog), fix (triage_findings, resolve_blockers, recover_stale, doctor_fix), analyze (health, risks, bottlenecks, velocity, drift, report), search (plan, docs, code; `rg` or a Python walk), research_note, runner, ask/answer, task_start/task_finish. Writes run the same `project`, `findings` and `runner` commands as `fl.py`. Registered in `.mcp.json` and approved in settings by install, update and configure.
- **New plan commands:** `project split`, `merge`, `rephase`, `assign`, `priorities`.
- **Dashboard:** Status page (MCP registration and live probe, Claude Code, Codex, engine, update, runner), "Startable now" with a Start button per task and Start next (runner focus), Tests page (run the configured `testing.command`, keep runs, read output), Logs page (runner, maintenance, hooks; tail and filter).
- Hooks and maintenance write `logs/hooks.log` and `logs/maintenance.log`.
## 0.6.0

- **Global engine:** the engine is the `forgeloop` package in `src/`. `forgeloop.cmd setup` installs it to `~/.forgeloop/engines/<version>/`, side by side with other versions, and writes `~/.forgeloop/bin/forgeloop`.
- **Projects hold only what they need:**
  - `.forgeloop/fl.py` (a 30-line launcher), `VERSION` (the pin), config, plan, protocol docs and input examples;
  - `AGENTS.md`, `.claude/` and `forgeloop.cmd`.
  - No engine code is copied, unless you pass `install --vendored` or run `fl.py vendor` (for CI and cloud agents).
- **Launcher:** it prefers the vendored engine, then the pinned engine, then the newest engine with the same major.minor (with a warning), then an importable package. Otherwise it prints a hint to run `setup`.
- **One CLI:** `python .forgeloop/fl.py <command>` (`python -m forgeloop` from the repo). Every `python .forgeloop/scripts/X.py` is now `python .forgeloop/fl.py X`. Claude hooks are `fl.py hook lifecycle|bash-guard`.
- **`update`:**
  - `update apply [--to VERSION] [--dry-run]` re-pins `VERSION` and refreshes only the managed files the project has not edited. The newer engine runs its own update.
  - `update apply --mode global` migrates a 0.5 project:
    - removes unedited engine folders from `.forgeloop/` and archives edited ones to `.forgeloop/archive/legacy-engine-<ts>/`;
    - rewrites old command paths in edited instruction files;
    - regenerates the settings hooks;
    - keeps the plan, config, docs and your agents.
- **Update check:** the daily check compares the pinned version with the newest installed engine and the source repo.
- **Repo:**
  - tests moved to `tests/` (33, including launcher, vendor and 0.5-migration tests built from the 0.5.1 tree);
  - `pyproject.toml` added;
  - maintainer `AGENTS.md`, `CLAUDE.md` and `.claude/` added;
  - ForgeLoop manages its own development from a local, ignored `.forgeloop/`.

**Migrating a 0.5 project:**
1. Stop its dashboard and runner.
2. In this repo, run `forgeloop.cmd setup`.
3. In the project, run `~/.forgeloop/bin/forgeloop update apply --mode global --dry-run`. Review the output, then run it again without `--dry-run`.
4. Run `python .forgeloop/fl.py doctor`.

## 0.5.1

- Runner: "Start working" on the dashboard, or `runner.py start`, runs the project unattended. A supervisor launches headless Claude Code or Codex sessions while ready or review work remains, pauses when there is no progress, and shows a live log. It can focus on chosen tasks.
- Action center on Overview: whether work is running and why not, what needs the owner, what is next, and start, stop and resolve buttons. New Blockers page, where owner decisions are resolved and recorded from the UI.
- Owner decisions: agents record questions with options and a recommendation (`project.py ask`). The owner answers on the new Owner decisions page. Answers are stored as owner decisions linked to the question and tasks, and unblock those tasks. Decisions carry who made them and the linked tasks.
- Responsive layout for every page; large plans render quickly.
- Autonomous page (run status, start and stop, live log, needs-you, next-up), a one-line run strip on Overview, and a compact agent hierarchy graph (session → agents → nested sub-agents, with labels, model tiers and durations).
- Runner fixes: refuses to start in a folder Claude Code has not trusted (exact path match), and runs with project settings only, so personal user-level hooks that wait for a person cannot stall unattended sessions.
- Telemetry: sub-agents record their parent, label and type; sessions record their kind and go idle after 10 min of silence. Live updates no longer refetch the full state every 2 s.
- Hub: works with projects still on older versions, and caches registry lookups (a stuck page was traced to this).

## 0.5.0

- Versioned installs: every project records where its ForgeLoop came from (`.forgeloop/source.json`) and a hash of each managed file (`.forgeloop/installed.json`).
- Daily update check: runs in the background at session start, at most once a day. The session brief and the dashboard show when a newer version exists.
- Safe updates: `update.py apply` replaces only the files the project has not edited. Edited files are kept and the new version is staged for review. Plan, config, settings and AGENTS.md are never overwritten, and settings are regenerated afterwards. `update.py adopt` records installs made before 0.5, recognising any past ForgeLoop version as unedited.
- One port for every project: `forgeloop.cmd dashboard` opens the hub at http://127.0.0.1:8765/p/<project>/. The hub starts each project's own server on a private port when it is first opened, and proxies requests, including live updates, to it. Projects keep their own version, plan and token. Older dashboards still work behind the hub.
- Project switcher: every page has a searchable switcher (Ctrl+K) showing each project's progress, version, mode and updates. It can start offline dashboards. The Workspace project table supports sorting, start, copy path and forget.

## 0.4.0

- Fully autonomous mode: the owner grants permissions once (`autonomy.py request|grant`, `configure.py --mode autonomous`). After that nothing prompts. Ungranted actions are refused, not asked, and the agent records an owner-decision block and moves on. The Stop hook keeps the session working while ready or review tasks remain, with a no-progress guard.
- Scope-based install: only the agents and skills that match the project's detected stack are copied (`templates/catalog.json`, `--tags`, `--all-agents`). project-onboard writes project-specific agents for whatever is missing.
- project-onboard runs end to end without waiting: it infers and records assumptions as decisions instead of asking.
- `migrate-import` adopts an existing plan (tasks, findings, decisions) and relaxes dependencies of done tasks on unfinished ones, with a report. `import-markdown-tasks.py` converts markdown task folders.
- Many projects on one machine: dashboards bind their port exclusively (Windows let two share 8765), fall back to the next free port, and expose `/api/identity` so the project list shows each project's real URL. Deleted or temporary projects are hidden; tests no longer write to the real registry.
- doctor checks autonomous settings; shell guard denies instead of asking in autonomous mode.

## 0.3.0

- Works with any agent: `AGENTS.md` shared contract (Codex, Cursor, Copilot, Gemini and others). `agents.py` reports non-Claude sessions to the dashboard.
- Never stop halfway: `block` requires a kind; dependency blocks need an existing fix task. New execution, plan, hygiene and runtimes protocols.
- Short instructions: `AGENTS.md` and `.claude/CLAUDE.md` are link indexes; agents load one protocol at a time.
- Plan health: stale work, review backlog (enforced on claim), critical path, bottlenecks and duplicates via `answer.py health|search|critical`.
- Duplicate-task guard on import. Task timestamps for timelines. Events archived to keep the plan small. No-op transactions no longer rewrite the plan.
- `doctor` checks instruction size and drift, portability, permissions, hooks, agent tool hygiene and root clutter.
- Bash hygiene guard hook; session-start brief with health and next tasks; scratch area with expiry; commit size warning.
- Multi-project registry (`~/.forgeloop/projects.json`, `forgeloop.cmd projects`).
- New dashboard (light/dark, kanban board, Gantt timeline, dependency graph, live agents per runtime) and new logo.
- Stack-specific agents moved to `.forgeloop/library/agents` for on-demand install.

## 0.2.0

- Moved ForgeLoop internals to `.forgeloop/`; retained minimal native Claude integration in `.claude/`.
- Added single `forgeloop.cmd` launcher and cross-platform Python dispatcher.
- Added metadata-only SQLite agent/session telemetry with SSE dashboard notifications.
- Replaced manual plan file locks with SQLite-serialized JSON writes.
- Added conflict-aware clean install and explicit v0.1.0 migration with archival.
- Preserved the original planning, testing, findings, Git, backup and maintenance flows.
- Added lifecycle, SSE, install and migration regression tests.

## 0.1.0 — initial reusable harness
- Stack discovery, onboarding, dependency planning and collision-safe existing-project installation.
- JSON project state, scoped task claims, model quotas, blockers, test evidence, findings, review gates, commits and backups.
- Localhost dashboard with settings and priority editing; compact agent CLI.
- Specialist agents, low-token visual review, optional Playwright checks, toolchain provisioning and build guidance.
- Stray-file maintenance, log retention, reversible migration, starter CI and contribution workflow.

This records changes to ForgeLoop itself. Each adopted project has its own live event-based changelog in the dashboard and `answer.py changelog`.

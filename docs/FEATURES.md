# ForgeLoop features, per project

`FL` = `python .forgeloop/fl.py` (run in the project). `P` = `FL project`, `Q` = `FL quality`. MCP tool names are for server `forgeloop` ([MCP.md](MCP.md)). Dashboard pages are in the left nav (`FL dashboard`). All project data lives under `.forgeloop/` in that project; the engine is global ([INSTALL.md](INSTALL.md)). Never edit `plan.json`; change it only through `P` or the MCP tools.

| Data | Path (per project) |
|---|---|
| plan, tasks, events, decisions, questions, tests, backups, findings | `.forgeloop/project/plan.json` (local, git-ignored) |
| lessons | `.forgeloop/project/lessons.json`, `lessons-summary.json` |
| settings, quotas, grants | `.forgeloop/config/environment.json` |
| logs, test logs | `.forgeloop/logs/` |
| runner state and logs | `.forgeloop/runtime/runner/` |
| runtime caches, plan lock | `.forgeloop/runtime/` |
| backups | `.forgeloop/backups/` |
| skills, agents | `.claude/skills/`, `.claude/agents/` |
| MCP registration | `.mcp.json` |

## 1. Plan, tasks, DAG
| | |
|---|---|
| What | The plan is a DAG of tasks (`id`, `title`, `acceptance[]`, `files[]`, `deps[]`, phase, model tier, risk, priority). Import is atomic and validated; a task is ready when its deps are done. |
| Agent | `P import tasks.json`, `P ready`, `P status`, `P show ID`, `P validate`, `P split ID parts.json`, `P merge KEEP DROP`, `P rephase ID PHASE`, `P assign ID haiku/sonnet/opus`, `P priority ID 0..100`. MCP: `plan_goal`, `split_task`, `merge_duplicates`, `rephase`, `assign`, `prioritize`, `critical_path`, `estimate`, `forecast`, `bottlenecks`, `health`, `search` |
| Owner | Overview, Board, Tasks, Timeline, History pages |
| Data | `plan.json` (`tasks`, `events`) |

## 2. Claim, review, complete
| | |
|---|---|
| What | A task moves planned, running (lease), review, done. Review must be by someone other than the owner; completion needs a passing registered required test. |
| Agent | `P claim ID AGENT` (returns a lease; keep it private), `P submit ID LEASE "evidence"`, `P review ID REVIEWER pass/fail "evidence"`, `P complete ID`, `P release ID LEASE "reason"`, `P reopen ID "why"`. MCP: `task_start`, `task_finish` (outcome submit/release/block), `review_backlog` |
| Owner | Board and Tasks pages show status; Quality shows open findings |
| Data | `plan.json` (`tasks[].lease`, reviews, events). Verified failure: `P complete` without a test prints `No required test registered` |

## 3. next_work and self-unblocking
| | |
|---|---|
| What | One queue of what to do next without asking the owner: reviews (first when over the review cap), stale recovery, self-fixable blockers, then ready tasks, each with a reason and a parallel batch size. |
| Agent | `FL answer next` (also `answer summary`, `blockers`, `task ID`, `testing`, `policy`, `tree --limit 30`). MCP: `next_work`, `resolve_blockers`, `recover_stale`, `triage_findings`. Stale running task: `P recover ID "agent stopped"` |
| Owner | Overview and Autonomous pages |
| Data | computed from `plan.json`; nothing stored |

## 4. Quotas
| | |
|---|---|
| What | Limits on parallel agents: total 8, haiku 4, sonnet 3, opus 1, spawn depth 2, one slot reserved for blockers (defaults; `answer summary` shows `limits`). Review cap 10. |
| Agent | `FL configure --mode standard --total 8 --haiku 4 --sonnet 3 --opus 1 --apply`; claim enforces them |
| Owner | Settings form on the Workspace page; Agents page shows running agents |
| Data | `config/environment.json` |

## 5. Autonomous mode and grants
| | |
|---|---|
| What | Unattended work needs explicit grants (`edit`, `shell`, `agents`), then autonomous mode. Hooks (`bash-guard`) still block dangerous commands. |
| Agent | `FL autonomy request`, `FL autonomy grant NAME... [--all]`, `FL autonomy revoke NAME`, `FL autonomy status`, then `FL configure --mode autonomous --apply`; start a new session |
| Owner | Autonomous page; Workspace settings |
| Data | `config/environment.json`; `.claude/settings.json` (regenerated) |

## 6. The runner
| | |
|---|---|
| What | A supervised unattended loop that runs the agent runtime (Claude or Codex) until no work is left or owner-blocked work remains. Refuses outside autonomous mode and in untrusted Claude folders. |
| Agent | `FL runner start [--runtime claude/codex] [--focus ID,ID]`, `stop`, `status`. MCP: `runner` |
| Owner | Autonomous page: **Start working** (whole plan), per-task **Start**, **Start next**, and the **Startable now** panel (planned tasks with all deps done) |
| Data | `.forgeloop/runtime/runner/` (state and logs; Logs page, Runner tab). Verified: outside autonomous mode `runner start` prints the autonomy fix |

## 7. Owner questions and decisions
| | |
|---|---|
| What | Agents ask structured questions (2-4 options plus a recommendation; the dashboard adds "Other"). The answer is recorded as a decision and unblocks linked tasks. Question text must be long enough (`Question too short` otherwise). |
| Agent | `P ask "Question text" --option A --option B --recommend 0 --task ID --context "..."`, `P answer Q-0001 --choice 1 --text "..."`, `P withdraw Q-0001 "reason"`, `P decision "text" [--task ID]`. MCP: `ask`, `answer` |
| Owner | Owner decisions page (answer open questions, record and search decisions); the nav badge counts open questions |
| Data | `plan.json` (`questions`, `decisions`) |

## 8. Blockers
| | |
|---|---|
| What | A running task is blocked with a kind: dependency, owner-decision, credentials, capacity, external. Owner-only kinds wait for the owner; others are self-fixable. |
| Agent | `P block ID LEASE "reason"`, `P import fixes.json`, `P attach-dep ID FIX`, `P unblock ID "resolution"`. MCP: `task_finish outcome=block`, `resolve_blockers` |
| Owner | Blockers page |
| Data | `plan.json` (`tasks[].blocker`) |

## 9. Lessons
| | |
|---|---|
| What | Short lessons (max 300 chars) in categories workflow, owner-style, project, structure, errors, testing, performance, tooling. Repeating one raises confidence. `task_start` returns the relevant ones. `distill` lists candidates to fold into skills, agents or AGENTS.md. |
| Agent | `FL learn add "text" --category testing [--tags a,b --kind worked/failed/convention --task ID]`, `learn list [--category C --tags a,b]`, `learn summary`, `learn distill [--category C]`, `learn prune [--apply]`, `learn confirm/refute/delete ID`. MCP: `learn_add`, `learn_list`, `learn_summary`, `learn_distill` |
| Owner | Lessons page |
| Data | `project/lessons.json`, `project/lessons-summary.json` |

## 10. Design skills
| Skill | Use | Output |
|---|---|---|
| `project-architect` (Opus) | research and design before planning | `docs/ARCHITECTURE.md`, `STRUCTURE.md`, ADRs, `BEST-PRACTICES.md` with sources; ADRs recorded via `P decision` |
| `project-ponytail` | critique the draft plan | verdict per task: keep, simplify, merge, drop, defer; applied only through `P` |
| `project-docs` | write and update docs against verified behavior | concise docs |
| `project-skill-scout` | find and vet third-party skills | notes via `project-research` (MCP `research_note`) |

Agents: `.claude/skills/<name>/SKILL.md`, invoked by name (`/project-architect`) or by the onboarding order in [design.md](../src/forgeloop/docs/protocols/design.md). Owner: the Workspace page lists installed skills and agents. Data: `.claude/skills/`, project docs under `docs/`.

## 11. Roundtable and critique
| | |
|---|---|
| What | Independent reviewers (not the task owner) challenge a plan or change; findings are triaged and verified. |
| Agent | Skill `project-roundtable`; `FL findings ...` (list, triage, verify); MCP `triage_findings`; protocol [review.md](../src/forgeloop/docs/protocols/review.md) |
| Owner | Quality page (open findings) |
| Data | `plan.json` (`findings`) |

## 12. Testing and the Tests page
| | |
|---|---|
| What | Tests are registered as executable argv (no shell) with task ids and fingerprint paths. A change to a fingerprinted file makes a test stale. Failing or stale required tests block completion. |
| Agent | `Q register test.json` (template `.forgeloop/docs/templates/test.json`), `Q run TEST_ID`, `Q status`, `FL answer testing [ID]`, `FL browser spec.json` |
| Owner | Tests page (runs, status, live run indicator); Quality page |
| Data | `plan.json` (`tests`); run logs `.forgeloop/logs/test-<id>.log` |

## 13. Logs
| | |
|---|---|
| What | Hook, test, maintenance and runner logs, redacted at source. Old generated logs are pruned by policy. |
| Agent | `Q clean-logs [--apply]`, `FL maintenance` |
| Owner | Logs page (tabs incl. Hooks and Runner) |
| Data | `.forgeloop/logs/`, `.forgeloop/runtime/runner/` |

## 14. Status (MCP, Claude Code, Codex)
| | |
|---|---|
| What | One page showing whether the MCP server is registered and answers `initialize`, Claude Code and Codex are installed, the folder is trusted, hooks work, and the runner state. |
| Agent | `FL doctor` for the same checks with fixes; MCP `doctor_fix` |
| Owner | Status page |
| Data | read from `.mcp.json`, `.claude/settings.json`, `runtime/runner/` |

## 15. WebSocket live updates
| | |
|---|---|
| What | The dashboard connects to `/api/ws` (full snapshot, then deltas, resumable with `?since=`), reconnects with backoff and falls back to SSE. The header shows Live, Reconnecting or Offline and the transport. |
| Agent | none needed |
| Owner | automatic; no refresh needed |
| Data | none (derived from plan and runtime state) |

## 16. Hub and project switcher
| | |
|---|---|
| What | One hub port (8765) serves every project at `/p/<key>/`; each project runs its own dashboard process on a free port. |
| Agent | `FL dashboard` (opens the project in the hub), `FL projects` (registry), `FL hub` (starts the hub: it runs in the foreground) |
| Owner | project switcher in the header |
| Data | global `~/.forgeloop/projects.json` (set `FORGELOOP_HOME` to move it); port override `dashboard.preferred_port` in `config/environment.json` |

## 17. Versions, update, global engine, vendor
| | |
|---|---|
| What | The engine lives once per machine in `~/.forgeloop/engines/<version>/`; each project pins a version. Update is safe: your edits are kept. |
| Agent | `FL version`, `FL update check [--force]`, `FL update apply [--to VERSION] [--dry-run]`, `FL update apply --mode global` (0.5 projects), `FL update adopt`, `FL vendor` (copy into `.forgeloop/engine` for CI; delete it to go back), machine: `forgeloop setup` |
| Owner | update notice and Status page |
| Data | `.forgeloop/VERSION`, `installed.json`, `source.json`, `runtime/update.json`; global `~/.forgeloop/` |

## 18. Doctor
| | |
|---|---|
| What | Checks Python, git, runtimes, engine pin, MCP registration, PATH, hooks and trust; each problem prints its fix. |
| Agent | `FL doctor`; MCP `doctor_fix apply=true` for safe repairs |
| Owner | Status page |
| Data | none |

## 19. Stray clean
| | |
|---|---|
| What | Finds files changed outside any task or plan (strays). Preview by default; deletes only with `--delete`. |
| Agent | `FL clean-stray [--delete]` (prints `N candidate(s); N deleted; N skipped`). Run before committing. MCP `drift` |
| Owner | Overview and Quality pages |
| Data | none |

## 20. Backups
| | |
|---|---|
| What | Snapshot of files before a risky edit, tied to a claimed task; kept until the commit is verified. |
| Agent | `Q snapshot ID path1 path2` (task must be claimed), `Q commit ID[,ID] "type: message"` (cleans verified backups), `Q cleanup-backups` |
| Owner | Quality page |
| Data | `.forgeloop/backups/`; entries in `plan.json` (`backups`) |

## 21. The changelog
| | |
|---|---|
| What | `CHANGELOG.md` in the engine repo lists every change per version; each batch bumps the patch version. |
| Agent | `FL update check` shows current and latest; `FL update apply --dry-run` previews what changes in the project |
| Owner | read `CHANGELOG.md` before updating |
| Data | engine repo `CHANGELOG.md` |

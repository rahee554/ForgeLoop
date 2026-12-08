<p align="center"><img src=".forgeloop/dashboard/assets/logo.svg" alt="ForgeLoop — Plan, build, verify, improve" width="560"></p>

# ForgeLoop · v0.2.0

**A reusable, local-first project operating system for Claude Code.** Plan a new project or adopt an existing one, dispatch specialized agents, track dependencies and evidence, and turn verified work into scoped Git commits. Use it with Rust, Go, Laravel/PHP, TypeScript, Python, hybrid stacks, or any other project. It is not a framework for your application.

## Quick start

Requirements: Python 3.10+, Git, and an installed/authenticated Claude Code CLI. Use a current Claude Code release; native nested/concurrent-agent behavior depends on CLI support. Core dashboard and project scripts have no external Python or Node dependencies. The installed layout adds only `.forgeloop/`, `.claude/`, and `forgeloop.cmd`.

### New project
1. Extract the repository into a new project directory. Initialize Git (`git init`) if needed.
2. Launch `forgeloop.cmd dashboard` on Windows or `python .forgeloop/scripts/main.py dashboard` on Linux/macOS. Open the printed localhost address (default 8765, with a free-port fallback).
3. Launch `forgeloop.cmd claude` / `python .forgeloop/scripts/main.py claude`, or run `claude` in the project root.
4. Ask Claude to run `/project-onboard`, answer the missing questions, approve the scope, then run `/project-run`.

### Existing project

From the extracted ForgeLoop directory, preview the installation:

```sh
python .forgeloop/scripts/install.py /path/to/existing/project
python .forgeloop/scripts/install.py /path/to/existing/project --apply
```

Existing files are never silently overwritten. Merge listed conflicts (particularly `.claude/CLAUDE.md`, settings and `.gitignore`) before enabling hooks. Existing README, CI, and contribution docs are left alone by default. Onboard in the target directory. Claude asks whether to retain/merge, modernize, or audit the old project-management setup. `/project-migrate` audits documents and AI configuration, proposes obsolete/redundant files, and archives approved files reversibly. It does not infer staleness from age or erase existing task history.

### A prompt to give Claude

> Read .claude/CLAUDE.md and run /project-onboard. Inspect the actual repository, identify the stack and toolchains, and ask only unresolved scope, migration and permission questions. Propose a full dependency-based plan and environment setup. After approval, run /project-run autonomously within the configured budget and agent limits, using tests, critique, fixes and verified commits. Preserve existing user code and documentation unless explicitly approved for migration.

## What is included

| Area | Capability |
|---|---|
| Dashboard | Overview, dependency-aware tasks, editable priorities, agent quotas, project profile, testing and gaps, findings/fixers, changelog, commits/backups, activity, decisions, environment and settings. Native hook-observed agent/session registry in SQLite, SSE change notifications, and fallback refresh. |
| Planning | Persistent JSON DAG, explicit scope, acceptance criteria, risk, file ownership, dependency validation, blocker and fix tasks. |
| Agents | Stack specialists, model/effort variants, coordinator, blocker resolver, security reviewer, visual Haiku reviewer and ten independent critique roles. |
| Testing | Registered commands, actual exit codes, timestamps, logs, fingerprints, review evidence, persistent findings, fix and re-test gates. Optional Playwright runner. |
| Git and recovery | Scoped snapshots, task/batch/manual commit policy, preservation of unrelated changes, backup cleanup after passing tests and verified commit. |
| Maintenance | Safe zero-byte stray-file detection; pre-commit and periodic maintenance; generated log retention. |
| Environment | Manifest/toolchain inventory, reviewed dependency provisioning, isolated Python environment, host/WSL/Docker/VM build guidance, Rust incremental compilation and cache policies. |
| Token efficiency | Compact terminal JSON answers, selective skill loading, Haiku-low screenshot review, deterministic checks before visual review, lean engineering inspired by Ponytail. |
| Adaptability | Onboarding, reusable custom skills, external skill source registry, runtime skill creation workflow, reversible migration. |

## Execution workflow

```mermaid
flowchart TD
  A[Inspect and ask missing questions] --> B[Environment and dependency plan]
  B --> C[Validate task DAG and priorities]
  C --> D[Claim scoped task and snapshot]
  D --> E[Implement and run registered tests]
  E --> F{Tests and independent critique pass?}
  F -->|No| G[Record finding and schedule fixer]
  G --> E
  F -->|Yes| H[Complete task and commit task or batch]
  H --> I[Verify commit and release eligible backup]
  I --> J[Update changelog and relevant docs]
  J --> C
```

A blocker gets a linked fix task; agents continue independent work while the dependency is resolved. The plan stays authoritative. Reviewers receive evidence, not the entire repository. High-risk changes have a multi-reviewer quorum. Security findings must be resolved rather than voted away.

## Terminal interface

Run from the target project root:

```sh
python .forgeloop/scripts/answer.py summary
python .forgeloop/scripts/answer.py next --limit 5
python .forgeloop/scripts/answer.py task TASK-001
python .forgeloop/scripts/answer.py blockers
python .forgeloop/scripts/answer.py findings
python .forgeloop/scripts/answer.py runs
python .forgeloop/scripts/answer.py changelog
python .forgeloop/scripts/environment.py
python .forgeloop/scripts/clean-stray.py
```

See the [command protocol](.forgeloop/docs/protocols/commands.md) for mutation commands, test registration, review, commit and maintenance examples.

## Settings and permissions

The default is eight concurrent claimed tasks (four Haiku, three Sonnet, one Opus), with depth two. Edit supported fields in the dashboard or `.forgeloop/config/environment.json`. The task store reads updated policy; native Claude concurrency settings need regeneration and a session restart. Use `forgeloop.cmd configure --apply` or `python .forgeloop/scripts/configure.py --apply`. The task store enforces claimed task quotas; reviewer and nested process quotas rely on the coordinator.

Standard mode uses native Claude permission prompts for sensitive actions. Isolated development mode explicitly opts into bypass; it is **not a security sandbox**. Do not enable it in an untrusted repository, on a machine with valuable credentials or for production. See [configuration](docs/CONFIGURATION.md). No automatic push. Stray-file deletion is opt-in; report-only by default. The dashboard binds localhost and does not execute arbitrary commands.

## Repository layout

```text
MyProject/
  forgeloop.cmd              Single menu and command dispatcher
  .claude/                   Native instructions, agents, skills, settings
  .forgeloop/
    config/                  Editable JSON policy
    core/                    Task, quality, findings and telemetry engines
    scripts/                 Direct CLI commands and installer
    project/                 Persistent project plan and task history
    dashboard/               Local server, frontend and branding
    integrations/claude/     Lifecycle hooks and permission profiles
    library/                 Skill sources
    docs/protocols/          Compact agent instructions
    templates/               Examples and migration metadata
    runtime/                 SQLite agent registry and transaction lock
    logs/                    Generated test and setup logs
    artifacts/               Browser outputs
    backups/                 Scoped snapshots
    archive/                 Reversible migration archives
    tests/                   Regression tests
```

Only three top-level entries are added by the installer. Public repo documentation and CI are separate. See [structure](docs/STRUCTURE.md) for storage details. Single authoritative JSON policy and plan files deliberately avoid duplicated task/config truth; SQLite handles runtime telemetry and writer serialization. Optional stack-specific directories are created on demand.

### Upgrade v0.1.0

Stop all old Claude sessions and the dashboard. Switch to standard mode first, and resolve outstanding running tasks. From the v0.2.0 source directory:

```sh
python .forgeloop/scripts/install.py /path/to/project --upgrade-v01
python .forgeloop/scripts/install.py /path/to/project --upgrade-v01 --apply
```

Review conflicts before applying. Customized native configuration must be merged explicitly. The installer archives the legacy `.claude/.project` tree, keeps the plan and policy, copies retained backups and old logs, and retires known unchanged legacy launchers. It leaves unrelated user files and unknown/customized files alone. Old `.log` data remains in place for safety. Never run two different ForgeLoop versions against one project simultaneously.

### Universal launcher

```cmd
forgeloop.cmd
forgeloop.cmd start
forgeloop.cmd dashboard
forgeloop.cmd claude
forgeloop.cmd doctor
forgeloop.cmd setup
forgeloop.cmd configure --apply
forgeloop.cmd answer agents
forgeloop.cmd answer sessions
forgeloop.cmd answer next
forgeloop.cmd test run TEST-001
forgeloop.cmd clean
```

On Linux/macOS replace `forgeloop.cmd` with `python .forgeloop/scripts/main.py`. Use `help` for the complete dispatcher command list. `restore` refers to approved migration-archive restoration, not automatic rollback of application changes. `update` invokes the local installer from a release directory, not an unattended network updater.

### Live agents

The dashboard consumes real Claude hook events when hooks are enabled in local sessions. The registry tracks agent/session IDs, configured model labels, last observed tool and elapsed time. It does not fabricate running agents from task claims. An absent stop event makes an older agent unconfirmed, rather than proving it still runs. This release has tested hook payload ingestion and dashboard transport; it has not executed a live authenticated Claude session.

## Documentation and contribution

[Configuration](docs/CONFIGURATION.md) · [Workflow](docs/WORKFLOW.md) · [Testing](docs/TESTING.md) · [Structure](docs/STRUCTURE.md) · [Verification](docs/VERIFICATION.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

```sh
python -m unittest discover -s .forgeloop/tests -v
```

## Scope and limitations

ForgeLoop is a working local project-state harness, not a standalone LLM scheduler: Claude itself executes and coordinates agents. Native agent features depend on CLI/version/provider support; cost/token ceilings and reviewer quotas are workflow policies rather than API-level enforcement. No live authenticated Claude sessions were run during packaging. Native hooks were tested with documented payload fixtures. Exact model usage, token attribution, cancellation, worktree federation and remote agent monitoring are not implemented. The optional local Playwright runner requires a separately approved installation; no mandatory MCP server is installed. Third-party skill sources are discoverable, not blindly downloaded or installed. Toolchain inventory and locked dependency setup are implemented for supported manifests; system packages, custom platforms and VM transfers require project-specific execution and review. Runtime reports and logs are local. GitHub CI is supplied but has not been run on GitHub. Repository license and public name availability are not yet established.

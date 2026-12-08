# Autonomous mode

The owner grants permissions once; after that agents never ask questions and work until the plan is finished.

## Owner, once
1. `python .forgeloop/scripts/autonomy.py request` writes `.forgeloop/project/autonomy-request.md`: what is needed and why.
2. Grant: `python .forgeloop/scripts/autonomy.py grant edit shell agents web git-commit install containers` (or `--all`).
3. `python .forgeloop/scripts/configure.py --mode autonomous --apply`, then start a new session.

Run unattended: click **Start working** on the dashboard or run `python .forgeloop/scripts/runner.py start`. The runner keeps starting headless sessions (Claude Code or Codex) while work remains. It pauses after two sessions without plan progress, and stops when only owner-blocked work is left. Resolve owner blockers on the dashboard's Blockers page.

Revoke with `autonomy.py revoke NAME`; leave with `configure.py --mode standard --apply`.

## What it does
- **No prompts.** Granted tools are allowed. Everything else is refused immediately: deny rules plus the PermissionRequest hook. Nothing waits for a person.
- **Never allowed:**
  - force push, push to main, merge, tag, release or publish
  - hard reset, sudo, deleting outside the project
  - reading `.env` or key files
  - production changes
- **No early stop.** At Stop, while ready or review tasks remain, the hook sends the agent back to `project-run`. If three stops in a row make no plan progress, the session may end; that guard stops endless loops.

## Agent rules
1. **Never ask the owner a question.** Choose the option that best matches scope and existing code. Record it with `project.py decision "..."` and continue.
2. **A refused action or owner-only need:** record a question with options and a recommendation (`project.py ask`), and block the task with `--kind owner-decision` (or `credentials` or `external`). Then take the next ready task. See [execution.md](execution.md) step 4.
3. **Missing work** becomes a task you add, delegate or do, then you resume (see [execution.md](execution.md)).
4. **Stop only when** every task is done, cancelled or blocked on the owner. End with one report: what was done, what was tested, and what needs the owner.

# RustPanel review: what went wrong, what went right, what ForgeLoop takes from it

Project reviewed: `G:\Web Development\Apps Projects\RustPanel - Server Management System` (product name Servnix).
Review date: 2026-12-08. Read-only: nothing in RustPanel was changed.

## Summary

RustPanel had good ideas: every task needed evidence, security review was strict, and agents used a command-line tool instead of editing the plan by hand. The problems came from growth with no cleanup:

- **Plan:** 611 tasks, and the plan file reached 8 MB, which is too big for any agent to read.
- **Markdown files:** 1,181 of them in Git, plus more untracked.
- **Instructions:** a 35 KB instruction file built from dated "owner rules" that contradict each other.
- **Permissions:** allow everything.
- **Clutter:** junk files in the root, created by broken shell commands.

ForgeLoop already avoids some of this. The rest is listed at the end as concrete changes.

---

## 1. Errors and issues

### 1.1 Settings and permissions (most serious)

| Issue | Where | Why it matters |
|---|---|---|
| Every command is allowed with no prompt: `Bash(*)`, `Edit(./**)`, `Write(./**)`, empty deny list | `.claude/settings.json` | The narrower rules listed above these do nothing. Any agent can run anything. |
| The safety hooks switch themselves off in dev mode, and dev mode is on (`mode: dev`, `fullPermission: true`) | `guard-bash.ps1`, `guard-edit.ps1`, `guard-vm.ps1`, `.claude/environment.json` | Nothing blocks dangerous deletes, secret writes or changes to the protected VM. The good rules exist only on paper. |
| Hooks "fail open": any error means the command is allowed | All guard scripts (`catch { }` then `exit 0`) | A broken guard looks like a working one. |
| A hook runs on every tool call, starts Python, and has a 1-hour timeout | `PreToolUse` with matcher `*`, `scripts/usage/gate.py` | Every action gets slower. One hang can freeze a call for an hour. |
| Hook keys and events that may not be valid (`onFailure`, `StopFailure`, a matcher on `Stop`) | `.claude/settings.json` | Settings that look active may be ignored. |
| Temp folder hard-coded to `H:\tmp\cache` | settings `env` (TMP, TEMP, TMPDIR) | Breaks on any machine without an H: drive, and confuses Git Bash. |
| An "idle shell reaper" kills any idle `bash.exe` on the machine | `reap-idle-shells.ps1` | It can kill shells that have nothing to do with Claude. |
| Personal SSH key path and VM user written into CLAUDE.md | `CLAUDE.md` line 154 | Personal machine details in a tracked file. |
| A safe "strict" permission profile exists but is not used | `.claude/profiles/strict.permissions.json` | The safe option was built and then never turned on. |

### 1.2 Instructions (CLAUDE.md)

- **Too long:** 35 KB, about 20 sections, with very long paragraphs. Every session pays for it in tokens.
- **Rules are stacked by date** ("owner rule 2026-12-04", "superseded 2026-12-06", "latest") instead of being rewritten. Old rules stay next to the new ones.
- **It contradicts itself:**
  - "Mock phase ended" vs "handlers today call mock functions".
  - "20 dev + 10 security agents" vs "fill up to 50".
  - A free-disk limit of 5 GB on C: in one place and 10 GB on H: in another.
  - Two separate "Layout" sections.
- **The same rules live in two or three places** (CLAUDE.md, `environment.json`, `DECISIONS.md`), which says "where they differ, the policy wins". Agents have to compare files to find out which rule is current.

### 1.3 Planning

- **Three copies of the same truth:** task Markdown files (611), a generated `plan.json` (8.1 MB), and generated status pages (CURRENT_STATUS, WORKING_ON, COMPLETED, NEXT_ACTIONS). Plus hand-written MASTER_PLAN, PROGRESS and HANDOFF_PROMPT, last updated on 27 November.
- **Work starts and doesn't finish:**
  - 222 tasks are waiting in review.
  - 61 are "in progress", some untouched since 29 November.
  - Leases were turned off on 8 December, so nothing detects abandoned work any more.
- **The agent count was treated as a target:** a ceiling of 50 concurrent agents, with a loop that says "launch work up to the ceiling" every check, kept alive by a cron job that dies with the session.
- **Live status sits in an untracked folder:** `logs/vm/test-status.json` is required status, but `logs/` is ignored by Git.

### 1.4 Agents and skills

- **25 agents with overlap:** `haiku-ui-worker` vs `ui-worker-haiku-med`, `page-builder` vs the Sonnet UI workers, `webstack-engineer` vs `deployment-engineer`.
- **Reviewers have write tools:**
  - `performance-engineer` is described as "read-only" but has Bash.
  - `ui-supervisor` (an auditor) has Write.
  - `servnix-architect` has Write.
- **Odd effort choices:** the Opus architect runs at `low` effort, while Haiku workers run at `high`.
- **Mixed names:** "RustPanel" and "Servnix" appear in the same files.
- **Skills that overlap:**
  - `ui-development` is only a pointer to two other skills.
  - nginx/apache/php-fpm skills repeat the webstack agent.
  - `security-audit` and `architecture-review` repeat agents with the same purpose.

### 1.5 Repository clutter

- **Zero-byte junk files in the root:** `ExecPlan`, `H`, `bool`, `exit`, `journal`.
  - Likely cause: agents writing text like `-> bool` or `> journal` unquoted in shell commands, so the shell created files.
- **A folder literally named `C:Usersrahee`:** a Windows path passed unquoted to Git Bash lost its backslashes. `.gitignore` shows this has happened before and was patched by ignoring it rather than by preventing it.
- **Things that do not belong in this repo:**
  - A whole embedded Python install in `Python/` (2,379 files).
  - An unrelated side project, `ServnixMail/` (1,421 files).
  - A marketing site in `landingpage/`.
  - An installer log in the root.
- **Four launcher `.cmd` files in the root:** `plan.cmd`, `start.cmd`, `start-dev.cmd`, `start-task-dashboard.cmd`.
- **Agent scratch notes committed to Git:**
  - About 40 one-off punch lists and reviews in `.claude/work/`.
  - About 20 throwaway Playwright scripts in `scripts/ui/`.
- **Cleaning scripts exist but don't work:** `clean-stray.py` and `check-repo-hygiene.ps1` exist, yet the junk is still there. They are not run automatically.

### 1.6 Git

- **Very large "checkpoint" commits:** one has 989 files and 76,700 added lines. Others have 236–477 files. These cannot be reviewed or reverted cleanly.
- **Plan-bookkeeping commits** ("record checkpoint") between code commits add noise.
- **76 uncommitted changes** right now, including CLAUDE.md and many agent source files.

---

## 2. What was good (keep these ideas)

- **One CLI writes the plan.** Agents use `plan.py set` and `pq.py` (small outputs) and are told never to read `plan.json`.
- **Done means proven.** COMPLETED requires evidence, and every completed task has it. "Code exists" counts as in-review, not done.
- **Detailed tasks:** dependencies both ways, acceptance criteria, verification, files touched, history.
- **Findings loop:** each finding goes to a fixer, then an independent re-review. Security findings of Medium or higher block completion. Security reviewers never approve their own code.
- **Hard owner boundaries:** no push to main, no merge, no force-push, no tags, no publishing.
- **Strong supporting tools:**
  - A shared regex library for the guards.
  - Non-blocking after-edit checks (rustfmt, template balance, secret warning).
  - VM runbooks and protection for the golden VM snapshot.
  - A RAM-aware test lane.
  - Commit-message, vendor-hash, docs-link and API-breaking checks, and coverage floors.
- **Session continuity:** a SessionStart hook prints a short plan brief; a PreCompact checkpoint and a restore on session start keep state across restarts.
- **Usage gating:** a usage gate and scaler throttle work near rate limits.

---

## 3. What I learned

1. **Rules must be replaced, not appended.** A dated rule log belongs in a decisions file. The instruction file should only state what is true now.
2. **Store each piece of state once.** Generated copies drift, and every copy costs tokens.
3. **A ceiling becomes a target** unless the tool itself refuses work beyond real capacity (files, RAM, test lanes).
4. **Safety must be enforced by settings, not prose.** If dev mode turns the guards off, there are no guards.
5. **Hooks must be cheap and fail safe.** Run on every call means fast. A guard that errors should block or warn, never silently allow.
6. **Cleanup must be automatic.** A cleaner that nobody runs does nothing.
7. **Shell quoting on Windows is a real hazard** for agents, and it should be caught before the command runs.
8. **Without leases or heartbeats, "in progress" means nothing** after a crash or restart.
9. **Scratch output needs a home** that Git ignores and maintenance cleans.

---

## 4. What ForgeLoop will implement from this

**Already in ForgeLoop (confirmed against the code):**
- JSON plan as the single source of truth, changed only through the CLI, with compact views from `answer.py`.
- Claim leases on tasks, scoped snapshots, and a scoped commit command (no `git add -A`).
- Standard mode by default; dev bypass is opt-in and can't be switched on from the dashboard.
- Stray zero-byte file cleaner that runs on a schedule and before commits.
- One root launcher (`forgeloop.cmd`), with everything else inside `.forgeloop/`.
- Agent quotas enforced by the task store.

**To add (proposed, not yet built):**

| # | Change | Fixes |
|---|---|---|
| 1 | **Instruction budget check.** `doctor` warns when CLAUDE.md/AGENTS.md pass a size limit (for example 8 KB) or contain dated "owner rule" lines; decisions move to the plan's decision log. | 1.2 |
| 2 | **Contradiction check.** `doctor` compares numbers that appear both in instructions and in `environment.json` (agent limits, disk limits) and reports mismatches. | 1.2 |
| 3 | **Bash quoting guard.** A cheap PreToolUse check that warns on unquoted `>` followed by a bare word, and on `C:\` style paths in Bash commands. | 1.5 |
| 4 | **Root hygiene report.** Maintenance lists unexpected new root entries (folders like `C:Usersrahee`, embedded runtimes, logs) and proposes where they go. It never deletes without approval. | 1.5 |
| 5 | **Fail-closed guards.** Guard scripts block with a clear message when they crash, and dev mode never turns off the destructive-command and secret checks. | 1.1 |
| 6 | **Hook cost budget.** Hooks must finish in under 2 s. No catch-all matchers for heavy scripts. `doctor` validates hook event names and keys against a known list. | 1.1 |
| 7 | **Portable settings.** `doctor` flags drive letters, user names and key paths in tracked settings and instructions. | 1.1, 1.2 |
| 8 | **Stale work detection.** The dashboard and `answer.py` flag tasks in progress or in review longer than a set age, and claims with no live agent. A review backlog limit stops new work until reviews catch up. | 1.3 |
| 9 | **Capacity from evidence, not a number.** Parallel work limited by disjoint file ownership, free test lanes and RAM, with the quota as the hard top. | 1.3 |
| 10 | **Plan size guard.** Event history kept compact (old events archived), so the plan stays small enough to query cheaply. | 1.3 |
| 11 | **Scratch area.** `.forgeloop/runtime/scratch/` (ignored, auto-cleaned) for one-off reviews, punch lists and test scripts, so they never land in Git. | 1.4, 1.5 |
| 12 | **Agent lint.** Flags reviewers that have Write/Edit/Bash, duplicate descriptions, missing "use when" triggers and missing model/effort. | 1.4 |
| 13 | **Commit size warning.** `quality.py commit` warns above a file or line threshold and suggests splitting by task. | 1.6 |
| 14 | **Keep RustPanel's best parts:** a session-start brief, a PreCompact checkpoint, a usage gate near rate limits, after-edit checks as warnings only, and protected-baseline rules for VMs. | Section 2 |

## 5. If RustPanel is moved to ForgeLoop

Do these steps in order, each with the owner's approval. Archive files reversibly; delete nothing outright.

1. **Commit or stash** the 76 open changes, then delete the zero-byte root files and the `C:Usersrahee` folder.
2. **Move out of the repo:** `Python/`, `ServnixMail/` and (preferably) `landingpage/`. Move the installer log into ignored logs.
3. **Archive scratch notes:** `.claude/work/*`, `scripts/ui/*`, and the November plan files (MASTER_PLAN, PROGRESS, HANDOFF_PROMPT).
4. **Import the 611 tasks** into ForgeLoop's plan, keeping status, dependencies, acceptance and evidence. Drop the generated copies.
5. **Rewrite CLAUDE.md** as a short Servnix-specific file on top of ForgeLoop's AGENTS.md. Move the dated rules into the decision log.
6. **Switch to standard mode** with the strict profile. Keep the guards active in every mode.
7. **Merge overlapping agents and skills.** Remove write tools from reviewers.
8. **Re-review the 222 in-review tasks** in small batches before starting new work.

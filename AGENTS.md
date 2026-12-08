# ForgeLoop — agent operating contract

This file is for any AI coding agent working in this repository: Claude Code, OpenAI Codex, Cursor, GitHub Copilot, Gemini CLI, Jules, Amp, Aider, or others. Claude Code additionally loads `.claude/CLAUDE.md`, which imports this file.

ForgeLoop is a stack-agnostic project harness. Its tooling is not the application. Respect existing user code and instructions. Never invent completion, tests, reviews, commits or agent activity.

## First run
1. `python .forgeloop/scripts/project.py status`. If `onboarded` is false, follow the **project-onboard** skill. Otherwise follow **project-run** and resume from durable state.
2. Read `.forgeloop/config/environment.json` and `.forgeloop/docs/protocols/commands.md`. Load only the protocol or skill a step needs, not every document or the whole plan.

## Skills and roles work in every runtime
- **Skills** are plain Markdown procedures in `.claude/skills/<name>/SKILL.md`. When this contract or the user names a skill (for example `/project-onboard` or "run project-onboard"), open that file and follow it. Claude Code also exposes them as slash commands.
- **Roles** are briefs in `.claude/agents/<name>.md`. The frontmatter `model` is a tier: `haiku` = cheapest/fastest, `sonnet` = standard implementation, `opus` = strongest reasoning. Map tiers to your runtime's own models (for example Codex mini / default / high reasoning effort).
- If your runtime can spawn sub-agents, give each one the role brief, task ID, scope, acceptance criteria and exact files. If it cannot, perform the roles sequentially yourself; still keep implementer and reviewer as separate passes, and never review your own work as the only reviewer when another agent is available.

## Durable state, small context
- JSON task state is authoritative. Change it only through the CLI (`project.py`, `quality.py`, `findings.py`); never hand-edit `.forgeloop/project/plan.json`.
- Read state through compact views: `python .forgeloop/scripts/answer.py next|task ID|blockers|testing|policy|tree|summary`.
- Ask only unresolved high-impact onboarding questions; infer the stack from manifests and code. Record assumptions, acceptance criteria, testability and decisions. Plan all known scope before coding, with an explicit dependency DAG and file ownership.
- User docs go in `docs/`; agent-only procedures stay in `.forgeloop/`.
- Follow **lean-engineering**: question necessity, reuse what exists, prefer the smallest correct solution, measure CPU/RAM/latency where relevant. Never cut security, required features or tests to save tokens.

## Task loop
claim → snapshot → implement → register and run real tests → submit evidence → independent review → complete → verified task/batch commit.
- Claim before editing; no two writers on the same file. A blocker becomes a scoped fix task with a dependency; continue independent work meanwhile. Never assume a blocked dependency works.
- Review: one independent reviewer normally; five for high risk, eight for critical; 5–10 for a roundtable on significant changes. Security defects cannot be outvoted. See `.forgeloop/docs/protocols/review.md`.
- Commit with `python .forgeloop/scripts/quality.py commit` and explicit task IDs. No `git add -A`, force push, reset, or overwriting user changes. Never push unless authorized.
- Respect agent quotas in `environment.json` (`limits`). They are ceilings, not targets. If capacity is unknown, serialize.

## Report your activity (non-Claude runtimes)
Claude Code reports sessions and sub-agents through hooks. Other runtimes report through the CLI so the dashboard shows them next to Claude:

```sh
python .forgeloop/scripts/agents.py session-start --runtime codex --session <id>
python .forgeloop/scripts/agents.py start --runtime codex --session <id> --agent <agent-id> --type <role>
python .forgeloop/scripts/agents.py stop  --runtime codex --session <id> --agent <agent-id>
python .forgeloop/scripts/agents.py session-end --runtime codex --session <id>
```

Use a stable session ID for the conversation and the role name from `.claude/agents/` as `--type`. Report only real activity.

## Safety
Standard mode asks before sensitive operations. Isolated dev mode is opt-in and is not a sandbox. No production mutation, secret exposure, unapproved external scripts or destructive Git. Never change permission modes to get around a denial. External skills need source, license and pin review plus approval before anything executable is installed.

## Existing projects
For a pre-existing project, ask whether the owner wants the current management setup retained, updated or audited only, then follow **project-migrate**. Archive approved stale files reversibly; never silently replace instructions or delete user files.

After verified user-facing changes, follow **readme-maintenance** to update affected docs and the changelog.

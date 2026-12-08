# ForgeLoop — Claude Code

@../AGENTS.md

The shared contract above applies to every runtime. The rules below cover Claude Code specifics.

## Orchestration in Claude Code
- Coordinator is Opus or the main session; Haiku for narrow inventory and mechanical work; Sonnet for implementation; Opus for architecture, UI and security decisions. Pick the right specialist from `.claude/agents/`, not one agent for every file.
- Read runtime policy before dispatch. Track actual agent IDs, including reviewers and nested agents, in a coordinator roster. The task store enforces claimed-task quotas, not all Claude processes. Reserve blocker capacity when feasible. No recursive spawning beyond configured depth; if unsupported, ask the coordinator to spawn instead.
- Worktree isolation is optional, but reconcile into the main checkout before recording tests or committing.
- Skills are available as slash commands: `/project-onboard`, `/project-run`, `/project-status`, `/project-migrate`, `/environment-setup`, `/build-optimization`, `/fast-browser-testing`, `/readme-maintenance`, `/lean-engineering` and others.

## Environment and low-token execution
- Onboarding runs `/environment-setup` before implementation. Use `environment.py` inventory to provision compatible dependencies within standard/isolated-dev approval boundaries. No blind global installs. Use `/build-optimization` when compilation or VM testing matters.
- Use deterministic test checks first; `/fast-browser-testing` selects local browser automation. Only `visual-test-haiku` reads screenshots; other agents get short text summaries. If a visual test is required and the cheap model is unavailable, report it as pending.

## Live monitoring
Lifecycle hooks record sessions and sub-agents automatically. Use `python .forgeloop/scripts/answer.py agents` and `sessions` for observed runtime data. Match scheduler claims to actual agents explicitly; do not equate claims with native activity. Do not write directly to telemetry SQLite or infer active processes from missing stop events.

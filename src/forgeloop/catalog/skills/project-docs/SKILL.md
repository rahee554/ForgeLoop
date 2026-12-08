---
name: project-docs
description: "Generate and maintain user docs (README, ARCHITECTURE, API, RUNBOOK, ONBOARDING, CONTRIBUTING, CHANGELOG) against verified code and test results."
---
User docs live in `docs/` and the root README; agent docs stay in `.forgeloop/`. Never document planned work as working; never claim unrun tests pass.

1. **Verify first.** Read only the changed interfaces, real CLI `--help` output, route/endpoint definitions, config files and `fl.py answer testing`. Run command examples in a safe temp environment.
2. **Docs set** (create missing ones for new projects; for existing ones, change only affected sections and keep branding):
   - `README.md`: what it is, install, quick start, feature list, links. Short.
   - `docs/ARCHITECTURE.md`, `docs/STRUCTURE.md`, ADRs, `docs/BEST-PRACTICES.md`: owned by `/project-architect`; keep them in sync with code.
   - `docs/API.md`: each public endpoint/command/function: signature, params, errors, example. Generate from code or OpenAPI where possible.
   - `docs/RUNBOOK.md`: start, stop, config, logs, health checks, backup/restore, common failures and fixes.
   - `docs/ONBOARDING.md`: dev setup, test commands, workflow, where things live.
   - `CONTRIBUTING.md` for shared repos; `CHANGELOG.md` entry (Keep a Changelog) in the same reviewed task.
3. **Check.** Relative links resolve; code blocks match real commands; no secrets, personal paths or drive letters.
4. Docs changes are tasks with acceptance like any other; a docs-engineer or `critic-maintainability` reviews them.

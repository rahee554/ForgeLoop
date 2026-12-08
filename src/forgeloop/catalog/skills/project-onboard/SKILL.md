---
name: project-onboard
description: "Onboard a new or existing project without stopping: infer scope, tailor agents, request owner grants once, plan, then run."
---

Work through every step without waiting. Infer from code, manifests, README, CI and existing instructions. Record each assumption with `fl.py project decision "..."` instead of asking. In autonomous mode, ask nothing (see `.forgeloop/docs/protocols/autonomy.md`).

1. **Inspect.**
   - Run `python .forgeloop/fl.py answer summary` and `fl.py project scan`.
   - Read the manifests, git status and CI.
   - If a previous AI setup exists (instructions, agents, plans, hooks), run `/project-migrate` first. Archive what is redundant and keep source, history and meaningful docs.
2. **Profile.**
   - Fill a copy of `.forgeloop/docs/templates/profile.json`: name, scope, stack, deliverables, exclusions, platforms and owner boundaries.
   - Import it with `fl.py project onboard profile.json`.
3. **Agents.**
   - The installer copied only the agents and skills that match the project (the engine catalog, `templates/catalog.json`).
   - Remove copied agents the scope does not use.
   - Write project-specific agents in `.claude/agents/<name>.md` for recurring domain work no copied agent covers, for example a protocol, a framework, a VM or a licensing area. Use the same frontmatter (`name`, `description`, `tools`, `model`), one clear job, and links to the docs it needs.
   - Reviewers get no Write or Edit. Keep descriptions distinct.
   - Write stack skills only for recurring knowledge that is missing.
4. **Environment.**
   - Run `/environment-setup`.
   - For compiled code, run `/build-optimization`. For a browser UI, run `/fast-browser-testing`.
   - Unresolved tools become provisioning tasks.
5. **Grants.**
   - Run `python .forgeloop/fl.py autonomy request`.
   - If the owner has already approved, run `fl.py autonomy grant ...` with exactly what they approved, then `fl.py configure --mode autonomous --apply`.
   - Otherwise keep the request file as the single message to the owner and continue planning.
6. **Plan.**
   - Import the full known-scope DAG with `fl.py project import`: implementation, tests, security, integration, docs and release readiness.
   - Each task has why, acceptance, explicit files, model, risk and priority. No duplicates.
   - `fl.py project validate` must report `valid: true` before any code.
7. **Check.** `python .forgeloop/fl.py doctor` must show no errors.
8. **Run.** Continue straight into `project-run`.

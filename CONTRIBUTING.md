# Contributing to ForgeLoop

ForgeLoop favors small, measurable improvements over speculative features. Contributions should work for new and existing repositories without imposing a stack.

## Local workflow
1. Fork or branch from the current revision; install Python 3.10+ and Git.
2. Reproduce the issue or describe the proposed capability, including why existing behavior is insufficient. Check existing skills and scripts before adding another abstraction.
3. Run `python -m unittest discover -s .forgeloop/tests -v` to establish a baseline.
4. Keep changes scoped. Add or update a test for behavior changes; cover invalid inputs, permission boundaries, concurrent writes and failure recovery where relevant. Never run destructive tests against a real user repository.
5. Update README, relevant user docs and the agent protocol/skill if the public contract changes. Use the README workflow below. Do not copy entire documentation into prompts.
6. Run the tests again, review `git diff`, and create a focused commit (`fix:`, `feat:`, `docs:`, `test:`, `refactor:`). Do not commit logs, local credentials, runtime backups or generated reports.
7. Open a pull request describing motivation, implementation, tests executed, unresolved gaps, compatibility and migration considerations. An independent reviewer should verify results; high-risk changes require security review.

## README maintenance workflow
- Treat CLI help, tests and actual implementation as the source of truth.
- When a change affects install, commands, agent behavior, settings, dashboard or permissions, update the matching README section and detailed docs in the same commit.
- Add new examples only if verified. Label optional capabilities and unverified integrations. Keep startup instructions short and put advanced material in `docs/`.
- Check that file paths and relative links exist, code samples run, and the limitations are still accurate. Update the changelog with user-facing changes and migration notes.

## Security and external skills
Do not submit secrets or exploit-ready details to a public issue. Report sensitive defects privately to the repository maintainer. External skills must have an identified upstream source, license, reviewed contents and exact version/revision; do not install unknown executable hooks automatically. Never weaken standard-mode permission boundaries for convenience.

## Compatibility
Keep the Python dashboard dependency-free. Optional browser tooling must stay optional. Avoid OS-specific shell syntax in Python; validate changes on Windows and POSIX where practical. Do not introduce a mandatory database, Node runtime or background service for core task management.

A license has not yet been selected by the repository owner. Do not assume that publishing this source grants a particular open-source license.

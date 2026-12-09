"""ForgeLoop command line: `python .forgeloop/fl.py <command>` in a project, `python -m forgeloop <command>` anywhere.

Each command runs the engine script of the same name with the given arguments, against the project found by
forgeloop.paths (FORGELOOP_PROJECT, CLAUDE_PROJECT_DIR, or the nearest folder holding .forgeloop/).
"""
import os, runpy, shutil, subprocess, sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent
S = 'scripts/'
COMMANDS = {
    'project': S + 'project.py', 'answer': S + 'answer.py', 'quality': S + 'quality.py', 'findings': S + 'findings.py',
    'autonomy': S + 'autonomy.py', 'configure': S + 'configure.py', 'doctor': S + 'doctor.py', 'runner': S + 'runner.py',
    'update': S + 'update.py', 'dashboard': S + 'dashboard.py', 'hub': S + 'dashboard.py', 'projects': S + 'projects.py',
    'agents': S + 'agents.py', 'environment': S + 'environment.py', 'maintenance': S + 'maintenance.py',
    'clean-stray': S + 'clean-stray.py', 'install': S + 'install.py', 'migrate': S + 'migrate.py', 'browser': S + 'browser.py',
    'import-markdown-tasks': S + 'import-markdown-tasks.py', 'analyze-project': S + 'analyze-project.py',
    'analyze-resources': S + 'analyze-resources.py', 'clean-logs': S + 'clean-logs.py', 'learn': S + 'learn.py', 'mcp': S + 'mcp-server.py',
    'learning': 'core/learning.py', 'setup': S + 'engine.py', 'vendor': S + 'engine.py', 'version': S + 'engine.py',
}
ENGINE_CMDS = {'setup', 'vendor', 'version'}
ALIASES = {'status': ('answer', ['summary']), 'task': ('project', []), 'test': ('quality', []), 'clean': ('maintenance', []),
           'backup': ('quality', ['snapshot']), 'restore': ('migrate', ['restore']), 'agent': ('agents', [])}
HOOKS = {'lifecycle': 'integrations/claude/hooks/lifecycle.py', 'bash-guard': 'integrations/claude/hooks/bash_guard.py'}
MENU = ['dashboard', 'claude', 'start', 'status', 'doctor', 'configure', 'clean', 'update']


def _run_file(path, argv):
    """Run an engine script as __main__ with argv; returns its exit code."""
    for d in ('dashboard', 'core', 'scripts'):
        p = str(ENGINE / d)
        if p not in sys.path:
            sys.path.insert(0, p)
    old = sys.argv
    sys.argv = [str(path), *argv]
    try:
        runpy.run_path(str(path), run_name='__main__')
        return 0
    except SystemExit as exc:
        c = exc.code
        if c is None:
            return 0
        if isinstance(c, int):
            return c
        print(c, file=sys.stderr)
        return 1
    finally:
        sys.argv = old


def _claude(cmd, args):
    from forgeloop import paths
    exe = shutil.which('claude')
    if not exe:
        print('Claude Code not found. Install/sign in using official Claude Code instructions.', file=sys.stderr); return 1
    if '--isolated-dev' in args:
        import json
        policy = json.loads((paths.P / 'config/environment.json').read_text())
        if policy.get('mode') != 'dev':
            print('First configure explicit isolated dev mode.', file=sys.stderr); return 2
        args = [a for a in args if a != '--isolated-dev'] + ['--permission-mode', 'bypassPermissions']
    if cmd == 'start':
        subprocess.Popen([*paths.boot_argv(), 'dashboard'], cwd=paths.ROOT, env=paths.cli_env())
    return subprocess.call([exe, *args], cwd=paths.ROOT)


def help_text():
    return ('ForgeLoop ' + (ENGINE / 'VERSION').read_text().strip() + '\nCommands: ' + ', '.join(sorted(COMMANDS)) +
            '\nAliases: ' + ', '.join(sorted(ALIASES)) + ', start, claude\nHooks: hook lifecycle | hook bash-guard')


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        if not sys.stdin.isatty():
            print(help_text()); return 0
        while True:
            print('\n' + help_text().splitlines()[0] + '\n' + '\n'.join(f'{i + 1}. {v}' for i, v in enumerate(MENU)) + '\n0. Exit')
            try:
                choice = int(input('Select: '))
            except (ValueError, EOFError):
                return 0
            if choice == 0:
                return 0
            if 1 <= choice <= len(MENU):
                main([MENU[choice - 1]])
    cmd, args = argv[0], argv[1:]
    if cmd in ('-h', '--help', 'help'):
        print(help_text()); return 0
    if cmd in ('--version', '-V'):
        cmd = 'version'
    if cmd in ('claude', 'start'):
        return _claude(cmd, args)
    if cmd == 'hook':
        if not args or args[0] not in HOOKS:
            print('Usage: hook lifecycle|bash-guard', file=sys.stderr); return 2
        return _run_file(ENGINE / HOOKS[args[0]], args[1:])
    if cmd in ALIASES:
        cmd, pre = ALIASES[cmd]; args = pre + args
    if cmd not in COMMANDS:
        print('Unknown command: ' + cmd + '\n' + help_text(), file=sys.stderr); return 2
    if cmd in ENGINE_CMDS:
        args = [cmd, *args]
    return _run_file(ENGINE / COMMANDS[cmd], args)


if __name__ == '__main__':
    sys.exit(main())

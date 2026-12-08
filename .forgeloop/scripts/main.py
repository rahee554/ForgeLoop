"""Single ForgeLoop command dispatcher. Run from any working directory."""
import sys,subprocess,shutil,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
COMMANDS={'dashboard':('dashboard',[]),'setup':('environment',[]),'configure':('configure',[]),'status':('answer',['summary']),'answer':('answer',[]),'task':('project',[]),'test':('quality',[]),'findings':('findings',[]),'clean':('maintenance',[]),'backup':('quality',['snapshot']),'restore':('migrate',['restore']),'migrate':('migrate',[]),'browser':('browser',[]),'doctor':('doctor',[]),'agent':('agents',[]),'projects':('projects',[]),'install':('install',[]),'update':('install',[])}
def run(cmd,args):
    if cmd in ('claude','start'):
        exe=shutil.which('claude')
        if not exe:print('Claude Code not found. Install/sign in using official Claude Code instructions.',file=sys.stderr);return 1
        if '--isolated-dev' in args:
            policy=json.loads((ROOT/'.forgeloop/config/environment.json').read_text())
            if policy.get('mode')!='dev':print('First configure explicit isolated dev mode.',file=sys.stderr);return 2
            args=[a for a in args if a!='--isolated-dev']+['--permission-mode','bypassPermissions']
        if cmd=='start':subprocess.Popen([sys.executable,str(HERE/'dashboard.py')],cwd=ROOT)
        return subprocess.call([exe,*args],cwd=ROOT)
    if cmd not in COMMANDS:print('Unknown command: '+cmd,file=sys.stderr);return 2
    script,prefix=COMMANDS[cmd];return subprocess.call([sys.executable,str(HERE/(script+'.py')),*prefix,*args],cwd=ROOT)
def main():
    if len(sys.argv)>1:
        if sys.argv[1] in ('-h','--help','help'):print('ForgeLoop commands: '+', '.join(['start','claude',*COMMANDS]));return 0
        return run(sys.argv[1],sys.argv[2:])
    menu=['dashboard','claude','start','setup','configure','status','doctor','clean','migrate']
    while True:
        print('\nForgeLoop v'+(ROOT/'.forgeloop/VERSION').read_text().strip()+'\n'+ '\n'.join(f'{i+1}. {v}' for i,v in enumerate(menu))+'\n0. Exit')
        try:choice=int(input('Select: '))
        except (ValueError,EOFError):return 0
        if choice==0:return 0
        if 1<=choice<=len(menu):run(menu[choice-1],[])
if __name__=='__main__':raise SystemExit(main())

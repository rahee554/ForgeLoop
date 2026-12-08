i want to create proper skills and stuff for a claude code to properly manage and work on the projects properly in managed way whatever kind of project it is whatever for exampel 
Rust project
Laravel Rust
and has Go project
Laravel PHP project whatever stack it is. user will let you know or ask if needed and maybe user install on existing so you may understand it from existing project properly.. your task is to properly create
CLAUDE.md
and 
.claude/agents/ hooks settings environment agents subagents and permissions Dev mode having all permissions and sensitive permissions to be asked when no dev mode.. what agents to use how many total agents to use. and more
.claude/skills/ the relevant skills the projcet needs Create custom as well as find online and use the latest ones properly
.claude/hooks/ all the hooks
.claude/ settings.json and environment.json and other json files what you recommend i guess you know better.
there will be a .project folder as well
Which will be totally dedicated to claude and claude will make edits to it.. and plan an entire project all at onces having all tasks erverything properly stored but remember there will be a proper GUI based server.. with clean powerful minimal UI of complete project managenment.. so will plan that properkly there.. 

whatever claude do will record in project and there will be a port free port for it.. so will set it up
in the root there will  be project-dashboard.cmd so it will launch that port 
it will create docs folder in the root for user but inside the project it will create low level things tasks projects blocekers dependednts on a task and more

in agents create specialized agents security reviewer and a 5 - 10 agents of roundtable critique system and all. 

The agents will be advised that each agent can if a agent is working and find blocker then that agent should launch a subagent to fix blocker and continue its work

there will be environment settings for fully autonomous setup as well

whatever i've told you is to create a complet plan we are making a REPO and skills and project ui and everything will be prebuilt.. so the ai will see this repo and plan the project accordingly as based on scope should see internet should use ponytail features. like why the task needed is it require or not is the code written that way can be acheivable more optimized or not.. is memory and cpu can we do it in a better and optimized way or nor.

IF ai is pointed to this.. Add questions so ai will ask questions from the user who want to setup the project so ai will understand better.
Use multi separated files as more but make it in a structured way.. plan wioll be in json and tehre wil be python scripts to retrieve tasks update tasks in json understanding project tree and more all and everyuthing properly.. agent should not read complet docs just low level docs only agents can understand do something very easy to understandable by agents.

Should have current stat analyzers should have follow limitations set by user like use 50 20 40 agents use that much sonnet and that much opus
but by defult AI wil decuide based on task which agent has which task.. specialized agents will be there..  

Create this repo and we will be updating it so keep it with you show me what you build
that dashboad will have settings and task prioritizations and more things as well and add details about committing as well commit on batch done on task done and keep backups as well and when latest task you did passes then delete those backup 
ALso keep tracking of testing as well what is tested and what can be tested.. etc.. a testing workflow to be properly generated and documented and there wil be .log folder created as well which stores all the logs and ai should time to time check and clean the logs which are old and not needed as well..
.project/.scripts inside the project there will be scripts as wlel  like Stray Files Cleaner. i will attach a logic of stray files that can be deleted every 10 minutes from the project or before each commit
#!/usr/bin/env python3
"""Find and optionally delete stray zero-byte files before a commit.

A stray file is an untracked, non-ignored, zero-byte regular file, usually left by
unquoted shell output (for example a file named `String` or `(false`).

Only `git ls-files -o --exclude-standard` is scanned, so gitignored paths
(target/, logs/, node_modules/, .claude/settings.local.json, ...) are never touched.
Tracked files are never candidates: an empty tracked file is intentional.

Usage:
  python scripts/clean-stray.py            # list candidates, delete nothing
  python scripts/clean-stray.py --delete   # delete the listed candidates
"""

import os
import subprocess
import sys

# Empty placeholders that are meant to exist even when untracked.
ALLOW_NAMES = {".gitkeep", "__init__.py"}


def repo_root() -> str:
    out = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True, text=True, check=True,
    )
    return out.stdout.strip()


def untracked_paths(root: str) -> list[str]:
    out = subprocess.run(
        ["git", "-C", root, "ls-files", "-o", "--exclude-standard", "-z"],
        capture_output=True, check=True,
    )
    return [p for p in out.stdout.decode("utf-8", "replace").split("\0") if p]


def stray_files(root: str) -> list[str]:
    found = []
    for rel in untracked_paths(root):
        if os.path.basename(rel) in ALLOW_NAMES:
            continue
        full = os.path.join(root, rel)
        # Only regular files that are exactly zero bytes; never follow links.
        if os.path.islink(full) or not os.path.isfile(full):
            continue
        if os.path.getsize(full) == 0:
            found.append(rel)
    return found


def main() -> int:
    delete = "--delete" in sys.argv[1:]
    root = repo_root()
    strays = stray_files(root)
    if not strays:
        print("No stray zero-byte untracked files.")
        return 0
    for rel in strays:
        print(("delete  " if delete else "stray   ") + rel)
    if delete:
        for rel in strays:
            os.remove(os.path.join(root, rel))
        print(f"Deleted {len(strays)} stray file(s).")
    else:
        print(f"{len(strays)} stray file(s). Re-run with --delete to remove them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())


 check it and properly add into the things that i mentioned
Also add Testing tools like Playwright mcp but in a faster way only the cheapest and lowest effor models can see and test the images our goal will be to use very low tokens and work professionaly.. i guess .projects and .scripts should be inside the .claude improve it proeprly. and Also 
there will be terminal based direct answer by python script to answer to ai so ai knows about tasks and stuff clearly and cleanly.. also if using rust.. let is use incremental compile and free space
if using virtual machine then build and compile if host is faster then compile faster on hsot or in docker or in wsl and then test in the virtual machine.

THAT DASHBORD should have proper settings of the project. editable and updatable as well iun realtime becasue they are jsons. It should setup the environment itself properly as needed and by the requirements of the prioject It should also record the findings of the test and let it pass through the critique system and properly manageable and properly goes to paln and shows in fixers.. each run can be recorded so ai know what runs done and what not.. also maintaining a changelog as well. so ai knows a little bit when needed what they done so far.

that was what comes in my mind from my experience you can make this even more dynamic and powerful add more scripts as needed add more skills and add capability so the ai seeing this repo can some of the skills grab from here or some to be created in realtime based on project requirements and workflow properly. 
hope you understand it. everything for ai will be inside the .claude/ if you have better plan to not messup the user directories then do it Users should give this to AI to analyze the current project and setup the priejct managemnet and plan from scratch this should have all fetures. and ai can do it .. prioperly.. can setup existing ones as well

And ask user if existing ones needs update this will setup for himself removing old things that are stale or irrelevant or not requied like irelecvant stale docs and agents or stuff what was irrelevant redundant
 Also Give this project repo a name made a logo for it and create a complete powerful Readme and contribution guide And workflow for readme in it as well.what if we use .forgeloop and put project and everything inside it? and scripts in the .forgeloop directly instead of the isndie of the project?

will this get real working agents showing in the ui ?? for the current projefct?? improve restructure of the filestructure needed first show me proposed structure then we will approve and you may update it.

ALso we want only 1 file to be inroot the multiple cmds scripts to be moved inside as well and can be ccallable from 1 main that will not clutter the user dierctory so user will be not feeling messy.. show me structure
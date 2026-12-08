import json,sys,shutil,platform
from project import ROOT,ENV,load,read,validate
from pathlib import Path
validate(read());cfg=load(ENV)
print(json.dumps({'python':sys.version.split()[0],'platform':platform.platform(),'root':str(ROOT),'git':shutil.which('git'),'claude':shutil.which('claude'),'mode':cfg['mode'],'disk_free_gib':round(shutil.disk_usage(ROOT).free/2**30,2),'plan_valid':True,'native_settings':(ROOT/'.claude/settings.json').exists()},indent=2))

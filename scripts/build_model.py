#!/usr/bin/env python3
"""Portable X_eTaL generation and checked Blender execution for the IBM repos."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'shared'))
from viewer import write_viewer
p=argparse.ArgumentParser()
p.add_argument('project',choices=['1130','5100'])
p.add_argument('--repo',type=Path,default=Path.cwd())
p.add_argument('--blender',default=os.environ.get('BLENDER_BIN','blender'))
p.add_argument('--timeout',type=int,default=900)
a=p.parse_args()
repo=a.repo.resolve()
ext=Path(os.environ.get('XETAL_EXTENSIONS_ROOT',repo.parent/'X_eTaL-extensions')).resolve()
binary=Path(os.environ.get('XETAL_BIN',ext/'target/debug/xetal-x')).resolve()
lib=ext/'extensions/blender/lib'
missing=[str(f) for f in (binary,lib/'Blender.xtl',lib/'Bpy.xtl') if not f.is_file()]
if missing:
    sys.exit('Missing X_eTaL Blender dependencies:\n  '+'\n  '.join(missing)+'\nProvide the extensions checkout, or set XETAL_EXTENSIONS_ROOT and XETAL_BIN.')
blender=shutil.which(a.blender)
if not blender: sys.exit('Blender not found; set BLENDER_BIN')
work=repo/'work'/f'ibm{a.project}'
work.mkdir(parents=True,exist_ok=True)
env=os.environ.copy()
env['XETAL_PATH']=str(lib)+os.pathsep+str(repo)
subprocess.run([str(binary),'--ext',str(ext/'extensions'),'run',f'make-ibm{a.project}.xtl'],cwd=repo,env=env,check=True,timeout=120)
# Preserve the last successful output and prevent stale artifacts from passing.
out=work/'out'
if out.exists(): out.rename(work/('out-before-'+time.strftime('%Y%m%d-%H%M%S')))
out.mkdir()
env['BLENDER_USER_RESOURCES']=str(work/'blender-user')
cmd=[blender,'--background','--factory-startup','-noaudio','--python-exit-code','1','--python',str(work/'scene.py'),'--',str(out)]
with (work/'blender.log').open('w') as log:
    try: result=subprocess.run(cmd,cwd=repo,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=a.timeout)
    except subprocess.TimeoutExpired: sys.exit(f'Blender timeout: {work}/blender.log')
if result.returncode: sys.exit(f'Blender exit {result.returncode}: {work}/blender.log')
expected=[f'ibm{a.project}.glb',f'ibm{a.project}.blend',f'ibm{a.project}.obj','overview.png','operator.png','keyboard.png']
expected+=['display.png','disk.png'] if a.project=='1130' else ['front-panel.png','tape.png']
missing=[n for n in expected if not (out/n).is_file() or not (out/n).stat().st_size]
if missing: sys.exit('Missing fresh outputs: '+', '.join(missing))
if a.project=='1130': subprocess.run(['node',str(repo/'scripts/make-open-glb.js'),str(out/'ibm1130.glb'),str(out/'ibm1130-open.glb')],check=True)
write_viewer(out,a.project)
print(f'Built {out}; Blender log: {work}/blender.log')

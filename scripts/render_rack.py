#!/usr/bin/env python3
"""Portable, bounded rack build that preserves the previous candidate."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'shared'))
from viewer import write_viewer
p=argparse.ArgumentParser()
p.add_argument('--device',choices=['CPU','CUDA','OPTIX','METAL'],default='CPU')
p.add_argument('--out',type=Path,default=ROOT/'work/lucy')
p.add_argument('--blender',default=os.environ.get('BLENDER_BIN','blender'))
a=p.parse_args()
blender=shutil.which(a.blender)
if not blender: p.error('Blender not found; set BLENDER_BIN')
out=a.out.resolve()
if out.exists():
    out.rename(out.with_name(out.name+'-before-'+time.strftime('%Y%m%d-%H%M%S')))
out.mkdir(parents=True)
env=os.environ.copy()
env['BLENDER_DEVICE']=a.device
env['BLENDER_USER_RESOURCES']=str(out/'blender-user')
env['XDG_CACHE_HOME']=str(out/'cache')
cmd=[blender,'--background','--factory-startup','-noaudio','--python-exit-code','1','--python',str(ROOT/'scripts/build_rack.py'),'--',str(ROOT/'models/lucy.json'),str(out)]
with (out/'blender.log').open('w') as log:
    try: result=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
    except subprocess.TimeoutExpired: sys.exit(f'Blender timed out; see {out}/blender.log')
if result.returncode: sys.exit(f'Blender exit {result.returncode}; see {out}/blender.log')
for f in ['rack-study.blend','rack-study.glb','front.png','right.png','left.png','corner.png','startech-wordmark.png']:
    if not (out/f).is_file() or not (out/f).stat().st_size: sys.exit(f'Missing artifact: {out/f}')
write_viewer(out,'lucy','rack-study.glb','Lucy rack — reference-led candidate')
page=out/'index.html'
s=page.read_text().replace('</h1>','</h1><p>Provisional empty rack. Actual Lucy server layouts are still unknown.</p><nav><a href="right.png">Full rack render</a><a href="corner.png">Corner detail render</a><a href="front.png">Front render</a><a href="rack-study.blend">Blender scene</a></nav>')
s=s.replace('</html>','<details><summary>Rendered corner detail</summary><img src="corner.png" style="max-width:100%;width:700px" alt="Reference-led rack corner"></details></html>')
page.write_text(s)
print(f'Rack candidate built: {out}')

#!/usr/bin/env python3
"""Render the recovered Lucy populations using the detailed shared rack asset."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--device',choices=['CPU','CUDA','OPTIX','METAL'],default='CPU')
p.add_argument('--variant',choices=['lucy-early','lucy-later','both'],default='both')
p.add_argument('--out',type=Path,default=ROOT/'work/lucy-server-pass')
p.add_argument('--rack-asset',type=Path,default=ROOT/'work/detailed-rack/rack-study.glb')
a=p.parse_args()
if not a.rack_asset.is_file():
    subprocess.run([sys.executable,str(ROOT/'scripts/render_rack.py'),'--device',a.device,'--out',str(a.rack_asset.parent)],check=True)
variants=['lucy-early','lucy-later'] if a.variant=='both' else [a.variant]
for variant in variants:
    out=(a.out/variant).resolve()
    if out.exists(): out.rename(out.with_name(out.name+'-before-'+time.strftime('%Y%m%d-%H%M%S')))
    out.mkdir(parents=True)
    env=os.environ.copy();env['BLENDER_DEVICE']=a.device;env['LUCY_RACK_ASSET']=str(a.rack_asset.resolve())
    env['BLENDER_USER_RESOURCES']=str(out/'blender-user');env['XDG_CACHE_HOME']=str(out/'cache')
    cmd=[env.get('BLENDER_BIN','blender'),'--background','--factory-startup','-noaudio','--python-exit-code','1','--python',str(ROOT/'scripts/lucy_scene.py'),'--','--variant',variant,'--out',str(out)]
    with (out/'blender.log').open('w') as log:
        try:result=subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
        except subprocess.TimeoutExpired:sys.exit(f'Blender timed out; see {out}/blender.log')
    if result.returncode:sys.exit(f'Blender exit {result.returncode}; see {out}/blender.log')
    for f in ['server-rack.glb','server-rack.blend','server-rack.obj','overview.png','front.png','left.png','top.png','corner.png','report.txt']:
        if not (out/f).is_file() or not (out/f).stat().st_size:sys.exit(f'Missing artifact {out/f}')
    print(f'Built {variant}: {out}',flush=True)
subprocess.run([sys.executable,str(ROOT/'scripts/prepare_lucy_viewer.py'),'--out',str(a.out)],check=True)

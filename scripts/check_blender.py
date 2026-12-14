#!/usr/bin/env python3
"""Run isolated Blender processes; preserve logs and require fresh artifacts."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

p = argparse.ArgumentParser()
p.add_argument('--blender', default=os.environ.get('BLENDER_BIN', 'blender'))
p.add_argument('--device', choices=['CPU','CUDA','OPTIX'], default='CPU')
p.add_argument('--source', type=Path)
p.add_argument('--out', type=Path, default=Path('work/blender-check'))
p.add_argument('--repeat', type=int, default=3)
p.add_argument('--timeout', type=int, default=240)
a = p.parse_args()
if a.repeat < 1:
    p.error('--repeat must be positive')
blender = shutil.which(a.blender)
if not blender:
    p.error('Blender not found; set BLENDER_BIN or --blender')
if a.source and not a.source.is_file():
    p.error('source does not exist')
run = a.out / time.strftime('%Y%m%d-%H%M%S')
run.mkdir(parents=True, exist_ok=False)
script = Path(__file__).with_name('blender_check.py').resolve()
for i in range(a.repeat):
    out = (run / str(i + 1)).resolve()
    cmd = [blender, '--background', '--factory-startup', '-noaudio', '--threads', '4', '--python-exit-code', '1', '--python', str(script), '--', '--out', str(out), '--device', a.device]
    if a.source:
        cmd += ['--source', str(a.source.resolve())]
    started = time.monotonic()
    log = run / f'{i+1}.log'
    with log.open('w') as stream:
        try:
            env = os.environ.copy()
            env['BLENDER_USER_RESOURCES'] = str((run / 'blender-user').resolve())
            result = subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT, timeout=a.timeout, env=env)
        except subprocess.TimeoutExpired:
            sys.exit(f'FAIL: Blender timed out; see {log}')
    expected = ['front.png','left.png','right.png','top.png','diagnostic.blend','diagnostic.glb','report.json']
    if result.returncode or not all((out / f).is_file() and (out / f).stat().st_size for f in expected):
        sys.exit(f'FAIL: Blender exit {result.returncode}; see {log}')
    report = json.loads((out / 'report.json').read_text())
    if not report.get('roundtrip_mesh_names_match'):
        sys.exit(f'FAIL: round trip; see {log}')
    print(f'PASS {i+1}/{a.repeat}: {time.monotonic()-started:.1f}s, {out}', flush=True)
print(f'Logs and artifacts: {run}')

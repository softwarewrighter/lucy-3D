"""Apply the reviewed staging manifest, refusing concurrent source changes."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
p=argparse.ArgumentParser()
p.add_argument('--install-skill',action='store_true')
a=p.parse_args()
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'work/integration/manifest.json').read_text())
for item in manifest:
    target=Path(item['target'])
    actual=hashlib.sha256(target.read_bytes()).hexdigest() if target.exists() else None
    if actual!=item['before_sha256']: raise SystemExit(f'Source changed since staging: {target}')
if a.install_skill:
    skill=Path.home()/'.codex/skills/less-wrong-3d'
    if skill.exists() or skill.is_symlink(): raise SystemExit(f'Skill already exists: {skill}; review before replacing')
for item in manifest:
    target=Path(item['target'])
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(item['staged'],target)
    print(target)
if a.install_skill:
    skill.parent.mkdir(parents=True,exist_ok=True)
    skill.symlink_to(root/'skills/less-wrong-3d',target_is_directory=True)
    print(f'Shared skill installed: {skill}')

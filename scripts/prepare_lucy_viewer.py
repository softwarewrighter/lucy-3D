"""Copy the two-version inspection page and pinned assets to its HTTP root."""
from pathlib import Path
import argparse
import shutil
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path,default=ROOT/'work/server-rack')
a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
shutil.copyfile(ROOT/'web/index.html',a.out/'index.html')
shutil.copyfile(ROOT/'shared/viewer-controls.js',a.out/'viewer-controls.js')
shutil.copytree(ROOT/'shared/vendor',a.out/'vendor',dirs_exist_ok=True)
link=a.out/'rack-empty'
if not link.exists(): link.symlink_to((ROOT/'work/detailed-rack').resolve(),target_is_directory=True)
print(a.out)

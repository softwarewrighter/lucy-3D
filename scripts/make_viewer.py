#!/usr/bin/env python3
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'shared'))
from viewer import write_viewer
p = argparse.ArgumentParser()
p.add_argument('project',choices=['1130','5100','lucy'])
p.add_argument('out',type=Path)
p.add_argument('--model')
p.add_argument('--title')
a=p.parse_args()
write_viewer(a.out,a.project,a.model,a.title)

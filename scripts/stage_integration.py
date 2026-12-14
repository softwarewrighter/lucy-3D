"""Prepare sibling-repository changes for review; never writes outside Lucy."""
import hashlib
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
stage=root/'work/integration'
stage.mkdir(parents=True,exist_ok=True)
manifest=[]
def add(target,text):
    relative=target.relative_to(root.parent)
    dest=stage/relative
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(text)
    manifest.append({'target':str(target),'staged':str(dest),'before_sha256':hashlib.sha256(target.read_bytes()).hexdigest() if target.exists() else None})

for project,port in [('1130',5823),('5100',5100)]:
    repo=root.parent/f's{project}-3D'
    old=(repo/'justfile').read_text()
    start=old.index('render:\n')
    end=old.find('\n#',start) if project=='1130' else old.index('\nsegment:',start)
    new=old[:start]+f'''render:
    python3 ../lucy-3D/scripts/build_model.py {project} --repo .

# Rebuild just the inspection page after changing shared controls.
viewer:
    python3 ../lucy-3D/scripts/make_viewer.py {project} work/ibm{project}/out

check-blender:
    python3 ../lucy-3D/scripts/check_blender.py --source work/ibm{project}/out/ibm{project}.glb
'''+old[end:]
    new=new.replace('blender_bin := "/Applications/Blender.app/Contents/MacOS/Blender"','blender_bin := env_var_or_default("BLENDER_BIN", "blender")')
    # Existing view/serve and model-specific diagnostic recipes remain available.
    add(repo/'justfile',new)
    add(repo/'AGENTS.md',f'''# Shared hardware modeling workflow

Use the shared `less-wrong-3d` skill in [../lucy-3D/skills/less-wrong-3d/SKILL.md](../lucy-3D/skills/less-wrong-3d/SKILL.md) when refining geometry, matching references, or validating renders.

Shared controls and process helpers live in `../lucy-3D/shared` and `../lucy-3D/scripts`. `just render` generates the viewer from that source. Do not add another keyboard listener or fork the common controls. Keep {project}-specific geometry here. See `../lucy-3D/docs/survey.md` for missing build dependencies and fidelity limitations.
''')
    readme=(repo/'README.md').read_text()
    readme+='''
## Shared Linux/Mac workflow

The shared controls, portable Blender runner, and versioned refinement skill live in
[`../lucy-3D`](../lucy-3D). Run `just viewer` to regenerate an existing output's
inspection page, or `just render` for a full build. `BLENDER_BIN` defaults to
`blender`; `XETAL_EXTENSIONS_ROOT` and `XETAL_BIN` override the extensions checkout
and executable. Missing Blender/Bpy modules produce an explicit dependency error.

Common controls: W/S zoom; A/D or left/right orbit; up/down change elevation;
I/K pan vertically; Space toggles rotation; R restores the overview and pauses
rotation. Camera targets use glTF Y-up. Mechanical controls remain model-specific.
The generated viewer replaces the older embedded/source-page controls described
above. Full production builds still require the X_eTaL Blender extension libraries.
'''
    if project=='5100':
        readme=readme.replace('The reusable Codex skill is named `less-wrong-3d` and is installed at `/Users/mike/.codex/skills/less-wrong-3d/SKILL.md`. It is installed Codex configuration, not repository source.','The reusable skill is versioned in `../lucy-3D/skills/less-wrong-3d/SKILL.md` and shared by all three modeling repositories.')
        readme=readme.replace('Up/Down             camera target up/down','Up/Down             orbit elevation up/down')
    add(repo/'README.md',readme)

# Generate Python only: Blender execution belongs to the checked shared runner.
repo=root.parent/'s1130-3D'
add(repo/'make-ibm1130.xtl','''## Generate the scene; scripts/build_model.py owns execution, logs and validation.
"bl:" u_se< "Blender"
"bm:" u_se< "Ibm1130"
n := "work/ibm1130/scene.py" bl:w_rite! ((1280, 720) bm:s_cene 0)
''')
# Retire the 5100 duplicate inline handler; its checked-in preview is generated too.
import sys
sys.path.insert(0,str(root/'shared'))
from viewer import write_viewer
preview=stage/'preview'
write_viewer(preview,'5100')
add(root.parent/'s5100-3D/web/index.html',(preview/'index.html').read_text())
add(root.parent/'s5100-3D/web/viewer-controls.js',(preview/'viewer-controls.js').read_text())
(stage/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(f'Staged {len(manifest)} changes under {stage}')

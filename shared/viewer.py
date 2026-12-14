"""Static local inspection viewer. One controls implementation for every model."""
import html
import json
import math
from pathlib import Path
import shutil

CAMERAS = {
 '1130': [('Overview', (2.05,-2.55,1.8), (0,-.05,.72)), ('Operator',(-.31,-1.18,1.16),(-.31,.04,.86)), ('Display',(-.37,-.92,1.15),(-.37,.24,1.07)), ('Keyboard',(-.31,-.78,1.05),(-.31,-.23,.71)), ('Disk',(.37,-.80,1.14),(.37,.06,.74))],
 '5100': [('Overview',(1.25,-1.45,1.35),(0,0,.93)), ('Operator',(0,-1.25,1.15),(0,-.25,.98)), ('Front panel',(0,-1.35,1.13),(0,-.32,1.0)), ('Keyboard',(0,-1.05,1.02),(0,-.31,.94)), ('Tape',(.62,-1.15,1.12),(.12,-.33,1.0))],
 'lucy': [('Overview',(1.7,-2,1.7),(0,0,.65)), ('Front',(0,-2.5,.65),(0,0,.65)), ('Left',(-2,-2,1.4),(0,0,.65)), ('Right',(2,-2,1.4),(0,0,.65)), ('Rear',(0,2.5,.65),(0,0,.65)), ('Top',(0,0,3),(0,0,.65)), ('Corner',(.9,-1.3,1.55),(.16,-.32,1.15))]
}

def camera(loc, aim):
    x,y,z = (loc[i]-aim[i] for i in range(3))
    radius = math.sqrt(x*x+y*y+z*z)
    return {'orbit': f'{math.atan2(x,-y)}rad {math.acos(z/radius)}rad {radius}m', 'target': f'{aim[0]}m {aim[2]}m {-aim[1]}m'}

def write_viewer(out, project, model=None, title=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    model = model or f'ibm{project}.glb'
    title = title or f'IBM {project}'
    views = [dict(name=n, **camera(loc,aim)) for n,loc,aim in CAMERAS[project]]
    cfg = {'model':model, 'views': views, 'hatch': project=='1130'}
    # Escape '<' in JSON so a model/title cannot terminate the script element.
    config = json.dumps(cfg).replace('<','\\u003c')
    buttons = ''.join(f'<button data-preset="{i}">{html.escape(v["name"])}</button>' for i,v in enumerate(views))
    actions = [('zoom-in','Zoom in'),('zoom-out','Zoom out'),('up','Elevation up'),('down','Elevation down'),('pan-up','Pan up'),('pan-down','Pan down'),('rotate','Resume rotation'),('reset','Reset')]
    buttons += ''.join(f'<button data-action="{a}">{n}</button>' for a,n in actions)
    if cfg['hatch']:
        buttons += '<button id="hatch">Open service hatch</button>'
    page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TITLE</title><link rel="icon" href="data:,"><script type="module" src="vendor/model-viewer-4.0.0.min.js"></script>
<style>body{margin:0;padding:16px;background:#181a1f;color:#eee;font:16px system-ui;text-align:center}model-viewer{display:block;width:100%;height:70vh;background:#252932}nav{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:14px}button,a{padding:8px;color:#eee;background:#33415a;border:1px solid #789;border-radius:5px}#status{min-height:1.5em}</style>
<h1>TITLE</h1><model-viewer id="mv" camera-controls environment-image="neutral" shadow-intensity="1" alt="TITLE"></model-viewer>
<nav>BUTTONS</nav><p>W/S zoom · A/D or ←/→ orbit · ↑/↓ elevation · I/K pan vertically · Space rotation · R reset</p>
<p id="status" role="status">Loading model…</p><p>Drag to orbit; right drag to pan; scroll or pinch to zoom.</p>
<script src="viewer-controls.js"></script><script>
const config=CONFIG;
window.addEventListener('error',e=>{if(/WebGL|renderer|context|xr/i.test(e.message||''))document.getElementById('status').textContent='Browser WebGL initialization failed. Try the dedicated viewer browser window.'});
customElements.whenDefined('model-viewer').then(()=>{
 const mv=document.getElementById('mv'), first=config.views[0];
 mv.cameraOrbit=first.orbit;mv.cameraTarget=first.target;
 const controls=ModelControls.attach(mv,{orbit:first.orbit,target:first.target,rotateButton:document.querySelector('[data-action="rotate"]')});
 document.querySelectorAll('[data-action]').forEach(b=>b.onclick=controls.actions[b.dataset.action]);
 document.querySelectorAll('[data-preset]').forEach(b=>b.onclick=()=>{const v=config.views[Number(b.dataset.preset)];controls.setView(v.orbit,v.target)});
 mv.addEventListener('load',()=>document.getElementById('status').textContent='Ready');
 mv.addEventListener('error',()=>document.getElementById('status').textContent='Model load failed. Check the build output and serve this directory over HTTP.');
 mv.src=config.model;
 if(config.hatch){let open=false;const b=document.getElementById('hatch');b.onclick=()=>{open=!open;mv.src=open?'ibm1130-open.glb':config.model;b.textContent=open?'Close service hatch':'Open service hatch'}}
});
</script></html>'''
    page = page.replace('TITLE',html.escape(title,quote=True)).replace('BUTTONS',buttons).replace('CONFIG',config)
    (out / 'index.html').write_text(page)
    shutil.copyfile(Path(__file__).with_name('viewer-controls.js'), out / 'viewer-controls.js')
    shutil.copytree(Path(__file__).with_name('vendor'), out / 'vendor', dirs_exist_ok=True)

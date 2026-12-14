# Three-repository survey

Surveyed 2026-11-01 on Linux, from the checked-out sources (not README claims).

| Area | s1130-3D | s5100-3D | lucy-3D |
|---|---|---|---|
| Source | Modular X_eTaL components, assembly, generated Python | Large X_eTaL scene with appended refinement strings and Python diagnostic helpers | Initially empty |
| Evidence | IBM diagram scans and original photograph; also a generated “photoish” illustration | Trellis reference GLB; manual and museum links; no local original photographs | User identifies StarTech 25U and mostly ProLiant Gen8, Gen9, Gen10, Gen10 Plus |
| Viewer | HTML embedded in X_eTaL; several scripts overwrite handlers and presets | Separate HTML; arrow up/down duplicates pan | Shared controls source added here |
| Pipeline | X_eTaL driver launches Blender internally | X_eTaL generates Python; justfile launches hard-coded Mac Blender | Direct Blender diagnostic independent of missing X_eTaL libraries |
| Artifacts | No generated blend/GLB checked in | Supplied reference GLB available | Diagnostic renders and round-trip assets in ignored work/ |

## Reuse

Reuse semantic object naming, modular material palettes, named cameras, glTF exports, studio lighting, and the 5100's reference-first incremental method. The 1130's actual GLB hinge operation is model-specific; the 5100 helper merely copies a GLB and should not imply mechanical articulation. Do not share geometry between unrelated machines. Share camera/input code, Blender process management, evidence manifests, and acceptance checks.

The 1130 viewer currently has multiple keyboard listeners. Its I/K handling changes both Y and Z through separate handlers. Several camera targets were written first as Z-up then overwritten as Y-up; the corrected presets also need to be checked against `(x,z,-y)`, including depth sign. The 5100 README says arrows raise/lower the camera target while 1130 says they orbit vertically. Use one explicit control contract and one handler.

Both justfiles expect a nonexistent `../X_eTaL-extensions` directory and its `xetal-x` binary. The available `../bak-X_eTaL-extensions` has no Blender/Bpy library in the checked-out tree. `../X_eTaL` has an `xetal` executable but no discovered Blender/Bpy library. A newer extensions checkout containing those modules is required to reproduce the original X_eTaL builds; changing paths alone will not repair them. Direct Blender import/render/export testing can proceed with the 5100 reference GLB.

A direct Blender 5.2.2 RNA probe confirms that `blend_method` is still present and `surface_render_method` accepts `DITHERED` and `BLENDED` on this build. The 1130 material compatibility code must therefore not be “fixed” from assumptions about other Blender versions; test the full generated scene when the extensions are restored. The 5100 contains repeated face-coordinate masks and hidden replacement objects: consolidate only after preserving reference comparisons, because changing these strings blindly could regress geometry.

## Runtime evidence

Installed Blender reports 5.2.2 LTS. Initial sandbox `nvidia-smi` failed because `/dev/nvidia*` was hidden. Outside the sandbox, the RTX 5060 Ti (16 GB) and matching 615.78.08 driver work. No driver installation or reboot is indicated. Isolated checks save their own reports and logs under `work/blender-check/`. Those establish tested import/render/export behavior, not a guarantee that Blender can never crash or that the original production scenes have been reproduced.

## Lucy reference status

After the initial survey, the Mac pushed checkpoint 3b775a8. It was fetched and fast-forwarded, recovering three-server and twelve-server layouts, Blender/GLB assets, and scene.py. Both layouts are now rebuilt using the refined rack; original Mac artifacts remain preserved. Exact chassis generations per rack position, accessories and installation photo views still require confirmation. Do not fill these from a generic image search. Manufacturer product references establish candidate dimensions, not Lucy's configuration. A rack blockout can be clearly labeled provisional; two faithful Lucy versions need the user's evidence.

## Verified runs

Three fresh OptiX processes using the supplied 5100 GLB passed on the RTX 5060 Ti: 14.7 s, 12.9 s, and 12.4 s. Each produced four 640×640 Cycles views, a saved scene, and a GLB that re-imported with matching mesh names. The source has one mesh, 119,378 vertices, and 138,837 triangles. The soft keys and face details remain limitations, visible in the inspected oblique render. Logs: `work/blender-check/20261101-123643/`.

Inside the restricted sandbox, Blender can write artifacts but hangs during shutdown with a PulseAudio `pa_write` permission failure, even with `-noaudio`. Do not confuse completed image writes with a passing process: the runner requires normal exit and enforces a timeout. Use execution outside the sandbox for Blender on this host.

## Recovered models and first server pass

The refined rack has actual square and slotted through holes, folded top brackets, washer/hex hardware, a baked-alpha StarTech decal that survives GLB export, casters and levelers. Both populations reuse that same native-scale GLB. Server mount height and ears were aligned to its mounting frame. The subsequent server pass uses official HPE Gen9 front views: 4×2 horizontal SFF carriers for DL360; an 8-SFF right bank, central grille and left media bay for the DL380 SFF study; 4×3 carriers for the alternate LFF study. These remain configuration studies, not proof of the actual mixed Gen8–Gen10 Plus inventory. Generic 4U storage geometry remains provisional.

The populated GLB exports exclude the presentation floor/backdrop so rotation can inspect the hardware from behind. Viewer JavaScript is pinned and vendored locally; Chromium software WebGL is available in a separate temporary profile when the user's normal browser fails ANGLE context initialization.

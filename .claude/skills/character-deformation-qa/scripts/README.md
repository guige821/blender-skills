# Character QA script

Run in an isolated Blender background process with a saved candidate, using --python-exit-code 2. The source file is never saved. Use a unique new JSON output path. Scope every mesh explicitly (deforming meshes only; rigid parented attachments get separate manual checks). Rig controls must be named non-deform bones, visible/selectable in the intended rig. If your rig uses object-based controls, separately validate those; this initial checker does not support them.

Example spec:
~~~json
{"rig":"ARM_Hero","controls":["hand_ik.L","hand_ik.R"],"meshes":["Body","Jacket"],"max_influences":4,"epsilon":0.0001,"frames":[1,12,24],"pairs":[["Body","Jacket"]]}
~~~

Set frames to real authored poses; do not assume any animation exists. FAIL is structural failure; REVIEW_REQUIRED means manual controller operation, anatomical pose, contact and render review remain required. Overlapping surface triangles can be intentional; zero candidates cannot prove absence of containment or between-frame collision. This first version does not detect wrong-bone semantic assignment, IK function, topology quality, or material issues. Do not use it as a sole release gate.

Smoke test: run fixture_test.py in a separate factory-startup background Blender with --python-exit-code 2. It creates an isolated synthetic rig and mesh in memory and checks clean, unweighted, missing control, and contact candidates. This is not a production asset test. Use actual model, actual controls and engine playback before release.

Research reference: https://github.com/CheshireMew/character-3d (MPL-2.0). New skill prose and script are independently implemented; no upstream source or assets are vendored.

## Integration fixture

In a new empty output directory, run `blender --background --factory-startup --disable-autoexec --python-exit-code 2 --python integration_test.py -- OUTPUT_DIRECTORY`. It drives a real control bone, samples evaluated skin deformation and frame-dependent surface intersections, tests bad weights/hidden controls/invalid specs and frame restoration, and saves good/bad synthetic fixtures. Run the CLI on each saved fixture in a fresh process; expect REVIEW_REQUIRED/0 and FAIL/2 respectively. Repeat with an existing report path (must fail without overwriting) and compare SHA-256 of the blend files before/after. This fixture is an articulated test shell, not a human anatomy or commercial-quality test.

# Character QA validation — JOY / Blender 5.3.1

## Scope and result

Tested implementation commit: `242c10eae7e41156f4cecefe71172f3f8779f1a2`.
Host: Joy. Blender 5.3.1, build `6dba84d904e6` (2026-12-08).
Execution: independent Windows background Blender processes via Blender Home MCP, factory startup, disabled embedded auto-execution, no changes to the live scene. Live scene remained unsaved default scene, dirty=false. No local language model used.

**Automated fixture and CLI regression: PASS. Production human character visual, rig usability and target engine delivery: NOT VERIFIED.** The integration fixture is a synthetic articulated mesh with a real driven deformation bone, not a production human character. A suitable user character file was not identified; do not treat this result as a G3–G8 asset approval.

## Reproduce

Use a new dedicated output directory, and run from the QA scripts directory:

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 2 --python fixture_test.py
blender --background --factory-startup --disable-autoexec --python-exit-code 2 --python integration_test.py -- OUTPUT_DIRECTORY
blender --background --factory-startup --disable-autoexec OUTPUT_DIRECTORY/good.blend --python-exit-code 2 --python character_qa.py -- --spec OUTPUT_DIRECTORY/spec.json --report OUTPUT_DIRECTORY/good_report.json
blender --background --factory-startup --disable-autoexec OUTPUT_DIRECTORY/bad.blend --python-exit-code 2 --python character_qa.py -- --spec OUTPUT_DIRECTORY/spec.json --report OUTPUT_DIRECTORY/bad_report.json
blender --background --factory-startup --disable-autoexec OUTPUT_DIRECTORY/good.blend --python-exit-code 2 --python character_qa.py -- --spec OUTPUT_DIRECTORY/invalid_spec.json --report OUTPUT_DIRECTORY/invalid_report.json
blender --background --factory-startup --disable-autoexec OUTPUT_DIRECTORY/bad.blend --python-exit-code 2 --python character_qa.py -- --spec OUTPUT_DIRECTORY/spec.json --report OUTPUT_DIRECTORY/good_report.json
```

Last invocation must refuse to overwrite the existing report. The reports require a new path. All 6 processes completed with the expected result:

| Invocation | Actual exit | Evidence |
|---|---:|---|
| Basic fixture | 0 | CHARACTER_QA_FIXTURE_PASS |
| Articulated integration | 0 | CHARACTER_QA_INTEGRATION_PASS 17 |
| Structurally good saved fixture | 0 | REVIEW_REQUIRED; frame 1 overlap count 0; frame 12 count 1 |
| Unweighted saved fixture | 2 | FAIL |
| Invalid frame specification | 2 | FAIL |
| Existing report | 2 | Refused overwrite; original report hash unchanged |

17 integration assertions: actual controller-induced evaluated mesh displacement; non-contact at frame 1; contact at frame 12; frame/subframe restoration; non-normalized weights; unweighted vertex; influence limit; disabled armature modifier; hidden control; missing control; missing mesh; missing collision-pair mesh; five malformed specifications (fractional frame, fractional influence cap, control string instead of list, duplicate mesh, self-pair).

Source SHA-256 before and after CLI invocations (unchanged):

- good.blend: `4089cdfdfbc2b70f0c456c4054c7dfe1d5a3ab9dc81ce61cf051964d9ddf2578`
- bad.blend: `c90e174d11c140bbb9f0274ba362dc9eb2d8d433336652a9fe8688ada088d3e1`

Tested script SHA-256:

- character_qa.py: `a50aa05e47868078803edb8da471aef8277a9d6d5b882b45b17597453d557474`
- fixture_test.py: `2d488e049e9644b24b02712d47064b863b051386336f4f3a062baf6954a31625`
- integration_test.py: `14d5b8527839f677a105fe26172c56d9a31bb9fd2221e066f070c1aa5ff58169`

Integration emitted two warnings about relative paths to Blender factory grease-pencil brush materials while saving fixtures. They did not prevent fresh CLI reload or change results. Actual character render, visual clipping review, controller UX, anatomical skinning, export and engine playback remain untested. Surface-overlap sampling cannot prove absence of containment, collisions between samples, or visible clipping. No screenshot is claimed as evidence.

---
name: character-deformation-qa
description: Audit selected character meshes, expected rig controls, skinning and sampled intersections without saving source Blender files.
license: MIT
metadata:
  version: "1.0.0"
  domain: blender
---

# character-deformation-qa

## Execute
Read character-production and character-rigging-advanced. Use the bundled scripts/character_qa.py in a separate background Blender process against a saved candidate, not the user's live scene. Provide explicit object names, expected controls and deform mesh list; do not silently skip missing items. Use a new report path. Example:
~~~sh
blender -b candidate.blend --disable-autoexec --python-exit-code 2 --python scripts/character_qa.py -- --spec qa_spec.json --report qa_report.json
~~~
See scripts/README.md for schema, limitations and fixture. The script checks requested rig, visible non-deform controls, armature links, skin weights, influence count and sampled surface intersections. It does not prove controllers work, anatomical correctness, full time coverage, containment, or visible clipping. Explicitly classify intersections: intended seams/contacts vs real defects, and inspect actual images. An unresolved intersection candidate is REVIEW_REQUIRED, not a clean pass.
Independently pose actual controls (both sides, mid-poses, transitions), render front/side/diagonal with frame and camera provenance. Sample evaluated meshes, inspect shoulder, elbow, wrist, pelvis, knee, ankle, hair/cloth and attachment seams. Check foot support, twist, motion continuity and constraint response; do not lower pose amplitudes to mask defects. Re-run same checks on repair and a holdout pose. Keep source unchanged, store JSON and actual screenshots. Only sign G3–G5 when structural evidence and visual/functional review agree; blocked/partial is not pass.

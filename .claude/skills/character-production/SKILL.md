---
name: character-production
description: Orchestrate game character production from reference or imported AI mesh through editable Blender and engine delivery.
license: MIT
metadata:
  version: "1.0.0"
  domain: blender
---

# character-production

## Workflow
Start with blender-director and the user-approved source version. Record target engine, asset budget, source/license provenance, reference IDs, scale, required motions, controls and export formats. Prefer a usable imported Tripo/Meshy mesh or licensed base when supplied; do not call paid generation without permission. Keep the original import and approved stage files immutable. Use a separate working file per candidate; do not overwrite an open user scene.
 
| Gate | Required evidence |
| --- | --- |
| G0 reference | character-reference-alignment: camera and consistent reference, uncertain hidden design listed |
| G1 shape | fixed-camera head front/profile/three-quarter and full-body front/side/back, compare to source; preserve accepted head |
| G2 topology | retopology, UV and materials: deformation loops, intentional mesh boundaries, budget and texture provenance |
| G3 rig | character-rigging-advanced: explicit usable controls, deform skeleton and skin links |
| G4 skin | character-deformation-qa: JSON structural audit and pose renders, no unresolved defects |
| G5 motion | independent poses, transitions, feet and garment contacts; inspect actual timeline |
| G6 face | character-facial-animation: actual intermediate and combined controls |
| G7 engine | character-engine-delivery: fresh import and real animation playback |
| G8 package | editable master, export, textures, proof, documentation, license manifest |

Skip out-of-scope gates explicitly, never mark skipped gates passed. Static-only work ends before rigging. User approval checkpoints take precedence. Otherwise fix the earliest failed gate and recheck affected downstream gates, keeping prior good files. Three iterations is not a passing criterion. Inspect actual renders and controls, not only script exit codes. Record stage, base SHA/file hash, scope, evidence paths, issue IDs, next owner and explicit unverified items. Use existing specialist skills for implementation. No automatic merge or asset publication.

---
name: character-rigging-advanced
description: Design and repair usable character controllers, deformation skeletons, weight transfer and twist handling.
license: MIT
metadata:
  version: "1.0.0"
  domain: blender
---

# character-rigging-advanced

## Procedure
Read rigging, retopology and character-production. Work on the approved static version; document rest pose, scale, axis convention, hierarchy and engine mapping. Check root motion, pelvis, shoulder, elbow, wrist, fingers, neck, jaw, eye, hip, knee, ankle. Separate deform bones from animator controls, constraints, corrective shapes and secondary chains. Never report a deform-only skeleton as an animator rig.
Fit rig to anatomical pivot and joint axes; preserve rest transforms. IK targets and pole controls must be visible/selectable, predictable, and actually drive the intended bones. Test FK/IK switching and both bend directions before skin cleanup. Assign rigid accessories to stable attachment bones; transfer weights only between compatible close surfaces. Keep layers and separate loose hair/cloth influences distinct. Use twist bones and corrective shapes when needed, not excessive smoothing.
Automatic weighting is a seed. Inspect unassigned vertices, weights on unintended bones, normalization, influence limits (set by target engine), left/right bleed and joint gradients. Use representative flexion/twist poses for localized weight fitting; keep unseen holdout poses and compare actual deformation. Never auto-assign unknown vertices to root or delete weights solely to meet a metric. Capture neutral, arm raise, elbow bend, wrist twist, squat and stride on both sides. Diagnose bone placement, controller constraints, then skin and corrective shapes. Save editable control rig, deformation export copy, control manifest, actual controller operation evidence and QA JSON.

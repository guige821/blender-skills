---
name: character-reference-alignment
description: Calibrate character multi-view reference, head and silhouette; diagnose AI mesh deviations and protect approved geometry.
license: MIT
metadata:
  version: "1.0.0"
  domain: blender
---

# character-reference-alignment

## Procedure
Separate authored references from AI-derived guesses. Record view angle, orientation, pose, image crop, identity landmarks and disagreements. Mark occluded details as hypotheses. Use fixed orthographic front, rear, both sides and diagonals where useful; lock render resolution, framing, object transform, lighting and camera transforms. Do not distort reference images to hide mismatch.
Start with head and whole-body proxy; compare head width/height, eye spacing, profile depth, neck, shoulder and pelvis landmarks, hands, feet, hair silhouette and clothing attachment. Use matching overlays and clean color renders. Distinguish mesh geometry from camera, material, normal and transparency issues by toggling one factor at a time in diagnostic copies. For existing AI meshes assess topology, disconnected shells, fused accessories and texture-baked details before choosing repairs.
Approve head before adding detail to body; preserve accepted mesh/UV/material and use same camera for before/after. If user requests a local edit, record protected objects and regions, save a new candidate, and compare target plus adjacent views. Never infer exact 3D depth from one view. Deliver reference sheet, camera settings, actual images and unresolved discrepancies. See character-production G0–G2.

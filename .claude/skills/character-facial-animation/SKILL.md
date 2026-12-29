---
name: character-facial-animation
description: Build and verify face controls, eye direction, blink, jaw, visemes and combined expressions.
license: MIT
metadata:
  version: "1.0.0"
  domain: blender
---

# character-facial-animation

## Procedure
Use approved neutral head and verified body rig. Lock face proportions, eye centers, skin material and head/hair attachment; inspect existing shape keys, drivers, bones, axes and vertex correspondence. Add separate blink L/R, look directions, brow, jaw, smile and required phoneme controls. Use shape keys/bones/hybrid according to engine mapping; preserve neutral and avoid destructive topology changes.
Check blink at 0/25/50/75/100 percent, one eye and both, with off-axis gaze and reopen. Inspect lids, lashes, eye white, iris and eyebrow isolation. Test jaw opening, mouth corners, A/O and other target visemes, teeth and tongue attachment; ensure mouth closure and no lip tearing. Inspect intermediate and combined states, head turns and hair movement, not just endpoints. Do not tune away reference identity or reduce motion to hide deformation.
Provide editable controls and channel mapping, neutral/expressive screenshots, a short actual animation and independent visual verdict. For runtime formats test the exported morphs and animations after fresh import. If facial animation is out of scope, explicitly skip G6.

"""Synthetic Blender smoke test; run only with --factory-startup in background."""
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from character_qa import audit

assert bpy.app.background, "Use isolated background Blender"
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = bpy.data.armatures.new("QAArm")
rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for name, deform, x in [("deform", True, 0), ("control", False, 1)]:
    b = arm.edit_bones.new(name)
    b.head = (x, 0, 0)
    b.tail = (x, 0, 1)
    b.use_deform = deform
bpy.ops.object.mode_set(mode="OBJECT")
def mesh(name, coords):
    m = bpy.data.meshes.new(name)
    m.from_pydata(coords, [], [(0, 1, 2)])
    m.update()
    o = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(o)
    return o
obj = mesh("Body", [(0,0,0), (1,0,0), (0,1,0)])
group = obj.vertex_groups.new(name="deform")
group.add([0,1,2], 1, "REPLACE")
mod = obj.modifiers.new("Skin", "ARMATURE")
mod.object = rig
other = mesh("Cross", [(0.2,0.2,-1), (0.2,0.2,1), (0.8,0.2,0)])
spec = {"rig":"Rig", "controls":["control"], "meshes":["Body"], "frames":[1], "pairs":[["Body","Cross"]]}
report = audit(spec)
assert report["status"] == "REVIEW_REQUIRED", report
assert report["contacts"][0]["triangle_pairs"] > 0, report
group.remove([0])
report = audit(spec)
assert report["status"] == "FAIL" and report["meshes"]["Body"]["counts"]["unweighted"] == 1, report
group.add([0], 1, "REPLACE")
assert audit({**spec, "controls":["missing"]})["status"] == "FAIL"
print("CHARACTER_QA_FIXTURE_PASS")

"""Isolated articulated test rig and CLI fixtures; not a production character."""
import json
import math
import sys
from pathlib import Path
import bpy

assert bpy.app.background
sys.path.insert(0, str(Path(__file__).resolve().parent))
from character_qa import audit

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
assert out.is_dir()
# Factory-startup contains default objects; remove only from isolated process.
for obj in list(bpy.context.scene.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
arm = bpy.data.armatures.new("TestSkeleton")
rig = bpy.data.objects.new("Rig", arm)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for name, deform, head, tail in [
    ("upper", True, (0, 0, 0), (0, 0, 1)),
    ("fore", True, (0, 0, 1), (0, 0, 2)),
    ("aux", True, (0, 0, 0), (0, 0, 1)),
    ("control", False, (0, 0, 1), (0, 0, 2)),
]:
    b = arm.edit_bones.new(name)
    b.head, b.tail, b.use_deform = head, tail, deform
arm.edit_bones["fore"].parent = arm.edit_bones["upper"]
bpy.ops.object.mode_set(mode="OBJECT")
control = rig.pose.bones["control"]
control.rotation_mode = "XYZ"
c = rig.pose.bones["fore"].constraints.new("COPY_ROTATION")
c.target, c.subtarget = rig, "control"
c.owner_space = c.target_space = "LOCAL"
control.rotation_euler = (0, 0, 0)
control.keyframe_insert("rotation_euler", frame=1)
control.rotation_euler = (0, 0, math.pi / 2)
control.keyframe_insert("rotation_euler", frame=12)

def mesh(name, coords, faces):
    data = bpy.data.meshes.new(name)
    data.from_pydata(coords, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    return obj

# Forearm test shell, attached to fore bone. Its world position is sampled
# from the evaluated mesh to construct an obstacle that intersects only pose B.
obj = mesh("Skin", [(-.1, 0, 1.4), (.1, 0, 1.4), (0, 0, 1.8)], [(0, 1, 2)])
g = obj.vertex_groups.new(name="fore")
g.add([0, 1, 2], 1, "REPLACE")
mod = obj.modifiers.new("Skin", "ARMATURE")
mod.object = rig
scene = bpy.context.scene

def vertices(frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    data = ev.to_mesh()
    try:
        return [ev.matrix_world @ v.co for v in data.vertices]
    finally:
        ev.to_mesh_clear()

a, b = vertices(1), vertices(12)
assert max((x-y).length for x, y in zip(a,b)) > .2, "Control must deform mesh"
center = sum(b[1:], b[0].copy()) / 3
normal = (b[1]-b[0]).cross(b[2]-b[0]).normalized()
edge = (b[1]-b[0]).normalized()
probe = mesh("Probe", [center-normal*.15-edge*.03, center+normal*.15-edge*.03,
                      center+edge*.08], [(0,1,2)])
spec = {"rig":"Rig", "controls":["control"], "meshes":["Skin"],
        "frames":[1,12], "pairs":[["Skin","Probe"]], "max_influences":2}
scene.frame_set(7, subframe=.25)
r = audit(spec)
assert (scene.frame_current, round(scene.frame_subframe,2)) == (7,.25), r
assert r["status"] == "REVIEW_REQUIRED", r
assert [v["triangle_pairs"] > 0 for v in r["contacts"]] == [False, True], r
checks = ["controller actually deforms mesh", "no contact at frame 1", "contact at frame 12", "frame and subframe restored"]
def failed(test, result, predicate):
    assert result["status"] == "FAIL" and predicate(result), (test, result)
    checks.append(test)
g.add([0], .5, "REPLACE")
failed("non-normalized", audit(spec), lambda r:r["meshes"]["Skin"]["counts"]["not_normalized"]==1)
g.add([0], 1, "REPLACE")
g.remove([0])
failed("unweighted", audit(spec), lambda r:r["meshes"]["Skin"]["counts"]["unweighted"]==1)
g.add([0], .4, "REPLACE")
obj.vertex_groups.new(name="upper").add([0], .3, "REPLACE")
obj.vertex_groups.new(name="aux").add([0], .3, "REPLACE")
failed("over influence limit", audit(spec), lambda r:r["meshes"]["Skin"]["counts"]["over_limit"]==1)
obj.vertex_groups.remove(obj.vertex_groups["upper"])
obj.vertex_groups.remove(obj.vertex_groups["aux"])
g.add([0],1,"REPLACE")
mod.show_viewport=False
failed("disabled armature",audit(spec),lambda r:any("modifier" in e for e in r["errors"]))
mod.show_viewport=True
arm.bones["control"].hide=True
failed("hidden control",audit(spec),lambda r:any("Control not exposed" in e for e in r["errors"]))
arm.bones["control"].hide=False
failed("missing control",audit({**spec,"controls":["missing"]}),lambda r:any("Missing control" in e for e in r["errors"]))
failed("missing mesh",audit({**spec,"meshes":["missing"]}),lambda r:any("Missing mesh" in e for e in r["errors"]))
failed("missing contact mesh",audit({**spec,"pairs":[["Skin","missing"]]}),lambda r:any("Missing intersection" in e for e in r["errors"]))
for patch in [{"frames":[1.5]}, {"max_influences":2.5}, {"controls":"control"}, {"meshes":["Skin","Skin"]}, {"pairs":[["Skin","Skin"]]}]:
    try:
        audit({**spec, **patch})
    except ValueError:
        checks.append("invalid spec rejected: " + str(patch))
    else:
        raise AssertionError(patch)
# Saved artifacts for independent CLI invocations.
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"good.blend"))
g.remove([0])
bpy.ops.wm.save_as_mainfile(filepath=str(out/"bad.blend"))
(out/"spec.json").write_text(json.dumps(spec),encoding="utf-8")
(out/"invalid_spec.json").write_text(json.dumps({**spec,"frames":[1.5]}),encoding="utf-8")
(out/"checks.json").write_text(json.dumps(checks,indent=2),encoding="utf-8")
print("CHARACTER_QA_INTEGRATION_PASS",len(checks))

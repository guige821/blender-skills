"""Read-only, explicitly scoped character QA. SPDX-License-Identifier: MIT."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree


def validate_spec(spec):
    if not isinstance(spec, dict):
        raise ValueError("Spec must be an object")
    if not isinstance(spec.get("rig"), str) or not spec["rig"]:
        raise ValueError("Nonempty rig name required")
    for key in ("controls", "meshes"):
        names = spec.get(key)
        if (not isinstance(names, list) or not names or
                not all(isinstance(n, str) and n for n in names) or
                len(set(names)) != len(names)):
            raise ValueError(f"{key}: explicit unique nonempty names required")
    frames, pairs = spec.get("frames", []), spec.get("pairs", [])
    if (not isinstance(frames, list) or any(type(f) is not int for f in frames)
            or len(set(frames)) != len(frames)):
        raise ValueError("frames: unique integer frames required")
    if not isinstance(pairs, list) or any(
        not isinstance(p, list) or len(p) != 2 or
        not all(isinstance(n, str) and n for n in p) or p[0] == p[1]
        for p in pairs
    ):
        raise ValueError("pairs: lists of two distinct nonempty mesh names required")
    if pairs and not frames:
        raise ValueError("Pairs require explicit frames")
    cap = spec.get("max_influences", 4)
    eps = spec.get("epsilon", 1e-4)
    if type(cap) is not int or cap < 1 or type(eps) not in (int, float) or not 0 < eps < 0.01:
        raise ValueError("Invalid thresholds")


def audit(spec):
    validate_spec(spec)
    errors, reviews, meshes, contacts = [], [], {}, []
    scene = bpy.context.scene
    rig = scene.objects.get(spec["rig"])
    if rig is None or rig.type != "ARMATURE":
        return {"status": "FAIL", "errors": ["Missing armature: " + spec["rig"]],
                "source": bpy.data.filepath, "blender": bpy.app.version_string,
                "meshes": {}, "contacts": [], "reviews": []}
    max_influences = int(spec.get("max_influences", 4))
    epsilon = float(spec.get("epsilon", 1e-4))
    deform = {bone.name for bone in rig.data.bones if bone.use_deform}
    if not deform:
        errors.append("No deform bones")
    if rig.hide_viewport or rig.hide_get() or rig.hide_select:
        errors.append("Armature is hidden or unselectable")
    for name in spec["controls"]:
        bone = rig.data.bones.get(name)
        pose = rig.pose.bones.get(name)
        if not bone or not pose:
            errors.append("Missing control: " + name)
        elif bone.use_deform or bone.hide or bone.hide_select:
            errors.append("Control not exposed as selectable non-deform bone: " + name)
        elif hasattr(bone, "collections") and len(bone.collections) and not any(
                c.is_visible_effectively if hasattr(c, "is_visible_effectively") else c.is_visible
                for c in bone.collections):
            errors.append("Control in hidden bone collections: " + name)
    for name in spec["meshes"]:
        obj = scene.objects.get(name)
        if obj is None or obj.type != "MESH":
            errors.append("Missing mesh: " + name)
            continue
        mods = [m for m in obj.modifiers if m.type == "ARMATURE" and m.show_viewport]
        if len(mods) != 1 or mods[0].object != rig or not mods[0].use_vertex_groups:
            errors.append("Expected one enabled vertex-group armature modifier: " + name)
        ids = {g.index for g in obj.vertex_groups if g.name in deform}
        counts = {"vertices": len(obj.data.vertices), "unweighted": 0,
                  "not_normalized": 0, "over_limit": 0, "nonfinite": 0}
        examples = {}
        for vertex in obj.data.vertices:
            weights = [g.weight for g in vertex.groups if g.group in ids]
            active = [w for w in weights if w > 0]
            flags = []
            if not all(math.isfinite(w) and 0 <= w <= 1 for w in weights):
                flags.append("nonfinite")
            if not active:
                flags.append("unweighted")
            elif abs(sum(active) - 1) > epsilon:
                flags.append("not_normalized")
            if len(active) > max_influences:
                flags.append("over_limit")
            for flag in flags:
                counts[flag] += 1
                if len(examples.setdefault(flag, [])) < 20:
                    examples[flag].append(vertex.index)
        if not counts["vertices"]:
            errors.append("Empty mesh: " + name)
        if any(counts[k] for k in counts if k != "vertices"):
            errors.append("Skin weight violations: " + name)
        meshes[name] = {"counts": counts, "examples": examples}
    frames = spec.get("frames", [])
    pairs = spec.get("pairs", [])
    if pairs and not frames:
        raise ValueError("Pairs require explicit frames")
    if not pairs:
        reviews.append("No surface pairs requested; no intersection test")
    original_frame, original_subframe = scene.frame_current, scene.frame_subframe
    try:
        for frame in frames if pairs else []:
            scene.frame_set(int(frame))
            depsgraph = bpy.context.evaluated_depsgraph_get()
            trees = {}
            for pair in pairs:
                if len(pair) != 2 or pair[0] == pair[1]:
                    raise ValueError("Each pair must name two distinct objects")
                for name in pair:
                    if name in trees:
                        continue
                    obj = scene.objects.get(name)
                    if not obj or obj.type != "MESH":
                        errors.append("Missing intersection mesh: " + name)
                        trees[name] = None
                        continue
                    evaluated = obj.evaluated_get(depsgraph)
                    mesh = evaluated.to_mesh()
                    try:
                        mesh.calc_loop_triangles()
                        coords = [evaluated.matrix_world @ v.co for v in mesh.vertices]
                        triangles = [tuple(t.vertices) for t in mesh.loop_triangles]
                        if not triangles:
                            errors.append("Empty evaluated surface: " + name)
                            trees[name] = None
                        else:
                            trees[name] = BVHTree.FromPolygons(coords, triangles, all_triangles=True)
                    finally:
                        evaluated.to_mesh_clear()
                a, b = (trees[n] for n in pair)
                if a is None or b is None:
                    continue
                hits = a.overlap(b)
                contacts.append({"frame": frame, "pair": pair, "triangle_pairs": len(hits),
                                 "examples": [list(x) for x in hits[:20]]})
                if hits:
                    reviews.append(f"Inspect contact {pair} at frame {frame}")
    finally:
        scene.frame_set(original_frame, subframe=original_subframe)
    return {"status": "FAIL" if errors else "REVIEW_REQUIRED",
            "errors": errors, "reviews": reviews, "meshes": meshes, "contacts": contacts,
            "rig": rig.name, "controls": spec["controls"], "frames": frames,
            "source": bpy.data.filepath, "blender": bpy.app.version_string,
            "limitations": ["Manual controller actuation and visual deformation review required",
                            "Surface overlap candidates are not proof of visible clipping; no containment or continuous collision guarantee"]}


def main():
    if not bpy.app.background:
        raise RuntimeError("Run CLI only in independent background Blender")
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    spec_path, report_path = Path(args.spec).resolve(), Path(args.report).resolve()
    if report_path.suffix.lower() != ".json" or report_path == spec_path or report_path.exists():
        raise ValueError("Report must be a new JSON file distinct from the spec")
    with spec_path.open(encoding="utf-8") as handle:
        spec = json.load(handle)
    try:
        report = audit(spec)
    except ValueError as exc:
        report = {"status": "FAIL", "errors": [str(exc)],
                  "source": bpy.data.filepath, "blender": bpy.app.version_string}
    with report_path.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, ensure_ascii=False)
    print("CHARACTER_QA", report["status"], str(report_path))
    if report["status"] == "FAIL":
        raise RuntimeError("Character QA structural failure")


if __name__ == "__main__":
    main()

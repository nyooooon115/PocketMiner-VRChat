"""Clean and fix UV mapping & strip leaked local filepaths from the 4 shipped FBX files.

Runs in Blender headless:
  blender --background --python Tools/blender/clean_ship_fbx.py
"""
import os
from pathlib import Path
import bpy
import mathutils

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS_PM = REPO_ROOT / "Assets" / "PocketMiner"


def project_box_uv(obj, mode="box", scale_u=1.0, scale_v=1.0):
    """Assign clean 0..1 planar/box UVs per polygon face in object local space."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv_layer = me.uv_layers.active
    verts = [v.co.copy() for v in me.vertices]
    if not verts:
        return
    xs = [v.x for v in verts]
    ys = [v.y for v in verts]
    zs = [v.z for v in verts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)
    dx = max(max_x - min_x, 1e-6)
    dy = max(max_y - min_y, 1e-6)
    dz = max(max_z - min_z, 1e-6)

    # First pass: compute projected bounds per face orientation bucket so beveled edges align cleanly
    for poly in me.polygons:
        n = poly.normal.normalized()
        if abs(n.z) > 0.90:
            u_axis = mathutils.Vector((1.0, 0.0, 0.0))
            v_axis = mathutils.Vector((0.0, 1.0 if n.z > 0 else -1.0, 0.0))
        else:
            v_axis = mathutils.Vector((0.0, 0.0, 1.0)) - n * n.z
            if v_axis.length < 1e-6:
                v_axis = mathutils.Vector((0.0, 1.0, 0.0))
            v_axis.normalize()
            u_axis = v_axis.cross(n).normalized()

        # Override special repeating strip modes
        if mode == "hazard_y":
            # Long edge along Y; wrap cleanly along Y
            for li in poly.loop_indices:
                vco = me.vertices[me.loops[li].vertex_index].co
                un = (vco.y - min_y) / dy
                if abs(n.z) > 0.7:
                    vn = (vco.x - min_x) / dx
                else:
                    vn = (vco.z - min_z) / dz
                uv_layer.data[li].uv = (un * scale_u, vn * scale_v)
            continue
        elif mode == "hazard_x" or mode == "belt_x":
            for li in poly.loop_indices:
                vco = me.vertices[me.loops[li].vertex_index].co
                un = (vco.x - min_x) / dx
                if abs(n.z) > 0.7:
                    vn = (vco.y - min_y) / dy
                else:
                    vn = (vco.z - min_z) / dz
                uv_layer.data[li].uv = (un * scale_u, vn * scale_v)
            continue

        # Standard face-axis projection over the object's extent along (u_axis, v_axis)
        us_all = [v.dot(u_axis) for v in verts]
        vs_all = [v.dot(v_axis) for v in verts]
        umin, umax = min(us_all), max(us_all)
        vmin, vmax = min(vs_all), max(vs_all)
        ud = max(umax - umin, 1e-6)
        vd = max(vmax - vmin, 1e-6)

        for li in poly.loop_indices:
            vco = me.vertices[me.loops[li].vertex_index].co
            un = (vco.dot(u_axis) - umin) / ud
            vn = (vco.dot(v_axis) - vmin) / vd
            uv_layer.data[li].uv = (un * scale_u, vn * scale_v)


def reset_digit_uv(obj):
    """Reset baked frame UV (e.g. 0.34..0.35 or 0.11..0.12) to frame 00 (0.00..0.01)."""
    me = obj.data
    if not me.uv_layers:
        return
    uv_layer = me.uv_layers.active
    us = [d.uv.x for d in uv_layer.data]
    if not us:
        return
    mid_u = 0.5 * (min(us) + max(us))
    for d in uv_layer.data:
        d.uv.x = 0.0 if d.uv.x < mid_u else 0.01
        d.uv.y = 0.0 if d.uv.y < 0.5 else 1.0


def fix_factory_scene(is_quest: bool):
    # 1. Reset SC_DigitMant and SC_DigitExp UVs to 0.00..0.01
    for name in ("SC_DigitMant", "SC_DigitExp"):
        obj = bpy.data.objects.get(name)
        if obj and obj.type == "MESH":
            reset_digit_uv(obj)

    # 2. Fix box/planar UVs on textured meshes that previously relied on Blender Generated coords
    uv_targets = [
        ("Floor", "box", 1.0, 1.0),
        ("HazardEdge-1", "hazard_y", 3.0, 1.0),
        ("HazardEdge1", "hazard_y", 3.0, 1.0),
        ("HazardEdgeF-1", "hazard_x", 4.0, 1.0),
        ("HazardEdgeF1", "hazard_x", 4.0, 1.0),
        ("MinerPanel", "box", 1.0, 1.0),
        ("SmelterPanel", "box", 1.0, 1.0),
        ("GenPanel", "box", 1.0, 1.0),
        ("MinerSign", "box", 1.0, 1.0),
        ("SmelterSign", "box", 1.0, 1.0),
        ("Crate0", "box", 1.0, 1.0),
        ("Crate1", "box", 1.0, 1.0),
        ("Crate2", "box", 1.0, 1.0),
        ("Belt", "belt_x", 4.0, 1.0),
    ]
    for obj_name, mode, su, sv in uv_targets:
        obj = bpy.data.objects.get(obj_name)
        if obj and obj.type == "MESH":
            project_box_uv(obj, mode=mode, scale_u=su, scale_v=sv)

    # Also ensure Cargo_BeltTop keeps clean 0..1 UV
    belt_top = bpy.data.objects.get("Cargo_BeltTop")
    if belt_top and belt_top.type == "MESH" and belt_top.data.uv_layers:
        uv_layer = belt_top.data.uv_layers.active
        # Cargo_BeltTop is a single quad facing +Z
        for poly in belt_top.data.polygons:
            verts = [belt_top.data.vertices[belt_top.data.loops[li].vertex_index].co for li in poly.loop_indices]
            xs = [v.x for v in verts]
            ys = [v.y for v in verts]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            dx = max(max_x - min_x, 1e-6)
            dy = max(max_y - min_y, 1e-6)
            for li in poly.loop_indices:
                vco = belt_top.data.vertices[belt_top.data.loops[li].vertex_index].co
                uv_layer.data[li].uv = ((vco.x - min_x) / dx, (vco.y - min_y) / dy)


def strip_image_paths():
    """Remove all image references from materials before FBX export so no local paths leak."""
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.node_tree:
            for node in list(mat.node_tree.nodes):
                if node.type == "TEX_IMAGE":
                    node.image = None
    for img in list(bpy.data.images):
        bpy.data.images.remove(img, do_unlink=True)


def clean_and_export(blend_rel: str, fbx_rel: str, kind: str):
    blend_path = ASSETS_PM / blend_rel
    fbx_path = ASSETS_PM / fbx_rel
    print(f"Processing {blend_rel} -> {fbx_rel}")
    # Load into an unsaved empty file (bpy.data.filepath == "") so FBX DocumentUrl/SrcDocumentUrl never leaks local user paths
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(blend_path), link=False) as (data_from, data_to):
        data_to.objects = list(data_from.objects)
    for obj in data_to.objects:
        if obj is not None:
            bpy.context.scene.collection.objects.link(obj)

    # Remove any Camera or Light objects so FBX stays clean
    for obj in list(bpy.data.objects):
        if obj.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(obj, do_unlink=True)
        else:
            obj.hide_render = False
            obj.hide_viewport = False

    if kind == "factory_pc":
        fix_factory_scene(is_quest=False)
    elif kind == "factory_quest":
        fix_factory_scene(is_quest=True)

    strip_image_paths()

    bpy.ops.export_scene.fbx(
        filepath=str(fbx_path),
        use_selection=False,
        path_mode="STRIP",
        embed_textures=False,
        apply_scale_options="FBX_SCALE_NONE",
        axis_forward="-Z",
        axis_up="Y",
    )
    print(f"  Exported clean FBX: {fbx_path} ({fbx_path.stat().st_size} bytes)")


def main():
    targets = [
        ("Models/PC/factory_v11_PC.blend", "Models/PC/factory_v11_PC.fbx", "factory_pc"),
        ("Models/PC/tablet_v3_PC.blend", "Models/PC/tablet_v3_PC.fbx", "tablet"),
        ("Models/Quest/factory_Quest.blend", "Models/Quest/factory_Quest.fbx", "factory_quest"),
        ("Models/Quest/tablet_v3_Quest.blend", "Models/Quest/tablet_v3_Quest.fbx", "tablet"),
    ]
    for blend_rel, fbx_rel, kind in targets:
        clean_and_export(blend_rel, fbx_rel, kind)


if __name__ == "__main__":
    main()

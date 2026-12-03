"""Build PocketMiner v2.0 PC & Quest Factory and Tablet FBXs in Blender 5.3.

Run in Blender headless:
  blender --background --python Tools/blender/build_v2_models.py
"""
import json
import math
from pathlib import Path
import bpy
import bmesh
import mathutils

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS_PM = REPO_ROOT / "Assets" / "PocketMiner"
LAYOUT_JSON = REPO_ROOT / "Tools" / "textures" / "tablet_touch_layout.json"


# ---- UV & Clean Export Helpers (from clean_ship_fbx.py) ----

def project_box_uv(obj, mode="box", scale_u=1.0, scale_v=1.0):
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

        if mode == "hazard_y":
            for li in poly.loop_indices:
                vco = me.vertices[me.loops[li].vertex_index].co
                un = (vco.y - min_y) / dy
                vn = (vco.x - min_x) / dx if abs(n.z) > 0.7 else (vco.z - min_z) / dz
                uv_layer.data[li].uv = (un * scale_u, vn * scale_v)
            continue
        if mode in ("hazard_x", "belt_x"):
            for li in poly.loop_indices:
                vco = me.vertices[me.loops[li].vertex_index].co
                un = (vco.x - min_x) / dx
                vn = (vco.y - min_y) / dy if abs(n.z) > 0.7 else (vco.z - min_z) / dz
                uv_layer.data[li].uv = (un * scale_u, vn * scale_v)
            continue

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


def fix_base_factory_uvs():
    for name in ("SC_DigitMant", "SC_DigitExp"):
        obj = bpy.data.objects.get(name)
        if obj and obj.type == "MESH":
            reset_digit_uv(obj)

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

    belt_top = bpy.data.objects.get("Cargo_BeltTop")
    if belt_top and belt_top.type == "MESH" and belt_top.data.uv_layers:
        uv_layer = belt_top.data.uv_layers.active
        for poly in belt_top.data.polygons:
            verts = [belt_top.data.vertices[belt_top.data.loops[li].vertex_index].co for li in poly.loop_indices]
            xs, ys = [v.x for v in verts], [v.y for v in verts]
            dx = max(max(xs) - min(xs), 1e-6)
            dy = max(max(ys) - min(ys), 1e-6)
            min_x, min_y = min(xs), min(ys)
            for li in poly.loop_indices:
                vco = belt_top.data.vertices[belt_top.data.loops[li].vertex_index].co
                uv_layer.data[li].uv = ((vco.x - min_x) / dx, (vco.y - min_y) / dy)


def strip_image_paths():
    for mat in bpy.data.materials:
        if mat.use_nodes and mat.node_tree:
            for node in list(mat.node_tree.nodes):
                if node.type == "TEX_IMAGE":
                    node.image = None
    for img in list(bpy.data.images):
        bpy.data.images.remove(img, do_unlink=True)


def get_or_make_mat(name: str, color=(0.3, 0.3, 0.35), metallic=0.5, roughness=0.4, emit=None, emit_s=1.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emit is not None:
            bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit_s
    return m


def link_mesh(name: str, bm: bmesh.types.BMesh, mat, box_uv=True):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if box_uv:
        project_box_uv(obj)
    return obj


def make_box(name: str, center, size, mat, rot_euler=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if any(abs(r) > 1e-6 for r in rot_euler):
        mrot = mathutils.Euler(rot_euler, "XYZ").to_matrix()
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=mrot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    return link_mesh(name, bm, mat)


def make_cyl(name: str, center, radius, depth, mat, segs=14, rot_euler=(0.0, 0.0, 0.0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs, radius1=radius, radius2=radius, depth=depth)
    if any(abs(r) > 1e-6 for r in rot_euler):
        mrot = mathutils.Euler(rot_euler, "XYZ").to_matrix()
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=mrot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    return link_mesh(name, bm, mat)


def make_front_quad(name: str, cx, cy, cz, w, h, mat, u_max=1.0, facing="-Y"):
    bm = bmesh.new()
    hw, hh = w * 0.5, h * 0.5
    if facing == "-Y":
        coords = [(cx - hw, cy, cz - hh), (cx + hw, cy, cz - hh), (cx + hw, cy, cz + hh), (cx - hw, cy, cz + hh)]
    elif facing == "+Z":
        coords = [(cx - hw, cy - hh, cz), (cx + hw, cy - hh, cz), (cx + hw, cy + hh, cz), (cx - hw, cy + hh, cz)]
    else:
        coords = [(cx - hw, cy, cz - hh), (cx + hw, cy, cz - hh), (cx + hw, cy, cz + hh), (cx - hw, cy, cz + hh)]
    vs = [bm.verts.new(c) for c in coords]
    f = bm.faces.new(vs)
    uv_lay = bm.loops.layers.uv.new("UVMap")
    uvs = [(0.0, 0.0), (u_max, 0.0), (u_max, 1.0), (0.0, 1.0)]
    for lp, uv in zip(f.loops, uvs):
        lp[uv_lay].uv = uv
    return link_mesh(name, bm, mat, box_uv=False)


def make_torus_ring(name: str, center, major_r, minor_r, mat, seg_major=22, seg_minor=8, axis="Y"):
    bm = bmesh.new()
    rings = []
    for i in range(seg_major):
        ang = 2.0 * math.pi * i / seg_major
        ca, sa = math.cos(ang), math.sin(ang)
        ring = []
        for j in range(seg_minor):
            phi = 2.0 * math.pi * j / seg_minor
            cp, sp = math.cos(phi), math.sin(phi)
            rr = major_r + minor_r * cp
            if axis == "Y":
                pt = (rr * ca, minor_r * sp, rr * sa)
            else:
                pt = (rr * ca, rr * sa, minor_r * sp)
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for i in range(seg_major):
        r0 = rings[i]
        r1 = rings[(i + 1) % seg_major]
        for j in range(seg_minor):
            jn = (j + 1) % seg_minor
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
    bmesh.ops.translate(bm, vec=center, verts=bm.verts)
    return link_mesh(name, bm, mat)


def build_drone_wingman(prefix: str, cx: float, cy: float, cz: float, m_dark, m_acc, m_glow):
    make_box(f"{prefix}_Body", (cx, cy, cz), (0.044, 0.044, 0.014), m_dark)
    make_box(f"{prefix}_Eye", (cx, cy - 0.023, cz), (0.018, 0.003, 0.008), m_glow)
    make_cyl(f"{prefix}_Light", (cx, cy, cz - 0.009), 0.006, 0.006, m_glow, segs=8)
    offsets = [(-0.030, -0.030), (0.030, -0.030), (-0.030, 0.030), (0.030, 0.030)]
    for idx, (ox, oy) in enumerate(offsets):
        ang = math.atan2(oy, ox)
        make_box(f"{prefix}_Arm{idx}", (cx + ox * 0.62, cy + oy * 0.62, cz), (0.040, 0.006, 0.005), m_dark, rot_euler=(0, 0, ang))
        make_cyl(f"{prefix}_Rotor{idx}", (cx + ox, cy + oy, cz + 0.007), 0.017, 0.002, m_acc, segs=12)


def build_v2_factory_parts():
    m_gun = get_or_make_mat("Gunmetal", (0.14, 0.15, 0.17), 0.8, 0.45)
    m_dark = get_or_make_mat("DarkMetal", (0.06, 0.065, 0.075), 0.72, 0.50)
    m_silver = get_or_make_mat("SILVER", (0.76, 0.78, 0.82), 0.9, 0.3)
    m_copper = get_or_make_mat("Copper", (0.68, 0.34, 0.14), 0.9, 0.32)
    m_brass = get_or_make_mat("Brass", (0.66, 0.50, 0.18), 0.9, 0.34)
    m_gold = get_or_make_mat("GOLD", (0.92, 0.68, 0.16), 0.95, 0.25)
    m_acc = get_or_make_mat("WarningOrange", (0.85, 0.22, 0.02), 0.25, 0.48)
    m_glow = get_or_make_mat("ScreenCyan", (0.02, 0.14, 0.18), 0.1, 0.25, emit=(0.0, 0.9, 1.0), emit_s=1.4)
    m_furn = get_or_make_mat("FurnaceGlow", (0.25, 0.04, 0.01), 0.0, 0.4, emit=(1.0, 0.3, 0.02), emit_s=1.5)
    m_fwhite = get_or_make_mat("FutureWhite", (0.90, 0.92, 0.96), 0.18, 0.22)
    m_lamp = get_or_make_mat("LampGlassWarm", (1.0, 0.82, 0.42), 0.0, 0.2, emit=(1.0, 0.68, 0.22), emit_s=1.3)

    # New materials for v2.0 features
    m_elabel = get_or_make_mat("ELabelMat", (1.0, 1.0, 1.0), 0.05, 0.4, emit=(1.0, 1.0, 1.0), emit_s=1.0)
    m_pride_banner = get_or_make_mat("PrideBannerMat", (1.0, 1.0, 1.0), 0.05, 0.35, emit=(0.8, 0.9, 1.0), emit_s=0.9)
    m_pride_mant = get_or_make_mat("V2_Pride_LifeMant_Mat", (1.0, 1.0, 1.0), 0.05, 0.3, emit=(0.0, 0.95, 1.0), emit_s=1.1)
    m_pride_exp = get_or_make_mat("V2_Pride_LifeExp_Mat", (1.0, 1.0, 1.0), 0.05, 0.3, emit=(0.0, 0.95, 1.0), emit_s=1.1)
    m_pride_area = get_or_make_mat("V2_Pride_Area_Mat", (1.0, 1.0, 1.0), 0.05, 0.3, emit=(0.8, 0.5, 1.0), emit_s=1.1)

    m_cyber_pink = get_or_make_mat("ThemeCyberPink", (0.18, 0.02, 0.14), 0.1, 0.25, emit=(1.0, 0.12, 0.68), emit_s=1.6)
    m_cyber_cyan = get_or_make_mat("ThemeCyberCyan", (0.02, 0.16, 0.18), 0.1, 0.25, emit=(0.05, 0.95, 1.0), emit_s=1.6)
    m_deep_blue = get_or_make_mat("ThemeDeepBlue", (0.04, 0.18, 0.32), 0.4, 0.35)
    m_bio_teal = get_or_make_mat("ThemeBioTeal", (0.02, 0.24, 0.22), 0.1, 0.25, emit=(0.08, 1.0, 0.72), emit_s=1.4)
    m_steam_brass = get_or_make_mat("ThemeSteamBrass", (0.72, 0.52, 0.18), 0.92, 0.3)
    m_space_solar = get_or_make_mat("ThemeSpaceSolar", (0.06, 0.14, 0.42), 0.75, 0.18, emit=(0.05, 0.25, 0.65), emit_s=0.6)

    # ---- 1. Storage Silo Tower (Left Wing X=[-0.398, -0.312], Y=[-0.135, +0.135]) ----
    make_box("V2_Storage_Deck", (-0.355, 0.000, 0.006), (0.082, 0.250, 0.012), m_gun)
    make_cyl("V2_Storage_SiloA", (-0.356, -0.060, 0.084), 0.032, 0.144, m_silver, segs=14)
    make_cyl("V2_Storage_SiloB", (-0.356, +0.055, 0.084), 0.032, 0.144, m_silver, segs=14)
    make_cyl("V2_Storage_BandA", (-0.356, -0.060, 0.118), 0.034, 0.012, m_acc, segs=14)
    make_cyl("V2_Storage_BandB", (-0.356, +0.055, 0.118), 0.034, 0.012, m_glow, segs=14)
    make_box("V2_Storage_Catwalk", (-0.356, 0.000, 0.162), (0.044, 0.175, 0.008), m_dark)
    make_box("V2_Storage_CraneBoom", (-0.332, 0.000, 0.182), (0.072, 0.010, 0.010), m_acc)

    # ---- 2. Research Lab Module (Rear-Left X=[-0.230, -0.050], Y=[+0.234, +0.318]) ----
    make_box("V2_Lab_Base", (-0.140, 0.275, 0.006), (0.170, 0.080, 0.012), m_gun)
    make_box("V2_Lab_Bay", (-0.140, 0.275, 0.052), (0.140, 0.064, 0.080), m_fwhite)
    make_box("V2_Lab_ServerStrip", (-0.140, 0.242, 0.054), (0.110, 0.004, 0.050), m_glow)
    make_cyl("V2_Lab_Pedestal", (-0.165, 0.275, 0.112), 0.010, 0.040, m_dark, segs=10)
    # Dish tilted forward at (-0.165, 0.275, 0.148)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=14, radius1=0.034, radius2=0.006, depth=0.022)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=mathutils.Euler((0.85, 0.0, 0.0), "XYZ").to_matrix(), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(-0.165, 0.275, 0.148), verts=bm.verts)
    link_mesh("V2_Lab_Dish", bm, m_silver)
    make_cyl("V2_Lab_Mast", (-0.092, 0.285, 0.132), 0.005, 0.080, m_dark, segs=8)
    make_cyl("V2_Lab_Beacon", (-0.092, 0.285, 0.176), 0.009, 0.010, m_glow, segs=8)

    # ---- 3. Drone Squadron Wingmen (hovering clearly left & right of central DroneBody) ----
    build_drone_wingman("V2_Drone2", -0.210, -0.055, 0.255, m_dark, m_acc, m_glow)
    build_drone_wingman("V2_Drone3", +0.185, -0.075, 0.255, m_dark, m_acc, m_glow)

    # ---- 4. Deep Area Spacetime Portal (Rear-Right X=[-0.020, +0.140], Y=[+0.245, +0.312]) ----
    make_box("V2_Portal_Base", (0.060, 0.278, 0.010), (0.150, 0.062, 0.020), m_dark)
    make_box("V2_Portal_PylonL", (0.000, 0.278, 0.115), (0.022, 0.032, 0.190), m_gun)
    make_box("V2_Portal_PylonR", (0.120, 0.278, 0.115), (0.022, 0.032, 0.190), m_gun)
    make_torus_ring("V2_Portal_RingOuter", (0.060, 0.278, 0.205), 0.072, 0.010, m_glow, seg_major=22, seg_minor=8, axis="Y")
    make_torus_ring("V2_Portal_RingInner", (0.060, 0.278, 0.205), 0.052, 0.007, m_cyber_pink, seg_major=18, seg_minor=8, axis="Y")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.026)
    bmesh.ops.translate(bm, vec=(0.060, 0.278, 0.205), verts=bm.verts)
    link_mesh("V2_Portal_Core", bm, m_glow)

    # ---- 5. 14-Ore Collection & 6-Trophy Showcase Rack (Right Wing X=[+0.316, +0.420], Y=[-0.215, +0.055]) ----
    make_box("V2_Trophy_Deck", (0.368, -0.080, 0.006), (0.098, 0.265, 0.012), m_gun)
    make_box("V2_Trophy_Case", (0.398, -0.080, 0.068), (0.026, 0.245, 0.116), m_dark)
    make_box("V2_Trophy_ShelfLow", (0.364, -0.080, 0.042), (0.056, 0.242, 0.008), m_gun)
    make_box("V2_Trophy_ShelfTop", (0.368, -0.080, 0.094), (0.048, 0.242, 0.008), m_gold)

    # 14 Ore Specimens (2 rows x 7 cols on lower shelf & deck edge, materials OreSpec_0..13)
    for idx in range(14):
        m_ore = get_or_make_mat(f"OreSpec_{idx}", (0.5, 0.6, 0.8), 0.2, 0.35, emit=(0.15, 0.25, 0.35), emit_s=0.4)
        col_i = idx % 2
        row_i = idx // 2
        ox = 0.344 + col_i * 0.032
        oy = -0.182 + row_i * 0.034
        oz = 0.018 if col_i == 0 else 0.056
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.011)
        bmesh.ops.scale(bm, vec=(1.0, 1.0, 1.15), verts=bm.verts)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=mathutils.Euler((0.2 * idx, 0.4 * idx, 0.3 * idx), "XYZ").to_matrix(), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(ox, oy, oz), verts=bm.verts)
        link_mesh(f"V2_OreSpec_{idx}", bm, m_ore)

    # 6 Achievement Trophies on Top Shelf (Z=0.100..0.142, distinct shapes + TrophyMat_0..5)
    for ti in range(6):
        m_tm = get_or_make_mat(f"TrophyMat_{ti}", (0.85, 0.68, 0.22), 0.9, 0.25, emit=(0.45, 0.32, 0.05), emit_s=0.4)
        ty = -0.180 + ti * 0.040
        tx = 0.366
        tz = 0.114
        bm = bmesh.new()
        if ti in (0, 2):  # Cup / Crown silhouette
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=10, radius1=0.008, radius2=0.015, depth=0.026)
        elif ti == 1:  # Obelisk
            bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=4, radius1=0.012, radius2=0.003, depth=0.034)
        elif ti in (3, 4):  # Star / Prism
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.014)
        else:  # Spacetime Orb
            bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.014)
        bmesh.ops.translate(bm, vec=(tx, ty, tz), verts=bm.verts)
        link_mesh(f"V2_Trophy_{ti}", bm, m_tm)

    # ---- 6. Pride Hologram Banner floating cleanly above Factory (Z=0.335..0.485) ----
    py = -0.042
    pz = 0.395
    make_box("V2_Pride_Frame", (0.0, py, pz), (0.376, 0.008, 0.148), m_dark)
    make_front_quad("V2_Pride_Banner", 0.0, py - 0.005, pz, 0.360, 0.135, m_pride_banner, u_max=1.0, facing="-Y")
    # Live digit windows aligned cleanly inside pride_banner.png slots:
    # Mant (0.16..0.31), E (0.32..0.39), Exp (0.40..0.55), Area (0.74..0.90), Y range -> Z inside pz +/- 0.0675
    dq_z = pz - 0.014
    make_front_quad("V2_Pride_LifeMant", -0.095, py - 0.006, dq_z, 0.046, 0.028, m_pride_mant, u_max=0.01, facing="-Y")
    make_front_quad("V2_Pride_LifeE", -0.056, py - 0.006, dq_z, 0.022, 0.024, m_elabel, u_max=1.0, facing="-Y")
    make_front_quad("V2_Pride_LifeExp", -0.018, py - 0.006, dq_z, 0.046, 0.028, m_pride_exp, u_max=0.01, facing="-Y")
    make_front_quad("V2_Pride_AreaNum", +0.118, py - 0.006, dq_z, 0.048, 0.028, m_pride_area, u_max=0.01, facing="-Y")

    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=6, radius1=0.018, radius2=0.028, depth=0.022)
    bmesh.ops.translate(bm, vec=(0.0, py, 0.485), verts=bm.verts)
    link_mesh("V2_Pride_Crown", bm, m_gold)

    # ---- 7. Four New Theme Shape Packs (TS7_..TS10_) cleanly routed outside central & wing silhouettes ----
    # TS7_: Cyber Neon (4 corner neon arches + overhead bridge)
    corners_in = [(-0.295, -0.215), (0.295, -0.215), (-0.295, 0.215), (0.295, 0.215)]
    for idx, (cx, cy) in enumerate(corners_in):
        make_box(f"TS7_Pillar_{idx}", (cx, cy, 0.145), (0.016, 0.016, 0.270), m_dark)
        make_box(f"TS7_NeonTube_{idx}", (cx, cy, 0.145), (0.020, 0.008, 0.250), m_cyber_pink if idx % 2 == 0 else m_cyber_cyan)
    make_box("TS7_ArchF", (0.0, -0.215, 0.285), (0.606, 0.016, 0.016), m_cyber_cyan)
    make_box("TS7_ArchB", (0.0, +0.215, 0.285), (0.606, 0.016, 0.016), m_cyber_pink)
    make_box("TS7_SignBar", (0.0, -0.215, 0.305), (0.260, 0.012, 0.014), m_cyber_pink)

    # TS8_: Deep Sea Lab (curved perimeter rib arches + sonar pods)
    for idx, rx in enumerate((-0.260, 0.260)):
        make_torus_ring(f"TS8_Rib_{idx}", (rx, 0.0, 0.145), 0.220, 0.009, m_deep_blue, seg_major=20, seg_minor=8, axis="X")
    for idx, (cx, cy) in enumerate(corners_in):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.022)
        bmesh.ops.translate(bm, vec=(cx, cy, 0.032), verts=bm.verts)
        link_mesh(f"TS8_SonarPod_{idx}", bm, m_bio_teal)

    # TS9_: Steampunk (brass cogs + arched copper boiler ribs + corner Edison lanterns)
    for idx, (gx, gy, gz) in enumerate([(-0.270, 0.218, 0.120), (0.285, 0.218, 0.120), (-0.285, -0.218, 0.095)]):
        make_cyl(f"TS9_CogWheel_{idx}", (gx, gy, gz), 0.044, 0.010, m_steam_brass, segs=12, rot_euler=(math.pi * 0.5, 0, 0))
    make_box("TS9_BoilerBridge", (0.0, 0.220, 0.225), (0.560, 0.014, 0.014), m_copper)
    for idx, (cx, cy) in enumerate(corners_in):
        make_cyl(f"TS9_LanternPole_{idx}", (cx, cy, 0.065), 0.005, 0.110, m_copper, segs=8)
        make_cyl(f"TS9_LanternGlow_{idx}", (cx, cy, 0.128), 0.014, 0.022, m_lamp, segs=8)

    # TS10_: Space Dock (angled twin orbital solar wings + docking beacons)
    make_box("TS10_SolarWingL", (-0.360, 0.0, 0.275), (0.090, 0.340, 0.006), m_space_solar, rot_euler=(0.0, -0.28, 0.0))
    make_box("TS10_SolarWingR", (+0.360, 0.0, 0.275), (0.090, 0.340, 0.006), m_space_solar, rot_euler=(0.0, +0.28, 0.0))
    make_box("TS10_SolarStrutL", (-0.312, 0.0, 0.262), (0.060, 0.016, 0.012), m_fwhite)
    make_box("TS10_SolarStrutR", (+0.312, 0.0, 0.262), (0.060, 0.016, 0.012), m_fwhite)
    for idx, (cx, cy) in enumerate(corners_in):
        make_cyl(f"TS10_DockSpire_{idx}", (cx, cy, 0.160), 0.006, 0.300, m_fwhite, segs=8)
        make_cyl(f"TS10_DockTip_{idx}", (cx, cy, 0.316), 0.010, 0.014, m_glow, segs=8)


def convert_to_quest_and_decimate():
    def solid_q(name, color, rough=0.45, met=0.4, emit=None, es=1.0):
        return get_or_make_mat(name, color, met, rough, emit, es)

    pal = {
        "Q_Gunmetal": solid_q("Q_Gunmetal", (0.16, 0.17, 0.19), 0.4, 0.8),
        "Q_Dark": solid_q("Q_Dark", (0.05, 0.05, 0.06), 0.5, 0.6),
        "Q_Accent": solid_q("Q_Accent", (0.95, 0.45, 0.05), 0.4, 0.4),
        "Q_Glow": solid_q("Q_Glow", (0.0, 0.3, 0.35), 0.3, 0.1, (0.0, 0.9, 1.0), 1.5),
        "Q_White": solid_q("Q_White", (0.88, 0.90, 0.93), 0.25, 0.2),
        "Q_Copper": solid_q("Q_Copper", (0.65, 0.35, 0.15), 0.35, 0.9),
        "Q_Gold": solid_q("Q_Gold", (0.90, 0.65, 0.15), 0.28, 0.95),
        "Q_Wood": solid_q("Q_Wood", (0.45, 0.32, 0.18), 0.8, 0.0),
        "Q_Red": solid_q("Q_Red", (0.75, 0.08, 0.05), 0.35, 0.2),
        "Q_Green": solid_q("Q_Green", (0.10, 0.65, 0.25), 0.35, 0.2, (0.05, 0.5, 0.15), 0.7),
        "Q_Yellow": solid_q("Q_Yellow", (0.90, 0.70, 0.10), 0.35, 0.2),
        "Q_Ice": solid_q("Q_Ice", (0.62, 0.82, 0.92), 0.15, 0.05, (0.25, 0.45, 0.6), 0.8),
        "Q_Rust": solid_q("Q_Rust", (0.32, 0.15, 0.09), 0.95, 0.0),
        "Q_Digits": solid_q("Q_Digits", (1.0, 1.0, 1.0), 0.4, 0.05, (1.0, 1.0, 1.0), 0.9),
    }

    kill_patterns = ("PQ_BaseRivet", "_Screw", "CS_Tick", "FBolt", "_Bolt")
    for obj in list(bpy.data.objects):
        if obj.type == "MESH" and any(p in obj.name for p in kill_patterns):
            bpy.data.objects.remove(obj, do_unlink=True)

    keep_named = {"FloorTex", "PanelTex", "PanelTexFront", "BeltTopTex", "PrideBannerMat", "ELabelMat"}
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        for i, m in enumerate(obj.data.materials):
            if m is None:
                continue
            mn = m.name
            if mn in keep_named or mn.startswith(("OreSpec_", "TrophyMat_", "V2_Pride_")):
                continue
            if "Digit" in mn:
                obj.data.materials[i] = pal["Q_Digits"]
            elif "Floor" in mn:
                obj.data.materials[i] = get_or_make_mat("FloorTex", (0.85, 0.88, 0.90), 0.4, 0.5)
            elif "BeltTop" in mn:
                obj.data.materials[i] = get_or_make_mat("BeltTopTex", (1.0, 1.0, 1.0), 0.05, 0.7)
            elif "PanelTexFront" in mn:
                obj.data.materials[i] = get_or_make_mat("PanelTexFront", (1.0, 1.0, 1.0), 0.25, 0.45)
            elif "PanelTex" in mn:
                obj.data.materials[i] = get_or_make_mat("PanelTex", (1.0, 1.0, 1.0), 0.3, 0.5)
            elif any(k in mn for k in ("Glow", "Cyan", "SegOn", "Gem", "FurnaceGlow", "Cyber", "BioTeal")):
                obj.data.materials[i] = pal["Q_Glow"]
            elif any(k in mn for k in ("Ice", "SpaceSolar", "DeepBlue")):
                obj.data.materials[i] = pal["Q_Ice"]
            elif any(k in mn for k in ("Gold", "Brass", "Pip")):
                obj.data.materials[i] = pal["Q_Gold"]
            elif "Copper" in mn:
                obj.data.materials[i] = pal["Q_Copper"]
            elif any(k in mn for k in ("Rust", "Rock")):
                obj.data.materials[i] = pal["Q_Rust"]
            elif "Red" in mn or "ValveRed" in mn:
                obj.data.materials[i] = pal["Q_Red"]
            elif "Green" in mn:
                obj.data.materials[i] = pal["Q_Green"]
            elif "Yellow" in mn or "Hazard" in mn or "Sign" in mn:
                obj.data.materials[i] = pal["Q_Yellow"]
            elif "White" in mn or "Future" in mn:
                obj.data.materials[i] = pal["Q_White"]
            elif "Crate" in mn or "Wood" in mn:
                obj.data.materials[i] = pal["Q_Wood"]
            elif "Orange" in mn or "Accent" in mn:
                obj.data.materials[i] = pal["Q_Accent"]
            elif "Dark" in mn or "Rubber" in mn or "Black" in mn:
                obj.data.materials[i] = pal["Q_Dark"]
            else:
                obj.data.materials[i] = pal["Q_Gunmetal"]

        # Decimate dense meshes so total Quest Factory tris stays well below 64k
        dg = bpy.context.evaluated_depsgraph_get()
        ev = obj.evaluated_get(dg)
        me = ev.to_mesh()
        t_cnt = sum(len(p.vertices) - 2 for p in me.polygons)
        ev.to_mesh_clear()
        if t_cnt > 500:
            mod = obj.modifiers.new("dec", "DECIMATE")
            mod.ratio = 0.52
            bpy.context.view_layer.objects.active = obj
            try:
                bpy.ops.object.modifier_apply(modifier="dec")
            except Exception:
                obj.modifiers.remove(mod)
        elif t_cnt > 220:
            mod = obj.modifiers.new("dec", "DECIMATE")
            mod.ratio = 0.72
            bpy.context.view_layer.objects.active = obj
            try:
                bpy.ops.object.modifier_apply(modifier="dec")
            except Exception:
                obj.modifiers.remove(mod)

    dg = bpy.context.evaluated_depsgraph_get()
    total = 0
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            ev = obj.evaluated_get(dg)
            me = ev.to_mesh()
            total += sum(len(p.vertices) - 2 for p in me.polygons)
            ev.to_mesh_clear()
    print(f"Quest Factory v2 total tris = {total}")
    assert total <= 64000, f"Quest Factory tris too high: {total}"


def export_clean_fbx(out_rel: str):
    strip_image_paths()
    for obj in list(bpy.data.objects):
        if obj.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(obj, do_unlink=True)
        else:
            obj.hide_render = False
            obj.hide_viewport = False
    out_path = ASSETS_PM / out_rel
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=str(out_path),
        use_selection=False,
        path_mode="STRIP",
        embed_textures=False,
        apply_scale_options="FBX_SCALE_NONE",
        axis_forward="-Z",
        axis_up="Y",
    )
    print(f"Exported: {out_path} ({out_path.stat().st_size} bytes)")


def build_tablet_v4(src_blend_rel: str, out_fbx_rel: str, layout: dict):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(ASSETS_PM / src_blend_rel), link=False) as (df, dt):
        dt.objects = list(df.objects)
    for o in dt.objects:
        if o is not None and o.type == "MESH":
            bpy.context.scene.collection.objects.link(o)

    # Create flush top-bar live digit quads aligned with tablet_touch_layout.json
    # Screen coordinates: X in [-0.104..+0.104], Z in [-0.064..+0.064], Y = -0.0086
    m_digits = get_or_make_mat("Tab_MoneyMant_Mat", (1, 1, 1), 0.05, 0.3, (0.0, 0.95, 1.0), 1.1)
    m_exp = get_or_make_mat("Tab_MoneyExp_Mat", (1, 1, 1), 0.05, 0.3, (0.0, 0.95, 1.0), 1.1)
    m_area = get_or_make_mat("Tab_Area_Mat", (1, 1, 1), 0.05, 0.3, (0.6, 0.85, 1.0), 1.1)
    m_shard = get_or_make_mat("Tab_Shard_Mat", (1, 1, 1), 0.05, 0.3, (0.85, 0.55, 1.0), 1.1)
    m_e = get_or_make_mat("ELabelMat", (1, 1, 1), 0.05, 0.3, (1.0, 1.0, 1.0), 1.0)

    slot_mats = {
        "Tab_MoneyMant": (m_digits, 0.01),
        "Tab_MoneyE": (m_e, 1.0),
        "Tab_MoneyExp": (m_exp, 0.01),
        "Tab_AreaNum": (m_area, 0.01),
        "Tab_ShardNum": (m_shard, 0.01),
    }

    for name, info in layout["top_slots"].items():
        mat, umax = slot_mats[name]
        bx = -0.104 + 0.208 * info["u_center"]
        bz = -0.064 + 0.128 * info["v_center"]
        qw = 0.208 * info["u_size"] * 0.92
        qh = 0.128 * info["v_size"] * 0.86
        make_front_quad(name, bx, -0.0090, bz, qw, qh, mat, u_max=umax, facing="-Y")

    # Add exact 9 Empty touch reference anchors so Unity places VRCContactReceivers cleanly without axis guesswork
    for group_key in ("tabs", "actions"):
        for rname, info in layout[group_key].items():
            bx = -0.104 + 0.208 * info["u_center"]
            bz = -0.064 + 0.128 * info["v_center"]
            emp = bpy.data.objects.new(rname, None)
            emp.empty_display_type = "PLAIN_AXES"
            emp.location = (bx, -0.0120, bz)
            bpy.context.scene.collection.objects.link(emp)

    export_clean_fbx(out_fbx_rel)


def main():
    layout = json.loads(LAYOUT_JSON.read_text(encoding="utf-8"))

    # 1. Load factory_v11_PC.blend into unsaved empty scene -> build factory_v12_PC.fbx
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(ASSETS_PM / "Models/PC/factory_v11_PC.blend"), link=False) as (df, dt):
        dt.objects = list(df.objects)
    for o in dt.objects:
        if o is not None and o.type == "MESH":
            bpy.context.scene.collection.objects.link(o)

    fix_base_factory_uvs()
    build_v2_factory_parts()
    export_clean_fbx("Models/PC/factory_v12_PC.fbx")

    # 2. Convert current full v2 scene into decimated Quest scene -> factory_v2_Quest.fbx
    convert_to_quest_and_decimate()
    export_clean_fbx("Models/Quest/factory_v2_Quest.fbx")

    # 3. Build PC & Quest v4 Tablets with flush top-bar digit quads & 9 TouchRef Empties
    build_tablet_v4("Models/PC/tablet_v3_PC.blend", "Models/PC/tablet_v4_PC.fbx", layout)
    build_tablet_v4("Models/Quest/tablet_v3_Quest.blend", "Models/Quest/tablet_v4_Quest.fbx", layout)
    print("Blender v2.0 model build COMPLETE.")


if __name__ == "__main__":
    main()

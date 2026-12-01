# Render the two prestige themes missing from the original set:
# theme3 Toxic (green accent, lime glow) and theme4 Lava (deep red/black,
# stronger glow). Same base (factory_v5_PC.blend), camera, lights and
# resolution as build_prestige_themes.py so the six renders form one set.
# Palettes follow GameDesign/EVOLUTION.md (colors only defined there;
# no TS3/TS4 shape packs exist yet, so the shared PP1-PP3 prestige props
# are used, lvl 3 = all props shown, per the "shown at theme>=3" rule).
import bpy, math, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE, "factory_v5_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
def set_col(mat_name, color=None, emission=None, metallic=None, rough=None):
    m = M.get(mat_name)
    if not m or not m.use_nodes: return
    b = m.node_tree.nodes.get("Principled BSDF")
    if not b: return
    if color: b.inputs["Base Color"].default_value = (*color, 1)
    if emission: b.inputs["Emission Color"].default_value = (*emission, 1)
    if metallic is not None: b.inputs["Metallic"].default_value = metallic
    if rough is not None: b.inputs["Roughness"].default_value = rough
def floor_tint(color, fac=0.35):
    m = M.get("FloorTex")
    if not m: return
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    mix = nt.nodes.get("ThemeMix")
    if not mix:
        tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None)
        if not tex: return
        mix = nt.nodes.new("ShaderNodeMixRGB"); mix.name = "ThemeMix"; mix.blend_type = 'MULTIPLY'
        for l in list(nt.links):
            if l.from_node == tex and l.to_socket.name == "Base Color":
                nt.links.remove(l)
        nt.links.new(tex.outputs["Color"], mix.inputs[1])
        nt.links.new(mix.outputs["Color"], b.inputs["Base Color"])
    mix.inputs[2].default_value = (*color, 1); mix.inputs["Fac"].default_value = fac
THEME_MAT = bpy.data.materials.new("ThemeGlow"); THEME_MAT.use_nodes = True
_tb = THEME_MAT.node_tree.nodes["Principled BSDF"]; _tb.inputs["Roughness"].default_value = 0.2
GOLD_M = bpy.data.materials.new("ThemeGold"); GOLD_M.use_nodes = True
_gb = GOLD_M.node_tree.nodes["Principled BSDF"]; _gb.inputs["Base Color"].default_value = (0.9, 0.65, 0.15, 1); _gb.inputs["Metallic"].default_value = 0.95; _gb.inputs["Roughness"].default_value = 0.25
def box(name, loc, scale, material, bevel=0.002):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name
    o.scale = (scale[0]/2, scale[1]/2, scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = o.modifiers.new("bev", "BEVEL"); mod.width = bevel; mod.segments = 2
    if material: o.data.materials.append(material)
    return o
def cyl(name, loc, r, depth, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    if material: o.data.materials.append(material)
    return o
def sph(name, loc, r, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r, location=loc)
    o = bpy.context.object; o.name = name
    if material: o.data.materials.append(material)
    return o
def cone(name, loc, r, h, material):
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=0.0005, depth=h, location=loc)
    o = bpy.context.object; o.name = name
    if material: o.data.materials.append(material)
    return o
# PP1: holo planet on stand (back-left corner)
cyl("PP1_HoloPole", (-0.26, 0.185, 0.07), 0.004, 0.12, M["DarkMetal"])
sph("PP1_HoloPlanet", (-0.26, 0.185, 0.155), 0.030, THEME_MAT)
bpy.ops.mesh.primitive_torus_add(major_radius=0.042, minor_radius=0.0025, major_segments=24, minor_segments=6, location=(-0.26, 0.185, 0.155), rotation=(math.radians(70), 0, 0.4))
_r = bpy.context.object; _r.name = "PP1_HoloRing"; _r.data.materials.append(THEME_MAT)
# PP2: theme crystals around base front edge
for i, (cx, cy, h) in enumerate([(-0.24, -0.185, 0.035), (-0.13, -0.195, 0.025), (0.10, -0.195, 0.030), (0.24, -0.185, 0.022), (-0.27, 0.02, 0.028)]):
    cone(f"PP2_Crystal{i}", (cx, cy, 0.012 + h/2), 0.008, h, THEME_MAT)
# PP3 (shown at theme>=3): base trim ring
for sx in (-1, 1): box(f"PP3_TrimX{sx}", (sx*0.302, 0, 0.016), (0.012, 0.44, 0.006), GOLD_M, 0.001)
for sy in (-1, 1): box(f"PP3_TrimY{sy}", (0, sy*0.222, 0.016), (0.59, 0.012, 0.006), GOLD_M, 0.001)
PP = {1: [o for o in scene.objects if o.name.startswith("PP1_")],
      2: [o for o in scene.objects if o.name.startswith("PP2_")],
      3: [o for o in scene.objects if o.name.startswith("PP3_")]}
# --- scene setup (same as build_prestige_themes.py) ---
for o in list(scene.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
scene.world = bpy.data.worlds.new("W"); scene.world.use_nodes = True
WBG = scene.world.node_tree.nodes["Background"]
bpy.ops.object.light_add(type='AREA', location=(0.45, 0.35, 0.65)); KEY = bpy.context.object; KEY.data.energy = 380; KEY.scale = (0.7, 0.7, 0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3, -0.3, 0.3)); bpy.context.object.data.energy = 8; bpy.context.object.data.color = (0.6, 0.8, 1.0)
bpy.ops.object.camera_add(location=(0.60, -0.66, 0.47)); cam = bpy.context.object; scene.camera = cam
import mathutils
d = mathutils.Vector((0, 0, 0.03)) - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.render.engine = 'CYCLES'; scene.cycles.samples = 24; scene.cycles.device = 'CPU'
scene.render.resolution_x = 832; scene.render.resolution_y = 624
# (name, accent, glow, furnace, bg, tint, prop_level, glow_strength, copper, brass)
THEMES = [
 ("theme3", (0.15, 0.70, 0.10), (0.55, 1.0, 0.15), (0.45, 0.95, 0.10), (0.008, 0.016, 0.006), (0.70, 1.0, 0.55), 3, 1.6, (0.22, 0.62, 0.38), (0.52, 0.74, 0.24)),
 ("theme4", (0.75, 0.05, 0.02), (1.0, 0.30, 0.02), (1.0, 0.22, 0.02), (0.018, 0.006, 0.004), (1.0, 0.55, 0.40), 3, 2.4, (0.48, 0.11, 0.03), (0.95, 0.45, 0.08)),
]
for name, accent, glow, furn, bg, tint, lvl, strength, copper, brass in THEMES:
    set_col("WarningOrange", color=accent)
    set_col("CargoGold", color=accent)
    # Evolution trim (T2/T3 parts + TS1 copper pipes) follows the theme too
    set_col("Copper", color=copper, metallic=0.95, rough=0.30)
    set_col("Brass", color=brass, metallic=0.95, rough=0.32)
    _gb.inputs["Base Color"].default_value = (*brass, 1)  # PP3 trim ring uses the theme brass
    set_col("ScreenCyan", emission=glow)
    set_col("FurnaceGlow", emission=furn)
    _tb.inputs["Base Color"].default_value = (*glow, 1); _tb.inputs["Emission Color"].default_value = (*glow, 1); _tb.inputs["Emission Strength"].default_value = strength
    floor_tint(tint, 0.35)
    WBG.inputs[0].default_value = (*bg, 1); WBG.inputs[1].default_value = 0.35
    KEY.data.color = tint
    for lv, objs in PP.items():
        for o in objs: o.hide_render = lv > lvl
    scene.render.filepath = os.path.join(BASE, f"factory_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
print("themes 3+4 done")

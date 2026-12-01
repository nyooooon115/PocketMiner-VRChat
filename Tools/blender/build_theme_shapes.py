import bpy, math, random, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v5_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
rnd = random.Random(4)
def solid(name, color, rough=0.4, metallic=0.3, emission=None):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=1.2
    return m
ROCK_RUST = solid("ShapeRustRock",(0.30,0.13,0.08),0.95,0.0)
ICE = solid("ShapeIce",(0.62,0.82,0.92),0.12,0.05,emission=(0.25,0.45,0.6))
ICE_DARK = solid("ShapeIceDark",(0.35,0.55,0.70),0.3,0.1)
GOLD = solid("ShapeGold",(0.90,0.65,0.15),0.25,0.95)
DOME = solid("ShapeDome",(0.06,0.06,0.07),0.35,0.85)
MB, MDK = M["Gunmetal"], M["DarkMetal"]
def box(name, loc, scale, material, bevel=0.002, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=2
    if material: o.data.materials.append(material)
    return o
def cyl(name, loc, r, depth, material, rot=(0,0,0), verts=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def sph(name, loc, r, material, sz=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=r, location=loc)
    o=bpy.context.object; o.name=name; o.scale=(1,1,sz); bpy.ops.object.transform_apply(scale=True)
    if material: o.data.materials.append(material)
    return o
def cone(name, loc, r, h, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=0.0005, depth=h, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def rock(name, loc, r, material):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=loc)
    o=bpy.context.object; o.name=name
    for v in o.data.vertices:
        v.co.x+=rnd.uniform(-r*0.25,r*0.25); v.co.y+=rnd.uniform(-r*0.25,r*0.25); v.co.z+=rnd.uniform(-r*0.18,r*0.18)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=False
    return o
def torus(name, loc, R, r, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=28, minor_segments=8, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o

# ============ TS1 RUST: jagged rocks, slanted canopy, chimney cladding ============
rock("TS1_RockBack",(-0.24,0.185,0.05),0.055,ROCK_RUST)
rock("TS1_RockBack2",(-0.13,0.20,0.035),0.038,ROCK_RUST)
rock("TS1_RockL",(-0.285,-0.05,0.03),0.034,ROCK_RUST)
rock("TS1_RockR",(0.285,0.16,0.028),0.030,ROCK_RUST)
rock("TS1_RockF",(0.05,-0.20,0.02),0.024,ROCK_RUST)
for px in (-0.14,0.14):
    for py in (-0.045,0.028):
        cyl(f"TS1_CanopyPost{px}{py}",(px,py,0.085),0.005,0.075,MDK)
box("TS1_Canopy",(0,-0.008,0.128),(0.34,0.10,0.008),ROCK_RUST,0.001,rot=(0.10,0.06,0))
for i,cx in enumerate([-0.10,0.0,0.10]):
    cone(f"TS1_CanopySpike{i}",(cx,-0.008,0.148),0.010,0.030,ROCK_RUST)
for i,zz in enumerate([0.19,0.225]):
    rock(f"TS1_ChimneyClad{i}",(0.24,0.14,zz),0.030,ROCK_RUST)
for i in range(3):
    cyl(f"TS1_PipeArc{i}",(-0.05+i*0.05,0.20,0.05),0.009,0.09,M["Copper"],rot=(math.radians(90),0,0))

# ============ TS2 ICE: crystal spires, ice canopy, icicles, dome ============
for i,(cx,cy,h) in enumerate([(-0.285,0.20,0.20),(-0.285,-0.20,0.15),(0.285,0.20,0.17),(0.285,-0.20,0.13)]):
    cone(f"TS2_Spire{i}",(cx,cy,0.012+h/2),0.020,h,ICE)
    cone(f"TS2_SpireTip{i}",(cx+0.02,cy-0.015,0.012+h*0.3),0.010,h*0.55,ICE)
box("TS2_Canopy",(-0.02,0.02,0.175),(0.44,0.30,0.006),ICE,0.001,rot=(0.05,-0.04,0))
for i in range(6):
    cone(f"TS2_Icicle{i}",(-0.12+i*0.045,-0.045,0.115),0.004,0.028,ICE,rot=(math.radians(180),0,0))
sph("TS2_SmelterDome",(0.20,0.11,0.15),0.085,ICE_DARK,sz=0.55)
cone("TS2_MinerSpire",(-0.19,0.12,0.20),0.014,0.09,ICE)

# ============ TS5 GOLD ROYAL: domes, pillars, arch, rings, steps ============
sph("TS5_SmelterDome",(0.20,0.11,0.148),0.088,DOME,sz=0.6)
torus("TS5_DomeRing",(0.20,0.11,0.15),0.088,0.004,GOLD)
sph("TS5_MinerDome",(-0.19,0.12,0.165),0.055,DOME,sz=0.6)
sph("TS5_MinerFinial",(-0.19,0.12,0.205),0.008,GOLD)
for i,(cx,cy) in enumerate([(-0.29,0.21),(-0.29,-0.21),(0.29,0.21),(0.29,-0.21)]):
    cyl(f"TS5_Pillar{i}",(cx,cy,0.075),0.009,0.13,DOME)
    sph(f"TS5_PillarBall{i}",(cx,cy,0.148),0.013,GOLD)
    box(f"TS5_PillarBase{i}",(cx,cy,0.016),(0.026,0.026,0.010),GOLD,0.001)
torus("TS5_Arch",(0,-0.01,0.055),0.075,0.006,GOLD,rot=(0,math.radians(90),0))
torus("TS5_ChimneyRing1",(0.24,0.14,0.21),0.030,0.0035,GOLD)
torus("TS5_ChimneyRing2",(0.24,0.14,0.245),0.026,0.003,GOLD)
box("TS5_Step1",(0,0,0.014),(0.635,0.475,0.005),DOME,0.001)
box("TS5_Step2",(0,0,0.017),(0.62,0.46,0.004),GOLD,0.001)

PACKS = {"TS1": [o for o in scene.objects if o.name.startswith("TS1_")],
         "TS2": [o for o in scene.objects if o.name.startswith("TS2_")],
         "TS5": [o for o in scene.objects if o.name.startswith("TS5_")]}
total=0
for o in scene.objects:
    if o.type=='MESH':
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        total+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
print(f"[SHAPES] pack sizes: {{k: len(v) for k,v in PACKS.items()}} total tris all packs={total}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v6_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v6_PC.fbx"))

# ---- theme colors (same palettes as color pass) + renders ----
def set_col(mat_name, color=None, emission=None):
    m = M.get(mat_name)
    if not m or not m.use_nodes: return
    b = m.node_tree.nodes.get("Principled BSDF")
    if color: b.inputs["Base Color"].default_value = (*color, 1)
    if emission: b.inputs["Emission Color"].default_value = (*emission, 1)
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
scene.world = bpy.data.worlds.new("W"); scene.world.use_nodes=True
WBG = scene.world.node_tree.nodes["Background"]
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); KEY=bpy.context.object; KEY.data.energy=380; KEY.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8; bpy.context.object.data.color=(0.6,0.8,1.0)
bpy.ops.object.camera_add(location=(0.60,-0.66,0.47)); cam=bpy.context.object; scene.camera=cam
import mathutils
d=mathutils.Vector((0,0,0.03))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.device='CPU'
scene.render.resolution_x=832; scene.render.resolution_y=624
THEMES = [("shape1",(0.55,0.12,0.05),(1.0,0.62,0.10),"TS1"),
          ("shape2",(0.35,0.65,0.80),(0.55,0.85,1.0),"TS2"),
          ("shape5",(0.90,0.65,0.15),(1.0,0.80,0.25),"TS5")]
for name, accent, glow, pack in THEMES:
    set_col("WarningOrange", color=accent); set_col("ScreenCyan", emission=glow)
    for pk, objs in PACKS.items():
        for o in objs: o.hide_render = (pk != pack)
    scene.render.filepath=os.path.join(BASE,f"factory_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
print("shape themes done")

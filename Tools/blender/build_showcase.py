import bpy, math, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v10_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
DK, GM = M["DarkMetal"], M["Gunmetal"]
def solid(name, color, rough=0.3, metallic=0.3, emission=None, es=1.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=es
    return m
SEG_ON = solid("ShowSegOn",(0.0,0.35,0.4),0.3,0.1,emission=(0.0,0.95,1.0),es=1.8)
SEG_OFF = solid("ShowSegOff",(0.02,0.05,0.06),0.4,0.2,emission=(0.0,0.10,0.12),es=0.4)
BOARD = solid("ShowBoard",(0.01,0.03,0.045),0.25,0.2,emission=(0.0,0.06,0.08),es=0.5)
PIP_ON = solid("ShowPipOn",(0.9,0.6,0.1),0.3,0.4,emission=(1.0,0.65,0.1),es=1.2)
PIP_OFF = solid("ShowPipOff",(0.08,0.06,0.03),0.5,0.3)
GEM_MATS = [solid(f"ShowGem{i}", c, 0.15, 0.3, emission=c, es=1.1) for i, c in enumerate([
    (0.45,0.28,0.12),(0.75,0.75,0.78),(0.95,0.75,0.15),(0.55,0.85,0.95),
    (0.35,0.65,1.0),(0.65,0.4,1.0),(1.0,0.45,0.2),(1.0,0.9,0.4)])]
def box(name, loc, scale, material, bevel=0.0012, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=2
    if material: o.data.materials.append(material)
    return o
def cyl(name, loc, r, depth, material, rot=(0,0,0), verts=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
# panel at front-left corner, facing front (-Y), tilted back slightly
PX, PY = -0.235, -0.185
TILT = 0.18
import mathutils
def place(dx, dy, dz):
    v = mathutils.Matrix.Rotation(-TILT, 4, 'X') @ mathutils.Vector((dx, dy, dz))
    return (PX + v.x, PY + v.y, 0.055 + v.z)
ROT = (-TILT, 0, 0)
# posts + board
for sx in (-1, 1):
    cyl(f"SC_Post{sx}", (PX + sx*0.042, PY, 0.032), 0.0028, 0.045, DK)
box("SC_Board", place(0, 0, 0.012), (0.096, 0.004, 0.052), BOARD, 0.0015, rot=ROT)
box("SC_FrameT", place(0, 0, 0.0395), (0.100, 0.005, 0.0035), GM, 0.001, rot=ROT)
box("SC_FrameB", place(0, 0, -0.0155), (0.100, 0.005, 0.0035), GM, 0.001, rot=ROT)
for sx in (-1, 1):
    box(f"SC_FrameS{sx}", place(sx*0.049, 0, 0.012), (0.0035, 0.005, 0.052), GM, 0.001, rot=ROT)
# 10 progress segments (preview: 7 on, 3 off)
for i in range(10):
    mat = SEG_ON if i < 7 else SEG_OFF
    box(f"SC_Seg{i}", place(-0.0405 + i*0.009, -0.0035, 0.020), (0.0068, 0.0018, 0.020), mat, 0.0006, rot=ROT)
# prestige pips row (preview: 3 on)
for i in range(10):
    mat = PIP_ON if i < 3 else PIP_OFF
    cyl(f"SC_Pip{i}", place(-0.0405 + i*0.009, -0.0035, 0.002), 0.0026, 0.0018, mat, rot=(math.radians(90)-TILT,0,0), verts=10)
# rank gems on top (8 variants stacked at same spot; preview shows tier-5 purple)
for i, gm in enumerate(GEM_MATS):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.006, location=place(0, 0, 0.048))
    o=bpy.context.object; o.name=f"SC_Gem{i}"; o.data.materials.append(gm)
    if i != 5: o.hide_render = True
cyl("SC_GemBase", place(0, 0, 0.0415), 0.004, 0.003, DK, rot=ROT, verts=10)
new=[o for o in scene.objects if o.name.startswith("SC_")]
print(f"[SHOWCASE] objects: {len(new)}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v11_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v11_PC.fbx"))
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
    if o.name.startswith(('TS1_','TS2_','TS5_','TSF_','PP1_','PP2_','PP3_')): o.hide_render=True
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.018,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.5
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
bpy.ops.object.camera_add(location=(-0.05,-0.48,0.20)); cam=bpy.context.object; scene.camera=cam
d=mathutils.Vector((PX,PY,0.06))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=832; scene.render.resolution_y=624
scene.render.filepath=os.path.join(BASE,"showcase_closeup.png")
bpy.ops.render.render(write_still=True)
print("showcase render done")

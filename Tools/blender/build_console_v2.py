import bpy, math, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v9_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
DK, GM = M["DarkMetal"], M["Gunmetal"]
def solid(name, color, rough=0.35, metallic=0.4, emission=None, es=1.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=es
    return m
DECK = solid("ConsoleDeck",(0.16,0.17,0.19),0.4,0.7)
BTN_RED = solid("BtnRed",(0.75,0.08,0.05),0.3,0.2)
BTN_GRN = solid("BtnGreen",(0.10,0.65,0.25),0.3,0.2,emission=(0.05,0.5,0.15),es=0.7)
BTN_YEL = solid("BtnYellow",(0.90,0.70,0.10),0.3,0.2)
BTN_CYN = solid("BtnCyan",(0.05,0.6,0.75),0.3,0.2,emission=(0.0,0.7,0.9),es=1.0)
BTN_BLK = solid("BtnBlack",(0.05,0.05,0.06),0.35,0.3)
TILT = 0.42  # deck slant: far side higher, surface faces the operator
CX, CY, CZ = 0.21, -0.222, 0.052  # deck center, in front of GenPanel
def box(name, loc, scale, material, bevel=0.0015, rot=(0,0,0)):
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
def sph(name, loc, r, material, scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=r, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(scale=True)
    if material: o.data.materials.append(material)
    return o
import mathutils
def on_deck(dx, dy, dz):
    """local deck coords -> world. deck local: x right, y along slope (up-slope = -y world tilt), z out of surface"""
    v = mathutils.Vector((dx, dy, dz))
    m = mathutils.Matrix.Rotation(TILT, 4, 'X')
    w = m @ v
    return (CX + w.x, CY + w.y, CZ + w.z)
def deck_rot():
    return (TILT, 0, 0)
# deck slab + side cheeks + front lip
box("CS_Deck", (CX,CY,CZ), (0.082,0.034,0.010), DECK, 0.002, rot=deck_rot())
for sx in (-1,1):
    p = on_deck(sx*0.043, 0, -0.004)
    box(f"CS_Cheek{sx}", p, (0.004,0.036,0.016), DK, 0.001, rot=deck_rot())
p = on_deck(0, -0.018, 0.002)
box("CS_Lip", p, (0.082,0.004,0.008), DK, 0.001, rot=deck_rot())
# push buttons: 2 rows x 3
btn_mats = [BTN_GRN, BTN_RED, BTN_YEL, BTN_CYN, BTN_BLK, M["WarningOrange"]]
n=0
for row, dy in enumerate([0.006, -0.007]):
    for col, dx in enumerate([-0.026, -0.013, 0.0]):
        p = on_deck(dx, dy, 0.006)
        cyl(f"CS_BtnBase{n}", p, 0.0042, 0.003, DK, rot=deck_rot(), verts=12)
        p2 = on_deck(dx, dy, 0.009)
        cyl(f"CS_Btn{n}", p2, 0.0034, 0.0035, btn_mats[n], rot=deck_rot(), verts=12)
        n+=1
# rotary knob + pointer
p = on_deck(0.016, 0.006, 0.007)
cyl("CS_Knob", p, 0.0062, 0.006, BTN_BLK, rot=deck_rot(), verts=18)
p2 = on_deck(0.016, 0.006, 0.0105)
box("CS_KnobPtr", p2, (0.0018,0.005,0.0015), BTN_YEL, 0.0005, rot=deck_rot())
# tick marks around knob
for j in range(5):
    a = -0.9 + j*0.45
    p = on_deck(0.016+math.sin(a)*0.0095, 0.006+math.cos(a)*0.0095, 0.0052)
    box(f"CS_Tick{j}", p, (0.0012,0.003,0.001), GM, 0.0002, rot=(TILT,0,-a))
# toggle switches x2
for j, dx in enumerate([0.028, 0.037]):
    p = on_deck(dx, -0.007, 0.006)
    box(f"CS_TogBase{j}", p, (0.005,0.007,0.0025), DK, 0.0008, rot=deck_rot())
    p2 = on_deck(dx, -0.007, 0.010)
    cyl(f"CS_Tog{j}", p2, 0.0012, 0.007, GM, rot=(TILT+ (0.5 if j==0 else -0.35),0,0), verts=8)
    p3 = on_deck(dx, -0.007 + (0.003 if j==0 else -0.0022), 0.0135)
    sph(f"CS_TogTip{j}", p3, 0.0018, BTN_RED if j==0 else BTN_BLK)
# emergency stop (mushroom) on right cheek area
p = on_deck(0.036, 0.008, 0.006)
cyl("CS_EStopBase", p, 0.0055, 0.003, BTN_YEL, rot=deck_rot(), verts=14)
p2 = on_deck(0.036, 0.008, 0.0095)
cyl("CS_EStop", p2, 0.0048, 0.004, BTN_RED, rot=deck_rot(), verts=14)
p3 = on_deck(0.036, 0.008, 0.012)
sph("CS_EStopCap", p3, 0.0048, BTN_RED, scale=(1,1,0.45))
# indicator light row on deck top edge
for j in range(4):
    p = on_deck(-0.027+j*0.008, 0.0135, 0.0058)
    cyl(f"CS_LampBase{j}", p, 0.0026, 0.002, DK, rot=deck_rot(), verts=10)
    p2 = on_deck(-0.027+j*0.008, 0.0135, 0.0078)
    sph(f"CS_Lamp{j}", p2, 0.0019, [BTN_GRN, BTN_CYN, BTN_YEL, BTN_RED][j], scale=(1,1,0.8))
# sun hood over GenPanel + bottom ledge (panel front plane y ~ -0.2135, x 0.179..0.241, z 0.05..0.10)
box("CS_Hood", (0.21, -0.220, 0.104), (0.070, 0.016, 0.004), DK, 0.001, rot=(0.5,0,0))
box("CS_Ledge", (0.21, -0.2155, 0.0475), (0.070, 0.006, 0.004), DK, 0.001)
for sx in (-1,1):
    box(f"CS_PanelSide{sx}", (0.21+sx*0.0345, -0.2145, 0.075), (0.003, 0.004, 0.056), DK, 0.0008)
# cable from deck down/back to generator
cyl("CS_Cable", (0.175, -0.208, 0.028), 0.0028, 0.045, BTN_BLK, rot=(0.9,0,0.5), verts=8)
new=[o for o in scene.objects if o.name.startswith("CS_")]
print(f"[CONSOLE] parts added: {len(new)}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v10_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v10_PC.fbx"))
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
    if o.name.startswith(('TS1_','TS2_','TS5_','TSF_','PP1_','PP2_','PP3_')): o.hide_render=True
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.018,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.5
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8; bpy.context.object.data.color=(0.6,0.8,1.0)
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
bpy.ops.object.camera_add(location=(0.30,-0.42,0.16)); cam=bpy.context.object; scene.camera=cam
d=mathutils.Vector((0.20,-0.20,0.06))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=832; scene.render.resolution_y=624
scene.render.filepath=os.path.join(BASE,"console_closeup.png")
bpy.ops.render.render(write_still=True)
print("console render done")

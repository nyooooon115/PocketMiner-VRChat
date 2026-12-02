import bpy, sys, math, os
argv = sys.argv[sys.argv.index("--")+1:]
MODE, OUT = argv[0], argv[1]
LOW = (MODE=="Quest")
SEG = 12 if LOW else 20
BSEG = 3 if LOW else 5  # bevel segments for the soft parts
MAT_DIR = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Materials")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, color, metallic=0.8, rough=0.4, emission=None, tex=None, bump=0.0):
    m = bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Metallic"].default_value=metallic; b.inputs["Roughness"].default_value=rough
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=2.0
    if tex:
        tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); ti=nt.nodes.new("ShaderNodeTexImage")
        ti.image=bpy.data.images.load(os.path.join(MAT_DIR,tex))
        nt.links.new(tc.outputs["UV"],mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"],ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"],b.inputs["Base Color"]); nt.links.new(ti.outputs["Color"],b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value=1.2
    if bump>0:
        nz=nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=9.0
        bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump
        nt.links.new(nz.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m

MBODY = mat("Body",(0.045,0.045,0.05),0.85,0.42,bump=0.06)
MDK   = mat("DarkMetal",(0.02,0.02,0.025),0.7,0.5)
MACC  = mat("AccentOrange",(0.85,0.20,0.01),0.25,0.45)
MRUB  = mat("GripRubber",(0.015,0.015,0.015),0.0,0.9,bump=0.05)
MPAD  = mat("GripPad",(0.02,0.02,0.02),0.0,0.95,bump=0.02)
MSCR  = mat("ScreenUI",(1,1,1),0.1,0.25,tex="tablet_ui_main.png")
for _n in MSCR.node_tree.nodes:
    if _n.type=='MAPPING': _n.inputs["Scale"].default_value=(1,1,1)
MGLASS= mat("CameraGlass",(0.01,0.02,0.03),0.2,0.08)
MLEDG = mat("LedGreen",(0.0,0.1,0.0),0.0,0.4,emission=(0.1,1.0,0.3))
MLEDO = mat("LedOrange",(0.1,0.03,0.0),0.0,0.4,emission=(1.0,0.45,0.05))
MCOP  = mat("Copper",(0.55,0.25,0.10),0.95,0.3)

def box(name, loc, scale, material, bevel=0.002, rot=(0,0,0), smooth=False, bseg=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=bseg if bseg else (2 if LOW else 3)
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
    if material: o.data.materials.append(material)
    return o
def cyl(name, loc, r, depth, material, rot=(0,0,0), verts=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts or SEG, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o

# Body: 0.24 x 0.16 x 0.014, front faces -Y. v3: much rounder shell (big bevel + smooth)
box("Body",(0,0,0),(0.24,0.014,0.16),MBODY,0.0065,smooth=True,bseg=BSEG)
box("Bezel",(0,-0.0075,0),(0.222,0.0015,0.142),MDK,0.001)
bpy.ops.mesh.primitive_plane_add(location=(0,-0.0086,0), rotation=(math.radians(90),0,0))
_scr=bpy.context.object; _scr.name="Screen"; _scr.scale=(0.104,0.064,1); bpy.ops.object.transform_apply(scale=True); _scr.data.materials.append(MSCR)
# Corner bumpers: softer rubber cushions hugging the corners
for sx in (-1,1):
    for sz in (-1,1):
        box(f"Bumper{sx}{sz}",(sx*0.112,0,sz*0.072),(0.019,0.019,0.019),MRUB,0.006,smooth=True,bseg=BSEG)
# Corner screws (front)
for sx in (-1,1):
    for sz in (-1,1):
        cyl(f"Screw{sx}{sz}",(sx*0.104,-0.0082,sz*0.064),0.0028,0.0015,MCOP,rot=(math.radians(90),0,0),verts=6 if LOW else 12)
# Top edge: power button + volume + LED (rounder buttons)
box("PowerBtn",( -0.07,0,0.0825),(0.028,0.012,0.003),MACC,0.0015)
box("VolBtn",(0.0,0,0.0825),(0.036,0.012,0.003),MDK,0.0015)
cyl("LedPower",(0.085,-0.002,0.0825),0.0028,0.003,MLEDG,rot=(0,0,0),verts=10)
cyl("LedCharge",(0.098,-0.002,0.0825),0.0028,0.003,MLEDO,rot=(0,0,0),verts=10)
# Right side: buttons column + speaker grille (pill-shaped buttons)
for i in range(4):
    box(f"SideBtn{i}",(0.1215,0,0.045-i*0.028),(0.003,0.010,0.018),MACC if i==0 else MDK,0.0015)
for i in range(3 if LOW else 6):
    cyl(f"Speaker{i}",(0.1215,-0.004,-0.045-i*0.007),0.0018,0.002,MDK,rot=(0,0,math.radians(90)),verts=8)
# Bottom: charging port + contacts
box("UsbPort",(0.03,0,-0.081),(0.016,0.008,0.003),MDK,0.001)
for i in range(3):
    cyl(f"DockPin{i}",(-0.03+i*0.008,0,-0.081),0.0016,0.003,MCOP,verts=8)
# Left side: strap lug
bpy.ops.mesh.primitive_torus_add(major_radius=0.008, minor_radius=0.0022, major_segments=SEG, minor_segments=6, location=(-0.122,0,0.05), rotation=(0,math.radians(90),0))
lug=bpy.context.object; lug.name="StrapLug"; lug.data.materials.append(MDK)
# Front camera + sensor (top bezel)
cyl("FrontCam",(0.06,-0.0082,0.066),0.0032,0.0015,MGLASS,rot=(math.radians(90),0,0))
cyl("FrontSensor",(0.045,-0.0082,0.066),0.0018,0.0015,MDK,rot=(math.radians(90),0,0),verts=8)
# Back: gently domed shell (palm swell) instead of the flat panel
box("BackShell",(0,0.0085,0),(0.20,0.005,0.13),MDK,0.0025,smooth=True,bseg=BSEG)
# Finger grip pads (rubber, rounded) on both back edges + soft grooves
for sx in (-1,1):
    box(f"GripPad{sx}",(sx*0.082,0.0105,-0.006),(0.055,0.005,0.115),MPAD,0.0025,smooth=True,bseg=BSEG)
    for gi in range(3 if LOW else 4):
        box(f"GripGroove{sx}_{gi}",(sx*0.082,0.0132,-0.042+gi*0.024),(0.042,0.0016,0.009),MPAD,0.0008)
# Finger hook bar along the back bottom edge (cylinder axis laid along X)
cyl("GripBar",(0,0.0075,-0.0715),0.0055,0.15,MPAD,rot=(0,math.radians(90),0),verts=SEG)
box("LogoPlate",(0,0.0113,0.048),(0.07,0.001,0.02),MACC,0.0005)
cyl("RearCam",(0.085,0.0113,0.058),0.006,0.002,MGLASS)
cyl("RearCamRing",(0.085,0.0111,0.058),0.0075,0.0015,MCOP)
box("KickstandSlot",(0,0.0113,-0.048),(0.09,0.0015,0.014),MRUB,0.001)
for sx in (-1,1):
    for sz in (-1,1):
        cyl(f"BackScrew{sx}{sz}",(sx*0.068,0.0114,sz*0.043),0.0022,0.0012,MCOP,verts=6 if LOW else 12)

total=0
for o in scene.objects:
    if o.type=='MESH':
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        total+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
print(f"[{MODE}] objects={len(scene.objects)} tris={total} materials={len(bpy.data.materials)}")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,f"tablet_v3_{MODE}.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,f"tablet_v3_{MODE}.fbx"))

# Render setup: world + lights
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.02,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.35
bpy.ops.object.light_add(type='AREA', location=(0.3,-0.35,0.4)); bpy.context.object.data.energy=170; bpy.context.object.scale=(0.5,0.5,0.5)
bpy.ops.object.light_add(type='AREA', location=(-0.25,0.35,0.3)); bpy.context.object.data.energy=120; bpy.context.object.scale=(0.5,0.5,0.5)
bpy.ops.object.light_add(type='POINT', location=(0,0,0.35)); bpy.context.object.data.energy=3; bpy.context.object.data.color=(0.6,0.8,1.0)
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
scene.render.resolution_x=960; scene.render.resolution_y=720
import mathutils
def shot(camloc, target, path):
    for o in list(scene.objects):
        if o.type=='CAMERA': bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.camera_add(location=camloc); cam=bpy.context.object; scene.camera=cam
    d=mathutils.Vector(target)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=path; bpy.ops.render.render(write_still=True)
shot((0.20,-0.30,0.13),(0,0,0), os.path.join(OUT,f"tablet_v3_{MODE}.png"))
shot((0.22,0.30,0.15),(0,0,0), os.path.join(OUT,f"tablet_v3_{MODE}_back.png"))
print("saved", OUT)

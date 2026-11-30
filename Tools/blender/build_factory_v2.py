import bpy, sys, math, os
argv = sys.argv[sys.argv.index("--")+1:]
MODE, OUT = argv[0], argv[1]
LOW = (MODE=="Quest")
SEG = 12 if LOW else 20
TEX = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Materials/factory")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def load_img(name):
    p = os.path.join(TEX, name)
    return bpy.data.images.load(p) if os.path.exists(p) else None

def mat(name, color, metallic=0.8, rough=0.4, emission=None, tex=None, bump_noise=False):
    m = bpy.data.materials.new(name); m.use_nodes=True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Metallic"].default_value=metallic; b.inputs["Roughness"].default_value=rough
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=2.5
    if tex:
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = load_img(tex); nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
    if bump_noise:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=7.0; nz.inputs["Detail"].default_value=6.0
        bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value=0.08
        nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
    return m

MB  = mat("Gunmetal",(0.045,0.045,0.05),0.85,0.42,bump_noise=True)
MDK = mat("DarkMetal",(0.03,0.03,0.035),0.7,0.5,bump_noise=True)
MA  = mat("WarningOrange",(0.85,0.20,0.01),0.25,0.45)
MCOP= mat("Copper",(0.55,0.25,0.10),0.95,0.30)
MBR = mat("Brass",(0.55,0.42,0.15),0.95,0.32)
MS  = mat("ScreenCyan",(0.0,0.06,0.07),0.1,0.2,emission=(0.0,0.9,1.0))
MGLOW=mat("FurnaceGlow",(0.2,0.02,0.0),0.0,0.6,emission=(1.0,0.30,0.02))
MCRY= mat("CrystalOre",(0.05,0.25,0.28),0.1,0.15,emission=(0.0,0.55,0.65))
MROCK=mat("RockOre",(0.16,0.13,0.10),0.05,0.9,bump_noise=True)
MFLOOR=mat("FloorTex",(1,1,1),0.55,0.55,tex="floor.png")
MHAZ= mat("HazardTex",(1,1,1),0.2,0.55,tex="hazard.png")
MPAN= mat("PanelTex",(1,1,1),0.4,0.45,tex="panel.png")
MSIGN=mat("SignTex",(1,1,1),0.2,0.6,tex="sign_danger.png")
MCRATE=mat("CrateTex",(1,1,1),0.3,0.7,tex="crate.png")
MRUB= mat("RubberBelt",(0.02,0.02,0.02),0.0,0.92,bump_noise=True)

def box(name, loc, scale, material, bevel=0.002, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=2 if LOW else 3
    if material: o.data.materials.append(material)
    return o
def cyl(name, loc, r, depth, material, rot=(0,0,0), verts=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts or SEG, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def sph(name, loc, r, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=SEG, ring_count=max(6,SEG//2), radius=r, location=loc)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def cone(name, loc, r1, r2, depth, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=SEG, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def pipe(name, p1, p2, r, material):
    import mathutils
    a, b = mathutils.Vector(p1), mathutils.Vector(p2)
    mid = (a+b)/2; d = b-a
    o = cyl(name, tuple(mid), r, d.length, material)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z','Y')
    sph(name+"_elbow", tuple(b), r*1.02, material)
    return o
def valve(name, loc, r=0.016):
    cyl(name+"_stem", loc, 0.004, 0.02, MBR)
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0035, major_segments=SEG, minor_segments=8, location=(loc[0],loc[1],loc[2]+0.014), rotation=(0,0,0))
    o=bpy.context.object; o.name=name+"_wheel"; o.data.materials.append(mat("ValveRed",(0.6,0.05,0.03),0.3,0.5) if not LOW else MBR)
    for i in range(3):
        a=math.radians(i*60)
        box(name+f"_spoke{i}", (loc[0],loc[1],loc[2]+0.014), (r*2*math.cos(a)*0+0.003, 0.003, 0.003), MBR, 0)
        # spokes simplified: small boxes rotated in plane
        bpy.context.object.rotation_euler=(0,0,a)
def bolts(name, cx, cy, z, w, h, material=MDK):
    n = 2 if LOW else 4
    for i in range(n):
        for j in range(n):
            cyl(f"{name}_{i}{j}", (cx-w/2 + w*i/max(n-1,1), cy-h/2 + h*j/max(n-1,1), z), 0.0022, 0.003, material, rot=(math.radians(90),0,0))

# ===== Base platform (0.62 x 0.46) =====
box("Floor",(0,0,0.006),(0.62,0.46,0.012),MFLOOR,0.004)
for sx in (-1,1):
    box(f"HazardEdge{sx}",(sx*0.295,0,0.013),(0.03,0.46,0.014),MHAZ,0.001)
for sy in (-1,1):
    box(f"HazardEdgeF{sy}",(0,sy*0.215,0.013),(0.56,0.03,0.014),MHAZ,0.001)
box("FloorPanelLine",(0,0,0.0125),(0.62,0.006,0.002),MDK,0)

# ===== Miner rig (back-left) =====
MX,MY=-0.19,0.12
box("MinerPlatform",(MX,MY,0.03),(0.17,0.13,0.035),MB)
for dx in (-0.07,0.07):
    for dy in (-0.05,0.05):
        box("MinerLeg",(MX+dx,MY+dy,0.012),(0.012,0.012,0.024),MDK,0.001)
box("MinerTowerL",(MX-0.035,MY,0.10),(0.014,0.014,0.11),MB,0.001)
box("MinerTowerR",(MX+0.035,MY,0.10),(0.014,0.014,0.11),MB,0.001)
box("MinerCross1",(MX,MY,0.085),(0.085,0.006,0.008),MA,0.001,rot=(0,0,0.6))
box("MinerCross2",(MX,MY,0.085),(0.085,0.006,0.008),MA,0.001,rot=(0,0,-0.6))
box("MinerTop",(MX,MY,0.16),(0.10,0.05,0.018),MB)
cyl("DrillPipe",(MX,MY,0.055),0.008,0.10,MCOP)
cone("Drill",(MX,MY,0.012),0.013,0.001,0.028,MDK,rot=(math.radians(180),0,0))
cyl("GroundHole",(MX,MY,0.013),0.02,0.003,MDK)
box("MinerMotor",(MX+0.055,MY+0.02,0.075),(0.045,0.05,0.05),MDK)
for i in range(3 if LOW else 5):
    box(f"MinerVent{i}",(MX+0.079,MY+0.02,0.06+i*0.009),(0.002,0.036,0.004),MB,0)
box("MinerPanel",(MX-0.055,MY-0.045,0.055),(0.05,0.032,0.045),MPAN,0.001,rot=(0.5,0,0))
sph("MinerBeacon",(MX,MY+0.0,0.178),0.008,MGLOW)
sign = box("MinerSign",(MX,MY-0.068,0.07),(0.05,0.002,0.038),MSIGN,0); 

# ===== Conveyor (center, along X at y=-0.01) =====
box("Belt",(0,-0.01,0.045),(0.34,0.055,0.014),MRUB,0.002)
box("BeltFrameL",(0,-0.045,0.032),(0.34,0.008,0.03),MB,0.001)
box("BeltFrameR",(0,0.025,0.032),(0.34,0.008,0.03),MB,0.001)
nroll = 6 if LOW else 11
for i in range(nroll):
    x=-0.155+i*(0.31/max(nroll-1,1))
    cyl(f"Roller{i}",(x,-0.01,0.038),0.011,0.05,MA,rot=(math.radians(90),0,0))
for lx in (-0.15,-0.05,0.05,0.15):
    box("BeltLeg",(lx,-0.01,0.012),(0.01,0.07,0.024),MDK,0.001)
box("DriveMotor",(0.185,-0.01,0.035),(0.045,0.05,0.045),MDK)
cyl("DriveGear",(0.16,-0.042,0.038),0.02,0.008,MBR,rot=(math.radians(90),0,0))
for i in range(4 if LOW else 7):
    x=-0.13+i*0.042
    if i%2==0: sph(f"OreC{i}",(x,-0.01,0.058),0.011,MCRY)
    else: cone(f"OreR{i}",(x,-0.01,0.056),0.012,0.008,0.016,MROCK)
box("OrePile",(-0.225,-0.01,0.02),(0.05,0.06,0.03),MROCK,0.006)
sph("OrePileTop",(-0.225,-0.01,0.042),0.016,MCRY)

# ===== Smelter (right) =====
SX,SY=0.20,0.11
box("SmelterBody",(SX,SY,0.075),(0.15,0.13,0.13),MB)
box("SmelterRoof",(SX,SY,0.148),(0.16,0.14,0.016),MDK)
cyl("Chimney",(SX+0.04,SY+0.03,0.20),0.020,0.10,MDK)
for i,zz in enumerate([0.165,0.20,0.235]):
    cyl(f"ChimneyBand{i}",(SX+0.04,SY+0.03,zz),0.022,0.008,MA)
cyl("ChimneyCap",(SX+0.04,SY+0.03,0.255),0.026,0.01,MB)
box("FurnaceDoor",(SX,SY-0.067,0.07),(0.07,0.006,0.06),MGLOW,0.002)
box("FurnaceDoorFrame",(SX,SY-0.066,0.07),(0.084,0.004,0.074),MDK,0.001)
box("SmelterPanel",(SX-0.055,SY-0.067,0.115),(0.045,0.005,0.035),MPAN,0.001)
valve("SmelterValve",(SX+0.055,SY-0.06,0.10))
pipe("FeedPipe",(SX-0.075,SY+0.02,0.10),(SX-0.10,SY+0.02,0.10),0.009,MCOP)
# Side tank
cyl("Tank",(SX-0.115,SY+0.02,0.075),0.032,0.11,MA)
_tt=sph("TankTop",(SX-0.115,SY+0.02,0.130),0.032,MA); _tt.scale=(1,1,0.55); bpy.context.view_layer.objects.active=_tt; bpy.ops.object.transform_apply(scale=True)
for i,zz in enumerate([0.045,0.105]):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.033, minor_radius=0.003, major_segments=SEG, minor_segments=6, location=(SX-0.115,SY+0.02,zz), rotation=(0,0,0))
    bpy.context.object.name=f"TankBand{i}"; bpy.context.object.data.materials.append(MDK)
box("SmelterSign",(SX+0.03,SY-0.067,0.125),(0.05,0.002,0.038),MSIGN,0)
bolts("SmelterBolts",SX,SY-0.066,0.135,0.13,0.0)

# ===== Generator (front-right) =====
GX,GY=0.19,-0.13
box("GenBase",(GX,GY,0.025),(0.15,0.11,0.03),MDK)
box("GenBlock",(GX,GY,0.065),(0.12,0.08,0.05),MB)
box("GenHead",(GX,GY,0.10),(0.09,0.06,0.02),MDK)
for i in range(3 if LOW else 4):
    cyl(f"GenCoil{i}",(GX-0.035+i*0.024,GY,0.115),0.008,0.014,MCOP)
cyl("GenExhaust",(GX+0.05,GY+0.03,0.115),0.008,0.05,MDK)
cyl("GenFanHousing",(GX-0.062,GY,0.065),0.030,0.012,MDK,rot=(0,math.radians(90),0))
NB = 4 if LOW else 6
for i in range(NB):
    a=math.radians(i*(360//NB))
    b=box(f"GenFanBlade{i}",(GX-0.070, GY+0.011*math.cos(a), 0.065+0.011*math.sin(a)),(0.002,0.024,0.009),MA,0)
    b.rotation_euler=(a,0,0)
cyl("GenFanHub",(GX-0.070,GY,0.065),0.007,0.006,MBR,rot=(0,math.radians(90),0))
box("GenPanel",(GX+0.02,GY-0.056,0.075),(0.07,0.032,0.05),MPAN,0.001,rot=(0.5,0,0))
pipe("GenCable1",(GX-0.04,GY-0.05,0.02),(GX-0.10,GY-0.09,0.012),0.005,MRUB)
pipe("GenCable2",(GX-0.10,GY-0.09,0.012),(GX-0.16,GY-0.05,0.012),0.005,MRUB)
box("JunctionBox",(GX-0.16,GY-0.05,0.025),(0.035,0.03,0.03),MA,0.001)
sph("GenLight",(GX+0.02,GY-0.058,0.105),0.006,MS)

# ===== Extras: drone, crates, barrels, pipes along back, work light =====
DX,DY,DZ=-0.02,0.13,0.21
box("DroneBody",(DX,DY,DZ),(0.05,0.05,0.018),MDK)
box("DroneEye",(DX,DY-0.026,DZ),(0.02,0.003,0.01),MS,0.001)
for sx in (-1,1):
    for sy in (-1,1):
        arm=box(f"DroneArm{sx}{sy}",(DX+sx*0.024,DY+sy*0.024,DZ),(0.036,0.008,0.006),MB,0.001)
        arm.rotation_euler=(0,0,math.radians(45 if sx*sy>0 else -45))
        cyl(f"DroneMotor{sx}{sy}",(DX+sx*0.042,DY+sy*0.042,DZ),0.006,0.012,MDK)
        cyl(f"DroneRotor{sx}{sy}",(DX+sx*0.042,DY+sy*0.042,DZ+0.009),0.021,0.0015,MA,verts=16 if LOW else 24)
sph("DroneLight",(DX,DY,DZ-0.014),0.005,MGLOW)
for i,(cx,cy) in enumerate([(-0.24,-0.15),(-0.24,-0.085),(-0.175,-0.15)]):
    box(f"Crate{i}",(cx,cy,0.032),(0.055,0.055,0.05),MCRATE,0.002)
for i,(bx,by) in enumerate([(0.02,-0.155),(0.075,-0.155),(-0.03,-0.16)]):
    cyl(f"Barrel{i}",(bx,by,0.035),0.020,0.055,MA if i!=1 else MB)
    cyl(f"BarrelRim{i}",(bx,by,0.055),0.021,0.006,MDK)
pipe("BackPipe1",(-0.10,0.185,0.09),(0.10,0.185,0.09),0.008,MCOP)
pipe("BackPipe2",(0.10,0.185,0.09),(0.16,0.16,0.09),0.008,MCOP)
valve("BackValve",(0.0,0.185,0.09))
cyl("WorkLightPole",(-0.27,0.17,0.07),0.005,0.13,MDK)
box("WorkLight",(-0.27,0.17,0.145),(0.035,0.02,0.015),MS,0.001)
# Railing posts front-left corner
for i in range(3 if LOW else 5):
    cyl(f"RailPost{i}",(-0.28+i*0.03,-0.20,0.035),0.003,0.05,MA)
box("RailBar",(-0.28+(2 if LOW else 4)*0.015,-0.20,0.062),(0.135 if not LOW else 0.075,0.005,0.005),MA,0.001)

total=0
for o in scene.objects:
    if o.type=='MESH':
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        total+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
print(f"[{MODE}] objects={len(scene.objects)} tris={total} materials={len(bpy.data.materials)}")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,f"factory_v2_{MODE}.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,f"factory_v2_{MODE}.fbx"))
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
scene.render.resolution_x=960; scene.render.resolution_y=720
scene.render.filepath=os.path.join(OUT,f"factory_v2_{MODE}.png")
scene.world = bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.02,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.35
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=380; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8; bpy.context.object.data.color=(0.6,0.8,1.0)
bpy.ops.object.camera_add(location=(0.60,-0.66,0.47)); cam=bpy.context.object; scene.camera=cam
import mathutils
d=mathutils.Vector((0,0,0.03))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
bpy.ops.render.render(write_still=True)
print("saved", OUT)

import bpy, sys, math, os
argv = sys.argv[sys.argv.index("--")+1:]
MODE, OUT = argv[0], argv[1]
LOW = (MODE=="Quest")
SEG = 8 if LOW else 20
BEV = 1 if LOW else 2
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, color, metallic=0.8, rough=0.4, emission=None):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Metallic"].default_value=metallic; b.inputs["Roughness"].default_value=rough
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=2.0
    return m
if LOW:
    MB=mat("QuestSingle",(0.08,0.08,0.09),0.4,0.6); MA=MS=MB
else:
    MB=mat("Gunmetal",(0.05,0.05,0.06),0.85,0.35); MA=mat("WarningOrange",(1.0,0.35,0.0),0.3,0.45); MS=mat("ScreenCyan",(0.0,0.05,0.06),0.1,0.2,emission=(0.0,0.9,1.0))

def box(name, loc, scale, material, bevel=0.003):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=BEV
    o.data.materials.append(material); return o
def cyl(name, loc, r, depth, material, rot=(0,0,0), verts=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts or SEG, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o
def cone(name, loc, r1, r2, depth, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=SEG, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o

# Miniature factory base platform 400 x 300 mm diorama
box("Base",(0,0,0.005),(0.40,0.30,0.01),MB,0.004)
box("BaseTrimF",(0,-0.146,0.012),(0.40,0.008,0.014),MA,0.002)
box("BaseTrimB",(0,0.146,0.012),(0.40,0.008,0.014),MA,0.002)

# Miner (drill rig) at (-0.12, 0.07)
box("MinerBase",(-0.12,0.07,0.03),(0.09,0.07,0.04),MB)
box("MinerTower",(-0.12,0.07,0.085),(0.02,0.02,0.07),MB,0.002)
cone("Drill",(-0.12,0.07,0.028),0.012,0.001,0.035,MA,rot=(math.radians(180),0,0))
cyl("MinerLight",(-0.12,0.045,0.055),0.006,0.004,MS,rot=(math.radians(90),0,0))

# Smelter at (0.11, 0.07): furnace + chimney + glowing window
box("Smelter",(0.11,0.07,0.045),(0.10,0.08,0.07),MB)
cyl("Chimney",(0.14,0.09,0.115),0.014,0.07,MB)
cyl("ChimneyRim",(0.14,0.09,0.152),0.017,0.008,MA)
box("SmelterWindow",(0.11,0.028,0.045),(0.05,0.004,0.03),MA,0.001)

# Conveyor from miner to smelter (y=-0.02): belt + rollers + ore chunks
box("Belt",(0,-0.02,0.028),(0.30,0.045,0.012),MB,0.002)
for i in range(5 if LOW else 9):
    x=-0.13+i*(0.26/(4 if LOW else 8))
    cyl(f"Roller{i}",(x,-0.02,0.020),0.008,0.05,MA,rot=(math.radians(90),0,0))
for i in range(3 if LOW else 5):
    x=-0.10+i*0.05
    box(f"Ore{i}",(x,-0.02,0.042),(0.016,0.016,0.014),MS,0.002)

# Generator at (0.11,-0.10): box + fan + coils
box("Generator",(0.11,-0.10,0.035),(0.10,0.07,0.05),MB)
cyl("Fan",(0.075,-0.10,0.035),0.020,0.006,MS,rot=(0,math.radians(90),0))
for i in range(3):
    cyl(f"Coil{i}",(0.10+i*0.02,-0.10,0.068),0.007,0.016,MA)
# Power pole light
cyl("Pole",(-0.16,-0.11,0.05),0.004,0.09,MB)
box("PoleLight",(-0.16,-0.11,0.098),(0.02,0.02,0.008),MS,0.002)

total=0
for o in scene.objects:
    if o.type=='MESH':
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        total+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
print(f"[{MODE}] objects={len(scene.objects)} tris={total} materials={len(bpy.data.materials)}")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,f"factory_{MODE}.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,f"factory_{MODE}.fbx"))
scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.device='CPU'
scene.render.resolution_x=640; scene.render.resolution_y=480
scene.render.filepath=os.path.join(OUT,f"factory_{MODE}.png")
bpy.ops.object.light_add(type='AREA', location=(0.4,0.3,0.6)); bpy.context.object.data.energy=500; bpy.context.object.scale=(0.6,0.6,0.6)
bpy.ops.object.camera_add(location=(0.42,-0.48,0.38)); cam=bpy.context.object; scene.camera=cam
import mathutils
d=mathutils.Vector((0,0,0.02))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
bpy.ops.render.render(write_still=True)
print("saved", OUT)

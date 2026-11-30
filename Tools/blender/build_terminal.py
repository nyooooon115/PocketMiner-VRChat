import bpy, sys, math, os
argv = sys.argv[sys.argv.index("--")+1:]
MODE = argv[0]  # PC or Quest
OUT = argv[1]
LOW = (MODE=="Quest")
SEG = 8 if LOW else 24
BEV = 1 if LOW else 3

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, color, metallic=0.8, rough=0.4, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = 2.0
    return m

if LOW:
    MAT_BODY = mat("QuestSingle", (0.08,0.08,0.09), 0.4, 0.6)
    MAT_ACC = MAT_SCR = MAT_BODY
else:
    MAT_BODY = mat("Gunmetal", (0.05,0.05,0.06), 0.85, 0.35)
    MAT_ACC  = mat("WarningOrange", (1.0,0.35,0.0), 0.3, 0.45)
    MAT_SCR  = mat("ScreenCyan", (0.0,0.05,0.06), 0.1, 0.2, emission=(0.0,0.9,1.0))

def box(name, loc, scale, material, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name=name; o.scale=(scale[0]/2, scale[1]/2, scale[2]/2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=BEV
    o.data.materials.append(material); return o

def cyl(name, loc, r, depth, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=SEG, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o

# Body: wrist terminal main unit (approx 55 x 40 x 18 mm at origin, screen facing +Z)
box("Body", (0,0,0), (0.055,0.042,0.018), MAT_BODY, 0.004)
box("ScreenBezel", (0,0.002,0.0095), (0.046,0.032,0.003), MAT_BODY, 0.002)
box("Screen", (0,0.002,0.0112), (0.040,0.026,0.0015), MAT_SCR, 0.001)
# 4 buttons (orange) along bottom edge
for i in range(4):
    cyl(f"Button{i}", (-0.018+ i*0.012, -0.0175, 0.010), 0.0035, 0.004, MAT_ACC, rot=(math.radians(90),0,0))
# Side dial + antenna
cyl("Dial", (0.0295,0.008,0), 0.006, 0.005, MAT_ACC, rot=(0,math.radians(90),0))
cyl("Antenna", (0.022,0.026,0), 0.0016, 0.018, MAT_BODY)
cyl("AntennaTip", (0.022,0.036,0), 0.0026, 0.004, MAT_ACC)
# Corner screws
for x in (-0.024,0.024):
    for y in (-0.017,0.017):
        cyl("Screw", (x,y,0.0095), 0.0018, 0.002, MAT_ACC, rot=(math.radians(90),0,0))
# Strap: flattened torus under body
bpy.ops.mesh.primitive_torus_add(major_radius=0.038, minor_radius=0.006, major_segments=SEG, minor_segments=6 if LOW else 12, location=(0,0,-0.030), rotation=(0,0,0))
strap=bpy.context.object; strap.name="Strap"; strap.scale=(1.0,0.75,0.55); bpy.ops.object.transform_apply(scale=True); strap.data.materials.append(MAT_BODY)

# counts
total_tris=0
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg)
        me=ev.to_mesh(); total_tris+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
print(f"[{MODE}] objects={len(bpy.context.scene.objects)} tris={total_tris} materials={len(bpy.data.materials)}")

os.makedirs(OUT, exist_ok=True)
blend_path=os.path.join(OUT, f"wrist_terminal_{MODE}.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f"wrist_terminal_{MODE}.fbx"), use_selection=False)

# Render preview (Cycles CPU, low samples)
scene.render.engine='CYCLES'
scene.cycles.samples=24; scene.cycles.device='CPU'
scene.render.resolution_x=640; scene.render.resolution_y=480
scene.render.filepath=os.path.join(OUT, f"wrist_terminal_{MODE}.png")
bpy.ops.object.light_add(type='AREA', location=(0.15,0.12,0.25)); bpy.context.object.data.energy=300; bpy.context.object.scale=(0.3,0.3,0.3)
bpy.ops.object.camera_add(location=(0.10,-0.13,0.09))
cam=bpy.context.object; scene.camera=cam
import mathutils
def look_at(obj, pt):
    d = mathutils.Vector(pt) - obj.location; obj.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
look_at(cam, (0,0,-0.005))
bpy.ops.render.render(write_still=True)
print("saved to", OUT)

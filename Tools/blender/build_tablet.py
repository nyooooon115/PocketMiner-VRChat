import bpy, sys, math, os
argv = sys.argv[sys.argv.index("--")+1:]
MODE, OUT = argv[0], argv[1]
LOW = (MODE=="Quest")
SEG = 8 if LOW else 24
BEV = 1 if LOW else 3
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, color, metallic=0.8, rough=0.4, emission=None):
    m = bpy.data.materials.new(name); m.use_nodes=True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Metallic"].default_value=metallic; b.inputs["Roughness"].default_value=rough
    if emission:
        b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=2.0
    return m

if LOW:
    MAT_BODY = mat("QuestSingle",(0.08,0.08,0.09),0.4,0.6); MAT_ACC=MAT_SCR=MAT_BODY
else:
    MAT_BODY = mat("Gunmetal",(0.05,0.05,0.06),0.85,0.35)
    MAT_ACC  = mat("WarningOrange",(1.0,0.35,0.0),0.3,0.45)
    MAT_SCR  = mat("ScreenCyan",(0.0,0.05,0.06),0.1,0.2,emission=(0.0,0.9,1.0))

def box(name, loc, scale, material, bevel=0.004):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=BEV
    o.data.materials.append(material); return o

def cyl(name, loc, r, depth, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=SEG, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.data.materials.append(material); return o

# Tablet slate: 220 x 150 x 12 mm, screen facing +Z. Handheld size for an avatar.
box("Body",(0,0,0),(0.22,0.15,0.012),MAT_BODY,0.005)
box("ScreenBezel",(0,0,0.0065),(0.205,0.135,0.003),MAT_BODY,0.002)
box("Screen",(0,0,0.0082),(0.192,0.122,0.0015),MAT_SCR,0.001)
# Industrial accent frame bars (orange) top/bottom
box("AccentTop",(0,0.071,0.004),(0.22,0.008,0.014),MAT_ACC,0.002)
box("AccentBottom",(0,-0.071,0.004),(0.22,0.008,0.014),MAT_ACC,0.002)
# Side buttons (right edge): power + 3 action buttons, operated by the other hand's finger
for i in range(4):
    cyl(f"SideButton{i}",(0.112,0.045-i*0.028,0),0.006,0.006,MAT_ACC,rot=(0,math.radians(90),0))
# Camera dot + status LED on bezel
cyl("Camera",( -0.095,0.058,0.0085),0.003,0.002,MAT_BODY,rot=(math.radians(90),0,0))
cyl("StatusLED",(0.095,0.058,0.0085),0.0025,0.002,MAT_SCR,rot=(math.radians(90),0,0))
# Back grip ridge (held in one hand)
box("Grip",(0,0,-0.010),(0.16,0.03,0.008),MAT_BODY,0.003)
# Corner bumpers
for x in (-0.104,0.104):
    for y in (-0.069,0.069):
        box("Bumper",(x,y,0),(0.014,0.014,0.016),MAT_ACC,0.003)

total=0
for o in scene.objects:
    if o.type=='MESH':
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        total+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
print(f"[{MODE}] objects={len(scene.objects)} tris={total} materials={len(bpy.data.materials)}")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,f"tablet_{MODE}.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,f"tablet_{MODE}.fbx"))
scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.device='CPU'
scene.render.resolution_x=640; scene.render.resolution_y=480
scene.render.filepath=os.path.join(OUT,f"tablet_{MODE}.png")
bpy.ops.object.light_add(type='AREA', location=(0.3,0.25,0.5)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.5,0.5,0.5)
bpy.ops.object.camera_add(location=(0.22,-0.30,0.20)); cam=bpy.context.object; scene.camera=cam
import mathutils
d=mathutils.Vector((0,0,0))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
bpy.ops.render.render(write_still=True)
print("saved", OUT)

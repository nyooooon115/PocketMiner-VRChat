import bpy, math, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v6_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
def solid(name, color, rough=0.3, metallic=0.3, emission=None):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=1.6
    return m
WHITE = solid("FutureWhite",(0.90,0.92,0.95),0.15,0.15)
CHROME = solid("FutureChrome",(0.75,0.78,0.82),0.08,1.0)
GLASS = solid("FutureGlass",(0.03,0.06,0.09),0.05,0.4)
GLOW = M.get("ScreenCyan") or solid("FutureGlow",(0.0,0.1,0.12),0.3,0.1,emission=(0.0,0.9,1.0))
def box(name, loc, scale, material, bevel=0.004, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=3
    if material: o.data.materials.append(material)
    return o
def sph(name, loc, r, material, scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(scale=True)
    if material: o.data.materials.append(material)
    return o
def cyl(name, loc, r, depth, material, rot=(0,0,0), verts=20):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def torus(name, loc, R, r, material, rot=(0,0,0), scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=36, minor_segments=10, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(scale=True)
    if material: o.data.materials.append(material)
    return o
# Sleek canopy: flattened ellipsoid shell over the whole factory
sph("TSF_Canopy",(0,0.07,0.185),0.30,WHITE,scale=(0.88,0.60,0.22))
sph("TSF_CanopyGlass",(0,0.015,0.168),0.17,GLASS,scale=(0.95,0.5,0.2))
# glow ring under canopy edge
torus("TSF_CanopyRing",(0,0.07,0.162),0.295,0.004,GLOW,scale=(0.88,0.60,1.0))
# streamlined shells
sph("TSF_SmelterShell",(0.20,0.11,0.10),0.095,WHITE,scale=(0.85,0.75,0.75))
sph("TSF_MinerShell",(-0.19,0.12,0.13),0.06,WHITE,scale=(1.0,0.8,0.7))
box("TSF_GenShell",(0.19,-0.13,0.075),(0.15,0.11,0.055),WHITE,0.012)
# rear fins (wings)
for i,sx in enumerate([-1,0,1]):
    box(f"TSF_Fin{i}",(sx*0.09,0.225,0.10),(0.012,0.05,0.085),WHITE,0.004,rot=(0.5,0,sx*0.15))
    box(f"TSF_FinTip{i}",(sx*0.09,0.245,0.135),(0.014,0.02,0.02),GLOW,0.003,rot=(0.5,0,sx*0.15))
# chrome base ring + hover glow discs
torus("TSF_BaseRing",(0,0,0.018),0.315,0.005,CHROME,scale=(1.0,0.75,1.0))
for i,(cx,cy) in enumerate([(-0.26,0.18),(-0.26,-0.18),(0.26,0.18),(0.26,-0.18)]):
    cyl(f"TSF_HoverGlow{i}",(cx,cy,0.006),0.020,0.004,GLOW)
# antenna + beacon
cyl("TSF_Antenna",(0.27,0.19,0.13),0.0025,0.16,CHROME)
sph("TSF_AntennaTip",(0.27,0.19,0.215),0.007,GLOW)
# conveyor skirts
box("TSF_SkirtL",(0,-0.048,0.038),(0.35,0.006,0.035),WHITE,0.006)
box("TSF_SkirtR",(0,0.028,0.038),(0.35,0.006,0.035),WHITE,0.006)
pack=[o for o in scene.objects if o.name.startswith("TSF_")]
# hide other theme packs for the render
for o in scene.objects:
    if o.name.startswith(("TS1_","TS2_","TS5_","PP1_","PP2_","PP3_")): o.hide_render=True
total=0
for o in scene.objects:
    if o.type=='MESH' and not o.hide_render:
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        total+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
print(f"[FUTURE] pack objects={len(pack)} visible tris with future theme={total}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v7_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v7_PC.fbx"))
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.010,0.012,0.018,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.4
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8; bpy.context.object.data.color=(0.6,0.8,1.0)
bpy.ops.object.camera_add(location=(0.60,-0.66,0.47)); cam=bpy.context.object; scene.camera=cam
import mathutils
d=mathutils.Vector((0,0,0.03))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.device='CPU'
scene.render.resolution_x=960; scene.render.resolution_y=720
scene.render.filepath=os.path.join(BASE,"factory_theme_future.png")
bpy.ops.render.render(write_still=True)
print("future theme rendered")

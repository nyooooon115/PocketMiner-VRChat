import bpy, math, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v7_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
DK, GM = M["DarkMetal"], M["Gunmetal"]
def solid(name, color, rough=0.35, metallic=0.6, emission=None, es=1.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=es
    return m
SHADE = solid("LampShade",(0.10,0.10,0.11),0.35,0.85)
GLASS_WARM = solid("LampGlassWarm",(1.0,0.75,0.35),0.2,0.0,emission=(1.0,0.62,0.15),es=1.4)
def cyl(name, loc, r, depth, material, rot=(0,0,0), verts=16, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def sph(name, loc, r, material, scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(scale=True)
    if material: o.data.materials.append(material)
    return o
def box(name, loc, scale, material, bevel=0.0015, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=2
    if material: o.data.materials.append(material)
    return o

# ---- beacon fixtures around bare glow spheres ----
BEACONS = ["MinerBeacon","T2_Miner_Beacon","T3_Gen_Beacon","DroneLight"]
for bn in BEACONS:
    o = scene.objects.get(bn)
    if not o: continue
    cx, cy, cz = o.location; r = o.dimensions.x/2
    cyl(f"L2_{bn}_Base",(cx,cy,cz-r-0.0025),r*1.7,0.005,DK)
    cyl(f"L2_{bn}_Stem",(cx,cy,cz-r+0.001),r*0.55,0.004,GM)
    sph(f"L2_{bn}_Cap",(cx,cy,cz+r*0.72),r*1.12,SHADE,scale=(1,1,0.5))
    cyl(f"L2_{bn}_Nub",(cx,cy,cz+r*1.25),r*0.22,0.004,DK)
    # 3 tiny feet bolts
    for i in range(3):
        a = i*2*math.pi/3
        cyl(f"L2_{bn}_Bolt{i}",(cx+math.cos(a)*r*1.45, cy+math.sin(a)*r*1.45, cz-r-0.001),0.0012,0.003,GM,verts=6)
# GenLight (cyan indicator): bezel mount instead of beacon cap
o = scene.objects.get("GenLight")
if o:
    cx, cy, cz = o.location; r = o.dimensions.x/2
    cyl("L2_GenLight_Bezel",(cx,cy-0.004,cz),r*1.5,0.006,DK,rot=(math.radians(90),0,0))
    cyl("L2_GenLight_Ring",(cx,cy-0.008,cz),r*1.15,0.002,GM,rot=(math.radians(90),0,0))

# ---- lamp posts: shades + flange bases ----
lamps = [o for o in scene.objects if o.name.startswith("Q_lamp")]
poles = [o for o in scene.objects if o.name.startswith("Q_pole")]
for lp in lamps:
    cx, cy, cz = lp.location; r = max(lp.dimensions.x, lp.dimensions.y)/2
    if r == 0: r = 0.008
    cyl(f"L2_Shade_{lp.name}",(cx,cy,cz+r*0.9),r*2.3,0.011,SHADE,r2=r*0.5)
    sph(f"L2_Cap_{lp.name}",(cx,cy,cz+r*0.9+0.007),r*0.55,DK)
    # warm glass under the shade (visible bulb)
    sph(f"L2_Bulb_{lp.name}",(cx,cy,cz-r*0.55),r*0.8,GLASS_WARM,scale=(1,1,0.75))
for pl in poles:
    cx, cy = pl.location.x, pl.location.y
    cyl(f"L2_Flange_{pl.name}",(cx,cy,0.0145),0.013,0.004,DK)
    for i in range(4):
        a = i*math.pi/2 + math.pi/4
        cyl(f"L2_FBolt_{pl.name}_{i}",(cx+math.cos(a)*0.0095, cy+math.sin(a)*0.0095, 0.017),0.0013,0.003,GM,verts=6)

# ---- work light housing ----
wl = scene.objects.get("WorkLight")
if wl:
    import mathutils
    corners=[wl.matrix_world @ mathutils.Vector(c) for c in wl.bound_box]
    xs=[c.x for c in corners]; ys=[c.y for c in corners]; zs=[c.z for c in corners]
    cx,cy,cz=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,(min(zs)+max(zs))/2
    w,d,h=max(xs)-min(xs),max(ys)-min(ys),max(zs)-min(zs)
    box("L2_WorkLight_Housing",(cx,cy,cz+h*0.62),(w+0.006,d+0.006,0.005),SHADE,0.002)
    box("L2_WorkLight_YokeL",(cx-w/2-0.002,cy,cz),(0.003,d*0.5,h+0.004),DK,0.001)
    box("L2_WorkLight_YokeR",(cx+w/2+0.002,cy,cz),(0.003,d*0.5,h+0.004),DK,0.001)
    print("worklight housing at", round(cx,3), round(cy,3), round(cz,3))
# belt lamp housing frame
bl = scene.objects.get("T2_Belt_Lamp")
if bl:
    import mathutils
    corners=[bl.matrix_world @ mathutils.Vector(c) for c in bl.bound_box]
    xs=[c.x for c in corners]; ys=[c.y for c in corners]; zs=[c.z for c in corners]
    cx,cy,cz=(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,(min(zs)+max(zs))/2
    box("L2_BeltLamp_Frame",(cx,cy,cz+0.0045),(max(xs)-min(xs)+0.006,max(ys)-min(ys)+0.006,0.004),SHADE,0.001)
new=[o for o in scene.objects if o.name.startswith("L2_")]
print(f"[LAMPS] fixtures added: {len(new)} (lamps={len(lamps)}, poles={len(poles)})")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v8_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v8_PC.fbx"))
# renders: full + lamp closeup
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.018,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.5
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8; bpy.context.object.data.color=(0.6,0.8,1.0)
scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.device='CPU'
import mathutils
def shot(name, loc, target, res=(832,624)):
    bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; scene.camera=cam
    d=mathutils.Vector(target)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.filepath=os.path.join(BASE,name)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
shot("factory_v8_full.png",(0.60,-0.66,0.47),(0,0,0.03))
shot("lamp_closeup.png",(0.10,-0.30,0.16),(-0.19,0.10,0.15),(832,624))
print("lamp renders done")

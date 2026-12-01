import bpy, math, os, mathutils
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v8_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
DK, GM, CU = M["DarkMetal"], M["Gunmetal"], M.get("Copper")
WARN = M.get("WarningOrange")
def solid(name, color, rough=0.4, metallic=0.5):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    return m
PLATE = solid("PartPlate",(0.75,0.72,0.62),0.5,0.2)
def cyl(name, loc, r, depth, material, rot=(0,0,0), verts=14):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def box(name, loc, scale, material, bevel=0.001, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=2
    if material: o.data.materials.append(material)
    return o
def bbox(o):
    cs=[o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    xs=[c.x for c in cs]; ys=[c.y for c in cs]; zs=[c.z for c in cs]
    return (min(xs),max(xs)),(min(ys),max(ys)),(min(zs),max(zs))
def ctr(bb): return tuple((bb[i][0]+bb[i][1])/2 for i in range(3))
added=0
# ---- barrels: extra rim, lid, bung, dark band ----
for i in range(3):
    o=scene.objects.get(f"Barrel{i}")
    if not o: continue
    (x0,x1),(y0,y1),(z0,z1)=bbox(o); cx,cy,_=ctr(bbox(o)); r=(x1-x0)/2; h=z1-z0
    cyl(f"PQ_Barrel{i}_RimB",(cx,cy,z0+h*0.30),r*1.03,0.004,DK); added+=1
    cyl(f"PQ_Barrel{i}_Lid",(cx,cy,z1-0.001),r*0.94,0.003,GM); added+=1
    cyl(f"PQ_Barrel{i}_Bung",(cx+r*0.45,cy,z1+0.002),0.004,0.005,DK,verts=8); added+=1
    cyl(f"PQ_Barrel{i}_Band",(cx,cy,z0+h*0.55),r*1.015,0.010,WARN or DK); added+=1
# ---- crates: corner angles, straps, stencil plate ----
for i in range(3):
    o=scene.objects.get(f"Crate{i}")
    if not o: continue
    (x0,x1),(y0,y1),(z0,z1)=bbox(o); cx,cy,cz=ctr(bbox(o)); w,d,h=x1-x0,y1-y0,z1-z0
    for sx in (-1,1):
        for sy in (-1,1):
            box(f"PQ_Crate{i}_Corner{sx}{sy}",(cx+sx*(w/2-0.003),cy+sy*(d/2-0.003),cz),(0.006,0.006,h*0.96),DK,0.0005); added+=1
    box(f"PQ_Crate{i}_StrapX",(cx,cy,z1+0.001),(w*1.01,0.012,0.002),DK,0.0005); added+=1
    box(f"PQ_Crate{i}_StrapY",(cx,cy,z1+0.001),(0.012,d*1.01,0.002),DK,0.0005); added+=1
    box(f"PQ_Crate{i}_Plate",(cx,cy-(d/2+0.001),cz),(w*0.5,0.002,h*0.35),PLATE,0.0005); added+=1
# ---- tank: gauge, outlet valve, ladder rungs ----
o=scene.objects.get("Tank")
if o:
    (x0,x1),(y0,y1),(z0,z1)=bbox(o); cx,cy,cz=ctr(bbox(o)); r=(x1-x0)/2
    cyl("PQ_Tank_Gauge",(cx,cy-r-0.004,cz+ (z1-z0)*0.18),0.009,0.005,DK,rot=(math.radians(90),0,0)); added+=1
    cyl("PQ_Tank_GaugeFace",(cx,cy-r-0.007,cz+(z1-z0)*0.18),0.007,0.001,PLATE,rot=(math.radians(90),0,0)); added+=1
    cyl("PQ_Tank_Outlet",(cx,cy-r-0.006,z0+0.012),0.006,0.012,CU or DK,rot=(math.radians(90),0,0)); added+=1
    for j in range(3):
        box(f"PQ_Tank_Rung{j}",(cx+r+0.002,cy,cz-(z1-z0)*0.25+j*0.02),(0.002,0.03,0.004),GM,0.0005); added+=1
# ---- pipe flanges at both ends ----
pipes=[o for o in scene.objects if "Pipe" in o.name and "elbow" not in o.name and not o.name.startswith(("TS","T1_","T2_","T3_"))]
for o in pipes:
    depth=o.dimensions.z
    if depth < 0.02: continue
    r=o.dimensions.x/2
    for s in (-1,1):
        end=o.matrix_world @ mathutils.Vector((0,0,s*depth/2))
        f=cyl(f"PQ_Flange_{o.name}_{s}",tuple(end),r*1.55,0.004,GM)
        f.rotation_euler=o.rotation_euler; added+=1
# ---- panels: corner screws + switch row ----
for pn in ["MinerPanel","SmelterPanel","GenPanel"]:
    o=scene.objects.get(pn)
    if not o: continue
    (x0,x1),(y0,y1),(z0,z1)=bbox(o); cx,cy,cz=ctr(bbox(o)); w,h=x1-x0,z1-z0
    fy=y0-0.0015
    for sx in (-1,1):
        for sz in (-1,1):
            cyl(f"PQ_{pn}_Screw{sx}{sz}",(cx+sx*(w/2-0.004),fy,cz+sz*(h/2-0.004)),0.0016,0.003,GM,rot=(math.radians(90),0,0),verts=8); added+=1
    for j in range(3):
        cyl(f"PQ_{pn}_Btn{j}",(cx-w*0.25+j*w*0.25,fy-0.001,cz-h*0.22),0.0028,0.004,DK if j!=1 else WARN,rot=(math.radians(90),0,0),verts=10); added+=1
# ---- drill flutes + pipe rings ----
o=scene.objects.get("Drill")
if o:
    (x0,x1),(y0,y1),(z0,z1)=bbox(o); cx,cy,cz=ctr(bbox(o))
    for j in range(4):
        box(f"PQ_Drill_Flute{j}",(cx,cy,cz-(z1-z0)*0.3+j*0.008),(0.016,0.004,0.005),GM,0.0005,rot=(0,0,j*math.pi/4)); added+=1
o=scene.objects.get("DrillPipe")
if o:
    (x0,x1),(y0,y1),(z0,z1)=bbox(o); cx,cy,cz=ctr(bbox(o))
    for j in range(2):
        cyl(f"PQ_DrillPipe_Ring{j}",(cx,cy,z0+(z1-z0)*(0.3+0.4*j)),(x1-x0)/2*1.25,0.005,DK); added+=1
# ---- roller axle caps ----
for i in range(10):
    o=scene.objects.get(f"Roller{i}")
    if not o: continue
    (x0,x1),(y0,y1),(z0,z1)=bbox(o); cx,cy,cz=ctr(bbox(o))
    for s,yy in ((-1,y0),(1,y1)):
        cyl(f"PQ_Roller{i}_Cap{s}",(cx,yy+s*0.001,cz),0.004,0.003,DK,rot=(math.radians(90),0,0),verts=10); added+=1
# ---- furnace door hinges + latch ----
o=scene.objects.get("FurnaceDoor")
if o:
    (x0,x1),(y0,y1),(z0,z1)=bbox(o); cx,cy,cz=ctr(bbox(o))
    for j,zz in enumerate([z0+0.008,z1-0.008]):
        box(f"PQ_Door_Hinge{j}",(x0-0.002,y0-0.001,zz),(0.006,0.004,0.010),DK,0.001); added+=1
    box("PQ_Door_Latch",(x1-0.006,y0-0.002,cz),(0.016,0.004,0.005),GM,0.001); added+=1
# ---- base front rivet line ----
for j in range(14):
    cyl(f"PQ_BaseRivet{j}",(-0.28+j*0.043,-0.2285,0.02),0.0016,0.003,GM,rot=(math.radians(90),0,0),verts=6); added+=1
print(f"[PARTS] detail parts added: {added}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v9_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v9_PC.fbx"))
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
    if o.name.startswith(('TS1_','TS2_','TS5_','TSF_','PP1_','PP2_','PP3_')): o.hide_render=True
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.018,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.5
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8; bpy.context.object.data.color=(0.6,0.8,1.0)
scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.device='CPU'
def shot(name, loc, target):
    bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; scene.camera=cam
    d=mathutils.Vector(target)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x=832; scene.render.resolution_y=624
    scene.render.filepath=os.path.join(BASE,name)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
shot("factory_v9_full.png",(0.60,-0.66,0.47),(0,0,0.03))
shot("parts_closeup.png",(0.28,-0.44,0.18),(0.0,-0.10,0.05))
print("parts renders done")

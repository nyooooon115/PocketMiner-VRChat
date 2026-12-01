import bpy, random, math, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner")
PC = f"{BASE}/Models/PC"; TEXD = f"{BASE}/Materials/ores"; FAC = f"{BASE}/Materials/factory"
bpy.ops.wm.open_mainfile(filepath=os.path.join(PC,"factory_v4_PC.blend"))
scene = bpy.context.scene
# remove old simple belt cargo
for o in list(scene.objects):
    if o.name.startswith(("OreC","OreR","Q_beltore")):
        bpy.data.objects.remove(o, do_unlink=True)
def rock_mat(key):
    name=f"CargoRock_{key}"
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    ti=nt.nodes.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(f"{TEXD}/rock_{key}.png")
    nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.5; b.inputs["Metallic"].default_value=0.35
    return m
def solid(name, color, rough=0.3, metallic=0.6, emission=None):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=1.0
    return m
GOLD=solid("CargoGold",(0.85,0.62,0.10),0.25,0.95); SILVER=solid("CargoSilver",(0.80,0.82,0.86),0.22,0.95)
CRY=solid("CargoCrystal",(0.05,0.75,0.85),0.15,0.1,emission=(0.0,0.6,0.7))
GRAVEL=solid("CargoGravel",(0.10,0.09,0.08),0.9,0.0)
rnd=random.Random(11)
BELT_Z=0.055  # belt top surface approx
def rock(name,x,y,z,r,mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x,y,z))
    o=bpy.context.object; o.name=name
    for v in o.data.vertices:
        v.co.x+=rnd.uniform(-r*0.16,r*0.16); v.co.y+=rnd.uniform(-r*0.16,r*0.16); v.co.z+=rnd.uniform(-r*0.12,r*0.12)
    o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=False
    return o
# main cargo: textured ore rocks in a line, types progress coal->crystal along belt
types=["coal","coal","iron","iron","copper","silver","gold","crystal"]
for i,key in enumerate(types):
    x=-0.145+i*0.041
    if key=="crystal":
        rock(f"Cargo_{i}_base",x,-0.01,BELT_Z+0.004,0.011,rock_mat("crystal"))
        for dx,h in [(-0.006,0.020),(0.004,0.027),(0.010,0.016)]:
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.005, radius2=0.0005, depth=h, location=(x+dx,-0.01,BELT_Z+0.008+h/2))
            c=bpy.context.object; c.name=f"Cargo_{i}_cry{int(h*1000)}"; c.data.materials.append(CRY)
    else:
        rock(f"Cargo_{i}_{key}",x,-0.01,BELT_Z+0.006,0.0105,rock_mat(key))
        rock(f"Cargo_{i}_{key}_small",x+0.013,-0.016,BELT_Z+0.003,0.0055,rock_mat(key))
# gravel scatter on belt
for i in range(26):
    x=rnd.uniform(-0.16,0.16); y=-0.01+rnd.uniform(-0.02,0.02)
    rock(f"Cargo_gravel{i}",x,y,BELT_Z+0.002,rnd.uniform(0.002,0.004),GRAVEL)
# processed ingots near smelter end of belt
for i in range(4):
    bpy.ops.mesh.primitive_cube_add(location=(0.155+(i%2)*0.014, -0.01+((i//2)%2)*0.012, BELT_Z+0.004+(i//4)*0.007))
    o=bpy.context.object; o.name=f"Cargo_ingot{i}"; o.scale=(0.006,0.0035,0.0028); bpy.ops.object.transform_apply(scale=True)
    mod=o.modifiers.new("bev","BEVEL"); mod.width=0.0012; mod.segments=2
    o.data.materials.append(GOLD if i%2==0 else SILVER)
# spilled gravel pile at belt start (under miner drop point)
for i in range(9):
    a=rnd.uniform(0,6.28); rr=rnd.uniform(0,0.016)
    rock(f"Cargo_spill{i}",-0.185+rr*math.cos(a),-0.01+rr*math.sin(a),0.016+rnd.uniform(0,0.004),rnd.uniform(0.003,0.006),rock_mat("iron"))
# belt top chevron texture plane
mb=bpy.data.materials.new("BeltTopTex"); mb.use_nodes=True
nt=mb.node_tree; b=nt.nodes["Principled BSDF"]
tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(6,1,1)
ti=nt.nodes.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(f"{FAC}/belt.png")
nt.links.new(tc.outputs["UV"],mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"],ti.inputs["Vector"])
nt.links.new(ti.outputs["Color"],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=0.9; b.inputs["Metallic"].default_value=0.0
bpy.ops.mesh.primitive_plane_add(location=(0,-0.01,BELT_Z-0.001), rotation=(0,0,0))
bp=bpy.context.object; bp.name="Cargo_BeltTop"; bp.scale=(0.17,0.026,1); bpy.ops.object.transform_apply(scale=True); bp.data.materials.append(mb)
total=0; cargo=0
for o in scene.objects:
    if o.type=='MESH':
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        total+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
        if o.name.startswith("Cargo_"): cargo+=1
print(f"[CARGO] cargo objects={cargo} total tris={total}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PC,"factory_v5_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(PC,"factory_v5_PC.fbx"))
# renders: close-up + full
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.02,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.35
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=380; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8; bpy.context.object.data.color=(0.6,0.8,1.0)
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
scene.render.resolution_x=960; scene.render.resolution_y=720
import mathutils
def shot(loc,tgt,path):
    for o in list(scene.objects):
        if o.type=='CAMERA': bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; scene.camera=cam
    d=mathutils.Vector(tgt)-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=path; bpy.ops.render.render(write_still=True)
shot((0.16,-0.24,0.17),(0,-0.01,0.05), os.path.join(PC,"conveyor_closeup.png"))
shot((0.60,-0.66,0.47),(0,0,0.03), os.path.join(PC,"factory_v5_PC.png"))
print("cargo renders saved")

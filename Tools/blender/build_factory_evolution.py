import bpy, math, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v2_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
MB,MDK,MA,MCOP,MBR = M["Gunmetal"],M["DarkMetal"],M["WarningOrange"],M["Copper"],M["Brass"]
MS,MGLOW,MCRY = M["ScreenCyan"],M["FurnaceGlow"],M["CrystalOre"]
SEG=16
def box(name, loc, scale, material, bevel=0.002, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=2
    if material: o.data.materials.append(material)
    return o
def cyl(name, loc, r, depth, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=SEG, radius=r, depth=depth, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o
def sph(name, loc, r, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=SEG, ring_count=8, radius=r, location=loc)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o

MX,MY=-0.19,0.12; SX,SY=0.20,0.11; GX,GY=0.19,-0.13
# --- Miner tiers ---
box("T1_Miner_Frame",(MX,MY+0.055,0.10),(0.10,0.012,0.13),MB,0.001)          # reinforcement frame
box("T1_Miner_BigMotor",(MX+0.062,MY-0.03,0.09),(0.05,0.045,0.07),MDK,0.002) # bigger motor
cyl("T2_Miner_Drill2",(MX+0.045,MY-0.035,0.05),0.006,0.09,MCOP)              # second drill
box("T2_Miner_BeaconTower",(MX-0.06,MY+0.05,0.13),(0.012,0.012,0.10),MB,0.001)
sph("T2_Miner_Beacon",(MX-0.06,MY+0.05,0.19),0.009,MGLOW)
box("T3_Miner_Trim",(MX,MY-0.058,0.155),(0.11,0.006,0.02),MCOP,0.001)        # copper trim
box("T3_Miner_FloodL",(MX-0.05,MY-0.06,0.13),(0.03,0.008,0.018),MS,0.001)
box("T3_Miner_FloodR",(MX+0.05,MY-0.06,0.13),(0.03,0.008,0.018),MS,0.001)
box("T3_Miner_Base",(MX,MY,0.052),(0.19,0.15,0.012),MDK,0.002)               # wider base plate
# --- Smelter tiers ---
cyl("T1_Smelter_ChimneyExt",(SX+0.04,SY+0.03,0.285),0.017,0.06,MDK)          # taller chimney
cyl("T1_Smelter_Tank2",(SX-0.115,SY-0.045,0.06),0.024,0.085,MB)
sph("T1_Smelter_Tank2Top",(SX-0.115,SY-0.045,0.104),0.024,MB)
box("T2_Smelter_SideFurnace",(SX+0.095,SY,0.055),(0.04,0.09,0.085),MB,0.002) # side furnace
box("T2_Smelter_SideGlow",(SX+0.095,SY-0.047,0.05),(0.024,0.004,0.03),MGLOW,0.001)
cyl("T2_Smelter_Pipe",(SX+0.07,SY+0.05,0.13),0.007,0.07,MCOP,rot=(0,math.radians(90),0))
for i,zz in enumerate([0.05,0.10]):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.078, minor_radius=0.004, major_segments=20, minor_segments=6, location=(SX,SY,zz), rotation=(0,0,0))
    o=bpy.context.object; o.name=f"T3_Smelter_GoldBand{i}"; o.scale=(1,0.85,1); o.data.materials.append(MBR)
box("T3_Smelter_BigDoor",(SX,SY-0.068,0.125),(0.09,0.005,0.035),MGLOW,0.001) # extra glow vent
# --- Conveyor tiers ---
box("T1_Belt_CoverL",(0,-0.048,0.055),(0.34,0.004,0.03),MA,0.001)
box("T1_Belt_CoverR",(0,0.028,0.055),(0.34,0.004,0.03),MA,0.001)
for gx in (-0.10,0.10):
    box(f"T2_Belt_GantryPost{gx}",(gx,-0.045,0.085),(0.008,0.008,0.075),MB,0.001)
    box(f"T2_Belt_GantryPostB{gx}",(gx,0.025,0.085),(0.008,0.008,0.075),MB,0.001)
box("T2_Belt_GantryTop",(0,-0.01,0.125),(0.26,0.075,0.008),MDK,0.001)
box("T2_Belt_Lamp",(0,-0.01,0.118),(0.05,0.02,0.006),MS,0.001)
box("T3_Belt_Hopper",(-0.20,-0.01,0.085),(0.055,0.06,0.05),MB,0.002)
box("T3_Belt_Sorter",(0.145,-0.01,0.075),(0.05,0.055,0.045),MDK,0.002)
sph("T3_Belt_SorterEye",(0.145,-0.04,0.085),0.007,MS)
# --- Generator tiers ---
cyl("T1_Gen_Exhaust2",(GX-0.05,GY+0.03,0.11),0.007,0.04,MDK)
for i in range(5):
    box(f"T2_Gen_Fin{i}",(GX+0.062,GY-0.03+i*0.015,0.065),(0.004,0.008,0.045),MB,0)
box("T2_Gen_Housing",(GX,GY+0.048,0.065),(0.11,0.012,0.055),MDK,0.002)
cyl("T3_Gen_Fan2",(GX+0.045,GY-0.048,0.065),0.020,0.010,MDK,rot=(math.radians(90),0,0))
box("T3_Gen_Trim",(GX,GY-0.052,0.028),(0.13,0.004,0.012),MCOP,0.001)
sph("T3_Gen_Beacon",(GX-0.05,GY-0.04,0.125),0.006,MGLOW)

tier_objs = [o for o in scene.objects if o.name.startswith(("T1_","T2_","T3_"))]
total=0
for o in scene.objects:
    if o.type=='MESH':
        dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
        total+=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear()
print(f"[EVOLUTION] tier parts={len(tier_objs)} total tris with all tiers={total}")
os.makedirs(BASE, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v3_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v3_PC.fbx"))

# camera/lights already in file? v2 saved before render setup, so add fresh
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
scene.world = bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.02,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.35
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=380; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8; bpy.context.object.data.color=(0.6,0.8,1.0)
bpy.ops.object.camera_add(location=(0.60,-0.66,0.47)); cam=bpy.context.object; scene.camera=cam
import mathutils
d=mathutils.Vector((0,0,0.03))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
scene.render.resolution_x=960; scene.render.resolution_y=720
for o in tier_objs: o.hide_render=True
scene.render.filepath=os.path.join(BASE,"factory_stage0.png"); bpy.ops.render.render(write_still=True)
for o in tier_objs: o.hide_render=False
scene.render.filepath=os.path.join(BASE,"factory_stageMAX.png"); bpy.ops.render.render(write_still=True)
print("saved evolution renders")

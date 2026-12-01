import bpy, random, math, os
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner")
TEXD = f"{BASE}/Materials/ores"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
def rock_mat(key, emission=None):
    m = bpy.data.materials.new(f"Ore_{key}"); m.use_nodes=True
    nt=m.node_tree; b=nt.nodes["Principled BSDF"]
    ti=nt.nodes.new("ShaderNodeTexImage"); ti.image=bpy.data.images.load(f"{TEXD}/rock_{key}.png")
    nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=0.55; b.inputs["Metallic"].default_value=0.35
    if emission:
        b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=0.35
    return m
def solid(name, color, rough=0.3, metallic=0.1, emission=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=1.2
    return m
FLOOR = solid("Floor",(0.015,0.015,0.018),0.85,0.3)
CRYSTALS = {
 "crystal": (0.05,0.75,0.85), "mithril": (0.1,0.8,0.75), "starcore": (0.55,0.25,0.85),
}
ores = ["coal","iron","copper","silver","gold","crystal","mithril","starcore"]
rnd = random.Random(3)
bpy.ops.mesh.primitive_cube_add(location=(0,0,-0.012)); fl=bpy.context.object; fl.scale=(0.62,0.30,0.012); bpy.ops.object.transform_apply(scale=True); fl.data.materials.append(FLOOR)
for i,key in enumerate(ores):
    x = -0.42 + (i%4)*0.28; y = 0.13 if i<4 else -0.13
    m = rock_mat(key, emission=CRYSTALS.get(key))
    if key in CRYSTALS:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.055, location=(x,y,0.02))
        base=bpy.context.object; base.scale=(1,1,0.45); bpy.ops.object.transform_apply(scale=True); base.data.materials.append(m)
        cm = solid(f"Cry_{key}", CRYSTALS[key], 0.15, 0.1, emission=CRYSTALS[key])
        for dx,dz,r,h in [(0,0.0,0.020,0.11),(-0.035,0.0,0.014,0.07),(0.035,0.0,0.012,0.06)]:
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=0.001, depth=h, location=(x+dx,y,0.03+h/2))
            c=bpy.context.object; c.data.materials.append(cm)
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.055, location=(x,y,0.045))
        o=bpy.context.object
        for v in o.data.vertices:
            v.co.x += rnd.uniform(-0.008,0.008); v.co.y += rnd.uniform(-0.008,0.008); v.co.z += rnd.uniform(-0.006,0.006)
        o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth=False
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.02,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.35
bpy.ops.object.light_add(type='AREA', location=(0.4,0.3,0.6)); bpy.context.object.data.energy=300; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.4,-0.4,0.35)); bpy.context.object.data.energy=7; bpy.context.object.data.color=(0.6,0.8,1.0)
bpy.ops.object.camera_add(location=(0.0,-1.18,0.78)); cam=bpy.context.object; scene.camera=cam
import mathutils
d=mathutils.Vector((0,0,0.0))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
scene.render.resolution_x=1280; scene.render.resolution_y=720
cam.data.lens=32
scene.render.filepath=f"{BASE}/Materials/ores/ore_lineup.png"
bpy.ops.render.render(write_still=True)
print("ore lineup saved")

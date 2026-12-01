import bpy, os, mathutils
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v11_PC.blend"))
scene = bpy.context.scene
M = {m.name: m for m in bpy.data.materials}
DK, GM = M["DarkMetal"], M["Gunmetal"]
def solid(name, color, rough=0.3, metallic=0.3, emission=None, es=1.0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=es
    return m
BOARD = M.get("ShowBoard") or solid("ShowBoard",(0.01,0.03,0.045),0.25,0.2,emission=(0.0,0.06,0.08),es=0.5)
def box(name, loc, scale, material, bevel=0.001, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o=bpy.context.object; o.name=name
    o.scale=(scale[0]/2,scale[1]/2,scale[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel>0:
        mod=o.modifiers.new("bev","BEVEL"); mod.width=bevel; mod.segments=2
    if material: o.data.materials.append(material)
    return o
PX, PY, TILT = -0.235, -0.185, 0.18
def place(dx, dy, dz):
    v = mathutils.Matrix.Rotation(-TILT, 4, 'X') @ mathutils.Vector((dx, dy, dz))
    return (PX + v.x, PY + v.y, 0.055 + v.z)
ROT = (-TILT, 0, 0)
# sub-plate below the main board + link rods
box("SC_DigitBoard", place(0,-0.004,-0.030), (0.080,0.0035,0.020), BOARD, 0.0012, rot=ROT)
for sx in (-1,1):
    box(f"SC_DigitLink{sx}", place(sx*0.030,-0.003,-0.0215), (0.003,0.003,0.006), DK, 0.0005, rot=ROT)
# digit cells: planes with the 100-frame strip, UV set to a frame (preview: 34 and 11)
strip_path = os.path.join(BASE,"..","..","Materials/digits_strip.png")
img = bpy.data.images.load(os.path.normpath(strip_path))
def digit_cell(name, dx, frame):
    mat = bpy.data.materials.new(name+"_Mat"); mat.use_nodes=True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation='Closest'
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.85
    me = bpy.data.meshes.new(name)
    c = mathutils.Vector(place(dx,-0.0062,-0.030))
    up = mathutils.Matrix.Rotation(-TILT,4,'X') @ mathutils.Vector((0,0,1))
    right = mathutils.Vector((1,0,0))
    fwd = mathutils.Matrix.Rotation(-TILT,4,'X') @ mathutils.Vector((0,-1,0))
    hw, hh = 0.0075, 0.0070
    ctr = c + fwd*0.0022
    verts=[tuple(ctr-right*hw-up*hh), tuple(ctr+right*hw-up*hh), tuple(ctr+right*hw+up*hh), tuple(ctr-right*hw+up*hh)]
    me.from_pydata(verts, [], [[0,1,2,3]]); me.update()
    uv = me.uv_layers.new(name="UV")
    u0 = frame/100.0; u1 = (frame+1)/100.0
    for i,(u,v) in enumerate([(u0,0),(u1,0),(u1,1),(u0,1)]): uv.data[i].uv=(u,v)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); scene.collection.objects.link(o)
    return o
digit_cell("SC_DigitMant", -0.024, 34)
digit_cell("SC_DigitExp", 0.014, 11)
# "E" label cell
mat = bpy.data.materials.new("ELabelMat"); mat.use_nodes=True
bsdf = mat.node_tree.nodes["Principled BSDF"]
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(os.path.normpath(os.path.join(BASE,"..","..","Materials/factory/label_e.png")))
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value = 0.85
me = bpy.data.meshes.new("SC_DigitE")
c = mathutils.Vector(place(-0.005,-0.0062,-0.030))
up = mathutils.Matrix.Rotation(-TILT,4,'X') @ mathutils.Vector((0,0,1))
fwd = mathutils.Matrix.Rotation(-TILT,4,'X') @ mathutils.Vector((0,-1,0))
ctr = c + fwd*0.0022; hw, hh = 0.0045, 0.0070
verts=[tuple(ctr-mathutils.Vector((1,0,0))*hw-up*hh), tuple(ctr+mathutils.Vector((1,0,0))*hw-up*hh), tuple(ctr+mathutils.Vector((1,0,0))*hw+up*hh), tuple(ctr-mathutils.Vector((1,0,0))*hw+up*hh)]
me.from_pydata(verts, [], [[0,1,2,3]]); me.update()
uv = me.uv_layers.new(name="UV")
for i,(u,v) in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=(u,v)
me.materials.append(mat)
o = bpy.data.objects.new("SC_DigitE", me); scene.collection.objects.link(o)
print("[DIGITS] money readout added (preview 34E11)")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v11_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v11_PC.fbx"))
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
    if o.name.startswith(('TS1_','TS2_','TS5_','TSF_','PP1_','PP2_','PP3_')): o.hide_render=True
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.018,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.5
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
bpy.ops.object.camera_add(location=(-0.06,-0.44,0.16)); cam=bpy.context.object; scene.camera=cam
d=mathutils.Vector((PX,PY,0.05))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=832; scene.render.resolution_y=624
scene.render.filepath=os.path.join(BASE,"showcase_closeup.png")
bpy.ops.render.render(write_still=True)
print("digits render done")

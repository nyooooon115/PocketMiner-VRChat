import bpy, os, mathutils
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
plate_png = os.path.join(BASE,"..","..","Materials/factory/nameplate.png")
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v10_PC.blend"))
scene = bpy.context.scene
# find the display face of GenPanel (normal ~ (0,-0.48,0.88))
o = scene.objects["GenPanel"]
target = mathutils.Vector((0,-0.48,0.88)).normalized()
face = None
for p in o.data.polygons:
    if p.normal.normalized().dot(target) > 0.9: face = p
c = o.matrix_world @ face.center
n = (o.matrix_world.to_3x3() @ face.normal).normalized()
up = mathutils.Vector((0,1,0))
face_up = (up - n * up.dot(n)).normalized()  # in-face up direction
pos = c + face_up * 0.012 + n * 0.0012
# build plate
mat = bpy.data.materials.new("Nameplate"); mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = bpy.data.images.load(os.path.normpath(plate_png))
mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.35
me = bpy.data.meshes.new("PlateMesh")
hw, hh = 0.028, 0.0035
right = face_up.cross(n).normalized()
verts = [tuple(pos - right*hw - face_up*hh), tuple(pos + right*hw - face_up*hh),
         tuple(pos + right*hw + face_up*hh), tuple(pos - right*hw + face_up*hh)]
me.from_pydata(verts, [], [[0,1,2,3]]); me.update()
uv = me.uv_layers.new(name="UV")
for i, (u, v) in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv = (u, v)
plate = bpy.data.objects.new("CS_Nameplate", me); scene.collection.objects.link(plate)
me.materials.append(mat)
print("[PLATE] nameplate placed at", tuple(round(v,3) for v in pos))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE,"factory_v10_PC.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(BASE,"factory_v10_PC.fbx"))
for ob in list(scene.objects):
    if ob.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(ob, do_unlink=True)
    if ob.name.startswith(('TS1_','TS2_','TS5_','TSF_','PP1_','PP2_','PP3_')): ob.hide_render=True
scene.world = bpy.data.worlds.new("W"); scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.012,0.014,0.018,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.5
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.device='CPU'
bpy.ops.object.camera_add(location=(0.30,-0.42,0.16)); cam=bpy.context.object; scene.camera=cam
d=mathutils.Vector((0.20,-0.20,0.06))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=832; scene.render.resolution_y=624
scene.render.filepath=os.path.join(BASE,"console_closeup.png")
bpy.ops.render.render(write_still=True)
print("plate render done")

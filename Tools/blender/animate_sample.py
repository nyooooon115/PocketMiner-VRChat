import bpy, math, os
SRC = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC/factory_PC.blend")
OUT = os.path.expanduser("~/workspace/PocketMiner-VRChat/Reports/sample/factory_sample.mp4")
bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene
# remove render leftovers from build (old camera/light are fine, we add our own cam)
for o in list(scene.objects):
    if o.type == 'CAMERA':
        bpy.data.objects.remove(o, do_unlink=True)

scene.frame_start, scene.frame_end = 1, 72
scene.render.fps = 24

# Animation: rollers spin, ores travel along belt, drill bobs
for name, o in bpy.data.objects.items():
    if name.startswith("Roller"):
        o.rotation_euler[1] = 0; o.keyframe_insert("rotation_euler", index=1, frame=1)
        o.rotation_euler[1] = math.radians(720); o.keyframe_insert("rotation_euler", index=1, frame=72)
    if name.startswith("Ore"):
        x0 = o.location.x
        o.keyframe_insert("location", index=0, frame=1)
        o.location.x = x0 + 0.20; o.keyframe_insert("location", index=0, frame=72)
    if name == "Drill":
        z0 = o.location.z
        for f, dz in [(1,0.0),(18,-0.008),(36,0.0),(54,-0.008),(72,0.0)]:
            o.location.z = z0 + dz; o.keyframe_insert("location", index=2, frame=f)

# Camera orbit with track-to
bpy.ops.object.empty_add(location=(0,0,0.02)); target = bpy.context.object; target.name="CamTarget"
bpy.ops.object.camera_add(); cam = bpy.context.object; scene.camera = cam
con = cam.constraints.new('TRACK_TO'); con.target = target; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
R=0.52; H=0.34
for i, ang in enumerate([0,90,180,270,360]):
    f = 1 + i*18 if i<4 else 72
    a = math.radians(ang)
    cam.location = (R*math.sin(a), -R*math.cos(a), H)
    cam.keyframe_insert("location", frame=min(f,72))
# lights for workbench/studio look
bpy.ops.object.light_add(type='AREA', location=(0.4,0.3,0.6)); bpy.context.object.data.energy=600; bpy.context.object.scale=(0.6,0.6,0.6)

scene.render.engine = 'CYCLES'  # Workbench/EEVEE need libEGL which this VM lacks; Cycles CPU works headless
scene.cycles.samples = 8
scene.cycles.device = 'CPU'
scene.render.resolution_x, scene.render.resolution_y = 512, 288
scene.render.image_settings.file_format = 'PNG'
import os as _os
_os.makedirs(_os.path.dirname(OUT), exist_ok=True)
scene.render.filepath = _os.path.join(_os.path.dirname(OUT), "frame_")
bpy.ops.render.render(animation=True)
print("frames rendered to", os.path.dirname(OUT))

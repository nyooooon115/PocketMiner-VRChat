import bpy, os, mathutils
BASE = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
OUT = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/Quest")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(BASE,"factory_v11_PC.blend"))
scene = bpy.context.scene
# ---- palette materials ----
def solid(name, color, rough=0.45, metallic=0.4, emission=None, es=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metallic
    if emission: b.inputs["Emission Color"].default_value=(*emission,1); b.inputs["Emission Strength"].default_value=es
    return m
PAL = {
 "Q_Gunmetal": solid("Q_Gunmetal",(0.16,0.17,0.19),0.4,0.8),
 "Q_Dark": solid("Q_Dark",(0.05,0.05,0.06),0.5,0.6),
 "Q_Accent": solid("Q_Accent",(0.95,0.45,0.05),0.4,0.4),
 "Q_Glow": solid("Q_Glow",(0.0,0.3,0.35),0.3,0.1,emission=(0.0,0.9,1.0),es=1.5),
 "Q_White": solid("Q_White",(0.88,0.90,0.93),0.25,0.2),
 "Q_Copper": solid("Q_Copper",(0.65,0.35,0.15),0.35,0.9),
 "Q_Gold": solid("Q_Gold",(0.90,0.65,0.15),0.28,0.95),
 "Q_Wood": solid("Q_Wood",(0.45,0.32,0.18),0.8,0.0),
 "Q_Red": solid("Q_Red",(0.75,0.08,0.05),0.35,0.2),
 "Q_Green": solid("Q_Green",(0.10,0.65,0.25),0.35,0.2,emission=(0.05,0.5,0.15),es=0.7),
 "Q_Yellow": solid("Q_Yellow",(0.90,0.70,0.10),0.35,0.2),
 "Q_Ice": solid("Q_Ice",(0.62,0.82,0.92),0.15,0.05,emission=(0.25,0.45,0.6),es=0.8),
 "Q_Rust": solid("Q_Rust",(0.32,0.15,0.09),0.95,0.0),
}
# digit strip material (shared)
strip = bpy.data.images.load(os.path.normpath(os.path.join(BASE,"..","..","Materials/digits_strip.png")))
qm = bpy.data.materials.new("Q_Digits"); qm.use_nodes=True
bsdf = qm.node_tree.nodes["Principled BSDF"]
tex = qm.node_tree.nodes.new("ShaderNodeTexImage"); tex.image=strip; tex.interpolation='Closest'
qm.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
qm.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value=0.85
PAL["Q_Digits"]=qm
def base_color(m):
    if m and m.use_nodes:
        b=m.node_tree.nodes.get("Principled BSDF")
        if b: return tuple(b.inputs["Base Color"].default_value[:3])
    return (0.2,0.2,0.2)
def has_texture(m):
    return m and m.use_nodes and any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes)
def pick(m):
    n = m.name if m else ""
    if "Digit" in n: return PAL["Q_Digits"]
    if has_texture(m):
        if "floor" in n.lower(): return m
        if "PanelTex" in n: return m
        if "belt" in n.lower(): return m
        return PAL["Q_Wood"]  # crate etc textures -> wood solid on Quest
    if "Glow" in n or "Cyan" in n or "SegOn" in n or "Gem" in n or "FurnaceGlow" in n: return PAL["Q_Glow"]
    if "Ice" in n: return PAL["Q_Ice"]
    if "Gold" in n or "Brass" in n: return PAL["Q_Gold"]
    if "Copper" in n: return PAL["Q_Copper"]
    if "Rust" in n or "Rock" in n: return PAL["Q_Rust"]
    if "Red" in n or "EStop" in n: return PAL["Q_Red"]
    if "Green" in n: return PAL["Q_Green"]
    if "Yellow" in n: return PAL["Q_Yellow"]
    if "White" in n or "Future" in n: return PAL["Q_White"]
    r,g,b = base_color(m)
    mx, mn = max(r,g,b), min(r,g,b)
    if mx < 0.10: return PAL["Q_Dark"]
    if mx < 0.30 and mx-mn < 0.06: return PAL["Q_Gunmetal"]
    if b > r*1.4 and b > 0.3: return PAL["Q_Ice"]
    if r > 0.5 and g < 0.25 and b < 0.15: return PAL["Q_Rust"] if g < 0.18 else PAL["Q_Accent"]
    if r > 0.55 and 0.25 < g < 0.55: return PAL["Q_Wood"] if b < 0.2 else PAL["Q_Accent"]
    if r > 0.7 and g > 0.5: return PAL["Q_Gold"]
    return PAL["Q_Gunmetal"]
# ---- remove micro details ----
kill = ("PQ_BaseRivet","_Screw","CS_Tick","FBolt","_Bolt")
removed = 0
for o in list(scene.objects):
    if o.type=='MESH' and any(k in o.name for k in kill):
        bpy.data.objects.remove(o, do_unlink=True); removed += 1
# ---- remap materials + decimate ----
def tris(o):
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh()
    t=sum(len(p.vertices)-2 for p in me.polygons); ev.to_mesh_clear(); return t
decimated = 0
for o in scene.objects:
    if o.type != 'MESH': continue
    for i, m in enumerate(o.data.materials):
        if m: o.data.materials[i] = pick(m)
    t = tris(o)
    if t > 700:
        mod = o.modifiers.new("dec","DECIMATE"); mod.ratio = 0.55
        bpy.context.view_layer.objects.active = o
        try: bpy.ops.object.modifier_apply(modifier="dec"); decimated += 1
        except Exception: o.modifiers.remove(mod)
    elif t > 300:
        mod = o.modifiers.new("dec","DECIMATE"); mod.ratio = 0.75
        bpy.context.view_layer.objects.active = o
        try: bpy.ops.object.modifier_apply(modifier="dec"); decimated += 1
        except Exception: o.modifiers.remove(mod)
total = sum(tris(o) for o in scene.objects if o.type=='MESH')
mats = sorted({m.name for o in scene.objects if o.type=='MESH' for m in o.data.materials if m})
print(f"[QUEST] removed micro parts={removed}, decimated={decimated}, total tris={total}, materials={len(mats)} {mats}")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"factory_Quest.blend"))
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,"factory_Quest.fbx"))
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o, do_unlink=True)
    if o.name.startswith(('TS1_','TS2_','TS5_','TSF_','PP1_','PP2_','PP3_')): o.hide_render=True
scene.world=bpy.data.worlds.new("W"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.012,0.014,0.018,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=0.5
bpy.ops.object.light_add(type='AREA', location=(0.45,0.35,0.65)); bpy.context.object.data.energy=400; bpy.context.object.scale=(0.7,0.7,0.7)
bpy.ops.object.light_add(type='POINT', location=(-0.3,-0.3,0.3)); bpy.context.object.data.energy=8
scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.device='CPU'
bpy.ops.object.camera_add(location=(0.60,-0.66,0.47)); cam=bpy.context.object; scene.camera=cam
d=mathutils.Vector((0,0,0.03))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=832; scene.render.resolution_y=624
scene.render.filepath=os.path.join(OUT,"factory_quest_full.png")
bpy.ops.render.render(write_still=True)
print("quest render done")

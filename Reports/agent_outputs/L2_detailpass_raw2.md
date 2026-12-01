# L2 detail pass script retry (compact, 16k)
- role: L2-detailpass / model: claude-sonnet-5-5
- tokens: in 2020 / out 12942 / est $0.133460

```python
import bpy, os, math, random
from mathutils import Vector
from mathutils.geometry import interpolate_bezier

Z = 0.012  # floor top
D = os.path.expanduser('~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC')
bpy.ops.wm.open_mainfile(filepath=D + '/factory_v3_PC.blend')

def M(n, c=None, e=0, r=.5):
    m = bpy.data.materials.get(n)
    if m or c is None: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for k, v in {'Base Color': c, 'Roughness': r, 'Emission Color': c if e else (0, 0, 0, 1), 'Emission Strength': e}.items(): b.inputs[k].default_value = v
    return m

for n in 'Gunmetal DarkMetal WarningOrange Copper Brass ScreenCyan FurnaceGlow HazardTex RockOre CrystalOre'.split(): M(n, (.5, .5, .5, 1))
for n, c, e in [('GOLD', (1, .7, .1, 1), 0), ('SILVER', (.8, .8, .85, 1), 0), ('RED', (.8, .05, .03, 1), 0), ('CYAN_EMIT', (0, .9, 1, 1), 4),
                ('FURNACE_EMIT', (1, .35, .05, 1), 6), ('RUBBER', (.02, .02, .02, 1), 0), ('BEACON', (1, .5, 0, 1), 0)]: M(n, c, e)

def fin(o, n, m, rot=False):
    o.name = 'Q_' + n; o.data.name = 'Q_' + n
    bpy.ops.object.transform_apply(location=False, rotation=rot, scale=True)
    o.data.materials.append(M(m)); return o

def box(n, loc, s, m):  # loc z = bottom (spec z)
    x, y, z = loc
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + Z + s[2] / 2)); o = bpy.context.object; o.scale = s
    return fin(o, n, m)

def cyl(n, loc, r, h, m, v=8):  # loc z = bottom
    x, y, z = loc
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=(x, y, z + Z + h / 2))
    return fin(bpy.context.object, n, m)

def ico(n, loc, r, m, s=(1, 1, 1)):  # loc z = center
    x, y, z = loc
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r, location=(x, y, z + Z)); o = bpy.context.object; o.scale = s
    return fin(o, n, m)

def pln(n, loc, s, m, rx=0):  # loc z = center
    x, y, z = loc
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z + Z)); o = bpy.context.object
    o.scale = (s[0], s[1], 1); o.rotation_euler = (rx, 0, 0)
    return fin(o, n, m, True)

def cable(n, pts, m, z=0.016):
    P = [Vector((x, y, z)) for x, y in pts]
    cu = bpy.data.curves.new('Q_' + n, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = 0.0035; cu.bevel_resolution = 0; cu.resolution_u = 6; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(P) - 1)
    for i, (b, p) in enumerate(zip(sp.bezier_points, P)):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]) / 6
        b.handle_left_type = b.handle_right_type = 'FREE'; b.co = p; b.handle_left = p - t; b.handle_right = p + t
    bp = sp.bezier_points; dense = []
    for a, b in zip(bp, bp[1:]): dense += interpolate_bezier(a.co, a.handle_right, b.handle_left, b.co, 16)[:-1]
    dense.append(bp[-1].co.copy())
    cu.materials.append(M(m))
    o = bpy.data.objects.new('Q_' + n, cu); bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    res = []; nxt = 0; L = 0   # clamp samples every 0.06
    for a, b in zip(dense, dense[1:]):
        l = (b - a).length
        while l and nxt <= L + l:
            res.append((a + (b - a) * ((nxt - L) / l), math.atan2(b.y - a.y, b.x - a.x))); nxt += 0.06
        L += l
    return res

# footprints (cx,cy,w,h) -- assumed from cable endpoints
FP = {'miner': (-0.19, 0.09, 0.08, 0.08), 'smelter': (0.21, 0.085, 0.08, 0.07), 'gen': (0.16, -0.11, 0.08, 0.08)}
CL, CW, CTOP, CY = 0.22, 0.03, 0.03, -0.01   # conveyor length/width/top/y
GEN_TOP = 0.05

# P1 plate-edge bolts (assumed)
for i, x in enumerate([-0.24, -0.12, 0, 0.12, 0.24]):
    for sy in (-1, 1): cyl(f'bolt{i}_{sy}', (x, sy * 0.205, 0), 0.003, 0.002, 'Gunmetal', 6)
# P2 plate edge trim (assumed)
for sy in (-1, 1): box(f'trimY{sy}', (0, sy * 0.218, 0), (0.60, 0.004, 0.004), 'DarkMetal')
for sx in (-1, 1): box(f'trimX{sx}', (sx * 0.298, 0, 0), (0.004, 0.44, 0.004), 'DarkMetal')
# P3 light poles
for sx in (-1, 1):
    for sy in (-1, 1):
        cyl(f'pole{sx}{sy}', (sx * .29, sy * .21, 0), 0.003, 0.05, 'DarkMetal')
        cyl(f'lamp{sx}{sy}', (sx * .29, sy * .21, 0.05), 0.005, 0.006, 'CYAN_EMIT')
# P4 cables + P5 clamps
for n, pts, m in [('C1', [(.19, -.07), (.24, -.04), (.24, .03), (.21, .05)], 'WarningOrange'),
                  ('C2', [(.14, -.10), (.08, -.06), (.04, -.045)], 'RUBBER'),
                  ('C3', [(.13, -.15), (-.02, -.17), (-.14, -.02), (-.17, .06)], 'RUBBER')]:
    for i, (p, a) in enumerate(cable(n, pts, m)):
        box(f'clamp_{n}_{i}', (p.x, p.y, 0), (0.012, 0.008, 0.004), 'Gunmetal').rotation_euler.z = a + math.pi / 2
# P6 conveyor side lines
for sy in (-1, 1): box(f'cline{sy}', (0, CY + sy * (CW / 2 + 0.001), CTOP - 0.005), (CL, 0.002, 0.002), 'CYAN_EMIT')
# P7 ore on belt
for i, x in enumerate([-.09, -.045, 0, .045, .09]):
    ico(f'beltore{i}', (x, CY, CTOP + 0.008 * 0.7), 0.008, 'RockOre' if i % 2 else 'CrystalOre', (1, .8, .7))
# P8 ore pile
random.seed(7)
for i in range(12):
    r = random.uniform(.006, .012); a = random.uniform(0, 6.283); d = 0.025 * math.sqrt(random.random())
    ico(f'pile{i}', (-.11 + d * math.cos(a), .035 + d * math.sin(a), r * .6), r, 'CrystalOre' if random.random() < .6 else 'RockOre')
# P9 furnace glow
sx_, sy_, sw, sh = FP['smelter']
pln('furnaceglow', (sx_, sy_ - sh / 2 - 0.001, 0.03), (0.05, 0.03), 'FURNACE_EMIT', math.pi / 2)
# P10 ingot pallet
px, py = 0.05, 0.19
for j in (-1, 0, 1): box(f'skid{j}', (px, py + j * 0.021, 0), (0.07, 0.008, 0.006), 'DarkMetal')
box('pallet', (px, py, 0.006), (0.07, 0.05, 0.008), 'DarkMetal')
k = 0
for lv in range(2):
    for i in range(4):
        o = box(f'ingot{k}', (px - 0.0255 + i * 0.017, py, 0.014 + lv * 0.005), (0.016, 0.007, 0.005), 'GOLD' if k % 2 else 'SILVER')
        for v in o.data.vertices:
            if v.co.z > 0: v.co.x *= 0.7
        k += 1
# P11 fire extinguisher
cyl('extinguisher', (0.295, 0.02, 0), 0.007, 0.03, 'RED'); box('ext_nozzle', (0.295, 0.02, 0.03), (0.004, 0.004, 0.008), 'RED')
# P12 beacon
gx, gy = FP['gen'][:2]
cyl('beacon', (gx, gy, GEN_TOP), 0.008, 0.012, 'BEACON')
pln('beacon_refl', (gx, gy, GEN_TOP + 0.006), (0.012, 0.01), 'BEACON', math.pi / 2)
# P13 floor markings (thin boxes, 0.015 outside footprints)
lw = 0.006
for k_, (cx, cy, w, h) in FP.items():
    ox = w / 2 + 0.015 + lw / 2; oy = h / 2 + 0.015 + lw / 2
    for s in (-1, 1):
        box(f'mk_{k_}_x{s}', (cx + s * ox, cy, 0), (lw, 2 * oy + lw, 0.001), 'WarningOrange')
        box(f'mk_{k_}_y{s}', (cx, cy + s * oy, 0), (2 * ox + lw, lw, 0.001), 'WarningOrange')
# P14 cable tray (U section)
box('tray_bot', (0, 0.215, 0), (0.40, 0.02, 0.001), 'Gunmetal')
for s in (-1, 1): box(f'tray_wall{s}', (0, 0.215 + s * 0.0095, 0), (0.40, 0.001, 0.008), 'Gunmetal')
# P15 drone pad
hx, hy = -0.19, -0.13
cyl('pad', (hx, hy, 0), 0.035, 0.002, 'DarkMetal', 16)
cyl('pad_ring', (hx, hy, 0.002), 0.035, 0.0005, 'CYAN_EMIT', 16)
cyl('pad_inner', (hx, hy, 0.002), 0.033, 0.0006, 'DarkMetal', 16)
for n, dx, sx2, sy2 in [('hl', -0.01, 0.004, 0.026), ('hr', 0.01, 0.004, 0.026), ('hm', 0, 0.016, 0.004)]:
    box('H_' + n, (hx + dx, hy, 0.0026), (sx2, sy2, 0.0004), 'CYAN_EMIT')

# stats + save + export
n = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
print(f'TRIS: {n}')
bpy.ops.wm.save_as_mainfile(filepath=D + '/factory_v4_PC.blend')
bpy.ops.export_scene.fbx(filepath=D + '/factory_v4_PC.fbx')
```

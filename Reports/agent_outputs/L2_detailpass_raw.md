# L2 detail pass script from Opus spec
- role: L2-detailpass / model: claude-sonnet-5-5
- tokens: in 1975 / out 8000 / est $0.083950

```python
import bpy
import bmesh
import math
import os
import random
from mathutils import Matrix, Vector

# ----------------------------------------------------------------------------
# Paths / open
# ----------------------------------------------------------------------------
folder = os.path.expanduser("~/workspace/PocketMiner-VRChat/Assets/PocketMiner/Models/PC")
src = os.path.join(folder, "factory_v3_PC.blend")
dst_blend = os.path.join(folder, "factory_v4_PC.blend")
dst_fbx = os.path.join(folder, "factory_v4_PC.fbx")

bpy.ops.wm.open_mainfile(filepath=src)
scene = bpy.context.scene
coll = scene.collection

FZ = 0.012  # floor / plate top
C

import bpy
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24
bpy.ops.import_scene.gltf(filepath=str(Path('Changjiang.glb').resolve()))
m=[o for o in s.objects if o.type=='MESH']
cam,=[o for o in s.objects if o.type=='CAMERA']
faces=sum(len(o.data.polygons) for o in m)
print(len(m),'instances',faces,'faces',flush=True)
assert faces>3000000 and len(m)>1800
s.frame_set(0);a=cam.matrix_world.translation.copy()
s.frame_set(3600);b=cam.matrix_world.translation.copy()
s.frame_set(7200);c=cam.matrix_world.translation.copy()
assert (b-a).length>140 and (c-a).length>6000
print('Blender OK',a,b,c)

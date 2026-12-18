import bpy, sys, os, mathutils
path = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
print("FILE", os.path.basename(path))
meshes=[o for o in bpy.data.objects if o.type=='MESH']
tot=0; mn=mathutils.Vector((1e9,)*3); mx=-mn
for o in meshes:
    n=len(o.data.polygons); tot+=n
    for c in o.bound_box:
        w=o.matrix_world@mathutils.Vector(c); mn=mathutils.Vector(map(min,mn,w)); mx=mathutils.Vector(map(max,mx,w))
    print(f"  mesh {o.name} faces={n} mats={[m.name for m in o.data.materials if m]} parent={o.parent.name if o.parent else None}")
print("  TOTAL faces", tot, "bbox", tuple(round(v,3) for v in mn), tuple(round(v,3) for v in mx))
print("  armatures", [ (o.name,len(o.data.bones)) for o in bpy.data.objects if o.type=='ARMATURE'])
print("  actions", [(a.name, tuple(a.frame_range)) for a in bpy.data.actions])
print("  shapekeys", [k.name for k in bpy.data.shape_keys])
print("  images", [(i.name, tuple(i.size)) for i in bpy.data.images])

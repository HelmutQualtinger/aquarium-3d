import bpy, sys, os, mathutils
a=sys.argv[sys.argv.index('--')+1:]
src,dst,target=a[0],a[1],int(a[2]); texmax=int(a[3]) if len(a)>3 else 2048
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
# drop tiny helper meshes (cube bases etc.)
meshes=[o for o in bpy.data.objects if o.type=='MESH']
big=max(len(o.data.polygons) for o in meshes)
for o in meshes:
    if len(o.data.polygons)<50 and big>1000: bpy.data.objects.remove(o)
meshes=[o for o in bpy.data.objects if o.type=='MESH']
print("color attrs", [ (o.name,[c.name for c in o.data.color_attributes]) for o in meshes][:3])
# apply transforms, join
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
    bpy.context.view_layer.objects.active=o
    mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=mw
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.join()
ob=bpy.context.view_layer.objects.active
for o in list(bpy.data.objects):
    if o!=ob: bpy.data.objects.remove(o)
# normalize: center xz, bottom at 0 (blender z-up), longest side=1
bb=[ob.matrix_world@mathutils.Vector(c) for c in ob.bound_box]
mn=mathutils.Vector([min(v[i] for v in bb) for i in range(3)]); mx=mathutils.Vector([max(v[i] for v in bb) for i in range(3)])
size=max(mx-mn); c=(mn+mx)/2
ob.data.transform(mathutils.Matrix.Scale(1/size,4)@mathutils.Matrix.Translation(-mathutils.Vector((c.x,c.y,mn.z))))
# weld coincident vertices (e.g. disconnected triangle-soup exports) before decimating
before_v=len(ob.data.vertices)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=1e-5)
bpy.ops.object.mode_set(mode='OBJECT')
print("WELDED verts", before_v, "->", len(ob.data.vertices))
n=len(ob.data.polygons)
if n>target:
    m=ob.modifiers.new('d','DECIMATE'); m.ratio=target/n
    bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.shade_smooth()
for img in bpy.data.images:
    if img.size[0]>texmax: img.scale(texmax,texmax)
print("RESULT faces",len(ob.data.polygons),"dims",tuple(round(d,3) for d in ob.dimensions))
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_image_format='JPEG',export_jpeg_quality=85,use_selection=False)

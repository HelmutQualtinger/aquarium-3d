import bpy, sys, math, mathutils
src,out=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
for o in list(bpy.data.objects):
    if o.name=='Icosphere': bpy.data.objects.remove(o)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.color_type='TEXTURE'; sc.render.resolution_x=600; sc.render.resolution_y=300
dg=bpy.context.evaluated_depsgraph_get()
pts=[o.matrix_world@mathutils.Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box]
mn=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); mx=mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
c=(mn+mx)/2; s=max(mx-mn)*1.3
print("BBOX",tuple(round(v,4) for v in mn),tuple(round(v,4) for v in mx))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=s
for k,(d,rot) in {'px':((1,0,0),(math.pi/2,0,math.pi/2)),'nz_top':((0,0,1),(0,0,0)),'ny':((0,-1,0),(math.pi/2,0,0))}.items():
    cam.location=c+mathutils.Vector(d)*s*3; cam.rotation_euler=rot
    sc.render.filepath=f"{out}_{k}.png"; bpy.ops.render.render(write_still=True)

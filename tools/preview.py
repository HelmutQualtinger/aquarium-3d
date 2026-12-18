import bpy, sys, math, mathutils
src,out=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'
sc.display.shading.color_type='TEXTURE'; sc.display.shading.light='STUDIO'
sc.render.resolution_x=sc.render.resolution_y=400
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type='ORTHO'; cam.data.ortho_scale=1.2
views={'top':((0.0,0,3),(0,0,0)),'front':((0,-3,0.3),(math.pi/2,0,0)),'side':((3,0,0.3),(math.pi/2,0,math.pi/2))}
for k,(loc,rot) in views.items():
    cam.location=loc; cam.rotation_euler=rot
    sc.render.filepath=f"{out}_{k}.png"; bpy.ops.render.render(write_still=True)

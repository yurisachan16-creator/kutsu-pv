import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]; out, a, b = argv[0], int(argv[1]), int(argv[2])
sc = bpy.context.scene; sc.frame_start, sc.frame_end = a, b
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
sc.render.filepath = os.path.join(out, "#####"); sc.render.use_overwrite = False; sc.render.use_placeholder = True
bpy.ops.render.render(animation=True)

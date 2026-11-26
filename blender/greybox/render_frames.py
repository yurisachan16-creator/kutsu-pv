import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]; out = argv[0]; frames = [int(x) for x in argv[1].split(",")]
sc = bpy.context.scene
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f{f:05d}.png"); bpy.ops.render.render(write_still=True)

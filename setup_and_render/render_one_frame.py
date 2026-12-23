"""render_one_frame.py - look into a Blender scene, or render ONE frame of it. Works on Windows and Mac.

Look only (never renders, needs no graphics card):
    python render_one_frame.py scene.blend --check
Render one frame with the scene's own settings:
    python render_one_frame.py scene.blend out.png --frame 24
Small quick test picture (quarter size, 16 samples):
    python render_one_frame.py scene.blend out.png --frame 24 --low

"python" is the one that has bpy installed (see SETUP.md). With the Blender app instead:
    <Blender program> -b --factory-startup -P render_one_frame.py -- scene.blend --check
The scene file itself is never changed or saved.
"""
import argparse, os, platform, sys, time

APPROVED = "Khronos PBR Neutral"


def arguments():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    p = argparse.ArgumentParser(prog="render_one_frame.py", description="Look into a Blender scene, or render one frame of it.")
    p.add_argument("blend", help="the .blend file")
    p.add_argument("out", nargs="?", help="picture to write, ending in .png")
    p.add_argument("--check", action="store_true", help="only list what is in the scene; no render")
    p.add_argument("--frame", type=int, help="frame number (default: the frame the scene was saved on)")
    p.add_argument("--low", action="store_true", help="quick test: quarter size, 16 samples")
    p.add_argument("--samples", type=int, help="use this many samples")
    p.add_argument("--cpu", action="store_true", help="use the processor when there is no usable graphics card (very slow)")
    p.add_argument("--overwrite", action="store_true", help="allow replacing an existing picture")
    p.add_argument("--allow-missing", action="store_true", help="render although pictures are missing (they come out magenta)")
    x = p.parse_args(a)
    if not x.check:
        if not x.out: p.error("give a picture file to write, or use --check")
        if not x.out.lower().endswith(".png"): p.error("the picture file must end in .png")
        if os.path.exists(x.out) and not x.overwrite: p.error(f"{x.out} exists already (use --overwrite to replace it)")
    return x


def missing(bpy):
    """pictures and linked files that this computer cannot open. For an image sequence only the current file is looked up."""
    r = []
    for i in bpy.data.images:
        if i.source not in ("FILE", "SEQUENCE", "MOVIE", "TILED") or i.packed_file or len(i.packed_files): continue
        p = bpy.path.abspath(i.filepath, library=i.library)
        if i.source == "TILED": p = p.replace("<UDIM>", str(i.tiles[0].number))
        if not os.path.isfile(p): r.append(("not used" if not i.users else i.source.lower(), i.name, i.filepath))
    for l in bpy.data.libraries:
        if not os.path.isfile(bpy.path.abspath(l.filepath)): r.append(("linked file", l.name, l.filepath))
    return r


def describe(bpy, sc):
    r, v = sc.render, sc.view_settings; out = lambda k, t: print(f"  {k:<16}{t}")
    w, h = r.resolution_x * r.resolution_percentage // 100, r.resolution_y * r.resolution_percentage // 100
    out("engine", r.engine)
    if r.engine == "CYCLES":
        c = sc.cycles
        out("samples", f"{c.samples}  (noise limit {c.adaptive_threshold:.3f})" if c.use_adaptive_sampling else c.samples)
        out("denoiser", f"{c.denoiser}, on the graphics card: {getattr(c, 'denoising_use_gpu', 'unknown')}" if c.use_denoising else "off")
        out("light bounces", c.max_bounces)
        out("light tree", "on" if c.use_light_tree else "OFF (rejected: changes the light on faces)")
    out("size", f"{w} x {h}  ({r.resolution_percentage}% of {r.resolution_x} x {r.resolution_y})")
    out("frames", f"{sc.frame_start} to {sc.frame_end}  (saved on frame {sc.frame_current})")
    out("speed", f"{r.fps / r.fps_base:g} frames per second")
    out("camera", f"{sc.camera.name}, lens {sc.camera.data.lens:.1f} mm" if sc.camera else "MISSING - the scene cannot be rendered")
    out("colour view", f"{v.view_transform}, exposure {v.exposure:g}, gamma {v.gamma:g}")
    if (v.view_transform, v.exposure, v.gamma) != (APPROVED, 0, 1): out("", f"WARNING: differs from the approved look ({APPROVED}, 0, 1)")
    out("objects", len(sc.objects))
    out("file version", f"Blender {bpy.data.version[0]}.{bpy.data.version[1]} (format {bpy.data.version[2]}), opened with {bpy.app.version_string}")
    m = missing(bpy); n = [x for x in m if x[0] != "not used"]
    out("missing files", len(n) or "none")
    for k, a, b in m: print(f"    - {a} ({k}): {b}")
    return n


def graphics_card(bpy):
    """switch on the graphics card (NVIDIA: OptiX, Mac: Metal). Returns the names of the cards in use"""
    kind = "METAL" if platform.system() == "Darwin" else "OPTIX"; p = bpy.context.preferences.addons["cycles"].preferences
    try: p.compute_device_type = kind
    except TypeError: return []
    p.get_devices(); on = []
    for d in p.devices:
        d.use = d.type == kind
        if d.use: on.append(d.name)
    return on


def main():
    x = arguments(); blend = os.path.abspath(x.blend)
    if not os.path.isfile(blend): sys.exit(f"MISSING scene file: {blend}")
    if os.path.getsize(blend) < 1000: sys.exit("This file is only a small text pointer. Run  git lfs pull  first." if b"git-lfs" in open(blend, "rb").read() else "This file is too small to be a scene.")
    try: import bpy
    except ImportError: sys.exit("bpy is not installed in this Python. See SETUP.md, or run this with the Blender app.")
    t = time.time(); bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False); sc = bpy.context.scene
    print(f"\n{os.path.basename(blend)}  (opened in {time.time() - t:.1f} s)")
    if x.frame is not None: sc.frame_set(x.frame)
    gone = describe(bpy, sc)
    if x.check:
        print("  NOTHING was rendered." ); return 1 if gone or not sc.camera else 0
    if not sc.camera: sys.exit("No camera in the scene.")
    if gone and not x.allow_missing: sys.exit("Pictures are missing, they would come out magenta. Repair the paths, or use --allow-missing.")
    r = sc.render
    if x.low: r.resolution_percentage = 25
    if r.engine == "CYCLES":
        c = sc.cycles; c.samples = x.samples or (16 if x.low else c.samples); cards = graphics_card(bpy)
        if cards: c.device = "GPU"; c.denoising_use_gpu = True; print("  rendering on", ", ".join(cards))
        elif x.cpu: c.device = "CPU"; print("  rendering on the processor, this is slow")
        else: sys.exit("No usable graphics card found. Use --cpu to render on the processor (very slow).")
    r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
    r.use_file_extension = False; r.filepath = os.path.abspath(x.out); os.makedirs(os.path.dirname(r.filepath), exist_ok=True)
    t = time.time(); bpy.ops.render.render(write_still=True)
    if not os.path.isfile(r.filepath): sys.exit("The render ended without a picture.")
    print(f"  saved {r.filepath}  ({time.time() - t:.1f} s). This is the raw picture; the colour finish comes later.")
    return 0


if __name__ == "__main__": sys.exit(main())

"""Peirce Hall photo-matched / close-up / cutaway renders (Cycles CPU). Never saves the .blend.

usage (through the wrapper, ABSOLUTE paths):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building peirce_hall -- <ABS blend> \
     --python <ABS>/audit/peirce_hall/second_pass/tools/render_peirce.py -- <ABS outdir> <view,view|all> \
     [--samples 48] [--scale 1.0] [--cutaway x|y|z]
Views are defined in VIEWS below (camera position in asset-local metres, compass heading, pitch, focal).
Photo-matched views take their aspect / focal from the photo (loaded only to read its size).
"""
import bpy
import json
import math
import os
import sys

argv = sys.argv[sys.argv.index("--") + 1:]
OUTDIR, VIEWSEL = argv[0], argv[1]
opt = {"--samples": "48", "--scale": "1.0", "--cutaway": ""}
for i, a in enumerate(argv):
    if a in opt and i + 1 < len(argv):
        opt[a] = argv[i + 1]
SAMPLES, SCALE, CUT = int(opt["--samples"]), float(opt["--scale"]), opt["--cutaway"]
WC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
P1 = os.path.join(WC, "research", "second_pass", "buildings", "peirce_hall", "sources", "purdue_events_facade_2022.jpg")
SV = os.path.join(WC, "research", "second_pass", "buildings", "stanley_coulter_hall", "sources",
                  "streetview_northwest_context_2017.png")
# photo pixel sizes, used when a photo is not on disk (sparse checkout drops other buildings' folders); values are
# the sizes these files had when the views were set up (r01 meta: focal/res)
PHOTO_SIZE = {P1: (478, 310), SV: (1280, 720)}

# name: (x, y, z, heading_deg, pitch_deg, focal_mm or ("px", f_px, photo), (w, h) or None, sun_az, sun_el)
VIEWS = {
    "p1_match": (-47.3, 3.6, 1.6, 90.0, 2.0, ("px", 414.0, P1), None, 235.0, 48.0),
    "sv_match": (58.6, 31.6, 2.5, 240.0, 12.0, ("px", 469.0, SV), None, 150.0, 55.0),
    "west_eye_wide": (-40.0, 2.0, 1.6, 90.0, 6.0, 24.0, (1600, 1000), 235.0, 45.0),
    "nw_eye": (-38.0, 30.0, 1.6, 132.0, 8.0, 26.0, (1600, 1000), 290.0, 30.0),
    "ne_eye": (40.0, 30.0, 1.6, 228.0, 8.0, 26.0, (1600, 1000), 70.0, 35.0),
    "se_eye": (38.0, -32.0, 1.6, 312.0, 8.0, 26.0, (1600, 1000), 160.0, 45.0),
    "sw_eye": (-36.0, -30.0, 1.6, 50.0, 8.0, 26.0, (1600, 1000), 220.0, 45.0),
    "cu_west_ground": (-25.5, 7.2, 1.5, 90.0, 4.0, 45.0, (1400, 1000), 235.0, 40.0),
    "cu_west_upper": (-29.0, 8.7, 1.6, 90.0, 27.0, 50.0, (1100, 1400), 235.0, 40.0),
    "cu_north_door": (-15.5, 20.0, 1.6, 188.0, 8.0, 32.0, (1400, 1000), 300.0, 25.0),
    "cu_low_zone": (-29.0, -9.4, 1.7, 90.0, 5.0, 32.0, (1400, 1000), 235.0, 40.0),
    "cu_east_upper": (28.0, 6.5, 1.7, 262.0, 24.0, 35.0, (1400, 1100), 100.0, 35.0),
    "cu_notch": (11.5, -24.0, 1.7, 2.0, 16.0, 22.0, (1400, 1100), 170.0, 50.0),
    "roof_oblique": (-36.0, -34.0, 32.0, 47.0, -33.0, 30.0, (1600, 1100), 220.0, 45.0),
    "cu_winge": (16.0, -9.3, 1.7, 270.0, 18.0, 28.0, (1400, 1100), 100.0, 35.0),
    "cut_x": (-34.0, 2.0, 6.0, 90.0, -3.0, 22.0, (1600, 1000), 235.0, 45.0),
    "cut_y": (0.0, 34.0, 6.0, 180.0, -3.0, 20.0, (1600, 1000), 300.0, 45.0),
    "cut_z": (0.0, -0.5, 60.0, 0.0, -89.9, 32.0, (1400, 1100), 220.0, 60.0),
}
CUT_HIDE = {"x": ["Peirce2 wall W", "Peirce2 openings W", "Peirce2 pale base band (P1)"],
            "y": ["Peirce2 wall N", "Peirce2 openings N", "Peirce2 pale base band (P1)"],
            "z": ["Peirce2 roof slab and membrane (LiDAR 10.81)", "Peirce2 roof units (LiDAR max-z cells)",
                  "Peirce2 roof units (LiDAR heights, 2018 and 2023 ortho positions)"]}

scene = bpy.context.scene
for ob in scene.objects:
    if ob.type == "LIGHT":
        ob.hide_render = True
if CUT:
    for n in CUT_HIDE[CUT]:
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = True

# ground, world, sun
me = bpy.data.meshes.new("PR_ground")
me.from_pydata([(-150, -150, -0.01), (150, -150, -0.01), (150, 150, -0.01), (-150, 150, -0.01)], [], [(0, 1, 2, 3)])
gm = bpy.data.materials.new("PR_ground_mat")
try:
    gm.use_nodes = True
except Exception:
    pass
bsdf = [n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]
if not bsdf:
    gm.node_tree.nodes.clear()
    _o = gm.node_tree.nodes.new("ShaderNodeOutputMaterial")
    _p = gm.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
    gm.node_tree.links.new(_p.outputs[0], _o.inputs["Surface"])
    bsdf = [_p]
if bsdf:
    bsdf[0].inputs["Base Color"].default_value = (0.30, 0.29, 0.27, 1.0)
    bsdf[0].inputs["Roughness"].default_value = 0.9
me.materials.append(gm)
g = bpy.data.objects.new("PR_ground", me)
scene.collection.objects.link(g)

world = bpy.data.worlds.new("PR_world")
try:
    world.use_nodes = True
except Exception:
    pass
bgs = [n for n in world.node_tree.nodes if n.type == "BACKGROUND"]
if not bgs:
    world.node_tree.nodes.clear()
    _wo = world.node_tree.nodes.new("ShaderNodeOutputWorld")
    _bg = world.node_tree.nodes.new("ShaderNodeBackground")
    world.node_tree.links.new(_bg.outputs[0], _wo.inputs["Surface"])
    bgs = [_bg]
bg = bgs[0]
bg.inputs["Color"].default_value = (0.46, 0.56, 0.72, 1.0)
bg.inputs["Strength"].default_value = 0.85
scene.world = world

sun_data = bpy.data.lights.new("PR_sun", "SUN")
sun_data.energy = 3.6
sun_data.angle = math.radians(0.6)
sun_data.color = (1.0, 0.97, 0.92)
sun = bpy.data.objects.new("PR_sun", sun_data)
scene.collection.objects.link(sun)

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
try:
    scene.cycles.use_denoising = True
except Exception:
    pass
scene.cycles.transparent_max_bounces = 24
scene.render.image_settings.file_format = "PNG"
try:
    # Standard (as sp_render): the brick albedo was set from P1 sRGB samples, so the sRGB transform is the faithful
    # inverse (AgX shifted the brick toward pink-brown in the r01 pre-review renders)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
except Exception:
    pass

cam_data = bpy.data.cameras.new("PR_cam")
cam_data.sensor_fit = "HORIZONTAL"
cam_data.sensor_width = 36.0
cam_data.clip_start = 0.1
cam_data.clip_end = 1000.0
cam = bpy.data.objects.new("PR_cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

os.makedirs(OUTDIR, exist_ok=True)
meta = {"blend": bpy.data.filepath, "samples": SAMPLES, "cutaway": CUT, "views": {}}
names = list(VIEWS) if VIEWSEL == "all" else VIEWSEL.split(",")
for name in names:
    x, y, z, hd, pt, foc, res, saz, sel = VIEWS[name]
    if isinstance(foc, tuple):
        if os.path.exists(foc[2]):
            img = bpy.data.images.load(foc[2], check_existing=True)
            w, h = img.size
            bpy.data.images.remove(img)
        else:
            w, h = PHOTO_SIZE[foc[2]]
        focal = foc[1] / w * 36.0
        k = 1400.0 / max(w, h)
        res = (int(round(w * k)), int(round(h * k)))
    else:
        focal = foc
    cam.location = (x, y, z)
    cam.rotation_euler = (math.radians(90.0 + pt), 0.0, math.radians(-hd))
    cam_data.lens = focal
    # sun: light travels away from compass azimuth saz at elevation sel
    sun.rotation_euler = (math.radians(90.0 - sel), 0.0, math.radians(180.0 - saz))
    scene.render.resolution_x = int(res[0] * SCALE)
    scene.render.resolution_y = int(res[1] * SCALE)
    scene.render.resolution_percentage = 100
    scene.render.filepath = os.path.join(OUTDIR, name + (("_cut" + CUT) if CUT else "") + ".png")
    bpy.ops.render.render(write_still=True)
    meta["views"][name] = {"cam": [x, y, z], "heading": hd, "pitch": pt, "focal_mm": round(focal, 3),
                           "res": [scene.render.resolution_x, scene.render.resolution_y], "sun_az": saz, "sun_el": sel}
    print("PR_RENDERED", name)
with open(os.path.join(OUTDIR, "render_peirce_meta%s.json" % (("_cut" + CUT) if CUT else "")), "w") as f:
    json.dump(meta, f, indent=1)

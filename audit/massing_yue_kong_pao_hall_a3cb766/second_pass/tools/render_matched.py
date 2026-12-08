# Matched-view and close-up renders for massing_yue_kong_pao_hall_a3cb766 (Cycles CPU; never saves the .blend).
# run: python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_yue_kong_pao_hall_a3cb766 -- \
#        <ABS asset.blend> --python <ABS this file> -- <ABS out_dir> [--views a,b] [--scale 1.0] [--samples 16]
#   or: -- --python <ABS this file> -- <ABS out_dir> --blend <ABS asset.blend>   (opens the asset itself)
# Photo-matched cameras: m_p1, m_p4 and m_ptf01 are fitted to hand-picked photo points by tools/cam_fit.py
# (camera_fit/camera_fit.json; m_p4 and m_ptf01 also use the fitted lens shift sx/sy; m_ptf01 is the
# m_ptf01_aspect record from tools/ptf_sw/ptf_aspect_record.py, rendered for the un-squeezed reference image);
# the other positions/headings/lenses are my estimates from the photos + GIS (modeler_measurements.md);
# estimated renders are framed a little wider than the photos and cropped in the pair sheets.
import bpy, sys, os, json, math
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0])
opts = {"--views": "all", "--scale": "1.0", "--samples": "16", "--blend": ""}
i = 1
while i < len(argv):
    opts[argv[i]] = argv[i + 1]
    i += 2
SCALE, SAMPLES = float(opts["--scale"]), int(opts["--samples"])
os.makedirs(OUT, exist_ok=True)
if opts["--blend"]:                       # optional: open the asset here (waits up to 10 min for a queued build)
    import time
    for _ in range(60):
        if os.path.exists(opts["--blend"]):
            break
        time.sleep(10)
    bpy.ops.wm.open_mainfile(filepath=opts["--blend"])
    print("OPENED", opts["--blend"])

T = math.radians(-1.968)
CT, ST = math.cos(T), math.sin(T)


def UV(u, v, z):
    """Building grid (u, v, z) -> campus-local point (same frame as the builder)."""
    return Vector((14.0 + CT * u - ST * v, -570.0 + ST * u + CT * v, z))


scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = -0.2
scene.render.image_settings.file_format = "PNG"
world = bpy.data.worlds.new("RM_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.62, 0.72, 0.86, 1)
bg.inputs["Strength"].default_value = 0.8
scene.world = world
sun_d = bpy.data.lights.new("RM_Sun", "SUN")
sun_d.angle = math.radians(3.0)
sun = bpy.data.objects.new("RM_Sun", sun_d)
scene.collection.objects.link(sun)
gme = bpy.data.meshes.new("RM_Ground")
c0, gs = Vector((60.0, -540.0, 0.0)), 250.0
gme.from_pydata([(c0.x - gs, c0.y - gs, -0.005), (c0.x + gs, c0.y - gs, -0.005), (c0.x + gs, c0.y + gs, -0.005),
                 (c0.x - gs, c0.y + gs, -0.005)], [], [(0, 1, 2, 3)])
gm = bpy.data.materials.new("RM_Ground")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.36, 0.36, 0.35, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
gme.materials.append(gm)
scene.collection.objects.link(bpy.data.objects.new("RM_Ground", gme))
cam_d = bpy.data.cameras.new("RM_Cam")
cam = bpy.data.objects.new("RM_Cam", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam


def set_sun(az_deg, el_deg, energy=2.6):
    """az: compass bearing the light comes FROM (0 = north, 90 = east)."""
    az, el = math.radians(az_deg), math.radians(el_deg)
    d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sun_d.energy = energy


def setup(res, lens):
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = int(round(100 * SCALE))
    cam_d.sensor_fit = "HORIZONTAL"
    cam_d.sensor_width = 36.0
    cam_d.lens = lens
    cam_d.shift_x = cam_d.shift_y = 0.0
    cam_d.clip_start = 0.05
    cam_d.clip_end = 800.0


def heading(loc, hdg, pitch, roll=0.0):
    """Camera at loc looking along compass heading hdg (deg, 0 = north), pitched up by pitch, rolled by roll (deg).
    Same convention as tools/cam_fit.py: R = Rz(-hdg) Rx(90 + pitch) Rz(roll)."""
    cam.location = loc
    R = (Matrix.Rotation(math.radians(-hdg), 4, "Z") @ Matrix.Rotation(math.radians(90 + pitch), 4, "X")
         @ Matrix.Rotation(math.radians(roll), 4, "Z"))
    cam.rotation_euler = R.to_euler("XYZ")


def look(loc, target):
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()


VIEWS = {
    # photo-matched (estimates): name: (res, lens, loc, heading, pitch, sun az, sun el, reference photo)
    "m_rea01": ((1380, 900), 24.0, Vector((53.0, -592.0, 1.6)), 14.0, 9.0, 200, 50, "rea_gallery1"),
    "m_p1": ((1600, 1064), 14.38, Vector((41.148, -582.066, 2.193)), 38.705, 9.21, 215, 45, "P1_south_plaza"),
    "m_frp01": ((1200, 939), 22.0, Vector((1.0, -564.0, 1.6)), 48.0, 10.0, 230, 40, "frp_cpa_vpac_01"),
    "m_ptf01": ((2170, 833), 27.163, Vector((-14.880, -574.013, 1.252)), 57.423, 0.0, 250, 25, "PTF_p01_unsqueezed"),
    "m_p3": ((1600, 821), 20.0, Vector((114.0, -581.0, 1.6)), 325.0, 7.0, 160, 40, "P3_commons_pano"),
    "m_p4": ((1170, 565), 60.594, Vector((-4.910, -582.174, 1.374)), 81.060, 0.0, 175, 50, "P4_rueff_banner"),
}
ROLL = {"m_p1": 1.408}          # fitted views only (deg)
SHIFT = {"m_p4": (-0.243, 0.228), "m_ptf01": (-0.0407, 0.1201)}  # fitted lens shift (Blender shift_x, shift_y)
FITTED = {"m_p1": "camera_fit/camera_fit.json, rms 1.8 px on 20 bay points",
          "m_p4": "camera_fit/camera_fit.json, rms 1.8 px on 20 points (bay tops, brick top, joint crossings)",
          "m_ptf01": "camera_fit/camera_fit.json m_ptf01_aspect: pinhole + horizontal pixel aspect 0.737 fitted to "
                     "26 SW-wall points (rms 1.5 px), 5 west-face points (<= 5 px) and box A's 2 siding vanishing "
                     "points; rendered un-squeezed (2170 x 833) to match camera_fit/PTF_p01_unsqueezed.jpg"}
CLOSE = {
    # name: (res, lens, camera loc, target, sun az, sun el)
    "c_plaza_bays": ((1500, 1000), 30.0, UV(45.7, -16.0, 1.6), UV(45.7, 5.5, 5.5), 200, 50),
    "c_vestibule_w": ((1500, 1000), 30.0, UV(27.0, -6.0, 1.6), UV(33.0, 4.0, 2.0), 200, 50),
    "c_lettering": ((1500, 700), 55.0, UV(45.7, -14.0, 1.6), UV(45.7, 6.0, 10.85), 200, 50),
    "c_w_side_bays": ((1500, 1000), 28.0, UV(12.0, -9.0, 1.6), UV(20.2, 6.0, 3.0), 215, 45),
    "c_e_side_bays": ((1500, 1000), 28.0, UV(79.5, -9.0, 1.6), UV(71.3, 6.0, 3.0), 160, 45),
    "c_sw_wall_tower": ((1500, 1000), 26.0, UV(-12.0, 6.0, 1.6), UV(4.0, 22.0, 6.0), 240, 35),
    "c_se_wall_niches": ((1500, 1000), 28.0, UV(100.0, 4.0, 1.6), UV(86.0, 14.0, 5.5), 140, 40),
    "c_north_canopy": ((1500, 1000), 24.0, UV(2.0, 76.0, 1.6), UV(28.0, 56.0, 3.5), 300, 25),
    "c_east_dock": ((1500, 1000), 24.0, UV(104.0, 78.0, 1.6), UV(80.0, 58.0, 4.0), 60, 30),
    "c_upper_se_oblique": ((1500, 1000), 30.0, UV(118.0, -30.0, 32.0), UV(62.0, 30.0, 16.0), 200, 50),
}
names = list(VIEWS) + list(CLOSE) if opts["--views"] == "all" else opts["--views"].split(",")
meta = {"engine": "CYCLES", "device": "CPU", "samples": SAMPLES, "scale": SCALE,
        "note": "photo-matched camera poses: see each view's 'camera' field (fitted or estimate)", "views": {}}
for nm in names:
    if nm in VIEWS:
        res, lens, loc, hdg, pitch, saz, sel, ref = VIEWS[nm]
        setup(res, lens)
        heading(loc, hdg, pitch, ROLL.get(nm, 0.0))
        cam_d.shift_x, cam_d.shift_y = SHIFT.get(nm, (0.0, 0.0))
    else:
        res, lens, loc, tgt, saz, sel = CLOSE[nm]
        ref = None
        setup(res, lens)
        look(loc, tgt)
    set_sun(saz, sel)
    scene.render.filepath = os.path.join(OUT, nm + ".png")
    bpy.ops.render.render(write_still=True)
    meta["views"][nm] = {"reference": ref, "location": [round(c, 3) for c in cam.location],
                         "rotation_euler_deg": [round(math.degrees(a), 3) for a in cam.rotation_euler],
                         "lens_mm": lens, "sensor_mm": 36.0, "resolution": list(res), "sun_az_el": [saz, sel],
                         "shift_xy": [round(cam_d.shift_x, 3), round(cam_d.shift_y, 3)],
                         "camera": ("fitted: " + FITTED[nm]) if nm in FITTED else ("estimate" if ref else "close-up")}
    print("RENDERED", nm)
with open(os.path.join(OUT, "matched_render_meta.json"), "w") as f:
    json.dump(meta, f, indent=1)

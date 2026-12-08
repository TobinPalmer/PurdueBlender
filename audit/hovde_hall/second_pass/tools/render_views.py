"""Hovde Hall second-pass review renders (Cycles CPU only; never saves the asset).

blender -b <asset.blend> --python render_views.py -- <out_dir> [--views a,b] [--groups matched,interior,...]
        [--scale 1.0] [--samples-ext 48] [--samples-int 128] [--quick]
        [--skip-existing] [--meta-only] [--order interior,cutaway,glazing,matched]
  --skip-existing  keep a view whose jpg is complete (JPEG start and end markers) and newer than the asset file;
                   its record is copied from the old render_meta.json (same asset sha) or rebuilt from the same
                   settings, and marked "reused_from_earlier_run"
  --meta-only      never render: only write records for the views kept by --skip-existing (short express-lane job)
  render_meta.json is rewritten after every view, so a killed run keeps the records of the views it finished.
Groups:
  matched   cameras of the registered reference photos (viewpoint_log.json / reference_index.json)
  interior  eye-level views of the lobby, stair hall, President's office, Trustees' Room, corridor, office
  cutaway   plan cuts 1.5 m above each floor and two vertical sections (camera clipping + a render-only
            area light at the cut, so the cut rooms are lit; nothing is changed in the asset)
  glazing   eye-level close-ups of the front windows and the portico doors
Writes <out_dir>/<view>.jpg (JPEG q92) and <out_dir>/render_meta.json.
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time

import bpy
from mathutils import Matrix, Vector

U = (-0.6334, 0.7738)
V = (0.7738, 0.6334)
WC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
SRC = "audit/hovde_hall/second_pass/sources/"
SV = "research/second_pass/buildings/hovde_hall/sources/"
HU = math.degrees(math.atan2(U[0], U[1])) % 360  # bearing of +u (NW), 320.7
HV = math.degrees(math.atan2(V[0], V[1])) % 360  # bearing of +v (NE front), 50.7


def W(u, v, z):
    return Vector((u * U[0] + v * V[0], u * U[1] + v * V[1], z))


def XY(x, y, z):
    return Vector((x, y, z))


def aim(p, q):
    d = q - p
    return math.degrees(math.atan2(d.x, d.y)) % 360, math.degrees(math.atan2(d.z, math.hypot(d.x, d.y)))


def look(name, group, p, q, fov, res=(1280, 800), mode="day", note=""):
    h, pt = aim(p, q)
    return dict(name=name, group=group, loc=p, heading=h, pitch=pt, fov=fov, res=res, mode=mode, note=note)


U3, V3, Z3 = Vector((U[0], U[1], 0.0)), Vector((V[0], V[1], 0.0)), Vector((0.0, 0.0, 1.0))
F = (0.02, 3.99, 7.97, 11.60)
VIEWS = [
    # ---- matched reference views (camera from the reference metadata; heading = bearing of the view axis)
    dict(name="m_herzog02", group="matched", loc=W(19.47, 62.0, 1.6), heading=230.7, pitch=0.0,
         fov=("h", 2 * math.degrees(math.atan(1920 / 4440))), res=(1200, 800), ref=SRC + "herzog_2016_02.jpg",
         shift=(0.0, 0.17),
         note="Herzog 2016 02 (CC BY 4.0): portico axis, 48 m, f about 4300-4580 px at 3840 px; level camera with "
              "a vertical lens shift (the photo keeps verticals parallel and has the horizon below the centre)"),
    dict(name="m_herzog01", group="matched", loc=W(30.03, 60.67, 1.6), heading=222.0, pitch=0.0,
         fov=("lens", 34.0), res=(1200, 800), ref=SRC + "herzog_2016_01.jpg", shift=(0.0, 0.14),
         note="Herzog 2016 01, 34 mm FF; level camera with a vertical lens shift (verticals parallel in the photo)"),
    # r02: the three Street View cameras are least-squares fits (fitcam.py, pitch fixed to the capture tilt) to 13-17
    # hand-picked photo points on known model faces (pilaster / bay centres, corners, window heads and sills); render
    # at the screenshot size 1280x720 so the comparison sheets can overlay photo and render 1:1
    dict(name="m_rear2019", group="matched", loc=XY(-13.46, -43.59, 2.43), heading=28.67, pitch=-1.18,
         fov=("v", 75.24), res=(1280, 720), ref=SV + "streetview_southeast_rear_oblique_2019.png",
         note="Street View 2019, 75y 88.82t; camera fitted to 17 points, rms 5.2 px"),
    dict(name="m_se2017", group="matched", loc=XY(45.10, -12.22, 2.5), heading=301.14, pitch=12.0,
         fov=("v", 90.0), res=(1280, 720), ref=SV + "streetview_front_southeast_oblique_2017.png",
         note="Street View 2017, 90y 102t; camera fitted to 13 points (height and fov fixed), rms 2.9 px"),
    dict(name="m_nw2009", group="matched", loc=XY(-76.31, 34.92, 2.5), heading=102.05, pitch=10.0,
         fov=("v", 75.55), res=(1280, 720), ref=SV + "streetview_northwest_rear_oblique_2009.png",
         note="Street View 2009, 75y 100t; camera fitted to 16 points (height fixed), rms 4.2 px"),
    dict(name="m_tyler2013", group="matched", loc=XY(11.05, 36.34, 1.6), heading=225.7, pitch=15.0,
         fov=("v", 90.0), ref=SV + "maps_front_stairs_tyler_2013.png",
         note="user photosphere 2013, 90y 105t; the photosphere heading (155.98) is not georeferenced, so the camera "
              "is aimed along the portico axis as the reference shows (bearing 225.7 from the camera position)"),
    look("m_e601", "matched", W(-45.0, 55.0, 1.7), W(5.0, 5.0, 8.0), ("h", 52.0), res=(1200, 900),
         note="approximate camera of e-Archives pbuildings/601 from the SE front (analysis only, not composited); "
              "aimed so the whole front from the SE pavilion to the portico is in frame"),
    dict(name="m_e603", group="matched", loc=W(27.0, 24.0, 3.0), heading=170.0, pitch=2.0, fov=("h", 62.0),
         res=(1200, 900), note="approximate camera of e-Archives pbuildings/603 (analysis only, not composited)"),
    look("m_e604", "matched", W(85.0, 25.0, 1.7), W(50.0, 2.0, 7.0), ("h", 52.0), res=(1200, 900),
         note="approximate camera of e-Archives pbuildings/604 from the NW front (analysis only, not composited); "
              "aimed at the NW end face so the end face and the front are in frame"),
    # ---- interiors (eye height 1.6 above the floor)
    look("i_lobby_front", "interior", W(19.48, 1.7, F[1] + 1.6), W(19.48, 10.7, F[1] + 2.4), ("h", 84.0),
         mode="int", note="F01 lobby toward the front doors: seal, coffers, chandeliers, portraits"),
    look("i_lobby_axis", "interior", W(24.9, 9.6, F[1] + 1.6), W(15.0, 3.5, F[1] + 1.2), ("h", 84.0), mode="int",
         note="F01 lobby diagonal toward the SE wall and the cross corridor"),
    look("i_stair_hall", "interior", W(19.48, 0.6, F[1] + 1.6), W(19.48, -9.0, F[1] + 3.2), ("h", 80.0),
         mode="int", note="imperial stair from the F01 cross corridor"),
    look("i_stair_gallery", "interior", W(16.4, -3.6, F[2] + 1.6), W(22.5, -8.6, F[1] + 2.6), ("h", 84.0),
         mode="int", note="stair hall from the SE F02 gallery: NW return flight and gallery, landing, rear windows"),
    look("i_presidents", "interior", W(15.95, 1.6, F[2] + 1.6), W(21.6, 9.6, F[2] + 0.9), ("h", 84.0),
         mode="int", note="President's office from the anteroom door: desk, flags, bookcase, sofa"),
    look("i_presidents_rev", "interior", W(22.9, 10.2, F[2] + 1.6), W(17.0, 1.4, F[2] + 1.0), ("h", 84.0),
         mode="int", note="President's office toward the fireplace wall"),
    look("i_presidents_w", "interior", W(23.0, 3.2, F[2] + 1.6), W(15.6, 8.6, F[2] + 1.3), ("h", 80.0),
         mode="int", note="President's office toward the SE side wall: credenza, painting, desk, Purdue flag"),
    look("i_trustees", "interior", W(38.4, 4.89, F[2] + 1.6), W(26.0, 4.89, F[2] + 1.0), ("h", 72.0),
         mode="int", note="Trustees' Room along the table (cf. e-Archives pada/197)"),
    look("i_trustees_rev", "interior", W(26.5, 1.8, F[2] + 1.6), W(38.0, 7.6, F[2] + 1.0), ("h", 84.0),
         mode="int", note="Trustees' Room from the SE door-wall corner toward the windows and the NW end wall "
                          "(lectern corner, screens on the NW end wall)"),
    look("i_trustees_p196", "interior", W(38.3, 2.4, F[2] + 1.75), W(26.0, 5.6, F[2] + 1.1), ("h", 72.0),
         mode="int", note="Trustees' Room from the NW end, corridor-side corner, toward the SE door wall "
                          "(cf. e-Archives pada/196: windows on the left)"),
    look("i_f02_hall", "interior", W(37.5, -0.6, F[2] + 1.6), W(24.0, 0.4, F[2] + 1.5), ("h", 70.0), mode="int",
         note="NW wing F02 corridor toward the central block: past-president portraits on the front-room wall"),
    look("i_corridor", "interior", W(-13.6, -0.4, F[2] + 1.6), W(12.0, -0.4, F[2] + 1.3), ("h", 70.0), mode="int",
         note="SE wing F02 corridor"),
    look("i_office", "interior", W(0.6, 1.5, F[1] + 1.6), W(5.0, 8.58, F[1] + 1.2), ("h", 84.0), mode="int",
         note="typical F01 front office (SE wing)"),
    look("i_sec_stair", "interior", W(-2.6, -2.4, F[0] + 1.6), W(-1.6, -9.6, F[0] + 2.9), ("h", 80.0), mode="int",
         note="SE secondary stair from G: first flight to the half landing and the raised rear-wing door"),
    # r02 interior views of the rooms added after the r01 review (all estimates except the HOVD 200 reception)
    look("i_recep_photo", "interior", W(7.21, -0.25, F[2] + 1.45), W(7.955, 5.407, F[2] - 0.40), ("h", 53.0),
         res=(900, 1200), mode="int", note="HOVD 200 reception through the glazed entry, camera set to match the 2026 "
                                          "photo oep_aed_hovd_200_2026.jpg (portrait, about 26 mm equivalent; eye "
                                          "1.45 m, about 1.35 m from the glass, pitch -18 deg, yaw 7.5 deg left, "
                                          "estimated from the threshold, chair-leg and wall-line positions)"),
    look("i_end_bay", "interior", W(-6.0, -0.45, F[0] + 1.6), W(-15.0, -0.4, F[0] + 1.3), ("h", 70.0), mode="int",
         note="SE wing G corridor toward the end bay and the twin end-face doors; oak wainscot (estimates)"),
    look("i_foyer_elev", "interior", W(-11.6, -0.5, F[0] + 1.6), W(-8.6, -4.2, F[0] + 1.2), ("h", 80.0), mode="int",
         note="SE wing G: HOVD7 foyer off the corridor with the elevator doors on its side wall (estimate)"),
    look("i_restroom", "interior", W(1.5, -2.5, F[0] + 1.6), W(2.0, -9.0, F[0] + 0.9), ("h", 84.0), mode="int",
         note="SE wing G men's restroom from the door: stalls, vanity, urinals, rear window (estimate)"),
    look("i_bridge_door", "interior", W(18.1, -6.2, F[1] + 1.6), W(19.48, -10.35, F[1] + 1.3), ("h", 74.0),
         mode="int", note="F01 stair hall central promenade under the landing: glazed Elliott Hall bridge double doorway"),
    look("i_g_side_stair", "interior", W(14.2, -0.4, F[0] + 1.6), W(14.18, -8.0, F[0] + 2.6), ("h", 70.0),
         mode="int", note="G cross corridor: SE G-F01 side stair rising toward the rear (estimate)"),
    # ---- glazing close-ups
    look("g_wing_windows", "glazing", W(3.0, 15.5, 1.7), W(5.5, 9.18, 6.5), ("h", 52.0),
         note="SE wing front windows, G-F02"),
    look("g_portico_doors", "glazing", W(16.5, 17.0, 5.6), W(19.48, 11.0, 6.0), ("h", 64.0),
         note="portico back wall: F01 doors and F02 windows"),
    look("g_rear_entrance", "glazing", W(6.0, -19.5, 1.7), W(-1.2, -10.0, 3.0), ("h", 60.0),
         note="SE rear wing: raised stair-bay door on the half landing, side flight with brick cheek wall"),
    look("g_rear_projection", "glazing", W(12.0, -31.0, 1.7), W(19.48, -11.07, 11.5), ("h", 56.0),
         note="rear central projection from the rear (SE side): F01-F03 window strips with brick spandrels, attic "
              "windows in the frieze, pilasters, pediment with oculus (the Elliott Hall connector is not part of "
              "this asset, so the ground storey it hides is exposed)"),
    look("g_portico_side", "glazing", W(4.0, 18.5, 1.7), W(12.68, 11.3, 7.5), ("h", 60.0),
         note="SE side return of the portico: anta, side door, loggia openings, entablature return"),
]
for lv, z in zip(("G", "F01", "F02", "F03"), F):
    VIEWS.append(dict(name="c_plan_" + lv, group="cutaway", loc=W(19.48, 2.5, 60.0), heading=HV, pitch=-90.0,
                      ortho=76.0, clip=60.0 - (z + 1.5), res=(1600, 660), cut=("plan", z + 1.5), mode="cut",
                      note="plan cut %.2f m above floor %s (front NE at the top, NW at the left)" % (1.5, lv)))
VIEWS.append(dict(name="c_section_long", group="cutaway", loc=W(19.48, -60.0, 10.0), heading=HV, pitch=0.0,
                  ortho=76.0, clip=64.0, res=(1600, 520), cut=("long", 4.0), mode="cut",
                  note="long section at v = 4.0 seen from the rear (front rooms: offices, lobby, President's "
                       "office, Trustees' Room)"))
VIEWS.append(dict(name="c_section_cross", group="cutaway", loc=W(-40.0, 1.0, 10.0), heading=HU, pitch=0.0,
                  ortho=42.0, clip=59.3, res=(1300, 680), cut=("cross", 19.3), mode="cut",
                  note="cross section at u = 19.3 seen from the SE (lobby, President's office, stair hall, portico)"))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def mat(name, col, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    return m


def setup(sc):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 8
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "AgX"
    except Exception:
        sc.view_settings.view_transform = "Filmic"
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    w = bpy.data.worlds.new("RV_World")
    if w.node_tree is None:
        w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.56, 0.68, 0.86, 1.0)
    bg.inputs[1].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    sun = bpy.data.objects.new("RV_Sun", bpy.data.lights.new("RV_Sun", "SUN"))
    sun.data.energy = 4.0
    sun.data.angle = math.radians(1.5)
    sc.collection.objects.link(sun)
    me = bpy.data.meshes.new("RV_Ground")
    s = 900.0
    me.from_pydata([(-s, -s, -0.005), (s, -s, -0.005), (s, s, -0.005), (-s, s, -0.005)], [], [(0, 1, 2, 3)])
    me.materials.append(mat("RV_Ground", (0.20, 0.23, 0.16, 1.0)))
    g = bpy.data.objects.new("RV_Ground", me)
    sc.collection.objects.link(g)
    return bg, sun


def area(sc, name, centre, xdir, ydir, sx, sy, energy):
    """Render-only area light emitting along -(xdir x ydir); invisible to the camera."""
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y, ld.energy = sx, sy, energy
    ob = bpy.data.objects.new(name, ld)
    zd = xdir.cross(ydir)
    m = Matrix((xdir, ydir, zd)).transposed().to_4x4()
    m.translation = centre
    ob.matrix_world = m
    try:
        ob.visible_camera = False
    except Exception:
        pass
    sc.collection.objects.link(ob)
    return ob


def camera(sc, v):
    cd = bpy.data.cameras.new("RV_" + v["name"])
    ob = bpy.data.objects.new("RV_" + v["name"], cd)
    sc.collection.objects.link(ob)
    cd.sensor_width, cd.sensor_height = 36.0, 24.0
    if v.get("ortho"):
        cd.type = "ORTHO"
        cd.ortho_scale = v["ortho"]
    else:
        kind, val = v["fov"]
        if kind == "v":
            cd.sensor_fit = "VERTICAL"
            cd.angle_y = math.radians(val)
        elif kind == "h":
            cd.sensor_fit = "HORIZONTAL"
            cd.angle_x = math.radians(val)
        else:
            cd.sensor_fit = "HORIZONTAL"
            cd.lens = val
    cd.shift_x, cd.shift_y = v.get("shift", (0.0, 0.0))
    cd.clip_start = v.get("clip", 0.05)
    cd.clip_end = 3000.0
    ob.location = v["loc"]
    ob.rotation_euler = (math.radians(90.0 + v["pitch"]), 0.0, math.radians(-v["heading"]))
    return ob


def ref_size(rel):
    p = os.path.join(WC, rel)
    if not os.path.isfile(p):
        return None
    img = bpy.data.images.load(p, check_existing=False)
    sz = tuple(img.size)
    bpy.data.images.remove(img)
    return sz


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--views", default="")
    ap.add_argument("--groups", default="")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--samples-ext", type=int, default=48)
    ap.add_argument("--samples-int", type=int, default=128)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--meta-only", action="store_true")
    ap.add_argument("--order", default="")
    o = ap.parse_args(a)
    if o.meta_only:
        o.skip_existing = True
    os.makedirs(o.out, exist_ok=True)
    sc = bpy.context.scene
    bg, sun = setup(sc)
    vt_int = sc.view_settings.view_transform
    sel = [v for v in VIEWS if (not o.views or v["name"] in o.views.split(","))
           and (not o.groups or v["group"] in o.groups.split(","))]
    if o.order:
        go = o.order.split(",")
        sel.sort(key=lambda v: go.index(v["group"]) if v["group"] in go else len(go))
    meta = {"asset": bpy.data.filepath, "asset_sha256": sha256(bpy.data.filepath), "blender": bpy.app.version_string,
            "engine": "CYCLES", "device": "CPU", "view_transform": "per view (views[].view_transform)",
            "denoiser": "OpenImageDenoise", "frames": "camera loc in local xyz (m); heading = compass bearing",
            "views": []}
    mp = os.path.join(o.out, "render_meta.json")
    old = {}
    if os.path.isfile(mp) and (o.views or o.groups or o.skip_existing):
        with open(mp, encoding="utf-8") as f:
            om = json.load(f)
        if om.get("asset_sha256") == meta["asset_sha256"]:
            old = {r["name"]: r for r in om.get("views", [])}
    asset_mtime = os.path.getmtime(bpy.data.filepath)

    def jpg_ok(p):
        if not os.path.isfile(p) or os.path.getsize(p) < 2000 or os.path.getmtime(p) <= asset_mtime:
            return False
        with open(p, "rb") as f:
            head = f.read(2)
            f.seek(-2, 2)
            return head == b"\xff\xd8" and f.read(2) == b"\xff\xd9"

    def flush():
        done = set(r["name"] for r in meta["views"])
        rec = dict(meta, views=[r for n, r in old.items() if n not in done] + meta["views"])
        with open(mp + ".tmp", "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=1)
        os.replace(mp + ".tmp", mp)

    for v in sel:
        t0 = time.time()
        path = os.path.join(o.out, v["name"] + ".jpg")
        reuse = o.skip_existing and jpg_ok(path)
        if o.meta_only and not reuse:
            print("RV %s skipped (no complete jpg; --meta-only never renders)" % v["name"], flush=True)
            continue
        res = v.get("res")
        if v.get("ref") and "res" not in v:
            sz = ref_size(v["ref"])
            res = (1280, int(round(1280 * sz[1] / sz[0]))) if sz else (1280, 720)
        res = res or (1280, 800)
        sc.render.resolution_x = max(64, int(res[0] * (0.4 if o.quick else o.scale)))
        sc.render.resolution_y = max(64, int(res[1] * (0.4 if o.quick else o.scale)))
        mode = v.get("mode", "day")
        sc.cycles.samples = 8 if o.quick else (o.samples_int if mode == "int" else o.samples_ext)
        if mode == "day":
            # r02: daylight views use the official sp_render tone settings (Standard view, exposure -0.4, sky 0.6,
            # sun 2.6) so brick and limestone keep their colour; AgX with sun 4.0 washed the red brick out to pink
            vt, ex, sky, se = "Standard", -0.4, 0.6, 2.6
        else:
            vt, ex, sky, se = vt_int, {"int": 0.6, "cut": 0.3}[mode], 1.0, 4.0
        sc.view_settings.view_transform = vt
        try:
            sc.view_settings.look = "None"
        except Exception:
            pass
        sc.view_settings.exposure = ex
        bg.inputs[1].default_value = sky
        sun.data.energy = se
        az = (v["heading"] + 180.0 + 38.0) % 360.0 if mode == "day" else 140.0
        el = math.radians(36.0)
        d = Vector((math.sin(math.radians(az)) * math.cos(el), math.cos(math.radians(az)) * math.cos(el),
                    math.sin(el)))
        sun.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        if not reuse:
            extra = []
            if v.get("cut"):
                kind, c = v["cut"]
                if kind == "plan":
                    extra.append(area(sc, "RV_CutLight", W(19.48, 2.5, c - 0.05), -U3, V3, 80.0, 34.0, 10000.0))
                elif kind == "long":
                    extra.append(area(sc, "RV_CutLight", W(19.48, c + 0.05, 10.0), -U3, Z3, 80.0, 26.0, 8000.0))
                else:
                    extra.append(area(sc, "RV_CutLight", W(c + 0.05, 1.0, 10.0), V3, Z3, 44.0, 26.0, 4500.0))
            cam = camera(sc, v)
            sc.camera = cam
            sc.render.filepath = path
            bpy.ops.render.render(write_still=True)
            for e in extra + [cam]:
                bpy.data.objects.remove(e, do_unlink=True)
        rec = {k: v[k] for k in ("name", "group", "heading", "pitch", "note") if k in v}
        rec.update(loc_xyz=[round(x, 2) for x in v["loc"]], fov=v.get("fov"), ortho=v.get("ortho"), shift=v.get("shift"),
                   clip_start=v.get("clip", 0.05), cut=v.get("cut"), ref=v.get("ref"), mode=mode,
                   res=[sc.render.resolution_x, sc.render.resolution_y], samples=sc.cycles.samples,
                   exposure=sc.view_settings.exposure, view_transform=vt, sky_strength=sky, sun_energy=se,
                   sun_azimuth=round(az, 1), file=os.path.basename(path),
                   seconds=round(time.time() - t0, 1))
        if reuse:
            rec = dict(old.get(v["name"]) or dict(rec, seconds=None), reused_from_earlier_run=True)
        meta["views"].append(rec)
        flush()
        print("RV %s %.0fs%s" % (v["name"], time.time() - t0, " (reused)" if reuse else ""), flush=True)
    flush()


main()

"""Second-pass review, verification, matched-angle exterior, 100%-native-lighting interior & cutaway renderer
for St. Thomas Aquinas Center (massing_st_thomas_aquinas_5535390).

Run from the repository root:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python audit/massing_st_thomas_aquinas_5535390/second_pass/render_st_thomas_review.py < /dev/null -- --rev r01 --res 960 --samples 20
"""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
ASSET_PATH = ROOT / "modular" / "buildings" / "massing_st_thomas_aquinas_5535390.blend"
COL_NAME = "Asset_massing_st_thomas_aquinas_5535390"


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--res", type=int, default=960)
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--only", default="all", choices=["all", "ext", "int", "plans"])
    return ap.parse_args(argv)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_asset():
    col = bpy.data.collections.get(COL_NAME)
    assert col is not None, f"Missing collection {COL_NAME}"
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    lights, cams, meshes, fonts = [], [], 0, 0
    for ob in col.all_objects:
        if ob.type == "LIGHT":
            lights.append(ob.name)
        elif ob.type == "CAMERA":
            cams.append(ob.name)
        elif ob.type in {"MESH", "CURVE", "FONT"}:
            if ob.type == "MESH":
                meshes += 1
            elif ob.type == "FONT":
                fonts += 1
            oe = ob.evaluated_get(dg)
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w))
                mx = Vector(map(max, mx, w))

    ext_imgs = [img.filepath for img in bpy.data.images if img.filepath and not img.packed_file]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]
    ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file]

    return {
        "asset_path": "modular/buildings/massing_st_thomas_aquinas_5535390.blend",
        "sha256": sha256_file(ASSET_PATH),
        "scene_name": bpy.context.scene.name,
        "collection": col.name,
        "total_objects": len(col.all_objects),
        "mesh_objects": meshes,
        "font_objects": fonts,
        "lights_in_asset": lights,
        "cameras_in_asset": cams,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "external_fonts": ext_fonts,
        "portable": len(ext_imgs) == 0 and len(ext_libs) == 0 and len(ext_fonts) == 0,
        "bounds_min": [round(x, 4) for x in mn],
        "bounds_max": [round(x, 4) for x in mx],
        "size_m": [round(x, 4) for x in (mx - mn)],
    }


def setup_render(scene, res, samples):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res
    scene.render.resolution_y = int(res * 0.72)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_world(scene, sun_elev_deg=34.0, sun_rot_deg=35.0, strength=0.16):
    w = bpy.data.worlds.new("ReviewWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plaza(scene):
    bpy.ops.mesh.primitive_plane_add(size=220.0, location=(1.5, -1.0, -0.02))
    pl = bpy.context.active_object
    pl.name = "_ReviewGroundPlaza"
    m = bpy.data.materials.new("_ReviewGroundMat")
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.31, 0.33, 0.28, 1.0)
    bs.inputs["Roughness"].default_value = 0.88
    pl.data.materials.append(m)
    return pl


def make_camera(scene, name, loc, target, lens=28.0, ortho_scale=None, clip_start=0.05):
    cam_data = bpy.data.cameras.new(name)
    cam_data.clip_start = clip_start
    cam_data.clip_end = 500.0
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return cam_obj


def render_view(scene, cam, out_path: Path, exposure=0.0, res_x=None, res_y=None):
    scene.camera = cam
    scene.view_settings.exposure = exposure
    if res_x and res_y:
        scene.render.resolution_x = res_x
        scene.render.resolution_y = res_y
    scene.render.filepath = str(out_path.resolve())
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED: {out_path.name}")


def render_bisected_cutaway(scene, plane_co, plane_no, cam, out_path: Path, exposure=0.1, res_x=960, res_y=960):
    """Exact 100%-reliable bmesh.ops.bisect_plane cutaway on temporary mesh copies."""
    col = bpy.data.collections[COL_NAME]
    saved_meshes = {}
    for ob in list(col.all_objects):
        if ob.type == "MESH":
            orig_me = ob.data
            saved_meshes[ob] = orig_me
            tmp_me = orig_me.copy()
            bm = bmesh.new()
            bm.from_mesh(tmp_me)
            mw = ob.matrix_world
            mw_inv = mw.inverted()
            bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            if geom:
                bmesh.ops.bisect_plane(
                    bm,
                    geom=geom,
                    plane_co=Vector(plane_co),
                    plane_no=Vector(plane_no),
                    clear_outer=True,
                    clear_inner=False,
                )
            bmesh.ops.transform(bm, matrix=mw_inv, verts=bm.verts)
            bm.to_mesh(tmp_me)
            bm.free()
            ob.data = tmp_me
        elif ob.type == "FONT":
            ob.hide_render = True

    render_view(scene, cam, out_path, exposure=exposure, res_x=res_x, res_y=res_y)

    for ob, orig_me in saved_meshes.items():
        tmp_me = ob.data
        ob.data = orig_me
        bpy.data.meshes.remove(tmp_me)
    for ob in col.all_objects:
        if ob.type == "FONT":
            ob.hide_render = False


def main():
    args = parse_args()
    rev_dir = ROOT / "audit" / "massing_st_thomas_aquinas_5535390" / "second_pass" / f"revision_{args.rev}"
    ext_dir = rev_dir / "renders"
    int_dir = rev_dir / "renders_interior"
    ext_dir.mkdir(parents=True, exist_ok=True)
    int_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene

    ver = verify_asset()
    ver_path = rev_dir / "verification.json"
    ver_path.write_text(json.dumps(ver, indent=2))
    print("VERIFICATION:", json.dumps(ver, indent=2))

    setup_render(scene, args.res, args.samples)
    # Crisp NE afternoon sun illuminating the signature North (Mitch Daniels Blvd) & East Sanctuary facades!
    setup_world(scene, sun_elev_deg=34.0, sun_rot_deg=35.0, strength=0.16)
    add_ground_plaza(scene)

    rx, ry = args.res, int(args.res * 0.72)

    # ------------------------------------------------------------------
    # 1. MATCHED-ANGLE EXTERIOR VIEWS (grounded directly in ST-S1..ST-S4)
    # ------------------------------------------------------------------
    if args.only in ("all", "ext"):
        ext_shots = [
            # Matched to ST-S1 (homeofpurdue_exterior_2020.jpg): North-East oblique along Mitch Daniels Blvd
            ("matched_north_homeofpurdue.png", (32.0, 56.0, 4.2), (-2.0, 26.5, 6.8), 32.0, 0.0),
            # Matched to ST-S2 (wbaa_exterior_2017.jpg): Close-up of North entrance steps, limestone slotted panel, lettering & bell tower!
            ("matched_north_wbaa_closeup.png", (16.5, 44.0, 2.2), (0.5, 29.0, 5.2), 34.0, 0.0),
            # Matched to ST-S3 (pinola_photo_2025-01-03.jpg): NW corner showing Marsteller St 3 limestone stained-glass windows, Mary statue & Bell Tower!
            ("matched_nw_pinola_corner.png", (-42.0, 44.0, 3.8), (-15.5, 19.0, 7.5), 34.0, 0.0),
            # East Sanctuary Apse oblique showing pitched brown shingle apse roof, altar-side stained glass & East clerestory!
            ("matched_east_sanctuary_apse.png", (48.0, 14.0, 8.5), (14.5, 11.35, 5.8), 36.0, 0.0),
            # South-West oblique showing South 2-story 2025 wing, glazed parking entrance & connector courtyard!
            ("matched_south_wing.png", (-34.0, -56.0, 7.2), (1.5, -22.0, 4.4), 34.0, 0.0),
            # High aerial matched to ST-S4 (indiana_2023_ortho_st_thomas_overlay.jpg)!
            ("matched_roof_aerial.png", (1.8, -1.0, 96.0), (1.8, -1.0, 4.0), 42.0, 0.0),
        ]
        for fname, loc, tgt, lens, exp in ext_shots:
            cam = make_camera(scene, fname, loc, tgt, lens=lens)
            render_view(scene, cam, ext_dir / fname, exposure=exp, res_x=rx, res_y=ry)
            bpy.data.objects.remove(cam, do_unlink=True)

    # ------------------------------------------------------------------
    # 2. 100%-NATIVE-LIGHTING WALKABLE INTERIOR PERSPECTIVES (ZERO studio lights!)
    # ------------------------------------------------------------------
    if args.only in ("all", "int"):
        setup_world(scene, sun_elev_deg=30.0, sun_rot_deg=240.0, strength=0.11)
        int_shots = [
            # Main Nave looking East toward the raised Granite Sanctuary, High Altar w/ relic sepulchre, Bible-Shrine ambo & Crucifix!
            ("int_sanctuary_east_altar.png", (1.2, 11.35, 1.95), (17.5, 11.35, 2.35), 24.0, 0.10),
            # From Sanctuary looking West across the semi-circular fan-shaped pews & 1950 heavy-timber truss nave!
            ("int_nave_from_altar.png", (15.0, 11.35, 2.10), (-11.0, 11.35, 3.20), 22.0, 0.12),
            # 1950 West Nave looking NW at the exposed heavy-timber A-frame trusses, 3-case Pipe Organ, Piano & 2026 Confessionals!
            ("int_west_nave_organ_trusses.png", (-5.5, 6.2, 1.85), (-14.8, 17.6, 3.40), 22.0, 0.12),
            # Baptistry octagonal granite font & timber-screened Blessed Sacrament Adoration Chapel!
            ("int_baptistry_adoration_chapel.png", (-3.5, 3.8, 1.75), (-13.5, -1.2, 1.25), 24.0, 0.15),
            # North Gather Space / Narthex showing slotted limestone window light, holy water fonts, welcome desk & oak sanctuary portals!
            ("int_north_gather_space.png", (-7.0, 26.8, 1.75), (4.5, 25.8, 2.15), 22.0, 0.15),
            # Level 1 Newman Hall fellowship social hall (round tables, Coffee-and-Donuts bar, lounge, warm pendants & smooth plaster!)
            ("int_newman_hall_fellowship.png", (-11.8, -30.5, 1.75), (3.8, -23.2, 1.50), 22.0, 0.18),
            # Level 1 St. Thomas Aquinas Library & quiet study lounge!
            ("int_library_study.png", (7.2, -31.8, 1.70), (14.2, -25.8, 1.35), 22.0, 0.18),
            # Level 1 Men's/Women's Tiled Restroom (raised walnut stalls, granite vanity, chrome faucets, framed mirror!)
            ("int_l1_restroom.png", (12.8, -22.2, 1.65), (8.2, -22.4, 1.25), 22.0, 0.18),
            # Level 2 Faith Formation Classroom & Dominican Pastoral Corridor!
            ("int_l2_classroom_office.png", (-13.2, -31.8, 5.45), (-7.2, -26.4, 5.15), 22.0, 0.18),
            # South Wing Switchback Stairwell (monolithic smooth painted-plaster soffits, full headroom, dense-baluster L2 guardrail & U-turn handrails!)
            ("int_south_stairwell.png", (-11.3, -22.4, 5.55), (-12.7, -17.5, 2.35), 22.0, 0.20),
        ]
        for fname, loc, tgt, lens, exp in int_shots:
            cam = make_camera(scene, fname, loc, tgt, lens=lens)
            render_view(scene, cam, int_dir / fname, exposure=exp, res_x=rx, res_y=ry)
            bpy.data.objects.remove(cam, do_unlink=True)

    # ------------------------------------------------------------------
    # 3. EXACT BISECTED ORTHOGRAPHIC FLOOR PLANS & E-W LITURGICAL SECTION
    # ------------------------------------------------------------------
    if args.only in ("all", "plans"):
        setup_world(scene, sun_elev_deg=55.0, sun_rot_deg=145.0, strength=0.14)

        # Level 1 Full Campus Plan Cutaway (Z = 2.65 m: Church Nave + Sanctuary + Gather Space + Connector + Newman Hall + Library + Restrooms!)
        cam_p1 = make_camera(scene, "PlanL1", (1.6, -1.0, 62.0), (1.6, -1.0, 0.0), ortho_scale=72.0)
        render_bisected_cutaway(scene, (0.0, 0.0, 2.65), (0.0, 0.0, 1.0), cam_p1, int_dir / "plan_level1_all.png", exposure=0.10, res_x=960, res_y=1120)
        bpy.data.objects.remove(cam_p1, do_unlink=True)

        # Level 2 South Wing + Upper Nave Cutaway (Z = 6.60 m: 4 Offices + 2 Classrooms + Conference Room + Open Stairwell + Upper Sanctuary!)
        cam_p2 = make_camera(scene, "PlanL2", (1.6, -24.2, 52.0), (1.6, -24.2, 4.0), ortho_scale=42.0)
        render_bisected_cutaway(scene, (0.0, 0.0, 6.60), (0.0, 0.0, 1.0), cam_p2, int_dir / "plan_level2_south_wing.png", exposure=0.10, res_x=960, res_y=760)
        bpy.data.objects.remove(cam_p2, do_unlink=True)

        # East-West Liturgical Section Cut at Y = 11.35 m looking North (+Y): 1950 Truss Nave -> 1964 Fan Nave -> East Sanctuary Altar & Pitched Apse!
        cam_sec = make_camera(scene, "SectionEW", (1.5, -26.0, 7.6), (1.5, 11.35, 7.6), ortho_scale=48.0)
        render_bisected_cutaway(scene, (0.0, 11.35, 0.0), (0.0, -1.0, 0.0), cam_sec, int_dir / "section_ew_sanctuary.png", exposure=0.12, res_x=1120, res_y=640)
        bpy.data.objects.remove(cam_sec, do_unlink=True)

    print("ST_THOMAS_REVIEW_COMPLETE")


if __name__ == "__main__":
    main()

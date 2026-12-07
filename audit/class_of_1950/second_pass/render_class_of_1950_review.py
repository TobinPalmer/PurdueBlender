"""Second-pass review, verification, matched-angle exterior, 100%-native-lighting interior & cutaway renderer for CL50.

Run from the repository root:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python audit/class_of_1950/second_pass/render_class_of_1950_review.py < /dev/null -- --rev r02 --samples 22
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
ASSET_PATH = ROOT / "modular" / "buildings" / "class_of_1950.blend"


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r02")
    ap.add_argument("--res", type=int, default=960)
    ap.add_argument("--samples", type=int, default=22)
    ap.add_argument("--only", default="all", choices=["all", "ext", "int", "plans"])
    return ap.parse_args(argv)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_asset():
    col = bpy.data.collections.get("Asset_class_of_1950")
    assert col is not None, "Missing collection Asset_class_of_1950"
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
        "asset_path": "modular/buildings/class_of_1950.blend",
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


def setup_world(scene, sun_elev_deg=34.0, sun_rot_deg=155.0, strength=0.16):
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
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(-8.66, 0.0, -0.02))
    pl = bpy.context.active_object
    pl.name = "_ReviewGroundPlaza"
    m = bpy.data.materials.new("_ReviewGroundMat")
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.30, 0.32, 0.27, 1.0)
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


def render_bisected_cutaway(scene, plane_co, plane_no, cam, out_path: Path, exposure=0.1, res_x=960, res_y=840):
    """Exact 100%-reliable bmesh.ops.bisect_plane cutaway (never fails like Boolean!) on a fresh in-memory reload."""
    col = bpy.data.collections["Asset_class_of_1950"]
    saved_meshes = {}
    for ob in list(col.all_objects):
        if ob.type == "MESH":
            orig_me = ob.data
            saved_meshes[ob] = orig_me
            tmp_me = orig_me.copy()
            bm = bmesh.new()
            bm.from_mesh(tmp_me)
            # Transform into world coords, bisect cleanly, transform back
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

    # Restore exact original meshes cleanly
    for ob, orig_me in saved_meshes.items():
        tmp_me = ob.data
        ob.data = orig_me
        bpy.data.meshes.remove(tmp_me)
    for ob in col.all_objects:
        if ob.type == "FONT":
            ob.hide_render = False


def main():
    args = parse_args()
    rev_dir = ROOT / "audit" / "class_of_1950" / "second_pass" / f"revision_{args.rev}"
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
    setup_world(scene, sun_elev_deg=34.0, sun_rot_deg=155.0, strength=0.16)
    ground = add_ground_plaza(scene)

    rx, ry = args.res, int(args.res * 0.72)

    # ------------------------------------------------------------------
    # 1. MATCHED-ANGLE EXTERIOR VIEWS
    # ------------------------------------------------------------------
    if args.only in ("all", "ext"):
        ext_shots = [
            # Matched to Slide 1 / Purdue Libraries SW curved colonnade view
            ("matched_south_colonnade_sw.png", (-42.0, -40.0, 4.2), (-9.0, -10.5, 5.2), 34.0, 0.0),
            # Matched to Slide 1 SE curved colonnade view
            ("matched_south_colonnade_se.png", (26.0, -40.0, 4.2), (-8.5, -10.5, 5.2), 34.0, 0.0),
            # Dead-on South elevation (all 8 columns, 7 bays, 7 medallions, 2 triple-door vestibules!)
            ("matched_south_full.png", (-8.66, -54.0, 5.0), (-8.66, -12.0, 5.2), 40.0, 0.0),
            # Close-up of SW brick column + pale limestone '1992' stone + SW bronze entrance!
            ("matched_sw_column_1992.png", (-33.0, -21.5, 1.85), (-26.5, -12.5, 2.0), 42.0, 0.0),
            # NE & NW obliques showing stepped 1-story NW/NE wings, tall central auditorium nave & Peirce connector!
            ("matched_ne_stepped_wings.png", (38.0, 38.0, 12.0), (-8.66, 4.0, 4.8), 35.0, 0.0),
            ("matched_nw_stepped_wings.png", (-55.0, 38.0, 12.0), (-8.66, 4.0, 4.8), 35.0, 0.0),
            # Aerial top-down oblique matching aerial_cl50_crop.png!
            ("matched_roof_aerial.png", (-8.66, -34.0, 58.0), (-8.66, 1.0, 5.0), 38.0, 0.0),
        ]
        for fname, loc, tgt, lens, exp in ext_shots:
            cam = make_camera(scene, "Cam_" + fname, loc, tgt, lens=lens)
            render_view(scene, cam, ext_dir / fname, exposure=exp, res_x=rx, res_y=ry)
            bpy.data.objects.remove(cam, do_unlink=True)

    # ------------------------------------------------------------------
    # 2. 100%-NATIVE-LIGHTING EYE-LEVEL INTERIOR VIEWS (ZERO studio fill lights!)
    # ------------------------------------------------------------------
    if args.only in ("all", "int"):
        setup_world(scene, sun_elev_deg=30.0, sun_rot_deg=155.0, strength=0.11)
        int_shots = [
            # CL50 224 Auditorium from Level 2 rear walkway looking down across 14 tiers to 50-ft chalkboard & dual screens (Slide 5!)
            ("int_auditorium_224_from_rear.png", (-8.66, -4.55, 6.20), (-8.66, 10.50, 2.25), 22.0, 0.0),
            # CL50 224 Auditorium from front stage looking up at tiered walnut desks, burgundy seats, oak baffles & 3-window booth!
            ("int_auditorium_224_from_stage.png", (-4.80, 12.20, 2.10), (-10.20, -2.50, 4.10), 24.0, 0.0),
            # Level 2 Panoramic Curved Glass Concourse featuring museum-sculpted 'The Way It Was' bronze statue & red benches (Slides 4 & 6!)
            ("int_l2_curved_concourse_statue.png", (-13.20, -13.20, 5.65), (-8.50, -15.10, 5.15), 26.0, 0.0),
            # Sweeping Level 2 Curved Glass Concourse looking East across red benches, checkerboard tile & linear pendant light bars (Slide 6!)
            ("int_l2_concourse_benches.png", (-21.80, -11.40, 5.85), (-2.00, -14.20, 5.60), 24.0, 0.0),
            # Level 1 Curved Concourse Corridor (wide open walkway framing Beering portrait, Donors wall, red benches & round columns!)
            ("int_l1_curved_corridor_plaques.png", (-15.50, -7.25, 1.65), (-7.50, -6.10, 1.75), 22.0, 0.15),
            # Level 1 Feature Wall Hero Close-up: President Beering Portrait + Gold Goethe Quote + Donors Wall + Visionary Honorees!
            ("int_l1_concourse_donors_closeup.png", (-10.60, -8.10, 1.75), (-9.80, -5.68, 1.85), 24.0, 0.15),
            # Inside curved seminar classroom CL50 125 (smooth plaster walls, chalkboard, sculpted lectern, slim-leg tables/chairs & troffers!)
            ("int_l1_seminar_125.png", (-11.20, -9.20, 1.65), (-8.20, -12.60, 1.35), 22.0, 0.10),
            # Inside open SW switchback grand stairwell (clear of cheek wall, looking up at switchback flights, handrails & 2-story bronze window!)
            ("int_sw_grand_stairwell.png", (-26.55, -8.85, 1.65), (-27.85, -4.80, 4.30), 22.0, 0.10),
            # Inside Level 1 Women's Restroom (ceramic tile, raised stalls w/ stanchions & latches, vanity, faucets, framed mirror!)
            ("int_l1_restroom.png", (7.10, 5.65, 1.55), (10.50, 6.20, 1.15), 22.0, 0.15),
            # Inside Rear Level 2 AV Projection Booth looking diagonally past dual projectors & monitors through 3 windows over CL50 224!
            ("int_projection_booth.png", (-7.10, -7.45, 5.75), (-9.50, 3.50, 4.30), 22.0, 0.10),
        ]
        for fname, loc, tgt, lens, exp in int_shots:
            cam = make_camera(scene, "Cam_" + fname, loc, tgt, lens=lens)
            render_view(scene, cam, int_dir / fname, exposure=exp, res_x=rx, res_y=ry)
            bpy.data.objects.remove(cam, do_unlink=True)

    # ------------------------------------------------------------------
    # 3. ORTHOGRAPHIC FLOOR PLAN CUTAWAYS (L1, L2) & N-S ARCHITECTURAL SECTION (EXACT BISECT!)
    # ------------------------------------------------------------------
    if args.only in ("all", "plans"):
        setup_world(scene, sun_elev_deg=58.0, sun_rot_deg=150.0, strength=0.14)
        ground.hide_render = True

        # Level 1 Plan Cutaway (cleanly sliced at Z = 2.65 m, clearing everything above Z = 2.65 m!)
        cam = make_camera(scene, "Cam_PlanL1", (-8.66, 0.3, 45.0), (-8.66, 0.3, 0.0), ortho_scale=47.0)
        render_bisected_cutaway(scene, (0.0, 0.0, 2.65), (0.0, 0.0, 1.0), cam, int_dir / "plan_level1.png", exposure=0.10, res_x=args.res, res_y=int(args.res * 0.88))
        bpy.data.objects.remove(cam, do_unlink=True)

        # Level 2 Plan Cutaway (cleanly sliced at Z = 7.10 m, clearing roof & ceiling!)
        cam = make_camera(scene, "Cam_PlanL2", (-8.66, 0.3, 45.0), (-8.66, 0.3, 4.25), ortho_scale=47.0)
        render_bisected_cutaway(scene, (0.0, 0.0, 7.10), (0.0, 0.0, 1.0), cam, int_dir / "plan_level2.png", exposure=0.10, res_x=args.res, res_y=int(args.res * 0.88))
        bpy.data.objects.remove(cam, do_unlink=True)

        # N-S Architectural Section Cutaway along centerline X = -8.66 (clearing West half X < -8.66, looking East!)
        cam = make_camera(scene, "Cam_SectionNS", (-46.0, 0.3, 5.2), (-8.66, 0.3, 5.0), ortho_scale=43.0)
        render_bisected_cutaway(scene, (-8.66, 0.0, 0.0), (-1.0, 0.0, 0.0), cam, int_dir / "cutaway_section_ns_auditorium.png", exposure=0.15, res_x=args.res, res_y=int(args.res * 0.48))
        bpy.data.objects.remove(cam, do_unlink=True)


if __name__ == "__main__":
    main()

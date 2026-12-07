"""Bell Tower Second-Pass Exterior Matched-Angle + Complete Interior Review Renderer.

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 --python audit/bell_tower/second_pass/render_bell_tower_review.py < /dev/null -- revision_r01 [--res 1000] [--samples 24]
"""

import sys
import os
import json
import math
import hashlib
import argparse
from pathlib import Path

import bpy
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[3]
BLEND_PATH = ROOT / "modular" / "buildings" / "bell_tower.blend"
ANGLE_RAD = math.radians(39.36098161999598)
ROT_Z = Matrix.Rotation(ANGLE_RAD, 4, "Z")


def to_world(pt):
    """Transform tower-local unrotated point (x, y, z) to rotated world space."""
    return ROT_Z @ Vector(pt)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verify_asset():
    col = bpy.data.collections.get("Asset_bell_tower")
    assert col is not None, "Missing collection Asset_bell_tower!"
    objs = list(col.all_objects)
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    bad_types = []
    for o in objs:
        if o.type in {"CAMERA", "LIGHT"}:
            bad_types.append((o.name, o.type))
        if o.type in {"MESH", "CURVE", "FONT"}:
            oe = o.evaluated_get(dg)
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w))
                mx = Vector(map(max, mx, w))
    ext_imgs = [im.filepath for im in bpy.data.images if im.filepath and not im.packed_file]
    ext_libs = [lb.filepath for lb in bpy.data.libraries]
    return {
        "asset_path": "modular/buildings/bell_tower.blend",
        "asset_sha256": sha256(BLEND_PATH),
        "collection": col.name,
        "scene": bpy.context.scene.name,
        "object_count": len(objs),
        "mesh_objects": sum(1 for o in objs if o.type == "MESH"),
        "bounds_min": [round(x, 4) for x in mn],
        "bounds_max": [round(x, 4) for x in mx],
        "size_m": [round(x, 4) for x in (mx - mn)],
        "cameras_or_lights_in_asset": bad_types,
        "unpacked_external_images": ext_imgs,
        "external_libraries": ext_libs,
        "portable": (len(ext_imgs) == 0 and len(ext_libs) == 0 and len(bad_types) == 0),
    }


def setup_render(samples=24):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.transparent_max_bounces = 4
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.25

    w = bpy.data.worlds.new("BT_ReviewWorld")
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.58, 0.70, 0.86, 1.0)
    bg.inputs[1].default_value = 0.72
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    # Neutral daylight sun + subtle ground plane (outside Asset_bell_tower!)
    staging = bpy.data.collections.new("Review_Staging_Temp")
    sc.collection.children.link(staging)

    sun_d = bpy.data.lights.new("Review_Sun", "SUN")
    sun_d.energy = 2.8
    sun_d.angle = math.radians(1.8)
    sun = bpy.data.objects.new("Review_Sun", sun_d)
    staging.objects.link(sun)
    sun.rotation_euler = (math.radians(48), math.radians(10), math.radians(18))

    bpy.ops.mesh.primitive_plane_add(size=180, location=(0, 0, -0.005))
    g = bpy.context.active_object
    g.name = "Review_Ground"
    for c in list(g.users_collection):
        c.objects.unlink(g)
    staging.objects.link(g)
    gm = bpy.data.materials.new("Review_GroundMat")
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.29, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    g.data.materials.append(gm)

    cd = bpy.data.cameras.new("Review_Cam")
    cd.clip_start = 0.05
    cd.clip_end = 5000.0
    cam = bpy.data.objects.new("Review_Cam", cd)
    staging.objects.link(cam)
    sc.camera = cam
    return sc, staging, cam


def add_int_light(staging, name, local_pos, energy=120.0, size=0.8, color=(1.0, 0.94, 0.84), ltype="POINT"):
    ld = bpy.data.lights.new(name, ltype)
    ld.energy = energy
    ld.color = color
    if ltype == "POINT":
        ld.shadow_soft_size = size
    elif ltype == "AREA":
        ld.size = size
    lo = bpy.data.objects.new(name, ld)
    lo.location = to_world(local_pos)
    staging.objects.link(lo)
    return lo


def render_view(sc, cam, out_path, local_loc, local_target, res_x, res_y, lens=35.0, ortho_scale=None, clip_start=0.05, skip_existing=False):
    if skip_existing and out_path.exists() and out_path.stat().st_size > 10000:
        print("SKIPPED_EXISTING:", out_path.name)
        return
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    cam.data.clip_start = clip_start
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    loc_w = to_world(local_loc)
    tgt_w = to_world(local_target)
    cam.location = loc_w
    d = tgt_w - loc_w
    if d.xy.length < 1e-4:
        # Top-down camera aligned with tower local axes
        cam.rotation_euler = (0.0, 0.0, ANGLE_RAD)
    else:
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(out_path.resolve())
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_path.name)


def hide_objs_matching(pred):
    hidden = []
    col = bpy.data.collections["Asset_bell_tower"]
    for o in list(col.all_objects):
        if o is None:
            continue
        if pred(o):
            o.hide_render = True
            hidden.append(o)
    return hidden


def unhide_all(objs):
    for o in objs:
        if o is not None:
            o.hide_render = False


def obj_local_center(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    pts = [ROT_Z.inverted() @ (oe.matrix_world @ Vector(c)) for c in oe.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser()
    ap.add_argument("revision", default="revision_r01", nargs="?")
    ap.add_argument("--res", type=int, default=1000)
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--skip-existing", action="store_true")
    a = ap.parse_args(argv)

    rev_dir = ROOT / "audit" / "bell_tower" / "second_pass" / a.revision
    ext_dir = rev_dir / "renders"
    int_dir = rev_dir / "renders_interior"
    ext_dir.mkdir(parents=True, exist_ok=True)
    int_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    insp = verify_asset()
    (rev_dir / "verification.json").write_text(json.dumps(insp, indent=2))
    print("VERIFICATION:", json.dumps(insp, indent=2))

    sc, staging, cam = setup_render(samples=a.samples)

    # Precompute local bounding boxes of every asset object for clean cutaways
    local_bounds = {}
    for o in bpy.data.collections["Asset_bell_tower"].all_objects:
        if o.type in {"MESH", "CURVE", "FONT"}:
            local_bounds[o.name] = obj_local_center(o)

    # ------------------------------------------------------------------
    # 1. MATCHED-ANGLE EXTERIOR HERO & DETAIL RENDERS
    # ------------------------------------------------------------------
    sk = a.skip_existing
    render_view(sc, cam, ext_dir / "matched_full_oblique.png", (48.0, -44.0, 24.5), (0.0, 0.0, 24.4), int(a.res * 0.62), a.res, lens=34.0, skip_existing=sk)
    render_view(sc, cam, ext_dir / "matched_belfry_close.png", (16.5, -14.0, 35.2), (0.0, 0.0, 40.5), int(a.res * 0.72), a.res, lens=52.0, skip_existing=sk)
    render_view(sc, cam, ext_dir / "matched_clock_close.png", (5.5, -8.5, 33.4), (0.0, -2.5, 33.4), a.res, int(a.res * 0.78), lens=60.0, skip_existing=sk)
    render_view(sc, cam, ext_dir / "matched_base_frontal.png", (0.0, -11.5, 1.85), (0.0, 0.0, 3.0), a.res, int(a.res * 0.72), lens=32.0, skip_existing=sk)
    render_view(sc, cam, ext_dir / "matched_base_upward.png", (0.0, -5.2, 1.35), (0.0, 0.8, 12.5), int(a.res * 0.72), a.res, lens=22.0, skip_existing=sk)
    render_view(sc, cam, ext_dir / "matched_bells_close.png", (0.0, -8.2, 37.0), (0.0, 0.0, 37.9), a.res, a.res, lens=82.0, skip_existing=sk)

    # ------------------------------------------------------------------
    # 2. NATIVE INTERIOR LIGHTING (ZERO studio fill lights -> true native asset lighting check!)
    # ------------------------------------------------------------------
    # Eye-level 1: Ground Vaulted Pavilion (plaque, wall plaques, piers, coffered ceiling & downlights)
    render_view(sc, cam, int_dir / "interior_pavilion_plaque_vault.png", (-0.75, -3.4, 1.55), (0.20, 0.65, 2.45), a.res, int(a.res * 0.75), lens=20.0, skip_existing=sk)
    # Close-up of Time Capsule Floor Plaque
    render_view(sc, cam, int_dir / "interior_plaque_closeup.png", (0.0, -0.95, 1.85), (0.0, 0.0, 0.02), a.res, a.res, lens=40.0, skip_existing=sk)

    # Eye-level 2: Lower Service & Carillon Amplifier Deck (Z = 7.48 m, 100% native lighting!)
    render_view(sc, cam, int_dir / "interior_lower_carillon_deck.png", (-1.45, -1.35, 8.95), (1.15, 0.45, 8.55), a.res, int(a.res * 0.75), lens=20.0, skip_existing=sk)

    # Eye-level 3: Hollow Shaft & Wrap-Around Steel Switchback Stairs looking straight up central open stairwell (100% native lighting!)
    render_view(sc, cam, int_dir / "interior_shaft_stairs.png", (0.0, 0.0, 12.8), (0.15, 0.15, 25.0), int(a.res * 0.75), a.res, lens=18.0, skip_existing=sk)

    # Eye-level 4: Clock-Mechanism Chamber (100% native lighting: backlit dials, gearboxes, console, workbench, ship's ladder)
    render_view(sc, cam, int_dir / "interior_clock_chamber.png", (-1.55, -1.55, 33.15), (0.85, 0.75, 33.45), a.res, int(a.res * 0.75), lens=18.0, skip_existing=sk)

    # Eye-level 5: Open Carillon Belfry Deck looking up at 4 bronze bells, clappers, gold H-frame & spire roof rafters (100% native lighting!)
    render_view(sc, cam, int_dir / "interior_belfry_carillon.png", (-1.55, -1.55, 36.85), (0.25, 0.25, 39.85), a.res, int(a.res * 0.85), lens=20.0, skip_existing=sk)

    # ------------------------------------------------------------------
    # 3. CUTAWAY FLOOR PLANS & FULL-HEIGHT ARCHITECTURAL VERTICAL SECTION
    # ------------------------------------------------------------------
    # Plan L0: Ground Vault Pavilion (hide everything above Z = 3.6 m)
    h = hide_objs_matching(lambda o: o.name in local_bounds and local_bounds[o.name][0].z > 3.5)
    render_view(sc, cam, int_dir / "plan_level0_pavilion.png", (0.0, 0.0, 12.0), (0.0, 0.0, 0.0), a.res, a.res, ortho_scale=7.2, skip_existing=sk)
    unhide_all(h)

    # Plan L1: Lower Service & Carillon Amplifier Deck (hide above Z = 10.15 m and below Z = 7.2 m so ceiling fixtures don't obstruct floor plan)
    h = hide_objs_matching(lambda o: o.name in local_bounds and (local_bounds[o.name][0].z > 10.15 or local_bounds[o.name][1].z < 7.2))
    render_view(sc, cam, int_dir / "plan_level1_service_deck.png", (0.0, 0.0, 16.0), (0.0, 0.0, 7.5), a.res, a.res, ortho_scale=6.8, skip_existing=sk)
    unhide_all(h)

    # Plan L5: Clock-Mechanism Chamber (hide above Z = 35.2 m and below Z = 31.1 m)
    h = hide_objs_matching(lambda o: o.name in local_bounds and (local_bounds[o.name][0].z > 35.15 or local_bounds[o.name][1].z < 31.1))
    render_view(sc, cam, int_dir / "plan_level5_clock_chamber.png", (0.0, 0.0, 42.0), (0.0, 0.0, 31.4), a.res, a.res, ortho_scale=6.8, skip_existing=sk)
    unhide_all(h)

    # Plan L6: Open Carillon Belfry Deck (hide above Z = 39.75 m and below Z = 35.7 m)
    h = hide_objs_matching(lambda o: o.name in local_bounds and (local_bounds[o.name][0].z > 39.75 or local_bounds[o.name][1].z < 35.7))
    render_view(sc, cam, int_dir / "plan_level6_belfry_deck.png", (0.0, 0.0, 46.0), (0.0, 0.0, 36.0), a.res, a.res, ortho_scale=6.8, skip_existing=sk)
    unhide_all(h)

    # Full-height Architectural Cutaway Section (hide South -Y center wall panels + roof exterior shell so entire multi-level interior is revealed cleanly!)
    def is_front_wall(o):
        nm = o.name
        if any(tag in nm for tag in (
            "_S2", "Clock_S2", "Base_Arch_Spandrel_2", "Base_Arch_InnerRib_2", "Base_Arch_Keystone_Ext_2",
            "Roof_Pyramid_Exterior_Metal", "Roof_StandingSeam_S2", "Roof_HorizontalLockSeam_S2",
            "Belfry_UpperArch_Spandrel_S2", "Belfry_GoldLowerTrim_S2", "Belfry_SafetyRail_S2", "Belfry_SafetyPost_S2",
        )):
            if any(keep in nm for keep in ("Int_Steel_Girt", "Int_Steel_Brace", "Heavilon_", "TimeCapsule_", "Pavilion_WallPlaque")):
                return False
            return True
        return False

    h = hide_objs_matching(is_front_wall)
    render_view(sc, cam, int_dir / "cutaway_section_full.png", (0.0, -45.0, 24.5), (0.0, 0.0, 24.5), int(a.res * 0.56), a.res, ortho_scale=52.0, skip_existing=sk)
    # Close-up cutaway of Clock Chamber + Belfry + Spire Roof Interior
    render_view(sc, cam, int_dir / "cutaway_upper_clock_belfry.png", (0.0, -24.0, 38.5), (0.0, 0.0, 38.5), int(a.res * 0.72), a.res, ortho_scale=18.5, skip_existing=sk)
    unhide_all(h)

    print("ALL BELL TOWER REVIEW RENDERS COMPLETE:", rev_dir)


if __name__ == "__main__":
    main()

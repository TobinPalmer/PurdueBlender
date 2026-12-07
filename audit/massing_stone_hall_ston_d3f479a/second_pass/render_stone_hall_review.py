"""Matched-angle exterior + cutaway & eye-level interior review renderer for Stone Hall (STON).

Run from repository root:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python audit/massing_stone_hall_ston_d3f479a/second_pass/render_stone_hall_review.py < /dev/null -- r01
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

BUILDING_ID = "massing_stone_hall_ston_d3f479a"
COLLECTION_NAME = f"Asset_{BUILDING_ID}"
REPO = Path(__file__).resolve().parents[3]
ASSET_PATH = REPO / "modular" / "buildings" / f"{BUILDING_ID}.blend"

O_XY = (-170.251278, -332.801721)
U_HAT = (0.99976374, 0.02173619)
V_HAT = (-0.02173619, 0.99976374)


def uvz(u: float, v: float, z: float) -> Vector:
    return Vector((
        O_XY[0] + u * U_HAT[0] + v * V_HAT[0],
        O_XY[1] + u * U_HAT[1] + v * V_HAT[1],
        z,
    ))


def setup_cycles(res_x: int, res_y: int, samples: int, interior: bool = False):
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
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX" if interior else "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.20 if interior else -0.35

    w = bpy.data.worlds.new("STON_ReviewWorld")
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs[1].default_value = 0.85 if interior else 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("REV_"):
            bpy.data.objects.remove(o, do_unlink=True)

    # Neutral crisp sun
    sd = bpy.data.lights.new("REV_Sun", "SUN")
    sd.energy = 3.0
    sd.angle = math.radians(1.8)
    sun = bpy.data.objects.new("REV_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(32))

    # Neutral campus ground plane at z = -0.02
    bpy.ops.mesh.primitive_plane_add(size=280.0, location=uvz(28.0, 28.0, -0.02))
    g = bpy.context.active_object
    g.name = "REV_Ground"
    gm = bpy.data.materials.new("REV_GroundMat")
    bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.31, 0.34, 0.29, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    g.data.materials.append(gm)
    return sc


def render_cam(sc, out_path: Path, loc: Vector, target: Vector, lens: float = 32.0, ortho_scale: float | None = None):
    for o in list(bpy.data.objects):
        if o.name.startswith("REV_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("REV_Cam")
    cd.lens = lens
    cd.clip_start = 0.08
    cd.clip_end = 2000.0
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    cam = bpy.data.objects.new("REV_Cam", cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", out_path.name)


def add_fill_area_light(sc, name: str, loc: Vector, energy: float = 180.0, size: float = 2.2, color=(1.0, 0.97, 0.91)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (0.0, 0.0, 0.0)
    return lo


def slice_above_z(z_cut: float):
    """Non-destructively delete faces whose centroid Z > z_cut (in-memory only, never saved!)."""
    col = bpy.data.collections[COLLECTION_NAME]
    for ob in col.all_objects:
        if ob.type != "MESH":
            continue
        if ob.name in ("STON_Roof_Mansard_And_Decks", "STON_Roof_Mechanical_Equipment"):
            ob.hide_render = True
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        to_del = [f for f in bm.faces if f.calc_center_median().z > z_cut]
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            bm.to_mesh(ob.data)
            ob.data.update()
        bm.free()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["r02", "all"]
    rev = argv[0] if len(argv) >= 1 else "r02"
    mode = argv[1] if len(argv) >= 2 else "all"
    rev_dir = REPO / "audit" / BUILDING_ID / "second_pass" / f"revision_{rev}"
    ext_dir = rev_dir / "renders"
    int_dir = rev_dir / "renders_interior"
    ext_dir.mkdir(parents=True, exist_ok=True)
    int_dir.mkdir(parents=True, exist_ok=True)

    # 1. Matched-angle Exterior Hero Renders
    if mode in ("all", "ext"):
        bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
        sc = setup_cycles(1050, 680, 20, interior=False)

        ext_shots = [
            ("match_1372_southeast.png", uvz(86.0, -34.0, 2.2), uvz(36.0, 14.0, 6.2), 34.0),
            ("match_1371_east_mall.png", uvz(112.0, 18.0, 2.5), uvz(52.0, 32.0, 6.4), 40.0),
            ("match_1373_portal_closeup.png", uvz(36.2, -16.5, 1.8), uvz(36.2, 0.0, 4.4), 36.0),
            ("match_1374_south_oblique.png", uvz(58.0, -14.0, 1.8), uvz(28.0, 0.0, 5.8), 28.0),
            ("match_nw_annex_dock.png", uvz(-12.0, 68.0, 14.0), uvz(32.0, 32.0, 5.5), 32.0),
        ]
        for fname, loc, tgt, lens in ext_shots:
            render_cam(sc, ext_dir / fname, loc, tgt, lens=lens)

    # 2. Eye-Level Interior Perspectives (100% NATIVE asset lighting — ZERO fake helper area lights!)
    if mode in ("all", "int"):
        bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
        sc = setup_cycles(960, 600, 18, interior=True)
        sc.view_settings.exposure = 0.05

        int_shots = [
            ("int_f1_lobby.png", uvz(36.2, 3.0, 2.75), uvz(36.2, 11.4, 2.55), 24.0),
            ("int_f1_lobby_south_out.png", uvz(36.2, 9.2, 2.70), uvz(36.2, 0.0, 2.55), 24.0),
            ("int_f1_ston122_lounge.png", uvz(28.5, 7.3, 2.80), uvz(15.5, 1.8, 2.45), 24.0),
            ("int_f1_metabolic_kitchen.png", uvz(26.6, 28.0, 2.85), uvz(35.0, 34.5, 2.35), 24.0),
            ("int_f2_ston215_classroom.png", uvz(16.4, 6.8, 6.50), uvz(6.0, 3.2, 6.10), 24.0),
            ("int_f2_corridor_mediums.png", uvz(8.0, 9.7, 6.45), uvz(32.0, 10.4, 6.35), 24.0),
            ("int_f3_corridor_fieldsights.png", uvz(6.5, 10.0, 10.05), uvz(30.0, 9.2, 9.95), 24.0),
            ("int_east_stairwell.png", uvz(49.2, 9.8, 2.85), uvz(55.0, 10.0, 3.80), 24.0),
        ]
        for fname, loc, tgt, lens in int_shots:
            render_cam(sc, int_dir / fname, loc, tgt, lens=lens)

    # 3. Cutaway Floor Plans (Floors 1, 2, 3) — exact camera clip-plane slice (crash-proof & razor-sharp!)
    if mode in ("all", "cutaway"):
        bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
        sc = setup_cycles(1000, 840, 18, interior=False)
        sc.view_settings.exposure = 0.05
        # Hide roof & ceilings so natural sky illuminates every single room cleanly in plan view!
        for hname in ("STON_Roof_Mansard_And_Decks", "STON_Roof_Mechanical_Equipment", "STON_Interior_Ceilings_Lights"):
            ob = bpy.data.objects.get(hname)
            if ob is not None:
                ob.hide_render = True
        for fname, z_cut, z_tgt in [
            ("cutaway_f1_plan.png", 3.90, 1.8),
            ("cutaway_f2_plan.png", 7.55, 5.5),
            ("cutaway_f3_plan.png", 10.75, 9.0),
        ]:
            for o in list(bpy.data.objects):
                if o.name.startswith("REV_Cam") or o.name.startswith("REV_PlanLight"):
                    bpy.data.objects.remove(o, do_unlink=True)
            # Balanced overhead plan-illumination lights placed just below the cut plane (zero white blowout, even SW/NW corners!)
            for idx, (lu, lv) in enumerate([(3.5, 9), (16, 9), (32, 9), (48, 9), (48, 28), (48, 45), (32, 34), (32, 48), (30, 22)]):
                add_fill_area_light(sc, f"REV_PlanLight_{idx}", uvz(lu, lv, z_cut - 0.12), energy=550.0, size=14.0, color=(1.0, 0.99, 0.96))
            cd = bpy.data.cameras.new("REV_Cam")
            cd.type = "ORTHO"
            cd.ortho_scale = 68.0
            cd.clip_start = 75.0 - z_cut
            cd.clip_end = 200.0
            cam = bpy.data.objects.new("REV_Cam", cd)
            sc.collection.objects.link(cam)
            loc = uvz(28.0, 28.0, 75.0)
            tgt = uvz(28.0, 28.0, z_tgt)
            cam.location = loc
            cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
            sc.camera = cam
            sc.render.filepath = str(int_dir / fname)
            bpy.ops.render.render(write_still=True)
            print("Rendered:", fname)


if __name__ == "__main__":
    main()

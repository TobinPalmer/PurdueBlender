#!/usr/bin/env python3
"""Render 8 multi-angle contextual Cycles OPTIX audit views for Wave 3 Precinct #8:
   precinct_slayter_north_res (X[-1500, -700), Y[380, 1200))

Links read-only into a temporary preview scene (NEVER modifies precinct or buildings):
  - modular/site/precincts/precinct_slayter_north_res.blend
  - modular/site/terrain/campus_terrain.blend (authentic +11.5m Slayter Hill topography!)
  - Wave 1 roads (roads_stadium_northwestern, roads_west_south, roads_parking_service)
  - All real Purdue detailed + massing buildings in/near the precinct from modular/manifest.json
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

t0 = time.time()
ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
RES = ROOT / "research" / "campus_environment"
PRECINCT_BLEND = MODULAR / "site" / "precincts" / "precinct_slayter_north_res.blend"
TERRAIN_BLEND = MODULAR / "site" / "terrain" / "campus_terrain.blend"
ROADS_DIR = MODULAR / "site" / "roads"
OUT_DIR = ROOT / "audit" / "site" / "precinct_slayter_north_res"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.2f}s] {msg}", flush=True)


def setup_render(scene: bpy.types.Scene) -> None:
    try:
        bpy.ops.preferences.addon_enable(module="cycles")
    except Exception:
        pass
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    device_set = False
    for dtype in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dtype
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == dtype]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == dtype
                scene.cycles.device = "GPU"
                device_set = True
                log(f"Cycles GPU enabled: {dtype}")
                break
        except Exception:
            pass
    if not device_set:
        scene.cycles.device = "CPU"

    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 24
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -1.70


def setup_sky(scene: bpy.types.Scene) -> None:
    world = bpy.data.worlds.new("Purdue_SlayterHill_Sky")
    nt = world.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(142.0)
    sky.air_density = 1.15
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.34
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world


def link_collection_instance(scene: bpy.types.Scene, blend_path: Path, col_name: str, inst_name: str, loc=(0, 0, 0)):
    if not blend_path.is_file():
        return None
    with bpy.data.libraries.load(str(blend_path), link=True) as (src, dst):
        if col_name not in src.collections:
            return None
        dst.collections = [col_name]
    if dst.collections and dst.collections[0]:
        ob = bpy.data.objects.new(inst_name, None)
        ob.instance_type = "COLLECTION"
        ob.instance_collection = dst.collections[0]
        ob.location = loc
        scene.collection.objects.link(ob)
        return dst.collections[0]
    return None


def build_terrain_bvh(terrain_col) -> BVHTree | None:
    if terrain_col is None:
        return None
    verts, polys = [], []
    v_off = 0
    for ob in terrain_col.all_objects:
        if ob.type != "MESH" or "terrain" not in ob.name.lower():
            continue
        mw, me = ob.matrix_world, ob.data
        lmap = {}
        for p in me.polygons:
            c = mw @ p.center
            if c.x < -1540 or c.x > -660 or c.y < 340 or c.y > 1240:
                continue
            p_idx = []
            for vi in p.vertices:
                mi = lmap.get(vi)
                if mi is None:
                    mi = v_off + len(lmap)
                    lmap[vi] = mi
                    verts.append(mw @ me.vertices[vi].co)
                p_idx.append(mi)
            for ti in range(1, len(p_idx) - 1):
                polys.append((p_idx[0], p_idx[ti], p_idx[ti + 1]))
        v_off += len(lmap)
    return BVHTree.FromPolygons(verts, polys) if polys else None


def z_ground(bvh: BVHTree | None, x: float, y: float) -> float:
    if bvh is None:
        return 0.0
    hit, _, _, _ = bvh.ray_cast(Vector((x, y, 80.0)), Vector((0.0, 0.0, -1.0)), 160.0)
    return (hit.z + 0.020) if hit is not None else 0.0


def link_precinct_buildings(scene: bpy.types.Scene) -> None:
    manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
    mask = json.loads((RES / "building_footprints_mask.json").read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}

    # Link all buildings within/near X[-1500,-400] Y[180,1240] (includes Slayter, Greek Row, Ross-Ade, Mackey, Owen, Tarkington!)
    bids = set()
    for b in mask["buildings"]:
        bb = b["footprint_bbox_xy_m"]
        if bb[1] >= -1520 and bb[0] <= -420 and bb[3] >= 220 and bb[2] <= 1240:
            bids.add(b["id"])

    linked = 0
    for bid in sorted(bids):
        rec = by_id.get(bid)
        if not rec:
            continue
        fpath = (MODULAR / rec["file"]).resolve()
        if not fpath.is_file():
            continue
        with bpy.data.libraries.load(str(fpath), link=True) as (src, dst):
            if rec["collection"] in src.collections:
                dst.collections = [rec["collection"]]
        if not dst.collections or dst.collections[0] is None:
            continue
        col = dst.collections[0]
        if rec.get("kind") == "detailed" and rec.get("placement_origin_xy_m"):
            ob = bpy.data.objects.new(f"Ctx_{bid}", None)
            ob.instance_type = "COLLECTION"
            ob.instance_collection = col
            xy = rec["placement_origin_xy_m"]
            ob.location = (xy[0], xy[1], 0.0)
            scene.collection.objects.link(ob)
        else:
            scene.collection.children.link(col)
        linked += 1
    log(f"Linked {linked} real context buildings for preview audit.")


def render_cam(scene, cam_obj, filename, loc, target, lens=28.0, ortho_scale=None):
    cam_obj.location = Vector(loc)
    cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.2
    cam_obj.data.clip_end = 5000.0
    scene.render.filepath = str(OUT_DIR / filename)
    bpy.ops.render.render(write_still=True)
    log(f"Rendered {filename}")


def main() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_render(scene)
    setup_sky(scene)

    t_col = link_collection_instance(scene, TERRAIN_BLEND, "Terrain_Campus_Wabash", "Preview_Terrain")
    bvh = build_terrain_bvh(t_col)
    link_collection_instance(scene, ROADS_DIR / "roads_stadium_northwestern.blend", "Roads_Stadium_Northwestern", "Preview_Roads_StadNW")
    link_collection_instance(scene, ROADS_DIR / "roads_west_south.blend", "Roads_West_South", "Preview_Roads_WestSouth")
    link_collection_instance(scene, ROADS_DIR / "roads_parking_service.blend", "Roads_Parking_Service", "Preview_Roads_Parking")
    link_collection_instance(scene, PRECINCT_BLEND, "Precinct_Slayter_North_Res", "Preview_Precinct_SNR")
    link_precinct_buildings(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    def pt(x: float, y: float, h: float) -> tuple[float, float, float]:
        return (x, y, z_ground(bvh, x, y) + h)

    views = [
        # 1. Full precinct top-down orthophoto (X[-1500,-700] Y[380,1200] — 1360 ortho_scale covers full 820m N-S height!)
        ("01_topdown_precinct_ortho.png", (-1100.0, 790.0, 960.0), (-1100.0, 790.0, 0.0), 35.0, 1360.0),
        # 2. Eye-level: Slayter Hill Crest Overlook looking SE down grassy amphitheater bowl toward Slayter Center & Ross-Ade!
        ("02_eyelevel_slayter_hill_looking_down.png", pt(-872.0, 591.5, 2.35), pt(-755.0, 498.5, 4.5), 24.0, None),
        # 3. Eye-level: Slayter Center Herringbone Brick Plaza looking NW up the sweeping Slayter Hill Amphitheater!
        ("03_eyelevel_slayter_center_looking_up.png", pt(-793.0, 494.0, 2.10), pt(-868.0, 588.0, 4.5), 24.0, None),
        # 4. Eye-level: Unobstructed panoramic view across North Intramural Striped Athletic Fields & West Stadium Ave!
        ("04_eyelevel_north_intramurals_stadium.png", pt(-908.0, 424.0, 3.80), pt(-1055.0, 424.0, 1.2), 24.0, None),
        # 5. Eye-level: NW Greek Row (David Ross Rd / Gamma Phi Beta / Alpha Chi Omega / Curbed Beds / Canopy)
        ("05_eyelevel_greek_row_david_ross.png", pt(-1044.0, 662.0, 2.15), pt(-1016.0, 715.0, 5.2), 24.0, None),
        # 6. Eye-level: Ackerman-Allen Golf Course Pond (smooth organic water + riprap rim), Sand Bunkers & McCormick Woods
        ("06_eyelevel_ackerman_golf_mccormick_woods.png", pt(-1192.0, 818.0, 6.50), pt(-1275.0, 862.0, 2.0), 26.0, None),
        # 7. Close-up: Slayter Center tiered Bedford limestone seatwall, ornamental bed, bronze plaque, double lamp & draped slope path
        ("07_closeup_slayter_seatwall_draped_path.png", pt(-819.5, 476.0, 1.85), pt(-803.0, 484.0, 1.05), 28.0, None),
        # 8. Close-up: North Intramural Hub unobstructed Wayfinding Monolith, limestone seatwall, benches, bike racks & striped turf
        ("08_closeup_intramural_monolith_bikeracks.png", pt(-874.5, 412.5, 1.70), pt(-866.0, 424.5, 1.15), 28.0, None),
    ]

    only_prefixes = None
    if "--" in sys.argv:
        extra = sys.argv[sys.argv.index("--") + 1 :]
        if extra:
            only_prefixes = tuple(extra)

    for fname, loc, tgt, lens, ortho in views:
        if only_prefixes and not fname.startswith(only_prefixes):
            continue
        render_cam(scene, cam_obj, fname, loc, tgt, lens=lens, ortho_scale=ortho)

    log("All 8 Slayter Hill & North Residential audit renders completed.")


if __name__ == "__main__":
    main()

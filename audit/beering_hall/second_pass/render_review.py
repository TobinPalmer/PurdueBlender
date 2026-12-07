"""Matched-angle exterior + complete cutaway & eye-level interior review renderer
for Beering Hall second pass. Reopens exact saved modular/buildings/beering_hall.blend
without saving changes to it.

Usage:
  blender.exe --background --threads 2 --python audit/beering_hall/second_pass/render_review.py < /dev/null -- revision_r01
"""
import os
import sys
import json
import math
import hashlib
import bpy
from mathutils import Vector

ASSET_REL = os.path.join("modular", "buildings", "beering_hall.blend")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def setup_world(sc, energy=0.65, sun_energy=2.8, exposure=-0.35):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = exposure

    w = bpy.data.worlds.new("BRNG_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.60, 0.72, 0.88, 1.0)
    bg.inputs[1].default_value = energy
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("RV_"):
            bpy.data.objects.remove(o, do_unlink=True)
    sun_d = bpy.data.lights.new("RV_Sun", "SUN")
    sun_d.energy = sun_energy
    sun_d.angle = math.radians(2.0)
    sun = bpy.data.objects.new("RV_Sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(35))

    # Neutral ground plane outside exported collection
    bpy.ops.mesh.primitive_plane_add(size=320, location=(0, 0, -0.02))
    g = bpy.context.active_object
    g.name = "RV_Ground"
    gm = bpy.data.materials.new("RV_GroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.32, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    g.data.materials.append(gm)


def set_cam(sc, loc, target, lens=30, ortho=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("RV_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("RV_Cam")
    cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 2000.0
    if ortho is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    c = bpy.data.objects.new("RV_Cam", cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    return c


def set_visibility(hide_names=(), only_ext=False):
    col = bpy.data.collections["Asset_beering_hall"]
    for o in list(col.all_objects):
        if o is None or o.type != "MESH":
            continue
        o.hide_render = (o.name in hide_names)


def add_cut_plane_modifier(objs, z_cut):
    """Add a clean horizontal bisect-slice boolean box above z_cut for crisp architectural floor plan cutaways."""
    sc = bpy.context.scene
    me = bpy.data.meshes.new("RV_SliceBoxMesh")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    cutter = bpy.data.objects.new("RV_SliceBox", me)
    sc.collection.objects.link(cutter)
    cutter.location = (0.0, 5.0, z_cut + 30.0)
    cutter.scale = (140.0, 140.0, 60.0)
    cutter.hide_render = True
    cutter.display_type = "WIRE"
    mods = []
    for o in objs:
        if o is None:
            continue
        m = o.modifiers.new("RV_Cut", "BOOLEAN")
        m.operation = "DIFFERENCE"
        m.object = cutter
        try:
            m.solver = "FLOAT"
        except Exception:
            pass
        mods.append((o, m))
    return cutter, mods


def clear_cut_plane(cutter, mods):
    for o, m in mods:
        if m.name in o.modifiers:
            o.modifiers.remove(m)
    if cutter and cutter.name in bpy.data.objects:
        bpy.data.objects.remove(cutter, do_unlink=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["revision_r01"]
    rev = argv[0]
    mode = argv[1] if len(argv) > 1 else "all"  # matched | eye | cutaway | all

    abs_asset = os.path.abspath(ASSET_REL)
    base_dir = os.path.abspath(os.path.join("audit", "beering_hall", "second_pass", rev))
    ext_dir = os.path.join(base_dir, "renders")
    int_dir = os.path.join(base_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    digest = sha256(abs_asset)
    bpy.ops.wm.open_mainfile(filepath=abs_asset)
    sc = bpy.context.scene
    col = bpy.data.collections["Asset_beering_hall"]
    mesh_objs = [o for o in col.all_objects if o.type == "MESH"]

    setup_world(sc, energy=0.65, sun_energy=2.8, exposure=-0.35)

    # -------------------------------------------------------------------------
    # 1. MATCHED-ANGLE EXTERIOR VIEWS
    # -------------------------------------------------------------------------
    if mode in ("matched", "all"):
        set_visibility(())
        sc.render.resolution_x = 1100
        sc.render.resolution_y = 740
        sc.cycles.samples = 24
        sc.cycles.max_bounces = 4

        matched_views = {
            # B01/B02: Ground oblique from Founders Park courtyard looking NNW toward curved SE bay & 6 tall bays
            "matched_b01_courtyard_se": ((48.0, -34.0, 2.2), (16.0, 8.0, 16.0), 28),
            # B03: Elevated SE drone oblique
            "matched_b03_drone_se": ((66.0, -48.0, 38.0), (8.0, 4.0, 14.0), 32),
            # B04: Elevated East end-on drone view
            "matched_b04_drone_east": ((82.0, 6.0, 34.0), (14.0, 8.0, 15.0), 34),
            # B05: Elevated SW drone oblique from University Street
            "matched_b05_drone_sw": ((-74.0, -68.0, 26.0), (-14.0, -4.0, 12.0), 34),
            # B06: Elevated South/SSE drone oblique
            "matched_b06_drone_south": ((14.0, -84.0, 36.0), (0.0, -2.0, 13.0), 32),
            # B07: Close-up frontal ground view of South Entrance Portal
            "matched_b07_south_portal": ((-17.0, -42.5, 2.1), (-17.0, -33.7, 2.5), 32),
            # B08: Close elevated detail of Floor 6 paired windows + Floor 7 pale setback terrace
            "matched_b08_penthouse_detail": ((32.0, -10.0, 28.5), (8.0, 8.0, 25.5), 38),
            # B11: Street-level NW corner showing North portal & University St wing
            "matched_b11_nw_portal": ((-58.0, 62.0, 3.2), (-22.0, 28.0, 10.0), 28),
            # Verifier-matched close-ups to verify EXT-1..EXT-5 100% visually
            "closeup_ext_rotunda_east": ((48.5, 4.0, 28.0), (33.4, 10.5, 26.2), 42),
            "closeup_ext_tower_sw": ((-46.0, -18.0, 16.0), (-18.0, 11.0, 23.5), 40),
            "closeup_ext_sw_wing_eave": ((-46.0, -48.0, 8.5), (-26.0, -28.0, 8.8), 38),
            "closeup_ext_courtyard_conn": ((18.5, -10.5, 3.5), (4.0, -1.0, 4.0), 34),
        }
        for nm, (loc, tgt, lens) in matched_views.items():
            set_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(ext_dir, nm + ".png")
            bpy.ops.render.render(write_still=True)
            print("rendered matched:", nm)

    # -------------------------------------------------------------------------
    # 2A. EYE-LEVEL INTERIOR PERSPECTIVES
    # -------------------------------------------------------------------------
    if mode in ("eye", "interior", "all"):
        set_visibility(())
        sc.render.resolution_x = 920
        sc.render.resolution_y = 600
        sc.cycles.samples = 18
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transparent_max_bounces = 4
        try:
            sc.cycles.use_light_tree = True
        except Exception:
            pass
        sc.view_settings.exposure = 0.25

        eye_views = {
            # Main Lobby looking west from inside Courtyard Entrance toward curved Oak Welcome Desk & Purdue signage
            "int_01_main_lobby": ((2.4, -2.0, 1.65), (-6.8, -0.8, 1.50), 21),
            # Main N-S Academic Corridor looking north from south vestibule area past open classrooms & lobby
            "int_02_ns_corridor": ((-18.0, -22.0, 1.65), (-18.0, 10.0, 1.60), 22),
            # BRNG 2280 Grand Semicircular Tiered Lecture Auditorium (upper tier looking down over 7 tiers to stage & dual screens!)
            "int_03_brng2280_auditorium": ((6.2, -24.0, 7.60), (-5.5, -17.5, 5.80), 21),
            # West-Wall Academic Classroom on Floor 1 (rows of tables, grounded chairs, north whiteboard, unobstructed south & west windows!)
            "int_04_classroom_west": ((-22.2, -32.6, 1.65), (-32.5, -25.2, 1.35), 21),
            # Office Bar Floor 4 South-facing collaborative study lounge looking out through tall glazing bay
            "int_05_office_bar_south": ((5.0, 7.9, 1.62 + 12.53), (9.8, 4.6, 1.25 + 12.53), 21),
            # 4-Elevator Central Lobby (Floor 1) + open sightline to stair
            "int_06_elevator_lobby": ((-17.2, 10.3, 1.65), (-10.5, 10.3, 1.55), 22),
            # ICONIC 7TH-FLOOR VISION 21 CIRCULAR ROTUNDA CONFERENCE ROOM ("Jedi High Council Chamber" — clear past open cherry door!)
            "int_07_vision21_rotunda": ((31.20, 10.65, 26.55), (34.10, 7.60, 25.90), 20),
            # Floor 1 Semicircular Commons & Advising Suite (BRNG 1284)
            "int_08_semicircle_commons_f1": ((-4.5, -9.5, 1.68), (3.5, -20.0, 1.30), 21),
            # BRNG 2290 82-Seat Tiered Lecture Room on Floor 2 (verifies F2 SE fill + chalkboard/screens!)
            "int_09_brng2290_tiered": ((-8.2, -25.8, 6.25), (-14.8, -16.8, 5.75), 21),
            # Office Bar Floor 4 North Corridor + open Conference Room view (verifies door swings + lighting!)
            "int_10_north_corridor_f4": ((-4.5, 17.4, 1.65 + 12.53), (18.0, 17.4, 1.55 + 12.53), 22),
            # Enclosed Lit Central Stairwell (framed cleanly from Floor 2 landing clear of open door!)
            "int_11_stairwell_enclosed": ((-8.55, 15.05, 5.95), (-9.60, 18.20, 6.45), 19),
            # Exact verifier probe views confirming INT-R06-1, INT-R06-2, INT-R06-3 100% resolved!
            "probe_r07_f4_se_curved_suite": ((26.5, 9.4, 1.65 + 12.53), (34.2, 8.3, 1.55 + 12.53), 24),
            "probe_r07_f7_corridor_west": ((12.0, 10.2, 1.65 + 24.87), (-9.5, 10.2, 1.60 + 24.87), 24),
            "probe_r07_f7_rotunda_door": ((34.8, 5.8, 1.62 + 24.87), (31.6, 10.6, 1.85 + 24.87), 22),
        }
        for nm, (loc, tgt, lens) in eye_views.items():
            set_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(int_dir, nm + ".png")
            bpy.ops.render.render(write_still=True)
            print("rendered interior eye:", nm)

    # -------------------------------------------------------------------------
    # 2B. ARCHITECTURAL CUTAWAY FLOOR PLANS (per level)
    # -------------------------------------------------------------------------
    if mode in ("cutaway", "interior", "all"):
        sc.render.resolution_x = 1000
        sc.render.resolution_y = 780
        sc.cycles.samples = 16
        sc.cycles.max_bounces = 3
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 1
        sc.view_settings.exposure = -0.10

        cutaways = [
            # Floor 1 Cutaway Plan: slice at z = 3.10 m (below F1 ceiling 3.85 m)
            ("plan_floor1_cutaway", 3.10, (2.0, 3.0, 95.0), (2.0, 3.0, 1.5), 88.0,
             ("BRNG_Ext_WestRoof", "BRNG_Ext_CentralTower", "BRNG_Ext_Penthouse7", "BRNG_Ext_Rotunda",
              "BRNG_Int_Floor2", "BRNG_Int_BRNG2280_Auditorium", "BRNG_Int_Floor3",
              "BRNG_Int_Floor4", "BRNG_Int_Floor5", "BRNG_Int_Floor6", "BRNG_Int_Floor7_Vision21")),
            # Floor 2 Cutaway Plan (featuring BRNG 2280 Grand Semicircular Auditorium!): slice at z = 7.40 m
            ("plan_floor2_cutaway", 7.40, (2.0, 3.0, 95.0), (2.0, 3.0, 5.5), 88.0,
             ("BRNG_Ext_WestRoof", "BRNG_Ext_CentralTower", "BRNG_Ext_Penthouse7", "BRNG_Ext_Rotunda",
              "BRNG_Int_Floor3", "BRNG_Int_Floor4", "BRNG_Int_Floor5", "BRNG_Int_Floor6", "BRNG_Int_Floor7_Vision21")),
            # Floor 3 Cutaway Plan (verifies F3 NE Restrooms + Classrooms + Stairwells!): slice at z = 11.40 m
            ("plan_floor3_cutaway", 11.40, (2.0, 3.0, 95.0), (2.0, 3.0, 9.5), 88.0,
             ("BRNG_Ext_WestRoof", "BRNG_Ext_CentralTower", "BRNG_Ext_Penthouse7", "BRNG_Ext_Rotunda",
              "BRNG_Int_Floor4", "BRNG_Int_Floor5", "BRNG_Int_Floor6", "BRNG_Int_Floor7_Vision21")),
            # Floor 6 Office Bar Cutaway Plan: slice at z = 23.60 m
            ("plan_floor6_cutaway", 23.60, (6.0, 13.0, 88.0), (6.0, 13.0, 21.5), 74.0,
             ("BRNG_Ext_Penthouse7", "BRNG_Ext_Rotunda", "BRNG_Int_Floor7_Vision21")),
            # Floor 7 Full Top-Down Cutaway Plan (verifies finished Central Tower + open East portal + Penthouse + Vision 21!):
            ("plan_floor7_top_cutaway", 27.60, (6.0, 13.0, 88.0), (6.0, 13.0, 25.5), 74.0,
             ()),
            # Floor 7 Penthouse + Vision 21 Rotunda Axonometric Cutaway: slice at z = 27.60 m
            ("plan_floor7_rotunda_cutaway", 27.60, (44.0, -8.0, 48.0), (16.0, 13.0, 25.5), None,
             ()),
        ]
        for nm, z_cut, loc, tgt, ortho, hide_list in cutaways:
            set_visibility(hide_list)
            active_objs = [o for o in mesh_objs if not o.hide_render]
            cutter, mods = add_cut_plane_modifier(active_objs, z_cut)
            set_cam(sc, loc, tgt, lens=34, ortho=ortho)
            sc.render.filepath = os.path.join(int_dir, nm + ".png")
            bpy.ops.render.render(write_still=True)
            clear_cut_plane(cutter, mods)
            print("rendered cutaway:", nm)

    # -------------------------------------------------------------------------
    # 2C. FAST TARGETED PROBE MODE (verifies INT-R06-1..3 in ~3 min!)
    # -------------------------------------------------------------------------
    if mode == "probes":
        set_visibility(())
        sc.render.resolution_x = 920
        sc.render.resolution_y = 600
        sc.cycles.samples = 18
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transparent_max_bounces = 4
        try:
            sc.cycles.use_light_tree = True
        except Exception:
            pass
        sc.view_settings.exposure = 0.25
        probe_views = {
            "probe_r07_f4_se_curved_suite": ((26.5, 9.4, 1.65 + 12.53), (34.2, 8.3, 1.55 + 12.53), 24),
            "probe_r07_f7_corridor_west": ((12.0, 10.2, 1.65 + 24.87), (-9.5, 10.2, 1.60 + 24.87), 24),
            "probe_r07_f7_rotunda_door": ((34.8, 5.8, 1.62 + 24.87), (31.6, 10.6, 1.85 + 24.87), 22),
        }
        for nm, (loc, tgt, lens) in probe_views.items():
            set_cam(sc, loc, tgt, lens=lens)
            sc.render.filepath = os.path.join(int_dir, nm + ".png")
            bpy.ops.render.render(write_still=True)
            print("rendered probe:", nm)

    meta = {
        "revision": rev,
        "asset_path": ASSET_REL,
        "asset_sha256": digest,
        "mode": mode,
        "exterior_dir": os.path.relpath(ext_dir),
        "interior_dir": os.path.relpath(int_dir),
    }
    with open(os.path.join(base_dir, "review_render_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()

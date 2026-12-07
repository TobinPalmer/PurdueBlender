"""Independent second-pass verification renderer for Purdue Armory (r04)."""
import os
import math
import bpy
from mathutils import Vector

ASSET_PATH = os.path.abspath("modular/buildings/armory.blend")
OUT_DIR = os.path.abspath("audit/armory/second_pass/review_r04/renders")
CX = -9.7972
X0, X1 = -35.2351, 15.6408
Y0, Y1 = -43.9673, 44.6450
Y_HH = Y0 + 13.80


def setup_scene(rx, ry, samples, interior=False):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.cycles.transmission_bounces = 3
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX" if interior else "Standard"
    sc.view_settings.exposure = -0.30 if interior else -0.35

    w = bpy.data.worlds.new("VER_AR_W")
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.66, 0.76, 0.88, 1.0)
    bg.inputs[1].default_value = 0.72 if interior else 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 2.6; sd.angle = math.radians(2.0)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(32))

    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=300.0, location=(CX, 0.0, -0.02))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM")
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.31, 0.33, 0.30, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc


def render_cam(sc, fn, loc, tgt, lens=30.0, ortho=None, clip_start=0.08):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 1000.0
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn)


def add_area(sc, name, loc, sx, sy, energy):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
    ld.energy = energy; ld.color = (1.0, 0.95, 0.88)
    lo = bpy.data.objects.new(name, ld)
    lo.location = Vector(loc)
    sc.collection.objects.link(lo)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(760, 480, 10, interior=False)

    # Exterior matched & detail closeups
    ext_shots = [
        ("ext_match_south_sw.png", (X0 - 26.0, Y0 - 30.0, 2.2), (CX + 2.0, Y0 + 6.0, 6.2), 28.0, None),
        ("ext_detail_south_portal.png", (CX, Y0 - 16.0, 2.2), (CX, Y0, 4.8), 34.0, None),
        ("ext_detail_west_bay1_junction.png", (X0 - 14.0, Y_HH + 10.0, 2.0), (X0, Y_HH - 4.0, 4.5), 32.0, None),
        ("ext_detail_west_mid_banners.png", (X0 - 15.0, 2.0, 2.0), (X0, 2.0, 3.0), 34.0, None),
        ("ext_match_nw_northface.png", (X0 - 22.0, Y1 + 26.0, 2.5), (CX + 2.0, Y1, 7.5), 28.0, None),
        ("ext_detail_east_mid.png", (X1 + 26.0, 4.0, 2.5), (X1, 4.0, 6.5), 32.0, None),
        ("ext_roof_ortho.png", (CX, 0.0, 120.0), (CX, 0.0, 0.0), 35.0, 98.0),
    ]
    for fn, loc, tgt, lens, ortho in ext_shots:
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho)

    # Interior independent checks (native lighting + corridors + stairwells + drill hall + wardroom + cutaways)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(740, 480, 10, interior=True)
    # Native lighting check in Drill Hall (zero injected area lights!)
    render_cam(sc, "int_native_drill_hall.png", (CX - 11.5, Y_HH + 6.5, 2.2), (CX + 3.0, 34.0, 6.2), lens=20.0)

    # Add moderate fill for clear geometry inspection
    for ly in (-18.0, 0.0, 18.0, 34.0):
        add_area(sc, f"VER_DH_{ly}", (CX, ly, 11.4), 22.0, 10.0, 3200.0)
    add_area(sc, "VER_L1", (CX, Y0 + 7.2, 4.35), 5.0, 7.0, 700.0)
    add_area(sc, "VER_L2", (CX, Y0 + 7.2, 8.85), 5.0, 7.0, 700.0)
    for z_l in (4.35, 8.85):
        for lx in (-29.5, -20.0, 0.5, 9.8):
            add_area(sc, f"VER_R_{lx}_{z_l}", (lx, Y0 + 4.8, z_l), 6.0, 5.0, 600.0)
        for lx in (-22.0, 2.5):
            add_area(sc, f"VER_C_{lx}_{z_l}", (lx, Y_HH - 3.0, z_l), 13.0, 1.8, 480.0)
    add_area(sc, "VER_SW_W", (X0 + 2.2, Y_HH - 2.5, 8.6), 2.5, 2.5, 500.0)

    int_shots = [
        ("int_drill_hall_north_end.png", (CX - 8.0, 12.0, 2.2), (CX, Y1, 6.0), 22.0),
        ("int_l1_corridor_west.png", (CX - 4.0, Y_HH - 3.0, 2.6), (X0 + 1.5, Y_HH - 3.0, 2.5), 24.0),
        ("int_west_stairwell.png", (X0 + 4.0, Y_HH - 3.0, 2.6), (X0 + 1.2, Y_HH - 1.2, 4.2), 22.0),
        ("int_l2_foyer_balcony.png", (CX - 1.8, Y0 + 1.6, 6.65), (CX + 1.2, Y_HH + 14.0, 6.4), 21.0),
        ("int_l2_wardroom_windows.png", (X1 - 8.5, Y_HH - 5.2, 6.65), (X1 - 1.5, Y0 + 1.8, 6.4), 21.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # Cutaway plans L1 & L2
    sc.render.resolution_x = 760; sc.render.resolution_y = 540
    render_cam(sc, "cutaway_l1.png", (CX, Y0 + 7.5, 35.0), (CX, Y0 + 7.5, 0.0), ortho=54.0, clip_start=35.0 - 4.10)
    render_cam(sc, "cutaway_l2.png", (CX, Y0 + 8.5, 35.0), (CX, Y0 + 8.5, 0.0), ortho=54.0, clip_start=35.0 - 8.40)


if __name__ == "__main__":
    main()

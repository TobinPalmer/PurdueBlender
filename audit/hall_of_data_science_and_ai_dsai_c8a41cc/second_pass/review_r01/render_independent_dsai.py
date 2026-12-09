"""Independent second-pass verification renderer for DSAI (r01)."""
import os
import math
import bpy
from mathutils import Vector

ASSET_PATH = os.path.abspath("modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend")
OUT_DIR = os.path.abspath("audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/review_r01/renders")
COLL_NAME = "Asset_massing_hall_of_data_science_and_ai_dsai_c8a41cc"

P0_X, P0_Y = -105.10555549211085, 139.66237598145653
UX, UY = 0.7648482493860583, 0.6442105514590712
VX, VY = -0.6442105514590712, 0.7648482493860583


def uvz(u, v, z):
    return Vector((P0_X + UX * u + VX * v, P0_Y + UY * u + VY * v, z))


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
    sc.cycles.sample_clamp_indirect = 3.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX" if interior else "Standard"
    sc.view_settings.exposure = -0.15 if interior else -0.35

    w = bpy.data.worlds.new("VER_DSAI_W")
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.75, 0.88, 1.0)
    bg.inputs[1].default_value = 0.75
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 2.8; sd.angle = math.radians(2.0)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(-145))

    if not interior:
        pc = uvz(27.5, 23.5, -0.02)
        bpy.ops.mesh.primitive_plane_add(size=320.0, location=pc)
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM")
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.34, 0.36, 0.32, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc


def render_cam(sc, fn, loc, tgt, lens=28.0, ortho=None, clip_start=0.08):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 1000.0
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(c)
    c.location = loc
    c.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn)


def add_area(sc, name, loc, energy, size=4.0):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy; ld.size = size; ld.color = (1.0, 0.98, 0.94)
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    sc.collection.objects.link(lo)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(760, 480, 10, interior=False)

    ext_shots = [
        ("ext_match_west_corner.png", uvz(-22.0, 52.0, 2.2), uvz(14.0, 22.0, 6.2), 28.0, None),
        ("ext_detail_sw_portal.png", uvz(-16.0, 19.2, 2.2), uvz(0.0, 19.2, 4.8), 32.0, None),
        ("ext_match_nw_junction.png", uvz(24.0, 58.0, 2.0), uvz(39.0, 41.0, 6.2), 28.0, None),
        ("ext_match_se_canopy.png", uvz(28.0, -14.0, 2.2), uvz(22.0, 12.0, 6.0), 28.0, None),
        ("ext_match_greenroof.png", uvz(20.5, 9.5, 6.6), uvz(38.0, 12.2, 7.6), 24.0, None),
        ("ext_match_ne_1929.png", uvz(80.0, 24.0, 5.5), uvz(52.0, 25.5, 6.5), 30.0, None),
        ("ext_roof_ortho.png", uvz(27.5, 23.5, 90.0), uvz(27.5, 23.5, 0.0), 35.0, 82.0),
    ]
    for fn, loc, tgt, lens, ortho in ext_shots:
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho)

    # Interior independent checks (1 native lighting test + 5 eye-level checks + 2 cutaways)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(740, 470, 10, interior=True)
    # Test native built-in lighting in L1 Lobby (no injected lights!)
    render_cam(sc, "int_native_lobby.png", uvz(21.5, 8.6, 2.05), uvz(20.8, 17.5, 1.55), lens=22.0)

    # Add moderate fill for geometry verification
    for i, (pos, pwr, sz) in enumerate([
        (uvz(20.0, 13.5, 4.2), 260, 4.5), (uvz(19.5, 22.5, 8.2), 340, 5.5),
        (uvz(14.0, 22.0, 4.2), 200, 3.5), (uvz(29.8, 12.0, 4.2), 220, 3.5),
        (uvz(24.5, 17.5, 8.2), 260, 4.5), (uvz(8.0, 29.5, 8.2), 240, 4.0),
        (uvz(21.5, 20.0, 11.8), 280, 4.5), (uvz(44.4, 25.8, 14.8), 300, 2.6),
    ]):
        add_area(sc, f"VER_IL_{i}", pos, pwr, sz)

    int_shots = [
        ("int_amphitheater_stair.png", uvz(17.4, 15.6, 2.05), uvz(21.4, 24.5, 2.75), 21.0),
        ("int_colloquium_doors.png", uvz(27.0, 17.2, 2.10), uvz(30.2, 10.5, 1.80), 22.0),
        ("int_greenroof_lounge.png", uvz(28.8, 17.4, 6.75), uvz(22.5, 11.8, 6.25), 21.0),
        ("int_neighborhood_l2.png", uvz(9.6, 23.2, 6.75), uvz(4.8, 32.5, 6.35), 22.0),
        ("int_work_cafe_l3.png", uvz(27.4, 16.8, 10.75), uvz(21.0, 22.8, 10.25), 22.0),
        ("int_east_stair_l3.png", uvz(40.1, 23.6, 10.85), uvz(44.5, 26.4, 11.40), 20.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)


if __name__ == "__main__":
    main()

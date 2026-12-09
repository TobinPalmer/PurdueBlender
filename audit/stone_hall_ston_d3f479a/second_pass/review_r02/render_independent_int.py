"""Fast independent interior + cutaway verification renderer for Stone Hall (r02)."""
import os
import math
import bpy
from mathutils import Vector

ASSET_PATH = os.path.abspath("modular/buildings/massing_stone_hall_ston_d3f479a.blend")
OUT_DIR = os.path.abspath("audit/massing_stone_hall_ston_d3f479a/second_pass/review_r02/renders")
O_XY = (-170.251278, -332.801721)
U_HAT = (0.99976374, 0.02173619)
V_HAT = (-0.02173619, 0.99976374)


def uvz(u, v, z):
    return Vector((O_XY[0] + u * U_HAT[0] + v * V_HAT[0], O_XY[1] + u * U_HAT[1] + v * V_HAT[1], z))


def setup_scene(rx, ry, samples, interior=True):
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
    sc.view_settings.exposure = 0.25 if interior else 0.05
    w = bpy.data.worlds.new("VER_W")
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs[1].default_value = 0.75
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 2.8
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(32))
    return sc


def render_cam(sc, fn, loc, tgt, lens=26.0, ortho=None, clip_start=0.08):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 2000.0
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


def add_area(sc, name, loc, energy=240.0, size=2.4):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy; ld.size = size; ld.color = (1.0, 0.97, 0.92)
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(680, 440, 8, interior=True)
    # 1. Native lighting test (no injected area lights — tests asset's own emissive troffers + daylight)
    render_cam(sc, "int_native_lighting_ston215.png", uvz(16.4, 6.8, 6.50), uvz(6.0, 3.2, 6.10), lens=24.0)

    # 2. Add moderate fill for clear geometry inspection
    for i, (u, v, z, en) in enumerate([
        (36.2, 5.5, 4.10, 260), (20.0, 4.2, 4.10, 240), (53.2, 9.9, 4.10, 240), (31.5, 31.8, 4.10, 240)
    ]):
        add_area(sc, f"VER_L{i}", uvz(u, v, z), energy=en)
    render_cam(sc, "int_window_wall_closeup.png", uvz(22.0, 5.0, 2.70), uvz(18.5, 0.2, 2.60), lens=32.0)
    render_cam(sc, "int_lobby_south_out.png", uvz(36.2, 10.2, 2.75), uvz(36.2, 0.0, 2.60), lens=24.0)
    render_cam(sc, "int_east_stairwell_check.png", uvz(49.2, 9.8, 2.85), uvz(55.0, 10.0, 4.40), lens=24.0)

    # 3. Cutaway floor plans F1 & F2 (independent verification of empty floor zones)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(680, 580, 8, interior=False)
    for hname in ("STON_Roof_Mansard_And_Decks", "STON_Roof_Mechanical_Equipment", "STON_Interior_Ceilings_Lights"):
        ob = bpy.data.objects.get(hname)
        if ob:
            ob.hide_render = True
    for fn, z_cut, z_tgt in [("cutaway_f1.png", 3.90, 1.8), ("cutaway_f2.png", 7.55, 5.5), ("cutaway_f3.png", 10.75, 9.0)]:
        for o in list(bpy.data.objects):
            if o.name.startswith("VER_PL"):
                bpy.data.objects.remove(o, do_unlink=True)
        for i, (lu, lv) in enumerate([(14, 9), (32, 9), (48, 9), (48, 35), (32, 34), (30, 22)]):
            add_area(sc, f"VER_PL{i}", uvz(lu, lv, z_cut - 0.12), energy=1200.0, size=14.0)
        render_cam(sc, fn, uvz(28.0, 29.0, 75.0), uvz(28.0, 29.0, z_tgt), ortho=68.0, clip_start=75.0 - z_cut)


if __name__ == "__main__":
    main()

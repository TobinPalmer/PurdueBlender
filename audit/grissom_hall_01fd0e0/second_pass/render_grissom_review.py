"""
Dedicated Exterior Matched-Angle + 100%-Native Interior + Cutaway Review Renderer for Grissom Hall (GRIS)
Usage:
  blender.exe --background --threads 2 --python audit/massing_grissom_hall_01fd0e0/second_pass/render_grissom_review.py < /dev/null -- <out_root> <samples> <mode:matched|interior|cutaways> [comma_view_filter]
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

ASSET_PATH = "modular/buildings/massing_grissom_hall_01fd0e0.blend"
ORIGIN_X = 218.3422
ORIGIN_Y = -138.2622
YAW_RAD = math.radians(0.612)
COS_Y = math.cos(YAW_RAD)
SIN_Y = math.sin(YAW_RAD)


def to_world(u, v, z):
    return Vector((
        ORIGIN_X + u * COS_Y - v * SIN_Y,
        ORIGIN_Y + u * SIN_Y + v * COS_Y,
        z,
    ))


def setup_cycles(sc, rx=1000, ry=640, samples=20, exposure=-0.25):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = exposure

    # Clean neutral daylight sky + soft sun (zero fake interior fill lights!)
    w = bpy.data.worlds.new("GRIS_ReviewWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.58, 0.68, 0.82, 1.0)
    bg.inputs["Strength"].default_value = 0.90
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_d = bpy.data.lights.new("GRIS_RevSun", type='SUN')
    sun_d.energy = 3.2
    sun_d.angle = math.radians(1.5)
    sun_d.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("GRIS_RevSun", sun_d)
    sun.rotation_euler = (math.radians(50), math.radians(15), math.radians(135))
    sc.collection.objects.link(sun)


def add_ground(sc):
    me = bpy.data.meshes.new("GRIS_RevGround")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=250.0)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("GRIS_RevGroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.29, 0.27, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    o = bpy.data.objects.new("GRIS_RevGround", me)
    o.location = (ORIGIN_X + 20.0, ORIGIN_Y + 30.0, -0.02)
    sc.collection.objects.link(o)


def set_cam(sc, loc_uvz, tgt_uvz, lens=28.0, ortho=None):
    cam = bpy.data.objects.get("GRIS_RevCam")
    if cam is None:
        cd = bpy.data.cameras.new("GRIS_RevCam")
        cam = bpy.data.objects.new("GRIS_RevCam", cd)
        sc.collection.objects.link(cam)
        sc.camera = cam
    p0 = to_world(*loc_uvz)
    p1 = to_world(*tgt_uvz)
    cam.location = p0
    cam.rotation_euler = (p1 - p0).to_track_quat('-Z', 'Y').to_euler()
    if ortho is not None:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 500.0


def render_matched(sc, out_ext, only=None):
    views = [
        # 1. East Grant St Colossal 4-Column Ionic Colonnade frontal closeup (matches pbuildings_1115!)
        ("matched_east_colonnade", (57.5, 29.8, 4.2), (38.5, 29.8, 7.6), 34.0),
        # 2. East Grant St oblique hero showing colonnade + North wing + Baransu piazza (matches G1!)
        ("matched_se_grant_hero", (62.0, -14.0, 4.5), (32.0, 26.0, 8.8), 32.0),
        # 3. South 1906 5-Bay Elevation & Paired-Column Classical Portico (matches pbuildings_292 & 293!)
        ("matched_south_1906", (19.65, -34.0, 3.2), (19.65, 0.0, 7.8), 30.0),
        # 4. Southwest Oblique showing 1906 South wing, West Entry Pavilion & Mid-West Annex
        ("matched_sw_oblique", (-22.0, -24.0, 5.0), (14.0, 18.0, 7.5), 32.0),
        # 5. Northwest Courtyard & Mid-West Annex oblique (matches aerial & pug-6 courtyard!)
        ("matched_nw_courtyard", (-16.0, 62.0, 12.0), (22.0, 32.0, 7.5), 34.0),
        # 6. Close-up of East Ionic Capitals, Entablature, Hanging Lantern & GRISSOM HALL Portal
        ("detail_ionic_portal", (49.0, 26.0, 5.2), (38.8, 30.2, 6.4), 38.0),
    ]
    sel = set(only.split(",")) if only else None
    for nm, loc, tgt, lens in views:
        if sel and nm not in sel:
            continue
        set_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.abspath(os.path.join(out_ext, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)
        print("RENDERED EXT:", nm)


def render_interior(sc, out_int, only=None):
    # 100% NATIVE ASSET LIGHTING — ZERO FAKE REVIEW FILL LIGHTS!
    sc.view_settings.exposure = 0.25
    views = [
        # 1. 1F Peter Wang Student Excellence Center (floating white circular ring, 4 mosaic cols, Welcome wall: pug-f!)
        ("int_f1_student_center", (23.2, 22.8, 1.75), (32.5, 32.5, 2.25), 20.0),
        # 2. 1F Student Center Advising Glass Suites & High-Top Plum Stools (pug-1!)
        ("int_f1_advising_hightop", (29.0, 31.8, 1.65), (27.8, 38.5, 1.65), 21.0),
        # 3. 1F Main Corridor & Navy-Collared Collaboration Alcove w/ Cantilevered Maple Bench (pug-7!)
        ("int_f1_corridor_alcove", (18.8, 12.6, 1.65), (10.5, 15.8, 1.55), 21.0),
        # 4. 1F GRIS 103 Active Learning Classroom (Node chairs, Purdue lectern, brick dado, oak windows: pug-4!)
        ("int_f1_gris103_class", (24.5, 3.2, 1.65), (34.0, 7.5, 1.50), 21.0),
        # 5. 1F GRIS 102 Work Cafe & High-Top Study Lounge (pug-8!)
        ("int_f1_work_cafe", (26.5, 41.2, 1.65), (32.5, 52.0, 1.55), 21.0),
        # 6. 2F Open Graduate Workstation Hub (exposed white steel trusses, lime wall, frosted desk pods: pug-2!)
        ("int_f2_grad_hub", (30.5, 21.2, 7.25), (32.5, 39.0, 7.15), 21.0),
        # 7. 2F GRIS 225 Oval Executive Conference Room (oval maple table, 14 chairs, bookshelves: pug-5!)
        ("int_f2_gris225_conf", (25.0, 3.2, 7.15), (33.5, 7.2, 6.85), 21.0),
        # 8. 2F Courtyard Teaming Room (lime accent wall, red/white chairs, courtyard view: pug-6!)
        ("int_f2_courtyard_team", (17.2, 16.2, 7.15), (12.2, 20.8, 6.95), 20.0),
        # 9. 3F Sliding-Glass Faculty Office Corridor (Room 331 style: lime soffit, teal wall, maple L-desk: pug-3!)
        ("int_f3_faculty_corridor", (28.6, 25.2, 12.15), (24.5, 38.0, 12.00), 21.0),
        # 10. 1F Restrooms Spot-Check (individual stalls w/ inset doors, marble vanity, gooseneck faucets!)
        ("int_f1_restroom", (9.2, 16.0, 1.60), (6.2, 21.0, 1.35), 20.0),
    ]
    sel = set(only.split(",")) if only else None
    for nm, loc, tgt, lens in views:
        if sel and nm not in sel:
            continue
        set_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.abspath(os.path.join(out_int, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)
        print("RENDERED INT:", nm)


def render_cutaways(out_int, samples=18):
    cuts = [
        ("cutaway_f1_first",  3.35, 36.0),
        ("cutaway_f2_second", 8.65, 42.0),
        ("cutaway_f3_third", 13.05, 48.0),
    ]
    for nm, z_cut, z_cam in cuts:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
        sc = bpy.context.scene
        setup_cycles(sc, rx=900, ry=1250, samples=samples, exposure=0.10)
        for obj in list(bpy.data.objects):
            if obj.type != 'MESH':
                continue
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            inv = obj.matrix_world.inverted()
            # Slice horizontally cleanly at z_cut
            p_co = inv @ Vector((ORIGIN_X, ORIGIN_Y, z_cut))
            p_no = (inv.to_3x3() @ Vector((0, 0, 1))).normalized()
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p_co, plane_no=p_no, clear_outer=True)
            bm.to_mesh(obj.data)
            bm.free()
        set_cam(sc, (19.0, 31.0, z_cam), (19.0, 31.0, z_cut - 1.5), ortho=68.0)
        sc.render.filepath = os.path.abspath(os.path.join(out_int, f"{nm}.png"))
        bpy.ops.render.render(write_still=True)
        print("RENDERED CUTAWAY:", nm)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out_root = argv[0] if argv else "audit/massing_grissom_hall_01fd0e0/second_pass/revision_r01"
    samples = int(argv[1]) if len(argv) > 1 else 20
    mode = argv[2] if len(argv) > 2 else "matched"
    only = argv[3] if len(argv) > 3 else None

    out_ext = os.path.join(out_root, "renders")
    out_int = os.path.join(out_root, "renders_interior")
    os.makedirs(out_ext, exist_ok=True)
    os.makedirs(out_int, exist_ok=True)

    if mode in ("matched", "interior"):
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
        sc = bpy.context.scene
        setup_cycles(sc, rx=1000, ry=640, samples=samples, exposure=-0.25)
        add_ground(sc)
        if mode == "matched":
            render_matched(sc, out_ext, only=only)
        else:
            render_interior(sc, out_int, only=only)
    elif mode == "cutaways":
        render_cutaways(out_int, samples=samples)


if __name__ == "__main__":
    main()

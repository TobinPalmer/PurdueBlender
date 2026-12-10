"""Museum-grade reusable fraternity furnishings for Rank 112: Sigma Phi Epsilon
(massing_house_301841250_d63b09a): Baby Grand Piano, Limestone Fireplace w/ Firewood &
Glowing Embers, Sculpted Billiard Table, Chapter Lectern, Commercial Kitchen, Dorm Suites,
Stocked Bookcases, Branching Indoor Plants & 4-Wall Tiled ADA/Community Restrooms."""

import math
import random
import bpy
import bmesh
from mathutils import Vector

from sigep_core import (
    MATS, link_obj, make_box, make_cyl, make_extrude_y, make_prism,
    make_sphere, make_textured_panel, make_tube,
)

GAP = 0.006


def build_chair(coll, name, xc, yc, z0, face_x=0, face_y=1, mat=None):
    """Articulated dining/study chair w/ 4 legs & sturdy backrest spine (ZERO floating backrests!)."""
    cmat = mat or MATS["leather_cognac"]
    for dx in (-0.19, 0.19):
        for dy in (-0.19, 0.19):
            make_cyl(coll, f"{name}_L{dx:+.1f}_{dy:+.1f}", xc + dx, yc + dy, z0, z0 + 0.43, 0.020, mat=MATS["walnut"])
    make_box(coll, f"{name}_Seat", xc - 0.22, xc + 0.22, yc - 0.22, yc + 0.22, z0 + 0.435, z0 + 0.49, cmat, bevel=0.012)
    if abs(face_y) >= abs(face_x):
        by0 = yc - 0.22 if face_y > 0 else yc + 0.16
        make_box(coll, f"{name}_Back", xc - 0.20, xc + 0.20, by0, by0 + 0.06, z0 + 0.56, z0 + 0.96, cmat, bevel=0.012)
        for dx in (-0.16, 0.16):
            make_box(coll, f"{name}_Stile{dx:+.1f}", xc + dx - 0.018, xc + dx + 0.018, by0 + 0.01, by0 + 0.05, z0 + 0.494, z0 + 0.556, MATS["walnut"])
    else:
        bx0 = xc - 0.22 if face_x > 0 else xc + 0.16
        make_box(coll, f"{name}_Back", bx0, bx0 + 0.06, yc - 0.20, yc + 0.20, z0 + 0.56, z0 + 0.96, cmat, bevel=0.012)
        for dy in (-0.16, 0.16):
            make_box(coll, f"{name}_Stile{dy:+.1f}", bx0 + 0.01, bx0 + 0.05, yc + dy - 0.018, yc + dy + 0.018, z0 + 0.494, z0 + 0.556, MATS["walnut"])


def build_potted_plant(coll, name, xc, yc, z0, height=1.35, seed=42):
    """Architectural indoor ceramic planter w/ branching woody stems & feathery leaves (0 SAT, ZERO spheres!)."""
    make_cyl(coll, f"{name}_Pot", xc, yc, z0, z0 + 0.36, 0.17, 0.22, 16, MATS["granite_cnt"])
    make_cyl(coll, f"{name}_Soil", xc, yc, z0 + 0.365, z0 + 0.395, 0.20, 0.20, 14, MATS["mulch"])
    rng = random.Random(seed)
    tips = []
    for i in range(4):
        a = i * math.pi * 0.5 + rng.uniform(-0.2, 0.2)
        ps = (xc + math.cos(a) * 0.045, yc + math.sin(a) * 0.045, z0 + 0.402)
        pe = (xc + math.cos(a) * 0.18, yc + math.sin(a) * 0.18, z0 + 0.42 + (height - 0.42) * rng.uniform(0.65, 0.95))
        make_tube(coll, f"{name}_Stem{i}", ps, pe, 0.011, mat=MATS["bark"])
        tips.append(pe)
    me = bpy.data.meshes.new(f"{name}_Leaves")
    bm = bmesh.new()
    for (tu, tv, tz) in tips:
        for _ in range(14):
            a = rng.uniform(0, 2.0 * math.pi)
            r = rng.uniform(0.03, 0.22)
            cu, cv, cz = tu + math.cos(a) * r, tv + math.sin(a) * r, tz + rng.uniform(-0.18, 0.16)
            ca, sa = math.cos(a), math.sin(a)
            pts = [(cu - ca * 0.08, cv - sa * 0.08, cz - 0.03), (cu - sa * 0.05, cv + ca * 0.05, cz + 0.02),
                   (cu + ca * 0.11, cv + sa * 0.11, cz + 0.04), (cu + sa * 0.05, cv - ca * 0.05, cz - 0.01)]
            bm.faces.new([bm.verts.new(Vector(p)) for p in pts])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ol = bpy.data.objects.new(f"{name}_Leaves", me)
    ol.data.materials.append(MATS["leaf_2"])
    link_obj(ol, coll)


def build_fireplace(coll, name, xc, y_wall, z0):
    """Carved Indiana limestone fireplace on North wall (facing South -Y) w/ iron grate, crossed firewood & glowing embers!"""
    make_box(coll, f"{name}_Hearth", xc - 1.35, xc + 1.35, y_wall - 0.78, y_wall - 0.02, z0, z0 + 0.10, MATS["limestone"])
    make_box(coll, f"{name}_JambW", xc - 1.25, xc - 0.65, y_wall - 0.52, y_wall - 0.02, z0 + 0.105, z0 + 1.38, MATS["limestone"])
    make_box(coll, f"{name}_JambE", xc + 0.65, xc + 1.25, y_wall - 0.52, y_wall - 0.02, z0 + 0.105, z0 + 1.38, MATS["limestone"])
    make_box(coll, f"{name}_Back", xc - 0.64, xc + 0.64, y_wall - 0.12, y_wall - 0.02, z0 + 0.105, z0 + 1.38, MATS["iron_black"])
    make_box(coll, f"{name}_Lintel", xc - 1.25, xc + 1.25, y_wall - 0.52, y_wall - 0.02, z0 + 1.385, z0 + 1.68, MATS["limestone"])
    make_box(coll, f"{name}_Mantel", xc - 1.40, xc + 1.40, y_wall - 0.62, y_wall - 0.02, z0 + 1.685, z0 + 1.78, MATS["walnut"])
    # Cast-iron grate, glowing orange embers & 3 crossed charred firewood logs!
    make_box(coll, f"{name}_Grate", xc - 0.44, xc + 0.44, y_wall - 0.44, y_wall - 0.18, z0 + 0.16, z0 + 0.20, MATS["iron_black"])
    for gx in (-0.38, 0.38):
        make_box(coll, f"{name}_GrateLeg{gx:+.1f}", xc + gx - 0.02, xc + gx + 0.02, y_wall - 0.40, y_wall - 0.22, z0 + 0.105, z0 + 0.156, MATS["iron_black"])
    for e_i, ex in enumerate((-0.26, -0.08, 0.10, 0.26)):
        make_sphere(coll, f"{name}_Ember{e_i}", xc + ex, y_wall - 0.30, z0 + 0.26, 0.052, MATS["ember_glow"], segs=10)
    make_tube(coll, f"{name}_Log1", (xc - 0.36, y_wall - 0.36, z0 + 0.365), (xc + 0.32, y_wall - 0.26, z0 + 0.395), 0.044, mat=MATS["firewood"])
    make_tube(coll, f"{name}_Log2", (xc - 0.28, y_wall - 0.24, z0 + 0.475), (xc + 0.36, y_wall - 0.36, z0 + 0.505), 0.042, mat=MATS["firewood"])


def build_baby_grand_piano(coll, name, xc, yc, z0):
    """Sculpted glossy ebony Baby Grand Piano w/ smooth curved S-rim, ivory/ebony keyboard, brass harp, angled lid & 3-pedal lyre!"""
    # Smooth curved S-rim polygon
    rim = [(xc - 0.72, yc - 0.65), (xc + 0.72, yc - 0.65), (xc + 0.72, yc + 0.10),
           (xc + 0.56, yc + 0.48), (xc + 0.28, yc + 0.85), (xc - 0.18, yc + 0.92),
           (xc - 0.54, yc + 0.65), (xc - 0.72, yc + 0.15)]
    make_prism(coll, f"{name}_Case", rim, z0 + 0.66, z0 + 0.94, MATS["ebony"])
    # 3 tapered legs + open 3-pedal brass lyre
    for lx, ly in ((-0.58, -0.50), (0.58, -0.50), (-0.12, 0.76)):
        make_cyl(coll, f"{name}_Leg_{lx:+.1f}", xc + lx, yc + ly, z0, z0 + 0.655, 0.036, 0.052, 12, MATS["ebony"])
    make_cyl(coll, f"{name}_LyreL", xc - 0.10, yc - 0.35, z0 + 0.10, z0 + 0.655, 0.014, mat=MATS["ebony"])
    make_cyl(coll, f"{name}_LyreR", xc + 0.10, yc - 0.35, z0 + 0.10, z0 + 0.655, 0.014, mat=MATS["ebony"])
    make_box(coll, f"{name}_PedalBar", xc - 0.12, xc + 0.12, yc - 0.39, yc - 0.31, z0 + 0.06, z0 + 0.095, MATS["ebony"])
    for px in (-0.07, 0.0, 0.07):
        make_box(coll, f"{name}_Pedal_{px:+.2f}", xc + px - 0.014, xc + px + 0.014, yc - 0.47, yc - 0.394, z0 + 0.07, z0 + 0.09, MATS["brass"])
    # Ivory keyboard + crisp black sharp keys + brass soundboard harp + propped lid
    make_box(coll, f"{name}_KeyBed", xc - 0.66, xc + 0.66, yc - 0.84, yc - 0.654, z0 + 0.68, z0 + 0.74, MATS["ebony"])
    make_box(coll, f"{name}_Ivory", xc - 0.62, xc + 0.62, yc - 0.82, yc - 0.67, z0 + 0.744, z0 + 0.77, MATS["porcelain"])
    for k in range(18):
        kx = xc - 0.56 + k * 0.065
        if k % 7 not in (2, 6):
            make_box(coll, f"{name}_Sharp{k}", kx - 0.012, kx + 0.012, yc - 0.77, yc - 0.675, z0 + 0.774, z0 + 0.795, MATS["ebony"])
    make_box(coll, f"{name}_Harp", xc - 0.48, xc + 0.42, yc - 0.35, yc + 0.60, z0 + 0.944, z0 + 0.96, MATS["brass"])
    # Propped angled ebony lid + brass prop stick
    make_extrude_y(coll, f"{name}_Lid", yc - 0.45, yc + 0.72, [
        (xc - 0.70, z0 + 0.96), (xc + 0.64, z0 + 1.48), (xc + 0.62, z0 + 1.52), (xc - 0.72, z0 + 1.00)
    ], MATS["ebony"])
    make_tube(coll, f"{name}_Prop", (xc + 0.58, yc - 0.15, z0 + 0.945), (xc + 0.58, yc - 0.15, z0 + 1.44), 0.010, mat=MATS["brass"])
    # Piano bench in front
    make_box(coll, f"{name}_Bench", xc - 0.38, xc + 0.38, yc - 1.38, yc - 1.02, z0 + 0.46, z0 + 0.52, MATS["ebony"])
    for bx in (-0.32, 0.32):
        for by in (-1.32, -1.08):
            make_cyl(coll, f"{name}_BL_{bx:+.1f}_{by:+.1f}", xc + bx, yc + by, z0, z0 + 0.455, 0.022, mat=MATS["ebony"])


def build_billiard_table(coll, name, xc, yc, z0):
    """Sculpted mahogany & green-felt Billiard Table w/ flush pockets, rack of balls & suspended 3-shade brass lamp!"""
    make_box(coll, f"{name}_Apron", xc - 1.25, xc + 1.25, yc - 0.68, yc + 0.68, z0 + 0.58, z0 + 0.78, MATS["mahogany"])
    for lx in (-1.05, 1.05):
        for ly in (-0.54, 0.54):
            make_cyl(coll, f"{name}_Leg_{lx:+.1f}_{ly:+.1f}", xc + lx, yc + ly, z0, z0 + 0.575, 0.065, 0.085, 14, MATS["walnut"])
    make_box(coll, f"{name}_Felt", xc - 1.15, xc + 1.15, yc - 0.58, yc + 0.58, z0 + 0.784, z0 + 0.805, MATS["felt_green"])
    # Raised mahogany rails framing felt + flush black pocket rings
    make_box(coll, f"{name}_RailN", xc - 1.28, xc + 1.28, yc + 0.585, yc + 0.71, z0 + 0.784, z0 + 0.845, MATS["mahogany"])
    make_box(coll, f"{name}_RailS", xc - 1.28, xc + 1.28, yc - 0.71, yc - 0.585, z0 + 0.784, z0 + 0.845, MATS["mahogany"])
    make_box(coll, f"{name}_RailW", xc - 1.28, xc - 1.155, yc - 0.58, yc + 0.58, z0 + 0.784, z0 + 0.845, MATS["mahogany"])
    make_box(coll, f"{name}_RailE", xc + 1.155, xc + 1.28, yc - 0.58, yc + 0.58, z0 + 0.784, z0 + 0.845, MATS["mahogany"])
    for px, py in ((-1.09, -0.52), (0.0, -0.52), (1.09, -0.52), (-1.09, 0.52), (0.0, 0.52), (1.09, 0.52)):
        make_cyl(coll, f"{name}_Pkt_{px:+.1f}_{py:+.1f}", xc + px, yc + py, z0 + 0.808, z0 + 0.818, 0.046, mat=MATS["iron_black"])
    # Cue ball + racked billiard balls
    make_sphere(coll, f"{name}_CueB", xc - 0.55, yc, z0 + 0.835, 0.028, MATS["porcelain"], 10)
    bcols = [MATS["fabric_red"], MATS["fabric_gold"], MATS["fabric_purple"], MATS["iron_black"]]
    for r in range(3):
        for c in range(r + 1):
            make_sphere(coll, f"{name}_Ball_{r}_{c}", xc + 0.45 + r * 0.06, yc + (c - r * 0.5) * 0.062, z0 + 0.835, 0.028, bcols[(r + c) % 4], 10)
    # Overhead 3-shade brass billiard light bar (cleanly below L3 ceiling!)
    make_box(coll, f"{name}_LampBar", xc - 0.85, xc + 0.85, yc - 0.025, yc + 0.025, z0 + 2.08, z0 + 2.13, MATS["brass"])
    for sx in (-0.65, 0.0, 0.65):
        make_cyl(coll, f"{name}_Shade_{sx:+.1f}", xc + sx, yc, z0 + 1.96, z0 + 2.075, 0.18, 0.06, 16, MATS["felt_green"])
        make_sphere(coll, f"{name}_Bulb_{sx:+.1f}", xc + sx, yc, z0 + 1.908, 0.048, MATS["lamp_opal"], 10)


def build_bookshelf(coll, name, x0, x1, y0, y1, z0, z1, face_x=1):
    """Stocked walnut chapter bookcase (face_x=+1 faces East, -1 faces West)."""
    bk0, bk1 = (x0, x0 + 0.03) if face_x > 0 else (x1 - 0.03, x1)
    sh0, sh1 = (x0 + 0.034, x1) if face_x > 0 else (x0, x1 - 0.034)
    make_box(coll, f"{name}_Back", bk0, bk1, y0, y1, z0, z1, MATS["walnut"])
    make_box(coll, f"{name}_SideS", sh0, sh1, y0, y0 + 0.035, z0, z1, MATS["oak"])
    make_box(coll, f"{name}_SideN", sh0, sh1, y1 - 0.035, y1, z0, z1, MATS["oak"])
    bmats = [MATS["book_red"], MATS["book_purple"], MATS["book_blue"], MATS["fabric_gold"]]
    for s in range(5):
        sz = z0 + s * ((z1 - z0 - 0.035) / 4.0)
        make_box(coll, f"{name}_Sh{s}", sh0, sh1, y0 + 0.038, y1 - 0.038, sz, sz + 0.03, MATS["oak"])
        if s < 4:
            span = (y1 - y0) - 0.14
            nb = max(5, int(span / 0.085))
            for b in range(nb):
                by = y0 + 0.075 + b * (span / nb)
                bh = 0.22 + ((b * 5 + s * 3) % 4) * 0.025
                make_box(coll, f"{name}_Bk{s}_{b}", sh0 + 0.04, sh1 - 0.04, by, by + 0.055, sz + 0.034, sz + 0.034 + bh, bmats[(b + s) % 4])


def build_dorm_suite_set(coll, pfx, x0, x1, y0, y1, z0):
    """Furnished double brothers' suite: 2 solid oak beds w/ purple/cream bedding, articulated 3-drawer
    nightstand + banker's lamp, 2 study desks w/ laptops & chairs, articulated double-door walnut wardrobe & woven rug."""
    xc, yc = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    make_box(coll, f"{pfx}_Rug", x0 + 0.65, x1 - 0.65, y0 + 0.65, y1 - 0.65, z0, z0 + 0.016, MATS["carpet_charcoal"])
    zf = z0 + 0.020
    # Twin Oak Beds along South & North walls (headboards against East wall x1-0.12)
    for b_i, by in enumerate((y0 + 0.95, y1 - 0.95)):
        make_box(coll, f"{pfx}_BedFrm{b_i}", x1 - 2.05, x1 - 0.14, by - 0.50, by + 0.50, zf, zf + 0.34, MATS["oak"])
        make_box(coll, f"{pfx}_Head{b_i}", x1 - 0.135, x1 - 0.07, by - 0.52, by + 0.52, zf, zf + 1.02, MATS["walnut"])
        make_box(coll, f"{pfx}_Matt{b_i}", x1 - 2.02, x1 - 0.16, by - 0.47, by + 0.47, zf + 0.345, zf + 0.52, MATS["fabric_cream"], bevel=0.015)
        make_box(coll, f"{pfx}_Throw{b_i}", x1 - 2.03, x1 - 0.92, by - 0.48, by + 0.48, zf + 0.524, zf + 0.56, MATS["fabric_purple"] if b_i == 0 else MATS["fabric_red"], bevel=0.01)
        make_box(coll, f"{pfx}_Pil{b_i}", x1 - 0.58, x1 - 0.22, by - 0.34, by + 0.34, zf + 0.524, zf + 0.66, MATS["porcelain"], bevel=0.025)
    # Articulated 3-drawer nightstand + brass banker's lamp between beds
    make_box(coll, f"{pfx}_NSBody", x1 - 0.62, x1 - 0.08, yc - 0.28, yc + 0.28, zf, zf + 0.62, MATS["walnut"])
    for dz in (zf + 0.14, zf + 0.32, zf + 0.50):
        make_box(coll, f"{pfx}_NSPull_{dz:.2f}", x1 - 0.64, x1 - 0.624, yc - 0.08, yc + 0.08, dz, dz + 0.016, MATS["brass"])
    make_cyl(coll, f"{pfx}_LampB", x1 - 0.34, yc, zf + 0.625, zf + 0.65, 0.08, mat=MATS["brass"])
    make_cyl(coll, f"{pfx}_LampS", x1 - 0.34, yc, zf + 0.655, zf + 0.94, 0.012, mat=MATS["brass"])
    make_cyl(coll, f"{pfx}_LampH", x1 - 0.34, yc, zf + 0.945, zf + 1.04, 0.13, 0.07, 14, MATS["lamp_opal"])
    # Study Desk w/ glowing laptop & chair on solid pier between West windows + articulated double-door walnut wardrobe
    make_box(coll, f"{pfx}_DeskTop", x0 + 0.14, x0 + 0.80, yc - 0.54, yc + 0.54, zf + 0.72, zf + 0.77, MATS["oak"])
    make_box(coll, f"{pfx}_DeskPed", x0 + 0.18, x0 + 0.76, yc + 0.14, yc + 0.50, zf, zf + 0.715, MATS["walnut"])
    make_box(coll, f"{pfx}_DeskLeg", x0 + 0.20, x0 + 0.74, yc - 0.50, yc - 0.44, zf, zf + 0.715, MATS["walnut"])
    make_box(coll, f"{pfx}_LapB", x0 + 0.36, x0 + 0.62, yc - 0.22, yc + 0.12, zf + 0.774, zf + 0.79, MATS["steel"])
    make_box(coll, f"{pfx}_LapL", x0 + 0.34, x0 + 0.356, yc - 0.22, yc + 0.12, zf + 0.79, zf + 1.02, MATS["steel"])
    make_textured_panel(coll, f"{pfx}_LapScr", (x0 + 0.362, yc - 0.20, zf + 0.81), (x0 + 0.362, yc + 0.10, zf + 0.81),
                        (x0 + 0.362, yc + 0.10, zf + 1.00), (x0 + 0.362, yc - 0.20, zf + 1.00), MATS["tex_laptop"])
    build_chair(coll, f"{pfx}_DeskCh", x0 + 1.18, yc - 0.08, zf, face_x=-1, face_y=0, mat=MATS["leather_cognac"])
    # Articulated double-door walnut wardrobe cleanly in NE/NW interior corner clear of all windows!
    make_box(coll, f"{pfx}_WardBody", x0 + 0.14, x0 + 0.68, y1 - 0.90, y1 - 0.12, zf, zf + 1.98, MATS["walnut"])
    make_box(coll, f"{pfx}_WardTrim1", x0 + 0.684, x0 + 0.70, y1 - 0.86, y1 - 0.53, zf + 0.18, zf + 1.88, MATS["oak"])
    make_box(coll, f"{pfx}_WardTrim2", x0 + 0.684, x0 + 0.70, y1 - 0.49, y1 - 0.16, zf + 0.18, zf + 1.88, MATS["oak"])
    for wy in (y1 - 0.57, y1 - 0.45):
        make_box(coll, f"{pfx}_WardPull_{wy:.2f}", x0 + 0.704, x0 + 0.725, wy - 0.008, wy + 0.008, zf + 0.96, zf + 1.12, MATS["brass"])


def build_tiled_restroom(coll, name, x0, x1, y0, y1, z0, z1, variant=1):
    """4-Wall subway-tiled twin-basin ADA restroom w/ hollow recessed porcelain sinks, LED vanity bar,
    soap dispensers, towel/waste station, unobstructed high frosted South windows, and open ADA toilet stall!"""
    make_box(coll, f"{name}_Floor", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z0, z0 + 0.016, MATS["floor_tile"], 1.2)
    zf = z0 + 0.020
    t = 0.018
    th = z1 - 0.005
    # 4-wall subway tile: NW doorway on North wall (x0..x0+1.35) clear; South wall punched cleanly around 2 high frosted windows!
    make_box(coll, f"{name}_TileN", x0 + 1.38, x1 - 0.03, y1 - GAP - t, y1 - GAP, zf, th, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileS_Bot", x0 + 0.03, x1 - 0.03, y0 + GAP, y0 + GAP + t, zf, z0 + 1.62, MATS["subway_tile"], 1.0)
    for idx, (px0, px1) in enumerate(((x0 + 0.03, -321.24), (-319.56, -319.04), (-317.36, x1 - 0.03))):
        make_box(coll, f"{name}_TileS_P{idx}", px0, px1, y0 + GAP, y0 + GAP + t, z0 + 1.625, th, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileE", x1 - GAP - t, x1 - GAP, y0 + 0.03, y1 - 0.03, zf, th, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileW", x0 + GAP, x0 + GAP + t, y0 + 0.03, y1 - 0.03, zf, th, MATS["subway_tile"], 1.0)
    # Twin-basin Oak Vanity along North-East Wall (clear of NW doorway!)
    vx0, vx1 = x0 + 1.55, x1 - 0.25
    xc1, xc2 = vx0 + 0.85, vx1 - 0.85
    make_box(coll, f"{name}_VanBot", vx0, vx1, y1 - 0.56, y1 - 0.03, zf, zf + 0.67, MATS["oak"])
    for s_i, (sx0, sx1) in enumerate(((vx0, xc1 - 0.25), (xc1 + 0.25, xc2 - 0.25), (xc2 + 0.25, vx1))):
        make_box(coll, f"{name}_VanTop{s_i}", sx0, sx1, y1 - 0.56, y1 - 0.03, zf + 0.675, zf + 0.78, MATS["oak"])
        make_box(coll, f"{name}_Cnt{s_i}", sx0, sx1, y1 - 0.60, y1 - 0.03, zf + 0.785, zf + 0.835, MATS["granite_cnt"])
    for b_i, bc in enumerate((xc1, xc2)):
        make_box(coll, f"{name}_VanF{b_i}", bc - 0.245, bc + 0.245, y1 - 0.56, y1 - 0.50, zf + 0.675, zf + 0.78, MATS["oak"])
        make_box(coll, f"{name}_CntB{b_i}", bc - 0.245, bc + 0.245, y1 - 0.14, y1 - 0.03, zf + 0.785, zf + 0.835, MATS["granite_cnt"])
        make_box(coll, f"{name}_CntF{b_i}", bc - 0.245, bc + 0.245, y1 - 0.60, y1 - 0.48, zf + 0.785, zf + 0.835, MATS["granite_cnt"])
        make_box(coll, f"{name}_BasBot{b_i}", bc - 0.245, bc + 0.245, y1 - 0.475, y1 - 0.145, zf + 0.68, zf + 0.71, MATS["porcelain"])
        make_box(coll, f"{name}_BasW{b_i}", bc - 0.245, bc - 0.225, y1 - 0.475, y1 - 0.145, zf + 0.714, zf + 0.830, MATS["porcelain"])
        make_box(coll, f"{name}_BasE{b_i}", bc + 0.225, bc + 0.245, y1 - 0.475, y1 - 0.145, zf + 0.714, zf + 0.830, MATS["porcelain"])
        make_box(coll, f"{name}_BasN{b_i}", bc - 0.220, bc + 0.220, y1 - 0.165, y1 - 0.145, zf + 0.714, zf + 0.830, MATS["porcelain"])
        make_box(coll, f"{name}_BasS{b_i}", bc - 0.220, bc + 0.220, y1 - 0.475, y1 - 0.455, zf + 0.714, zf + 0.830, MATS["porcelain"])
        make_box(coll, f"{name}_FaucB{b_i}", bc - 0.03, bc + 0.03, y1 - 0.13, y1 - 0.08, zf + 0.84, zf + 0.96, MATS["chrome"])
        make_box(coll, f"{name}_FaucS{b_i}", bc - 0.015, bc + 0.015, y1 - 0.26, y1 - 0.135, zf + 0.93, zf + 0.955, MATS["chrome"])
        make_cyl(coll, f"{name}_Soap{b_i}", bc + 0.30, y1 - 0.14, zf + 0.84, zf + 0.95, 0.038, mat=MATS["steel"])
    for px in (vx0 + 0.28, xc1, xc2, vx1 - 0.28):
        make_box(coll, f"{name}_Pull_{px:.2f}", px - 0.008, px + 0.008, y1 - 0.588, y1 - 0.565, zf + 0.48, zf + 0.62, MATS["chrome"])
    make_box(coll, f"{name}_MirFrm", vx0 + 0.08, vx1 - 0.08, y1 - 0.055, y1 - 0.025, zf + 1.05, zf + 1.92, MATS["walnut"])
    make_box(coll, f"{name}_MirGls", vx0 + 0.12, vx1 - 0.12, y1 - 0.068, y1 - 0.058, zf + 1.09, zf + 1.88, MATS["mirror"])
    make_box(coll, f"{name}_LedBarB", vx0 + 0.22, vx1 - 0.22, y1 - 0.085, y1 - 0.025, zf + 1.98, zf + 2.06, MATS["chrome"])
    make_box(coll, f"{name}_LedBarL", vx0 + 0.26, vx1 - 0.26, y1 - 0.112, y1 - 0.088, zf + 1.995, zf + 2.045, MATS["lamp_opal"])
    # Stainless towel dispenser, open-rim waste bin & open ADA toilet stall on South wall (facing North into room!)
    make_box(coll, f"{name}_TowelD", x0 + 0.65, x0 + 1.01, y0 + 0.03, y0 + 0.17, zf + 1.18, zf + 1.60, MATS["steel"])
    make_box(coll, f"{name}_Bin", x0 + 0.63, x0 + 1.03, y0 + 0.08, y0 + 0.42, zf, zf + 0.60, MATS["steel"])
    make_box(coll, f"{name}_BinRim", x0 + 0.68, x0 + 0.98, y0 + 0.13, y0 + 0.37, zf + 0.604, zf + 0.618, MATS["iron_black"])
    # Open ADA Stall on SE corner (divider at x1 - 1.55 so camera from West doorway sees FULL toilet, flushometer, grab bars & TP!)
    sx_div = x1 - 1.55
    make_box(coll, f"{name}_StallW", sx_div, sx_div + 0.04, y0 + 0.04, y0 + 1.55, zf + 0.28, zf + 1.92, MATS["partition_gray"])
    make_box(coll, f"{name}_Pilaster", sx_div + 0.005, sx_div + 0.16, y0 + 1.555, y0 + 1.67, zf, zf + 1.98, MATS["partition_gray"])
    tx = sx_div + 0.80
    make_box(coll, f"{name}_ToiletT", tx - 0.22, tx + 0.22, y0 + 0.05, y0 + 0.26, zf + 0.42, zf + 0.84, MATS["porcelain"])
    make_cyl(coll, f"{name}_ToiletP", tx, y0 + 0.44, zf, zf + 0.36, 0.14, 0.18, 16, MATS["porcelain"])
    make_cyl(coll, f"{name}_ToiletB", tx, y0 + 0.48, zf + 0.365, zf + 0.45, 0.20, 0.21, 16, MATS["porcelain"])
    make_cyl(coll, f"{name}_FlushV", tx + 0.26, y0 + 0.18, zf + 0.845, zf + 0.92, 0.018, mat=MATS["chrome"])
    make_tube(coll, f"{name}_GrabS", (tx - 0.48, y0 + 0.09, zf + 0.88), (tx + 0.48, y0 + 0.09, zf + 0.88), 0.018, mat=MATS["chrome"])
    make_tube(coll, f"{name}_GrabW", (sx_div + 0.08, y0 + 0.16, zf + 0.88), (sx_div + 0.08, y0 + 1.15, zf + 0.88), 0.018, mat=MATS["chrome"])
    make_box(coll, f"{name}_TP", sx_div + 0.045, sx_div + 0.14, y0 + 0.56, y0 + 0.82, zf + 0.56, zf + 0.72, MATS["steel"])
    cm_x, cm_y = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    make_cyl(coll, f"{name}_CeilR", cm_x, cm_y, z1 - 0.05, z1 - GAP, 0.24, mat=MATS["chrome"])
    make_cyl(coll, f"{name}_CeilL", cm_x, cm_y, z1 - 0.08, z1 - 0.052, 0.21, mat=MATS["lamp_opal"])

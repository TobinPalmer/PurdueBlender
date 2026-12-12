"""Potter Engineering second pass: roof, penthouse, entrances, dock, lean-to, plaza deck, 1S05 (exterior part B)."""
import math

from mathutils import Vector

from build_potter_engineering_lib import (SMOOTH, Frame, add_poly, box, bucket, fbox, prism, quad_up, rects_minus, seg_frame, shrub)
from build_potter_engineering_ext_a import (BRICK, CONC, COP, FOUND, FR, GL, PRE, WALL, Z1, ZF, ZR, holes_wall, window_unit, door_unit)

MEM, EQ, RAIL = "POTR_SP_Roof_Membrane", "POTR_SP_Equipment", "POTR_SP_Rail_Metal"
RED, PLANT, MULCH, BOLL = "POTR_SP_RedMetal_StandingSeam", "POTR_SP_Planting", "POTR_SP_Mulch", "POTR_SP_Bollard_Yellow"
BARK = "POTR_SP_Tree_Bark"
AHU, LIGHT, DECK = "POTR_SP_Interior_AHU", "POTR_SP_Interior_LightPanel", "POTR_SP_Interior_SteelDeck"

# Plan rectangles of the full-height block (x0, y0, x1, y1, exterior flags W, S, E, N)
RECTS = [
    (8.7, -7.5, 18.3, 42.0, (1, 1, 0, 1)),
    (18.3, -7.5, 25.4, 2.15, (0, 1, 1, 0)),
    (18.3, 2.15, 25.4, 42.0, (0, 0, 0, 0)),
    (18.3, 42.0, 25.4, 51.75, (1, 0, 0, 1)),
    (25.4, 2.15, 48.3, 51.75, (0, 1, 0, 1)),
    (48.3, 2.15, 52.7, 51.75, (0, 0, 0, 0)),
    (52.7, 2.67, 58.3, 51.19, (0, 1, 1, 1)),
]
ROOF_HOLES = [(15.5, 31.95, 18.3, 36.25)]  # 4S04 stair to the penthouse arm (r03: NW core re-trace, see int_a S1S03)
PH_STRIP = (27.3, 11.0, 39.9, 43.0)
PH_ARM = (15.0, 31.0, 27.3, 39.0)


def plate_rects(inset):
    return [(x0 + w * inset, y0 + s * inset, x1 - e * inset, y1 - n * inset) for x0, y0, x1, y1, (w, s, e, n) in RECTS]


def under(mat_top, mat_bot):
    return lambda nn: mat_bot if nn.z < -0.9 else (mat_top if nn.z > 0.9 else None)


def cyl(acc, cx, cy, r, z0, z1, mat, n=16):
    prism(acc, [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z0) for k in range(n)], (0, 0, z1 - z0), mat)


def rail_run(acc, p0, p1, h=0.92, posts=2):
    p0, p1 = Vector(p0), Vector(p1)
    for k in range(posts):
        q = p0.lerp(p1, k / max(1, posts - 1))
        box(acc, q.x - 0.025, q.y - 0.025, q.z, q.x + 0.025, q.y + 0.025, q.z + h, RAIL)
    a = p0 + Vector((0, 0, h))
    d = p1 - p0
    side = Vector((-d.y, d.x, 0)).normalized() * 0.025
    up = Vector((0, 0, 0.025))
    prism(acc, [a - side - up, a + side - up, a + side + up, a - side + up], d, RAIL)


def paneled(acc, F, s0, s1, d0, d1, z0, z1, pitch=1.5, rim=0.12, depth=0.08):
    """r04: recessed fascia panels (review_r03 item 2; E: study_2016_loading_dock.jpeg, cam68): a back field set
    `depth` behind the face, with full-depth rims along the top, the bottom and at each panel joint and end."""
    fbox(acc, F, s0, s1, d0, d1 - depth, z0, z1, PRE)
    fbox(acc, F, s0, s1, d1 - depth, d1, z0, z0 + rim, PRE)
    fbox(acc, F, s0, s1, d1 - depth, d1, z1 - rim, z1, PRE)
    n = max(1, round((s1 - s0) / pitch))
    for k in range(0, n + 1):
        s = s0 + (s1 - s0) * k / n
        a, b = (s0, s0 + rim) if k == 0 else ((s1 - rim, s1) if k == n else (s - rim / 2, s + rim / 2))
        fbox(acc, F, a, b, d1 - depth, d1, z0 + rim, z1 - rim, PRE)


def steps_down(acc, x0, x1, y_edge, direction, top=0.61, n=4, g=0.3, along="y"):
    """Concrete steps from a landing edge down to grade 0 (n risers, n-1 step blocks)."""
    h = top / n
    for i in range(n - 1):
        a, b = y_edge + direction * i * g, y_edge + direction * (i + 1) * g
        z = top - (i + 1) * h
        if along == "y":
            box(acc, x0, a, 0.0, x1, b, z, CONC)
        else:
            box(acc, a, x0, 0.0, b, x1, z, CONC)


def exhaust_unit(eq, x, y, z, w=1.4, h=3.6):
    """r03: lab exhaust fan on a curb with a tall round stack (light base + housing + stack, as in the 2023 ortho)."""
    c = w / 2
    box(eq, x - c, y - c, z, x + c, y + c, z + 0.35, CONC)
    box(eq, x - c + 0.15, y - c + 0.15, z + 0.35, x + c - 0.15, y + c - 0.15, z + 1.25, EQ)
    cyl(eq, x, y, 0.22 * w / 1.4, z + 1.25, z + h, EQ, 12)
    cyl(eq, x, y, 0.27 * w / 1.4, z + h - 0.12, z + h, EQ, 12)


def build_roof():
    acc = bucket("POTR_SP_Ext_Roof_Membrane", "E")
    for r in plate_rects(0.3):
        for (x0, y0, x1, y1) in rects_minus(r, ROOF_HOLES):
            box(acc, x0, y0, 13.06, x1, y1, ZR, MEM, under(MEM, CONC))
    eq = bucket("POTR_SP_Ext_Roof_Equipment", "Est")
    # r03: exhaust fans with stacks placed from the 2023 ortho (indianamap_ortho_potter_2023; light bases + north
    # shadows; positions +/-0.7 m, heights from shadow lengths) [Est]. The first-pass boxes, hatch and small vents
    # are gone: the ortho shows none of them.
    for (x, y) in ((41.6, 38.3), (41.6, 36.6), (41.2, 34.4), (42.7, 33.8), (44.2, 33.6), (45.0, 38.4), (45.0, 36.8),
                   (48.2, 39.6), (48.2, 38.0), (47.4, 34.6), (50.6, 36.6), (50.0, 34.4),
                   (41.7, 23.4), (41.7, 21.8), (45.0, 23.4), (45.0, 21.8),
                   (21.0, 5.6), (19.6, 0.4), (21.5, -1.0), (23.6, -0.3)):
        exhaust_unit(eq, x, y, ZR)
    box(eq, 40.4, 16.6, ZR, 42.6, 17.8, ZR + 0.35, CONC)
    box(eq, 40.6, 16.8, ZR + 0.35, 42.4, 17.6, ZR + 1.25, EQ)
    cyl(eq, 41.5, 17.2, 0.25, ZR + 1.25, ZR + 3.8, EQ, 12)
    for x in (27.0, 28.3):
        exhaust_unit(eq, x, 44.6, ZR, w=1.0, h=3.2)
    # three round mushroom vents near the west edge (dark domes with lit south sides in the ortho; light caps in cam18)
    for (y, s) in ((30.8, 0.7), (28.6, 1.0), (25.4, 1.0)):
        cyl(eq, 14.0, y, 0.45 * s, ZR, ZR + 0.9 * s, EQ, 16)
        cyl(eq, 14.0, y, 0.75 * s, ZR + 0.9 * s, ZR + 1.15 * s, EQ, 16)
    # expansion-joint curb across the east roof (dark line at y 32.2 in the ortho)
    box(eq, 40.1, 32.0, ZR, 57.9, 32.4, ZR + 0.3, MEM)
    # two minor vents seen in the 2023 ortho (research answer RA9 b, commit a659c95d): a small curb vent at
    # (45.3, 8.1) and a tiny round vent at (21.0, 4.1) [Est: sizes]
    box(eq, 44.95, 7.75, ZR, 45.65, 8.45, ZR + 0.35, FR)
    cyl(eq, 21.0, 4.1, 0.15, ZR, ZR + 0.5, EQ, 12)


def ph_wall(acc, accg, accfr, x0, y0, x1, y1, z0, zroof, ztop, windows=True):
    F, L = seg_frame(x0, y0, x1, y1)
    nb = max(1, round(L / 3.25))
    m = L / nb
    holes = []
    if windows and z0 < 15.3:
        holes = [(m * (i + 0.5) - 0.3, m * (i + 0.5) + 0.3, 15.3, 15.9) for i in range(nb)]
    holes_wall(acc, F, 0.0, L, -0.3, 0.0, z0, zroof, holes, PRE, mat_in=WALL)
    holes_wall(acc, F, 0.0, L, -0.3, 0.0, zroof, ztop, [], PRE)
    fbox(acc, F, -0.02, L + 0.02, -0.34, 0.06, ztop, ztop + 0.08, COP)
    for i in range(1, nb):
        fbox(acc, F, m * i - 0.1, m * i + 0.1, 0.0, 0.12, z0, ztop, PRE)
    for (a, b, za, zb) in holes:
        window_unit(accfr, accg, None, F, (a + b) / 2, b - a, za, zb, -0.15, sill=False, fw=0.03)


def ph_strip_wall(acc, x0, y0, x1, y1, z0, zroof, ztop, ext_end=False, zb=14.0, pitch=1.8, s_start=0.0, face_len=None):
    """r03 [E: cam18 2015, native px x 352-680, y 222-292]: cream precast band with vertical fins between a sill
    band and a plain cornice, over a dark brick base; no windows. Fin pitch 1.8 m [M/Est, 2026-12-07 ~23:26Z]:
    cam18 autocorrelation gives a 19 px period on the west face (~10.4-11.7 px/m there -> 1.6-1.8 m) and 10-11 px
    on the ~70 px south face (6.5-7 bays of 12.6 m). Research answer RA9 a (commit a659c95d) confirms ~1.80 m: west
    face 18 bays / 19 fins incl. both corners (2 interior fins north of the 4S04 arm, 3-4 hidden behind it, 12 south
    of it), south face 7 bays / 8 fins. The earlier 1.07 m pitch drew about twice as many fins as the photo shows.
    s_start/face_len keep one fin rhythm along a face split into segments (the west face around the arm).
    East/north faces assumed to match the west [Est]. ext_end closes the cornice at a convex corner."""
    F, L = seg_frame(x0, y0, x1, y1)
    e = 0.12 if ext_end else 0.0
    if z0 < zb:
        holes_wall(acc, F, 0.0, L, -0.3, 0.0, z0, zb, [], BRICK, mat_in=WALL)
    za = max(z0, zb)
    holes_wall(acc, F, 0.0, L, -0.3, 0.0, za, zroof, [], PRE, mat_in=WALL)
    holes_wall(acc, F, 0.0, L, -0.3, 0.0, zroof, ztop, [], PRE)
    zc = ztop - 1.35
    fbox(acc, F, 0.0, L + e, 0.0, 0.12, max(za, zc), ztop, PRE)
    fbox(acc, F, -0.02, L + e + 0.02, -0.34, 0.14, ztop, ztop + 0.08, COP)
    if za < zc:
        zf = za
        if z0 < zb:
            fbox(acc, F, 0.0, L + e, 0.0, 0.12, zb, zb + 0.15, PRE)
            zf = zb + 0.15
        fl = face_len or L
        nb = max(1, round(fl / pitch))
        m = fl / nb
        for i in range(1, nb):
            s = m * i - s_start
            if 0.15 < s < L - 0.15:
                fbox(acc, F, s - 0.1, s + 0.1, 0.0, 0.12, zf, zc, PRE)


def ph_brick_wall(acc, x0, y0, x1, y1, z0, zroof, ztop, holes=()):
    """r03 [E: cam18 2015]: the 4S04 arm is windowless red-brown brick with a thin pale coping. holes: door openings
    (s0, s1, za, zb) in the wall frame."""
    F, L = seg_frame(x0, y0, x1, y1)
    holes_wall(acc, F, 0.0, L, -0.3, 0.0, z0, zroof, list(holes), BRICK, mat_in=WALL)
    holes_wall(acc, F, 0.0, L, -0.3, 0.0, zroof, ztop, [], BRICK)
    fbox(acc, F, -0.02, L + 0.02, -0.34, 0.06, ztop, ztop + 0.08, COP)


def roof_door(acc, F, a, b, za, zb):
    """r03 (RA10 b, commit b724f5c8: potter_study.pdf p.57): ~1.5 m double roof-access door from the 4S04 arm onto
    the main roof. Dark hollow-metal pair with vertical pulls in a dark frame, set mid-wall [Est: leaf type, colour,
    height]."""
    for (s0, s1, z0, z1) in ((a, b, zb - 0.06, zb), (a, a + 0.06, za, zb), (b - 0.06, b, za, zb)):
        fbox(acc, F, s0, s1, -0.2, -0.1, z0, z1, FR)
    w = (b - a - 0.12 - 0.006) / 2
    for k in range(2):
        la = a + 0.06 + k * (w + 0.006)
        fbox(acc, F, la, la + w, -0.1725, -0.1275, za, zb - 0.06, FR)
        hs = la + w - 0.12 if k == 0 else la + 0.12
        fbox(acc, F, hs - 0.015, hs + 0.015, -0.1275, -0.09, za + 0.9, za + 1.25, RAIL)


def build_penthouse():
    acc = bucket("POTR_SP_Ext_Penthouse_Precast", "E")
    accb = bucket("POTR_SP_Ext_Penthouse_Arm_Brick", "E")
    accr = bucket("POTR_SP_Ext_Penthouse_Roof", "E")
    sx0, sy0, sx1, sy1 = PH_STRIP
    ax0, ay0, ax1, ay1 = PH_ARM
    S_TOP, S_ROOF, A_TOP, A_ROOF = 18.9, 18.3, 18.0, 17.2
    ph_strip_wall(acc, sx0, sy0, sx1, sy0, ZR, S_ROOF - 0.3, S_TOP, True)
    ph_strip_wall(acc, sx1, sy0, sx1, sy1, ZR, S_ROOF - 0.3, S_TOP, True)
    ph_strip_wall(acc, sx1, sy1, sx0, sy1, ZR, S_ROOF - 0.3, S_TOP, True)
    ph_strip_wall(acc, sx0, sy1, sx0, ay1, ZR, S_ROOF - 0.3, S_TOP, face_len=sy1 - sy0)
    door = (sx0 - 25.5, sx0 - 24.0, ZR, ZR + 2.2)  # r03 (RA10 b): roof door at x 24.0-25.5 in the arm's north wall
    ph_brick_wall(accb, sx0, ay1, ax0, ay1, ZR, A_ROOF - 0.3, A_TOP, [door])
    roof_door(bucket("POTR_SP_Ext_Penthouse_Roof_Door", "E"), seg_frame(sx0, ay1, ax0, ay1)[0], *door)
    ph_brick_wall(accb, ax0, ay1, ax0, ay0, ZR, A_ROOF - 0.3, A_TOP)
    ph_brick_wall(accb, ax0, ay0, sx0, ay0, ZR, A_ROOF - 0.3, A_TOP)
    ph_strip_wall(acc, sx0, ay0, sx0, sy0, ZR, S_ROOF - 0.3, S_TOP, True, s_start=sy1 - ay0, face_len=sy1 - sy0)
    ph_strip_wall(acc, sx0, ay1, sx0, ay0, A_ROOF, S_ROOF - 0.3, S_TOP, s_start=sy1 - ay1, face_len=sy1 - sy0)
    box(accr, sx0 + 0.28, sy0 + 0.28, S_ROOF - 0.3, sx1 - 0.28, sy1 - 0.28, S_ROOF, MEM, under(MEM, DECK))
    box(accr, ax0 + 0.28, ay0 + 0.28, A_ROOF - 0.3, sx0 + 0.3, ay1 - 0.28, A_ROOF, MEM, under(MEM, DECK))
    # r03: no boxes on the strip roof in the 2023 ortho; three dark ~0.9 m hatches/louvred vents at the research
    # lead's ortho fit (RA9 b, commit a659c95d: (24.1, 36.6), (26.0, 35.5), (27.7, 36.1)); the third sits 0.4 m east
    # of the fit (x 28.1, strip roof) so it clears the strip's west parapet at x 27.3-27.6 [Est: sizes]
    eq = bucket("POTR_SP_Ext_Roof_Equipment", "Est")
    for (x, y, z) in ((24.1, 36.6, A_ROOF), (26.0, 35.5, A_ROOF), (28.1, 36.1, S_ROOF)):
        box(eq, x - 0.45, y - 0.45, z, x + 0.45, y + 0.45, z + 0.35, FR)
    # penthouse interior: floor finish, air handlers, ducts, lights
    ins = bucket("POTR_SP_Interior_Penthouse_Floor", "Est")
    for r in ((sx0 + 0.3, sy0 + 0.3, sx1 - 0.3, sy1 - 0.3), (ax0 + 0.3, ay0 + 0.3, sx0 + 0.3, ay1 - 0.3)):
        for (x0, y0, x1, y1) in rects_minus(r, ROOF_HOLES):
            quad_up(ins, x0, y0, x1, y1, ZR + 0.004, CONC)
    ah = bucket("POTR_SP_Interior_Penthouse_AHUs", "Est")
    for (x0, y0, x1, y1, h) in ((29.0, 13.5, 37.6, 19.5, 2.7), (29.0, 22.0, 37.6, 28.0, 2.7), (29.4, 32.5, 37.6, 40.6, 2.9),
                                (19.6, 32.0, 26.2, 34.9, 2.0), (19.6, 35.9, 26.2, 37.4, 2.0)):  # r03: 1.2 m kept clear to the roof door
        box(ah, x0, y0, ZR + 0.15, x1, y1, ZR + 0.15 + h, AHU)
        box(ah, x0 - 0.1, y0 - 0.1, ZR, x1 + 0.1, y1 + 0.1, ZR + 0.15, CONC)
        for k in range(1, int((x1 - x0) / 1.6)):
            x = x0 + k * 1.6
            box(ah, x - 0.02, y0 - 0.03, ZR + 0.3, x + 0.02, y0, ZR + h, FR)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        top = (S_ROOF if x0 >= sx0 else A_ROOF) - 0.3
        box(ah, cx - 0.7, cy - 0.6, ZR + 0.15 + h, cx + 0.7, cy + 0.6, top, EQ)
    for (x0, x1, y, z) in ((28.5, 38.5, 21.0, S_ROOF - 0.35), (28.5, 38.5, 30.5, S_ROOF - 0.35), (16.5, 26.5, 35.4, A_ROOF - 0.35)):
        box(ah, x0, y - 0.6, z - 0.9, x1, y + 0.6, z, EQ)
    lt = bucket("POTR_SP_Interior_Penthouse_Lights", "Est")
    for y in (14.0, 20.5, 26.5, 31.0, 36.5, 41.5):
        for x in (29.0, 33.6, 38.2):
            box(lt, x - 0.6, y - 0.08, S_ROOF - 0.42, x + 0.6, y + 0.08, S_ROOF - 0.36, LIGHT)
    for x in (17.0, 21.5, 25.5):
        box(lt, x - 0.6, 31.6, A_ROOF - 0.42, x + 0.6, 31.76, A_ROOF - 0.36, LIGHT)
    for y in (33.1, 36.6):
        box(lt, 16.0, y, A_ROOF - 0.49, 17.18, y + 0.14, A_ROOF - 0.43,
            "POTR_SP_Interior_StripLight")
    box(lt, 18.65, 33.9, A_ROOF - 0.49, 19.83, 34.04, A_ROOF - 0.43,
        "POTR_SP_Interior_StripLight")


def build_entrances():
    can = bucket("POTR_SP_Ext_Entrance_Canopies", "E")
    site = bucket("POTR_SP_Ext_Entrance_Steps_Landings", "E")
    rail = bucket("POTR_SP_Ext_Entrance_Rails", "Est")
    pl = bucket("POTR_SP_Ext_Site_Planting", "Est")
    # --- NE corner entrance (doors in the NE bay, y 51.19) ---
    # r03 [E: cam68 2020 NE crop]: the canopy runs from the tower east wall (embedded 0.1 m) to one brick pier at its
    # east end; 3 fascia panels on the north face; no west fascia. The tower egress door (x 52.7, y 52.0-53.46) opens
    # onto the landing, so the landing reaches the tower and the west guard rail is gone.
    box(can, 52.6, 51.19, 3.55, 57.0, 54.0, 3.85, PRE, under(MEM, PRE))
    paneled(can, Frame(57.0, 54.0, -1, 0), 0.0, 4.4, -0.2, 0.0, 3.1, 4.0)
    paneled(can, Frame(57.0, 51.19, 0, 1), 0.0, 2.81, -0.2, 0.0, 3.1, 4.0)
    box(can, 56.6, 53.5, 0.0, 57.05, 53.95, 3.1, BRICK)
    box(site, 52.7, 51.19, 0.0, 57.4, 53.9, 0.61, CONC)
    steps_down(site, 53.6, 56.8, 53.9, +1)
    for x in (53.75, 56.45):
        rail_run(rail, (x, 53.9, 0.61), (x, 54.8, 0.15), posts=2)
    rail_run(rail, (57.35, 51.4, 0.61), (57.35, 53.85, 0.61), posts=3)
    box(pl, 57.45, 51.19, 0.0, 58.6, 54.6, 0.15, MULCH)  # r04: planter bed kept, shrubs removed (review_r03 item 7)
    # --- SE corner entrance (doors in the SE bay, y 2.67) ---
    # r03 [E: dscf1157 SE photo, RA7 f]: the canopy abuts the SE tower east wall (x 52.7, embedded 0.1 m) like the NE
    # one; 3 fascia panels on the south face, 2 on the east return, no west fascia; one brick pier at the SE corner
    # replaces the two precast posts (which stood on the landing edge 0.61 m above grade).
    box(can, 52.6, -2.0, 3.55, 58.8, 2.67, 3.85, PRE, under(MEM, PRE))
    paneled(can, Frame(52.6, -2.0, 1, 0), 0.0, 6.2, -0.2, 0.0, 3.1, 4.0, 2.1)
    paneled(can, Frame(58.8, -2.0, 0, 1), 0.0, 4.67, -0.2, 0.0, 3.1, 4.0, 2.3)
    box(can, 58.3, -1.98, 0.0, 58.75, -1.5, 3.1, BRICK)
    # Public SE approach: full-width south flight into a raised terrace, with
    # a shorter upper flight under the canopy (2017 SE Street View; DSCF1157).
    box(site, 52.7, -2.5, 0.0, 58.8, 2.67, 0.61, CONC)
    box(site, 49.2, -4.75, 0.0, 58.1, -2.5, 0.46, CONC)
    box(site, 49.2, -2.5, 0.0, 52.7, -1.8, 0.46, CONC)
    steps_down(site, 49.75, 57.55, -4.75, -1, top=0.46, n=4, g=0.36)
    for x0, x1 in ((49.3, 49.75), (57.55, 58.0)):
        prism(site, [(x0, -6.0, 0.0), (x0, -4.0, 0.0),
                     (x0, -4.0, 0.63), (x0, -6.0, 0.12)],
              (x1 - x0, 0, 0), BRICK)
        prism(site, [(x0 - 0.025, -6.0, 0.12), (x0 - 0.025, -4.0, 0.63),
                     (x0 - 0.025, -4.0, 0.68), (x0 - 0.025, -6.0, 0.17)],
              (x1 - x0 + 0.05, 0, 0), COP)
    for x in (49.88, 53.5, 57.42):
        rail_run(rail, (x, -5.82, 0.11), (x, -4.68, 0.46), posts=3)
    rail_run(rail, (58.70, -2.4, 0.61), (58.70, 2.5, 0.61), posts=3)
    rail_run(rail, (49.31, -4.0, 0.46), (49.31, -2.51, 0.46), posts=2)


def build_south_ramp():
    # Civil study p. 67 registers the west end of the south terrace.
    # The ramp photo establishes brick cheeks, light coping, and the center rail.
    ramp = bucket("POTR_SP_Ext_South_Terrace_Ramp", "M")
    rail = bucket("POTR_SP_Ext_Entrance_Rails", "Est")
    # The approach must turn clear of the projection which ends at x = 25.4.
    x0, x1, y0, y1 = 27.20, 33.30, -7.30, -5.22
    foot, deck = 0.025, 0.46
    # The low landing opens directly to the south with clear space for the
    # turn from the walkway. The level upper landing opens into the terrace.
    box(ramp, 25.62, -8.12, 0.0, x0, y1, foot, CONC)
    shape = [(x0, y0, 0.0), (x1, y0, 0.0), (x1, y0, deck), (x0, y0, foot)]
    prism(ramp, shape, (0, y1 - y0, 0), CONC)
    for y in (y0 - 0.25, y1):
        cheek = [(x0, y, 0.0), (x1, y, 0.0), (x1, y, deck + 0.29), (x0, y, 0.31)]
        prism(ramp, cheek, (0, 0.25, 0), BRICK)
        cap = [(x0, y - 0.025, 0.31), (x1, y - 0.025, deck + 0.29),
               (x1, y - 0.025, deck + 0.35), (x0, y - 0.025, 0.37)]
        prism(ramp, cap, (0, 0.30, 0), COP)
    ym = (y0 + y1) / 2
    rail_run(rail, (x0 + 0.12, ym, foot + 0.01), (x1 - 0.13, ym, deck - 0.01), posts=4)
    box(ramp, x1, y0, 0.0, 35.05, -4.75, deck, CONC)
    box(ramp, 35.05, -6.25, 0.0, 49.2, -4.75, deck, CONC)


def build_dock():
    acc = bucket("POTR_SP_Ext_Dock_Canopy", "E")
    plat = bucket("POTR_SP_Ext_Dock_Platform", "Est")
    box(acc, 6.0, 42.0, 4.5, 18.3, 46.5, 4.9, CONC, under(MEM, CONC))
    # r03: 6 fascia panels on the long north face (RA7 f: study_2016_loading_dock.jpeg); west return stays 3 (Est)
    paneled(acc, Frame(18.3, 46.5, -1, 0), 0.0, 12.3, -0.25, 0.0, 4.1, 5.3, 2.05)
    paneled(acc, Frame(6.0, 46.5, 0, -1), 0.0, 4.5, -0.25, 0.0, 4.1, 5.3, 1.5)
    fbox(acc, Frame(18.3, 46.5, -1, 0), 0.0, 12.3, -0.28, 0.03, 5.3, 5.38, COP)
    fbox(acc, Frame(6.0, 46.5, 0, -1), 0.0, 4.5, -0.28, 0.03, 5.3, 5.38, COP)
    # r04: clear-span front; only the two west-end columns (over the plaza, beyond the building) stay. The r03 columns
    # at x 10.3 / 14.3 are gone (review_r03 item 2; E: study_2016_loading_dock.jpeg shows an open dock front)
    for (x, y) in ((6.35, 46.1), (6.35, 42.4)):
        box(acc, x - 0.2, y - 0.2, 0.0, x + 0.2, y + 0.2, 4.5, CONC)
    box(plat, 8.7, 42.0, 0.0, 18.3, 44.5, 0.61, CONC)
    box(plat, 8.7, 44.42, 0.61, 18.3, 44.5, 0.615, BOLL)  # yellow safety edge (E: study_2016_loading_dock.jpeg)
    for x in (9.5, 11.5, 13.5, 15.5):
        box(plat, x - 0.25, 44.5, 0.12, x + 0.25, 44.62, 0.55, "POTR_SP_Interior_Furniture_Dark")
    rail_run(bucket("POTR_SP_Ext_Entrance_Rails", "Est"), (8.9, 42.2, 0.61), (8.9, 44.3, 0.61), posts=3)
    # r04: overhead roll-up door in the y 42 brick wall, x 11.8-14.6, head 3.6 (hole cut in ext_a NW_North) and a
    # sloped walk down from the platform's east end along the NW block (x 16.9-18.25, y 44.5 -> 49.0) with a dark rail
    # and yellow bollards [E: study_2016_loading_dock.jpeg; Est: sizes, slope]
    dr = bucket("POTR_SP_Ext_Dock_RollUp_Door", "E")
    box(dr, 11.8, 41.68, Z1, 14.6, 41.75, 3.6, FR)
    z = Z1 + 0.12
    while z < 3.5:
        box(dr, 11.8, 41.75, z, 14.6, 41.77, z + 0.04, FR)
        z += 0.15
    box(dr, 11.7, 41.75, 3.6, 14.7, 41.95, 3.9, FR)  # coil hood / head trim
    rp = bucket("POTR_SP_Ext_Dock_Ramp", "Est")
    prism(rp, [(16.9, 44.5, 0.0), (16.9, 49.0, 0.0), (16.9, 49.0, 0.02), (16.9, 44.5, 0.61)], (1.35, 0, 0), CONC)
    rail_run(rp, (16.95, 44.6, 0.6), (16.95, 48.9, 0.03), posts=4)
    posts = bucket("POTR_SP_Ext_Dock_Bollards", "E")
    for y in (44.67, 45.52, 46.42, 47.35):
        cyl(posts, 8.78, y, 0.10, 0.0, 1.03, BOLL, 12)
    for x, y in ((16.78, 46.6), (16.78, 48.0)):
        cyl(posts, x, y, 0.10, 0.0, 1.03, BOLL, 12)


def red_uv(p, n):
    if abs(n.x) > 0.7:
        return (p.z, p.y)
    return (p.y if abs(n.z) > 0.3 else p.z, p.x)


def build_leanto():
    acc = bucket("POTR_SP_Ext_NW_RedMetal_LeanTo", "E")
    # r04: longer, steeper bright-red standing-seam slope (review_r03 item 6; E: streetview_northwest_loading_2017:
    # the roof meets the wall near the F1 window heads and drops to ~0.9 m at the north edge; Est heights)
    x0, x1, y0, y1, zh, zl = 18.5, 22.5, 51.75, 55.1, 3.0, 0.9
    prism(acc, [(x0 - 0.05, y0, zh), (x1 + 0.05, y0, zh), (x1 + 0.05, y1 + 0.08, zl - 0.03), (x0 - 0.05, y1 + 0.08, zl - 0.03)], (0, 0, 0.05), RED, uvfn=red_uv)
    k = 0
    while x0 + k * 0.4 <= x1:
        x = x0 + k * 0.4
        prism(acc, [(x, y0, zh + 0.05), (x, y1 + 0.08, zl + 0.02), (x, y1 + 0.08, zl + 0.06), (x, y0, zh + 0.09)], (0.025, 0, 0), RED, uvfn=red_uv)
        k += 1
    for x in (x0, x1 - 0.05):
        prism(acc, [(x, y0, 0.0), (x, y1, 0.0), (x, y1, zl), (x, y0, zh)], (0.05, 0, 0), RED, uvfn=red_uv)
    # north wall sits BETWEEN the side walls (its end caps were coplanar with the side walls' outer faces)
    prism(acc, [(x0 + 0.05, y1 - 0.05, 0.0), (x1 - 0.05, y1 - 0.05, 0.0), (x1 - 0.05, y1 - 0.05, zl), (x0 + 0.05, y1 - 0.05, zl)], (0, 0.05, 0), RED, uvfn=red_uv)
    box(acc, x0 - 0.05, y0, 0.0, x1 + 0.05, y1 + 0.05, 0.12, CONC)


def build_plaza():
    acc = bucket("POTR_SP_Ext_Plaza_Deck", "E")
    par = bucket("POTR_SP_Ext_Plaza_Parapet", "E")
    box(acc, 0.42, 19.3, 0.25, 8.7, 45.4, 0.6, CONC)
    # brick parapet (rail wall) on the outer edges, gap for the south steps
    box(par, 0.42, 19.3, 0.6, 0.72, 45.4, 1.6, BRICK)
    box(par, 0.72, 45.1, 0.6, 8.7, 45.4, 1.6, BRICK)
    box(par, 0.72, 19.3, 0.6, 1.6, 19.6, 1.6, BRICK)
    box(par, 5.4, 19.3, 0.6, 8.7, 19.6, 1.6, BRICK)
    for (x0, y0, x1, y1) in ((0.36, 19.24, 0.78, 45.46), (0.72, 45.04, 8.7, 45.46), (0.72, 19.24, 1.66, 19.66), (5.34, 19.24, 8.7, 19.66)):
        box(par, x0, y0, 1.6, x1, y1, 1.68, COP)
    steps_down(acc, 1.6, 5.4, 19.3, -1, top=0.6, n=4)
    for x in (1.75, 5.25):
        rail_run(bucket("POTR_SP_Ext_Entrance_Rails", "Est"), (x, 19.3, 0.6), (x, 18.4, 0.15), posts=2)
    # r03 [E: civil plan p.67 'West Plaza 3-Tree Planter', IndianaMap ortho 2023, cam18 2015; Est: positions, sizes]:
    # planter strip along the wall x 7.1-8.7, y 22.8-31.0 (CAD p.175 outline; raised vs sunken unresolved -> RR8),
    # an E-W brick curb at y ~26.6 and three small deciduous trees in tree pits on the southern deck.
    box(par, 7.1, 22.8, 0.6, 8.7, 31.0, 1.05, BRICK)
    box(par, 7.15, 22.85, 1.05, 8.65, 30.95, 1.06, MULCH)
    pl = bucket("POTR_SP_Ext_Site_Planting", "Est")
    # r04: the three plaza trees and the planter shrubs are gone (no site landscaping in the asset; review_r03 item 7);
    # the planter box, mulch and the tree pits stay as hardscape.
    box(par, 0.72, 26.45, 0.6, 7.1, 26.75, 1.0, BRICK)
    box(par, 0.69, 26.42, 1.0, 7.1, 26.78, 1.05, COP)
    for i, (tx, ty) in enumerate(((3.0, 21.3), (5.7, 22.7), (3.3, 24.9))):
        box(par, tx - 0.6, ty - 0.6, 0.6, tx + 0.6, ty + 0.6, 0.62, MULCH)
    # benches on the deck (r03: the y 27 bench moved to y 28.6, clear of the dividing curb)
    for y in (28.6, 36.0, 40.0):
        box(acc, 2.2, y - 0.9, 0.6, 2.7, y + 0.9, 1.05, CONC)
    # deck plinth walls (above grade part only; the basement rooms B047-B049 below are documented, not modelled)
    fd = bucket("POTR_SP_Ext_Foundation_Walls", "Est")
    box(fd, 0.42, 19.3, ZF, 0.82, 45.4, 0.25, FOUND)
    box(fd, 0.82, 19.3, ZF, 8.7, 19.7, 0.25, FOUND)
    box(fd, 0.82, 45.0, ZF, 8.7, 45.4, 0.25, FOUND)


def build_1s05():
    acc = bucket("POTR_SP_Ext_SW_Stair_1S05_Brick", "E")
    cxy, r, t = (5.0, 1.0), 1.6, 0.3

    def outline(rr):
        pts = [(8.95, cxy[1] - rr)]
        for k in range(0, 25):
            a = -math.pi / 2 - math.pi * k / 24
            pts.append((cxy[0] + rr * math.cos(a), cxy[1] + rr * math.sin(a)))
        pts.append((8.95, cxy[1] + rr))
        return pts

    O, I = outline(r), outline(r - t)
    for i in range(len(O) - 1):
        quad = [(O[i][0], O[i][1], 0.0), (O[i + 1][0], O[i + 1][1], 0.0), (I[i + 1][0], I[i + 1][1], 0.0), (I[i][0], I[i][1], 0.0)]
        za = 2.2 if i == 0 else 0.0
        prism(acc, [(x, y, za) for x, y, _ in quad], (0, 0, 3.5 - za), BRICK)
        prism(acc, [(x, y, 3.5) for x, y, _ in quad], (0, 0, 0.1), COP)
        if ZF < -1e-6:
            prism(bucket("POTR_SP_Ext_Foundation_Walls", "Est"), [(x, y, ZF) for x, y, _ in quad], (0, 0, -ZF), FOUND)
    prism(acc, [(x, y, 3.1) for x, y in I], (0, 0, 0.3), MEM)
    # single door in the straight south wall (x 7.0-8.0); the wall below 2.2 is rebuilt around it
    F = Frame(5.0, -0.6, 1, 0)
    fbox(acc, F, 0.0, 2.0, -0.3, 0.0, 0.0, 2.2, BRICK)
    fbox(acc, F, 3.0, 3.95, -0.3, 0.0, 0.0, 2.2, BRICK)
    dacc = bucket("POTR_SP_Ext_SW_Stair_1S05_Door", "Est")
    door_unit(dacc, dacc, F, 2.0, 3.0, 0.0, 2.2, -0.15, leaves=1)


def build_foundation_extras():
    """Below-grade walls (B044 under the dock, areaway B038A under the red lean-to) and the sunken dock apron.
    Not built since r02 (brief 1.5 below-grade ruling); kept for the record."""
    fd = bucket("POTR_SP_Ext_Foundation_Walls", "Est")
    # B044 under the dock
    box(fd, 13.5, 42.0, -4.2, 13.9, 46.5, 0.0, FOUND)
    box(fd, 13.9, 46.1, -4.2, 18.3, 46.5, 0.0, FOUND)
    box(bucket("POTR_SP_Ext_Dock_Platform", "Est"), 13.5, 44.5, -0.3, 18.3, 46.5, 0.0, CONC)
    # areaway B038A below the red lean-to
    box(fd, 18.3, 51.75, -4.2, 18.6, 55.5, 0.0, FOUND)
    box(fd, 18.6, 55.2, -4.2, 21.5, 55.5, 0.0, FOUND)
    box(fd, 21.2, 51.75, -4.2, 21.5, 55.2, 0.0, FOUND)


def build_ext_b():
    SMOOTH.add("POTR_SP_Ext_Site_Planting")
    build_roof()
    build_penthouse()
    build_entrances()
    build_south_ramp()
    build_dock()
    build_leanto()
    build_plaza()
    build_1s05()
    if ZF < -1e-6:
        build_foundation_extras()

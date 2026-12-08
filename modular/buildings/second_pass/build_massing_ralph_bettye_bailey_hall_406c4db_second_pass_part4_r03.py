# Ralph & Bettye Bailey Hall (BALY), massing_ralph_bettye_bailey_hall_406c4db: second-pass builder part 4 (bpy).
# Added in r02. Tapered roof membranes + drains, and the west site works, both from RESEARCH ANSWER 3 (commit
# cb7a1581, source D3 = campus CAD + LiDAR): outer curbs, planter beds, the 5-riser stair, the entrance plaza and
# bench alcove, the 180-degree ADA switchback ramp with its landing and walls, stair handrails and ramp guardrails.
# Frame: asset-local metres; z = 0 is the west city sidewalk at x = -15.80, the plaza is at +0.62.
# exec'd by modular/buildings/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass*.py after part 3.
import math
import bmesh
import sp_kit as K

# Concrete blocks from z = 0: (x0, x1, y0, y1, top). Values are ANSWER 3 unless marked (estimate).
SITE_BOXES = [
    (-15.80, -15.55, 11.05, 18.88, 0.65),     # outer curb, north run
    (-15.55, -12.25, 18.63, 18.88, 0.65),     # outer curb, NW return to the building corner
    (-15.80, -14.35, 10.80, 11.05, 0.65),     # north stair cheek wall (top = curb top, estimate)
    (-15.80, -14.35, 4.70, 4.95, 0.65),       # south stair cheek wall (top = curb top, estimate)
    (-15.80, -15.58, 2.55, 4.70, 0.65),       # square planter box, W wall (0.22 walls)
    (-14.57, -14.35, 2.55, 4.70, 0.65),       # square planter box, E wall
    (-15.58, -14.57, 2.55, 2.77, 0.65),       # square planter box, S wall
    (-15.58, -14.57, 4.48, 4.70, 0.65),       # square planter box, N wall
    (-14.35, -12.20, 4.70, 10.80, 0.62),      # entrance plaza (runs 6-7 cm into the wall)
    (-12.20, -11.10, 5.87, 10.13, 0.62),      # e16 entrance recess floor
    (-14.35, -12.25, 10.80, 12.60, 0.62),     # paved bench alcove north of the plaza
    (-15.55, -12.75, -3.95, -2.30, 0.28),     # ramp U-turn landing
    (-14.25, -14.05, -2.30, 2.55, 0.55),      # divider wall between the two ramp runs
    (-14.35, -14.05, 2.55, 4.70, 0.65),       # filler between the box and ramp run 2 (estimate)
    (-15.55, -12.20, -4.20, -3.95, 0.52),     # E-W retaining wall south of the landing
    (-15.55, -14.80, -11.00, -10.75, 0.46),   # outer curb, south return
]
# Sloped concrete: (x0, x1, ya, za, yb, zb) = top za at y = ya rising/falling linearly to zb at y = yb.
SITE_WEDGES = [
    (-15.55, -14.25, 1.15, 0.01, -2.30, 0.28),    # ramp run 1, from the sidewalk-level entry gap (1:12.3)
    (-14.05, -12.75, -2.30, 0.28, 4.70, 0.62),    # ramp run 2 up to the plaza (1:20.6)
    (-15.80, -15.55, -11.00, 0.46, 1.15, 0.52),   # outer curb, south run (0.46 keeps it above the 0.42 soil)
    (-12.75, -12.60, -3.95, 0.45, 4.70, 0.65),    # inner planter curb along ramp run 2
]
STEPS = dict(x0=-15.80, x1=-14.35, y0=4.95, y1=10.80, risers=5, rise=0.124, tread=0.362)
# Planting soil / mulch (vegetation is out of scope): prisms (polygon, top) and wedges as above. Beds run 1 cm
# into the taller walls round them so no coplanar faces meet (the south bed starts 1 cm inside the curb return,
# whose south face is exposed).
MULCH_PRISMS = [
    ([(-15.56, 11.04), (-14.34, 11.04), (-14.34, 12.59), (-12.24, 12.59), (-12.24, 18.64), (-15.56, 18.64)], 0.55),
    ([(-15.59, 2.76), (-14.56, 2.76), (-14.56, 4.49), (-15.59, 4.49)], 0.55),          # square box
    ([(-15.56, -10.99), (-12.20, -10.99), (-12.20, -4.19), (-15.56, -4.19)], 0.42),    # south bed
]
MULCH_WEDGES = [
    (-12.61, -12.20, -3.96, 0.41, 4.71, 0.57),    # inner planter between ramp run 2 and the wall
    (-14.81, -12.20, -10.99, 0.42, -11.80, 0.01),  # south bed edge sloping to grade (estimate)
]
# Rails (white, 42 mm; modelled as square sections). Stair handrails: (x, rail centre z) polyline.
RAIL_R = 0.021
STAIR_RAILS_Y = (5.10, 7.88, 10.65)
STAIR_RAIL = [(-16.10, 0.90), (-15.80, 0.90), (-14.35, 1.52), (-14.00, 1.52)]
STAIR_POSTS = ((-15.62, 0.124), (-14.55, 0.496))      # (x, tread height)
STAIR_LOOP_Z = 0.75                                  # bottom return drops to 0.75 (estimate of the "loop")
# Ramp guardrails: plan polylines, rails 0.90 and 0.45 above the walking surface, posts at most 1.60 apart,
# 0.30 extensions onto the apron / landing / plaza.
RAMP_RAILS = [[(-15.50, 1.45), (-15.50, -3.90), (-12.80, -3.90), (-12.80, 5.00)],
              [(-14.30, 1.45), (-14.30, -2.60)],
              [(-14.00, -2.60), (-14.00, 5.00)]]
RAIL_H = (0.90, 0.45)
POST_MAX = 1.60
RAMP_BREAK_Y = (1.15, -2.30, 4.70)


def _box(bm, x0, x1, y0, y1, z0, z1):
    if not (x1 - x0 > 1e-4 and y1 - y0 > 1e-4 and z1 - z0 > 1e-4):
        raise ValueError('degenerate box %s' % ((x0, x1, y0, y1, z0, z1),))
    K.bm_prism(bm, _rect(x0, x1, y0, y1), z0, z1)


def _wedge_y(bm, x0, x1, ya, za, yb, zb):
    if not (x1 - x0 > 1e-4 and abs(yb - ya) > 1e-4 and min(za, zb) > 1e-4):
        raise ValueError('degenerate wedge %s' % ((x0, x1, ya, za, yb, zb),))
    K.bm_profile_extrude(bm, (0.0, 0.0), (0.0, 1.0), (1.0, 0.0), [(ya, 0.0), (yb, 0.0), (yb, zb), (ya, za)], x0, x1)


def _interp(pts, u):
    for (u0, z0), (u1, z1) in zip(pts, pts[1:]):
        if u0 - 1e-9 <= u <= u1 + 1e-9:
            return z0 + (z1 - z0) * (u - u0) / (u1 - u0)
    raise ValueError('u %.3f outside %s' % (u, pts))


def _ramp_z(x, y):
    """Walking-surface height at a guardrail line: run 1 / west landing for x < -14.25, run 2 / east otherwise."""
    if x < -14.25:
        return 0.0 if y >= 1.15 else (0.28 * (1.15 - y) / 3.45 if y >= -2.30 else 0.28)
    return 0.28 if y <= -2.30 else (0.28 + 0.34 * (y + 2.30) / 7.0 if y <= 4.70 else 0.62)


def _ramp_rail(bm, p, q, posts):
    """Top + mid rail on the straight plan segment p -> q (extended by RAIL_R at both ends), and its posts."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); t = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); n = (t[1], -t[0])

    def at(u):
        u = min(max(u, 0.0), L)
        return p[0] + t[0] * u, p[1] + t[1] * u
    us = {-RAIL_R, 0.0, L, L + RAIL_R}
    if abs(t[1]) > 0.5:
        us |= {(yb - p[1]) / t[1] for yb in RAMP_BREAK_Y if 0.0 < (yb - p[1]) / t[1] < L}
    us = sorted(us)
    for h in RAIL_H:
        bot = [(u, _ramp_z(*at(u)) + h - RAIL_R) for u in us]
        top = [(u, _ramp_z(*at(u)) + h + RAIL_R) for u in reversed(us)]
        K.bm_profile_extrude(bm, p, t, n, bot + top, -RAIL_R, RAIL_R)
    m = max(1, int(math.ceil(L / POST_MAX - 1e-9)))
    for k in range(m + 1):
        x, y = at(L * k / m)
        key = (round(x, 3), round(y, 3))
        if key in posts:
            continue
        posts.add(key)
        z = _ramp_z(x, y)
        _box(bm, x - RAIL_R, x + RAIL_R, y - RAIL_R, y + RAIL_R, z, z + RAIL_H[0])


def build_site(A):
    con, mul, rail = bmesh.new(), bmesh.new(), bmesh.new()
    for x0, x1, y0, y1, zt in SITE_BOXES:
        _box(con, x0, x1, y0, y1, 0.0, zt)
    for w in SITE_WEDGES:
        _wedge_y(con, *w)
    S = STEPS
    if abs(S['x0'] + (S['risers'] - 1) * S['tread'] - S['x1']) > 0.01 or abs(S['risers'] * S['rise'] - 0.62) > 1e-6:
        raise ValueError('stair does not land on the 0.62 plaza at x %.2f' % S['x1'])
    for k in range(1, S['risers']):
        _box(con, S['x0'] + (k - 1) * S['tread'], S['x1'], S['y0'], S['y1'], (k - 1) * S['rise'], k * S['rise'])
    for P, zt in MULCH_PRISMS:
        K.bm_prism(mul, P, 0.0, zt)
    for w in MULCH_WEDGES:
        _wedge_y(mul, *w)
    for y in STAIR_RAILS_Y:
        prof = [(x, z - RAIL_R) for x, z in STAIR_RAIL] + [(x, z + RAIL_R) for x, z in reversed(STAIR_RAIL)]
        K.bm_profile_extrude(rail, (0.0, y), (1.0, 0.0), (0.0, 1.0), prof, -RAIL_R, RAIL_R)
        x0, z0 = STAIR_RAIL[0]
        _box(rail, x0 - RAIL_R, x0 + RAIL_R, y - RAIL_R, y + RAIL_R, STAIR_LOOP_Z, z0 + RAIL_R)
        for x, zs in STAIR_POSTS:
            _box(rail, x - RAIL_R, x + RAIL_R, y - RAIL_R, y + RAIL_R, zs, _interp(STAIR_RAIL, x))
    posts = set()
    for line in RAMP_RAILS:
        for p, q in zip(line, line[1:]):
            _ramp_rail(rail, p, q, posts)
    out = []
    for bm, nm, mat in ((con, 'WestStepsRampAndCurbs', 'concrete'), (mul, 'WestPlanterBeds', 'mulch'),
                        (rail, 'WestHandrailsAndGuardrails', 'rail')):
        if not bm.faces:
            raise RuntimeError('site part %s is empty' % nm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ob = A.add_mesh(PFX + '_' + nm, bm, [A.mat(mat)])
        K.uv_walls(ob)
        out.append(ob)
    print('BALY site works built: %s; ramp posts %d' % ([o.name for o in out], len(posts)))
    return out


def _membrane(A, name, r, zb):
    """Closed membrane solid: fan-triangulated top (shared vertices), vertical skirt down to zb, flat bottom."""
    bm = bmesh.new(); vs = {}

    def vert(p):
        k = (round(p[0], 4), round(p[1], 4))
        v = vs.get(k)
        if v is None:
            v = vs[k] = bm.verts.new((p[0], p[1], p[2]))
        elif abs(v.co.z - p[2]) > 1e-6:
            raise RuntimeError('%s: vertex %s has two heights' % (name, k))
        return v
    for t in r['tris']:
        bm.faces.new([vert(p) for p in t])
    ring = r['ring']; n = len(ring)
    top = [vert(p) for p in ring]
    bot = [bm.verts.new((p[0], p[1], zb)) for p in ring]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm.faces.new(list(reversed(bot)))
    bad = [e for e in bm.edges if len(e.link_faces) != 2]
    if bad:
        raise RuntimeError('%s membrane is not closed: %d edges without exactly 2 faces' % (name, len(bad)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = A.add_mesh(PFX + '_' + name, bm, [A.mat('membrane')])
    K.uv_walls(ob)
    return ob


def _ring(cx, cy, r, k=16):
    return [(cx + r * math.cos(2 * math.pi * i / k), cy + r * math.sin(2 * math.pi * i / k)) for i in range(k)]


def build_roofs(A):
    drains = bmesh.new(); obs = []
    for nm, r, zr in (('RoofMembrane', roof_main(), Z_ROOF['MAIN']), ('HighBayMembrane', roof_lr1(), Z_ROOF['LR1'])):
        obs.append(_membrane(A, nm, r, zr + 0.005))
        for x, y, z in r['drains']:
            K.bm_prism(drains, _ring(x, y, DRAIN_R), z - 0.01, z + 0.012)              # clamping ring
            K.bm_prism(drains, _ring(x, y, DRAIN_DOME), z + 0.012, z + 0.05)           # strainer dome, 2 tiers
            K.bm_prism(drains, _ring(x, y, DRAIN_DOME * 0.6), z + 0.05, z + 0.08)
    bmesh.ops.recalc_face_normals(drains, faces=drains.faces)
    obs.append(A.add_mesh(PFX + '_RoofDrains', drains, [A.mat('black')]))
    print('BALY roofs built:', [o.name for o in obs])
    return obs

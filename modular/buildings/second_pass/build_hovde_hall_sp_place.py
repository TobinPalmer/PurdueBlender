"""Hovde Hall second pass: first-pass object triage (Rossen batch, 2026-12-07).

Deletes the first-pass shell, site props and placeholder rooms (replaced by the HOVD2_* geometry) and moves the
first-pass furniture into the second-pass rooms:
  boardroom set   -> Trustees' Room (F02, NW front, u 25.88-38.92, v 1.2-8.58, floor 7.97)
  President's set -> President's office (F02 centre, u 15.6-23.4, v 1.2-10.7, floor 7.97)
  seal, chandeliers, portraits -> F01 lobby (u 13.28-25.68, v 1.2-10.7, floor 3.99, coffers 7.40-7.67); the seal is
  cut to 2.6 m (brass rings on dark marble) and the pendants to 2.0 m rings with globe bulbs
Positions are in the building frame (u, v, z) of build_hovde_hall_sp_lib (see interior_layout.md).
"""
import math
import re
import bmesh
import bpy
from mathutils import Matrix, Vector
from build_hovde_hall_sp_lib import W, to_uv, new_mat, mat_noise

DELETE = ("HOVD_Wall_", "HOVD_Base_North", "HOVD_Base_South", "HOVD_Base_East", "HOVD_Base_West", "HOVD_Beltcourse_",
          "HOVD_Win_", "HOVD_Sill_", "HOVD_Window_Sash_Detail", "HOVD_Roof_Slab", "HOVD_Inferred_Hipped_Roof",
          "HOVD_R10_", "HOVD_R11_", "HOVD_R13_", "HOVD_Portico_", "HOVD_Col_", "HOVD_Classical_Column", "HOVD_Column_",
          "HOVD_Sign_Plaque", "HOVD_Gold_Letters", "HOVD_Door_", "HOVD_Grand_Step", "HOVD_Balustrade_", "HOVD_Urn",
          "HOVD_Plaza_Paving", "HOVD_Planter", "HOVD_Bench", "HOVD_Bike_Rack", "HOVD_Lantern_", "HOVD_Plaque_",
          "HOVD_South_End_Former_Entrance_Infill", "HOVD_Rotunda_Floor_Base", "HOVD_Rotunda_Ceiling",
          "HOVD_Rotunda_Border_", "HOVD_Rotunda_North_Wall", "HOVD_Rotunda_South_Wall", "HOVD_Rotunda_NDoor",
          "HOVD_Rotunda_NTransom", "HOVD_Rotunda_Mezzanine", "HOVD_Mezzanine_Railing", "HOVD_Stair_",
          "HOVD_Baluster_", "HOVD_Handrail_", "HOVD_Pres_Floor", "HOVD_Pres_Ceiling", "HOVD_Pres_Wainscot_",
          "HOVD_Pres_Room_", "HOVD_Board_Floor", "HOVD_Board_Ceiling", "HOVD_Board_Wainscot_", "HOVD_Board_Room_",
          # r02: the 2.8 m walnut 'acoustic panel' with a 1.3 m gold seal on the corridor wall has no source; pada 179
          # shows that wall panelled with one continuous row of framed photographs (sp_int trustees)
          "HOVD_Board_Acoustic_Panel", "HOVD_Board_Gold_Seal_")
KEEP = ("AssetRoot_hovde_hall", "HOVD_Root")
DZ = 3.47  # first-pass room floor 4.50 -> second-pass F02 floor 7.97
F2 = 7.97


# ---------------------------------------------------------------- helpers

def ext(obs):
    """(u0, u1, v0, v1, z0, z1) of the world-space geometry (location for objects without geometry)."""
    us, vs, zs = [], [], []
    for o in obs:
        mw = o.matrix_world
        if o.type == "MESH" and len(o.data.vertices):
            pts = [mw @ v.co for v in o.data.vertices]
        elif o.type in ("CURVE", "FONT", "SURFACE", "META"):
            pts = [mw @ Vector(c) for c in o.bound_box]
        else:
            pts = [mw.translation]
        for p in pts:
            u, v = to_uv(p.x, p.y)
            us.append(u)
            vs.append(v)
            zs.append(p.z)
    return (min(us), max(us), min(vs), max(vs), min(zs), max(zs))


def ctr(obs):
    e = ext(obs)
    return ((e[0] + e[1]) / 2, (e[2] + e[3]) / 2, (e[4] + e[5]) / 2)


def depth(o):
    d, p = 0, o.parent
    while p is not None:
        d, p = d + 1, p.parent
    return d


def apply(obs, M):
    new = {o.name: M @ o.matrix_world for o in obs}
    for o in sorted(obs, key=depth):
        o.matrix_world = new[o.name]
    bpy.context.view_layer.update()


def xform(obs, anchor, target, rot_uv=0.0, sxy=1.0, sz=1.0):
    """anchor (u, v, z) -> target (u, v, z), rotated rot_uv degrees in the building frame (the uv map is a
    reflection, so that is -rot_uv about world z) and scaled about the anchor."""
    R = Matrix.Rotation(math.radians(-rot_uv), 4, "Z")
    S = Matrix.Diagonal((sxy, sxy, sz, 1.0))
    apply(obs, Matrix.Translation(Vector(W(*target))) @ R @ S @ Matrix.Translation(-Vector(W(*anchor))))


def shift(obs, du, dv, dz):
    apply(obs, Matrix.Translation(Vector(W(du, dv, dz))))


def place(obs, anchor_obs, tu, tv, dz=DZ, rot=0.0, sxy=1.0):
    c = ctr(anchor_obs)
    xform(obs, c, (tu, tv, c[2] + dz), rot, sxy)


def fit_z(obs, z0, z1):
    e = ext(obs)
    s = (z1 - z0) / max(1e-6, e[5] - e[4])
    apply(obs, Matrix.Translation((0, 0, z0)) @ Matrix.Diagonal((1, 1, s, 1)) @ Matrix.Translation((0, 0, -e[4])))


def set_loc(o, u, v, z):
    mw = o.matrix_world.copy()
    mw.translation = Vector(W(u, v, z))
    o.matrix_world = mw


def cluster(obs, r):
    groups = []
    for o in obs:
        c = ctr([o])
        for g in groups:
            if any(math.hypot(c[0] - d[0], c[1] - d[1]) < r for _, d in g):
                g.append((o, c))
                break
        else:
            groups.append([(o, c)])
    return [[o for o, _ in g] for g in groups]


# ---------------------------------------------------------------- triage

def delete_first_pass(coll):
    dead = [o for o in coll.all_objects if o.name.startswith(DELETE) and o.name not in KEEP]
    names = set(o.name for o in dead)
    root = bpy.data.objects.get("HOVD_Root")
    for o in coll.all_objects:
        if o.name not in names and o.parent is not None and o.parent.name in names:
            mw = o.matrix_world.copy()
            o.parent = root
            o.matrix_world = mw
    for o in dead:
        bpy.data.objects.remove(o, do_unlink=True)
    return len(names)


def trustees(coll, g, log):
    TU, TV = 32.86, 4.89  # table centre on the window-group axis
    t0 = ctr([g("HOVD_Board_Table_Center")])
    du, dv = TU - t0[0], TV - t0[1]
    shift([o for o in coll.all_objects if o.name.startswith("HOVD_Board_Table_")] + [g("HOVD_Board_Light")],
          du, dv, DZ)
    side = [o for o in coll.all_objects if re.match(r"HOVD_Chair_(Seat|Back|Base)_[EW]_\d+$", o.name)]
    arms = [o for o in coll.all_objects if o.name.startswith("HOVD_Chair_Arm_")]
    seats = [o for o in side if "_Seat_" in o.name]
    su = sum(ctr([o])[0] for o in seats) / len(seats)
    shift(side + arms, du + (t0[0] - su), dv, DZ)  # the six pairs sat 0.4 m off the table centre
    for tag, sg in (("South", -1), ("North", 1)):
        seat = g("HOVD_Chair_Head_" + tag)
        shift([seat], du, dv, DZ)
        e = ext([seat])
        cu, cv = (e[0] + e[1]) / 2, (e[2] + e[3]) / 2
        back, base = g("HOVD_Back_Head_" + tag), g("HOVD_Base_Head_" + tag)
        b = ctr([back])
        xform([back], b, (cu + sg * ((e[1] - e[0]) / 2 + 0.03), cv, b[2] + DZ), 0.0, 0.5)
        b = ctr([base])
        xform([base], b, (cu, cv, b[2] + DZ), 0.0, 0.5)
    ttop = ext([g("HOVD_Board_Table_Center")])[5]
    se = sorted((ctr([o]) for o in seats if "_E_" in o.name), key=lambda c: c[0])
    sw = sorted((ctr([o]) for o in seats if "_W_" in o.name), key=lambda c: c[0])
    sgn_e = 1 if (se and se[0][1] > TV) else -1
    pfs = [o for o in coll.all_objects if o.name.startswith("HOVD_Portfolio_")]
    pa = max([(ext([o])[1] - ext([o])[0]) / 2 for o in pfs] or [0.15])
    tgt_p = [(c[0], TV + sgn_e * 0.50) for c in se] + [(c[0], TV - sgn_e * 0.50) for c in sw]
    tgt_m = [(c[0] + pa + 0.10, TV + sgn_e * 0.62) for c in se] + [(c[0] + pa + 0.10, TV - sgn_e * 0.62) for c in sw]

    def side_key(c):
        return (0 if (c[1] > t0[1]) == (sgn_e > 0) else 1, c[0])

    pfs.sort(key=lambda o: side_key(ctr([o])))
    for o, (pu, pv) in zip(pfs, tgt_p):
        e = ext([o])
        shift([o], pu - (e[0] + e[1]) / 2, pv - (e[2] + e[3]) / 2, ttop - e[4])
    sets = cluster([o for o in coll.all_objects if o.name.startswith("HOVD_Mic_")], 0.25)
    sets.sort(key=lambda s: side_key(ctr(s)))
    for s, (mu, mv) in zip(sets, tgt_m):
        e = ext(s)
        shift(s, mu - (e[0] + e[1]) / 2, mv - (e[2] + e[3]) / 2, ttop - e[4])
    log["mic_sets"], log["portfolios"] = len(sets), len(pfs)
    lec = [o for o in coll.all_objects if o.name.startswith("HOVD_Lectern_")]
    place(lec, [g("HOVD_Lectern_Body")], 26.9, 7.4, rot=-90)
    shift(lec, 0.0, 0.0, F2 - ext(lec)[4])  # the first-pass lectern was sunk 0.10 into its floor
    cred = g("HOVD_Board_Interpretive_Credenza")
    c0 = ctr([cred])
    cdu = 29.30 - c0[0]
    shift([cred], cdu, 1.50 - c0[1], DZ)
    shift([cred], 0.0, 0.0, F2 - ext([cred])[4])
    ctop = ext([cred])[5]
    vols = [o for o in coll.all_objects if o.name.startswith("HOVD_Board_Minutes_Volume")]
    e = ext(vols)
    shift(vols, cdu, 1.50 - (e[2] + e[3]) / 2, ctop - e[4])
    way = g("HOVD_Board_Interpretive_Wayfinding_Panel")
    e = ext([way])
    shift([way], 29.30 - (e[0] + e[1]) / 2, 1.30 - (e[2] + e[3]) / 2, DZ)
    for nm, tv in (("HOVD_Screen_W", 2.69), ("HOVD_Screen_E", 7.09)):  # NW end wall, either side of the portrait
        s = g(nm)  # (the SE end wall carries the r02 double door, pada 196)
        place([s], [s], 38.77, tv, rot=90)
    # r02: the screens are shown switched off (the first-pass white emission read as two windows in the end wall)
    # and the microphone heads lose their red emissive tally lights
    restyle([g("HOVD_Screen_W"), g("HOVD_Screen_E")], new_mat("HOVD2_Screen_Off", (0.015, 0.016, 0.018), 0.12)[0])
    restyle([o for o in coll.all_objects if o.name.startswith("HOVD_Mic_Head_")],
            new_mat("HOVD2_Mic_Grille", (0.05, 0.05, 0.055), 0.5, 0.7)[0])
    armchairs(coll, g, log)


def cbox(cu, cv, f, a0, a1, b0, b1, z0, z1, tilt=0.0):
    """Box in a chair frame: a lateral, b towards the chair front f (an axis-aligned unit (fu, fv)); tilt moves the
    top face back by tilt (raked back posts and back panel)."""
    r = (f[1], -f[0])
    pts = [(cu + a * r[0] + (b - sh) * f[0], cv + a * r[1] + (b - sh) * f[1], z)
           for z, sh in ((z0, 0.0), (z1, tilt)) for b in (b0, b1) for a in (a0, a1)]
    return pts, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def chair_parts(cu, cv, f, w=0.56, hb=0.94):
    """Wooden armchair (pada 179, 196, 197): square legs, the front legs running up as arm posts, raked back posts,
    seat rails, an upholstered seat and a low upholstered back; seat 0.48, arms 0.675, back hb above the floor."""
    z, x, d, k = F2, w / 2, 0.26, 0.045
    frame = [cbox(cu, cv, f, a0, a1, d - k, d, z, z + 0.64) for (a0, a1) in ((-x, -x + k), (x - k, x))]
    frame += [cbox(cu, cv, f, a0, a1, -d, -d + k, z, z + hb, 0.05) for (a0, a1) in ((-x, -x + k), (x - k, x))]
    frame += [cbox(cu, cv, f, a0, a1, -d + k, d - k, z + 0.34, z + 0.42) for (a0, a1) in ((-x, -x + 0.035),
                                                                                            (x - 0.035, x))]
    frame += [cbox(cu, cv, f, -x + k, x - k, b0, b1, z + 0.34, z + 0.42) for (b0, b1) in ((d - 0.035, d),
                                                                                            (-d, -d + 0.035))]
    frame.append(cbox(cu, cv, f, -x + k, x - k, -d - 0.05, -d - 0.005, z + hb - 0.06, z + hb))
    return {"frame": join(*frame),
            "seat": cbox(cu, cv, f, -x + 0.035, x - 0.035, -d + k, d + 0.01, z + 0.42, z + 0.48),
            "back": cbox(cu, cv, f, -x + k, x - k, -d + 0.005, -d + k, z + 0.50, z + hb - 0.06, 0.045),
            "arm_l": cbox(cu, cv, f, -x - 0.02, -x + 0.05, -d - 0.01, d + 0.03, z + 0.64, z + 0.675),
            "arm_r": cbox(cu, cv, f, x - 0.05, x + 0.02, -d - 0.01, d + 0.03, z + 0.64, z + 0.675)}


def armchairs(coll, g, log):
    """The first pass gave the boardroom executive chairs with 1.5 m black slab backs on chrome pedestals; pada 179,
    196 and 197 show wooden armchairs with low leather backs. Each first-pass part is remeshed in place (base ->
    walnut frame, seat and back -> leather, the two arm bars -> armrests); seat fronts 0.08 m off the table edge."""
    wood = mat_noise("HOVD2_Chair_Walnut", (0.11, 0.055, 0.03), 0.4, 25.0, 0.2)
    lea = mat_noise("HOVD2_Chair_Leather", (0.10, 0.045, 0.03), 0.45, 14.0, 0.18)
    te = ext([o for o in coll.all_objects if o.name.startswith("HOVD_Board_Table_")])
    TU, TV = (te[0] + te[1]) / 2, (te[2] + te[3]) / 2
    hl, hw = (te[1] - te[0]) / 2, (te[3] - te[2]) / 2
    n = 0
    for seat in [o for o in coll.all_objects if re.match(r"HOVD_Chair_Seat_[EW]_\d+$", o.name)]:
        s, k = seat.name.split("_")[-2:]
        c = ctr([seat])
        sg = 1 if c[1] < TV else -1
        p = chair_parts(c[0], TV - sg * (hw + 0.34), (0.0, float(sg)))
        remesh(g("HOVD_Chair_Base_%s_%s" % (s, k)), p["frame"], wood)
        remesh(seat, p["seat"], lea)
        remesh(g("HOVD_Chair_Back_%s_%s" % (s, k)), p["back"], lea)
        remesh(g("HOVD_Chair_Arm_%s1_%s" % (s, k)), p["arm_l"], wood)
        remesh(g("HOVD_Chair_Arm_%s2_%s" % (s, k)), p["arm_r"], wood)
        n += 1
    for tag in ("South", "North"):
        seat = g("HOVD_Chair_Head_" + tag)
        sg = 1 if ctr([seat])[0] < TU else -1
        p = chair_parts(TU - sg * (hl + 0.36), TV, (float(sg), 0.0), 0.62, 1.02)
        remesh(g("HOVD_Base_Head_" + tag), join(p["frame"], p["arm_l"], p["arm_r"]), wood)
        remesh(seat, p["seat"], lea)
        remesh(g("HOVD_Back_Head_" + tag), p["back"], lea)
        n += 1
    log["armchairs"] = {"count": n, "table_ext": [round(x, 3) for x in te]}


def presidents(coll, g, log):
    pre = lambda *ps: [o for o in coll.all_objects if o.name.startswith(ps)]
    place(pre("HOVD_Pres_Desk_", "HOVD_Pres_Lamp_", "HOVD_Pres_Banker_Light"), [g("HOVD_Pres_Desk_Top")], 19.49,
          7.28, rot=-90)
    place(pre("HOVD_Pres_Chair_"), [g("HOVD_Pres_Chair_Seat")], 19.49, 8.17, rot=-90)
    for sd, tu in (("L", 18.99), ("R", 19.97)):
        grp = [g("HOVD_Pres_Guest_%s_%s" % (p, sd)) for p in ("Seat", "Back", "Legs")]
        place(grp, [grp[0]], tu, 6.27, rot=-90)
    fp = [g(n) for n in ("HOVD_Pres_Fireplace_Mantel", "HOVD_Pres_Firebox", "HOVD_Pres_Embers",
                         "HOVD_Pres_Mantel_Clock")]
    place(fp, [fp[0]], 19.47, 1.47, rot=-90)
    fit_z([fp[0]], F2, ext([fp[0]])[5])
    shift(fp, 0.0, 1.205 - ext([fp[0]])[2], 0.0)  # mantel back against the corridor wall face (v 1.2)
    front = ext([fp[0]])[3]
    for o, gap in ((fp[1], 0.01), (fp[2], 0.02)):
        shift([o], 0.0, front + gap - ext([o])[3], 0.0)
    shift([fp[3]], 0.0, 0.0, ext([fp[0]])[5] - ext([fp[3]])[4])  # clock standing on the mantel shelf
    bc = pre("HOVD_Pres_Interpretive_Bookcase", "HOVD_Pres_Bookcase_", "HOVD_Pres_Book_Spine")
    carc = g("HOVD_Pres_Interpretive_Bookcase_Carcass")
    place(bc, [carc], 22.73, 5.94, rot=-90)
    shift(bc, 23.37 - ext([carc])[1], 0.0, F2 - ext(bc)[4])
    rug = g("HOVD_Pres_Rug")
    place([rug], [rug], 19.49, 7.28, rot=-90)
    set_loc(g("HOVD_Pres_Light"), 19.49, 5.96, 10.67)
    rc = [g("HOVD_Pres_Interpretive_Records_Credenza")] + pre("HOVD_Pres_Credenza_Drawer_")
    place(rc, [rc[0]], 15.90, 8.50)
    shift(rc, 15.605 - ext([rc[0]])[0], 0.0, F2 - ext(rc)[4])  # back to the side wall face, standing on the floor
    for nm, tu in (("US", 20.78), ("IN", 18.18)):  # US flag on the President's right
        grp = [g("HOVD_Flag_%s_Pole" % nm), g("HOVD_Flag_%s_Banner" % nm)]
        c = ctr([grp[0]])
        xform(grp, (c[0], c[1], 4.50), (tu, 10.1, F2), 0.0, 1.0, 0.95)
    sofa = [g("HOVD_Chesterfield_Sofa_Seat"), g("HOVD_Chesterfield_Sofa_Back")]
    place(sofa, [sofa[0]], 19.48, 4.45, rot=180)
    shift(sofa, 0, 0, F2 - ext(sofa)[4])
    ch = [g("HOVD_Chesterfield_Chair_Seat"), g("HOVD_Chesterfield_Chair_Back")]
    place(ch, [ch[0]], 18.0, 3.0)
    shift(ch, 0, 0, F2 - ext(ch)[4])
    ct = g("HOVD_Coffee_Table")
    e = ext([ct])
    s = min(1.0, 0.55 / (max(e[1] - e[0], e[3] - e[2]) / 2))
    place([ct], [ct], 19.48, 3.0, sxy=s)
    shift([ct], 0.0, 0.0, F2 - ext([ct])[4])  # the first-pass table floated 0.025 above its floor
    log["coffee_table_scale"] = round(s, 3)
    pres_furniture(coll, g, log)


# ---------------------------------------------------------------- President's office furniture (r02)
# The first pass furnished the office with boxes (slab sofa, chairs and flags, a drum table, a 0.64 m brass drum under
# the desk chair, a 2.0 m limestone block for the fireplace). Each part is remeshed in place; forms and sizes are
# estimates. puhistphot 422 (colour, 1960s) shows light sage-green upholstered chairs and a fringed black-and-gold
# Purdue flag on a pole (576 and 784: the same room in black and white).

def fr(cu, cv, f, geo):
    """Map geometry authored in a furniture frame (a lateral, b towards the front f, z) into the building frame."""
    r = (f[1], -f[0])
    return ([(cu + a * r[0] + b * f[0], cv + a * r[1] + b * f[1], z) for (a, b, z) in geo[0]],) + tuple(geo[1:])


def pbox(a0, a1, b0, b1, z0, z1, c=0.03):
    """Box with chamfered top edges (cushions, upholstered arms)."""
    q = ((a0, b0), (a1, b0), (a1, b1), (a0, b1))
    qi = ((a0 + c, b0 + c), (a1 - c, b0 + c), (a1 - c, b1 - c), (a0 + c, b1 - c))
    pts = [(a, b, z0) for a, b in q] + [(a, b, z1 - c) for a, b in q] + [(a, b, z1) for a, b in qi]
    faces = [(3, 2, 1, 0), (8, 9, 10, 11)]
    for i in range(4):
        j = (i + 1) % 4
        faces += [(i, j, 4 + j, 4 + i), (4 + i, 4 + j, 8 + j, 8 + i)]
    return pts, faces


def tleg(cu, cv, z0, z1, rb, rt):
    """Square tapered leg, half widths rb at the foot and rt at the top."""
    sq = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    pts = [(cu + sx * r, cv + sy * r, z) for (z, r) in ((z0, rb), (z1, rt)) for (sx, sy) in sq]
    return pts, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]


def sphere_geo(cu, cv, cz, r, n=16, m=8):
    def ring(i):
        s, c = math.sin(math.pi * i / m), math.cos(math.pi * i / m)
        return [(cu + r * s * math.cos(2 * math.pi * j / n), cv + r * s * math.sin(2 * math.pi * j / n), cz - r * c)
                for j in range(n)]
    pts = [(cu, cv, cz - r)] + [p for i in range(1, m) for p in ring(i)] + [(cu, cv, cz + r)]
    top, a = len(pts) - 1, 1 + (m - 2) * n
    faces = [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)]
    for i in range(m - 2):
        b0, b1 = 1 + i * n, 1 + (i + 1) * n
        faces += [(b0 + j, b0 + (j + 1) % n, b1 + (j + 1) % n, b1 + j) for j in range(n)]
    faces += [(a + j, a + (j + 1) % n, top) for j in range(n)]
    return pts, faces


def cone_geo(cu, cv, z0, z1, r, n=12):
    pts = [(cu + r * math.cos(2 * math.pi * j / n), cv + r * math.sin(2 * math.pi * j / n), z0) for j in range(n)]
    return pts + [(cu, cv, z1)], [tuple(range(n - 1, -1, -1))] + [(j, (j + 1) % n, n) for j in range(n)]


def jm(*parts):
    """join() for (geometry, material index) pairs -> (points, faces, per-face material indices)."""
    pts, faces, mi = [], [], []
    for geo, k in parts:
        b = len(pts)
        pts += list(geo[0])
        faces += [tuple(b + i for i in q) for q in geo[1]]
        mi += [k] * len(geo[1])
    return pts, faces, mi


def sofa_geos(cu, cv, f, L, D, n):
    """Upholstered sofa or lounge chair facing f: tapered walnut legs, an upholstered base, square arms, n seat and
    n back cushions (seat 0.45, arms 0.62, back 0.78). Returns (seat-object, back-object) geometry; index 0 is the
    upholstery, 1 the walnut."""
    a, b, z = L / 2, D / 2, F2
    parts = [(tleg(sa * (a - 0.07), sb * (b - 0.07), z, z + 0.12, 0.014, 0.022), 1) for sa in (-1, 1) for sb in (-1, 1)]
    parts += [(box_geo(-a, a, -b, b, z + 0.12, z + 0.30), 0)]
    parts += [(pbox(s0, s1, -b, b, z + 0.30, z + 0.62, 0.035), 0) for (s0, s1) in ((-a, -a + 0.15), (a - 0.15, a))]
    w = (L - 0.30) / n
    cush = [(-a + 0.15 + k * w + 0.004, -a + 0.15 + (k + 1) * w - 0.004) for k in range(n)]
    parts += [(pbox(s0, s1, -b + 0.34, b, z + 0.30, z + 0.45, 0.03), 0) for (s0, s1) in cush]
    back = [(pbox(-a, a, -b, -b + 0.18, z + 0.30, z + 0.78, 0.04), 0)]
    back += [(pbox(s0, s1, -b + 0.17, -b + 0.34, z + 0.45, z + 0.75, 0.04), 0) for (s0, s1) in cush]
    return fr(cu, cv, f, jm(*parts)), fr(cu, cv, f, jm(*back))


def coffee_geo(cu, cv):
    """Round walnut coffee table: 0.96 m top, apron ring, four tapered legs."""
    parts = [ring_geo(cu, cv, F2 + 0.385, F2 + 0.42, 0.48, n=40),
             ring_geo(cu, cv, F2 + 0.32, F2 + 0.385, 0.42, 0.39, n=40)]
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        parts.append(tleg(cu + 0.34 * math.cos(t), cv + 0.34 * math.sin(t), F2, F2 + 0.385, 0.013, 0.022))
    return join(*parts)


def flag_geo(pu, pv, zt, eu, ev, design, ns=22, nt=26):
    """Flag hanging limp from a pole at (pu, pv): the hoist runs 1.30 m down the pole from zt, the cloth falls in
    three folds to about 0.5 m out from the pole along (eu, ev) and the fly corner hangs 0.45 m below the hoist
    foot; the last row and column are the fringe. design(s, t) gives the material index at flag coordinates s
    (hoist to fly) and t (top to bottom), the fringe beyond 1."""
    nu, nv = -ev, eu
    S = [1.06 * i / ns for i in range(ns + 1)]
    T = [1.04 * j / nt for j in range(nt + 1)]

    def P(s, t):
        sc, tc = min(s, 1.0), min(t, 1.0)
        a = 0.02 + s * (0.52 - 0.22 * tc)
        off = 0.045 * math.sin(3 * math.pi * sc + 0.6) * (0.3 + 0.7 * tc) * min(1.0, 4 * sc)
        return (pu + eu * a + nu * off, pv + ev * a + nv * off, zt - t * (1.30 + 0.45 * sc))
    pts = [P(s, t) for t in T for s in S]
    faces, mi = [], []
    for j in range(nt):
        for i in range(ns):
            k = j * (ns + 1) + i
            faces.append((k, k + 1, k + ns + 2, k + ns + 1))
            mi.append(design((S[i] + S[i + 1]) / 2, (T[j] + T[j + 1]) / 2))
    return pts, faces, mi


def us_design(s, t):
    if s > 1.0 or t > 1.0:
        return 3
    if s < 0.40 and t < 7 / 13:
        return 2
    return int(t * 13) % 2


def purdue_design(s, t):
    if s > 1.0 or t > 1.0:
        return 1
    r = math.hypot((s - 0.5) / 0.19, (t - 0.5) / 0.24)
    return 1 if r < 0.72 or 0.84 < r < 1.0 else 0


def pole_geo(pu, pv, zt):
    """Brass indoor flag pole: weighted disc stand, collar, pole, ball and spear finial."""
    return join(ring_geo(pu, pv, F2, F2 + 0.035, 0.20, n=32), ring_geo(pu, pv, F2 + 0.035, F2 + 0.11, 0.045, n=16),
                ring_geo(pu, pv, F2 + 0.11, zt + 0.10, 0.016, n=12), sphere_geo(pu, pv, zt + 0.135, 0.035, 12, 6),
                cone_geo(pu, pv, zt + 0.165, zt + 0.32, 0.03, 12))


def star_base(cu, cv):
    """Swivel-chair column on a five-arm base with ball casters (replaces the first-pass 0.64 m brass drum)."""
    parts = [ring_geo(cu, cv, F2 + 0.10, F2 + 0.42, 0.028, n=16), ring_geo(cu, cv, F2 + 0.07, F2 + 0.13, 0.06, n=20)]
    for k in range(5):
        t = 2 * math.pi * k / 5 + 0.3
        f = (math.cos(t), math.sin(t))
        parts.append(cbox(cu, cv, f, -0.022, 0.022, 0.04, 0.32, F2 + 0.07, F2 + 0.11))
        parts.append(sphere_geo(cu + 0.31 * f[0], cv + 0.31 * f[1], F2 + 0.032, 0.03, 10, 6))
    return join(*parts)


def sv(a, b):
    return tuple(sorted((a, b)))


def desk(g, wood, brass, lea, green, sage, log):
    """Pedestal desk (first pass: a 0.10 m slab on two plain boxes): a 45 mm walnut top, pedestals on recessed
    plinths with three drawers and brass pulls on the President's side, a centre drawer and a modesty panel; the
    President's chair gets a leather seat and raked back, walnut arms and a five-arm swivel base; the guest chairs
    become sage-upholstered walnut armchairs (puhistphot 422). Sizes estimated."""
    top = g("HOVD_Pres_Desk_Top")
    e = ext([top])
    zt = e[5]
    zu = zt - 0.045
    peds = sorted([g("HOVD_Pres_Desk_Ped_L"), g("HOVD_Pres_Desk_Ped_R")], key=lambda o: ctr([o])[0])
    pe = [ext([o]) for o in peds]
    seat = g("HOVD_Pres_Chair_Seat")
    cu, cv = ctr([seat])[:2]
    side = 1.0 if cv > (e[2] + e[3]) / 2 else -1.0
    pres = lambda q: q[3] if side > 0 else q[2]  # pedestal face toward the President
    vis = lambda q: q[2] if side > 0 else q[3]  # and toward the visitors
    remesh(top, box_geo(e[0], e[1], e[2], e[3], zu, zt), wood)
    k0, k1 = pe[0][1], pe[1][0]  # knee space
    extra = []
    if k1 - k0 > 0.2:
        bv = (vis(pe[0]) + vis(pe[1])) / 2
        fv = (pres(pe[0]) + pres(pe[1])) / 2
        km = (k0 + k1) / 2
        extra = [(box_geo(k0, k1, *sv(bv + side * 0.03, bv + side * 0.05), F2 + 0.22, zu), 0),
                 (box_geo(k0, k1, *sv(fv - side * 0.03, fv), zu - 0.075, zu), 0),
                 (box_geo(km - 0.06, km + 0.06, *sv(fv, fv + side * 0.018), zu - 0.045, zu - 0.03), 1)]
    for i, (o, q) in enumerate(zip(peds, pe)):
        u0, u1, v0, v1 = q[:4]
        fv, uc = pres(q), (u0 + u1) / 2
        parts = [(box_geo(u0, u1, v0, v1, F2 + 0.06, zu), 0),
                 (box_geo(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, F2, F2 + 0.06), 0)]
        for (d0, d1) in ((0.07, 0.27), (0.29, 0.49), (0.51, zu - F2 - 0.015)):
            zc = F2 + (d0 + d1) / 2
            parts.append((box_geo(u0 + 0.02, u1 - 0.02, *sv(fv, fv + side * 0.012), F2 + d0, F2 + d1), 0))
            parts.append((box_geo(uc - 0.05, uc + 0.05, *sv(fv + side * 0.012, fv + side * 0.03), zc - 0.01,
                                  zc + 0.01), 1))
        remesh(o, jm(*(parts + (extra if i == 0 else []))), [wood, brass])
    restyle([g("HOVD_Pres_Desk_Blotter")], green)
    se = g("HOVD_Pres_Desk_Seal")
    q = ext([se])
    remesh(se, ring_geo((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, q[4], q[4] + 0.012, 0.06, n=24), brass)
    f = (0.0, -side)
    remesh(seat, fr(cu, cv, f, pbox(-0.27, 0.27, -0.24, 0.27, F2 + 0.42, F2 + 0.53, 0.035)), lea)
    remesh(g("HOVD_Pres_Chair_Back"), join(cbox(cu, cv, f, -0.26, 0.26, -0.34, -0.22, F2 + 0.53, F2 + 1.16, 0.08),
                                           cbox(cu, cv, f, -0.25, 0.25, -0.43, -0.29, F2 + 1.12, F2 + 1.21)), lea)
    for nm, sa in (("L", -1.0), ("R", 1.0)):
        a0, a1 = sv(sa * 0.255, sa * 0.335)
        p0, p1 = sv(sa * 0.26, sa * 0.31)
        remesh(g("HOVD_Pres_Chair_Arm_" + nm), join(cbox(cu, cv, f, a0, a1, -0.20, 0.22, F2 + 0.64, F2 + 0.675),
                                                    cbox(cu, cv, f, p0, p1, 0.13, 0.17, F2 + 0.46, F2 + 0.64),
                                                    cbox(cu, cv, f, p0, p1, -0.17, -0.13, F2 + 0.46, F2 + 0.64)), wood)
    remesh(g("HOVD_Pres_Chair_Base"), star_base(cu, cv), brass)
    for sd in ("L", "R"):
        st = g("HOVD_Pres_Guest_Seat_" + sd)
        c = ctr([st])
        p = chair_parts(c[0], c[1], (0.0, side), 0.58, 0.90)
        remesh(g("HOVD_Pres_Guest_Legs_" + sd), join(p["frame"], p["arm_l"], p["arm_r"]), wood)
        remesh(st, p["seat"], sage)
        remesh(g("HOVD_Pres_Guest_Back_" + sd), p["back"], sage)
    log["desk"] = {"top": [round(x, 3) for x in e], "peds": [[round(x, 3) for x in q[:4]] for q in pe],
                   "knee": [round(k0, 3), round(k1, 3)], "side": side, "chair": [round(cu, 3), round(cv, 3)]}


def fireplace(g, stone, soot, log):
    """Limestone chimney-piece in place of the first-pass 2.0 m block: a breast at least 0.36 m deep, pilasters with
    plinths and capitals, an architrave round a 0.90 x 0.78 m opening, a frieze tablet, a moulded shelf at 1.17 m, a
    raised overmantel panel and a hearth slab; a sooted firebox and a low bed of coals. No photograph of this
    fireplace has been found: form and sizes are estimates."""
    m = g("HOVD_Pres_Fireplace_Mantel")
    u0, u1, v0, v1, _, z1 = ext([m])
    cu, vf = (u0 + u1) / 2, v0 + max(v1 - v0, 0.36)
    ow, oh, zs = min(0.90, u1 - u0 - 0.70), 0.78, F2 + 1.17
    o0, o1, zo, zh = cu - ow / 2, cu + ow / 2, F2 + oh, F2 + 0.03
    P = [box_geo(u0 - 0.10, u1 + 0.10, v0, vf + 0.40, F2, zh),  # hearth
         box_geo(u0 + 0.02, o0, v0, vf, zh, zs - 0.09), box_geo(o1, u1 - 0.02, v0, vf, zh, zs - 0.09),
         box_geo(o0, o1, v0, vf, zo, zs - 0.09),  # breast and frieze
         box_geo(o0 - 0.06, o0, vf, vf + 0.015, zh, zo), box_geo(o1, o1 + 0.06, vf, vf + 0.015, zh, zo),
         box_geo(o0 - 0.06, o1 + 0.06, vf, vf + 0.015, zo, zo + 0.06),  # architrave
         box_geo(cu - 0.28, cu + 0.28, vf, vf + 0.015, zo + 0.10, zs - 0.13),  # frieze tablet
         box_geo(u0 - 0.03, u1 + 0.03, v0, vf + 0.07, zs - 0.09, zs - 0.05),  # bed mould
         box_geo(u0 - 0.06, u1 + 0.06, v0, vf + 0.10, zs - 0.05, zs)]  # shelf
    for (a0, a1) in ((u0, u0 + 0.20), (u1 - 0.20, u1)):
        P += [box_geo(a0, a1, vf, vf + 0.035, zh + 0.10, zs - 0.21),
              box_geo(a0 - 0.012, a1 + 0.012, vf, vf + 0.05, zh, zh + 0.10),
              box_geo(a0 - 0.012, a1 + 0.012, vf, vf + 0.05, zs - 0.21, zs - 0.15)]
    over = z1 > zs + 0.30
    if over:
        P += [box_geo(u0 + 0.08, u1 - 0.08, v0, v0 + 0.10, zs, z1 - 0.05),
              box_geo(u0 + 0.22, u1 - 0.22, v0 + 0.10, v0 + 0.125, zs + 0.14, z1 - 0.19),
              box_geo(u0 + 0.05, u1 - 0.05, v0, v0 + 0.14, z1 - 0.05, z1)]
    remesh(m, join(*P), stone)
    vb = v0 + 0.06
    remesh(g("HOVD_Pres_Firebox"), join(box_geo(o0, o1, v0 + 0.03, vb, zh, zo), box_geo(o0, o0 + 0.03, vb, vf, zh, zo),
                                        box_geo(o1 - 0.03, o1, vb, vf, zh, zo), box_geo(o0, o1, vb, vf, zo - 0.03, zo),
                                        box_geo(o0 + 0.03, o1 - 0.03, vb, vf, zh, zh + 0.015)), soot)
    em = g("HOVD_Pres_Embers")
    glow = em.material_slots[0].material if em.material_slots and em.material_slots[0].material else soot
    w, d = (ow - 0.30) / 6, (vf - vb - 0.16) / 3
    remesh(em, join(*[box_geo(o0 + 0.15 + i * w, o0 + 0.15 + (i + 0.8) * w, vb + 0.08 + j * d, vb + 0.08 + (j + 0.8) * d,
                              zh + 0.015, zh + 0.03 + 0.012 * ((3 * i + 5 * j) % 4)) for i in range(6) for j in range(3)]),
           glow)
    ck = g("HOVD_Pres_Mantel_Clock")
    q = ext([ck])
    dk = q[3] - q[2]
    vc = min(v0 + 0.115 + dk / 2, vf + 0.09 - dk / 2) if over else (v0 + vf + 0.10) / 2
    shift([ck], cu - (q[0] + q[1]) / 2, vc - (q[2] + q[3]) / 2, zs - q[4])
    log["fireplace"] = {"mantel_fp": [round(x, 3) for x in (u0, u1, v0, v1, z1)], "front_v": round(vf, 3),
                        "opening": [round(o0, 3), round(o1, 3), round(zo, 3)], "shelf_z": round(zs, 3),
                        "overmantel": over}


def pres_furniture(coll, g, log):
    """r02 President's office furniture (see the section note above): each first-pass part remeshed in place."""
    wood = mat_noise("HOVD2_Pres_Walnut", (0.12, 0.06, 0.032), 0.35, 25.0, 0.2)
    sage = mat_noise("HOVD2_Upholstery_Sage", (0.30, 0.36, 0.26), 0.85, 30.0, 0.12)
    lea = mat_noise("HOVD2_Pres_Leather", (0.06, 0.035, 0.025), 0.4, 14.0, 0.15)
    brass = new_mat("HOVD2_Pres_Brass", (0.62, 0.45, 0.20), 0.32, 1.0)[0]
    green = mat_noise("HOVD2_Desk_Blotter", (0.03, 0.08, 0.05), 0.6, 12.0, 0.1)
    soot = new_mat("HOVD2_Firebox_Soot", (0.02, 0.018, 0.016), 0.9)[0]
    fab = {k: new_mat("HOVD2_Flag_" + k, c, r, mt)[0] for (k, c, r, mt) in (
        ("Red", (0.42, 0.035, 0.045), 0.7, 0.0), ("White", (0.74, 0.73, 0.69), 0.7, 0.0),
        ("Navy", (0.025, 0.04, 0.14), 0.7, 0.0), ("Gold", (0.62, 0.45, 0.16), 0.45, 0.35),
        ("Black", (0.018, 0.018, 0.02), 0.6, 0.0))}
    s, b = sofa_geos(19.48, 4.55, (0.0, -1.0), 2.10, 0.88, 2)
    remesh(g("HOVD_Chesterfield_Sofa_Seat"), s, [sage, wood])
    remesh(g("HOVD_Chesterfield_Sofa_Back"), b, [sage])
    s, b = sofa_geos(17.80, 2.95, (1.0, 0.0), 0.84, 0.84, 1)
    remesh(g("HOVD_Chesterfield_Chair_Seat"), s, [sage, wood])
    remesh(g("HOVD_Chesterfield_Chair_Back"), b, [sage])
    remesh(g("HOVD_Coffee_Table"), coffee_geo(19.48, 3.0), wood)
    desk(g, wood, brass, lea, green, sage, log)
    mt = g("HOVD_Pres_Fireplace_Mantel")
    stone = mt.material_slots[0].material if mt.material_slots else None
    if stone is None:
        stone = mat_noise("HOVD2_Mantel_Limestone", (0.62, 0.58, 0.50), 0.7, 8.0, 0.15)
    fireplace(g, stone, soot, log)
    k = math.hypot(1.0, 0.36)
    flags = []
    for old, new, tu, eu, design, mats in (("US", "US", 20.78, 1.0, us_design, ("Red", "White", "Navy", "Gold")),
                                          ("IN", "Purdue", 18.18, -1.0, purdue_design, ("Black", "Gold"))):
        pole, ban = g("HOVD_Flag_%s_Pole" % old), g("HOVD_Flag_%s_Banner" % old)
        remesh(pole, pole_geo(tu, 10.1, F2 + 2.40), brass)
        remesh(ban, flag_geo(tu, 10.1, F2 + 2.40, eu / k, -0.36 / k, design), [fab[n] for n in mats], True)
        pole.name, ban.name = "HOVD_Flag_%s_Pole" % new, "HOVD_Flag_%s_Banner" % new
        flags.append(ban.name)
    log["pres_furniture"] = {"sofa": [19.48, 4.55, 2.10, 0.88], "lounge_chair": [17.80, 2.95, 0.84],
                             "coffee_table": [19.48, 3.0, 0.96], "flags": flags}


def restyle(obs, mat):
    """Give each object its own data copy with every material slot set to mat."""
    for o in obs:
        if o is None:
            continue
        if o.type in ("MESH", "CURVE", "FONT", "SURFACE"):
            o.data = o.data.copy()
            if not o.material_slots:
                o.data.materials.append(mat)
        for sl in o.material_slots:
            sl.material = mat


def join(*parts):
    pts, faces = [], []
    for p, f in parts:
        b = len(pts)
        pts += list(p)
        faces += [tuple(b + i for i in q) for q in f]
    return pts, faces


def remesh(o, geo, mat, smooth=False):
    """Replace the mesh of o by geo = ((u, v, z) points, faces[, per-face material indices]), stored in o's local
    frame, with the material mat (or a list of materials indexed by geo[2]); face normals recalculated."""
    pts, faces = geo[0], geo[1]
    mats = list(mat) if isinstance(mat, (list, tuple)) else [mat]
    inv = o.matrix_world.inverted()
    me = bpy.data.meshes.new(o.name + "_SP2")
    me.from_pydata([inv @ Vector(W(*p)) for p in pts], [], faces)
    for m in mats:
        me.materials.append(m)
    if len(geo) > 2:
        me.polygons.foreach_set("material_index", [int(k) for k in geo[2]])
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.update()
    o.data = me
    for i, sl in enumerate(o.material_slots):
        sl.material = mats[min(i, len(mats) - 1)]


def ring_geo(cu, cv, z0, z1, r1, r0=0.0, n=48):
    """Flat annulus r0..r1 from z0 to z1 (a disc when r0 is 0)."""
    t = [2 * math.pi * k / n for k in range(n)]
    rs = (r0, r1) if r0 > 0 else (r1,)
    m = len(rs)
    pts = [(cu + r * math.cos(a), cv + r * math.sin(a), z) for z in (z0, z1) for r in rs for a in t]
    ix = lambda zi, ri, k: (zi * m + ri) * n + k % n
    faces = [(ix(0, m - 1, k), ix(0, m - 1, k + 1), ix(1, m - 1, k + 1), ix(1, m - 1, k)) for k in range(n)]
    if m == 2:
        for k in range(n):
            faces += [(ix(1, 0, k), ix(1, 1, k), ix(1, 1, k + 1), ix(1, 0, k + 1)),
                      (ix(0, 0, k + 1), ix(0, 1, k + 1), ix(0, 1, k), ix(0, 0, k)),
                      (ix(1, 0, k + 1), ix(0, 0, k + 1), ix(0, 0, k), ix(1, 0, k))]
    else:
        faces += [tuple(ix(1, 0, k) for k in range(n)), tuple(ix(0, 0, k) for k in range(n - 1, -1, -1))]
    return pts, faces


def torus_geo(cu, cv, cz, R, r, n=40, m=8):
    pts = [(cu + (R + r * math.cos(b)) * math.cos(a), cv + (R + r * math.cos(b)) * math.sin(a), cz + r * math.sin(b))
           for a in [2 * math.pi * i / n for i in range(n)] for b in [2 * math.pi * j / m for j in range(m)]]
    faces = [(i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + (j + 1) % m, i * m + (j + 1) % m)
             for i in range(n) for j in range(m)]
    return pts, faces


def box_geo(u0, u1, v0, v1, z0, z1):
    pts = [(u, v, z) for z in (z0, z1) for v in (v0, v1) for u in (u0, u1)]
    return pts, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def bowl_geo(cu, cv, z0, z1, R, n=32, k=6):
    """Hemispherical bowl: pole at z0, rim of radius R at z1 closed by a flat lid."""
    prof = [(R * math.sin(math.pi / 2 * i / k), z1 - (z1 - z0) * math.cos(math.pi / 2 * i / k)) for i in range(1, k + 1)]
    pts = [(cu, cv, z0)] + [(cu + r * math.cos(2 * math.pi * j / n), cv + r * math.sin(2 * math.pi * j / n), z)
                            for (r, z) in prof for j in range(n)]
    faces = [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)]
    for i in range(k - 1):
        a, b = 1 + i * n, 1 + (i + 1) * n
        faces += [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
    faces.append(tuple(1 + (k - 1) * n + j for j in range(n)))
    return pts, faces


def globes(bulbs, centres, r=0.05):
    """The first-pass pendant bulbs are 0.2 m cubes: each becomes a small smooth globe at its new centre."""
    n = 0
    for o, (cu, cv, cz) in zip(bulbs, centres):
        if o.type != "MESH":
            continue
        c = Vector(W(cu, cv, cz))
        bm = bmesh.new()
        try:
            bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r)
        except TypeError:
            bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, diameter=r)
        inv = o.matrix_world.inverted()
        for vt in bm.verts:
            vt.co = inv @ (c + vt.co)
        me = bpy.data.meshes.new(o.data.name + "_Globe")
        bm.to_mesh(me)
        bm.free()
        for m in o.data.materials:
            me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        o.data = me
        n += 1
    return n


def lobby(coll, g, log):
    """Seal: a 2.6 m inlay (dark marble disc, two brass bands, the first-pass P scaled into the centre) in place of the
    first-pass 4.5 m gold disc. Pendants: the first-pass parts rebuilt as a brass stem, a 1.1 m ring of eight globes
    on four spokes and an alabaster bowl with a brass rim (the first pass hung 3.6 m saturated-gold rings)."""
    brass = new_mat("HOVD2_Antique_Brass", (0.50, 0.36, 0.17), 0.38, 1.0)[0]
    marble = mat_noise("HOVD2_Seal_Marble_Dark", (0.03, 0.05, 0.045), 0.15, 4.0, 0.3)
    alab = new_mat("HOVD2_Alabaster_Bowl", (0.85, 0.78, 0.62), 0.5, emit=(1.0, 0.88, 0.70), estr=1.5)[0]
    seal = [o for o in coll.all_objects if o.name.startswith("HOVD_Rotunda_Seal_")]
    ring = g("HOVD_Rotunda_Seal_Gold_Ring_Outer")
    e = ext([ring])
    s0 = min(1.0, 1.3 / (max(e[1] - e[0], e[3] - e[2]) / 2))
    c = ctr([ring])
    xform(seal, (c[0], c[1], 0.0), (19.48, 5.95, 3.495), 0.0, s0)
    cu, cv, z = 19.48, 5.95, 3.99  # lobby floor top
    med, inner, p = g("HOVD_Rotunda_Seal_Medallion"), g("HOVD_Rotunda_Seal_Gold_Ring_Inner"), g("HOVD_Rotunda_Seal_Center_P")
    remesh(med, ring_geo(cu, cv, z - 0.01, z + 0.003, 1.22), marble)
    remesh(ring, ring_geo(cu, cv, z - 0.01, z + 0.005, 1.30, 1.22), brass)
    remesh(inner, ring_geo(cu, cv, z - 0.01, z + 0.005, 0.96, 0.92), brass)
    e = ext([p])
    s = min(1.0, 0.45 / max(1e-6, max(e[1] - e[0], e[3] - e[2]) / 2))
    xform([p], ((e[0] + e[1]) / 2, (e[2] + e[3]) / 2, e[4]), (cu, cv, z + 0.002), 0.0, s)
    fit_z([p], z + 0.002, z + 0.006)
    others = [o for o in seal if o not in (med, ring, inner)]
    restyle(others, brass)
    log["seal"] = {"group_scale": round(s0, 3), "P_scale": round(s, 3), "P_type": p.type,
                   "brass": [o.name for o in others], "P_ext": [round(x, 3) for x in ext([p])]}
    bulbs = [o for o in coll.all_objects if o.name.startswith("HOVD_Chandelier_Bulb")]
    R, zr, v, d, h = 0.55, 7.10, 5.94, 0.008, 0.018
    for tag, tu in (("-5.0", 15.68), ("5.0", 23.28)):
        parts = [g(n % tag) for n in ("HOVD_Chandelier_Rod_%s", "HOVD_Chandelier_Ring1_%s",
                                      "HOVD_Chandelier_Ring2_%s", "HOVD_Chandelier_Bowl_%s", "HOVD_Rotunda_Light_%s")]
        c = ctr([parts[1]])
        mine = [b for b in bulbs if math.hypot(ctr([b])[0] - c[0], ctr([b])[1] - c[1]) < 3.0]
        mine.sort(key=lambda b: math.atan2(ctr([b])[1] - c[1], ctr([b])[0] - c[0]))
        xform(parts + mine, (c[0], c[1], 0.0), (tu, v, 0.94), 0.0, 1.0)
        remesh(parts[0], join(ring_geo(tu, v, 6.58, 7.62, h, n=12), ring_geo(tu, v, 7.60, 7.67, 0.09, n=24)), brass)
        spokes = [box_geo(tu + h, tu + R, v - d, v + d, zr - d, zr + d),
                  box_geo(tu - R, tu - h, v - d, v + d, zr - d, zr + d),
                  box_geo(tu - d, tu + d, v + h, v + R, zr - d, zr + d),
                  box_geo(tu - d, tu + d, v - R, v - h, zr - d, zr + d)]
        remesh(parts[1], join(torus_geo(tu, v, zr, R, 0.016), *spokes), brass, True)
        remesh(parts[2], torus_geo(tu, v, 6.58, 0.30, 0.014, 32, 8), brass, True)
        remesh(parts[3], bowl_geo(tu, v, 6.36, 6.58, 0.30), alab, True)
        # the first-pass lamp sat inside the closed bowl (it lit only the bowl): hang it just below the bowl
        set_loc(parts[4], tu, v, 6.36 - 0.22)
        k = max(1, len(mine))
        cs = [(tu + R * math.cos(2 * math.pi * i / k), v + R * math.sin(2 * math.pi * i / k), zr + 0.066)
              for i in range(k)]
        log["chandelier_%s" % tu] = {"ring_diameter": 2 * R, "bulbs": len(mine), "globes": globes(mine, cs)}
    for k, (tu, tv, rot) in zip((1, 2, 3, 4), ((13.345, 3.6, 90), (13.345, 8.3, 90), (25.615, 3.6, -90),
                                              (25.615, 8.3, -90))):
        p, lt = g("HOVD_Portrait_%d" % k), g("HOVD_Portrait_Light_%d" % k)
        c = ctr([p])
        xform([p, lt], c, (tu, tv, c[2] - 0.15), rot)


def clamp_emission(obs):
    out, seen = [], set()
    for o in obs:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            m = slot.material
            if m is None or m.name in seen or not m.use_nodes:
                continue
            seen.add(m.name)
            cap = 1.5 if o.name.startswith("HOVD_Screen_") else 3.0
            for n in m.node_tree.nodes:
                key = {"BSDF_PRINCIPLED": "Emission Strength", "EMISSION": "Strength"}.get(n.type)
                if key and key in n.inputs and not n.inputs[key].is_linked and n.inputs[key].default_value > cap:
                    out.append((m.name, round(n.inputs[key].default_value, 2), cap))
                    n.inputs[key].default_value = cap
    return out


# first-pass lamp powers (5500-6100 W) blew the rooms out against daylight; these give about 0.3 W/m2 on the
# floors, the level of the emissive ceiling panels elsewhere (watts, soft radius)
LAMPS = {"HOVD_Pres_Light": (45.0, 0.25), "HOVD_Pres_Banker_Light": (4.0, 0.05), "HOVD_Board_Light": (60.0, 0.3),
         "HOVD_Rotunda_Light_-5.0": (28.0, 0.35), "HOVD_Rotunda_Light_5.0": (28.0, 0.35)}


def tune_lamps(g, log):
    out = []
    for nm, (watt, rad) in LAMPS.items():
        o = g(nm)
        if o.type == "LIGHT":
            out.append((nm, round(o.data.energy, 1), watt))
            o.data.energy = watt
            o.data.shadow_soft_size = rad
    log["lamps_retuned"] = out


def place_first_pass(coll):
    log = {"deleted": delete_first_pass(coll)}
    missing = []

    def g(name):
        o = coll.all_objects.get(name)
        if o is None:
            missing.append(name)
            raise KeyError(name)
        return o

    trustees(coll, g, log)
    presidents(coll, g, log)
    lobby(coll, g, log)
    tune_lamps(g, log)
    kept = [o for o in coll.all_objects if o.name.startswith("HOVD_") and not o.name.startswith("HOVD2_")]
    log["kept"] = len(kept)
    log["emission_clamped"] = clamp_emission(kept)
    log["lamps"] = [(o.name, o.data.type, round(o.data.energy, 1)) for o in kept if o.type == "LIGHT"]
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    return log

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
          "HOVD_Pres_Room_", "HOVD_Board_Floor", "HOVD_Board_Ceiling", "HOVD_Board_Wainscot_", "HOVD_Board_Room_")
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
    ac = [g("HOVD_Board_Acoustic_Panel"), g("HOVD_Board_Gold_Seal_Ring"), g("HOVD_Board_Gold_Seal_Emblem")]
    place(ac, [ac[0]], 32.86, 1.35, 3.20, rot=-90)
    for nm, tv in (("HOVD_Screen_W", 3.17), ("HOVD_Screen_E", 6.61)):
        s = g(nm)
        place([s], [s], 26.03, tv, rot=-90)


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


def restyle(obs, mat):
    """Give each mesh object its own mesh copy with every material slot set to mat."""
    for o in obs:
        if o is None or o.type != "MESH":
            continue
        o.data = o.data.copy()
        if not o.data.materials:
            o.data.materials.append(mat)
        for i in range(len(o.data.materials)):
            o.data.materials[i] = mat


def globes(bulbs, r=0.055):
    """The first-pass pendant bulbs are 0.2 m cubes: replace each mesh by a small smooth globe at its centre."""
    n = 0
    for o in bulbs:
        if o.type != "MESH" or not len(o.data.vertices):
            continue
        c = Vector(W(*ctr([o])))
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
    # floor seal: 2.6 m antique-brass rings on a dark marble field (the first pass laid a 4.6 m plain gold disc)
    seal = [o for o in coll.all_objects if o.name.startswith("HOVD_Rotunda_Seal_")]
    ring = g("HOVD_Rotunda_Seal_Gold_Ring_Outer")
    e = ext([ring])
    s = min(1.0, 1.3 / (max(e[1] - e[0], e[3] - e[2]) / 2))
    c = ctr([ring])
    xform(seal, (c[0], c[1], 0.0), (19.48, 5.95, 3.495), 0.0, s)
    log["seal_scale"] = round(s, 3)
    brass = new_mat("HOVD2_Antique_Brass", (0.50, 0.36, 0.17), 0.38, 1.0)[0]
    marble = mat_noise("HOVD2_Seal_Marble_Dark", (0.03, 0.05, 0.045), 0.15, 4.0, 0.3)
    alab = new_mat("HOVD2_Alabaster_Bowl", (0.85, 0.78, 0.62), 0.5, emit=(1.0, 0.88, 0.70), estr=1.5)[0]
    med = g("HOVD_Rotunda_Seal_Medallion")
    restyle([med], marble)
    restyle([o for o in seal if o is not med], brass)
    bulbs = [o for o in coll.all_objects if o.name.startswith("HOVD_Chandelier_Bulb")]
    groups = []
    for tag, tu in (("-5.0", 15.68), ("5.0", 23.28)):
        parts = [g(n % tag) for n in ("HOVD_Chandelier_Rod_%s", "HOVD_Chandelier_Ring1_%s",
                                      "HOVD_Chandelier_Ring2_%s", "HOVD_Chandelier_Bowl_%s", "HOVD_Rotunda_Light_%s")]
        c = ctr([parts[1]])
        mine = [b for b in bulbs if math.hypot(ctr([b])[0] - c[0], ctr([b])[1] - c[1]) < 3.0]
        groups.append((parts, mine, c, tu))
    for parts, mine, c, tu in groups:
        e = ext([parts[1]])
        s = min(1.0, 1.0 / (max(e[1] - e[0], e[3] - e[2]) / 2))
        xform([p for p in parts if p] + mine, (c[0], c[1], 0.0), (tu, 5.94, 0.94), 0.0, s)
        fit_z([parts[0]], ext([parts[1]])[5] - 0.01, 7.66)
        # the first-pass lamp sat inside the closed bowl (it lit only the bowl): hang it just below the bowl
        set_loc(parts[4], tu, 5.94, ext([parts[3]])[4] - 0.22)
        restyle(parts[:3], brass)  # rod and rings: antique brass instead of saturated gold
        restyle([parts[3]], alab)  # glowing alabaster bowl
        log["chandelier_%s" % tu] = {"scale": round(s, 3), "bulbs": len(mine), "globes": globes(mine)}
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

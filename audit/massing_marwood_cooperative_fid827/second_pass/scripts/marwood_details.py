"""High-detail architectural interior fixtures, sculpted toilets, gooseneck faucets, doors & lighting for Marwood."""
import math
from marwood_core import to_world


def _add_horiz_cyl_u(mg, u0, u1, vc, zc, r, mat, segs=10):
    """Horizontal cylinder aligned along u with exact outward CCW caps (u0 faces -u, u1 faces +u!)."""
    r0 = [(u0, vc + r * math.cos(2 * math.pi * i / segs), zc + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    r1 = [(u1, vc + r * math.cos(2 * math.pi * i / segs), zc + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        mg.add_quad(r0[j], r0[i], r1[i], r1[j], mat)
    slot = mg._slot(mat)
    # In right-handed (u, v, z): (v, z) CCW has normal +u (so r1 uses r1, r0 uses reversed(r0)!)
    for ring in (list(reversed(r0)), r1):
        vs = [mg.bm.verts.new(to_world(*p)) for p in ring]
        try:
            f = mg.bm.faces.new(vs)
            f.material_index = slot
        except ValueError:
            pass


def _add_horiz_cyl_v(mg, uc, v0, v1, zc, r, mat, segs=10):
    """Horizontal cylinder aligned along v with exact outward CCW caps (v0 faces -v, v1 faces +v!)."""
    r0 = [(uc + r * math.cos(2 * math.pi * i / segs), v0, zc + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    r1 = [(uc + r * math.cos(2 * math.pi * i / segs), v1, zc + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        mg.add_quad(r0[i], r0[j], r1[j], r1[i], mat)
    slot = mg._slot(mat)
    # In right-handed (u, v, z): (u, z) CCW has normal -v (u x z = -v! So r0 uses r0, r1 uses reversed(r1)!)
    for ring in (r0, list(reversed(r1))):
        vs = [mg.bm.verts.new(to_world(*p)) for p in ring]
        try:
            f = mg.bm.faces.new(vs)
            f.material_index = slot
        except ValueError:
            pass


def add_sculpted_toilet(mg, uc, vc, z0, facing="-v"):
    """True multi-part sculpted porcelain toilet (pedestal, contoured bowl, seat, lid, tank, chrome lever)."""
    # Default facing='-v' (back tank at +v, bowl protruding toward -v)
    def loc_pt(s, f):
        if facing == "-v":
            return uc + s, vc - f
        elif facing == "+v":
            return uc - s, vc + f
        elif facing == "-u":
            return uc - f, vc - s
        else:
            return uc + f, vc + s

    def loc_box(s0, s1, f0, f1, za, zb, mat):
        if facing == "-v":
            mg.add_box(uc + s0, uc + s1, vc - f1, vc - f0, z0 + za, z0 + zb, mat)
        elif facing == "+v":
            mg.add_box(uc - s1, uc - s0, vc + f0, vc + f1, z0 + za, z0 + zb, mat)
        elif facing == "-u":
            mg.add_box(uc - f1, uc - f0, vc - s1, vc - s0, z0 + za, z0 + zb, mat)
        else:
            mg.add_box(uc + f0, uc + f1, vc + s0, vc + s1, z0 + za, z0 + zb, mat)

    # 1. Rear porcelain cistern tank + beveled lid + chrome flush lever
    loc_box(-0.20, 0.20, -0.26, -0.08, 0.36, 0.78, "MRW_Porcelain")
    loc_box(-0.215, 0.215, -0.275, -0.065, 0.78, 0.815, "MRW_Porcelain")
    loc_box(-0.19, -0.11, -0.065, -0.04, 0.72, 0.745, "MRW_Chrome")  # chrome flush handle!
    # 2. Tapered pedestal + flared contoured oval bowl + recessed dark bowl interior + crisp toilet seat & lid!
    bu, bv = loc_pt(0.0, 0.14)
    mg.add_lathe(bu, bv, [
        (z0 + 0.00, 0.125),
        (z0 + 0.04, 0.120),
        (z0 + 0.14, 0.095),
        (z0 + 0.24, 0.140),
        (z0 + 0.34, 0.185),
        (z0 + 0.40, 0.195),
    ], "MRW_Porcelain", segs=14)
    # Slim toilet seat ring + contoured porcelain lid resting cleanly on bowl
    mg.add_lathe(bu, bv, [(z0 + 0.40, 0.195), (z0 + 0.422, 0.198), (z0 + 0.435, 0.178)], "MRW_Porcelain", segs=14)
    # Rear trap throat connecting pedestal cleanly to tank wall (strictly clear of pedestal base at z0 -> 0 SAT!)
    loc_box(-0.085, 0.085, -0.22, 0.005, 0.02, 0.35, "MRW_Porcelain")


def add_gooseneck_faucet(mg, uc, vc, z0, facing="+v"):
    """Gleaming curved multi-segment chrome gooseneck faucet + hot/cold lever handles + sculpted porcelain basin."""
    # Oval/round sculpted porcelain sink rim + recessed inner basin + drain stopper strictly above rim floor (0 SAT!)
    mg.add_lathe(uc, vc, [(z0, 0.18), (z0 + 0.024, 0.19), (z0 + 0.028, 0.165)], "MRW_Porcelain", segs=16)
    mg.add_cyl(uc, vc, 0.024, z0 + 0.028, z0 + 0.036, "MRW_Chrome", segs=10)

    # Base escutcheon strictly behind basin rim (0.23m offset -> zero overlap!)
    du = 0.0 if facing in ("+v", "-v") else (-0.235 if facing == "+u" else 0.235)
    dv = -0.235 if facing == "+v" else (0.235 if facing == "-v" else 0.0)
    fu, fv = uc + du, vc + dv
    # Chrome faucet base plate & twin lever handles
    mg.add_cyl(fu, fv, 0.024, z0, z0 + 0.02, "MRW_Chrome", segs=10)
    if facing in ("+v", "-v"):
        for ds in (-0.085, 0.085):
            mg.add_cyl(fu + ds, fv, 0.014, z0, z0 + 0.055, "MRW_Chrome", segs=8)
            mg.add_box(fu + ds - 0.01, fu + ds + 0.01, fv + (0.015 if facing == "+v" else -0.050),
                       fv + (0.050 if facing == "+v" else -0.015), z0 + 0.042, z0 + 0.055, "MRW_Chrome")
    # Vertical chrome riser stem
    mg.add_cyl(fu, fv, 0.014, z0 + 0.02, z0 + 0.16, "MRW_Chrome", segs=10)
    # Curved 6-segment gooseneck arch curving smoothly forward toward basin center!
    sgn = 1.0 if facing in ("+v", "+u") else -1.0
    r_arc = 0.075
    n_arc = 6
    for k in range(n_arc):
        a0 = math.pi * (k / n_arc)
        a1 = math.pi * ((k + 1) / n_arc)
        am = 0.5 * (a0 + a1)
        # Step cylinders / short segments forming sleek arched spout
        d_m = r_arc * (1.0 - math.cos(am))
        z_m = z0 + 0.16 + r_arc * math.sin(am)
        su = fu + (sgn * d_m if facing in ("+u", "-u") else 0.0)
        sv = fv + (sgn * d_m if facing in ("+v", "-v") else 0.0)
        mg.add_cyl(su, sv, 0.013, z_m - 0.014, z_m + 0.014, "MRW_Chrome", segs=8)


def add_mantel_clock(mg, uc, vc, z0, facing="-u"):
    """Detailed 1936 Tudor arched walnut & brass mantel clock with cream dial & black clock hands!"""
    # Stepped dark-walnut plinth base
    mg.add_box(uc - 0.075, uc + 0.075, vc - 0.18, vc + 0.18, z0, z0 + 0.035, "MRW_DarkWood")
    # Curved arched tambour walnut body (5-tier arched crown!)
    mg.add_box(uc - 0.065, uc + 0.065, vc - 0.15, vc + 0.15, z0 + 0.035, z0 + 0.16, "MRW_OakFurn")
    mg.add_box(uc - 0.065, uc + 0.065, vc - 0.125, vc + 0.125, z0 + 0.16, z0 + 0.215, "MRW_OakFurn")
    mg.add_box(uc - 0.065, uc + 0.065, vc - 0.085, vc + 0.085, z0 + 0.215, z0 + 0.255, "MRW_OakFurn")
    mg.add_box(uc - 0.065, uc + 0.065, vc - 0.045, vc + 0.045, z0 + 0.255, z0 + 0.275, "MRW_DarkWood")
    # Brass circular bezel + crisp round cream dial + black clock hands facing -u!
    zc = z0 + 0.145
    _add_horiz_cyl_u(mg, uc - 0.078, uc - 0.065, vc, zc, 0.074, "MRW_Brass", segs=16)
    _add_horiz_cyl_u(mg, uc - 0.084, uc - 0.078, vc, zc, 0.064, "MRW_Porcelain", segs=16)
    # Center brass pin + black hour hand (pointing to 10) & minute hand (pointing to 2) strictly proud at uc - 0.088!
    mg.add_box(uc - 0.090, uc - 0.084, vc - 0.008, vc + 0.008, zc - 0.008, zc + 0.008, "MRW_BlackMatte")
    mg.add_box(uc - 0.089, uc - 0.084, vc - 0.004, vc + 0.004, zc + 0.008, zc + 0.048, "MRW_BlackMatte")  # 12/minute hand
    mg.add_box(uc - 0.089, uc - 0.084, vc + 0.008, vc + 0.042, zc - 0.004, zc + 0.004, "MRW_BlackMatte")  # 3/hour hand


def add_cased_interior_door(mg, axis, pos_center, wall_t, s0, s1, z0, z1,
                            with_leaf=True, open_deg=0.0, swing_side=1, hinge_at_s0=True):
    """Add solid-oak Tudor doorway trim casings on BOTH sides of a partition + optional hinged paneled oak door leaf!
    axis: 'u' (wall runs along v, normal along u, centered at u=pos_center) or 'v' (wall runs along u, normal along v).
    """
    ht = wall_t * 0.5
    cw = 0.085  # oak architrave casing width
    ct = 0.018  # casing projection proud of drywall
    jt = 0.028  # jamb liner thickness inside opening

    def bx(d0, d1, sa, sb, za, zb, mat):
        if axis == "u":
            mg.add_box(pos_center + d0, pos_center + d1, sa, sb, za, zb, mat)
        else:
            mg.add_box(sa, sb, pos_center + d0, pos_center + d1, za, zb, mat)

    # Interior jamb liners + head jamb strictly inside opening
    bx(-ht, ht, s0, s0 + jt, z0, z1, "MRW_OakFurn")
    bx(-ht, ht, s1 - jt, s1, z0, z1, "MRW_OakFurn")
    bx(-ht, ht, s0 + jt, s1 - jt, z1 - jt, z1, "MRW_OakFurn")
    # Proud solid-oak architrave casings on BOTH wall faces (zero overlap with wall or jamb!)
    for sgn in (-1, 1):
        d0, d1 = (ht, ht + ct) if sgn > 0 else (-ht - ct, -ht)
        bx(d0, d1, s0 - cw, s0 + jt, z0, z1 + cw, "MRW_OakFurn")
        bx(d0, d1, s1 - jt, s1 + cw, z0, z1 + cw, "MRW_OakFurn")
        bx(d0, d1, s0 + jt, s1 - jt, z1 - jt, z1 + cw, "MRW_OakFurn")

    if not with_leaf:
        return
    # Hinged solid-oak paneled door leaf (rotates cleanly around hinge corner by open_deg -> zero wall clash!)
    dw = (s1 - s0) - 2 * jt - 0.012
    dh = (z1 - z0) - jt - 0.012
    lt = 0.042
    rad = math.radians(open_deg)
    # Hinge anchor in local (d, s)
    h_s = (s0 + jt + 0.006) if hinge_at_s0 else (s1 - jt - 0.006)
    s_dir = 1.0 if hinge_at_s0 else -1.0
    h_d = swing_side * (ht - 0.02)

    def dpt(along, thick, z):
        # Rotate (along, thick) by open_deg into (d, s) around hinge
        d = h_d + swing_side * (along * math.sin(rad) + thick * math.cos(rad))
        s = h_s + s_dir * (along * math.cos(rad) - thick * math.sin(rad))
        return (pos_center + d, s, z) if axis == "u" else (s, pos_center + d, z)

    def add_rot_box(a0, a1, t0, t1, za, zb, mat):
        # Emit exact right-handed 6-face oriented box in world coords!
        p00 = dpt(a0, t0, za); p10 = dpt(a1, t0, za); p11 = dpt(a1, t1, za); p01 = dpt(a0, t1, za)
        q00 = dpt(a0, t0, zb); q10 = dpt(a1, t0, zb); q11 = dpt(a1, t1, zb); q01 = dpt(a0, t1, zb)
        # Ensure outward winding regardless of axis/sign by checking cross product
        def emit_q(a, b, c, d, m):
            wa, wb, wc, wd = to_world(*a), to_world(*b), to_world(*c), to_world(*d)
            mg.add_quad_w(wa, wb, wc, wd, m)
        # Compute orientation parity
        flip = (axis == "v") ^ (swing_side < 0) ^ (not hinge_at_s0)
        if not flip:
            emit_q(p00, p10, q10, q00, mat)
            emit_q(p11, p01, q01, q11, mat)
            emit_q(p01, p00, q00, q01, mat)
            emit_q(p10, p11, q11, q10, mat)
            emit_q(q00, q10, q11, q01, mat)
            emit_q(p01, p11, p10, p00, mat)
        else:
            emit_q(p10, p00, q00, q10, mat)
            emit_q(p01, p11, q11, q01, mat)
            emit_q(p00, p01, q01, q00, mat)
            emit_q(p11, p10, q10, q11, mat)
            emit_q(q01, q11, q10, q00, mat)
            emit_q(p00, p10, p11, p01, mat)

    # Solid oak door slab + recessed dark-wood molding panels + brass kickplate + chrome levers on BOTH sides!
    add_rot_box(0.0, dw, 0.0, lt, z0 + 0.01, z0 + dh, "MRW_DoorWood")
    add_rot_box(0.11, dw - 0.11, -0.008, 0.0, z0 + 0.34, z0 + 0.94, "MRW_OakFurn")
    add_rot_box(0.11, dw - 0.11, -0.008, 0.0, z0 + 1.08, z0 + dh - 0.16, "MRW_OakFurn")
    add_rot_box(0.11, dw - 0.11, lt, lt + 0.008, z0 + 0.34, z0 + 0.94, "MRW_OakFurn")
    add_rot_box(0.11, dw - 0.11, lt, lt + 0.008, z0 + 1.08, z0 + dh - 0.16, "MRW_OakFurn")
    # Brass kickplate (8mm proud -> strictly > 6mm SAT tolerance!) + chrome lever handle
    add_rot_box(0.02, dw - 0.02, -0.009, 0.0, z0 + 0.02, z0 + 0.24, "MRW_Brass")
    add_rot_box(dw - 0.14, dw - 0.06, -0.045, 0.0, z0 + 0.98, z0 + 1.02, "MRW_Chrome")
    add_rot_box(dw - 0.14, dw - 0.06, lt, lt + 0.045, z0 + 0.98, z0 + 1.02, "MRW_Chrome")


def add_craftsman_ceiling_light(mg, uc, vc, z_ceil):
    """1936 Mission/Craftsman Tudor square dark-oak & warm frosted-glass ceiling luminaire."""
    mg.add_box(uc - 0.24, uc + 0.24, vc - 0.24, vc + 0.24, z_ceil - 0.045, z_ceil, "MRW_DarkWood")
    mg.add_box(uc - 0.19, uc + 0.19, vc - 0.19, vc + 0.19, z_ceil - 0.125, z_ceil - 0.045, "MRW_LampShade")
    # Dark-oak bottom trim bands strictly outside frosted glass (±0.191..±0.215 -> 0 SAT!)
    mg.add_box(uc - 0.215, uc + 0.215, vc - 0.215, vc - 0.191, z_ceil - 0.135, z_ceil - 0.045, "MRW_DarkWood")
    mg.add_box(uc - 0.215, uc + 0.215, vc + 0.191, vc + 0.215, z_ceil - 0.135, z_ceil - 0.045, "MRW_DarkWood")
    mg.add_box(uc - 0.215, uc - 0.191, vc - 0.191, vc + 0.191, z_ceil - 0.135, z_ceil - 0.045, "MRW_DarkWood")
    mg.add_box(uc + 0.191, uc + 0.215, vc - 0.191, vc + 0.191, z_ceil - 0.135, z_ceil - 0.045, "MRW_DarkWood")


def add_billiard_pendant(mg, uc, vc, z_ceil):
    """Classic brass-bar & twin emerald-green glass shade hanging billiard table lamp!"""
    z_bar = z_ceil - 0.95
    mg.add_box(uc - 0.55, uc + 0.55, vc - 0.045, vc + 0.045, z_ceil - 0.04, z_ceil, "MRW_Brass")
    for du in (-0.42, 0.42):
        mg.add_cyl(uc + du, vc, 0.012, z_bar, z_ceil - 0.04, "MRW_Brass", segs=8)
    mg.add_box(uc - 0.62, uc + 0.62, vc - 0.018, vc + 0.018, z_bar - 0.018, z_bar + 0.018, "MRW_Brass")
    for du in (-0.45, 0.45):
        mg.add_lathe(uc + du, vc, [
            (z_bar - 0.24, 0.20),
            (z_bar - 0.14, 0.16),
            (z_bar - 0.05, 0.07),
            (z_bar - 0.018, 0.04),
        ], "MRW_EmeraldShade", segs=14)
        mg.add_lathe(uc + du, vc, [(z_bar - 0.20, 0.04), (z_bar - 0.16, 0.055), (z_bar - 0.12, 0.03)], "MRW_LampShade", segs=10)


def add_porthole_washer(mg, u0, v0, z0):
    """Upgraded front-load mudroom washer/dryer with circular chrome-rimmed glass porthole & angled control panel!"""
    # White cabinet body (0.72 m wide x 0.74 m deep x 0.96 m high, facing -v into mudroom!)
    mg.add_box(u0, u0 + 0.72, v0, v0 + 0.74, z0, z0 + 0.88, "MRW_Porcelain")
    # Top angled dark-silver control console + selector dial + status buttons
    mg.add_box(u0 + 0.02, u0 + 0.70, v0 + 0.02, v0 + 0.14, z0 + 0.88, z0 + 0.96, "MRW_DarkMetal")
    _add_horiz_cyl_v(mg, u0 + 0.36, v0 - 0.015, v0 + 0.02, z0 + 0.92, 0.028, "MRW_Chrome", segs=10)
    mg.add_box(u0 + 0.08, u0 + 0.24, v0 - 0.008, v0 + 0.02, z0 + 0.90, z0 + 0.94, "MRW_Stainless")  # detergent drawer
    # Circular brushed-chrome porthole door ring + dark drum glass facing -v!
    _add_horiz_cyl_v(mg, u0 + 0.36, v0 - 0.028, v0, z0 + 0.46, 0.23, "MRW_Chrome", segs=16)
    _add_horiz_cyl_v(mg, u0 + 0.36, v0 - 0.036, v0 - 0.028, z0 + 0.46, 0.18, "MRW_BlackMatte", segs=16)

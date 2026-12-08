"""Hovde Hall second pass: HOVD 200 reception (SE wing F02, room FRONT[3]) and the corridor wainscot (Rossen batch,
2026-12-07). Wing-local coordinates.

HOVD 200 follows the March 2026 photograph audit/hovde_hall/second_pass/sources/oep_aed_hovd_200_2026.jpg: full-height
dark-bronze glazed double door; a dark sign with a brass "200" panel and white "Office of the President" text hung
just inside the glass; a faceted reception counter (cherry panels framed by black strips, black top, white plates with
round seals on the posts, left end angled back); two cream armchairs and a dark side table along the right-hand wall
by the entry; light carpet with a darker band; cream walls with black-framed pictures and a wall display; a dropped
drywall soffit with an orange-wood trim and recessed downlights; a door on the left wall. interior_layout.md line 132
calls the counter curved with a glass screen; the photograph shows a faceted counter and no screen, so the photograph
is followed. ESTIMATES: the room (FRONT[3]), the entry position (u 10.6-12.4), the counter footprint, the link to the
President's suite (u 13.18 wall) and all sizes. The sign lettering is reduced to bars (illegible at model scale).

Wainscot: 1936 specification "interior wood trim, wainscoting" (earchives bot/27769, interior_layout.md line 117).
Height, panel rhythm and the oak/walnut colours are ESTIMATES; corridors and end bays only.
"""
import math
from build_hovde_hall_sp_lib import box, obox, Plane, lbox
from build_hovde_hall_sp_int import light, spans
from build_hovde_hall_sp_int2 import EB_U, casing

RECEP_OPEN = (10.6, 12.4, 2.70)   # glazed entry in the front corridor partition (u0, u1, h)
RECEP_LINK = (6.9, 8.1, 2.30)     # opening (v0, v1, h) in the end wall u 13.18 into the President's suite
RECEP_SIDE = (2.9, 1.0)           # door (v centre, width) in the left wall (u 6.10) to the next office
CTR = [(8.3, 6.5), (9.1, 5.7), (12.2, 5.7), (12.2, 6.4)]  # counter front line (customer side), left to right
SEG7 = {"2": "abged", "0": "abcdef"}


def reception(f, lt, z0, z1):
    box(f, 6.2, 13.08, 1.2, 8.58, z0, z0 + 0.006, "carpet_beige", "z")
    box(f, 6.2, 13.08, 2.0, 3.7, z0 + 0.006, z0 + 0.008, "carpet_tan", "z")
    entry(f, z0)
    sign200(f, z0)
    counter(f, z0)
    for vc in (2.78, 4.58):
        armchair(f, vc, z0)
    box(f, 12.45, 12.95, 3.42, 3.94, z0 + 0.50, z0 + 0.54, "wood_dark")
    for (lu, lv) in ((12.48, 3.45), (12.92, 3.45), (12.48, 3.91), (12.92, 3.91)):
        box(f, lu - 0.02, lu + 0.02, lv - 0.02, lv + 0.02, z0, z0 + 0.50, "wood_dark", "zZ")
    # dropped drywall soffit round the room with an orange-wood fascia and downlights; acoustic field in the middle
    zs = z0 + 2.95
    for (u0, u1, v0, v1, sk) in ((6.2, 13.08, 1.2, 1.9, "uUvZ"), (6.2, 13.08, 7.88, 8.58, "uUVZ"),
                                 (6.2, 6.9, 1.9, 7.88, "uvVZ"), (12.38, 13.08, 1.9, 7.88, "UvVZ")):
        box(f, u0, u1, v0, v1, zs, z1, "ceil_plaster", sk)
    for (u0, u1, v0, v1) in ((6.9, 12.38, 1.9, 1.93), (6.9, 12.38, 7.85, 7.88), (6.9, 6.93, 1.93, 7.85),
                             (12.35, 12.38, 1.93, 7.85)):
        box(f, u0, u1, v0, v1, zs - 0.05, zs + 0.06, "cherry", "Z")
    for k in range(5):
        light(lt, 7.3 + 1.2 * k, 1.55, zs, 0.06, 0.06)
        light(lt, 7.3 + 1.2 * k, 8.23, zs, 0.06, 0.06)
        light(lt, 12.73, 2.6 + 1.2 * k, zs, 0.06, 0.06)
        light(lt, 6.55, 2.6 + 1.2 * k, zs, 0.06, 0.06)
    for (u, v) in ((8.3, 3.5), (10.9, 3.5), (8.3, 6.3), (10.9, 6.3)):
        light(lt, u, v, z1, 0.3, 0.6)
    # black-framed pictures and a display on the right-hand wall, small frames on the left wall
    pr, plf = Plane("u", 13.08, -1), Plane("u", 6.2, 1)
    for (pl, a, zb, cw, ch, mat) in ((pr, 2.78, z0 + 1.30, 0.42, 0.62, "paint_cream"),
                                     (pr, 4.58, z0 + 1.30, 0.42, 0.62, "paint_slate"),
                                     (pr, 5.75, z0 + 1.55, 0.80, 0.48, "paint_slate"),
                                     (plf, 4.4, z0 + 1.35, 0.30, 0.42, "paint_umber"),
                                     (plf, 5.0, z0 + 1.35, 0.30, 0.42, "paint_ochre"),
                                     (plf, 5.6, z0 + 1.35, 0.30, 0.42, "paint_cream")):
        lbox(f, pl, a - cw / 2 - 0.035, a + cw / 2 + 0.035, 0.0, 0.025, zb - 0.035, zb + ch + 0.035, "sign_dark", "b")
        lbox(f, pl, a - cw / 2, a + cw / 2, 0.025, 0.028, zb, zb + ch, mat, "b")
    for pl in (pr, Plane("u", 13.28, 1)):  # casings of the link into the suite
        casing(f, pl, RECEP_LINK[0], RECEP_LINK[1], z0, z0 + RECEP_LINK[2], z0 + RECEP_LINK[2] + 0.08)


def entry(f, z0):
    """Dark-bronze frame and two glazed leaves in the corridor partition (faces v 1.0 / 1.2)."""
    pl = Plane("v", 1.0, -1)  # corridor face, d > 0 into the corridor
    a0, a1, h = RECEP_OPEN
    am = (a0 + a1) / 2
    for (b0, b1) in ((a0, a0 + 0.05), (a1 - 0.05, a1)):
        lbox(f, pl, b0, b1, -0.2, 0.0, z0, z0 + h, "bronze_dark", "")
    lbox(f, pl, a0, a1, -0.2, 0.0, z0 + h - 0.08, z0 + h, "bronze_dark", "")
    lbox(f, pl, a0, a1, -0.2, 0.0, z0 - 0.01, z0 + 0.008, "stainless", "")
    zb, zt = z0 + 0.012, z0 + h - 0.08
    for (b0, b1) in ((a0 + 0.05, am - 0.003), (am + 0.003, a1 - 0.05)):
        for (c0, c1) in ((b0, b0 + 0.05), (b1 - 0.05, b1)):
            lbox(f, pl, c0, c1, -0.12, -0.08, zb, zt, "bronze_dark", "")
        lbox(f, pl, b0 + 0.05, b1 - 0.05, -0.12, -0.08, zb, zb + 0.12, "bronze_dark", "")
        lbox(f, pl, b0 + 0.05, b1 - 0.05, -0.12, -0.08, zt - 0.08, zt, "bronze_dark", "")
        lbox(f, pl, b0 + 0.05, b1 - 0.05, -0.105, -0.095, zb + 0.12, zt - 0.08, "glass", "")
    for (c0, c1) in ((am - 0.13, am - 0.11), (am + 0.11, am + 0.13)):
        lbox(f, pl, c0, c1, -0.08, -0.02, z0 + 0.85, z0 + 1.55, "stainless", "b")


def digits(f, pl, a0, zb, txt, d, w=0.05, h=0.08, t=0.011, gap=0.022, mat="sign_dark"):
    """Seven-segment numerals on a wall plane (a increases left to right for a viewer facing the plane)."""
    for i, ch in enumerate(txt):
        x0 = a0 + i * (w + gap)
        x1, zm, ze = x0 + w, zb + h / 2, zb + h
        r = {"a": (x0, x1, ze - t, ze), "d": (x0, x1, zb, zb + t), "g": (x0, x1, zm - t / 2, zm + t / 2),
             "f": (x0, x0 + t, zm, ze), "e": (x0, x0 + t, zb, zm), "b": (x1 - t, x1, zm, ze), "c": (x1 - t, x1, zb, zm)}
        for sname in SEG7[ch]:
            b0, b1, c0, c1 = r[sname]
            f.face([pl.P(b0, d, c0), pl.P(b1, d, c0), pl.P(b1, d, c1), pl.P(b0, d, c1)], mat, pl.nd(1))


def sign200(f, z0):
    """'200 / Office of the President' sign hung from the soffit just inside the glazed entry."""
    sp = Plane("v", 1.9, -1)  # faces the entry
    am = (RECEP_OPEN[0] + RECEP_OPEN[1]) / 2
    zb = z0 + 2.15
    lbox(f, sp, am - 0.18, am + 0.18, 0.0, 0.02, zb, zb + 0.40, "sign_dark", "")
    lbox(f, sp, am - 0.15, am + 0.15, 0.02, 0.024, zb + 0.27, zb + 0.38, "brass", "b")
    digits(f, sp, am - 0.097, zb + 0.285, "200", 0.0245)
    lbox(f, sp, am - 0.05, am + 0.05, 0.02, 0.023, zb + 0.21, zb + 0.24, "brass", "b")
    x = am - 0.135
    for wbar in (0.07, 0.025, 0.03, 0.10):  # "Office of the President"
        lbox(f, sp, x, x + wbar, 0.02, 0.022, zb + 0.13, zb + 0.15, "sign_white", "b")
        x += wbar + 0.015
    for a in (am - 0.14, am + 0.14):
        box(f, a - 0.005, a + 0.005, 1.885, 1.895, zb + 0.40, z0 + 2.95, "stainless", "zZ")


def counter(f, z0):
    """Faceted reception counter: black plinth, cherry panels framed by black posts and a band, black top, white
    plates with round seals on the posts, a lower work desk and a monitor behind the long front."""
    segs = list(zip(CTR[:-1], CTR[1:]))
    for i, (p, q) in enumerate(segs):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        tu, tv = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        nu, nv = -tv, tu  # towards the staff side
        mu, mv = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2

        def ob(off, hw, za, zb, mat, hl=L / 2, s=0.0):
            obox(f, mu + nu * off + tu * s, mv + nv * off + tv * s, tu, tv, hl, hw, za, zb, mat)

        ob(0.18, 0.12, z0, z0 + 0.10, "counter_top")
        ob(0.15, 0.15, z0 + 0.10, z0 + 1.02, "cherry")
        ob(0.14, 0.18, z0 + 1.02, z0 + 1.07, "counter_top", L / 2 + 0.03)
        ob(-0.004, 0.005, z0 + 0.76, z0 + 0.81, "counter_top")
        npost = max(1, int(round(L / 1.0)))
        for k in range(npost + 1):
            if i > 0 and k == 0:  # the joint post belongs to the previous facet
                continue
            s = -L / 2 + k * L / npost
            ob(-0.004, 0.005, z0 + 0.10, z0 + 1.02, "counter_top", 0.035, s)
            if i == len(segs) - 1 and k == npost:
                continue
            ob(-0.012, 0.004, z0 + 0.85, z0 + 0.98, "sign_white", 0.065, s)
            cu, cv = mu + tu * s - nu * 0.018, mv + tv * s - nv * 0.018
            ring = [(cu + tu * 0.045 * math.cos(t), cv + tv * 0.045 * math.cos(t), z0 + 0.915 + 0.045 * math.sin(t))
                    for t in [2 * math.pi * j / 16 for j in range(16)]]
            f.face(ring, "sign_dark", (-nu, -nv, 0))
        if L > 2.5:  # work desk and monitor behind the long front
            ob(0.62, 0.30, z0, z0 + 0.72, "cherry", L / 2 - 0.15)
            ob(0.62, 0.30, z0 + 0.72, z0 + 0.75, "counter_top", L / 2 - 0.15)
            ob(0.62, 0.03, z0 + 0.75, z0 + 0.82, "sign_dark", 0.03, -0.4)
            ob(0.60, 0.015, z0 + 0.82, z0 + 1.14, "sign_dark", 0.26, -0.4)


def armchair(f, vc, z0):
    """Upholstered lounge armchair against the right-hand wall (u 13.08), facing -u."""
    box(f, 12.30, 13.0, vc - 0.37, vc + 0.37, z0 + 0.14, z0 + 0.40, "uph_cream")
    box(f, 12.30, 12.85, vc - 0.27, vc + 0.27, z0 + 0.40, z0 + 0.49, "uph_cream", "z")
    box(f, 12.85, 13.0, vc - 0.37, vc + 0.37, z0 + 0.40, z0 + 0.95, "uph_cream", "z")
    for (v0, v1) in ((vc - 0.37, vc - 0.27), (vc + 0.27, vc + 0.37)):
        box(f, 12.30, 12.85, v0, v1, z0 + 0.40, z0 + 0.66, "uph_cream", "z")
    for (lu, lv) in ((12.33, vc - 0.34), (12.97, vc - 0.34), (12.33, vc + 0.34), (12.97, vc + 0.34)):
        box(f, lu - 0.022, lu + 0.022, lv - 0.022, lv + 0.022, z0, z0 + 0.14, "wood_dark", "zZ")


def wainscot(f, z0, fdoors, fopens, rdoors, ropens):
    """Oak wainscot with walnut base and rail on the corridor faces and the end bays (ESTIMATE, 0.90 m)."""
    e0 = EB_U - 0.2

    def gaps(doors, opens):
        return ([(x - wd / 2 - 0.09, x + wd / 2 + 0.09) for (x, wd) in doors] +
                [(o[0] - 0.08, o[1] + 0.08) for o in opens])

    runs = [(Plane("v", 1.0, -1), e0 - 0.035, 13.08, gaps(fdoors, fopens)),
            (Plane("v", -1.9, 1), e0 - 0.035, 13.08, gaps(rdoors, ropens)),
            (Plane("v", 2.0, -1), -14.96, e0, []), (Plane("v", -2.9, 1), -14.96, e0, []),
            (Plane("u", e0, -1), 1.0, 2.0, []), (Plane("u", e0, -1), -2.9, -1.9, [])]
    for (pl, a0, a1, gp) in runs:
        for (b0, b1) in spans(a0, a1, gp):
            lbox(f, pl, b0, b1, 0.0, 0.015, z0 + 0.12, z0 + 0.85, "wood_mid", "b")
            lbox(f, pl, b0, b1, 0.0, 0.035, z0 + 0.85, z0 + 0.90, "wood_dark", "b")
            lbox(f, pl, b0, b1, 0.0, 0.025, z0, z0 + 0.12, "wood_dark", "b")
            n = max(1, int(round((b1 - b0) / 1.2)))
            for k in range(1, n):
                a = b0 + k * (b1 - b0) / n
                lbox(f, pl, a - 0.03, a + 0.03, 0.015, 0.022, z0 + 0.12, z0 + 0.85, "wood_dark", "bzZ")

"""Hovde Hall second pass: wing service core (Rossen batch, 2026-12-07). Wing-local coordinates (SE wing; the NW
wing reuses the code through Mirror).

Every position in this module is an ESTIMATE (no floor plan of Hovde Hall is public):
- G corridor end bays: BEP Ground Floor exit 2 ("doors at both the north and south ends of the main hallway";
  interior_layout.md line 114). The twin end doors are the exterior ED openings (ext_a). The bay widens the corridor
  to v -2.9..2.0 at u < -13.2, so the end doors (and the F01-F03 end windows above them) open into the corridor
  instead of meeting the corridor partitions.
- Elevator: BEP ("the building's elevator") and interior_layout.md line 115 put the single passenger elevator in the
  foyer inside the SE rear-pavilion accessible entrance (HOVD7 door). Modelled as a foyer (G) / elevator lobby (F01-F03)
  column at u -10.5..-8.5 open to the corridor, with the shaft east of it and the car doors on the foyer side.
- Restrooms: interior_layout.md line 115 (accessible restrooms on G and F01 at SE rear-wing bay 4). Modelled in
  rear-wing bay 4 (REAR[1], u 0.44..6.0) of both wings on every floor, men's and women's split by a partition. The
  bay keeps its two windows (Street View 2019, review r01 W4). Fixture counts and sizes are typical, not measured.
"""
import math
from build_hovde_hall_sp_lib import box, Plane, lbox, lathe
from build_hovde_hall_sp_ext_a import ED
from build_hovde_hall_sp_int import slab, pwall, spans

EB_U = -13.2                      # corridor partitions start here; end bay u -14.96..-13.4 (cross walls -13.4..-13.2)
SHAFT = (-8.3, -6.3, -5.4, -2.1)  # elevator shaft inside faces (u0, u1, v0, v1), SE wing only
EL_DOOR = (-4.25, -3.25, 2.15)    # car door (v0, v1, h) in the shaft's foyer-side wall (u -8.4)
FOYER = (-10.5, -8.5, 2.6)        # HOVD7 foyer / elevator lobby (u0, u1, opening height to the corridor)
RR_PART = 3.22                    # men's | women's partition in rear-wing bay 4
RR_DOORS = (1.5, 4.94)            # corridor doors (u centres), men's then women's
WIN = (1.48, 4.56)                # the two rear windows of bay 4 (ext_a BW)
RV = (-9.43, -2.1)                # bay 4 inside faces: rear wall, corridor partition


def rear_doors(li, nw):
    """Doors and openings of the rear corridor partition (v -2.0)."""
    doors = [(-12.2, 1.0), (RR_DOORS[0], 1.0), (RR_DOORS[1], 1.0), (7.3, 1.0)]
    opens = [(-3.40, 0.16, 2.45)]
    if not nw:
        doors.append((-4.9, 1.0))
        opens.append(FOYER)
    return doors, opens


def rear_slab(s, li, nw, top, th, fmat, cmat):
    """REAR[0] floor slab; the SE one leaves the elevator shaft open above G."""
    if nw or li == 0:
        slab(s, -15.26, -3.48, -10.60, -2.0, top, th, fmat, cmat)
        return
    u0, u1, v0, v1 = SHAFT
    slab(s, -15.26, u0, -10.60, -2.0, top, th, fmat, cmat)
    slab(s, u1, -3.48, -10.60, -2.0, top, th, fmat, cmat)
    slab(s, u0, u1, -10.60, v0, top, th, fmat, cmat)


def service_walls(w, d, li, nw, z0, z1):
    e0 = EB_U - 0.2
    box(w, -14.96, e0, 2.0, 2.2, z0, z1, "plaster", "uUzZ")   # end bay side walls
    box(w, -14.96, e0, -3.1, -2.9, z0, z1, "plaster", "uUzZ")
    box(w, e0, EB_U, 1.0, 2.2, z0, z1, "plaster", "zZ")       # cross walls, they cap the corridor partitions
    box(w, e0, EB_U, -3.1, -1.9, z0, z1, "plaster", "zZ")
    pwall(w, d, "u", RR_PART, RV[0], RV[1], z0, z1)
    if not nw:
        v0 = -10.30 if li == 0 else -5.6
        pwall(w, d, "u", -10.6, v0, -2.1, z0, z1)
        pwall(w, d, "u", -8.4, v0, -2.1, z0, z1, opens=[EL_DOOR])
        pwall(w, d, "u", -6.2, -5.6, -2.1, z0, z1)
        pwall(w, d, "v", -5.5, -8.5 if li == 0 else -10.7, -6.1, z0, z1)


def casing(f, pl, a0, a1, z0, zh, zt, w=0.08, t=0.02, mat="wood_dark"):
    for (b0, b1) in ((a0 - w, a0), (a1, a1 + w)):
        lbox(f, pl, b0, b1, 0.0, t, z0, zt, mat, "b")
    lbox(f, pl, a0, a1, 0.0, t, zh, zt, mat, "b")


def service_fittings(f, s, li, nw, z0):
    for (v0, v1) in ((1.2, 2.0), (-2.9, -2.0)):  # terrazzo continues into the end bay
        box(s, -14.96, EB_U - 0.2, v0, v1, z0, z0 + 0.004, "terrazzo", "z")
    if li == 0:
        pe = Plane("u", -14.96, 1)
        for (a0, a1) in ED:
            casing(f, pe, a0, a1, z0, 2.54, 2.62)
    room(f, z0, RR_PART - 0.1, 0.44, True, RR_DOORS[0], WIN[0])
    room(f, z0, RR_PART + 0.1, 6.0, False, RR_DOORS[1], WIN[1])
    if nw:
        return
    elevator(f, z0)
    box(s, FOYER[0], FOYER[1], -10.30 if li == 0 else -5.4, -2.1, z0, z0 + 0.004, "terrazzo", "z")
    if li == 0:  # HOVD7 accessible entrance door (ext_a u -10.22..-8.72, z 0.12-2.60): interior casing
        casing(f, Plane("v", -10.30, 1), -10.22, -8.72, z0, 2.60, 2.68)


def elevator(f, z0):
    """Car doors with stainless frame, a floor indicator and a call-button plate (ESTIMATE, typical sizes)."""
    pc = Plane("u", -8.5, -1)  # foyer face of the shaft wall; d > 0 into the foyer
    a0, a1, h = EL_DOOR
    am, zh = (a0 + a1) / 2, z0 + h
    for (b0, b1) in ((a0 - 0.07, a0), (a1, a1 + 0.07)):
        lbox(f, pc, b0, b1, 0.0, 0.025, z0, zh + 0.07, "stainless", "b")
    lbox(f, pc, a0, a1, 0.0, 0.025, zh, zh + 0.07, "stainless", "b")
    for (b0, b1) in ((a0, am - 0.004), (am + 0.004, a1)):
        lbox(f, pc, b0, b1, -0.13, -0.10, z0, zh, "stainless", "")
    lbox(f, pc, a0, a1, -0.2, 0.0, z0 - 0.02, z0 + 0.004, "stainless", "")
    lbox(f, pc, am - 0.22, am + 0.22, 0.0, 0.02, zh + 0.16, zh + 0.30, "sign_dark", "b")
    for (b0, b1) in ((am - 0.12, am - 0.06), (am + 0.06, am + 0.12)):
        lbox(f, pc, b0, b1, 0.02, 0.024, zh + 0.20, zh + 0.26, "sign_white", "b")
    c0 = a1 + 0.22
    lbox(f, pc, c0, c0 + 0.12, 0.0, 0.012, z0 + 0.95, z0 + 1.30, "stainless", "b")
    for zb in (z0 + 1.06, z0 + 1.16):
        lbox(f, pc, c0 + 0.04, c0 + 0.08, 0.012, 0.02, zb, zb + 0.04, "sign_white", "b")


def room(f, z0, wu, fu, men, du, wc):
    """One restroom between the partition face wu and the far wall face fu (v -9.43..-2.1). x = distance from the
    partition: stalls along the partition (depth 1.50), vanity and mirror on the far wall by the door, urinals on
    the far wall beyond the stalls (men's)."""
    sg = 1 if fu > wu else -1
    wd = abs(fu - wu)

    def X(x0, x1):
        return tuple(sorted((wu + sg * x0, wu + sg * x1)))

    lo, hi = min(wu, fu), max(wu, fu)
    box(f, lo, hi, RV[0], RV[1], z0, z0 + 0.006, "floor_tile", "z")
    zt = z0 + 1.5
    for (pl, a0, a1, gaps) in ((Plane("u", wu, sg), RV[0], RV[1], ()), (Plane("u", fu, -sg), RV[0], RV[1], ()),
                               (Plane("v", RV[0], 1), lo, hi, ((wc - 0.75, wc + 0.75),)),
                               (Plane("v", RV[1], -1), lo, hi, ((du - 0.58, du + 0.58),))):
        for (b0, b1) in spans(a0, a1, gaps):
            lbox(f, pl, b0, b1, 0.0, 0.012, z0, zt, "wall_tile", "b")
    n = 3 if men else 4
    vb = [-3.8 - 0.95 * k for k in range(n + 1)]
    for v in vb:  # dividers and front pilasters
        box(f, *X(0.012, 1.45), v - 0.0125, v + 0.0125, z0 + 0.30, z0 + 2.10, "partition")
        box(f, *X(1.45, 1.50), v - 0.05, v + 0.05, z0, z0 + 2.10, "partition")
    box(f, *X(1.46, 1.51), vb[-1] - 0.05, vb[0] + 0.05, z0 + 2.10, z0 + 2.14, "stainless")
    for k in range(n):
        va, vc = vb[k + 1], (vb[k] + vb[k + 1]) / 2
        box(f, *X(1.465, 1.49), va + 0.055, vb[k] - 0.055, z0 + 0.30, z0 + 2.05, "partition")
        box(f, *X(1.49, 1.505), vb[k] - 0.13, vb[k] - 0.07, z0 + 1.00, z0 + 1.06, "stainless")
        cu = wu + sg * 0.48
        lathe(f, cu, vc, [(0.11, z0), (0.12, z0 + 0.22), (0.18, z0 + 0.34), (0.20, z0 + 0.40)], 20, "porcelain",
              True, True, False, (1.30, 1.0))
        lathe(f, cu, vc, [(0.205, z0 + 0.40), (0.205, z0 + 0.43)], 20, "porcelain", True, True, False, (1.30, 1.0))
        box(f, *X(0.012, 0.22), vc - 0.22, vc + 0.22, z0 + 0.40, z0 + 0.80, "porcelain")
    # vanity, basins, faucets and mirror on the far wall next to the door
    box(f, *X(wd - 0.55, wd - 0.012), -3.75, -2.65, z0 + 0.80, z0 + 0.84, "counter_top")
    box(f, *X(wd - 0.55, wd - 0.53), -3.75, -2.65, z0 + 0.62, z0 + 0.80, "counter_top", "Z")
    for vbn in (-2.93, -3.47):
        lathe(f, wu + sg * (wd - 0.30), vbn, [(0.17, z0 + 0.841), (0.17, z0 + 0.848)], 20, "porcelain", True, True,
              False, (0.8, 1.0))
        box(f, *X(wd - 0.10, wd - 0.06), vbn - 0.015, vbn + 0.015, z0 + 0.84, z0 + 1.0, "stainless")
        box(f, *X(wd - 0.20, wd - 0.06), vbn - 0.012, vbn + 0.012, z0 + 0.97, z0 + 1.0, "stainless")
    lbox(f, Plane("u", fu, -sg), -3.75, -2.65, 0.012, 0.018, z0 + 1.0, z0 + 1.9, "mirror", "b")
    if men:
        for vu in (-7.2, -8.2):
            lathe(f, wu + sg * (wd - 0.13), vu, [(0.09, z0 + 0.42), (0.16, z0 + 0.52), (0.18, z0 + 0.72),
                                                  (0.16, z0 + 0.95)], 20, "porcelain", True, True, True, (0.9, 1.0))
            box(f, *X(wd - 0.05, wd - 0.012), vu - 0.015, vu + 0.015, z0 + 0.95, z0 + 1.25, "stainless")
        box(f, *X(wd - 0.50, wd - 0.012), -7.71, -7.69, z0 + 0.35, z0 + 1.60, "partition")
    sign(f, du, z0, men)


def sign(f, du, z0, men):
    """Restroom pictogram plate on the corridor face beside the door."""
    pc = Plane("v", -1.9, 1)
    a, zc = du + 0.78, z0 + 1.45
    P = pc.P
    lbox(f, pc, a - 0.10, a + 0.10, 0.0, 0.01, zc - 0.14, zc + 0.14, "sign_dark", "b")
    ang = [math.pi / 8 + k * math.pi / 4 for k in range(8)]
    f.face([P(a + 0.022 * math.cos(t), 0.012, zc + 0.085 + 0.022 * math.sin(t)) for t in ang], "sign_white", pc.nd(1))
    if men:
        body = [(a - 0.03, zc - 0.035), (a + 0.03, zc - 0.035), (a + 0.03, zc + 0.05), (a - 0.03, zc + 0.05)]
    else:
        body = [(a - 0.045, zc - 0.035), (a + 0.045, zc - 0.035), (a + 0.022, zc + 0.05), (a - 0.022, zc + 0.05)]
    f.face([P(x, 0.012, z) for (x, z) in body], "sign_white", pc.nd(1))
    for x in (a - 0.02, a + 0.008):
        f.face([P(x, 0.012, zc - 0.11), P(x + 0.012, 0.012, zc - 0.11), P(x + 0.012, 0.012, zc - 0.035),
                P(x, 0.012, zc - 0.035)], "sign_white", pc.nd(1))

# ======================================================================== r04 overrides: portal, ramps, crest
# Appended by assemble_r03.py --rev r04 after ext.py / ext_r04.py. Sizes are estimates read from the 2025
# close-ups (M21 gallery_12, M23 msktd_06, M26 msktd_v12, M20 portal carving) scaled on the dark-bronze door
# frame taken as 2.0 m wide; see change_log.md r04 for the source of each value.


def carved_mat(name, color, dark, scale=9.0, strength=0.8):
    """Carved limestone (rosette band, spring blocks, crest): noise-driven bump plus a darker relief tint."""
    m, nt, b = principled(name, color, rough=0.9, spec=0.15)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[0].color = (*dark, 1)
    cr.color_ramp.elements[1].position = 0.65
    cr.color_ramp.elements[1].color = (*color, 1)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = 0.02
    nt.links.new(tc.outputs["UV"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = (*color, 1)
    return m


def _wp(C, t, out, x, d, z):
    q = C + t * x + out * d
    return Vector((q.x, q.y, z))


def ring(mb, mat, C, t, out, zc, r0, r1, a0, a1, d0, d1, n=8, inner=True, outer=True, caps=True):
    """Solid annular segment on a wall face: radii r0..r1 about (C, zc), angles a0..a1 in degrees (0 = +t,
    90 = up), depth d0..d1 along out. Outward normals; the back face (d0) is left open."""
    def P(r, a, d):
        return _wp(C, t, out, r * math.cos(math.radians(a)), d, zc + r * math.sin(math.radians(a)))
    ang = [a0 + (a1 - a0) * k / n for k in range(n + 1)]
    for k in range(n):
        a, b = ang[k], ang[k + 1]
        mb.poly(mat, [P(r0, a, d1), P(r1, a, d1), P(r1, b, d1), P(r0, b, d1)])
        if outer:
            mb.poly(mat, [P(r1, a, d1), P(r1, a, d0), P(r1, b, d0), P(r1, b, d1)])
        if inner and r0 > 1e-6:
            mb.poly(mat, [P(r0, b, d1), P(r0, b, d0), P(r0, a, d0), P(r0, a, d1)])
    if caps:
        mb.poly(mat, [P(r0, a0, d1), P(r0, a0, d0), P(r1, a0, d0), P(r1, a0, d1)])
        mb.poly(mat, [P(r1, a1, d1), P(r1, a1, d0), P(r0, a1, d0), P(r0, a1, d1)])


def disc_seg(mb, mat, C, t, out, zc, r, a0, a1, d0, d1, n=12, back=False):
    """Solid circular sector (half-disc, full disc) on a wall face, outward normals; back face optional."""
    full = a1 - a0 >= 359.99
    m = n if full else n + 1
    pts = [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
           for k in range(m)]
    if not full:
        pts = [(0.0, 0.0)] + pts
    F = [_wp(C, t, out, x, d1, zc + z) for x, z in pts]
    Bk = [_wp(C, t, out, x, d0, zc + z) for x, z in pts]
    mb.poly(mat, F)
    for i in range(len(F)):
        j = (i + 1) % len(F)
        mb.poly(mat, [F[i], Bk[i], Bk[j], F[j]])
    if back:
        mb.poly(mat, Bk[::-1])


def octa_e(mb, mat, C, t, out, zc, hw, hh, ch, d0, d1):
    """Elongated (chamfered-rectangle) octagon on a wall face, half-width hw, half-height hh, chamfer ch."""
    pts = [(hw, -hh + ch), (hw, hh - ch), (hw - ch, hh), (-hw + ch, hh), (-hw, hh - ch), (-hw, -hh + ch),
           (-hw + ch, -hh), (hw - ch, -hh)]
    mb.poly(mat, [_wp(C, t, out, x, d1, zc + z) for x, z in pts])
    for i in range(8):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % 8]
        mb.poly(mat, [_wp(C, t, out, x0, d1, zc + z0), _wp(C, t, out, x0, d0, zc + z0),
                      _wp(C, t, out, x1, d0, zc + z1), _wp(C, t, out, x1, d1, zc + z1)])


def bar(mb, mat, p0, p1, w, h):
    """Rectangular bar from p0 to p1 (3D points), width w across in plan, height h (sloped rails)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    n = Vector((-d.y, d.x, 0.0))
    n = (n.normalized() if n.length > 1e-9 else Vector((1.0, 0.0, 0.0))) * (w / 2)
    z = Vector((0.0, 0.0, h / 2))
    c0 = [p0 - n - z, p0 + n - z, p0 + n + z, p0 - n + z]
    c1 = [p1 - n - z, p1 + n - z, p1 + n + z, p1 - n + z]
    for i in range(4):
        j = (i + 1) % 4
        mb.poly(mat, [c0[i], c0[j], c1[j], c1[i]])
    mb.poly(mat, c0[::-1])
    mb.poly(mat, c1)


def slab4(mb, mat, q, zt, zb=0.0):
    """Prism over a plan polygon q with per-vertex top heights zt and a flat bottom zb (ramps, curbs, landing);
    the bottom face is left open (it sits on the ground)."""
    q = [Vector((p[0], p[1])) for p in q]
    zt = list(zt)
    n = len(q)
    if sum(q[i].x * q[(i + 1) % n].y - q[(i + 1) % n].x * q[i].y for i in range(n)) < 0:
        q, zt = q[::-1], zt[::-1]
    top = [Vector((p.x, p.y, z)) for p, z in zip(q, zt)]
    mb.poly(mat, top)
    for i in range(n):
        j = (i + 1) % n
        mb.poly(mat, [Vector((q[i].x, q[i].y, zb)), Vector((q[j].x, q[j].y, zb)), top[j], top[i]])


def old_portal(mb, C, t, out):
    """1932 entrance, r04 rebuild (M20, M21, M23, M26; research ANSWER 10): smooth inner order (soffit, reveal
    piers) with the lettered lintel across it at the spring line, continuous carved rosette band, smooth outer
    order with carved blocks at 45/135 degrees and a carved keystone, carved acanthus impost panels; recessed
    dark-bronze door frame (2.10 m) with paired glazed doors, a single-pane transom, a dark head band and a gridded
    fanlight (10 columns x 5 tiers) with a dark central ornament. Estimates scaled on the frontal M21 close-up.
    r04 (research REQ 12d/f): outer radius 2.15, smooth circular extrados - the 45/135 blocks end flush on the
    arc and only the apex keystone projects (0.07 m)."""
    C = Vector((C.x, C.y))
    # r05 (review_r04 E3): fanlight radius widened to the 2.10 m door frame (M21 gallery_10/12: the fanlight spans
    # the full door-frame width), inner order unchanged
    R0, R1, R2, R3 = 1.02, 1.33, 1.56, 2.25  # fanlight / inner order / rosette band / outer order radii
    # r06 (review_r05 E4, research schedule 5): outer ring widened to R3 2.25 (M21 measurement 2.25-2.35 at eave
    # scale), slim smooth outer order with fillet mouldings, three flush carved blocks at 45/90/135 degrees (the
    # projecting keystone is gone), a continuous band of discrete rosettes and carved imposts with moulded caps
    zs, zi, dp = 5.15, 4.64, -0.45           # spring line, impost (lintel bottom), door plane behind the wall face
    fi, fb, fo = 0.30, 0.47, 0.55              # fronts of the inner order, rosette band and outer order
    S = "stone_portal"

    def bx(mat, x0, x1, d0, d1, z0, z1):
        mb.box(mat, C + t * x0 + out * d0, t, out, x1 - x0, d1 - d0, z0, z1)

    def rosette(x, z, d):
        """Eight-petal carved rosette (about 0.20 m) on a face at depth d."""
        disc_seg(mb, "stone_carved", C + t * x, t, out, z, 0.085, 0, 360, d, d + 0.025, n=12)
        for k in range(8):
            a = math.radians(22.5 + 45 * k)
            disc_seg(mb, "stone_carved", C + t * (x + 0.06 * math.cos(a)), t, out, z + 0.06 * math.sin(a), 0.032,
                     0, 360, d + 0.025, d + 0.045, n=8)
        disc_seg(mb, "stone_portal", C + t * x, t, out, z, 0.03, 0, 360, d + 0.025, d + 0.06, n=8)

    rm_b = (R1 + R2) / 2
    for sg in (-1, 1):
        def sx(a, b):
            return (a, b) if sg > 0 else (-b, -a)
        bx(S, *sx(1.05, R1), dp, fi, 0.35, zi)                    # inner reveal pier (continues the soffit)
        bx(S, *sx(1.05, R1), dp, fi + 0.04, 0.0, 0.35)            # its plinth
        bx(S, *sx(R1, R3), -0.05, fo, 0.35, zi)                   # outer pier (band zone + outer order)
        bx(S, *sx(R1, R3), -0.05, fo + 0.04, 0.0, 0.35)           # plinth
        bx(S, *sx(R1, R3), -0.05, fo + 0.02, 0.35, 0.42)          # plinth moulding
        bx("stone_carved", *sx(R1, R2 - 0.006), -0.05, fb - 0.02, zi, zs)  # rosette band continues down the jamb
        rosette(sg * rm_b, zi + 0.26, fb - 0.02)
        bx("stone_carved", *sx(R2 + 0.006, R3), -0.05, fo + 0.03, zi + 0.08, zs - 0.12)  # carved acanthus impost
        bx(S, *sx(R2 - 0.02, R3 + 0.05), -0.05, fo + 0.07, zs - 0.12, zs)               # moulded impost cap
        bx(S, *sx(R2, R3 + 0.02), -0.05, fo + 0.05, zi, zi + 0.08)                      # impost necking
        for k in range(3):  # stylised acanthus leaves on the impost face
            xc = sg * (R2 + (R3 - R2) * (k + 0.5) / 3)
            relief(mb, "stone_carved", C + t * xc, t, out, zi + 0.12,
                   [(0.07, 0.0), (0.05, 0.22), (0.0, 0.30), (-0.05, 0.22), (-0.07, 0.0)], fo + 0.03, fo + 0.06)
    bx(S, -R1, R1, dp, fi, zi, zs)                      # lettered lintel across the inner order (M20, M21)
    P = C + out * (fi + 0.006)
    hdg = math.atan2(t.y, t.x)
    TEXTS.append(("Entrance_Name_0", "MECHANICAL", 0.18, (P.x, P.y, 4.97), hdg, "letter"))
    TEXTS.append(("Entrance_Name_1", "ENGINEERING", 0.18, (P.x, P.y, 4.78), hdg, "letter"))
    ring(mb, S, C, t, out, zs, R0, R1, 0, 180, dp, fi, n=16, caps=False)                     # soffit + inner order
    ring(mb, "stone_carved", C, t, out, zs, R1, R2, 0, 180, dp, fb - 0.02, n=24, caps=False)  # band ground
    for k in range(20):  # continuous rosette band (about 0.23 m pitch)
        a = math.radians(180.0 * (k + 0.5) / 20)
        rosette(rm_b * math.cos(a), zs + rm_b * math.sin(a), fb - 0.02)
    ring(mb, S, C, t, out, zs, R2, R3, 0, 180, -0.05, fo, n=32, caps=False)                 # smooth outer order
    ring(mb, S, C, t, out, zs, R2, R2 + 0.06, 0, 180, fo, fo + 0.025, n=32, caps=False)     # inner fillet
    ring(mb, S, C, t, out, zs, R3 - 0.08, R3, 0, 180, fo, fo + 0.035, n=32, caps=False)     # outer moulding
    rm = (R2 + R3) / 2
    for ang in (45, 90, 135):  # flush carved blocks with a boss and leaf relief (M20, M21, schedule 5)
        ring(mb, "stone_carved", C, t, out, zs, R2 + 0.06, R3 - 0.08, ang - 8, ang + 8, fo, fo + 0.035, n=2)
        cb = C + t * (rm * math.cos(math.radians(ang)))
        zb = zs + rm * math.sin(math.radians(ang))
        disc_seg(mb, "stone_carved", cb, t, out, zb, 0.11, 0, 360, fo + 0.035, fo + 0.07, n=12)
        disc_seg(mb, "stone_portal", cb, t, out, zb, 0.05, 0, 360, fo + 0.07, fo + 0.095, n=10)
    # recessed door assembly in the door plane
    D = C + out * dp
    bx(S, -1.05, 1.05, dp, 0.0, 0.0, 0.12)               # threshold
    bx("frame", -1.05, 1.05, dp, dp + 0.10, 4.25, zi)    # dark-bronze head band
    bx("frame", -1.05, -0.97, dp, dp + 0.10, 0.12, 4.25)  # frame stiles (frame 2.10 m wide, M21)
    bx("frame", 0.97, 1.05, dp, dp + 0.10, 0.12, 4.25)
    bx("frame", -0.97, 0.97, dp, dp + 0.10, 2.55, 2.84)  # transom bar
    bx("frame", -0.04, 0.04, dp, dp + 0.08, 0.12, 2.55)  # meeting stiles
    for (u0, u1) in ((-0.97, -0.04), (0.04, 0.97)):
        window(mb, D, t, out, u0, u1, 0.12, 2.55, 0, None, inset=0.0, glass="door_glass")
    window(mb, D, t, out, -0.97, 0.97, 2.84, 4.25, 0, None, inset=0.0, glass="door_glass")
    # fanlight: glass half-disc, arched frame, 10 x 5 muntin grid, dark central ornament
    disc_seg(mb, "glass", C, t, out, zs, R0, 0, 180, dp - 0.04, dp, n=16)
    ring(mb, "frame", C, t, out, zs, R0 - 0.06, R0, 0, 180, dp, dp + 0.05, n=16, caps=False)
    bx("frame", -R0, R0, dp, dp + 0.05, zs, zs + 0.06)
    for k in range(1, 10):
        x = -R0 + 2 * R0 * k / 10
        h = math.sqrt(max(0.0, (R0 - 0.03) ** 2 - x * x))
        if h > 0.1:
            bx("frame", x - 0.015, x + 0.015, dp, dp + 0.03, zs + 0.06, zs + h)
    for j in range(1, 5):
        z = zs + R0 * j / 5
        w = math.sqrt(max(0.0, (R0 - 0.03) ** 2 - (z - zs) ** 2))
        bx("frame", -w, w, dp, dp + 0.03, z - 0.015, z + 0.015)
    disc_seg(mb, "frame", C, t, out, zs + 0.06, 0.2, 0, 180, dp, dp + 0.06, n=10)



def portal_ramps(mb, C, t, out):
    """Concrete landing and the two accessible ramps in front of the 1932 portal (M21 gallery_12 close-up, M16
    2022 aerial): a short NE ramp along the wall and a wider SW ramp turning out to the walk, curbs and two-rail
    steel guards. Plan sizes are estimates read from the aerial; ground is flat in the library, so the rise
    (landing 0.12 m) is nominal."""
    C = Vector((C.x, C.y))
    zl, z0 = 0.12, 0.02
    M = "concrete_ext"

    def P(s, o):
        q = C + t * s + out * o
        return (q.x, q.y)

    def rail_line(p0, p1, za, zb):
        a, b = Vector(P(*p0)), Vector(P(*p1))
        k = max(1, int(round((b - a).length / 1.55)))
        for i in range(k + 1):
            q = a.lerp(b, i / k)
            zq = za + (zb - za) * i / k
            mb.box("steel", Vector((q.x - 0.025, q.y - 0.025)), Vector((1.0, 0.0)), Vector((0.0, 1.0)), 0.05, 0.05,
                   zq, zq + 0.97)
        for hgt in (0.70, 0.95):
            bar(mb, "steel", (a.x, a.y, za + hgt), (b.x, b.y, zb + hgt), 0.045, 0.045)

    slab4(mb, M, [P(-2.6, 0.0), P(2.7, 0.0), P(3.83, 2.2), P(-2.6, 2.2)], [zl] * 4)  # landing
    # NE ramp along the wall
    slab4(mb, M, [P(-2.6, 0.6), P(-2.6, 2.4), P(-11.6, 2.4), P(-11.6, 0.6)], [zl, zl, z0, z0])
    slab4(mb, M, [P(-2.6, 2.4), P(-2.6, 2.55), P(-11.6, 2.55), P(-11.6, 2.4)], [zl + 0.15, zl + 0.15, z0 + 0.15,
                                                                                 z0 + 0.15])
    rail_line((-2.6, 2.475), (-11.6, 2.475), zl + 0.15, z0 + 0.15)
    rail_line((-2.6, 0.66), (-11.6, 0.66), zl, z0)
    # SW ramp turning out to the walk; its SW curb continues the landing edge
    slab4(mb, M, [P(0.9, 2.2), P(3.83, 2.2), P(6.4, 7.2), P(3.2, 7.2)], [zl, zl, z0, z0])
    dx, do = 0.1334, -0.0686  # 0.15 m normal offset of the curb line (2.7, 0) -> (6.4, 7.2) toward +s
    slab4(mb, M, [P(2.7, 0.0), P(2.7 + dx, 0.0), P(3.83 + dx, 2.2 + do), P(3.83, 2.2)], [zl + 0.15] * 4)
    slab4(mb, M, [P(3.83, 2.2), P(3.83 + dx, 2.2 + do), P(6.4 + dx, 7.2 + do), P(6.4, 7.2)],
          [zl + 0.15, zl + 0.15, z0 + 0.15, z0 + 0.15])
    rail_line((2.77, 0.1), (3.9, 2.2), zl + 0.15, zl + 0.15)
    rail_line((3.9, 2.2), (6.47, 7.15), zl + 0.15, z0 + 0.15)
    rail_line((0.96, 2.3), (3.26, 7.15), zl, z0)


def relief(mb, mat, C, t, out, zc, pts, d0, d1):
    """Flat relief plate: polygon pts (x, z) about (C, zc), CCW seen from outside, extruded d0..d1 along out."""
    F = [_wp(C, t, out, x, d1, zc + z) for x, z in pts]
    Bk = [_wp(C, t, out, x, d0, zc + z) for x, z in pts]
    mb.poly(mat, F)
    for i in range(len(F)):
        j = (i + 1) % len(F)
        mb.poly(mat, [F[i], Bk[i], Bk[j], F[j]])


def crest_1932(mb, C, t, out, zc=9.25):
    """Carved limestone crest centred over the portal between the second- and third-floor windows (M20, M21,
    M23; research ANSWER 10): elongated octagon in a patterned-brick border, moulded frame, carved field with a
    central medallion and ribbon scrolls. Sizes and height are estimates scaled on the M21 door frame.
    r06 (review_r05 E3): back to a horizontally elongated chamfered octagon, stone frame 1.60 x 0.90 m, brick
    border 1.84 x 1.14 m whose top (9.82) is flush with the narrow F2 heads beside it."""
    C = Vector((C.x, C.y))
    octa_e(mb, "brick_pat", C, t, out, zc, 0.92, 0.57, 0.28, 0.0, 0.02)
    octa_e(mb, "stone_portal", C, t, out, zc, 0.80, 0.45, 0.22, 0.0, 0.08)      # outer frame
    octa_e(mb, "stone_portal", C, t, out, zc, 0.73, 0.38, 0.19, 0.08, 0.11)     # moulding step
    octa_e(mb, "stone_carved", C, t, out, zc, 0.69, 0.34, 0.17, 0.11, 0.125)    # fillet
    octa_e(mb, "stone_portal", C, t, out, zc, 0.64, 0.29, 0.15, 0.125, 0.13)    # smooth field

    def ell(rx, rz, n=20):
        return [(rx * math.cos(2 * math.pi * k / n), rz * math.sin(2 * math.pi * k / n)) for k in range(n)]

    # central medallion: moulded elliptical ring, raised disc and a small shield on it
    relief(mb, "stone_carved", C, t, out, zc, ell(0.25, 0.22), 0.13, 0.17)
    relief(mb, "stone_portal", C, t, out, zc, ell(0.20, 0.175), 0.17, 0.185)
    shield = [(0.09, 0.11), (-0.09, 0.11), (-0.09, -0.01), (-0.06, -0.08), (0.0, -0.12), (0.06, -0.08),
              (0.09, -0.01)]
    relief(mb, "stone_carved", C, t, out, zc, shield, 0.185, 0.21)
    for sg in (-1, 1):  # ribbon scrolls either side of the medallion, curled ends
        rib = [(0.25, -0.05), (0.50, -0.02), (0.50, 0.05), (0.25, 0.03)]
        relief(mb, "stone_carved", C, t, out, zc, [(sg * x, z) for x, z in (rib if sg > 0 else rib[::-1])],
               0.13, 0.16)
        disc_seg(mb, "stone_carved", C + t * (sg * 0.53), t, out, zc + 0.01, 0.055, 0, 360, 0.13, 0.17, n=10)
        disc_seg(mb, "stone_carved", C + t * (sg * 0.36), t, out, zc - 0.10, 0.035, 0, 360, 0.13, 0.16, n=8)


def hip_roof(mb, poly, z_eave, ridge_d, z_ridge, roof_mat, top_mat=None, over=0.45, well=None, fascia="metal_dark",
             well_mat="precast_buff"):
    """Hipped / truncated-hip / hipped-ring roof on a convex quad (r5 body).
    ridge_d: per-edge inset of the crest polyline; well=(per-edge inset, z_inner_eave, z_floor) for a light well.
    r04: the light-well walls are buff precast with a row of dark windows per edge (M19 2015 NW aerial)."""
    poly = ccw([Vector(p) for p in poly])
    n = len(poly)
    ridge_d = per_edge(poly, ridge_d)
    outer = inset_poly(poly, [-over] * n)
    crest = inset_poly(poly, ridge_d)
    pos = [x for x in ridge_d if x > 0.3]
    ze = z_eave - over * (z_ridge - z_eave) / max(0.5, min(pos))
    ring_between(mb, roof_mat, outer, ze, crest, z_ridge)
    eave_fascia(mb, outer, ze, over=over, mat=fascia)
    if well is None:
        if top_mat:
            flat(mb, top_mat, crest, z_ridge)
        return crest
    wd, zi, zf = well
    inner = inset_poly(poly, per_edge(poly, wd))
    ring_between(mb, roof_mat, crest, z_ridge, inner, zi)
    for i in range(n):
        a, b = inner[i], inner[(i + 1) % n]
        mb.poly(well_mat, [Vector((b.x, b.y, zf)), Vector((a.x, a.y, zf)), Vector((a.x, a.y, zi)),
                           Vector((b.x, b.y, zi))])
        L = (b - a).length
        if L > 2.0 and zi - zf > 3.0:
            tt = (b - a) / L
            nin = Vector((-tt.y, tt.x))
            k = max(1, int(L / 3.4))
            for j in range(k):
                uc = L * (j + 0.5) / k
                mb.box("glass_dark", a + tt * (uc - 0.65), tt, nin, 1.3, 0.03, zf + 0.6, min(zf + 2.8, zi - 0.3))
    flat(mb, top_mat or "memb_white", inner, zf)
    return crest

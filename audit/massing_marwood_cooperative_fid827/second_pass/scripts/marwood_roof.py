"""Exact valley-notched hip-and-cross-gable roof, Tudor gable peaks, flat north roof, and corbeled chimney."""
import math
from marwood_core import to_world
from marwood_windows import add_scrolled_corbel


def _add_roof_slab_poly(mg, pts_uvz, thickness=0.16, top_mat="MRW_RoofShingle", bot_mat="MRW_CeilingWhite", edge_mat="MRW_TudorTimber"):
    """Extrude a planar roof polygon strictly downward by `thickness` in Z with outward CCW winding!
    pts_uvz: list of (u, v, z) ordered CCW when viewed from +Z (above).
    """
    n = len(pts_uvz)
    if n < 3:
        return
    # Top face (+Z normal)
    top_w = [to_world(u, v, z) for (u, v, z) in pts_uvz]
    bot_w = [to_world(u, v, z - thickness) for (u, v, z) in pts_uvz]
    # Emit top face as fan/polygon (convex or monotone)
    if n == 3:
        mg.add_tri_w(top_w[0], top_w[1], top_w[2], top_mat)
        mg.add_tri_w(bot_w[0], bot_w[2], bot_w[1], bot_mat)
    elif n == 4:
        mg.add_quad_w(top_w[0], top_w[1], top_w[2], top_w[3], top_mat)
        mg.add_quad_w(bot_w[0], bot_w[3], bot_w[2], bot_w[1], bot_mat)
    else:
        # Use bmesh polygon directly for arbitrary simple CCW polygon
        slot_t = mg._slot(top_mat)
        vs_t = [mg.bm.verts.new(p) for p in top_w]
        try:
            f = mg.bm.faces.new(vs_t)
            f.material_index = slot_t
        except ValueError:
            pass
        slot_b = mg._slot(bot_mat)
        vs_b = [mg.bm.verts.new(p) for p in reversed(bot_w)]
        try:
            f = mg.bm.faces.new(vs_b)
            f.material_index = slot_b
        except ValueError:
            pass
    # Perimeter fascia edges
    for i in range(n):
        j = (i + 1) % n
        mg.add_quad_w(bot_w[i], bot_w[j], top_w[j], top_w[i], edge_mat)


def add_roof_and_gables(mg):
    """Build the complete watertight hipped + 3 cross-gable roof, Tudor half-timbered peaks, flat north roof, and chimney."""
    # Main hipped roof parameters:
    # Footprint covered by eaves: u in [0.65, 11.75], v in [0.00, 21.05]
    # Ridge runs along u_r = 6.20 at Z_r = 7.90, from v_rs = 5.55 (SSW hip apex) to v_rn = 17.65 (NNE hip apex)
    u_w, u_e, u_r = 0.65, 11.75, 6.20
    v_s, v_n = 0.00, 21.05
    v_rs, v_rn = 5.55, 17.65
    z_e, z_r = 4.00, 7.90
    t = 0.16

    # Helper: Z height on main west/east slopes
    def z_west(u):
        return z_e + (z_r - z_e) * (u - u_w) / (u_r - u_w)

    def z_east(u):
        return z_e + (z_r - z_e) * (u_e - u) / (u_e - u_r)

    # 1. FRONT PROJECTING STEEP CROSS-GABLE (v in [11.15, 17.85], apex v_fg=14.50, Z_fg=7.55, overhang u_fg=-0.42)
    v_fg0, v_fg1, v_fg = 11.15, 17.85, 14.50
    z_fg = 7.55
    u_fg_out = -0.42
    # Exact u where main west slope reaches z_fg:
    u_fg_val = u_w + (u_r - u_w) * (z_fg - z_e) / (z_r - z_e)  # ~5.702 m!

    # South slope of front gable (CCW from above)
    _add_roof_slab_poly(mg, [
        (u_fg_out, v_fg0, z_e),
        (u_w, v_fg0, z_e),
        (u_fg_val, v_fg, z_fg),
        (u_fg_out, v_fg, z_fg),
    ], thickness=t)
    # North slope of front gable (CCW from above)
    _add_roof_slab_poly(mg, [
        (u_fg_out, v_fg, z_fg),
        (u_fg_val, v_fg, z_fg),
        (u_w, v_fg1, z_e),
        (u_fg_out, v_fg1, z_e),
    ], thickness=t)

    # 2. MAIN WEST ROOF SLOPE (notched cleanly around front gable valley so 0 SAT & open 2F vault!)
    # Split into 2 clean convex/quad panels + 1 upper ridge bridge above valley apex:
    # Lower-south west slope (v = 0.00..11.15, hipped at south end v = 0.00 -> ridge v_rs = 5.55)
    _add_roof_slab_poly(mg, [
        (u_w, v_s, z_e),
        (u_r, v_rs, z_r),
        (u_r, v_fg, z_r),
        (u_fg_val, v_fg, z_fg),
        (u_w, v_fg0, z_e),
    ], thickness=t)
    # Upper-north west slope (v = 14.50..21.05, hipped at north end v_rn = 17.65 -> v_n = 21.05)
    _add_roof_slab_poly(mg, [
        (u_w, v_fg1, z_e),
        (u_fg_val, v_fg, z_fg),
        (u_r, v_fg, z_r),
        (u_r, v_rn, z_r),
        (u_w, v_n, z_e),
    ], thickness=t)

    # 3. MAIN SOUTH HIP SLOPE (v = 0.00 -> v_rs = 5.55, u = u_w..u_e)
    _add_roof_slab_poly(mg, [
        (u_w, v_s, z_e),
        (u_e, v_s, z_e),
        (u_r, v_rs, z_r),
    ], thickness=t)

    # 4. MAIN NORTH HIP SLOPE (sloping down cleanly behind North flat-roof parapet!)
    _add_roof_slab_poly(mg, [
        (u_e, v_n, z_e),
        (u_w, v_n, z_e),
        (u_r, v_rn, z_r),
    ], thickness=t)

    # 5. REAR NE PROJECTING CROSS-GABLE (v in [14.40, 21.00], apex v_ne=17.70, Z_ne=7.15, out to u_ne=15.30)
    v_ne0, v_ne1, v_ne = 14.40, 21.00, 17.70
    z_ne = 7.15
    u_ne_out = 15.30
    u_ne_val = u_e - (u_e - u_r) * (z_ne - z_e) / (z_r - z_e)  # ~7.267 m!
    # South slope of NE rear gable
    _add_roof_slab_poly(mg, [
        (u_e, v_ne0, z_e),
        (u_ne_out, v_ne0, z_e),
        (u_ne_out, v_ne, z_ne),
        (u_ne_val, v_ne, z_ne),
    ], thickness=t)
    # North slope of NE rear gable
    _add_roof_slab_poly(mg, [
        (u_ne_val, v_ne, z_ne),
        (u_ne_out, v_ne, z_ne),
        (u_ne_out, v_ne1, z_e),
        (u_e, v_ne1, z_e),
    ], thickness=t)

    # 6. REAR SE PROJECTING CROSS-GABLE (v in [1.55, 7.35], apex v_se=4.45, Z_se=6.55, out to u_se=14.78)
    v_se0, v_se1, v_se = 1.55, 7.35, 4.45
    z_se = 6.55
    u_se_out = 14.78
    u_se_val = u_e - (u_e - u_r) * (z_se - z_e) / (z_r - z_e)  # ~8.121 m!
    # South slope of SE rear gable
    _add_roof_slab_poly(mg, [
        (u_e, v_se0, z_e),
        (u_se_out, v_se0, z_e),
        (u_se_out, v_se, z_se),
        (u_se_val, v_se, z_se),
    ], thickness=t)
    # North slope of SE rear gable
    _add_roof_slab_poly(mg, [
        (u_se_val, v_se, z_se),
        (u_se_out, v_se, z_se),
        (u_se_out, v_se1, z_e),
        (u_e, v_se1, z_e),
    ], thickness=t)

    # 7. MAIN EAST ROOF SLOPE (notched cleanly around BOTH NE & SE rear cross-gables -> 0 SAT!)
    # South corner triangle between south hip and SE gable
    _add_roof_slab_poly(mg, [
        (u_r, v_rs, z_r),
        (u_e, v_s, z_e),
        (u_e, v_se0, z_e),
        (u_se_val, v_se, z_se),
    ], thickness=t)
    # Center main east slope between SE gable and NE gable
    _add_roof_slab_poly(mg, [
        (u_r, v_rs, z_r),
        (u_se_val, v_se, z_se),
        (u_e, v_se1, z_e),
        (u_e, v_ne0, z_e),
        (u_ne_val, v_ne, z_ne),
        (u_r, v_rn, z_r),
    ], thickness=t)
    # North sliver between NE gable and north hip (if v_ne1 < v_n)
    _add_roof_slab_poly(mg, [
        (u_r, v_rn, z_r),
        (u_ne_val, v_ne, z_ne),
        (u_e, v_ne1, z_e),
        (u_e, v_n, z_e),
    ], thickness=t)

    # Ridge caps along main ridge & 3 cross-gable ridges (proud by 3cm above shingles!)
    mg.add_box(u_r - 0.08, u_r + 0.08, v_rs, v_rn, z_r, z_r + 0.06, "MRW_RoofShingle")
    mg.add_box(u_fg_out, u_fg_val, v_fg - 0.07, v_fg + 0.07, z_fg, z_fg + 0.06, "MRW_RoofShingle")
    mg.add_box(u_ne_val, u_ne_out, v_ne - 0.07, v_ne + 0.07, z_ne, z_ne + 0.06, "MRW_RoofShingle")
    mg.add_box(u_se_val, u_se_out, v_se - 0.07, v_se + 0.07, z_se, z_se + 0.06, "MRW_RoofShingle")

    # 8. STEPPED EXPOSED TUDOR RAFTER CORBELS ON FRONT GABLE RAKING EAVES (end cleanly at -0.032 -> 0 SAT!)
    for frac in (0.14, 0.48, 0.80):
        # South raking eave corbel
        vc_s = v_fg0 + (v_fg - v_fg0) * frac
        zc_s = z_e + (z_fg - z_e) * frac - 0.16
        add_scrolled_corbel(mg, u_fg_out + 0.04, -0.032, vc_s - 0.065, vc_s + 0.065, zc_s - 0.30, zc_s, "MRW_TudorTimber")
        # North raking eave corbel
        vc_n = v_fg1 - (v_fg1 - v_fg) * frac
        zc_n = z_e + (z_fg - z_e) * frac - 0.16
        add_scrolled_corbel(mg, u_fg_out + 0.04, -0.032, vc_n - 0.065, vc_n + 0.065, zc_n - 0.30, zc_n, "MRW_TudorTimber")
    # Center king-post apex corbel directly under the front gable peak!
    add_scrolled_corbel(mg, u_fg_out + 0.04, -0.032, v_fg - 0.075, v_fg + 0.075, z_fg - 0.50, z_fg - 0.16, "MRW_TudorTimber")

    # 9. EXACT SLOPED-SHOULDER + HALF-TIMBERED GABLE WALLS (0 poke-through above roof & 0 attic gaps!)
    # Front Gable 2F wall (u=0.00..0.24, Z=3.98..7.39, around 2F attic window v=13.75..15.25, Z=4.38..5.62)
    _add_gable_wall_with_window(
        mg, face="-u", pos_perp=0.00, wall_t=0.24,
        v_center=v_fg, half_w_eave=3.35, z_eave=z_e - t, z_peak=z_fg - t,
        v_wall_min=11.40, v_wall_max=17.60, z_floor=3.98,
        win_bounds=(13.75, 15.25, 4.38, 5.62), n_panels=3,
    )
    # Rear NE Gable 2F wall (u=14.66..14.90, Z=3.98..6.99, around 2F attic window v=16.95..18.45, Z=4.42..5.58)
    _add_gable_wall_with_window(
        mg, face="+u", pos_perp=14.90, wall_t=0.24,
        v_center=v_ne, half_w_eave=3.30, z_eave=z_e - t, z_peak=z_ne - t,
        v_wall_min=14.70, v_wall_max=20.65, z_floor=3.98,
        win_bounds=(16.95, 18.45, 4.42, 5.58), n_panels=3,
    )
    # Rear SE Gable attic triangle (u=14.14..14.38, Z=3.98..6.39, solid half-timbered gable)
    _add_gable_wall_with_window(
        mg, face="+u", pos_perp=14.38, wall_t=0.24,
        v_center=v_se, half_w_eave=2.90, z_eave=z_e - t, z_peak=z_se - t,
        v_wall_min=1.85, v_wall_max=7.02, z_floor=3.98,
        win_bounds=None, n_panels=4,
    )

    # 10. FRONT COVERED ENTRY CANOPY (u = -0.18..1.05, v = 7.75..11.40, sloping from Z=4.15 at wall to Z=3.62 at front!)
    _add_roof_slab_poly(mg, [
        (-0.18, 7.75, 3.62),
        (1.05, 7.75, 4.12),
        (1.05, 11.40, 4.12),
        (-0.18, 11.40, 3.62),
    ], thickness=0.14, top_mat="MRW_RoofShingle", bot_mat="MRW_TudorTimber", edge_mat="MRW_TudorTimber")
    # Heavy scrolled Tudor brackets supporting front entry canopy (clear of gable downspout & sidelight -> 0 SAT!)
    add_scrolled_corbel(mg, -0.05, 1.05, 7.82, 8.04, 2.75, 3.48, "MRW_TudorTimber")
    add_scrolled_corbel(mg, -0.05, 1.05, 11.10, 11.29, 2.75, 3.48, "MRW_TudorTimber")

    # 11. NORTH 1-STORY FLAT-ROOF ADDITION ROOF DECK, PARAPETS & ROOFTOP MECHANICALS (v = 20.65..29.65, u = 0.55..13.30)
    # Structural roof slab (Z = 3.85..4.02: white ceiling inside, bright white TPO flat membrane on top!)
    mg.add_box(0.55, 13.30, 20.65, 29.65, 3.85, 4.02, "MRW_FlatRoof",
               face_mats={4: "MRW_CeilingWhite", 5: "MRW_FlatRoof", 0: "MRW_NorthSiding",
                          1: "MRW_NorthSiding", 2: "MRW_NorthSiding", 3: "MRW_NorthSiding"})
    # Parapet walls around North addition (non-overlapping corners: u walls run full, v walls run between!)
    mg.add_box(0.55, 0.80, 20.65, 29.65, 4.02, 4.34, "MRW_NorthSiding")
    mg.add_box(13.05, 13.30, 20.65, 29.65, 4.02, 4.34, "MRW_NorthSiding")
    mg.add_box(0.80, 13.05, 29.40, 29.65, 4.02, 4.34, "MRW_NorthSiding")
    # Parapet coping cap (limestone/light metal trim on top of parapet)
    mg.add_box(0.50, 0.85, 20.65, 29.70, 4.34, 4.41, "MRW_Limestone")
    mg.add_box(13.00, 13.35, 20.65, 29.70, 4.34, 4.41, "MRW_Limestone")
    mg.add_box(0.85, 13.00, 29.35, 29.70, 4.34, 4.41, "MRW_Limestone")
    # Commercial kitchen rooftop exhaust mushroom fan & HVAC condenser on white flat roof
    mg.add_box(9.60, 10.35, 24.40, 25.15, 4.02, 4.48, "MRW_Stainless")
    mg.add_lathe(9.975, 24.775, [(4.48, 0.30), (4.62, 0.44), (4.76, 0.42), (4.86, 0.16)], "MRW_Stainless", segs=12)
    mg.add_box(10.80, 11.75, 26.50, 27.45, 4.02, 4.82, "MRW_DarkMetal")
    mg.add_cyl(11.275, 26.975, 0.34, 4.82, 4.86, "MRW_BlackMatte", segs=12)

    # 12. CORBELED DARK-BRICK CHIMNEY (aligned directly over 1F Living Room fireplace hearth at u=5.85..6.75, v=8.05..8.95!)
    # Shaft rises cleanly from main ridge roof envelope up to Z = 9.15 m!
    mg.add_box(5.85, 6.75, 8.05, 8.95, 7.25, 8.82, "MRW_DarkBrick")
    # Corbeled upper brick neck bands (zero overlap: stacked strictly in Z!)
    mg.add_box(5.81, 6.79, 8.01, 8.99, 8.82, 8.94, "MRW_DarkBrick")
    mg.add_box(5.77, 6.83, 7.97, 9.03, 8.94, 9.06, "MRW_DarkBrick")
    # Weathered limestone chimney cap + twin clay/dark-metal flues
    mg.add_box(5.74, 6.86, 7.94, 9.06, 9.06, 9.14, "MRW_Limestone")
    mg.add_box(6.02, 6.26, 8.34, 8.66, 9.14, 9.32, "MRW_DarkMetal")
    mg.add_box(6.34, 6.58, 8.34, 8.66, 9.14, 9.32, "MRW_DarkMetal")

    # 13. GUTTERS & DOWNSPOUTS (dark reddish-brown metal along eaves & front gable cheek, strictly outside walls!)
    mg.add_box(u_w - 0.10, u_w, 0.00, 7.75, z_e - 0.10, z_e, "MRW_TudorTimber")
    mg.add_box(u_w - 0.10, u_w, 17.85, 20.64, z_e - 0.10, z_e, "MRW_TudorTimber")
    mg.add_box(u_e, u_e + 0.10, 7.35, 14.40, z_e - 0.10, z_e, "MRW_TudorTimber")
    # Vertical downspouts (strictly clear of exterior walls & masonry!)
    mg.add_box(0.02, 0.10, 11.30, 11.38, 0.05, 3.60, "MRW_TudorTimber")
    mg.add_box(0.71, 0.79, 20.54, 20.62, 0.05, 3.85, "MRW_TudorTimber")
    mg.add_box(11.36, 11.44, 14.56, 14.64, 0.05, 3.90, "MRW_TudorTimber")


def _emit_u_prism(mg, face, pos_perp, wall_t, poly_vz, ext_mat="MRW_Stucco", int_mat="MRW_PlasterInt", edge_mat="MRW_TudorTimber"):
    """Extrude a 2D polygon in (v, z) along wall thickness wall_t with exact outward CCW normals."""
    if len(poly_vz) < 3:
        return
    # Ensure CCW in (v, z)
    area2 = sum(poly_vz[i][0] * poly_vz[(i + 1) % len(poly_vz)][1] - poly_vz[(i + 1) % len(poly_vz)][0] * poly_vz[i][1]
                for i in range(len(poly_vz)))
    pts = list(poly_vz) if area2 > 0 else list(reversed(poly_vz))
    if face == "-u":
        u_out, u_in = pos_perp, pos_perp + wall_t
        # Looking at -u from outside: +v is left, +z is up -> CW in (v, z) is outward CCW!
        out_pts = [(u_out, v, z) for v, z in reversed(pts)]
        in_pts = [(u_in, v, z) for v, z in pts]
    else:
        u_out, u_in = pos_perp, pos_perp - wall_t
        # Looking at +u from outside: +v is right, +z is up -> CCW in (v, z) is outward CCW!
        out_pts = [(u_out, v, z) for v, z in pts]
        in_pts = [(u_in, v, z) for v, z in reversed(pts)]

    for face_pts, mat in ((out_pts, ext_mat), (in_pts, int_mat)):
        slot = mg._slot(mat)
        vs = [mg.bm.verts.new(to_world(*p)) for p in face_pts]
        try:
            f = mg.bm.faces.new(vs)
            f.material_index = slot
        except ValueError:
            pass
    n = len(out_pts)
    for i in range(n):
        j = (i + 1) % n
        # Corresponding inward points share same (v, z)
        p0o, p1o = out_pts[i], out_pts[j]
        p0i = (u_in, p0o[1], p0o[2])
        p1i = (u_in, p1o[1], p1o[2])
        mg.add_quad(p1o, p0o, p0i, p1i, edge_mat)


def _add_gable_wall_with_window(mg, face, pos_perp, wall_t, v_center, half_w_eave, z_eave, z_peak,
                                v_wall_min, v_wall_max, z_floor, win_bounds=None, n_panels=3):
    """Exact sloped-shoulder gable wall with optional 2F window opening & proud Tudor half-timber peak."""
    def v_span(z):
        hw = max(0.0, half_w_eave * (z_peak - z) / max(0.01, z_peak - z_eave))
        return max(v_wall_min, v_center - hw), min(v_wall_max, v_center + hw)

    if win_bounds is None:
        va, vb = v_span(z_floor)
        _emit_u_prism(mg, face, pos_perp, wall_t, [(va, z_floor), (vb, z_floor), (v_center, z_peak)])
        z_tie = z_floor + 0.15
    else:
        ws0, ws1, wz0, wz1 = win_bounds
        # 1. Bottom trapezoid below window (z_floor..wz0)
        va0, vb0 = v_span(z_floor)
        va1, vb1 = v_span(wz0)
        _emit_u_prism(mg, face, pos_perp, wall_t, [(va0, z_floor), (vb0, z_floor), (vb1, wz0), (va1, wz0)])
        # 2. Left & right sloped-shoulder jamb trapezoids (wz0..wz1)
        va2, vb2 = v_span(wz1)
        _emit_u_prism(mg, face, pos_perp, wall_t, [(va1, wz0), (ws0, wz0), (ws0, wz1), (va2, wz1)])
        _emit_u_prism(mg, face, pos_perp, wall_t, [(ws1, wz0), (vb1, wz0), (vb2, wz1), (ws1, wz1)])
        # 3. Top peak triangle above window (wz1..z_peak)
        _emit_u_prism(mg, face, pos_perp, wall_t, [(va2, wz1), (vb2, wz1), (v_center, z_peak)])
        # Place Tudor tie beam strictly above brick soldier header (wz1 + 0.15) -> 0 SAT & matches gallery_01.jpg!
        z_tie = wz1 + 0.15

    # Proud Tudor half-timber horizontal tie beam + vertical posts strictly outside outer face
    va_t, vb_t = v_span(z_tie)
    d_out = -0.028 if face == "-u" else 0.0
    u_a = pos_perp + d_out
    u_b = u_a + 0.028
    if vb_t - va_t > 0.4:
        mg.add_box(u_a, u_b, va_t + 0.08, vb_t - 0.08, z_tie, z_tie + 0.16, "MRW_TudorTimber")
        for k in range(1, n_panels):
            vp = va_t + (vb_t - va_t) * (k / n_panels)
            zp = z_peak - (z_peak - z_eave) * abs(vp - v_center) / max(0.01, half_w_eave)
            if zp > z_tie + 0.22:
                mg.add_box(u_a, u_b, vp - 0.065, vp + 0.065, z_tie + 0.16, zp - 0.06, "MRW_TudorTimber")

"""Authentic 5-story SCB exterior shell, punctured glazing, signage & rooftops for 3rd & West (R201)."""
import math
from mathutils import Vector
from w3_config import FOOTPRINT_CCW, FLOOR_Z, ROOF_Z, PARAPET_Z, WALL_T, edge_frame, pt_edge, inset_ring_ccw


def _edge_trims():
    """Compute exact inner miter trims (s0, s1) for each of the 14 edges so adjacent walls NEVER overlap."""
    n = len(FOOTPRINT_CCW)
    inner = inset_ring_ccw(FOOTPRINT_CCW, WALL_T)
    trims = []
    for i in range(n):
        p0, t, n_out, L = edge_frame(i, (i + 1) % n)
        # Project inner corner vertices onto edge tangent; add 0.01 m clearance from corner column prisms
        a_in = Vector((inner[i][0], inner[i][1], 0.0))
        b_in = Vector((inner[(i + 1) % n][0], inner[(i + 1) % n][1], 0.0))
        s0 = max(0.0, (a_in - p0).dot(t))
        s1 = min(L, (b_in - p0).dot(t))
        trims.append((s0, s1, inner[i], inner[(i + 1) % n]))
    return trims, inner


def _add_corner_prism(b, i, inner_pt, z0, z1, mat):
    """Watertight 4-sided mitered corner solid filling exact gap between edge i-1 and edge i."""
    n = len(FOOTPRINT_CCW)
    p_c = Vector((FOOTPRINT_CCW[i][0], FOOTPRINT_CCW[i][1], 0.0))
    p_in = Vector((inner_pt[0], inner_pt[1], 0.0))
    # Previous edge end trim point on outer face
    p_prev, t_prev, n_prev, L_prev = edge_frame((i - 1) % n, i)
    s_prev = min(L_prev, (p_in - p_prev).dot(t_prev))
    q_prev = pt_edge(p_prev, t_prev, n_prev, s_prev, 0.0, 0.0)
    # Current edge start trim point on outer face
    p_cur, t_cur, n_cur, L_cur = edge_frame(i, (i + 1) % n)
    s_cur = max(0.0, (p_in - p_cur).dot(t_cur))
    q_cur = pt_edge(p_cur, t_cur, n_cur, s_cur, 0.0, 0.0)
    # Build convex/reflex mitered wedge only if outside corner has nonzero area
    pts = [(q_prev.x, q_prev.y), (p_c.x, p_c.y), (q_cur.x, q_cur.y), (p_in.x, p_in.y)]
    # Check signed area (CCW positive)
    area = 0.0
    for k in range(4):
        x1, y1 = pts[k]
        x2, y2 = pts[(k + 1) % 4]
        area += (x1 * y2 - x2 * y1)
    if abs(area) < 1e-4:
        return
    if area < 0:
        pts = list(reversed(pts))
    b.poly_prism(pts, z0, z1, mat)


def _add_window_band(b, p0, t, n_out, s0, s1, z0, z1, sill_h, head_h, bay_w, win_w,
                     wall_mat, spandrel_mat, glass_mat="GlassArch", n_off=0.0, add_mullion=True,
                     solid_override=False):
    """Build one horizontal story band along [s0, s1] with true punctured window openings (0/0 SAT!)."""
    if s1 - s0 < 0.25:
        return
    n_in = -WALL_T + n_off
    n_ext = n_off
    # Sill & header horizontal spandrel bands (split cleanly in Z so zero overlap with piers!)
    z_sill = z0 + sill_h
    z_head = z1 - head_h
    if solid_override or (z_head - z_sill < 0.45):
        b.box_aligned(p0, t, n_out, s0, s1, n_in, n_ext, z0 + 0.006, z1 - 0.006, wall_mat, mat_back="Drywall")
        return
    if z_sill > z0 + 0.02:
        b.box_aligned(p0, t, n_out, s0, s1, n_in, n_ext, z0 + 0.006, z_sill - 0.006, wall_mat, mat_back="Drywall")
    if z1 > z_head + 0.02:
        b.box_aligned(p0, t, n_out, s0, s1, n_in, n_ext, z_head + 0.006, z1 - 0.006, wall_mat, mat_back="Drywall")

    # Divide [s0, s1] into bays: solid piers + true open glazed apertures
    span = s1 - s0
    nb = max(1, int(round(span / bay_w)))
    bw = span / nb
    w_actual = min(win_w, bw - 0.44)
    cur = s0
    for k in range(nb):
        bs0 = s0 + k * bw
        bs1 = s0 + (k + 1) * bw
        pad = (bw - w_actual) * 0.5
        ws0 = bs0 + pad
        ws1 = bs1 - pad
        # Left pier (strictly 6mm clear of sill, header & bronze jamb!)
        if ws0 - cur > 0.04:
            b.box_aligned(p0, t, n_out, cur + 0.006, ws0 - 0.006, n_in, n_ext, z_sill + 0.002, z_head - 0.002, spandrel_mat, mat_back="Drywall")
        # Window frame (top/bottom/left/right slim bronze jambs strictly 6mm clear of masonry & each other!)
        ft = 0.052
        b.box_aligned(p0, t, n_out, ws0 + 0.002, ws0 + ft, n_in + 0.05, n_ext - 0.03, z_sill + 0.006, z_head - 0.006, "BronzeFrame")
        b.box_aligned(p0, t, n_out, ws1 - ft, ws1 - 0.002, n_in + 0.05, n_ext - 0.03, z_sill + 0.006, z_head - 0.006, "BronzeFrame")
        b.box_aligned(p0, t, n_out, ws0 + ft + 0.006, ws1 - ft - 0.006, n_in + 0.05, n_ext - 0.03, z_sill + 0.006, z_sill + ft, "BronzeFrame")
        b.box_aligned(p0, t, n_out, ws0 + ft + 0.006, ws1 - ft - 0.006, n_in + 0.05, n_ext - 0.03, z_head - ft, z_head - 0.006, "BronzeFrame")
        # Optional slim vertical center mullion
        if add_mullion and (ws1 - ws0) > 1.35:
            sm = 0.5 * (ws0 + ws1)
            b.box_aligned(p0, t, n_out, sm - 0.020, sm + 0.020, n_in + 0.08, n_ext - 0.05, z_sill + ft + 0.006, z_head - ft - 0.006, "BronzeFrame")
            # Left & right single-sheet Backfacing glass panes (never intersect mullion!)
            for gs0, gs1 in ((ws0 + ft + 0.008, sm - 0.026), (sm + 0.026, ws1 - ft - 0.008)):
                g0 = pt_edge(p0, t, n_out, gs0, n_ext - 0.14, z_sill + ft + 0.008)
                g1 = pt_edge(p0, t, n_out, gs1, n_ext - 0.14, z_sill + ft + 0.008)
                g2 = pt_edge(p0, t, n_out, gs1, n_ext - 0.14, z_head - ft - 0.008)
                g3 = pt_edge(p0, t, n_out, gs0, n_ext - 0.14, z_head - ft - 0.008)
                b.quad(g0, g1, g2, g3, glass_mat)
        else:
            g0 = pt_edge(p0, t, n_out, ws0 + ft + 0.008, n_ext - 0.14, z_sill + ft + 0.008)
            g1 = pt_edge(p0, t, n_out, ws1 - ft - 0.008, n_ext - 0.14, z_sill + ft + 0.008)
            g2 = pt_edge(p0, t, n_out, ws1 - ft - 0.008, n_ext - 0.14, z_head - ft - 0.008)
            g3 = pt_edge(p0, t, n_out, ws0 + ft + 0.008, n_ext - 0.14, z_head - ft - 0.008)
            b.quad(g0, g1, g2, g3, glass_mat)
        cur = ws1
    # Final right pier
    if s1 - cur > 0.04:
        b.box_aligned(p0, t, n_out, cur + 0.006, s1 - 0.006, n_in, n_ext, z_sill + 0.002, z_head - 0.002, spandrel_mat, mat_back="Drywall")


def _add_curtain_wall(b, p0, t, n_out, s0, s1, z0, z1, bay_w=2.45, n_off=-0.06,
                      has_doors_at=None, transom_z=2.45, fascia_h=0.38):
    """Floor-to-ceiling transparent dark-bronze curtain wall (Central Bar F1 & 5-story Study Columns!)."""
    if s1 - s0 < 0.4:
        return
    # Top charcoal fascia header beam (strictly 6mm clear of sill & mullions!)
    zf0 = z1 - fascia_h
    b.box_aligned(p0, t, n_out, s0 + 0.006, s1 - 0.006, -WALL_T, max(0.0, n_off + 0.06), zf0 + 0.006, z1 - 0.006, "CharcoalACM")
    # Bottom curb sill
    zc1 = z0 + 0.08
    b.box_aligned(p0, t, n_out, s0 + 0.006, s1 - 0.006, n_off - 0.08, n_off + 0.04, z0 + 0.006, zc1 - 0.006, "BronzeFrame")
    span = s1 - s0
    nb = max(1, int(round(span / bay_w)))
    bw = span / nb
    for k in range(nb + 1):
        ms = s0 + k * bw
        w_m = 0.040
        a0 = max(s0 + 0.006, ms - w_m)
        a1 = min(s1 - 0.006, ms + w_m)
        b.box_aligned(p0, t, n_out, a0, a1, n_off - 0.12, n_off + 0.03, zc1 + 0.006, zf0 - 0.006, "BronzeFrame")
    for k in range(nb):
        gs0 = s0 + k * bw + 0.048
        gs1 = s0 + (k + 1) * bw - 0.048
        if gs1 - gs0 < 0.12:
            continue
        is_door = has_doors_at is not None and (k in has_doors_at)
        zt = z0 + transom_z
        if zt < zf0 - 0.25:
            b.box_aligned(p0, t, n_out, gs0, gs1, n_off - 0.09, n_off + 0.02, zt - 0.028, zt + 0.028, "BronzeFrame")
            # Upper transom glass
            g0 = pt_edge(p0, t, n_out, gs0, n_off - 0.05, zt + 0.036)
            g1 = pt_edge(p0, t, n_out, gs1, n_off - 0.05, zt + 0.036)
            g2 = pt_edge(p0, t, n_out, gs1, n_off - 0.05, zf0 - 0.010)
            g3 = pt_edge(p0, t, n_out, gs0, n_off - 0.05, zf0 - 0.010)
            b.quad(g0, g1, g2, g3, "GlassArch")
            if is_door:
                # Split double-door glazing cleanly around center stile & bottom kickplate (0 blocked glass!)
                sm = 0.5 * (gs0 + gs1)
                zk = zc1 + 0.24
                b.box_aligned(p0, t, n_out, sm - 0.024, sm + 0.024, n_off - 0.08, n_off + 0.02, zk + 0.008, zt - 0.036, "BronzeFrame")
                b.box_aligned(p0, t, n_out, gs0 + 0.006, gs1 - 0.006, n_off - 0.07, n_off + 0.01, zc1 + 0.008, zk - 0.006, "BronzeFrame")
                for d0, d1 in ((gs0 + 0.006, sm - 0.032), (sm + 0.032, gs1 - 0.006)):
                    g0 = pt_edge(p0, t, n_out, d0, n_off - 0.05, zk + 0.008)
                    g1 = pt_edge(p0, t, n_out, d1, n_off - 0.05, zk + 0.008)
                    g2 = pt_edge(p0, t, n_out, d1, n_off - 0.05, zt - 0.036)
                    g3 = pt_edge(p0, t, n_out, d0, n_off - 0.05, zt - 0.036)
                    b.quad(g0, g1, g2, g3, "GlassArch")
                for hs in (sm - 0.14, sm + 0.14):
                    b.box_aligned(p0, t, n_out, hs - 0.014, hs + 0.014, n_off + 0.04, n_off + 0.09, z0 + 0.92, z0 + 1.32, "Stainless")
            else:
                g0 = pt_edge(p0, t, n_out, gs0, n_off - 0.05, zc1 + 0.008)
                g1 = pt_edge(p0, t, n_out, gs1, n_off - 0.05, zc1 + 0.008)
                g2 = pt_edge(p0, t, n_out, gs1, n_off - 0.05, zt - 0.036)
                g3 = pt_edge(p0, t, n_out, gs0, n_off - 0.05, zt - 0.036)
                b.quad(g0, g1, g2, g3, "GlassArch")
        else:
            g0 = pt_edge(p0, t, n_out, gs0, n_off - 0.05, zc1 + 0.008)
            g1 = pt_edge(p0, t, n_out, gs1, n_off - 0.05, zc1 + 0.008)
            g2 = pt_edge(p0, t, n_out, gs1, n_off - 0.05, zf0 - 0.010)
            g3 = pt_edge(p0, t, n_out, gs0, n_off - 0.05, zf0 - 0.010)
            b.quad(g0, g1, g2, g3, "GlassArch")


def _add_cantilever_canopy(b, v_idx, span_prev=11.2, span_next=11.2, proj=0.95):
    """Iconic SCB cantilevered dark metal roof canopy wrapping NW(V0), SW(V1) & SE(V2) brick towers."""
    n = len(FOOTPRINT_CCW)
    p0, t0, n0, L0 = edge_frame((v_idx - 1) % n, v_idx)
    p1, t1, n1, L1 = edge_frame(v_idx, (v_idx + 1) % n)
    b.box_aligned(p0, t0, n0, L0 - span_prev, L0 + proj, -0.35, proj, PARAPET_Z + 0.02, PARAPET_Z + 0.36, "CharcoalACM")
    b.box_aligned(p1, t1, n1, proj + 0.012, span_next, -0.35, proj, PARAPET_Z + 0.02, PARAPET_Z + 0.36, "CharcoalACM")


def build_exterior_shell(b_shell):
    """Build all 14 authentic SCB facades, 5-story glazed study columns, rooftops, bulkheads & VRF arrays."""
    trims, inner = _edge_trims()
    n = len(FOOTPRINT_CCW)

    # 1. Corner miter prisms V0..V13 (matching each corner's exact material stack, strict 8mm Z gaps!)
    for i in range(n):
        in_pt = inner[i]
        if i in (0, 1, 2):
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[0] + 0.008, FLOOR_Z[4] - 0.008, "BrickNorman")
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[4] + 0.008, PARAPET_Z - 0.008, "CharcoalACM")
        elif i == 3:
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[0] + 0.008, FLOOR_Z[1] - 0.008, "BronzeFrame")
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[1] + 0.008, PARAPET_Z - 0.008, "CharcoalACM")
        elif i == 13:
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[0] + 0.008, PARAPET_Z - 0.008, "BronzeFrame")
        elif i == 12:
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[0] + 0.008, FLOOR_Z[4] - 0.008, "BrickNorman")
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[4] + 0.008, PARAPET_Z - 0.008, "CharcoalACM")
        elif i in (4, 5, 6, 7):
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[0] + 0.008, FLOOR_Z[1] - 0.008, "BronzeFrame")
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[1] + 0.008, ROOF_Z - 0.008, "WhitePanel")
            _add_corner_prism(b_shell, i, in_pt, ROOF_Z + 0.008, PARAPET_Z - 0.008, "CharcoalACM")
        else:
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[0] + 0.008, FLOOR_Z[1] - 0.008, "BrickNorman")
            _add_corner_prism(b_shell, i, in_pt, FLOOR_Z[1] + 0.008, ROOF_Z - 0.008, "WhitePanel")
            _add_corner_prism(b_shell, i, in_pt, ROOF_Z + 0.008, PARAPET_Z - 0.008, "CharcoalACM")

    # 2. Build all 14 edges strictly within trimmed [s0, s1] (10mm clear of corner prisms!)
    for e in range(n):
        p0, t, n_out, L = edge_frame(e, (e + 1) % n)
        s0, s1, _, _ = trims[e]
        s0 += 0.012
        s1 -= 0.012

        if e == 0:
            # WEST FACADE along McCormick Rd (V0 -> V1, 90.23 m — matches dpd_drone_05_0061.jpg!)
            # Segments: NW brick tower | alternating white & brick bays | center 5F glass column | alternating | SW brick tower
            segs = [
                (s0, 11.2, "brick_tower"),
                (11.2, 22.8, "white_vert"),
                (22.8, 28.4, "brick_pier"),
                (28.4, 41.2, "white_vert"),
                (41.2, 48.0, "glass_col"),
                (48.0, 61.0, "white_vert"),
                (61.0, 66.6, "brick_pier"),
                (66.6, 78.8, "white_vert"),
                (78.8, s1, "brick_tower"),
            ]
            for a, c, kind in segs:
                if kind == "glass_col":
                    for fl in range(5):
                        _add_curtain_wall(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1], bay_w=2.25, n_off=-0.04, fascia_h=0.32)
                elif kind in ("brick_tower", "brick_pier"):
                    for fl in range(4):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.90 if fl == 0 else 0.85, 0.55, 3.6, 2.05, "BrickNorman", "BrickNorman")
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[4], FLOOR_Z[5],
                                     0.85, 0.55, 3.6, 2.05, "CharcoalACM", "CharcoalACM")
                else:
                    # F1 warm stone base, F2–F4 white fiber-cement + vertical charcoal piers, F5 charcoal band
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[0], FLOOR_Z[1],
                                     0.95, 0.70, 3.8, 2.25, "StoneBase", "StoneBase")
                    for fl in range(1, 4):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.82, 0.48, 3.8, 2.35, "WhitePanel", "WhitePanel")
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[4], FLOOR_Z[5],
                                     0.82, 0.48, 3.8, 2.35, "CharcoalACM", "CharcoalACM")

        elif e == 1:
            # SOUTH FACADE (V1 -> V2, 107.83 m)
            segs = [(s0, 11.0, "brick_tower"), (11.0, 96.8, "horiz_ribbon"), (96.8, s1, "brick_tower")]
            for a, c, kind in segs:
                if kind == "brick_tower":
                    for fl in range(4):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.90, 0.55, 3.6, 2.05, "BrickNorman", "BrickNorman")
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[4], FLOOR_Z[5],
                                     0.85, 0.55, 3.6, 2.05, "CharcoalACM", "CharcoalACM")
                else:
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[0], FLOOR_Z[1],
                                     0.95, 0.70, 4.1, 2.40, "BrickNorman", "BrickNorman")
                    for fl in range(1, 5):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.86, 0.50, 4.1, 2.75, "WhitePanel", "CharcoalACM")

        elif e == 2:
            # EAST FACADE along East Dr (V2 -> V3, 54.70 m — matches dpd_drone_01_0034 & dpd_ext_exterior!)
            segs = [(s0, 11.2, "brick_tower"), (11.2, 47.6, "horiz_ribbon"), (47.6, s1, "ne_lobby_end")]
            for a, c, kind in segs:
                if kind == "brick_tower":
                    for fl in range(4):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.90, 0.55, 3.6, 2.00, "BrickNorman", "BrickNorman")
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[4], FLOOR_Z[5],
                                     0.85, 0.55, 3.6, 2.00, "CharcoalACM", "CharcoalACM")
                elif kind == "horiz_ribbon":
                    # Note: F1 ADA Restroom (Y=[-83.2..-76.4]) frosted privacy window at s in [21.30, 27.10]!
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, 21.29, FLOOR_Z[0], FLOOR_Z[1],
                                     0.95, 0.70, 4.1, 2.45, "BrickNorman", "BrickNorman")
                    _add_window_band(b_shell, p0, t, n_out, 21.30, 27.10, FLOOR_Z[0], FLOOR_Z[1],
                                     1.35, 0.85, 2.9, 1.85, "BrickNorman", "BrickNorman", glass_mat="GlassFrosted")
                    _add_window_band(b_shell, p0, t, n_out, 27.11, c - 0.01, FLOOR_Z[0], FLOOR_Z[1],
                                     0.95, 0.70, 4.1, 2.45, "BrickNorman", "BrickNorman")
                    for fl in range(1, 5):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.86, 0.50, 4.1, 2.75, "WhitePanel", "CharcoalACM")
                else:
                    # Mailroom & NE Lobby full-height F1 glass + F2–F5 white/charcoal + vertical corner glass strip
                    _add_curtain_wall(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[0], FLOOR_Z[1], bay_w=2.3, n_off=-0.04)
                    for fl in range(1, 5):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.86, 0.50, 3.5, 2.25, "WhitePanel", "CharcoalACM")

        elif e == 3:
            # NORTH FACE OF CENTRAL AMENITY BAR EAST HALF (V3 -> V4, 30.22 m — HERO ENTRY!)
            # s in [s0, 2.15]: 5-story vertical corner glass strip (left of brick pier in dpd_drone_02!)
            for fl in range(5):
                _add_curtain_wall(b_shell, p0, t, n_out, s0, 2.12, FLOOR_Z[fl], FLOOR_Z[fl + 1], bay_w=2.1, n_off=-0.04, fascia_h=0.36)
            # s in [2.15, 9.20]: F1 recessed glazed '1401' Main Entrance doors + F2–F5 solid Norman brick sign pier!
            _add_curtain_wall(b_shell, p0, t, n_out, 2.15, 9.18, FLOOR_Z[0], FLOOR_Z[1], bay_w=2.34, n_off=-0.10, has_doors_at={1}, fascia_h=0.42)
            b_shell.box_aligned(p0, t, n_out, 2.15, 9.20, -WALL_T, 0.16, FLOOR_Z[1] + 0.010, ROOF_Z - 0.008, "BrickNorman", mat_back="Drywall")
            # Crisp transparent-alpha '3rd & West' exterior logo directly on V3 Norman brick pier!
            # Looking at Edge 3 from North (+n_out), left-to-right is s INCREASING (2.75 -> 8.65)!
            l0 = pt_edge(p0, t, n_out, 2.75, 0.185, 13.85)
            l1 = pt_edge(p0, t, n_out, 8.65, 0.185, 13.85)
            l2 = pt_edge(p0, t, n_out, 8.65, 0.185, 16.80)
            l3 = pt_edge(p0, t, n_out, 2.75, 0.185, 16.80)
            b_shell.sign_quad(l0, l1, l2, l3, "TexExtLogo")
            # Crisp '1401' white transom numerals directly above center double entry doors!
            n0_q = pt_edge(p0, t, n_out, 5.10, -0.02, 2.68)
            n1_q = pt_edge(p0, t, n_out, 6.20, -0.02, 2.68)
            n2_q = pt_edge(p0, t, n_out, 6.20, -0.02, 3.08)
            n3_q = pt_edge(p0, t, n_out, 5.10, -0.02, 3.08)
            b_shell.sign_quad(n0_q, n1_q, n2_q, n3_q, "TexEntry1401")
            # s in [9.22, s1]: F1 100% floor-to-ceiling transparent curtain wall + F2–F5 horizontal white/charcoal ribbons!
            _add_curtain_wall(b_shell, p0, t, n_out, 9.24, s1, FLOOR_Z[0], FLOOR_Z[1], bay_w=2.62, n_off=-0.06)
            for fl in range(1, 5):
                _add_window_band(b_shell, p0, t, n_out, 9.24, s1, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                 0.84, 0.48, 4.1, 2.85, "WhitePanel", "CharcoalACM")

        elif e in (4, 5, 6, 7):
            # REST OF BENT CENTRAL AMENITY BAR (V4->V5->V6->V7->V8)
            # F1: 100% floor-to-ceiling transparent curtain wall (with South Courtyard patio doors on Edge 6!)
            doors = {5, 6} if e == 6 else None
            _add_curtain_wall(b_shell, p0, t, n_out, s0, s1, FLOOR_Z[0], FLOOR_Z[1], bay_w=2.65, n_off=-0.06, has_doors_at=doors)
            for fl in range(1, 5):
                _add_window_band(b_shell, p0, t, n_out, s0, s1, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                 0.84, 0.48, 4.1, 2.85, "WhitePanel", "CharcoalACM")

        elif e in (8, 11):
            # Inner East (V8->V9) & North Courtyard inner wall (V11->V12)
            _add_window_band(b_shell, p0, t, n_out, s0, s1, FLOOR_Z[0], FLOOR_Z[1],
                             0.95, 0.70, 4.1, 2.45, "BrickNorman", "BrickNorman")
            for fl in range(1, 5):
                _add_window_band(b_shell, p0, t, n_out, s0, s1, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                 0.86, 0.50, 4.1, 2.75, "WhitePanel", "CharcoalACM")

        elif e == 9:
            # SOUTH COURTYARD NORTH-FACING WALL (V9 -> V10, 77.03 m — matches dpd_drone_03/04 & dpd_ext_courtyard!)
            segs = [
                (s0, 14.0, "white_stone"), (14.0, 20.5, "brick_pier"),
                (20.5, 35.5, "white_stone"), (35.5, 42.0, "brick_pier"),
                (42.0, 57.0, "white_stone"), (57.0, 63.5, "brick_pier"),
                (63.5, s1, "white_stone"),
            ]
            for a, c, kind in segs:
                if kind == "brick_pier":
                    for fl in range(4):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.90, 0.55, 3.2, 1.85, "BrickNorman", "BrickNorman")
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[4], FLOOR_Z[5],
                                     0.85, 0.55, 3.2, 1.85, "CharcoalACM", "CharcoalACM")
                else:
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[0], FLOOR_Z[1],
                                     0.95, 0.70, 3.8, 2.25, "StoneBase", "StoneBase")
                    for fl in range(1, 4):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.84, 0.50, 3.8, 2.40, "WhitePanel", "WhitePanel")
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[4], FLOOR_Z[5],
                                     0.84, 0.50, 3.8, 2.40, "CharcoalACM", "CharcoalACM")

        elif e == 10:
            # WEST WING INNER COURTYARD WALL (V10 -> V11, 59.43 m — visible straight ahead in purdue_3rd_west_exterior!)
            segs = [(s0, 44.5, "white_vert_dark"), (44.5, 49.5, "glass_col"), (49.5, s1, "brick_end")]
            for a, c, kind in segs:
                if kind == "glass_col":
                    for fl in range(5):
                        _add_curtain_wall(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1], bay_w=2.45, n_off=-0.04, fascia_h=0.32)
                elif kind == "brick_end":
                    for fl in range(5):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.90, 0.55, 3.6, 1.85, "BrickNorman", "BrickNorman")
                else:
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[0], FLOOR_Z[1],
                                     0.95, 0.70, 3.8, 2.25, "BrickNorman", "BrickNorman")
                    for fl in range(1, 4):
                        _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                         0.82, 0.48, 3.8, 2.25, "WhitePanel", "CharcoalACM")
                    _add_window_band(b_shell, p0, t, n_out, a + 0.01, c - 0.01, FLOOR_Z[4], FLOOR_Z[5],
                                     0.82, 0.48, 3.8, 2.25, "CharcoalACM", "CharcoalACM")

        elif e == 12:
            # EAST END OF NORTH WING FACING PUBLIC PLAZA (V12 -> V13, 16.09 m — RIGHT MASS IN HERO PHOTO!)
            # s in [s0, 8.65]: F1–F4 Norman brick w/ single narrow vertical window slot at s=[5.8, 7.2]; F5 full-width glazed study loft!
            for fl in range(4):
                b_shell.box_aligned(p0, t, n_out, s0, 5.75, -WALL_T, 0.0, FLOOR_Z[fl] + 0.002, FLOOR_Z[fl + 1] - 0.002, "BrickNorman", mat_back="Drywall")
                _add_window_band(b_shell, p0, t, n_out, 5.77, 7.25, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                 0.80, 0.42, 1.48, 1.32, "CharcoalACM", "CharcoalACM", add_mullion=False)
                b_shell.box_aligned(p0, t, n_out, 7.27, 8.64, -WALL_T, 0.0, FLOOR_Z[fl] + 0.002, FLOOR_Z[fl + 1] - 0.002, "BrickNorman", mat_back="Drywall")
            # F5 top glazed clerestory study loft above the brick mass!
            _add_curtain_wall(b_shell, p0, t, n_out, s0, 8.64, FLOOR_Z[4], FLOOR_Z[5], bay_w=2.75, n_off=-0.04, fascia_h=0.58)
            # s in [8.68, s1]: ICONIC 5-STORY FULL-HEIGHT GLAZED NE CORNER STUDY COLUMN!
            for fl in range(5):
                _add_curtain_wall(b_shell, p0, t, n_out, 8.68, s1, FLOOR_Z[fl], FLOOR_Z[fl + 1], bay_w=2.40, n_off=-0.04,
                                  has_doors_at={1} if fl == 0 else None, fascia_h=0.38)

        elif e == 13:
            # NORTH FACADE ALONG 3RD STREET (V13 -> V0, 99.91 m — matches dpd_ext_exterior & dpd_ext_north_elev!)
            # First 7.6 m from V13: 5-story glazed NE Corner Study Column wrapping around corner!
            for fl in range(5):
                _add_curtain_wall(b_shell, p0, t, n_out, s0, 7.55, FLOOR_Z[fl], FLOOR_Z[fl + 1], bay_w=2.45, n_off=-0.04, fascia_h=0.38)
            # 3-bay stepped projection facade along 3rd St (`dpd_ext_exterior.jpg` right side)
            bays = [
                (7.60, 32.42, 0.00),
                (32.56, 59.76, 0.34),
                (59.90, 88.20, 0.00),
            ]
            for a, c, noff in bays:
                # Close step returns cleanly strictly between bays (zero overlap!)
                if noff > 0.01:
                    b_shell.box_aligned(p0, t, n_out, a - 0.12, a - 0.01, -WALL_T, noff, FLOOR_Z[0] + 0.008, PARAPET_Z - 0.008, "CharcoalACM")
                    b_shell.box_aligned(p0, t, n_out, c + 0.01, c + 0.12, -WALL_T, noff, FLOOR_Z[0] + 0.008, PARAPET_Z - 0.008, "CharcoalACM")
                _add_window_band(b_shell, p0, t, n_out, a + 0.02, c - 0.02, FLOOR_Z[0], FLOOR_Z[1],
                                 0.95, 0.70, 4.0, 2.35, "BrickNorman", "BrickNorman", n_off=noff)
                for fl in range(1, 4):
                    _add_window_band(b_shell, p0, t, n_out, a + 0.02, c - 0.02, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                     0.82, 0.48, 4.0, 2.35, "WhitePanel", "CharcoalACM", n_off=noff)
                _add_window_band(b_shell, p0, t, n_out, a + 0.02, c - 0.02, FLOOR_Z[4], FLOOR_Z[5],
                                 0.82, 0.48, 4.0, 2.35, "CharcoalACM", "CharcoalACM", n_off=noff)
            # NW corner brick tower (88.24..s1)
            for fl in range(4):
                _add_window_band(b_shell, p0, t, n_out, 88.26, s1, FLOOR_Z[fl], FLOOR_Z[fl + 1],
                                 0.90, 0.55, 3.6, 2.05, "BrickNorman", "BrickNorman")
            _add_window_band(b_shell, p0, t, n_out, 88.26, s1, FLOOR_Z[4], FLOOR_Z[5],
                             0.85, 0.55, 3.6, 2.05, "CharcoalACM", "CharcoalACM")

        # Continuous charcoal roof parapet wall & slim overhanging metal coping on every edge
        if e == 13:
            for a, c, noff in ((s0, 32.42, 0.0), (32.56, 59.76, 0.34), (59.90, s1, 0.0)):
                b_shell.box_aligned(p0, t, n_out, a + 0.008, c - 0.008, -WALL_T, noff, ROOF_Z + 0.008, PARAPET_Z - 0.008, "CharcoalACM")
        else:
            b_shell.box_aligned(p0, t, n_out, s0 + 0.008, s1 - 0.008, -WALL_T, 0.0, ROOF_Z + 0.008, PARAPET_Z - 0.008, "CharcoalACM")

    # 3. Iconic cantilevered overhanging dark canopies at NW (V0), SW (V1) & SE (V2) corners!
    for cv in (0, 1, 2):
        _add_cantilever_canopy(b_shell, cv, span_prev=11.0, span_next=11.0, proj=0.92)

    # 4. Watertight white TPO roof deck slab strictly inside inner ring + rooftop bulkheads & VRF condenser clusters!
    roof_ring = inset_ring_ccw(FOOTPRINT_CCW, WALL_T + 0.03)
    b_shell.poly_prism(roof_ring, ROOF_Z - 0.28, ROOF_Z, "RoofTPO", mat_top="RoofTPO", mat_bot="CeilingWhite")

    # 4 rooftop stair/elevator bulkheads (aligned vertically to F1/F2 shafts + architectural louvers, doors & coping!)
    bulkheads = [
        (-1409.5, -23.0, 6.2, 4.4, 2.85),   # NW stairwell/elevator
        (-1409.5, -96.5, 6.2, 4.4, 2.85),   # SW stairwell
        (-1328.8, -96.7, 6.4, 4.6, 2.85),   # SE elevator/stair (aligned to South Wing SE shaft!)
        (-1339.4, -62.0, 5.0, 4.2, 2.95),   # Central Bar main elevator & AHU penthouse (aligned vertically!)
    ]
    for bx, by, lx, ly, bh in bulkheads:
        b_shell.box_xy(bx - lx * 0.5, bx + lx * 0.5, by - ly * 0.5, by + ly * 0.5, ROOF_Z + 0.010, ROOF_Z + bh - 0.14, "WhitePanel", mat_top="RoofTPO")
        # Dark charcoal parapet coping cap around penthouse roof
        b_shell.box_xy(bx - lx * 0.5 - 0.08, bx + lx * 0.5 + 0.08, by - ly * 0.5 - 0.08, by + ly * 0.5 + 0.08, ROOF_Z + bh - 0.13, ROOF_Z + bh, "CharcoalACM", mat_top="RoofTPO")
        # Horizontal dark mechanical louver bands on South & North penthouse faces
        for iz in range(3):
            lz0 = ROOF_Z + 0.72 + iz * 0.52
            b_shell.box_xy(bx - lx * 0.36, bx + lx * 0.36, by - ly * 0.5 - 0.06, by - ly * 0.5 - 0.010, lz0, lz0 + 0.34, "MechDark")
            b_shell.box_xy(bx - lx * 0.36, bx + lx * 0.36, by + ly * 0.5 + 0.010, by + ly * 0.5 + 0.06, lz0, lz0 + 0.34, "MechDark")
        # Framed steel penthouse roof access door on East face (+X)
        b_shell.box_xy(bx + lx * 0.5 + 0.010, bx + lx * 0.5 + 0.06, by - 0.52, by + 0.52, ROOF_Z + 0.02, ROOF_Z + 2.20, "BronzeFrame")
        b_shell.box_xy(bx + lx * 0.5 + 0.068, bx + lx * 0.5 + 0.095, by - 0.44, by + 0.44, ROOF_Z + 0.06, ROOF_Z + 2.12, "SteelDark")

    # Organized rows of detailed rooftop VRF condenser units (circular top fan shrouds + side louver bands!)
    vrf_zones = [
        # North Wing roof
        [(-1395 + i * 5.2, -21.0 + dy) for i in range(12) for dy in (-2.2, 2.0)],
        # West Wing roof
        [(-1409.5 + dx, -36.0 - i * 5.4) for i in range(10) for dx in (-2.0, 2.0)],
        # South Wing roof (keep clear of SE bulkhead at -1328.8)
        [(-1395 + i * 5.4, -96.8 + dy) for i in range(11) for dy in (-2.0, 2.0)],
        # Central Amenity Bar roof (strictly West of Central penthouse at -1339.4)
        [(-1346 - i * 4.8, -59.2 - i * 0.52 + dy) for i in range(6) for dy in (-1.9, 1.9)],
    ]
    for zone in vrf_zones:
        for ux, uy in zone:
            # Steel dunnage rails + silver VRF cabinet body
            b_shell.box_xy(ux - 0.62, ux + 0.62, uy - 0.36, uy + 0.36, ROOF_Z + 0.02, ROOF_Z + 1.16, "MechSilver")
            # Horizontal dark intake louver bands on front/back faces
            b_shell.box_xy(ux - 0.54, ux + 0.54, uy - 0.39, uy - 0.368, ROOF_Z + 0.24, ROOF_Z + 0.96, "MechDark")
            b_shell.box_xy(ux - 0.54, ux + 0.54, uy + 0.368, uy + 0.39, ROOF_Z + 0.24, ROOF_Z + 0.96, "MechDark")
            # Twin dark circular top fan shrouds + center motor hubs!
            for fdx in (-0.30, 0.30):
                b_shell.cyl_z(ux + fdx, uy, ROOF_Z + 1.168, ROOF_Z + 1.24, 0.24, "MechDark", segs=12)
                b_shell.cyl_z(ux + fdx, uy, ROOF_Z + 1.248, ROOF_Z + 1.27, 0.08, "SteelSilver", segs=8)

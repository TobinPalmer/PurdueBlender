"""Refined LiDAR feature fit for Hicks Library (second pass, exterior).

python lidar_refine.py <clip.laz> <lidar_analysis.json> <out.json>

Uses the ground plane from lidar_hicks.py, then measures:
  * roof/parapet outer edges as the median of the outermost roof return per 1 m bin
  * parapet profile (median height vs distance from the edge)
  * the eight berm cheek-wall positions at the notch ends (berm-to-ground transitions)
  * the offset between the LiDAR frame and the Purdue GIS ring frame, from the cheeks
  * ground returns under the roof overhang (seen obliquely by the scanner)
  * non-ground objects standing in the notches
"""
import json
import sys
from pathlib import Path

import laspy
import numpy as np
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).parent))
from lidar_hicks import FT, RING_LL, ll_to_local  # noqa: E402


def p(a, q):
    return float(np.percentile(a, q)) if len(a) else None


def main():
    clip, ana, outp = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    A = json.loads(ana.read_text())
    g = A["ground"]
    las = laspy.read(str(clip))
    X = np.asarray(las.x, float); Y = np.asarray(las.y, float); Z = np.asarray(las.z, float) * FT
    cls = np.asarray(las.classification, int)
    lon, lat = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True).transform(X, Y)
    lx, ly = ll_to_local(np.asarray(lon), np.asarray(lat))
    H = Z - (g["plane_dz_dx"] * lx + g["plane_dz_dy"] * ly + g["z_at_origin_m_navd88"])
    res = {}

    roof = (H > 3.5) & (H < 5.3) & (np.abs(lx) < 16) & (np.abs(ly + 0.6) < 9)
    rx, ry = lx[roof], ly[roof]

    def outer(axis_vals, bin_vals, lo, hi, fn):
        out = []
        for b in np.arange(lo, hi, 1.0):
            m = (bin_vals >= b) & (bin_vals < b + 1)
            if m.sum():
                out.append(float(fn(axis_vals[m])))
        return out

    W = outer(rx, ry, -6.5, 5.5, np.min); E = outer(rx, ry, -6.5, 5.5, np.max)
    S = outer(ry, rx, -11.5, 12.5, np.min); N = outer(ry, rx, -11.5, 12.5, np.max)
    edges = {"west": float(np.median(W)), "east": float(np.median(E)), "south": float(np.median(S)), "north": float(np.median(N))}
    res["roof_outer_edges_median_of_bins"] = {k: round(v, 3) for k, v in edges.items()}
    res["roof_outer_edges_bin_spread_p10_p90"] = {k: [round(p(v, 10), 3), round(p(v, 90), 3)] for k, v in
                                                  {"west": W, "east": E, "south": S, "north": N}.items()}
    xw, xe, ys, yn = edges["west"], edges["east"], edges["south"], edges["north"]
    inbox = (lx > xw) & (lx < xe) & (ly > ys) & (ly < yn)
    d = np.minimum.reduce([lx - xw, xe - lx, ly - ys, yn - ly])
    prof = []
    for b in np.arange(0, 2.4, 0.2):
        m = roof & inbox & (d >= b) & (d < b + 0.2)
        prof.append([round(b + 0.1, 2), int(m.sum()), round(p(H[m], 50), 3) if m.sum() else None])
    res["parapet_profile_dist_n_hmedian"] = prof

    def cheek(band, coord, lo, hi, berm_low_side):
        m = band & (coord > lo) & (coord < hi)
        c, h = coord[m], H[m]
        b, gr = c[h > 0.35], c[h < 0.15]
        if berm_low_side:  # berm at smaller coordinate values, ground beyond
            bb, gg = p(b, 97), (p(gr[gr > (p(b, 50) if len(b) else lo)], 3) if len(gr) else None)
        else:
            bb, gg = p(b, 3), (p(gr[gr < (p(b, 50) if len(b) else hi)], 97) if len(gr) else None)
        mid = (bb + gg) / 2 if (bb is not None and gg is not None) else None
        return {"berm_edge": bb and round(bb, 3), "ground_edge": gg and round(gg, 3), "cheek_est": mid and round(mid, 3),
                "n_berm": int(len(b)), "n_ground": int(len(gr))}

    nb = (ly > yn + 0.3) & (ly < yn + 1.4)
    sb = (ly < ys - 0.3) & (ly > ys - 1.4)
    eb = (lx > xe + 0.3) & (lx < xe + 1.4)
    wb = (lx < xw - 0.3) & (lx > xw - 1.4)
    ch = {"N_west_cheek_x": cheek(nb, lx, -11.5, -6.0, True), "N_east_cheek_x": cheek(nb, lx, 6.0, 11.5, False),
          "S_west_cheek_x": cheek(sb, lx, -6.5, -1.0, True), "S_east_cheek_x": cheek(sb, lx, 1.0, 6.5, False),
          "E_south_cheek_y": cheek(eb, ly, -5.5, 0.5, True), "E_north_cheek_y": cheek(eb, ly, 2.0, 7.5, False),
          "W_south_cheek_y": cheek(wb, ly, -5.5, 0.5, True), "W_north_cheek_y": cheek(wb, ly, 2.0, 7.5, False)}
    res["cheeks"] = ch
    ring = [ll_to_local(a, b) for a, b in RING_LL]
    rc = {"N_west_cheek_x": (ring[0][0] + ring[1][0]) / 2, "N_east_cheek_x": (ring[2][0] + ring[3][0]) / 2,
          "S_west_cheek_x": (ring[12][0] + ring[13][0]) / 2, "S_east_cheek_x": (ring[10][0] + ring[11][0]) / 2,
          "E_south_cheek_y": (ring[7][1] + ring[8][1]) / 2, "E_north_cheek_y": (ring[5][1] + ring[6][1]) / 2,
          "W_south_cheek_y": (ring[15][1] + ring[16][1]) / 2, "W_north_cheek_y": (ring[17][1] + ring[18][1]) / 2}
    diffs = {k: round(ch[k]["cheek_est"] - rc[k], 3) for k in rc if ch[k]["cheek_est"] is not None}
    dx = [v for k, v in diffs.items() if k.endswith("_x")]
    dy = [v for k, v in diffs.items() if k.endswith("_y")]
    res["ring_cheeks"] = {k: round(v, 3) for k, v in rc.items()}
    res["lidar_minus_ring_cheek"] = diffs
    off = (float(np.median(dx)) if dx else 0.0, float(np.median(dy)) if dy else 0.0)
    res["offset_lidar_minus_ring_median"] = [round(off[0], 3), round(off[1], 3)]
    ring_notch = {"west": (ring[16][0] + ring[17][0]) / 2, "east": (ring[6][0] + ring[7][0]) / 2,
                  "south": (ring[11][1] + ring[12][1]) / 2, "north": (ring[1][1] + ring[2][1]) / 2}
    res["roof_edges_in_ring_frame"] = {k: round(edges[k] - (off[0] if k in ("west", "east") else off[1]), 3) for k in edges}
    res["roof_edge_minus_ring_notch_line_outward"] = {
        "west": round(ring_notch["west"] - (xw - off[0]), 3), "east": round((xe - off[0]) - ring_notch["east"], 3),
        "south": round(ring_notch["south"] - (ys - off[1]), 3), "north": round((yn - off[1]) - ring_notch["north"], 3)}

    under = (cls == 2) & inbox
    res["ground_returns_under_roof_outline"] = {
        "n": int(under.sum()),
        "pts_xy_h_depth_inside": [[round(float(a), 2), round(float(b), 2), round(float(c), 2), round(float(e), 2)]
                                  for a, b, c, e in zip(lx[under], ly[under], H[under], d[under])][:40]}
    notch = ((np.abs(lx) < 8.5) & (ly > yn) & (ly < 9.5)) | ((np.abs(lx) < 3.4) & (ly < ys) & (ly > -10.5)) | \
            ((lx > xe) & (lx < 16.5) & (ly > -2.3) & (ly < 4.7)) | ((lx < xw) & (lx > -16) & (ly > -2.3) & (ly < 4.5))
    obj = notch & (H > 0.3) & (cls != 2)
    res["objects_in_notches"] = [[round(float(a), 2), round(float(b), 2), round(float(c), 2)] for a, b, c in zip(lx[obj], ly[obj], H[obj])]
    outp.write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render visual coverage diagnostic maps for Wave 0 env_data_pack:
  - audit/site/env_data_pack/campus_coverage_diagnostic_map.png (Full 8.33 km^2 campus)
  - audit/site/env_data_pack/hero_core_diagnostic_map.png (4 Tier 1 Hero Precincts closeup)
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.collections import LineCollection, PolyCollection

ROOT = Path(__file__).resolve().parents[2]
ENV_DIR = ROOT / "research" / "campus_environment"
OUT_DIR = ROOT / "audit" / "site" / "env_data_pack"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    osm = json.loads((ENV_DIR / "osm_campus_full.json").read_text(encoding="utf-8"))
    arb = json.loads((ENV_DIR / "arboretum_plants_full.json").read_text(encoding="utf-8"))
    bld = json.loads((ENV_DIR / "building_footprints_mask.json").read_text(encoding="utf-8"))
    rix = json.loads((ENV_DIR / "road_intersections.json").read_text(encoding="utf-8"))
    return osm, arb, bld, rix


def render_map(
    osm,
    arb,
    bld,
    rix,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    title: str,
    subtitle: str,
    out_path: Path,
    zoom_mode: bool = False,
) -> None:
    fig, ax = plt.subplots(figsize=(16, 11.8), dpi=200)
    fig.patch.set_facecolor("#F6F7F9")
    ax.set_facecolor("#EEF1F4")

    # 1. Landcover polygons (grass, woods, parks, pitches)
    grass_polys, wood_polys, pitch_polys = [], [], []
    for f in osm["features"]["landcover"]:
        if not f["is_closed"] or len(f["xy_m"]) < 3:
            continue
        tags = f["tags"]
        if tags.get("natural") in ("wood", "scrub") or tags.get("landuse") == "forest":
            wood_polys.append(f["xy_m"])
        elif tags.get("leisure") in ("pitch", "stadium", "track", "sports_centre"):
            pitch_polys.append(f["xy_m"])
        else:
            grass_polys.append(f["xy_m"])
    for mp in osm["features"]["multipolygons"]:
        tags = mp["tags"]
        if tags.get("natural") == "water":
            continue
        for ring in mp["outer_rings_xy_m"]:
            if len(ring) >= 3:
                grass_polys.append(ring)

    if grass_polys:
        ax.add_collection(PolyCollection(grass_polys, facecolors="#D8EBD2", edgecolors="none", alpha=0.85, zorder=1))
    if wood_polys:
        ax.add_collection(PolyCollection(wood_polys, facecolors="#B8D8B0", edgecolors="none", alpha=0.88, zorder=1.2))
    if pitch_polys:
        ax.add_collection(PolyCollection(pitch_polys, facecolors="#C5E6B8", edgecolors="#7CB06E", linewidths=0.4, alpha=0.9, zorder=1.3))

    # 2. Water (Wabash River + ponds/streams)
    water_polys, water_lines = [], []
    for mp in osm["features"]["multipolygons"]:
        if mp["tags"].get("natural") == "water" or "water" in mp["tags"]:
            for ring in mp["outer_rings_xy_m"]:
                if len(ring) >= 3:
                    water_polys.append(ring)
    for f in osm["features"]["water"]:
        if f["is_closed"] and len(f["xy_m"]) >= 3:
            water_polys.append(f["xy_m"])
        elif len(f["xy_m"]) >= 2:
            water_lines.append(f["xy_m"])
    if water_polys:
        ax.add_collection(PolyCollection(water_polys, facecolors="#9CC9E8", edgecolors="#5A96C2", linewidths=0.6, alpha=0.92, zorder=1.5))
    if water_lines:
        ax.add_collection(LineCollection(water_lines, colors="#4B8BBE", linewidths=1.3 if zoom_mode else 0.9, alpha=0.9, zorder=1.6))

    # 3. Parking lots & plazas
    park_polys = [f["xy_m"] for f in osm["features"]["parking"] if f["is_closed"] and len(f["xy_m"]) >= 3]
    if park_polys:
        ax.add_collection(PolyCollection(park_polys, facecolors="#D6DAE0", edgecolors="#AEB5BF", linewidths=0.3, alpha=0.85, zorder=2))
    plaza_polys = [f["xy_m"] for f in osm["features"]["plazas"] if f["is_closed"] and len(f["xy_m"]) >= 3]
    if plaza_polys:
        ax.add_collection(PolyCollection(plaza_polys, facecolors="#E5D5C3", edgecolors="#B58E6B", linewidths=0.5, alpha=0.9, zorder=2.2))

    # 4. Walkways & cycleways
    walk_segs = [f["xy_m"] for f in osm["features"]["walkways"] if f["tags"].get("highway") != "cycleway" and len(f["xy_m"]) >= 2]
    cycle_segs = [f["xy_m"] for f in osm["features"]["walkways"] if f["tags"].get("highway") == "cycleway" and len(f["xy_m"]) >= 2]
    if walk_segs:
        ax.add_collection(LineCollection(walk_segs, colors="#8D95A0", linewidths=0.55 if zoom_mode else 0.30, alpha=0.72, zorder=3))
    if cycle_segs:
        ax.add_collection(LineCollection(cycle_segs, colors="#1D9A6C", linewidths=1.15 if zoom_mode else 0.65, alpha=0.85, zorder=3.2))

    # 5. Roads colored by 5 Wave 1 corridors
    way_to_corridor = {}
    for cname, cdata in rix["corridors"].items():
        for wid in cdata["way_ids"]:
            way_to_corridor[wid] = cname
    corr_colors = {
        "roads_mitch_daniels_state": "#C83E37",
        "roads_stadium_northwestern": "#2563EB",
        "roads_central_ns": "#D97706",
        "roads_west_south": "#7C3AED",
        "roads_parking_service": "#6B7280",
    }
    corr_widths = {
        "roads_mitch_daniels_state": 2.3 if zoom_mode else 1.45,
        "roads_stadium_northwestern": 2.1 if zoom_mode else 1.35,
        "roads_central_ns": 1.8 if zoom_mode else 1.15,
        "roads_west_south": 1.8 if zoom_mode else 1.15,
        "roads_parking_service": 0.7 if zoom_mode else 0.35,
    }
    by_corr = {k: [] for k in corr_colors}
    for r in osm["features"]["roads"]:
        c = way_to_corridor.get(r["id"], "roads_parking_service")
        if len(r["xy_m"]) >= 2:
            by_corr[c].append(r["xy_m"])
    for c in ["roads_parking_service", "roads_west_south", "roads_central_ns", "roads_stadium_northwestern", "roads_mitch_daniels_state"]:
        if by_corr[c]:
            ax.add_collection(LineCollection(by_corr[c], colors=corr_colors[c], linewidths=corr_widths[c], alpha=0.92, zorder=4))

    # 6. Building clearance masks (active buildings)
    b_detailed_polys, b_massing_polys = [], []
    for b in bld["buildings"]:
        if not b["in_campus_bounds"]:
            continue
        poly = b["polygon_xy_m"]
        if len(poly) >= 3:
            if b["kind"] == "detailed":
                b_detailed_polys.append(poly)
            else:
                b_massing_polys.append(poly)
    if b_massing_polys:
        ax.add_collection(PolyCollection(b_massing_polys, facecolors="#9E5648", edgecolors="#592A21", linewidths=0.45 if zoom_mode else 0.25, alpha=0.80, zorder=5))
    if b_detailed_polys:
        ax.add_collection(PolyCollection(b_detailed_polys, facecolors="#3B2B26", edgecolors="#CEB888", linewidths=0.85 if zoom_mode else 0.45, alpha=0.92, zorder=5.2))

    # 7. Arboretum mass plantings + individual plants
    mass_polys = [m["rings_xy_m"][0] for m in arb["mass_plantings"] if m.get("rings_xy_m") and len(m["rings_xy_m"][0]) >= 3]
    if mass_polys:
        ax.add_collection(PolyCollection(mass_polys, facecolors="#5AA469", edgecolors="#2D6A4F", linewidths=0.25, alpha=0.65, zorder=5.5))

    fam_colors = {
        "broadleaf_oak_maple": "#1B7A3D",
        "broadleaf_feather_locust_ginkgo": "#57A744",
        "ornamental_flowering": "#D85A91",
        "conifer_evergreen": "#0F4C3A",
        "shrub_hedge": "#84B547",
        "herbaceous_liana": "#A3C962",
    }
    by_fam_x = {k: [] for k in fam_colors}
    by_fam_y = {k: [] for k in fam_colors}
    for p in arb["plants"]:
        x, y = p["xy_m"]
        if xlim[0] <= x <= xlim[1] and ylim[0] <= y <= ylim[1]:
            f = p["foliage_family"]
            by_fam_x[f].append(x)
            by_fam_y[f].append(y)
    pt_size = 11.0 if zoom_mode else 3.2
    for fam, col in fam_colors.items():
        if by_fam_x[fam]:
            ax.scatter(by_fam_x[fam], by_fam_y[fam], s=pt_size, c=col, alpha=0.82, edgecolors="none", zorder=6)

    # 8. Major cross-corridor intersection stitch anchors & roundabouts
    seam_x = [s["anchor_xy_m"][0] for s in rix["major_arterial_seams"] if xlim[0] <= s["anchor_xy_m"][0] <= xlim[1] and ylim[0] <= s["anchor_xy_m"][1] <= ylim[1]]
    seam_y = [s["anchor_xy_m"][1] for s in rix["major_arterial_seams"] if xlim[0] <= s["anchor_xy_m"][0] <= xlim[1] and ylim[0] <= s["anchor_xy_m"][1] <= ylim[1]]
    if seam_x:
        ax.scatter(seam_x, seam_y, s=34 if zoom_mode else 16, marker="D", facecolor="#FACC15", edgecolor="#111827", linewidths=0.65, zorder=7)

    for rb in rix["roundabouts"]:
        rx, ry = rb["center_xy_m"]
        if xlim[0] <= rx <= xlim[1] and ylim[0] <= ry <= ylim[1]:
            circ = mpatches.Circle((rx, ry), rb["inscribed_radius_m"], fill=False, edgecolor="#111827", linewidth=1.4, linestyle="-", zorder=7.2)
            ax.add_patch(circ)

    # 9. Precinct boxes & labels
    arb_by_prec = arb["counts"]["by_precinct"]
    bld_by_prec = bld["counts"]["by_precinct"]
    for p in osm["precincts"]:
        x0, x1, y0, y1 = p["bbox_xy_m"]
        if x1 < xlim[0] or x0 > xlim[1] or y1 < ylim[0] or y0 > ylim[1]:
            continue
        is_t1 = p["tier"] == 1
        rect = mpatches.Rectangle(
            (x0, y0), x1 - x0, y1 - y0,
            fill=False,
            edgecolor="#B8860B" if is_t1 else "#1F2937",
            linewidth=2.0 if is_t1 else 1.2,
            linestyle="-" if is_t1 else "--",
            zorder=8,
        )
        ax.add_patch(rect)
        # Place label cleanly inside visible clipped box (skip tiny slivers in zoom view)
        vx0, vx1 = max(x0, xlim[0]), min(x1, xlim[1])
        vy0, vy1 = max(y0, ylim[0]), min(y1, ylim[1])
        vis_frac = ((vx1 - vx0) * (vy1 - vy0)) / ((xlim[1] - xlim[0]) * (ylim[1] - ylim[0]))
        if zoom_mode and vis_frac < 0.04:
            continue
        lx = vx0 + (vx1 - vx0) * 0.5
        ly = vy1 - (vy1 - vy0) * (0.07 if zoom_mode else 0.08)
        short_id = p["id"].replace("precinct_", "")
        p_cnt = arb_by_prec.get(p["id"], 0)
        b_cnt = bld_by_prec.get(p["id"], 0)
        tag = f"T{p['tier']} {short_id}\n({b_cnt} bldgs · {p_cnt} plants)"
        ax.text(
            lx, ly, tag,
            ha="center", va="top",
            fontsize=8.2 if zoom_mode else 6.8,
            fontweight="bold" if is_t1 else "semibold",
            color="#111827",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFBEB" if is_t1 else "#FFFFFF", edgecolor="#B8860B" if is_t1 else "#6B7280", alpha=0.88, linewidth=0.8),
            zorder=9,
        )

    # Hero landmark annotations in zoom mode
    if zoom_mode:
        landmarks = [
            ("WALC", 29.8, -1.2),
            ("Bell Tower", -31.1, -13.0),
            ("Eng. Fountain", -7.8, 137.9),
            ("Hovde", -56.8, 95.9),
            ("MSEE", 87.4, 216.0),
            ("PMU", 215.1, -264.5),
            ("Stewart", 91.2, -253.4),
            ("Beering", -200.7, -202.4),
            ("Armstrong", -108.8, 396.0),
            ("Krach", -639.9, 22.4),
            ("Lawson", -282.5, 44.0),
            ("Armory", -208.8, 68.3),
        ]
        for lbl, lx, ly in landmarks:
            if xlim[0] <= lx <= xlim[1] and ylim[0] <= ly <= ylim[1]:
                ax.text(lx, ly, lbl, fontsize=7.0, fontweight="bold", color="#FFFFFF", ha="center", va="center",
                        bbox=dict(boxstyle="round,pad=0.14", facecolor="#1F2937", edgecolor="#CEB888", alpha=0.85, linewidth=0.6), zorder=9.5)

    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("Campus Easting X (meters from origin 40.4274, -86.9137)", fontsize=10, fontweight="semibold")
    ax.set_ylabel("Campus Northing Y (meters from origin 40.4274, -86.9137)", fontsize=10, fontweight="semibold")
    ax.grid(True, linestyle=":", color="#CBD5E1", linewidth=0.6, zorder=0)

    # Scale bar
    bar_len = 100.0 if zoom_mode else 500.0
    sb_x = xlim[0] + (xlim[1] - xlim[0]) * 0.03
    sb_y = ylim[0] + (ylim[1] - ylim[0]) * 0.04
    ax.plot([sb_x, sb_x + bar_len], [sb_y, sb_y], color="#111827", linewidth=3.0, zorder=10)
    ax.text(sb_x + bar_len * 0.5, sb_y + (ylim[1] - ylim[0]) * 0.012, f"{int(bar_len)} m", ha="center", va="bottom",
            fontsize=8.5, fontweight="bold", color="#111827", bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", pad=1), zorder=10)

    # North arrow
    na_x = xlim[1] - (xlim[1] - xlim[0]) * 0.035
    na_y = ylim[1] - (ylim[1] - ylim[0]) * 0.08
    ax.annotate("N", xy=(na_x, na_y + (ylim[1] - ylim[0]) * 0.045), xytext=(na_x, na_y),
                arrowprops=dict(arrowstyle="-|>", color="#111827", lw=2.0),
                ha="center", va="bottom", fontsize=11, fontweight="bold", color="#111827", zorder=10)

    # Legend
    legend_handles = [
        mpatches.Patch(facecolor="#3B2B26", edgecolor="#CEB888", label=f"Detailed Bldgs ({bld['counts']['active_detailed']})"),
        mpatches.Patch(facecolor="#9E5648", edgecolor="#592A21", label=f"Active Massing Bldgs ({bld['counts']['active_buildings_in_campus_bounds'] - bld['counts']['active_detailed']} in bbox)"),
        plt.Line2D([0], [0], color="#C83E37", lw=2.2, label="W1: Mitch Daniels / State St"),
        plt.Line2D([0], [0], color="#2563EB", lw=2.2, label="W1: Stadium / Northwestern"),
        plt.Line2D([0], [0], color="#D97706", lw=2.2, label="W1: Central N-S Collectors"),
        plt.Line2D([0], [0], color="#7C3AED", lw=2.2, label="W1: West & South Arterials"),
        plt.Line2D([0], [0], color="#1D9A6C", lw=1.6, label="OSM Cycleways (308)"),
        plt.Line2D([0], [0], color="#8D95A0", lw=1.0, label="OSM Walkways (4,084)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#1B7A3D", markersize=6, label="Arboretum Broadleaf (5,438)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#D85A91", markersize=6, label="Arboretum Ornamental (1,982)"),
        plt.Line2D([0], [0], marker="o", color="w", markerfacecolor="#0F4C3A", markersize=6, label="Arboretum Conifer (1,398)"),
        plt.Line2D([0], [0], marker="D", color="w", markerfacecolor="#FACC15", markeredgecolor="#111827", markersize=6, label=f"Major Corridor Seams ({rix['counts']['major_arterial_seam_intersections']})"),
        mpatches.Patch(facecolor="#9CC9E8", edgecolor="#5A96C2", label="Wabash River & Water"),
        mpatches.Patch(facecolor="#FFFBEB", edgecolor="#B8860B", lw=1.6, label="Tier 1 Hero Precincts (4)"),
    ]
    leg = ax.legend(handles=legend_handles, loc="lower right", ncol=2, fontsize=7.6, frameon=True, facecolor="white", framealpha=0.96, edgecolor="#94A3B8")
    leg.set_zorder(25)

    fig.suptitle(title, fontsize=15, fontweight="bold", color="#111827", y=0.975)
    ax.set_title(subtitle, fontsize=9.8, color="#374151", pad=10)
    plt.tight_layout(rect=[0, 0, 1, 0.955])
    fig.savefig(out_path, dpi=200)
    plt.close(fig)
    print(f"Saved {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)")


def main() -> None:
    osm, arb, bld, rix = load_data()
    render_map(
        osm, arb, bld, rix,
        xlim=(-1500, 1900),
        ylim=(-1250, 1200),
        title="Purdue Campus Environment Data Pack — Full Campus Coverage Diagnostic (8.33 km²)",
        subtitle=(
            f"OSM Ways: {osm['counts']['total_ways_extracted']:,} ({osm['counts']['roads']:,} roads, {osm['counts']['walkways']:,} walks) · "
            f"Arboretum: {arb['counts']['plants_in_campus_bbox']:,} plants + {arb['counts']['mass_plantings_in_campus_bbox']:,} beds · "
            f"Active Bldg Masks: {bld['counts']['active_buildings_in_campus_bounds']:,} in bbox ({bld['counts']['active_buildings_total']:,} total) · "
            f"Intersections: {rix['counts']['total_intersections']:,}"
        ),
        out_path=OUT_DIR / "campus_coverage_diagnostic_map.png",
        zoom_mode=False,
    )
    render_map(
        osm, arb, bld, rix,
        xlim=(-720, 320),
        ylim=(-400, 410),
        title="Purdue Campus Environment Data Pack — Tier 1 Hero Core Precincts Closeup",
        subtitle="Centennial/WALC · Engineering Mall · Memorial Mall/PMU · Third Street Promenade (Exact GIS Building Polygons, Arboretum Trees & Stitch Anchors)",
        out_path=OUT_DIR / "hero_core_diagnostic_map.png",
        zoom_mode=True,
    )


if __name__ == "__main__":
    main()

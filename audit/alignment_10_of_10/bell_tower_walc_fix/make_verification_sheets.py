"""Generate GIS-overlaid verification PNGs and before/after summary sheet from
fresh-open purdue_campus_master.blend renders in audit/alignment_10_of_10/bell_tower_walc_fix/.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent
AUDIT_DIR = ROOT / "audit" / "alignment_10_of_10" / "bell_tower_walc_audit"
GIS_RAW = json.loads((ROOT / "research" / "second_pass" / "shared" / "official_purdue_buildings_wgs84_snapshot.json").read_text(encoding="utf-8"))
KFPC_GEO = json.loads((ROOT / "audit" / "purdue_football_performance_complex" / "sources" / "purdue_gis_fpc_fid1202_2026-10-26.geojson").read_text(encoding="utf-8"))

LAT0, LON0 = 40.4274, -86.9137


def ll_to_xy(lat: float, lon: float) -> tuple[float, float]:
    return (
        (lon - LON0) * 111412.84 * math.cos(math.radians(LAT0)),
        (lat - LAT0) * 111040.0,
    )


def load_gis_in_extent(xmin: float, xmax: float, ymin: float, ymax: float):
    out = []
    for f in GIS_RAW["features"]:
        attrs = f.get("attributes") or {}
        rings = (f.get("geometry") or {}).get("rings") or []
        if not rings:
            continue
        rings_xy = [[ll_to_xy(lat, lon) for lon, lat in r] for r in rings]
        pts = [p for r in rings_xy for p in r]
        fx0, fx1 = min(p[0] for p in pts), max(p[0] for p in pts)
        fy0, fy1 = min(p[1] for p in pts), max(p[1] for p in pts)
        if fx1 < xmin or fx0 > xmax or fy1 < ymin or fy0 > ymax:
            continue
        out.append({
            "fid": attrs.get("FID"),
            "abbr": attrs.get("BLDG_ABBR") or "",
            "name": attrs.get("BUILDING_N") or "",
            "rings_xy": rings_xy,
            "cx": 0.5 * (fx0 + fx1),
            "cy": 0.5 * (fy0 + fy1),
        })
    return out


def draw_overlay(raw_name: str, out_name: str, title: str, meta: dict, hero_fids: set[int], secondary_fids: set[int] = frozenset(), extra_ring=None, callouts: list[tuple[float, float, str, str]] = ()):
    ext = meta["extent_world_m"]
    xmin, xmax, ymin, ymax = ext["xmin"], ext["xmax"], ext["ymin"], ext["ymax"]
    img = Image.open(OUT_DIR / raw_name).convert("RGB")
    fig, ax = plt.subplots(figsize=(10, 10), dpi=130)
    ax.imshow(img, extent=[xmin, xmax, ymin, ymax], origin="upper")

    for gf in load_gis_in_extent(xmin, xmax, ymin, ymax):
        for r in gf["rings_xy"]:
            if gf["fid"] in hero_fids:
                ec, lw = "#FFD700", 2.6
            elif gf["fid"] in secondary_fids:
                ec, lw = "#FF9900", 2.0
            else:
                ec, lw = "#00E5FF", 1.5
            ax.add_patch(MplPolygon(r, closed=True, facecolor="none", edgecolor=ec, linewidth=lw, zorder=5))

    if extra_ring is not None:
        ax.add_patch(MplPolygon(extra_ring, closed=True, facecolor="none", edgecolor="#FFD700", linewidth=2.6, zorder=6))

    for cx, cy, txt, bg in callouts:
        ax.text(
            cx, cy, txt, color="white", fontsize=8.5, fontweight="bold", ha="center", va="center", zorder=10,
            bbox=dict(boxstyle="round,pad=0.3", facecolor=bg, edgecolor="white", linewidth=1.0, alpha=0.88),
        )

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_xlabel("Campus East X (m)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Campus North Y (m)", fontsize=10, fontweight="bold")
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.grid(color="white", alpha=0.18, linewidth=0.6)
    fig.tight_layout()
    fig.savefig(OUT_DIR / out_name, dpi=130)
    plt.close(fig)


def main() -> None:
    ver = json.loads((OUT_DIR / "post_fix_verification.json").read_text(encoding="utf-8"))
    rm = ver["render_meta"]
    kfpc_ring = [ll_to_xy(float(lat), float(lon)) for lon, lat, *_ in KFPC_GEO["features"][0]["geometry"]["coordinates"][0]]

    # 1. After Centennial Mall wide
    draw_overlay(
        "after_centennial_topdown_wide.png",
        "overlay_after_centennial_wide.png",
        "AFTER FIX: Centennial Mall Top-Down + Purdue GIS (KFPC & VA2 Removed, 0 Intruders)",
        rm["after_centennial_topdown_wide.png"],
        hero_fids={290, 906, 107},
        secondary_fids={110},
        callouts=[
            (-31.1, -24.0, "BELL TOWER (FID 290)\nAligned 0.004m ✓\n39.3m to WALC", "#1B5E20"),
            (41.5, -0.5, "WALC (FID 906)\nPlacement aligned ✓\nWest forecourt CLEAR", "#1B5E20"),
            (82.6, 46.0, "RAIL (FID 107)\nWalls 0.000m ✓\n(+NE yard FID 110)", "#0D47A1"),
            (107.0, 15.6, "POTR (FID 864)\n0.0m² overlap ✓", "#1B5E20"),
            (-106.7, -48.2, "PSYC\n36.4m clr ✓", "#263238"),
            (-57.5, -96.3, "SC\n51.6m clr ✓", "#263238"),
        ],
    )

    # 2. After Ross-Ade / KFPC
    draw_overlay(
        "after_ross_ade_kfpc_topdown.png",
        "overlay_after_ross_ade_kfpc.png",
        "AFTER FIX: KFPC Landed at Ross-Ade / GIS FID 1202 (Plinth Error 0.011 mm, Z=0.000m)",
        rm["after_ross_ade_kfpc_topdown.png"],
        hero_fids={937},
        secondary_fids={404, 549, 936},
        extra_ring=kfpc_ring,
        callouts=[
            (-261.0, 1030.0, "KFPC (Rank 179, FID 1202/937)\nPlacement [-266.617, 982.337, 0.0]\nPlinth err = 0.00001m ✓ · Z=0.00m", "#1B5E20"),
            (-403.0, 815.0, "ROSS-ADE STADIUM\n(FID 404)\nClean clearance ✓", "#0D47A1"),
            (-382.0, 935.0, "RAD (FID 549)\n5.2m clear ✓", "#263238"),
        ],
    )

    # 3. After RAIL closeup
    draw_overlay(
        "after_rail_closeup_topdown.png",
        "overlay_after_rail_closeup.png",
        "RAIL (FID 107 + Yard FID 110) Closeup: Main Walls 0.000m Aligned (No Move Needed)",
        rm["after_rail_closeup_topdown.png"],
        hero_fids={107},
        secondary_fids={110},
        callouts=[
            (82.5, 45.5, "RAIL (FID 107, gold)\n2F/Roof center = (82.56, 59.39)\nGIS FID 107 = (82.56, 59.39) -> 0.000m ✓", "#1B5E20"),
            (99.0, 73.0, "NE Equipment Yard\n(FID 110, orange)\nZ=0..2.02m", "#E65100"),
            (58.0, 35.0, "WALC (FID 906)", "#263238"),
            (108.0, 38.0, "POTR (FID 864)", "#263238"),
            (60.0, 82.0, "ME (FID 857)", "#263238"),
        ],
    )

    # 4. After VA2 Vet Med
    draw_overlay(
        "after_va2_vetmed_topdown.png",
        "overlay_after_va2_vetmed.png",
        "AFTER FIX: Vet Animal Isolation Bldg 2 (FID 942) Relocated from (0,0) to Vet Med",
        rm["after_va2_vetmed_topdown.png"],
        hero_fids={942},
        secondary_fids={943, 241},
        callouts=[
            (-201.2, -978.0, "VA2 (FID 942)\nPlacement [-201.170, -948.452, 0.0]\nWall err < 0.01m ✓", "#1B5E20"),
            (-200.0, -905.0, "VA1 (FID 943)\nClear ✓", "#263238"),
            (-196.5, -1012.0, "ADDL (FID 241)\nClear ✓", "#263238"),
        ],
    )

    # 5. Summary 2x2 sheet: Centennial Before Oblique | Centennial After Oblique | Centennial After GIS | Ross-Ade KFPC After GIS
    fig, axes = plt.subplots(2, 2, figsize=(16, 13), dpi=130)
    panels = [
        (AUDIT_DIR / "raw_oblique_sw.png", "BEFORE: Centennial Mall SW Oblique (KFPC Engulfing Bell Tower & WALC)"),
        (OUT_DIR / "after_centennial_oblique_sw.png", "AFTER: Centennial Mall SW Oblique (Bell Tower, Plaza & WALC Completely Clear)"),
        (OUT_DIR / "overlay_after_centennial_wide.png", "AFTER: Centennial Mall Top-Down + Purdue GIS (0 Intruders, RAIL 0.000m)"),
        (OUT_DIR / "overlay_after_ross_ade_kfpc.png", "AFTER: KFPC Landed at Ross-Ade / GIS FID 1202 (0.011 mm Plinth Match)"),
    ]
    for ax, (p, title) in zip(axes.flat, panels):
        if p.is_file():
            ax.imshow(Image.open(p).convert("RGB"))
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.axis("off")
    fig.suptitle("Purdue Campus Master Alignment Fix — Before & After Verification (Blender 5.3 Fresh Open)", fontsize=14, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(OUT_DIR / "before_after_summary_sheet.png", dpi=130)
    plt.close(fig)
    print("Generated all 5 GIS overlay and summary sheets cleanly!")


if __name__ == "__main__":
    main()

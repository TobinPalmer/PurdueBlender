"""Generate crisp labeled top-down GIS overlays and annotated oblique comparison sheet
from the fresh-open purdue_campus_master.blend renders and Purdue GIS ground truth.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import Polygon as MplPolygon
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent
INV = json.loads((OUT_DIR / "master_zone_inventory.json").read_text(encoding="utf-8"))
GIS_CHECK = json.loads((OUT_DIR / "gis_cross_check.json").read_text(encoding="utf-8"))
GIS_RAW = json.loads((ROOT / "research" / "second_pass" / "shared" / "official_purdue_buildings_wgs84_snapshot.json").read_text(encoding="utf-8"))

LAT0, LON0 = 40.4274, -86.9137


def ll_to_xy(lat: float, lon: float) -> tuple[float, float]:
    return (
        (lon - LON0) * 111412.84 * math.cos(math.radians(LAT0)),
        (lat - LAT0) * 111040.0,
    )


def load_gis_features_in_extent(xmin: float, xmax: float, ymin: float, ymax: float):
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
            "bbox": (fx0, fx1, fy0, fy1),
        })
    return out


def make_topdown_overlay(raw_name: str, out_name: str, title: str, show_clearances: bool = True):
    meta = INV["render_meta"][raw_name]
    ext = meta["extent_world_m"]
    xmin, xmax, ymin, ymax = ext["xmin"], ext["xmax"], ext["ymin"], ext["ymax"]

    img = Image.open(OUT_DIR / raw_name).convert("RGB")
    fig, ax = plt.subplots(figsize=(12, 12), dpi=130)
    # extent = [left, right, bottom, top] with origin='upper' matches Blender top-down +Y up, +X right
    ax.imshow(img, extent=[xmin, xmax, ymin, ymax], origin="upper")

    # 1. Draw authoritative Purdue GIS polygons in cyan
    gis_feats = load_gis_features_in_extent(xmin, xmax, ymin, ymax)
    for gf in gis_feats:
        for r in gf["rings_xy"]:
            is_hero = gf["fid"] in (290, 906)
            edge_col = "#FFD700" if is_hero else "#00E5FF"
            lw = 2.4 if is_hero else 1.5
            poly = MplPolygon(r, closed=True, facecolor="none", edgecolor=edge_col, linewidth=lw, zorder=5)
            ax.add_patch(poly)

    # 2. Highlight INTRUDER (Placement_massing_purdue_football_performance_complex_f106c29) in bright red hatch
    intruder = next((b for b in INV["zone_buildings"] if b["id"] == "massing_purdue_football_performance_complex_f106c29"), None)
    if intruder:
        bb = intruder["world_bbox_m"]
        ix0, ix1 = bb[0]
        iy0, iy1 = bb[1]
        rect = patches.Rectangle(
            (ix0, iy0), ix1 - ix0, iy1 - iy0,
            linewidth=2.8, edgecolor="#FF2222", facecolor="#FF2222", alpha=0.16,
            linestyle="--", zorder=6
        )
        ax.add_patch(rect)
        rect_border = patches.Rectangle(
            (ix0, iy0), ix1 - ix0, iy1 - iy0,
            linewidth=2.8, edgecolor="#FF1111", facecolor="none",
            linestyle="--", zorder=7
        )
        ax.add_patch(rect_border)
        ax.text(
            -55.0, 12.0,
            "MISPLACED INTRUDER: KFPC (Rank 179)\nPlacement @ (-5.57, 0.00) -> Move to (-261.04, +982.34)\n1,015m off-site · 178.8×54.7m · Swallows Bell Tower & WALC",
            color="white", fontsize=9.0, fontweight="bold", ha="center", va="center", zorder=12,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#CC0000", edgecolor="#FFFF66", linewidth=1.6, alpha=0.92),
        )

    # 3. Label key buildings with status
    check_by_abbr = {}
    for r in GIS_CHECK["buildings"]:
        if r.get("gis_abbr"):
            check_by_abbr[r["gis_abbr"]] = r

    label_offsets = {
        "BELL": (-31.1, -24.5),
        "WALC": (42.0, -3.0),
        "PSYC": (-106.7, -48.3),
        "SC": (-57.5, -96.9),
        "ELLT": (-115.0, 56.0),
        "HOVD": (-62.5, 93.0),
        "WTHR": (51.0, -103.2),
        "ME": (68.0, 102.0),
        "PRCE": (-115.2, -85.3),
        "CL50": (-116.4, -116.7),
        "POTR": (107.0, 15.7),
        "RAIL": (86.0, 58.0),
        "BRWN": (146.0, -90.7),
        "CHAS": (-153.6, 132.2),
        "SCHM": (-127.8, -176.8),
        "DSAI": (-97.9, 175.3),
    }

    for abbr, (lx, ly) in label_offsets.items():
        if not (xmin + 4 <= lx <= xmax - 4 and ymin + 4 <= ly <= ymax - 4):
            continue
        r = check_by_abbr.get(abbr)
        if not r:
            continue
        err = r.get("center_err_m", 0.0)
        if abbr == "BELL":
            txt = "BELL TOWER (FID 290)\nAligned: 0.004m err ✓"
            bg = "#006633"
        elif abbr == "WALC":
            txt = "WALC (FID 906)\nMain walls ~0.2m ✓\n(E overhang +2.7m)"
            bg = "#005577"
        elif abbr == "RAIL":
            txt = f"RAIL (FID 107)\nShifted (+1.9E, +1.4N)"
            bg = "#B35900"
        elif abbr == "ME":
            txt = f"ME (FID 857)\nW/E/N <0.15m · S notch -3.3m"
            bg = "#1B3B2B"
        elif abbr == "ELLT":
            txt = f"ELLT (FID 617)\nWalls OK (+Hovde bridge)"
            bg = "#1B3B2B"
        elif abbr == "WTHR":
            txt = f"WTHR (FID 257)\nWalls OK (+S steps/bridge)"
            bg = "#1B3B2B"
        else:
            txt = f"{abbr}\nerr {err:.2f}m"
            bg = "#1B3B2B" if err < 0.5 else "#664400"

        ax.text(
            lx, ly, txt,
            color="white", fontsize=8.0 if "zoom" not in raw_name else 8.8, fontweight="bold",
            ha="center", va="center", zorder=11,
            bbox=dict(boxstyle="round,pad=0.25", facecolor=bg, edgecolor="white", linewidth=0.9, alpha=0.86),
        )

    # 4. Draw Bell Tower clearance arrows to immediate neighbors (ignoring intruder)
    if show_clearances:
        bx, by = -31.12, -12.98
        arrows = [
            ((12.0, -12.98), "39.3m (GIS 40.0m)", ( -8.0, -16.8)),
            ((-67.8, -32.0), "36.4m (GIS 36.1m)", (-55.0, -29.0)),
            ((-47.0, -68.0), "51.6m (GIS 53.0m)", (-38.0, -48.0)),
        ]
        for (tx, ty), lbl, (mx, my) in arrows:
            if xmin <= tx <= xmax and ymin <= ty <= ymax:
                ax.annotate(
                    "", xy=(tx, ty), xytext=(bx, by),
                    arrowprops=dict(arrowstyle="<->", color="#FFEE33", lw=1.8, shrinkA=6, shrinkB=4),
                    zorder=9,
                )
                ax.text(
                    mx, my, lbl, color="#FFEE33", fontsize=7.8, fontweight="bold", ha="center", va="center", zorder=10,
                    bbox=dict(boxstyle="round,pad=0.18", facecolor="black", edgecolor="#FFEE33", lw=0.8, alpha=0.82),
                )

    # Legend
    legend_handles = [
        patches.Patch(facecolor="none", edgecolor="#FFD700", linewidth=2.4, label="Purdue GIS: Bell Tower (FID 290) & WALC (FID 906)"),
        patches.Patch(facecolor="none", edgecolor="#00E5FF", linewidth=1.6, label="Purdue GIS: Neighboring Building Footprints"),
        patches.Patch(facecolor="#FF2222", alpha=0.25, edgecolor="#FF1111", linestyle="--", linewidth=2.2, label="MISPLACED INTRUDER: KFPC (Rank 179) at (-5.57, 0.00)"),
    ]
    ax.legend(handles=legend_handles, loc="upper right", fontsize=8.5, facecolor="#111111", edgecolor="white", labelcolor="white", framealpha=0.88)

    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_xlabel("Campus East X (m)", fontsize=10, fontweight="bold")
    ax.set_ylabel("Campus North Y (m)", fontsize=10, fontweight="bold")
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.grid(True, color="white", alpha=0.18, linewidth=0.6)
    plt.tight_layout()
    fig.savefig(OUT_DIR / out_name, dpi=130)
    plt.close(fig)
    print(f"Saved {OUT_DIR / out_name}")


def make_summary_sheet():
    img_top = Image.open(OUT_DIR / "overlay_topdown_zoom.png").convert("RGB")
    img_obl = Image.open(OUT_DIR / "raw_oblique_sw.png").convert("RGB")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 9), dpi=120, gridspec_kw={"width_ratios": [1.0, 1.15]})
    fig.patch.set_facecolor("#12161B")

    ax1.imshow(img_top)
    ax1.axis("off")

    ax2.imshow(img_obl)
    ax2.axis("off")
    # Annotate oblique SW render
    W, H = img_obl.size
    ax2.annotate(
        "MISPLACED INTRUDER: KFPC (Rank 179)\nPlacement @ (-5.57, 0.00) -> Move to (-261.04, +982.34)\n1,015m off-site — slammed into Bell Tower & WALC!",
        xy=(W * 0.35, H * 0.56), xytext=(W * 0.03, H * 0.21),
        color="white", fontsize=9.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#CC0000", edgecolor="#FFFF66", lw=1.6, alpha=0.92),
        arrowprops=dict(arrowstyle="->", color="#FFFF66", lw=2.5),
    )
    ax2.annotate(
        "Bell Tower (FID 290)\nAligned to 0.004m ✓",
        xy=(W * 0.42, H * 0.45), xytext=(W * 0.46, H * 0.14),
        color="white", fontsize=9.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#006633", edgecolor="white", lw=1.2, alpha=0.9),
        arrowprops=dict(arrowstyle="->", color="#66FF99", lw=2.2),
    )
    ax2.annotate(
        "WALC (FID 906)\nMain walls aligned ~0.2m ✓\n(Half-buried by KFPC intruder)",
        xy=(W * 0.62, H * 0.46), xytext=(W * 0.68, H * 0.16),
        color="white", fontsize=9.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#005577", edgecolor="white", lw=1.2, alpha=0.9),
        arrowprops=dict(arrowstyle="->", color="#66CCFF", lw=2.2),
    )
    ax2.set_title("Oblique Aerial (SW -> NE) from purdue_campus_master.blend", color="white", fontsize=12, fontweight="bold", pad=8)

    fig.suptitle(
        "Purdue Campus Master Alignment Audit: Bell Tower & WALC Zone — Root Cause Identified",
        color="#FFEE66", fontsize=14.5, fontweight="bold", y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_p = OUT_DIR / "audit_summary_sheet.png"
    fig.savefig(out_p, dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved {out_p}")


if __name__ == "__main__":
    make_topdown_overlay(
        "raw_topdown_wide.png",
        "overlay_topdown_wide.png",
        "Master Wide Top-Down (360m × 360m) + Purdue GIS Footprints — Bell Tower & WALC Zone",
        show_clearances=True,
    )
    make_topdown_overlay(
        "raw_topdown_zoom.png",
        "overlay_topdown_zoom.png",
        "Master Close-Up Top-Down (200m × 200m) + Purdue GIS Footprints — Bell Tower & WALC",
        show_clearances=True,
    )
    make_summary_sheet()

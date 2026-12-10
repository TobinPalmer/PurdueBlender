"""r03 EVID-R2-1: discover & archive a DATED (>= 2015) real street-level reference of the
NORTH elevation of Winifred Parker Hall (north wing face y_local = +47.15, x_local -20.7..+2.05).

Uses the same project-established Street View helpers as fetch_pkrw_sources.py (discover_gsv +
public streetviewpixels thumbnail).  Usage:
    python3 fetch_pkrw_north_r03.py --discover          # list panoramas/dates near the north side
    python3 fetch_pkrw_north_r03.py --save              # save the chosen views to ../sources/
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_pkrw_sources import OX, OY, OUT_DIR, discover_gsv, fetch, world_to_ll  # noqa: E402

# Local-frame probe points around the north wing / Wiley alley / NE + NW corners
PROBES_LOCAL = [
    (-45.0, 50.0), (-35.0, 53.0), (-25.0, 54.0), (-15.0, 54.0), (-5.0, 54.0), (5.0, 54.0),
    (12.0, 50.0), (12.0, 40.0), (14.0, 58.0), (-50.0, 58.0), (-30.0, 58.0), (0.0, 58.0),
    (20.0, 62.0), (-55.0, 45.0),
]

# Chosen captures (filled after --discover): (tag, panoid, pano_lat, pano_lon, date, target_local_xy, fov, pitch)
CHOSEN_FILE = Path(__file__).resolve().parent / "north_r03_choice.json"


def yaw_to(lat, lon, tx_l, ty_l):
    tlat, tlon = world_to_ll(tx_l + OX, ty_l + OY)
    dlon = (tlon - lon) * math.cos(math.radians(tlat))
    dlat = tlat - lat
    return (math.degrees(math.atan2(dlon, dlat)) + 360.0) % 360.0


def ll_to_local(lat, lon):
    from fetch_pkrw_sources import lonlat_to_world
    wx, wy = lonlat_to_world(lon, lat)
    return wx - OX, wy - OY


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--discover", action="store_true")
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--radius", type=int, default=30)
    a = ap.parse_args()
    if a.discover:
        seen = {}
        for (lx, ly) in PROBES_LOCAL:
            lat, lon = world_to_ll(lx + OX, ly + OY)
            try:
                info = discover_gsv(lat, lon, radius=a.radius)
            except Exception as e:
                print(f"probe ({lx},{ly}) err {e}")
                continue
            if not info:
                print(f"probe ({lx},{ly}) -> none")
                continue
            pl = ll_to_local(info["lat"], info["lon"])
            print(f"probe ({lx:6.1f},{ly:6.1f}) -> pano {info['panoid']} date {info['date']} at local ({pl[0]:.1f},{pl[1]:.1f})")
            seen[info["panoid"]] = {**info, "local": [round(pl[0], 2), round(pl[1], 2)]}
        print(json.dumps(seen, indent=1))
        (Path(__file__).resolve().parent / "north_r03_discovery.json").write_text(json.dumps(seen, indent=2))
    if a.save:
        choice = json.loads(CHOSEN_FILE.read_text())
        man_p = OUT_DIR / "gsv_manifest.json"
        man = json.loads(man_p.read_text())
        man = [m for m in man if not m["file"].startswith("sv_08_")]
        for c in choice:
            yaw = yaw_to(c["lat"], c["lon"], *c["target_local"])
            u = (f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid={c['panoid']}"
                 f"&cb_client=maps_sv.tactile&w=1200&h=800&yaw={yaw:.1f}&pitch={-c['pitch']}&thumbfov={c['fov']}")
            jpg = fetch(u, timeout=25)
            (OUT_DIR / c["file"]).write_bytes(jpg)
            man.append({"file": c["file"], "panoid": c["panoid"], "date": c["date"], "lat": c["lat"], "lon": c["lon"],
                        "yaw": round(yaw, 1), "fov": c["fov"], "target_local": c["target_local"],
                        "note": c.get("note", ""), "added_rev": "r03"})
            print(f"saved {c['file']} yaw={yaw:.1f} ({len(jpg)} B)")
        man_p.write_text(json.dumps(man, indent=2))
        entries = []
        for p in sorted(OUT_DIR.rglob("*")):
            if p.is_file() and p.name != "source_index.json":
                entries.append({"file": p.relative_to(OUT_DIR).as_posix(), "bytes": p.stat().st_size,
                                "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
        (OUT_DIR / "source_index.json").write_text(json.dumps({"asset_id": "winifred_parker_hall", "count": len(entries), "files": entries}, indent=2))
        print(f"indexed {len(entries)} sources")


if __name__ == "__main__":
    main()

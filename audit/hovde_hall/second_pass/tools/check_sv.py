"""Compare the Street View camera positions in reference_index.json with their GPS."""
import json, math
U = (-0.6334, 0.7738)
V = (0.7738, 0.6334)


def local_xy(lat, lon):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) + 49.8027
    y = (lat - 40.4274) * 111040 - 78.2442
    return x, y


ri = json.load(open("audit/hovde_hall/second_pass/reference_index.json", encoding="utf-8"))
for e in ri["entries"]:
    if e["id"].startswith("dossier:") and e.get("camera_gps"):
        lat, lon = e["camera_gps"]
        x, y = local_xy(lat, lon)
        u = x * U[0] + y * U[1]
        v = x * V[0] + y * V[1]
        print(e["id"][8:48].ljust(42), "table", e["camera_local_xy"], "gps-local", [round(x, 1), round(y, 1)],
              "gps-uv", [round(u, 1), round(v, 1)], "hd", e.get("heading_deg"), "cap", e.get("captured"))

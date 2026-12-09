import glob, json, os, urllib.request

BID = "massing_house_1089876362_14ecd2c"
SRC_DIR = f"audit/{BID}/second_pass/sources"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# Remove old downward-pitched grass/curb test shots
for p in glob.glob(f"{SRC_DIR}/gsv_hero_*.jpg") + glob.glob(f"{SRC_DIR}/gsv_0*.jpg") + glob.glob(f"{SRC_DIR}/gsv_1*.jpg"):
    os.remove(p)

def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

with open(f"{SRC_DIR}/gsv_panos_discovered.json") as f:
    panos = json.load(f)
pmap = {p["panoid"]: p for p in panos}

# NOTE: In streetviewpixels thumbnail API, NEGATIVE pitch tilts UP toward the hilltop house!
shots = [
    ("8Cpb58_q5b1EiHSTfANlng", "01_west_front_full",      0.0, -10, 38),
    ("8Cpb58_q5b1EiHSTfANlng", "02_west_front_closeup",   0.0, -11, 24),
    ("aC_6ALmzmVMGONrCZda5bQ", "03_sw_oblique_full",      0.0,  -9, 40),
    ("aC_6ALmzmVMGONrCZda5bQ", "04_sw_entry_turret",      1.0,  -9, 24),
    ("FqaNknwYrzlUiw662HwDhA", "05_ssw_south_wing",       0.0,  -8, 36),
    ("lVyQDZANnsUxpSpiie40hQ", "06_ssw_far_south_gable",  0.0,  -8, 32),
    ("XJ3WUHCJMVL0elk68DEq_w", "07_nw_oblique_full",      0.0,  -8, 42),
    ("XJ3WUHCJMVL0elk68DEq_w", "08_nw_gable_turret",     -1.5,  -9, 26),
    ("rUDnnkuDZSDQIO0pJK4_0A", "09_wnw_monument_front",   0.0,  -8, 38),
    ("w9CvqoZpMs3YdGnbXL_Z3A", "10_north_gable_2017",     0.0,  -7, 36),
    ("O4eLo4DlA3iG64UPAFVTGw", "11_east_rear_hill",       0.0,  -6, 40),
]

for pid, tag, dyaw, pitch, fov in shots:
    p = pmap.get(pid)
    if not p:
        continue
    yaw = (p["yaw_to_kdr"] + dyaw) % 360.0
    url = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1200&h=800&pitch={pitch}&panoid={pid}&yaw={yaw:.1f}&thumbfov={fov}"
    fn = f"gsv_{tag}_{p['date']}.jpg"
    try:
        raw = fetch(url)
        with open(f"{SRC_DIR}/{fn}", "wb") as f:
            f.write(raw)
        print(f"SAVED {fn} ({len(raw)} B)")
    except Exception as e:
        print(f"FAIL {fn}: {e}")

# Also copy primary GIS + NPS Photo 37 + 2023 Indiana orthophoto into our second_pass sources!
import shutil
for src, dst in [
    ("audit/kappa_delta_rho/sources/purdue_gis_fid801.geojson", "purdue_gis_fid801.geojson"),
    ("audit/kappa_delta_rho/sources/nps_photo37-071.png", "nps_photo37_june2001.png"),
    ("audit/kappa_delta_rho/sources/nps_photo37-072.png", "nps_photo37_caption.png"),
    ("audit/kappa_delta_rho/sources/indiana_2023_orthophoto_kdr_crop.png", "indiana_2023_orthophoto_kdr_crop.png"),
]:
    if os.path.exists(src):
        shutil.copy2(src, f"{SRC_DIR}/{dst}")
        print(f"COPIED {dst}")

# Extract Hills & Dales NRHP PDF text via pypdf / fitz if available
pdf_path = "audit/kappa_delta_rho/sources/hills_dales_national_register_nomination.pdf"
for mod in ("pypdf", "PyPDF2", "fitz"):
    try:
        if mod == "fitz":
            import fitz
            doc = fitz.open(pdf_path)
            txt = "\n".join(pg.get_text() for pg in doc)
        else:
            m = __import__(mod)
            r = m.PdfReader(pdf_path)
            txt = "\n".join(pg.extract_text() or "" for pg in r.pages)
        lines = txt.splitlines()
        hits = []
        for i, ln in enumerate(lines):
            if any(k in ln.lower() for k in ("1134", "kappa delta rho", "kdr")):
                hits.append("\n".join(lines[max(0, i-3):min(len(lines), i+10)]))
        print(f"PDF ({mod}) hits={len(hits)}")
        for h in hits[:6]:
            print("---\n" + h)
        with open(f"{SRC_DIR}/nrhp_hills_dales_kdr_excerpt.txt", "w") as f:
            f.write("\n\n===\n\n".join(hits))
        break
    except Exception:
        pass

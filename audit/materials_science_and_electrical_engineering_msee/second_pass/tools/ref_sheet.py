"""Builder reference sheet (output stays in the cache because it includes unlicensed images):
M01 centre zoom, M04, EE-dossier Street View east-corner crop, campus-map photo, Esri aerial."""
import sys
from PIL import Image

C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee"
W = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
OUT = C + r"\refs\view\builder_ref_sheet.jpg"
m01 = Image.open(W + r"\research\second_pass\buildings\materials_science_and_electrical_engineering_msee\sources\MSEE_jainrajat11_2007.jpg").convert("RGB")
w, h = m01.size
fx0, fy0, fx1, fy1 = [float(a) for a in (sys.argv[1:5] if len(sys.argv) >= 5 else (0.36, 0.30, 0.64, 0.66))]
crop = m01.crop((int(w * fx0), int(h * fy0), int(w * fx1), int(h * fy1)))
crop = crop.resize((int(crop.width * 2.2), int(crop.height * 2.2)), Image.LANCZOS)
m04 = Image.open(C + r"\refs\M04_VIPER_msee_rear.jpg").convert("RGB")
m04 = m04.resize((int(m04.width * 1.55), int(m04.height * 1.55)), Image.LANCZOS)
sv = Image.open(C + r"\refs\ee_dossier\sv_nw_corner_crop.jpg").convert("RGB")
sv.thumbnail((560, 490))
cm = Image.open(C + r"\refs\gis\campus_map_MSEE.jpg").convert("RGB")
cm = cm.resize((int(cm.width * 1.6), int(cm.height * 1.6)), Image.LANCZOS)
ae = Image.open(W + r"\audit\materials_science_and_electrical_engineering_msee\second_pass\sources\esri_aerial_msee_z20.jpg").convert("RGB")
ae.thumbnail((470, 470))
row1 = [crop, m04]
row2 = [sv, cm, ae]
W1 = sum(i.width for i in row1) + 10 * (len(row1) + 1)
W2 = sum(i.width for i in row2) + 10 * (len(row2) + 1)
H1 = max(i.height for i in row1)
H2 = max(i.height for i in row2)
S = Image.new("RGB", (max(W1, W2), H1 + H2 + 30), (30, 30, 30))
x = 10
for i in row1:
    S.paste(i, (x, 10))
    x += i.width + 10
x = 10
for i in row2:
    S.paste(i, (x, H1 + 20))
    x += i.width + 10
S.thumbnail((1600, 1600))
S.save(OUT, quality=86)
print(OUT, S.size)

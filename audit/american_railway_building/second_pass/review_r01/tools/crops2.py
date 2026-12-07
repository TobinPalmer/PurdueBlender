# extra zoom crops for detail checks (date blocks, frieze soldier belts)
import os
from PIL import Image
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building"
S = os.path.join(C, "sources"); OUT = os.path.join(C, "review_r01", "refcrops")
s03 = Image.open(os.path.join(S, "emerg_Rail-Building-1.jpg")).convert("RGB")
s05 = Image.open(os.path.join(S, "spoint_02_8ec4b1_ef4e9508884c44678387f12200a29f47~mv2.jpg")).convert("RGB")
p104 = Image.open(os.path.join(S, "study_idx104_img1_660x758.jpeg")).convert("RGB")
def cz(im, box, s, name):
    c = im.crop(box); c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    c.save(os.path.join(OUT, name + ".jpg"), quality=92); return c.size
print(cz(s03, (262, 240, 372, 330), 6, "s03_leftblock_x6"))
print(cz(s03, (570, 150, 690, 240), 6, "s03_rightblock_x6"))
print(cz(s03, (180, 60, 760, 330), 2.2, "s03_frieze_x2"))
print(cz(s05, (1150, 60, 1800, 420), 2.0, "s05_frieze_cornerB_x2"))
print(cz(p104, (150, 120, 420, 260), 4, "p104_frieze_left_x4"))
print(cz(p104, (380, 150, 660, 330), 4, "p104_frieze_right_x4"))

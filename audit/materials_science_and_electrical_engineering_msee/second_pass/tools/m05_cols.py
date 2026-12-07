from PIL import Image
import numpy as np
im = np.asarray(Image.open(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\refs\M05_DanielKlass_2013_DSC0214.jpg").convert('L')).astype(float)
H,W = im.shape; print(W,H)
# top row band: windows tilt with perspective (left higher). Use a per-column window search: for each column x, check fraction of dark pixels in y-range [y_top(x), y_bot(x)]
# Estimate band from 1600-scaled observations: left (x=243) y=330-355 ; right (x=1113) y=373-392 -> scale 1.5625
def yr(x):
    x16 = x/1.5625
    t = (x16-243)/(1113-243)
    y0 = 328 + t*(372-328); y1 = 356 + t*(393-356)
    return int(y0*1.5625), int(y1*1.5625)
dark = []
for x in range(W):
    y0,y1 = yr(x)
    col = im[y0:y1, x]
    dark.append((col < 75).mean())
dark = np.array(dark)
on = dark > 0.5
runs=[]; i=0
while i<W:
    if on[i]:
        j=i
        while j<W and on[j]: j+=1
        if j-i>=8: runs.append((i,j-1))
        i=j
    else: i+=1
print(len(runs)); print([((a+b)/2, b-a+1) for a,b in runs])

from PIL import Image
import numpy as np
im = np.asarray(Image.open(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\refs\commons2000\thumb_Material_Science_and_Electrical_Engineering_Building__Purdue_University__2007__j.jpg").convert('RGB')).astype(float)
H,W,_ = im.shape
print(W,H)
def runs(y0,y1,thr=0.0):
    band = im[y0:y1]
    r,g,b = band[...,0],band[...,1],band[...,2]
    m = ((b > r+5) & (r < 90)).mean(axis=0)  # navy glass
    on = m > 0.35
    out=[]; i=0
    while i<W:
        if on[i]:
            j=i
            while j<W and on[j]: j+=1
            if j-i>=4: out.append((i,j-1,(i+j-1)/2))
            i=j
        else: i+=1
    return out
for (y0,y1) in [(296,318),(358,384)]:
    rr = runs(y0,y1)
    print((y0,y1), len(rr)); print([round(c,1) for a,b,c in rr]); print([b-a+1 for a,b,c in rr])
# vertical profile at a window column to get heights: columns of first few windows

"""Trace the 2026 HIKS evacuation plans into wall loops in model metres. usage: python3 trace.py <references dir> walls.json"""
import sys,json,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
d,out=sys.argv[1],sys.argv[2]
def rdp(p,eps):
    if len(p)<3: return p
    a,b=p[0],p[-1]; ab=b-a; L=np.hypot(*ab)
    dist=np.abs(ab[0]*(p[:,1]-a[1])-ab[1]*(p[:,0]-a[0]))/L if L>1e-9 else np.hypot(*(p-a).T)
    i=int(dist.argmax())
    if dist[i]>eps: return np.vstack([rdp(p[:i+1],eps)[:-1],rdp(p[i:],eps)])
    return np.array([a,b])
# coordinates below are in px of the sheet scaled to 1459 wide
S={# basement: sheet scale fixed to the ground sheet by matching 9 structural columns (0.905 x outline fit, shift 0.57, 1.76)
   'b':dict(file='Hicks_Library_floor_plan_2026_01.png',f=lambda u,v:(0.905*(-74+(u-50)/10.45)+0.57, 0.905*(16.5-(v-160)/10.45)+1.76),
        mask=[(48,268,139,308),(1311,466,1404,504),(884,601,930,692),(1046,626,1132,682),(0,140,44,700),(1418,380,1459,520),(590,195,620,235),(865,375,890,415),(700,135,740,180),(0,400,30,450),(1410,400,1459,450)]),
   'g':dict(file='Hicks_Library_floor_plan_2026_02.png',f=lambda u,v:(-66.4+(u-128)/10.54, 15.9-(v-168)/10.54),
        mask=[(0,240,128,300),(126,260,210,295),(1279,439,1459,474),(889,561,933,660),(930,610,1035,740),(538,412,1060,540),(750,296,915,330),
              (540,586,622,640),(1037,586,1118,640),(1000,284,1016,352),(590,140,622,192),(760,355,785,390),(868,355,895,390),(620,195,645,230),(700,135,745,182),(0,395,60,450),(1288,395,1459,445),(1030,655,1050,700)])}
res={}
for k,c in S.items():
    im=Image.open(f"{d}/{c['file']}").convert('RGB'); sc=im.width/1459
    a=np.array(im).astype(int); gray=a.sum(2)/3; red=(a[:,:,0]-a[:,:,1]>80)
    m=(gray<190)&~red
    # room labels are black glyphs, walls are grey hairlines: drop glyph-sized black components
    lab,n=ndimage.label(gray<85,structure=np.ones((3,3)))
    for i,sl in enumerate(ndimage.find_objects(lab)):
        h,w=sl[0].stop-sl[0].start, sl[1].stop-sl[1].start
        long,short=max(h,w),min(h,w)
        if 11<=long<=34 and short<=30 and (lab[sl]==i+1).sum()>0.2*h*w:
            pad=(max(sl[0].start-2,0),sl[0].stop+2,max(sl[1].start-2,0),sl[1].stop+2)
            m[pad[0]:pad[1],pad[2]:pad[3]]=0
    m[:int(120*sc)]=0; m[int(700*sc):]=0
    for x0,y0,x1,y1 in c['mask']: m[int(y0*sc):int(y1*sc),int(x0*sc):int(x1*sc)]=0
    # walls run N-S or E-W: keep straight runs only, which drops the door swing arcs
    m=ndimage.binary_opening(m,np.ones((1,13)))|ndimage.binary_opening(m,np.ones((13,1)))
    m=m|np.roll(m,1,0)|np.roll(m,1,1)   # thicken hairlines
    cs=plt.contourf(m.astype(float),levels=[0.5,2]); loops=[]
    for path in cs.get_paths():
        for L in path.to_polygons(closed_only=True):
            if len(L)<4: continue
            L=np.asarray(L); w,h=np.ptp(L,0)
            column=12<=w<=24 and 12<=h<=24 and abs(w-h)<=3
            if max(w,h)<55 and not column: continue     # lettering
            far=int(np.hypot(*(L-L[0]).T).argmax())
            s=np.vstack([rdp(L[:far+1],1.6)[:-1],rdp(L[far:],1.6)])[:-1]
            if len(s)<3: continue
            loops.append([[round(float(q),3) for q in c['f'](u/sc,v/sc)] for u,v in s])
    plt.clf(); res[k]=loops; print(k,len(loops))
json.dump(res,open(out,'w'))

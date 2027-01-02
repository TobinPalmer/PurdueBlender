"""Trace the 2017 HAAS floor sheets (floors 1-3) into wall loops in model metres. usage: python3 trace.py <references dir> walls.json  (needs pdftoppm)"""
import sys,json,subprocess,tempfile,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image
from scipy import ndimage
d,out=sys.argv[1],sys.argv[2]; tmp=tempfile.mkdtemp()
def rdp(p,eps):
    if len(p)<3: return p
    a,b=p[0],p[-1]; ab=b-a; L=np.hypot(*ab)
    dist=np.abs(ab[0]*(p[:,1]-a[1])-ab[1]*(p[:,0]-a[0]))/L if L>1e-9 else np.hypot(*(p-a).T)
    i=int(dist.argmax())
    if dist[i]>eps: return np.vstack([rdp(p[:i+1],eps)[:-1],rdp(p[i:],eps)])
    return np.array([a,b])
# all boxes are in "view" px: sheet turned north-right, scaled to 1220 px wide
S={'1':dict(pdf='haas-1.pdf',rot=0,box=(272,1028,173,565),inner=[(281,1018,182,554),(537,757,553,628),(507,801,627,716)],
        mask=[(284,300,362,352),(848,182,905,284),(926,228,964,282),(540,566,616,620),(630,620,672,656)]),
   '2':dict(pdf='haas-2.pdf',rot=90,box=(258,1017,176,562),inner=[(266,1008,185,553),(522,748,553,628),(491,786,627,715)],
        mask=[(838,897,200,258),(264,345,303,354),(555,602,563,620),(795,818,398,440)]),
   '3':dict(pdf='haas-3.pdf',rot=0,box=(318,956,219,550),inner=[(328,946,229,540)],mask=[(752,385,792,462)])}
res={}
for k,c in S.items():
    subprocess.run(['pdftoppm','-r','200','-png','-singlefile',f"{d}/{c['pdf']}",f'{tmp}/{k}'],check=True)
    im=Image.open(f'{tmp}/{k}.png').convert('L')
    if c['rot']: im=im.rotate(c['rot'],expand=True)
    sc=im.width/1220
    m=np.array(im)<170
    u0,u1,v0,v1=c['box']
    keep=np.zeros_like(m)   # inside the exterior walls only, so nothing shows behind the windows
    for a,b,e,g in c['inner']: keep[int(e*sc):int(g*sc),int(a*sc):int(b*sc)]=1
    m&=keep
    for x0,y0,x1,y1 in c['mask'] or []: m[int(y0*sc):int(y1*sc),int(x0*sc):int(x1*sc)]=0
    m=ndimage.binary_opening(m,np.ones((1,15)))|ndimage.binary_opening(m,np.ones((15,1)))   # straight walls only
    m=m|np.roll(m,1,0)|np.roll(m,1,1)
    def f(u,v): return (-26.1+(v-v0)/(v1-v0)*28.2, -26.1+(u-u0)/(u1-u0)*53.0)
    cs=plt.contourf(m.astype(float),levels=[0.5,2]); loops=[]
    for path in cs.get_paths():
        for L in path.to_polygons(closed_only=True):
            if len(L)<4: continue
            L=np.asarray(L)
            if max(np.ptp(L,0))<40: continue
            far=int(np.hypot(*(L-L[0]).T).argmax())
            s=np.vstack([rdp(L[:far+1],1.6)[:-1],rdp(L[far:],1.6)])[:-1]
            if len(s)<3: continue
            loops.append([[round(float(q),3) for q in f(u/sc,v/sc)] for u,v in s])
    plt.clf(); res[k]=loops; print(k,len(loops))
    Image.fromarray((~m*255).astype(np.uint8)).resize((1220,int(1220*m.shape[0]/m.shape[1]))).save(f'{tmp}/../haas_mask_{k}.png')
json.dump(res,open(out,'w'))

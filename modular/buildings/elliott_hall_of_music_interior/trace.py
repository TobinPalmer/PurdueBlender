"""Trace wall linework of the Elliott plan sheets into polygons (metres, building frame a,b).
usage: python3 trace.py <dir with h_<sheet>.png at 300 dpi> out.json"""
import sys,json,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
d,out=sys.argv[1],sys.argv[2]
def disk(m,k,op):  # k x k erosion/dilation via integral image
    pad=np.pad(m.astype(np.int32),k,mode='constant'); S=pad.cumsum(0).cumsum(1); S=np.pad(S,((1,0),(1,0)))
    h,w=m.shape; o=k-k//2
    y0=np.arange(h)+o; x0=np.arange(w)+o
    s=S[np.ix_(y0+k,x0+k)]-S[np.ix_(y0,x0+k)]-S[np.ix_(y0+k,x0)]+S[np.ix_(y0,x0)]
    return s>=k*k if op=='e' else s>0
def opening(m,k):
    e=disk(m,k,'e'); dl=disk(e[::-1,::-1],k,'d')[::-1,::-1]; return dl&m
def rdp(p,eps):
    if len(p)<3: return p
    a,b=p[0],p[-1]; ab=b-a; L=np.hypot(*ab)
    dist=np.abs(ab[0]*(p[:,1]-a[1])-ab[1]*(p[:,0]-a[0]))/L if L>1e-9 else np.hypot(*(p-a).T)
    i=int(dist.argmax())
    if dist[i]>eps: return np.vstack([rdp(p[:i+1],eps)[:-1],rdp(p[i:],eps)])
    return np.array([a,b])
# per sheet: display width used when coordinates were read, px->(a,b), opening size, masked boxes (display px)
S={
 'basement':dict(dw=1220,f=lambda u,v:(-30.6+(941-u)/11.75, 2.9+(425-v)/11.75),k=8,clip=(100,0,1200,790),
   mask=[(290,256,376,289),(288,560,376,592),(788,86,826,162),(790,710,826,766),(1114,391,1192,413),(1114,438,1192,460),
         (588,298,616,332),(588,515,616,549),(681,296,712,315),(681,533,712,552),(616,305,747,546),(972,256,1000,292),(972,560,1000,592)]),
 '01':dict(dw=948,f=lambda u,v:(-30.6+(962-v)/10.94, 2.9+(u-475)/10.94),k=8,clip=(95,140,895,1192),
   mask=[(345,165,455,222),(526,165,640,222),(175,238,222,305),(768,238,815,305),(172,590,212,682),(783,590,815,682),
         (180,808,222,842),(770,808,806,842),(462,1128,508,1170),(300,335,690,848),(215,330,770,740),(360,962,600,1072)]),
 '02':dict(dw=1220,f=lambda u,v:(-30.6+(941-u)/11.75, 2.9+(425-v)/11.75),k=8,clip=(140,55,1200,790),
   mask=[(186,80,228,136),(186,708,228,764),(405,80,482,99),(505,80,580,99),(405,743,482,764),(505,743,580,764),
         (786,90,820,120),(786,718,820,752),(224,122,466,718)]),
 '03':dict(dw=1220,f=lambda u,v:(-21+(832-u)/13.3, 2.9+(412-v)/13.3),k=8,clip=(60,0,1200,830),
   mask=[(112,32,162,58),(112,768,162,794),(355,28,422,54),(355,772,422,800),(786,42,824,94),(786,756,824,796)]),
 '04':dict(dw=1220,f=lambda u,v:(-21+(832-u)/13.3, 2.9+(412-v)/13.3),k=8,clip=(60,0,1200,830),mask=[]),
 '05':dict(dw=1220,f=lambda u,v:(-21+(832-u)/13.3, 2.9+(412-v)/13.3),k=8,clip=(60,0,1200,830),mask=[]),
}
res={}
for name,c in S.items():
    im=Image.open(f'{d}/h_{name}.png').convert('L'); sc=im.width/c['dw']
    m=np.array(im)<128
    cl=np.zeros_like(m); x0,y0,x1,y1=[int(v*sc) for v in c['clip']]; cl[y0:y1,x0:x1]=1; m&=cl
    for b in c['mask']:
        x0,y0,x1,y1=[int(v*sc) for v in b]; m[y0:y1,x0:x1]=0
    m=opening(m,c['k'])
    Image.fromarray((~m).astype(np.uint8)*255).resize((1220,int(1220*m.shape[0]/m.shape[1]))).save(f'{d}/w_{name}.png')
    cs=plt.contourf(m.astype(float),levels=[0.5,2])
    polys=[]
    for path in cs.get_paths():
        loops=[]
        for L in path.to_polygons(closed_only=True):
            if len(L)<4: continue
            L=np.asarray(L); far=int(np.hypot(*(L-L[0]).T).argmax())
            s=np.vstack([rdp(L[:far+1],2.0)[:-1],rdp(L[far:],2.0)])[:-1]
            if len(s)<3: continue
            area=0.5*abs(np.dot(s[:,0],np.roll(s[:,1],1))-np.dot(s[:,1],np.roll(s[:,0],1)))
            if area<500: continue
            loops.append([[round(float(q),3) for q in c['f'](u/sc,v/sc)] for u,v in s])
        if loops: polys.append(loops)
    plt.clf(); res[name]=polys
    print(name,len(polys),sum(len(l) for p in polys for l in p))
json.dump(res,open(out,'w'))

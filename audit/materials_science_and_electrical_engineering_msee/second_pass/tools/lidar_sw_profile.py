import numpy as np
d=np.load(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\lidar\msee_lidar_local.npz")
x,y,z,c=d['x'],d['y'],d['z'],d['cls']
U=np.array([-0.632097,0.774889]); V=np.array([0.774889,0.632097])
# shift LiDAR by the measured offset (roof offset +0.76E,-1.25N vs GIS) -> bring LiDAR into GIS frame by subtracting
xs=x-0.76; ys=y+1.25
u=xs*U[0]+ys*U[1]; v=xs*V[0]+ys*V[1]
print('classes', {int(k):int((c==k).sum()) for k in np.unique(c)})
def prof(u0,u1,vs, cls=(2,)):
    out=[]
    for a,b in vs:
        m=(u>=u0)&(u<u1)&(v>=a)&(v<b)&np.isin(c,cls)
        if m.sum()>0: out.append((a,b,int(m.sum()),round(float(np.median(z[m])),2),round(float(z[m].min()),2),round(float(z[m].max()),2)))
        else: out.append((a,b,0))
    return out
vs=[(-19-i,-18-i) for i in range(0,28)]
for (u0,u1) in [(-2,2),(-12,-8),(8,12),(-30,-26),(26,30)]:
    print('SW approach u',u0,u1)
    for r in prof(u0,u1,vs): print('  ',r)

import numpy as np
d=np.load(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\lidar\msee_lidar_local.npz")
x,y,z,c=d['x'],d['y'],d['z'],d['cls']
U=np.array([-0.632097,0.774889]); V=np.array([0.774889,0.632097])
xs=x-0.76; ys=y+1.25
u=xs*U[0]+ys*U[1]; v=xs*V[0]+ys*V[1]
us=np.arange(-10,10.1,2.0); vs=np.arange(-26,-15.9,1.0)
print('cols u:', ' '.join(f'{a:6.0f}' for a in us))
for vv in vs[::-1]:
    row=[]
    for uu in us:
        m=(abs(u-uu)<1.0)&(abs(v-vv)<0.5)
        row.append(f'{np.median(z[m]):6.2f}' if m.sum() else '   -  ')
    print(f'v={vv:5.1f}', ' '.join(row))
print('class2 only')
for vv in vs[::-1]:
    row=[]
    for uu in us:
        m=(abs(u-uu)<1.0)&(abs(v-vv)<0.5)&(c==2)
        row.append(f'{np.median(z[m]):6.2f}' if m.sum() else '   -  ')
    print(f'v={vv:5.1f}', ' '.join(row))
# NE side and ends ground at wall
for name,(ua,ub,va,vb) in {'NE_wall_band v18-21':(-30,30,18,21),'NE far v24-34':(-30,30,24,34),'NW_end u38-41':(38,41,-12,12),'SE_end u-41..-38':(-41,-38,-12,12),'NW far u44-54':(44,54,-12,12),'SE far u-54..-44':(-54,-44,-12,12)}.items():
    m=(u>=ua)&(u<ub)&(v>=va)&(v<vb)&(c==2)
    print(name, int(m.sum()), np.round(np.percentile(z[m],[10,50,90]),2) if m.sum() else None)

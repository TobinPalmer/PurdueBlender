import json,numpy as np
from shapely import polygons,points
from shapely.strtree import STRtree
p='tmp/master_bottom10_20261211/'
si=json.load(open(p+'stage-site_triangles_index.json')); data=np.load(p+'stage-site_triangles.npz')
for rank in (192,196,198):
 row=next(x for x in si['objects'] if x['name'].startswith('Campus_Terrain_Subgrade') if rank==192) if rank==192 else next(x for x in si['objects'] if x['name'].startswith(f'SiteGround_{rank}'))
 t=data[row['id']].astype(float); a=t[:,1,:2]-t[:,0,:2]; b=t[:,2,:2]-t[:,0,:2]; t=t[np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1e-8]; tree=STRtree(polygons(t[:,:,:2]));
 mats=json.load(open(p+f'{rank}-by-material.json')); m=np.load(p+f'{rank}-by-material.npz')
 names={192:['Samara_Driveway_Brick_Paver','Samara_Cherokee_Concrete','Samara_Philippine_Mahogany'],196:['Ext_Patio_Concrete','Ext_Limestone_Trim','Ext_Roof_TPO_White'],198:['RLC_Concrete','RLC_Brick_Exterior','RLC_White_Soffit']}[rank]
 for name in names:
  records=[x for x in mats if x['material']==name and (name!='Samara_Philippine_Mahogany' or 'Roofs' in x['object']) and (name!='Ext_Limestone_Trim' or x['object']=='FW_Exterior_Walls')]
  tri=np.concatenate([m[x['id']] for x in records]); tri=tri[tri[:,:,2].min(axis=1)<(100 if 'Roof' in name or 'Soffit' in name or name=='Samara_Philippine_Mahogany' else .2)]
  pts=np.concatenate([tri.reshape(-1,3),tri.mean(axis=1)]); idx=tree.query(points(pts[:,:2]),predicate='intersects'); q=pts[idx[0]]; tt=t[idx[1]]; A=tt[:,1,:2]-tt[:,0,:2]; B=tt[:,2,:2]-tt[:,0,:2]; C=q[:,:2]-tt[:,0,:2]; det=A[:,0]*B[:,1]-A[:,1]*B[:,0]; u=(C[:,0]*B[:,1]-C[:,1]*B[:,0])/det; v=(A[:,0]*C[:,1]-A[:,1]*C[:,0])/det; ground=tt[:,0,2]+u*(tt[:,1,2]-tt[:,0,2])+v*(tt[:,2,2]-tt[:,0,2]); gap=q[:,2]-ground
  print(rank,name,'sample_count',len(gap),'gap_min_max',round(gap.min(),4),round(gap.max(),4),'mostnegative point',np.round(q[gap.argmin()],3).tolist())
 # edge elevations
 if rank!=192:
  verts=np.unique(t.reshape(-1,3),axis=0); x0,y0=verts[:,:2].min(axis=0); x1,y1=verts[:,:2].max(axis=0); edge=verts[(verts[:,0]==x0)|(verts[:,0]==x1)|(verts[:,1]==y0)|(verts[:,1]==y1)];print(rank,'edge z range',edge[:,2].min(),edge[:,2].max())

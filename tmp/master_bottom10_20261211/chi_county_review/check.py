import json, numpy as np, cv2, sys
from pathlib import Path
sys.path.insert(0,'tmp/master_bottom10_20261211/lidar_regrade_c/deps')
sys.path.insert(0,'tmp/master_bottom10_20261211/regrade_a/lib')
from scipy.spatial import cKDTree
from shapely import polygons,union_all
p=Path('tmp/master_bottom10_20261211'); out=p/'chi_county_review'
a=cv2.imread(str(p/'county-ortho/204-county-true-2025.png'),0); b=cv2.resize(cv2.imread(str(p/'204-ortho-2023.png'),0),(1050,1050))
sift=cv2.SIFT_create(nfeatures=10000);ka,da=sift.detectAndCompute(a,None);kb,db=sift.detectAndCompute(b,None)
raw=cv2.BFMatcher().knnMatch(da,db,k=2); pairs=[]
for m,n in raw:
 if m.distance < .9*n.distance:
  x,y=ka[m.queryIdx].pt; u,v=kb[m.trainIdx].pt
  if ((x<350 and 200<y<650) or (220<x<390 and 800<y<1000) or (x>800 and y>730)) and abs(x-u)<50 and abs(y-v)<50:pairs.append([x,y,u,v])
pairs=np.array(pairs);delta=pairs[:,2:]-pairs[:,:2];print('ground sift n',len(pairs),'delta b-a quantiles',np.round(np.percentile(delta,[10,25,50,75,90],axis=0),2));print('pairs',np.round(pairs,1).tolist())
o=json.load(open('modular/manifest.json'))['origin'];e=json.load(open(p/'county-ortho/204-county-true-2025.json'))['extent']
def xy(u,v):return np.array([(e['xmin']+u/1050*(e['xmax']-e['xmin'])-o['lon'])*o['longitude_to_meters'],(e['ymax']-v/1050*(e['ymax']-e['ymin'])-o['lat'])*o['latitude_to_meters']])
def pix(x,y):return [(o['lon']+x/o['longitude_to_meters']-e['xmin'])/(e['xmax']-e['xmin'])*1050,(e['ymax']-o['lat']-y/o['latitude_to_meters'])/(e['ymax']-e['ymin'])*1050]
w=np.load(p/'graded-world_triangles.npz');t=w['175']; ee=t[:,1:,:2]-t[:,:1,:2];t=t[np.abs(np.linalg.det(ee))>.001]; poly=union_all(polygons(t[:,:,:2]));
for geom in getattr(poly,'geoms',[poly]):
 if geom.area>2:print('roof projected polygons area',geom.area,'vertices pixel',np.round([pix(*z) for z in geom.exterior.coords],1).tolist())
cloud=np.load(p/'lidar/204-usgs-2018.npz')['points']; g=cloud[cloud[:,3]==2]; gx=np.column_stack(((g[:,0]-o['lon'])*o['longitude_to_meters'],(g[:,1]-o['lat'])*o['latitude_to_meters']));tree=cKDTree(gx)
for name,uv in [('west parking',(250,570)),('northwest parking',(310,390)),('east open lawn',(700,530)),('south parking',(400,840)),('north walkway',(545,350)),('southwest parking',(220,650)),('north lawn',(470,365)),('west strip',(355,480)),('east patio',(660,550)),('south lawn',(530,685)),('west strip south',(340,575))]:
 ids=tree.query_ball_point(xy(*uv),1.5);z=g[ids,2];print(name,uv,'n',len(z),'z p25 med p75',np.round(np.percentile(z,[25,50,75]),2).tolist() if len(z) else [])

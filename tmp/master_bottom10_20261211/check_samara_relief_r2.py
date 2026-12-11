import json, sys
from pathlib import Path
import numpy as np
from shapely import points, polygons
from shapely.geometry import box
from shapely.strtree import STRtree
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W))
from samara_road_clearance import selected_triangles, planes
sha, prop, data=selected_triangles('samara-relief-r2')
t, shapes=data.pop('Campus_Terrain_Subgrade_Graded'); tp=planes(t); tree=STRtree(shapes)
site=box(*prop['xy_bounds_m']); out={'hash':sha,'site_bounds':prop['xy_bounds_m'],'roads':{}}
for name,(road,rs) in data.items():
 rp=planes(road); bins={k:{'overlap_m2':0.,'buried_m2':0.,'max_above_m':None} for k in ['inside','outside_15m']}
 for ri,ti in zip(*tree.query(rs,predicate='intersects')):
  ov=rs[ri].intersection(shapes[ti]);
  for label,region in [('inside',site),('outside_15m',site.buffer(15,join_style='mitre').difference(site))]:
   g=ov.intersection(region)
   if g.is_empty or g.area<1e-9: continue
   for poly in ([g] if g.geom_type=='Polygon' else getattr(g,'geoms',[])):
    if poly.geom_type!='Polygon' or poly.area<1e-9: continue
    xy=np.asarray(poly.exterior.coords)[:-1]; d=tp[ti]-rp[ri]; h=xy@d[:2]+d[2]; above=[]
    for a,b,ha,hb in zip(xy,np.roll(xy,-1,axis=0),h,np.roll(h,-1)):
     if ha>0.0001: above.append(a)
     if (ha>0.0001)!=(hb>0.0001): above.append(a+(b-a)*(0.0001-ha)/(hb-ha))
    z=bins[label]; z['overlap_m2']+=poly.area; z['buried_m2']+=polygons([above])[0].area if len(above)>=3 else 0; z['max_above_m']=max(z['max_above_m'] if z['max_above_m'] is not None else -1e9,float(h.max()))
 out['roads'][name]=bins
controls=json.loads((W/'lidar/site-height-controls.json').read_text())['192']['ground_controls']; out['controls']={}
for name,rows in controls.items():
 vals=[]
 for row in rows:
  xy=np.array(row['xy_m']); ids=tree.query(points([xy]),predicate='intersects')[1]; zz=(tp[ids,:2]@xy+tp[ids,2]).tolist(); vals.append({'xy':xy.tolist(),'lidar_median':row['z_p05_p25_median_p75_p95_m'][2],'terrain_z':max(zz) if zz else None})
 out['controls'][name]=vals
(W/'samara-relief-r2-geometry.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))

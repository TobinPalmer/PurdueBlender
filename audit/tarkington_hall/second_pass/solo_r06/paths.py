"""Check unobstructed straight segments in the saved file, with no edits."""
from pathlib import Path
from mathutils import Vector
import bpy, json, sys, hashlib
src=Path(sys.argv[-1]).resolve()
sha=lambda:hashlib.sha256(src.read_bytes()).hexdigest()
digest=sha()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
scene=bpy.context.scene
deps=bpy.context.evaluated_depsgraph_get()
report={'sha256':digest,'paths':[]}
def segment(name,start,end,floor):
 a,b=Vector(start),Vector(end)
 d=b-a
 side=Vector((-d.y,d.x)).normalized()
 hits=[]
 for offset in [-.25,0,.25]:
  p=a+offset*side
  for height in [.18,.97,1.87]:
   hit,point,normal,idx,obj,mx=scene.ray_cast(deps,Vector((*p,floor+height)),Vector((*d.normalized(),0)),distance=d.length)
   if hit:hits.append([obj.name,[round(v,3) for v in point]])
 report['paths'].append(dict(name=name,start=start,end=end,floor=floor,hits=hits))
 if hits:print(name,hits[:2])
for wing,c,sg,doors in [('West',-39.73,-1,[(-47.73,-33.775),(-46.74,10.57),(-47.57,54.92)]),('East',34,1,[(41.84,-33.94),(41.01,10.41),(42,54.76)])]:
 for f in [1.65,4.45,7.25]:
  north=-40.565 if sg<0 else 35.005
  segment(wing+' corridor',(c,-40),(c,46),f)
  segment(wing+' transition',(c,46),(north,49),f)
  segment(wing+' north corridor',(north,49),(north,62.8),f)
  for x,y in doors:
   axis=y+1.18
   segment(wing+' landing aisle',(north if y>50 else c,axis),(x-sg*.93,axis),f)
   segment(wing+' turning space',(x-sg*.93,axis),(x-sg*.93,y),f)
   if f==1.65:segment(wing+' vestibule',(x-sg*.93,y),(x-sg*.23,y),f)
 for y in [-4.7,25.575]:
  segment(wing+' commons link',(c,y),(-19.89 if sg==-1 else 14.31,y),1.65)
segment('Wiley link',(-39.73,-40),(-39.73,-53.82),1.65)
segment('Commons spine',(-3.31,-4.78),(-3.31,16.78),1.65)
report['checks']=9*len(report['paths'])
report['blocked']=sum(len(v['hits']) for v in report['paths'])
assert digest==sha()
print('RAYS',report['checks'],'BLOCKED',report['blocked'])
src.with_suffix('.paths.json').write_text(json.dumps(report,indent=2))
assert report['blocked']==0,report['blocked']

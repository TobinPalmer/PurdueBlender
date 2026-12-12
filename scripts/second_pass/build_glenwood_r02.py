from pathlib import Path as _Path
import os as _os
_repo = _Path(__file__).resolve().parents[1]
import bpy, math, os
from mathutils import Vector
from pathlib import Path
root=Path(str(_repo / '')); asset=root/'modular/buildings/massing_house_301841249_f827941.blend'
bpy.ops.wm.open_mainfile(filepath=_os.environ['PURDUE_BASELINE'])
col=bpy.data.collections['Asset_massing_house_301841249_f827941']
for ob in list(col.objects): bpy.data.objects.remove(ob, do_unlink=True)
scene=bpy.context.scene
origin=(-299.798,221.788); a=math.radians(-1.65)
def xyz(u,v,z): return (origin[0]+u*math.cos(a)-v*math.sin(a),origin[1]+u*math.sin(a)+v*math.cos(a),z)
def mat(n,c,rough=.75,metal=0):
 m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; return m
white=mat('R02 painted white trim',(.82,.81,.77)); siding=mat('R02 warm white lap siding',(.72,.72,.68)); roof=mat('R02 weathered charcoal roof',(.13,.125,.115)); dark=mat('R02 black shutters and rail',(.025,.029,.028)); glass=mat('R02 reflective window glass',(.12,.18,.19),.22); brick=mat('R02 red brown foundation',(.24,.095,.07)); oak=mat('R02 honey oak',(.36,.19,.09)); walnut=mat('R02 dark walnut',(.10,.055,.035)); plaster=mat('R02 warm interior plaster',(.69,.67,.60)); gray=mat('R02 parlor gray',(.42,.45,.46)); steel=mat('R02 steel',(.48,.5,.51),.33,.75); tile=mat('R02 pale tile',(.60,.57,.50))
# Parenting at world origin preserves campus coordinates.
anchor=bpy.data.objects.new('AssetRoot',None); col.objects.link(anchor)
def box(n,u,v,z,du,dv,dz,m):
 pts=[(u+x*du/2,v+y*dv/2,z+w*dz/2) for x,y,w in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 return mesh(n,pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def mesh(n,pts,faces,m):
 me=bpy.data.meshes.new(n); me.from_pydata([xyz(*p) for p in pts],[],faces); me.update(); ob=bpy.data.objects.new(n,me); col.objects.link(ob); ob.data.materials.append(m); ob.parent=anchor; return ob
def beam(n,p,q,width,m):
 p,q=Vector(xyz(*p)),Vector(xyz(*q)); direction=q-p
 me=bpy.data.meshes.new(n); w=width/2; h=direction.length/2
 me.from_pydata([(-w,-w,-h),(w,-w,-h),(w,w,-h),(-w,w,-h),(-w,-w,h),(w,-w,h),(w,w,h),(-w,w,h)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 ob=bpy.data.objects.new(n,me);col.objects.link(ob);ob.location=(p+q)/2;ob.rotation_euler=direction.to_track_quat('Z','Y').to_euler();ob.data.materials.append(m);ob.parent=anchor
# Wall surfaces built as a gridded mesh around true rectangular openings.
def wall(n,axis,pos,start,end,z0,z1,openings,material,th=.18):
 cuts=sorted(set([start,end]+[q for o in openings for q in (o[0]-o[1]/2,o[0]+o[1]/2)])); zs=sorted(set([z0,z1]+[q for o in openings for q in (o[2],o[3])]))
 for i in range(len(cuts)-1):
  lo,hi=cuts[i:i+2]
  for j in range(len(zs)-1):
   bot,top=zs[j:j+2]; mid=(lo+hi)/2; zm=(bot+top)/2
   if any(abs(mid-c)<w/2-1e-5 and b<zm<t for c,w,b,t in openings): continue
   if axis=='u': box(n,mid,pos,zm,hi-lo,th,top-bot,material)
   else: box(n,pos,mid,zm,th,hi-lo,top-bot,material)
def win(n,axis,pos,c,w,b,t,sh=False,panes=1):
 h=t-b; z=(b+t)/2; d=.07
 def piece(name,at,z,ww,hh,m,depth=d):
  if axis=='u': box(n+name,at,pos,z,ww,depth,hh,m)
  else: box(n+name,pos,at,z,depth,ww,hh,m)
 piece(' glass',c,z,w,h,glass,.04)
 for x in (c-w/2,c+w/2): piece(' jamb',x,z,.09,h+.18,white,.13)
 for zz in (b,t): piece(' sill head',c,zz,w+.16,.10,white,.14)
 piece(' sash rail',c,z,w,.045,white,.11)
 for k in range(1,panes): piece(' mullion',c-w/2+w*k/panes,z,.055,h,white,.12)
 if sh:
  for x in (c-w/2-.23,c+w/2+.23): piece(' shutter',x,z,.34,h+.10,dark,.10)
# Main wall apertures: modeled opening positions are photo-constrained approximations.
south=[(2.64,1.39,1.31,3.11,True,2)]+[(x,1.84,1.31,3.11,True,3) for x in (7.73,10.89,15.48,23.55)]+[(19.98,1.95,.62,3.15,False,1)]+[(x,1.32 if i==0 else .98,4.43,5.98,True,2 if i==0 else 1) for i,x in enumerate((2.64,7.73,10.89,15.48,19.55,23.42))]
north=[(x,1.65 if x in (23.0,19.2) else 1.,1.31,3.11,False,3 if x in (23.,19.2) else 1) for x in (23.,19.2,15.8,12.4,6.8)]+[(9.8,.95,.62,2.72,False,1)]+[(x,1.,4.43,5.98,False,1) for x in (23.,19.2,15.8,12.4,9.8,6.8)]
wall('South siding','u',0,0,25.91,.48,6.5,[x[:4] for x in south],siding);wall('North siding','u',9.69,0,25.91,.48,6.5,[x[:4] for x in north],siding)
west=[(7.3,1.,4.43,5.98,False,1),(4.8,.95,3.52,5.62,False,1)]; east=[(2.55,1.,4.43,5.98,True,1),(6.9,1.,4.43,5.98,True,1)]
wall('West siding','v',0,0,9.69,.48,6.5,[x[:4] for x in west],siding);wall('East main siding','v',25.91,0,9.69,.48,6.5,[x[:4] for x in east]+[(2.66,.92,.62,2.70),(6.81,.92,.62,2.70)],siding)
for n,axis,p,arr in [('S','u',-.105,south),('N','u',9.795,north),('W','v',-.105,west),('E','v',26.015,east)]:
 for i,(c,w,b,t,sh,panes) in enumerate(arr): win(n+str(i),axis,p,c,w,b,t,sh,panes)
for u,v,du,dv in [(12.955,0,25.91,.2),(12.955,9.69,25.91,.2),(0,4.845,.2,9.69),(25.91,4.845,.2,9.69)]: box('Foundation',u,v,.24,du,dv,.48,brick)
# Sunroom is deliberately one story.
for n,axis,pos,start,end,ops in [('Sunroom south','u',.96,25.91,28.73,[(27.35,1.55,1.35,2.75)]),('Sunroom north','u',8.64,25.91,28.73,[(27.3,1.4,1.35,2.75)]),('Sunroom east','v',28.73,.96,8.64,[(2.85,2.5,1.35,2.75),(6.35,2.8,1.35,2.75)])]:
 wall(n,axis,pos,start,end,.48,3.4,ops,siding)
 for i,(c,w,b,t) in enumerate(ops):win(n+str(i),axis,pos+(.11 if n!='Sunroom south' else -.11),c,w,b,t,n=='Sunroom south',3 if axis=='v' else 2)
box('Sunroom foundation',28.73,4.8,.24,.2,7.68,.48,brick)
# Hipped roof planes and east sunroom roof.
mesh('Main hip roof',[(-.45,-.45,6.5),(26.36,-.45,6.5),(26.36,10.14,6.5),(-.45,10.14,6.5),(4.95,4.845,10.02),(20.95,4.845,10.02)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],roof)
mesh('Sunroom hip roof',[(25.9,.55,3.4),(29.15,.55,3.4),(29.15,9.05,3.4),(25.9,9.05,3.4),(25.9,2.,4.4),(25.9,7.6,4.4)],[(0,1,4),(1,2,5,4),(2,3,5)],roof)
for v in (-.43,10.12): box('Main fascia',12.955,v,6.43,26.8,.15,.23,white)
# dormer south box and north long shed
for name,u0,u1,v,back,zbase,ztop,zback in [('South dormer',10.8,16.4,.25,4.2,6.8,9.03,9.93),('North dormer',5.2,21.,9.45,5.,6.8,8.89,10.0)]:
 ops=[(c,1.,7.45,8.75) for c in ((12.15,15.05) if name.startswith('South') else (6.7,8.2,12.1,13.6,18.2,19.6))]
 wall(name,'u',v,u0,u1,zbase,ztop,ops,siding)
 for c,w,b,t in ops:win(name,'u',v+(-.11 if name.startswith('South') else .11),c,w,b,t,name.startswith('South'))
 mesh(name+' roof',[(u0-.15,v,ztop),(u1+.15,v,ztop),(u1+.15,back,zback),(u0-.15,back,zback)],[(0,1,2,3)],roof)
for c in (7.25,19.75):
 # segmental curved dormer roof, glazed rectangular lower opening plus rounded head
 box('Eyebrow face',c,.55,7.65,1.45,.15,1.2,siding);win('Eyebrow','u',.44,c,.72,7.15,8.20,False)
 pts=[]
 for v in (.45,2.1):
  for i in range(13):
   t=math.pi*i/12;pts.append((c+.73*math.cos(t),v,8.04+.70*math.sin(t)))
 mesh('Curved eyebrow roof',pts,[(i,i+1,i+14,i+13) for i in range(12)],roof)
 for i in range(12):
  t=i*math.pi/12;t2=(i+1)*math.pi/12;beam('Eyebrow arch trim',(c+.73*math.cos(t),.38,8.04+.70*math.sin(t)),(c+.73*math.cos(t2),.38,8.04+.70*math.sin(t2)),.09,white)
# West attic dormer and exterior fire escape, constrained by the alley views.
wall('West attic dormer','v',0,2.6,6.7,6.6,8.7,[(4.65,.95,6.6,8.45)],siding)
win('West attic exit','v',-.11,4.65,.95,6.6,8.45,False)
mesh('West dormer hip roof',[(0,2.5,8.7),(0,6.8,8.7),(3.9,4.65,9.85)],[(0,1,2)],roof)
for z in (3.6,6.55):
 box('Fire escape landing',-.8,4.7,z,1.6,4.15,.12,dark)
 for v in (2.65,6.75):box('Fire escape rail post',-1.5,v,z+.53,.07,.07,1.06,dark)
 beam('Fire escape guard',(-1.5,2.65,z+1.05),(-1.5,6.75,z+1.05),.07,dark)
for i in range(12):
 v=2.75+i*.30;z=3.65+i*.24
 box('Fire escape stair tread',-1.4,v,z,1.0,.22,.06,dark)
for v in (2.65,6.75):box('Fire escape support',-1.5,v,3.3,.10,.10,6.6,dark)
# Two chimneys, current portico and steps.
for u,v in [(18.1,5.45),(25.3,4.85)]:box('Brick chimney',u,v,9.7,.72,.8,2.55,brick);box('Chimney cap',u,v,11.,.84,.92,.12,white)
box('Front door',19.98,-.14,1.67,.96,.1,2.1,white)
for j in range(3):
 for i in range(3):box('Door glazed lite',19.66+i*.32,-.21,1.62+j*.29,.23,.03,.22,glass)
for u in (18.69,21.45):box('Portico square column',u,-1.9,2.08,.22,.22,2.95,white);box('Column base',u,-1.9,.68,.4,.4,.16,white)
box('Porch landing',20.07,-1.1,.4,3.35,2.2,.38,tile)
for i in range(3):box('Porch step',20.07,-2.4-i*.35,.3-i*.1,2.6,.4,.2,tile)
mesh('Portico gable',[(18.25,-2.0,3.6),(21.9,-2.,3.6),(20.07,-2.,4.74)],[(0,1,2)],white)
mesh('Portico roof',[(18.18,-2.1,3.6),(20.07,-2.1,4.74),(20.07,.1,4.74),(18.18,.1,3.6),(21.96,-2.1,3.6),(21.96,.1,3.6)],[(0,1,2,3),(1,4,5,2)],roof)
for u in (18.9,21.2):
 for v in (-2.2,-3.1):box('Entry railing post',u,v,.75,.06,.06,1.1,dark)
 beam('Entry handrail',(u,-2.2,1.3),(u,-3.15,.95),.07,dark)
# Interior slabs, partitions and named evidence-based focal details; private layout estimated.
box('First floor oak',12.955,4.845,.58,25.7,9.48,.08,oak);box('Sunroom tile',27.32,4.8,.58,2.7,7.45,.08,tile)
box('Second floor west',8.9,4.845,3.46,17.6,9.4,.12,oak);box('Second floor east',23.1,4.845,3.46,5.5,9.4,.12,oak);box('Second floor stair south',19.3,1.2,3.46,3.2,2.2,.12,oak);box('Second floor stair north',19.3,8.2,3.46,3.2,2.7,.12,oak);box('Attic floor',12.955,4.845,6.4,25.5,9.3,.12,oak)
# Room separators have gaps for circulation.
for u in (5.6,17.6,21.2):
 for v,dv in ((.9,1.8),(6.5,6.0)) if u in (17.6,21.2) else ((1.8,3.6),):box('Estimated first floor partition',u,v,1.92,.12,dv,2.6,plaster)
for u in (5.2,9.1,13.15,17.5,21.3):box('Estimated upper room partition',u,2.05,4.85,.1,3.8,2.6,plaster)
for u in (5.,8.3,11.1,14.1,17.5,21.1):box('Estimated upper room partition',u,7.65,4.85,.1,3.8,2.6,plaster)
# Parlor fireplace and two glazed doors, with room-facing casing.
box('Fireplace breast',25.65,4.75,1.95,.35,1.8,2.66,gray);box('Firebox',25.44,4.75,1.2,.08,.95,1.05,dark)
for v in (4.0,5.5):box('Mantel pilaster',25.37,v,1.34,.16,.16,1.35,white)
box('Mantel shelf',25.35,4.75,2.06,.3,1.85,.16,white)
for v in (2.66,6.81):
 box('French door',25.8,v,1.66,.08,.92,2.08,white)
 for i in range(3):
  for j in range(5):box('French door pane',25.73,v-.3+i*.3,.93+j*.3,.025,.23,.23,glass)
# flight with dark treads and white balusters
for i in range(16):
 v=2.6+i*.27; z=.7+i*.181
 box('Stair tread',19.2,v,z,1.35,.29,.10,walnut)
 for u in (18.57,19.83):box('Stair baluster',u,v,z+.48,.035,.035,.9,white)
for u in (18.57,19.83):beam('Stair handrail',(u,2.6,1.62),(u,6.65,4.33),.08,walnut)
# Dining furniture and kitchen stainless surfaces.
for u in (7.2,10.6,14.0):
 box('Communal dining table',u,3.1,1.38,2.6,1.,.12,oak)
 for du in (-1.05,1.05):
  for dv in (-.36,.36):box('Table leg',u+du,3.1+dv,1.0,.1,.1,.75,oak)
box('Kitchen dish counter',9.,8.8,1.08,4.,.65,.9,steel);box('Kitchen sink',9.,8.77,1.56,1.2,.5,.06,dark)
# attic bunks are schematic, avoiding claim of exact furnishings.
for u in (5.5,9.,12.5,16.,20.):
 for v in (2.7,7.):
  for z in (6.95,7.85):box('Estimated dorm bunk',u,v,z,2.,.9,.1,oak)
  for du in (-.9,.9):
   for dv in (-.4,.4):box('Bunk post',u+du,v+dv,7.35,.07,.07,1.8,walnut)
scene['Glenwood_note']='r02: 2026 exterior reference; interior private partitions and furnishings estimated; no basement.'
bpy.ops.wm.save_as_mainfile(filepath=str(asset))

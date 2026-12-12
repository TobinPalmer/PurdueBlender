import bpy, math, os
from mathutils import Vector
ID='massing_the_moosehead_lounge_f81529e'
root=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../../..'))
out=os.path.join(root,'modular','buildings',ID+'.blend')
audit=os.path.dirname(__file__)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='Building_'+ID
s.unit_settings.system='METRIC'; s['building_id']=ID;s['interior_evidence']='S13 assessor unit mix; partitions and furnishings estimated from adjacent S14/S15 comparables';s['exterior_evidence']='S01/S02 orthophoto and lidar; obscured elevations estimated'
c=bpy.data.collections.new('Asset_'+ID);s.collection.children.link(c)
def mat(n,color):
 m=bpy.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*color,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;return m
siding=mat('Warm painted clapboard',(0.55,.50,.42)); trim=mat('Cream painted trim',(.84,.81,.72)); roof=mat('Charcoal shingles',(.10,.115,.12)); foundation=mat('Foundation',(.35,.34,.31)); glass=mat('Dark window glass',(.075,.12,.14)); wood=mat('Honey oak',(.42,.23,.105)); wall=mat('Interior plaster',(.78,.73,.64)); carpet=mat('Warm taupe carpet',(.43,.37,.32)); white=mat('Porcelain',(.85,.84,.8)); dark=mat('Dark upholstery',(.18,.22,.23)); fabric=mat('Bed linen',(.65,.66,.61)); metal=mat('Dark metal',(.08,.08,.075))
def obj(n,verts,faces,m):
 mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],faces);mesh.update();o=bpy.data.objects.new(n,mesh);c.objects.link(o);o.data.materials.append(m);return o
def box(n,x,y,z,dx,dy,dz,m):
 v=[(x+a*dx/2,y+b*dy/2,z+d*dz/2) for a,b,d in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 return obj(n,v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def gable(n,x0,x1,y0,y1,eave,peak,axis='y'):
 if axis=='y':
  mid=(x0+x1)/2; v=[(x0,y0,eave),(x1,y0,eave),(mid,y0,peak),(x0,y1,eave),(x1,y1,eave),(mid,y1,peak)]
 else:
  mid=(y0+y1)/2; v=[(x0,y0,eave),(x0,y1,eave),(x0,mid,peak),(x1,y0,eave),(x1,y1,eave),(x1,mid,peak)]
 obj(n+' gables',v,[(0,1,2),(3,5,4)],siding);obj(n+' roof',v,[(0,3,5,2),(2,5,4,1)],roof)
def facade(n,axis,coord,start,end,z0,z1,opens):
 # opening tuples center,width,bottom,top; create real voids
 cuts=sorted(set([start,end]+[max(start,min(end,v)) for center,w,b,t in opens for v in (center-w/2,center+w/2)]))
 for a,b in zip(cuts,cuts[1:]):
  mid=(a+b)/2; gaps=[(lo,hi) for cen,w,lo,hi in opens if abs(mid-cen)<w/2-1e-5]
  lo=z0
  for bot,top in sorted(gaps):
   if bot>lo: segment(n,axis,coord,a,b,lo,bot,siding)
   lo=max(lo,top)
  if lo<z1: segment(n,axis,coord,a,b,lo,z1,siding)
 for i,(cen,w,bot,top) in enumerate(opens):
  dep=.13
  if axis=='x':
   box(n+' glazing',coord,cen,(bot+top)/2,dep,w,top-bot,wood if bot < 0.9 else glass)
   for y in (cen-w/2,cen+w/2):box(n+' jamb',coord,y,(bot+top)/2,.19,.09,top-bot+.15,trim)
   for z in (bot,top,(bot+top)/2):box(n+' rail',coord,cen,z,.19,w+.18,.08,trim)
  else:
   box(n+' glazing',cen,coord,(bot+top)/2,w,dep,top-bot,wood if bot < 0.9 else glass)
   for x in (cen-w/2,cen+w/2):box(n+' jamb',x,coord,(bot+top)/2,.09,.19,top-bot+.15,trim)
   for z in (bot,top,(bot+top)/2):box(n+' rail',cen,coord,z,w+.18,.19,.08,trim)
def segment(n,axis,coord,a,b,z0,z1,m):
 if axis=='x': box(n,coord,(a+b)/2,(z0+z1)/2,.16,b-a,z1-z0,m)
 else: box(n,(a+b)/2,coord,(z0+z1)/2,b-a,.16,z1-z0,m)
# Main house: footprint approximates independently mapped OSM rectangle; estimated facade openings.
x0,x1=294.95,308.95;y0,y1=147.88,156.42
box('main foundation',302,152.15,.40,14,8.54,.8,foundation)
facade('west porch facade','x',x0,y0,y1,.8,5.25,[(148.8,.9,.8,2.85),(151.5,.9,.8,2.85),(154.1,1.55,1.35,2.85)])
facade('north facade','y',y1,x0,x1,.8,5.25,[(297.8,1.1,1.35,2.85),(305.8,1.1,1.35,2.85)])
facade('south facade','y',y0,x0,x1,.8,5.25,[(297.8,1.1,1.35,2.85),(305.8,1.1,1.35,2.85),(299.6,.88,4.8,5.25),(304.3,.88,4.8,5.25)])
facade('east main facade','x',x1,y0,y1,.8,5.25,[(155.5,.9,.8,2.85)])
gable('main',294.7,309.2,147.65,156.65,5.25,8.07)
# Glazing on upper gable, on top of gable face
for x in (299.6,304.3):
 box('south upper glass',x,147.60,5.425,.88,.08,1.25,glass)
 for xx in (x-.48,x+.48):box('south upper jamb',xx,147.54,5.425,.09,.10,1.35,trim)
 for z in (4.8,5.42,6.05):box('south upper rail',x,147.54,z,1.05,.1,.08,trim)
# East wing
a,b=308.95,321.65;d,e=146.08,153.05
box('wing slab',315.3,149.565,.075,12.7,6.97,.15,foundation)
facade('wing west end','x',a,d,147.88,.15,2.6,[])
facade('wing south','y',d,a,b,.15,2.6,[(312,1.05,.95,2.15),(318,1.05,.95,2.15)])
facade('wing east','x',b,d,e,.15,2.6,[(149.4,.9,.15,2.2),(151.5,1.0,.95,2.15)])
facade('wing north','y',e,a,b,.15,2.6,[(313,1.0,.95,2.15),(318.7,1.0,.95,2.15)])
gable('east wing',308.8,321.9,145.85,153.3,2.6,3.29,'x')
# porch and stairs
box('porch deck',293.85,152.15,.7,2.2,8.8,.18,wood)
for y in (148.0,150.9,153.6,156.3): box('porch column',292.85,y,1.9,.19,.19,2.4,trim)
obj('porch shed roof',[(292.5,147.5,3.05),(295.1,147.5,4.1),(295.1,156.8,4.1),(292.5,156.8,3.05)],[(0,1,2,3)],roof)
for i in range(5):box('porch step',291.5+i*.28,151.5,.07+i*.135,.35,1.8,.14,wood)
box('east landing',309.55,155.5,.72,1.2,1.35,.16,wood)
for i in range(5):box('east landing step',310.25+i*.25,155.5,.62-i*.13,.3,1.0,.13,wood)
box('chimney',304.4,152.1,7.5,.55,.55,2,foundation)
# modeled dormer volumes on roof, estimated
for side in ('west','east'):
 x=297 if side=='west' else 306.4
 box(side+' dormer',x,152.3,5.55,2.0,3.0,1.1,siding)
 gable(side+' dormer roof',x-1.1,x+1.1,150.7,153.9,6.1,6.65,'x')
# Floors; interior partitions are deliberately schematic
box('main floor',302,152.15,.83,13.8,8.35,.08,carpet)
box('upper floor west',297.65,152.15,3.85,5.1,8.35,.12,wood)
box('upper floor east',305.55,152.15,3.85,6.7,8.35,.12,wood)
box('upper floor south',300.75,149.85,3.85,1.1,3.75,.12,wood)
box('upper floor north',300.75,156.0,3.85,1.1,.6,.12,wood)
box('wing floor',315.3,149.56,.18,12.45,6.7,.06,carpet)
# partition segmented for doors
segment('main unit divider','y',151.1,295,308.9,.85,3.6,wall)
for a,b in [(295,299.0),(299.9,304.4),(305.3,308.8)]:segment('main room partition','x',302,a if False else 151.1,151.2,.8,.8,wall) if False else None
# room walls with openings
for aa,bb in [(147.95,149.2),(150.2,151.05),(151.2,153.1),(154.05,156.3)]:segment('main room divider','x',302,aa,bb,.85,3.6,wall)
for aa,bb in [(146.2,148.3),(149.3,151.0),(152.0,152.95)]:segment('wing partition','x',316,aa,bb,.2,2.5,wall)
for aa,bb in [(309.1,312.4),(313.3,315.9)]:segment('wing bedroom divider','y',149.6,aa,bb,.2,2.5,wall)
for aa,bb in [(148,149.4),(150.3,153.5),(154.4,156.3)]:segment('upper bedroom partition','x',302,aa,bb,3.92,6.1,wall)
# modest furniture with open circulation
for x,y,z in [(297.2,154,.88),(297.3,149.3,.88),(318.6,150.2,.23)]:
 box('sofa base',x,y,z+.38,2.1,.82,.48,dark);box('sofa back',x,y+.33,z+.82,2.1,.18,.65,dark)
 box('coffee table',x+1.6,y-.7,z+.4,1.1,.6,.08,wood)
 for dx in (-.43,.43):
  for dy in (-.22,.22):box('table leg',x+1.6+dx,y-.7+dy,z+.2,.05,.05,.4,wood)
for x,y,z in [(305.7,149,.85),(305.7,154.5,.85),(298.1,149.5,3.92),(305.5,149.5,3.92),(298.1,154.5,3.92),(305.5,154.5,3.92),(312,147.4,.2),(312,151.5,.2)]:
 box('bed frame',x,y,z+.28,1.45,2.05,.35,wood);box('mattress',x,y,z+.52,1.38,1.95,.18,fabric);box('pillow',x,y+.7,z+.66,.8,.4,.12,white)
# kitchens on three portions
for x,y,z in [(306,155.6,.85),(306,150.4,.85),(320,147.0,.2)]:
 box('kitchen cabinet',x,y,z+.45,2.4,.55,.9,wood);box('countertop',x,y,z+.92,2.5,.63,.08,white);box('upper cabinets',x,y,z+1.85,2.4,.32,.65,wood);box('sink',x,y-.04,z+.97,.65,.4,.03,metal)
# Schematic bath fittings; locations inferred from unit program
for x,y,z in [(303.8,153.6,.85),(303.8,148.8,.85),(314.3,148.2,.2),(303.8,153.6,3.92)]:
 box('bath tub',x,y,z+.26,1.55,.7,.52,white);box('vanity',x+1.1,y,z+.42,.6,.5,.84,wood);box('basin',x+1.1,y,z+.86,.45,.38,.05,white);box('toilet',x+1.1,y+1,z+.25,.38,.65,.5,white)
# stairs, exposed representative connection between levels
for i in range(14): box('stair tread',300.8,152.2+i*.26,.85+(i+1)*3/14,.9,.27,.1,wood)
# roof and upper floors are separate objects for reviewer cutaways
s['scope_note']='Floor plan, window patterns and furnishings are inferred; no direct interior photographs. Basement excluded.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=out)
# review cameras outside exported collection
world=bpy.data.worlds.new('Daylight');s.world=world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.7,.75,.8,1);world.node_tree.nodes['Background'].inputs[1].default_value=.8
ld=bpy.data.lights.new('Sun','SUN');lo=bpy.data.objects.new('Sun',ld);s.collection.objects.link(lo);lo.rotation_euler=(.45,-.6,-.4);ld.energy=2
camd=bpy.data.cameras.new('Review');cam=bpy.data.objects.new('Review',camd);s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=24;s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
def view(name,loc,target,ortho):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.type='ORTHO';camd.ortho_scale=ortho;s.render.filepath=os.path.join(audit,name+'.png');bpy.ops.render.render(write_still=True)
view('exterior_sw',(278,132,20),(307,151,3),38)
# roof and upper floor removed only for cutaway render; persisted asset unchanged
for o in c.objects:
 if 'roof' in o.name.lower() or 'gable' in o.name.lower() or o.name.startswith('upper floor') or 'dormer' in o.name.lower():o.hide_render=True
view('interior_cutaway',(280,130,36),(307,151,0),38)

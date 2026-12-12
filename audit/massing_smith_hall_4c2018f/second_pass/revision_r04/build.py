"""Smith Hall R04. Run Blender 5.3 -b asset.blend --python this_script.
Campus XY retained. Sources: research/second_pass/buildings/massing_smith_hall_4c2018f/.
"""
import bpy, math, os
from mathutils import Vector
ID='massing_smith_hall_4c2018f'; C='Asset_'+ID
coll=bpy.data.collections[C]
for o in list(coll.objects): bpy.data.objects.remove(o,do_unlink=True)
root=bpy.data.objects.new('AssetRoot',None); coll.objects.link(root)
for o in list(bpy.data.objects):
    if o.type in {'CAMERA','LIGHT'}: bpy.data.objects.remove(o,do_unlink=True)
bpy.context.preferences.filepaths.save_version=0
mats={}
def mat(name,color,rough=.75,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; mats[name]=m
mat('Red brown brick',(.31,.115,.075)); mat('Buff limestone',(.64,.61,.52)); mat('Bronze frames',(.105,.11,.095),.4,.4); mat('Reflective blue grey glass',(.19,.29,.31),.22,.25); mat('Wing spandrel',(.7,.72,.69)); mat('Terracotta roof',(.45,.21,.145)); mat('Creamery dark roof',(.15,.14,.13)); mat('Membrane roof',(.67,.66,.61)); mat('Interior warm plaster',(.73,.70,.62)); mat('Terrazzo floor',(.43,.43,.39)); mat('Oak',(.38,.20,.095)); mat('Slate',(.11,.13,.14)); mat('Lab blue',(.23,.48,.55)); mat('Chalkboard',(.07,.15,.12)); mat('Seat upholstery',(.22,.12,.10)); mat('Metal',(.17,.18,.17),.4,.5); mat('White',(.83,.82,.75)); mat('Safety orange',(.8,.22,.055))
# Procedural running-bond material remains portable and gives masonry its photographed scale.
brickmat=mats['Red brown brick']; nt=brickmat.node_tree; shader=nt.nodes.get('Principled BSDF')
tex=nt.nodes.new('ShaderNodeTexBrick');tex.offset=0.5;tex.offset_frequency=2
tex.inputs['Color1'].default_value=(.28,.095,.062,1);tex.inputs['Color2'].default_value=(.39,.15,.105,1)
tex.inputs['Mortar'].default_value=(.51,.45,.37,1);tex.inputs['Scale'].default_value=1
tex.inputs['Mortar Size'].default_value=.018;tex.inputs['Brick Width'].default_value=.22;tex.inputs['Row Height'].default_value=.075
geom=nt.nodes.new('ShaderNodeNewGeometry');pos=nt.nodes.new('ShaderNodeSeparateXYZ');normal=nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(geom.outputs['Position'],pos.inputs[0]);nt.links.new(geom.outputs['Normal'],normal.inputs[0])
absx=nt.nodes.new('ShaderNodeMath');absx.operation='ABSOLUTE';nt.links.new(normal.outputs['X'],absx.inputs[0])
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';nt.links.new(absx.outputs[0],mix.inputs[0]);nt.links.new(pos.outputs['X'],mix.inputs[1]);nt.links.new(pos.outputs['Y'],mix.inputs[2])
combine=nt.nodes.new('ShaderNodeCombineXYZ');nt.links.new(mix.outputs[0],combine.inputs['X']);nt.links.new(pos.outputs['Z'],combine.inputs['Y']);nt.links.new(combine.outputs[0],tex.inputs['Vector']);nt.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
V={k:[] for k in mats}; F={k:[] for k in mats}
def mesh(name,vs,fs):
 v=V[name]; f=F[name]; n=len(v); v.extend(vs); f.extend([tuple(n+i for i in face) for face in fs])
def box(name,x,y,z,w,d,h):
 if min(w,d,h)<=0:return
 a=x-w/2;b=x+w/2;c=y-d/2;d0=y+d/2;e=z-h/2;f=z+h/2
 mesh(name,[(a,c,e),(b,c,e),(b,d0,e),(a,d0,e),(a,c,f),(b,c,f),(b,d0,f),(a,d0,f)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def wall(axis,pos,start,end,height,openings=(),thick=.32):
 # Apertures are built into the masonry, preserving actual sight lines.
 cuts=sorted(set([start,end]+[max(start,min(end,q)) for o in openings for q in (o[0],o[1])]))
 def part(a,b,z0,z1):
  if axis=='x': box('Red brown brick',(a+b)/2,pos,(z0+z1)/2,b-a,thick,z1-z0)
  else: box('Red brown brick',pos,(a+b)/2,(z0+z1)/2,thick,b-a,z1-z0)
 for a,b in zip(cuts,cuts[1:]):
  if b-a<.001:continue
  spans=sorted((o[2],o[3]) for o in openings if o[0]< (a+b)/2 <o[1]); z=0
  for low,high in spans:
   if low>z:part(a,b,z,low)
   z=max(z,high)
  if z<height:part(a,b,z,height)
def window(axis,pos,c,width,lo,hi,spandrel=0):
 # Plane, mullions, sill and head; wall aperture accompanies this function.
 z=(lo+hi)/2
 def b(m,along,off,zc,w,dep,h):
  if axis=='x':box(m,along,pos+off,zc,w,dep,h)
  else:box(m,pos+off,along,zc,dep,w,h)
 b('Reflective blue grey glass',c,0,z,width,.045,hi-lo)
 for k in [-1,1]: b('Bronze frames',c+k*(width/2-.035),0,z,.07,.10,hi-lo)
 for zz in (lo,hi,(lo+hi-spandrel)/2):b('Bronze frames',c,0,zz,width,.10,.07)
 b('Bronze frames',c,0,z,.055,.1,hi-lo)
 if spandrel:b('Wing spandrel' if spandrel>.8 else 'Bronze frames',c,0,hi-spandrel/2,width-.1,.085,spandrel)
 b('Buff limestone',c,0,max(.065,lo-.065),width+.16,.42,.13)
def facade(axis,pos,start,end,h,centers,levels,doors=(),extra=()):
 op=list(extra)
 for c in centers:
  for lo,hi,w,sp in levels:op.append((c-w/2,c+w/2,lo,hi));window(axis,pos,c,w,lo,hi,sp)
 for c,w,height in doors:
  op.append((c-w/2,c+w/2,0,height));window(axis,pos,c,w,.08,height,0)
 wall(axis,pos,start,end,h,op)
def hip(x0,x1,y0,y1,eave,ridge,rx0,rx1,ry,material):
 mesh(material,[(x0,y0,eave),(x1,y0,eave),(x1,y1,eave),(x0,y1,eave),(rx0,ry,ridge),(rx1,ry,ridge)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(0,3,2,1)])
# Central 1913 block: S04/S20; 10 regular bays and tripartite central portal.
xs=[-283.37,-280.42,-276.72,-273.77,-270.82,-264.22,-261.27,-258.32,-254.62,-251.67]
facade('x',-411.73,-285.62,-249.24,9.1,xs,[(1.73,4.15,1.55,.68),(5.60,7.98,1.55,0)], [], [(-268.555,-266.305,0,3.55),(-268.855,-266.005,4.89,8.13)])
window('x',-411.73,-267.43,2.85,4.89,8.13)
# Opening for central upper window is built separately in the front wall by removing masonry there.
# Rebuild north facade central segment: the door's opening extends to the large upper window.
# limestone portal / forecourt, matching S04.
for x in (-269.03,-265.83):box('Buff limestone',x,-411.36,2.65,.38,.65,4.25)
box('Buff limestone',-267.43,-411.33,4.32,3.65,.75,.43)
box('Buff limestone',-267.43,-411.29,4.73,3.9,.83,.30)
for x in (-269.8,-265.05):box('Red brown brick',x,-409.85,.56,.36,3.3,1.12);box('Buff limestone',x,-409.85,1.15,.43,3.4,.12)
for z in (1.42,1.68):
 for a,b in [(-285.62,-269.1),(-265.75,-249.24)]:box('Buff limestone',(a+b)/2,-411.70,z,b-a,.42,.1)
for z in (8.63,8.97):box('Buff limestone',-267.43,-411.70,z,36.5,.42,.1)
for x in (-285.3,-278.5,-269.7,-265.1,-256.5,-249.5):box('Red brown brick',x,-411.51,5.0,.45,.25,7.2);box('Buff limestone',x,-411.47,8.4,.65,.40,.45)
# side clerestories and south wall
ys=[-414.2,-417,-419.8,-424.6,-427.4,-430.2]
for x in (-285.62,-249.24):facade('y',x,-432.89,-411.73,9.1,ys,[(6.05,8.13,1.55,0)], extra=[(-423.1,-420.9,0,3.0)])
facade('x',-432.89,-285.62,-249.24,9.1,xs,[(5.60,7.98,1.55,0)], extra=[(-268.5,-266.3,0,3.0)])
hip(-287.12,-247.50,-434.38,-410.85,8.95,14.87,-276,-256.8,-423.13,'Terracotta roof')
for x in (-271.8,-262.3):box('Bronze frames',x,-428.2,12.9,3.8,3.3,.76);box('Membrane roof',x,-428.2,13.31,4,3.5,.15)
# 1950 side wings, U-shaped frontage.
for x0,x1 in [(-305.7,-285.62),(-249.24,-229.44)]:
 xc=(x0+x1)/2; yn=-403.45; ysouth=-439.0
 centers=[x0+2.3+i*3.05 for i in range(5)]
 facade('x',yn,x0,x1,6,centers,[(1.73,4.15,1.65,.95)])
 # outer long facade; auditorium west wall is solid.
 outer=x0 if x0<-280 else x1
 centers2=[] if outer<-280 else [-407,-410,-413,-416,-419,-422,-425,-428,-431,-434,-437]
 facade('y',outer,ysouth,yn,6,centers2,[(1.73,4.15,1.65,.95)])
 facade('y',x1 if outer==x0 else x0,-411.73,yn,6,[-406.2,-409],[(1.73,4.15,1.65,.95)])
 box('Membrane roof',xc,(yn+ysouth)/2,5.50,x1-x0,yn-ysouth,.18)
 for z in (5.65,5.9):box('Buff limestone',xc,yn,z,x1-x0,.42,.13)
# Rear lab bar, single high story per BEP. Closed west, limited openings on east.
facade('y',-307.25,-479.68,-439.0,7.08,[],[])
facade('y',-286.07,-479.68,-439.0,7.08,[-443,-447,-451,-455,-459,-463,-467,-471,-475],[(1.2,3.4,1.6,0)])
facade('x',-479.68,-307.25,-286.07,7.08,[-303,-299,-294,-290],[(1.2,3.4,1.6,0)], [(-296.5,1.8,3.0)])
box('Membrane roof',-296.66,-459.34,6.62,21.18,40.68,.2)
for y in [-445,-448,-451,-454,-457,-460,-463,-466,-469,-472,-475]:
 box('Metal',-297,y,7.45,.45,.45,1.55);box('Metal',-297,y,8.25,.8,.8,.12)
# Creamery and neck.
facade('x',-451.02,-279.04,-256.35,6.0,[],[],[],[(-268.42,-266.58,0,2.85),(-268.42,-266.58,3.5,5.65)])
for x in (-279.04,-256.35):facade('y',x,-451.02,-432.89,6.0,[-448,-444,-440,-436],[(1.3,3.75,1.55,0)])
hip(-279.5,-255.9,-451.5,-438.2,6.0,7.8,-271,-264,-444.8,'Creamery dark roof')
hip(-272.8,-262.3,-451.5,-432.5,6.0,8.3,-267.55,-267.55,-441.7,'Creamery dark roof')
box('Membrane roof',-267.5,-435.7,4.7,16.5,5.6,.15)
# first floor with modest separations for circulation; floors are grouped by wing.
for x,y,w,d in [(-267.43,-422.3,36.0,20.6),(-295.66,-421.2,19.7,35),(-239.3,-421.2,19.3,35),(-296.66,-459,20.8,40),(-267.7,-442,22,17)]:box('Terrazzo floor',x,y,.84,w,d,.22)
# Central second floor leaves stair cutout along west end.
box('Terrazzo floor',-265.1,-422.3,4.74,31.4,20.6,.22)
# Room partitions at corridor edges; openings maintained for entry.
def partition_x(y,x0,x1,doors,z0=0.95,z1=3.65):
 cuts=sorted([x0,x1]+[v for d in doors for v in (d-0.6,d+0.6)])
 for a,b in zip(cuts,cuts[1:]):
  if any(abs((a+b)/2-d)<.59 for d in doors):continue
  box('Interior warm plaster',(a+b)/2,y,(z0+z1)/2,b-a,.16,z1-z0)
for y in (-419.4,-425.1):partition_x(y,-283,-251,[-278,-273,-267,-262,-257])
for x in (-280,-274,-261,-255):
 for y in (-415.6,-429):box('Interior warm plaster',x,y,2.3,.16,7.1,2.7)
# foyer, stairs and lift; actual clear stair connection to second floor.
for i in range(20):box('Slate',-283+2.6*(i/20),-422,1.0+i*.19,1.0,2.0,.15)
box('Metal',-282.5,-423.15,3.1,.08,.08,3.7)
box('Metal',-280.4,-423.15,3.1,.08,.08,3.7)
box('Metal',-281.45,-423.15,3.35,2.2,.08,.08)
# Interior-facing painted wall surfaces.
box('Interior warm plaster',-305.48,-421,3.0,.06,33,4.0)
box('Interior warm plaster',-307.02,-459.3,3.5,.06,40,5.0)
# Auditorium 108: 15 stepped rows, 14 seats except 205-seat abbreviated final row.
for i in range(15):
 x=-304.0+i*.91; z=.99+i*.055
 box('Terrazzo floor',x,-421.5,z,.91,13.8,.16)
 for j in range(14 if i<14 else 9):
  y=-427.8+j*.88+(1.0 if j>=7 else 0)
  box('Seat upholstery',x,y,z+.40,.47,.49,.16);box('Seat upholstery',x-.18,y,z+.75,.12,.49,.70)
  for sy in (-.28,.28):
   box('Metal',x,y+sy,z+.30,.08,.045,.60);box('Oak',x+.03,y+sy,z+.60,.48,.075,.07)
box('Chalkboard',-304.8,-421.5,2.2,.12,6.2,1.5)
# Furnish a classroom, studio, and labs with recognizable equipment.
def desk(x,y,z=1):
 box('Oak',x,y,z+.75,1.45,.68,.12)
 for dx in (-.6,.6):box('Metal',x+dx,y,z+.36,.06,.56,.72)
def chair(x,y,z=1):
 box('Seat upholstery',x,y,z+.45,.45,.45,.10);box('Metal',x,y+.18,z+.75,.45,.07,.65)
# Teaching wall and fitted furniture are placed in room interiors after partitions.
box('Chalkboard',-267,-432.5,2.5,5.5,.08,1.2)
# Second floor rooms and furniture, ceiling is omitted so rooms can be viewed in cutaway.
for y in (-419.4,-425.1):partition_x(y,-279,-251,[-275,-270,-262,-256],4.85,8.2)
for x in (-277,-271,-265,-259,-253):
 for y in (-416,-428):desk(x,y,4.85);chair(x,y+.8,4.85)
# R03: footprint returns and enclosed wing junctions based on registered S17 and S01.
# The 1950 wings close at their southern ends and have short courtyard returns.
facade('x',-439.0,-305.7,-285.62,6,[-302.5,-299.4,-289.0],[(1.73,4.15,1.65,.95)], [(-292.0,1.2,3.0)])
facade('x',-439.0,-249.24,-229.44,6,[-246.2,-243.2,-235.0],[(1.73,4.15,1.65,.95)], [(-240.0,1.4,3.0)])
facade('y',-285.62,-439.0,-432.89,6,[-436],[(1.73,4.15,1.55,.95)])
facade('y',-249.24,-439.0,-432.89,6,[-436],[(1.73,4.15,1.55,.95)])
# East service projection and south entrance porch, approximate stepped plan outlines.
facade('x',-431.5,-229.44,-225.2,5.9,[-227.3],[(1.5,4.05,1.45,.95)])
facade('y',-225.2,-431.5,-412.8,5.9,[-428,-424,-420,-416],[(1.5,4.05,1.45,.95)])
facade('x',-412.8,-229.44,-225.2,5.9,[],[])
box('Membrane roof',-227.3,-422.15,5.48,4.3,18.7,.18)
facade('x',-442.4,-243.5,-235.5,3.15,[],[],[(-239.5,1.8,2.6)])
for x in (-243.5,-235.5):wall('y',x,-442.4,-439,3.15)
box('Membrane roof',-239.5,-440.7,3.2,8.1,3.6,.18)
# 1972 wing offsets and emergency stair at the south end.
facade('x',-483.7,-298,-294.7,4.4,[],[],[(-296.35,1.2,2.5)])
for x in (-298,-294.7):wall('y',x,-483.7,-479.68,4.4)
box('Membrane roof',-296.35,-481.7,4.45,3.4,4.1,.18)
# Roof edge coping, gutters and simple rooftop equipment.
for x0,x1 in [(-305.7,-285.62),(-249.24,-229.44)]:
 for y in (-403.45,-439):box('Buff limestone',(x0+x1)/2,y,6.03,x1-x0,.28,.18)
 for x in (x0,x1):box('Buff limestone',x,-421.2,6.03,.28,35.55,.18)
for x,y,w,d in [(-238,-422,3,2),(-242,-429,2.2,1.4),(-300,-446,2.8,1.8),(-290,-458,2,1.5)]:
 box('Metal',x,y,7.12,w,d,.75);box('Membrane roof',x,y,7.53,w+.2,d+.2,.12)
# Fine standing roof courses provide visible tiled roof scale.
for y in [(-433.9+i*.38) for i in range(59)]:
 # Conform lines to hip slopes; shorten towards the ridge.
 t=min(max((y+434.38)/11.25,0),max((-410.85-y)/11.25,0),1)
 width=39.62-19.2*t; z=9.02+5.92*t
 box('Terracotta roof',-267.31,y,z,width,.035,.035)
# Plan-informed first floor: partition lines have explicit door gaps.
def partition_y(x,y0,y1,doors,z0=.95,z1=3.75):
 cuts=sorted([y0,y1]+[v for d in doors for v in (d-.55,d+.55) if y0<v<y1])
 for a,b in zip(cuts,cuts[1:]):
  if not any(abs((a+b)/2-d)<.54 for d in doors):box('Interior warm plaster',x,(a+b)/2,(z0+z1)/2,.16,b-a,z1-z0)
# East wing central north-south corridor and office suites 127/131/122/123/124.
for x in (-242.7,-240.1):partition_y(x,-438.8,-403.7,[-435.5,-430,-425,-419,-414,-409])
for y in (-409.4,-419,-422,-430.5,-435.5):
 partition_x(y,-249,-242.7,[-246]);partition_x(y,-240.1,-229.7,[-237])
for x in (-246.3,-243.9,-237.8,-235.1,-232.4):partition_y(x,-409.4,-403.7,[])
# West auditorium corridor, offices and service rooms.
for x in (-292.7,-290.3):partition_y(x,-438.8,-403.7,[-435,-430,-425,-419,-414,-409])
for y in (-409.5,-419,-424.5,-430,-435):partition_x(y,-290.3,-285.8,[-288])
for x in (-302,-299,-296):partition_y(x,-409.5,-403.7,[])
# Southwest wing corridor 1H05, laboratories and ancillary rooms 170-183.
for x in (-298.6,-296.1):partition_y(x,-479.4,-439.1,[-476,-470,-464,-458,-452,-446,-441])
for y in (-444,-450,-456,-462,-468,-474):
 partition_x(y,-307,-298.6,[-300]);partition_x(y,-296.1,-286.3,[-294.5])
for x in (-304,-301):partition_y(x,-456,-439.1,[-446,-452])
# Creamery H07 central corridor and rooms 150/151/152/160/160A.
for x in (-270.5,-267.8):partition_y(x,-450.8,-433.0,[-447,-443,-439,-435])
for y in (-446.4,-438.2):
 partition_x(y,-278.8,-270.5,[-272]);partition_x(y,-267.8,-256.6,[-266])
partition_y(-274.5,-446.4,-438.2,[-442])
# Furnishings: counters, sinks, shelving and office workstations, with corridor clear.
for y in (-447,-443,-439,-435):
 for x in (-276,-261):
  box('Lab blue',x,y,1.37,2.4,.7,.85);box('Slate',x,y,1.83,2.45,.75,.10)
  box('Metal',x+.65,y,1.91,.50,.37,.07)
for y in (-476,-470,-464,-458,-452,-446,-441):
 for x in (-304,-291):
  box('Lab blue',x,y,1.37,2.2,.7,.85);box('Slate',x,y,1.83,2.25,.75,.10)
  box('White',x+.4,y,2.25,.45,.35,.7)
for y in (-436,-432,-427,-423,-416,-412,-406):
 for x in (-246,-235):desk(x,y);chair(x,y+.65)
# Door leaves and frame jambs at selected room entries; signs show corridor organization.
for x,y in [(-242.7,-435.5),(-240.1,-430),(-298.6,-470),(-296.1,-458),(-270.5,-443),(-267.8,-447)]:
 box('Oak',x,y+.45,2,.12,.8,2.1);box('Metal',x,y-.54,2,.22,.07,2.15)
# Portal is a deep masonry vestibule with set-back glazed door and stone threshold.
for x in (-268.45,-266.41):box('Red brown brick',x,-412.1,2,.25,1.0,3.6)
box('Slate',-267.43,-412.15,.91,2.1,1.25,.12)
window('x',-412.55,-267.43,1.9,.95,3.35)
for x in (-267.9,-266.95):box('Metal',x,-412.48,1.8,.05,.06,.5)

# S21: two stacked doors between brick piers, infilled side bays, exposed fire stair.
window('x',-451.06,-267.5,1.65,.94,2.75)
box('Bronze frames',-267.5,-451.22,4.50,1.55,.10,2.0)
box('Reflective blue grey glass',-267.5,-451.29,4.65,1.26,.04,1.30)
for x in (-268.65,-266.35): box('Red brown brick',x,-451.25,3.0,.65,.55,6.0)
for x in (-276.9,-272.1,-262.8,-258.0):
 box('Red brown brick',x,-451.21,3.0,.18,.12,5.75)
for x in (-269,-266):
 box('Safety orange',x,-452.25,.66,.16,.16,1.3)
box('Metal',-267.5,-452.0,3.55,2.2,1.7,.16)
for x in (-268.45,-266.55):box('Metal',x,-452.6,2.2,.10,.10,2.7)
# stair rises east toward landing; balusters and sloping handrails follow each side.
for i in range(20):
 x=-276.9+i*.43; z=.10+i*.18
 box('Metal',x,-452.15,z,.45,1.1,.10)
for i in range(11):
 x=-276.9+i*.86;z=.10+i*.36
 for y in (-452.72,-451.59): box('Metal',x,y,z+.55,.055,.055,1.1)
def rail(a,b,r=.045):
 dx=b[0]-a[0];dy=b[1]-a[1];dz=b[2]-a[2];length=math.sqrt(dx*dx+dy*dy+dz*dz)
 # rectangular beam aligned between its endpoints
 mid=tuple((a[i]+b[i])/2 for i in range(3)); direction=Vector((dx,dy,dz)); q=direction.to_track_quat('Z','Y')
 bpy.ops.mesh.primitive_cube_add(size=1,location=mid);o=bpy.context.object;o.name='Fire stair handrail';o.dimensions=(r,r,length);o.rotation_mode='QUATERNION';o.rotation_quaternion=q
 for c in list(o.users_collection):c.objects.unlink(o)
 coll.objects.link(o);o.parent=root;o.data.materials.append(mats['Metal'])
for y in (-452.72,-451.59):rail((-276.9,y,1.15),(-268.73,y,4.59))
for x in (-268.5,-266.5):box('Metal',x,-452.75,4.1,.06,.06,1.1)
box('Metal',-267.5,-452.75,4.65,2.05,.06,.06)
# Source S23 exposed beams and suspended strips in east-wing studio.
for y in (-414,-416.5,-419,-421.5,-424):
 box('White',-235.5,y,4.8,8.4,.26,.38)
 box('White',-235.5,y,4.35,5.8,.18,.11)
 for x in (-237.8,-233.2):box('Metal',x,y,4.58,.035,.035,.45)
# Work surfaces and a meeting table furnish studio / instructional rooms.
box('Oak',-236,-416,1.73,2.2,1.3,.12)
for x in (-237.5,-234.5):
 for y in (-417,-415):chair(x,y)
for y in (-414,-418,-422):
 box('Lab blue',-229.9,y,1.36,.65,2.4,.8);box('Slate',-229.9,y,1.8,.72,2.45,.10)
# Fitted details in representative rooms: S23 studio and S24 teaching lab.
for y in (-473,-467,-461,-455,-449):
 for x in (-304.7,-290.0):
  box('Lab blue',x,y,1.38,2.5,1.0,.85);box('Slate',x,y,1.84,2.6,1.1,.10)
  for dx in (-.75,0,.75):box('Metal',x+dx,y-.51,1.38,.025,.035,.65)
  box('Metal',x+.7,y,1.92,.48,.4,.06)
for y in (-470,-458,-446):
 box('White',-286.8,y,2.0,.85,1.8,2.25);box('Safety orange',-287.25,y,2.55,.07,1.55,.48)
 box('Reflective blue grey glass',-287.25,y,2.0,.07,1.45,.65)
for x in (-276,-273,-262,-259):
 for y in (-416.5,-428):desk(x,y);chair(x,y+.65)
# Corridor trim, room numbers, light strips and radiator profiles.
for y in (-437,-433,-429,-425,-421,-417,-413,-409):
 box('White',-241.4,y,3.62,1.5,.20,.08)
for y in (-477,-471,-465,-459,-453,-447,-441):
 box('White',-297.35,y,3.62,1.5,.20,.08)
for x in (-281,-275,-259,-253):
 box('White',x,-411.98,1.35,1.35,.18,.7)
 for j in range(7):box('Metal',x-.6+j*.2,-412.09,1.35,.035,.05,.60)
# Convert batched meshes to collection.
for name in V:
 if not V[name]:continue
 data=bpy.data.meshes.new(name);data.from_pydata(V[name],[],F[name]);data.materials.append(mats[name]);data.update();o=bpy.data.objects.new(name,data);coll.objects.link(o);o.parent=root
# Stone inscription, positioned on the front face of the lintel.
font=bpy.data.curves.new('SMITH HALL inscription','FONT');font.body='SMITH HALL';font.align_x='CENTER';font.align_y='CENTER';font.size=.35;font.extrude=.002
ins=bpy.data.objects.new('SMITH HALL inscription',font);coll.objects.link(ins);ins.parent=root;ins.location=(-267.43,-410.899,4.32);ins.rotation_euler=(math.pi/2,0,math.pi);font.materials.append(mats['Bronze frames'])
# portable and deterministic saved artifact.
bpy.context.scene.world.color=(.65,.65,.65)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('SAVED',bpy.data.filepath)

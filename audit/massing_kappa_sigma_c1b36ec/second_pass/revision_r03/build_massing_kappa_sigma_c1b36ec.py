import bpy, math, os
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != bpy.context.scene.collection.name: bpy.data.collections.remove(c)
ID='massing_kappa_sigma_c1b36ec'; scene=bpy.context.scene; scene.name='Building_'+ID
coll=bpy.data.collections.new('Asset_'+ID); scene.collection.children.link(coll)
def mat(n,c):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*c,1); m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.75; return m
brick=mat('variegated red brown masonry',(.34,.17,.13)); roof=mat('charcoal slate shingles',(.085,.10,.12)); white=mat('painted ivory trim',(.83,.82,.78)); stucco=mat('cream stucco',(.82,.78,.70)); timber=mat('grey Tudor timbers',(.37,.40,.40)); glass=mat('blue grey glazing',(.22,.32,.36)); stone=mat('buff limestone',(.68,.63,.55)); wood=mat('warm oak',(.36,.19,.08)); dark=mat('dark iron',(.055,.06,.06)); wall=mat('warm plaster',(.69,.66,.61)); carpet=mat('taupe carpet',(.36,.34,.31)); tile=mat('cream tile',(.70,.66,.58)); redtile=mat('quarry tile',(.53,.22,.14)); fabric=mat('upholstery',(.22,.28,.27))
def P(u,v,z): return (353.5739+.999566*u+.029457*v,-150.7012-.029457*u+.999566*v,z)
def mesh(n,verts,faces,ma):
 me=bpy.data.meshes.new(n); me.from_pydata([P(*p) for p in verts],[],faces); me.update(); ob=bpy.data.objects.new(n,me); coll.objects.link(ob); ob.data.materials.append(ma); return ob
def box(n,x,y,z,dx,dy,dz,ma):
 verts=[(x+a*dx/2,y+b*dy/2,z+c*dz/2) for a,b,c in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
 return mesh(n,verts,[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)],ma)
def beam(n,a,b,width,ma):
 p=Vector(a); q=Vector(b); d=(q-p).normalized(); ref=Vector((0,0,1)) if abs(d.z)<.9 else Vector((0,1,0)); u=d.cross(ref).normalized()*width/2; v=d.cross(u).normalized()*width/2
 verts=[tuple(c+su*u+sv*v) for c in (p,q) for su,sv in [(-1,-1),(-1,1),(1,1),(1,-1)]]
 return mesh(n,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],ma)
def gable(n,x1,x2,y1,y2,e,r,axis='y'):
 if axis=='y':
  xm=(x1+x2)/2; vs=[(x1,y1,e),(x2,y1,e),(xm,y1,r),(x1,y2,e),(x2,y2,e),(xm,y2,r)]; fs=[(0,2,5,3),(2,1,4,5)]
 else:
  ym=(y1+y2)/2; inset=min((x2-x1)*.2,(y2-y1)/2) if n=='Hall' else 0; vs=[(x1,y1,e),(x1,y2,e),(x1+inset,ym,r),(x2,y1,e),(x2,y2,e),(x2-inset,ym,r)]; fs=[(0,3,5,2),(2,5,4,1)]+([(0,2,1),(3,4,5)] if inset else [])
 mesh(n+' roof',vs,fs,roof)
 # gable ends filled with masonry
 if axis=='y':
  for yy in [y1,y2]: mesh(n+' gable',[(x1,yy,e),(x2,yy,e),(xm,yy,r)],[(0,1,2)],brick if n!='East' else stucco)
# wall with actual rectangular openings, panels on a plane. aperture tuples center,width,bottom,top
def elevation(n,axis,pos,a,b,h,openings,ma,base=0):
 cuts=sorted(set([a,b]+[max(a,c-w/2) for c,w,z,t in openings]+[min(b,c+w/2) for c,w,z,t in openings]))
 for lo,hi in zip(cuts,cuts[1:]):
  if hi-lo<.001: continue
  mid=(lo+hi)/2; active=[(z,t) for c,w,z,t in openings if abs(mid-c)<w/2-.0001]
  intervals=sorted(active); last=base
  for z,t in intervals+[(h,h)]:
   if z>last:
    if axis=='x': box(n,mid,pos,(last+z)/2,hi-lo,.22,z-last,ma)
    else: box(n,pos,mid,(last+z)/2,.22,hi-lo,z-last,ma)
   last=max(last,t)
 for c,w,z,t in openings:
  # glazing and thin sash outlines, physical hole left behind
  if w > 3.6: continue
  if axis=='x':
   box('glass',c,pos,z+(t-z)/2,w-.08,.05,t-z-.08,glass)
   for xx in (c-w/2,c+w/2): box('sash',xx,pos-.14,(z+t)/2,.09,.09,t-z,white)
   for zz in (z,(z+t)/2,t): box('sash',c,pos-.14,zz,w,.09,.08,white)
   box('stone sill',c,pos-.15,z-.06,w+.18,.35,.10,stone)
  else:
   box('glass',pos,c,(z+t)/2,.05,w-.08,t-z-.08,glass)
   for yy in (c-w/2,c+w/2): box('sash',pos,yy,(z+t)/2,.09,.09,t-z,white)
   for zz in (z,(z+t)/2,t): box('sash',pos,c,zz,.09,w,.08,white)
   box('sill',pos,c,z-.06,.35,w+.18,.10,stone)
def std(cs,levels): return [(c,1.02,z,z+1.6) for z in levels for c in cs]
# exterior structural walls: each wing is shell, no solid mass infill
A=std([3.25,7.35],[.95,3.85,6.75]); elevation('west wing south','x',0,.41,10.31,8.65,A,brick)
elevation('west wing north','x',19.46,.41,10.31,8.65,A,brick)
elevation('west alley','y',.41,0,19.46,8.65,std([5.9,9.74,13.7],[.95,3.85])+std([17],[3.85]) + [(3.4,1,.82,2.9)],brick)
elevation('courtyard west','y',10.31,10.5,19.46,8.65,std([12.6,15.8],[5.0]),brick)
elevation('connector south','x',0,10.31,14.09,8.8,std([11.15,13.25],[.95,3.85]),brick)
elevation('connector courtyard','x',10.5,10.31,14.81,8.8,[(12.5,1,.82,2.9),(12.5,1,4.45,6.55)],brick)
elevation('center gable south','x',-1.35,14.09,21.49,8.95,[(17.79,3.73,.91,2.93),(17.79,2.26,3.91,5.54),(17.79,1.06,6.86,8.64)],brick)
elevation('center wing west','y',14.81,10.5,19.33,9.3,std([13,16],[5]),brick)
elevation('center wing north','x',19.33,14.81,21.59,9.3,std([16.8,19.6],[.95,3.85]),brick)
elevation('hall south','x',.4,21.49,35.2,9.35,std([22.45,26.4,32.1,34.8],[1.05])+std([22.45,26.4,29.25,32.1,34.8],[3.85])+[(29.25,1.1,.82,3.05)],brick)
elevation('hall north','x',14.57,21.59,41.03,9.35,[(24.8,1.02,.95,2.55),(28.4,2,.95,2.55),(32.3,2,.95,2.55),(36.2,2,.95,2.55),(39.2,1.02,.95,2.55)]+std([25,28.8,32.7,36.6],[3.85]),brick)
elevation('east base south','x',-1.75,35.2,41.72,3.35,[(38.71,3.7,.91,2.93)],brick)
elevation('east tudor south','x',-1.95,35,41.92,9.15,[(38.71,2.2,3.75,5.35),(38.71,1.04,6.75,8.35)],stucco,3.35)
elevation('east base side','y',41.72,-1.75,10.72,3.35,std([2.62,6.21],[.95]),brick)
# upper walls elevated manually using full-height segment helper; material bottom covered by brick
# elevation creates full-height stucco, overlaps base; restrict bottom by per-panel custom
def upper_side():
 for a,b in [(-1.75,10.72)]:
  ops=std([2.62,6.21,9.79],[3.85,6.75]); cuts=sorted(set([a,b]+[c-w/2 for c,w,z,t in ops]+[c+w/2 for c,w,z,t in ops]))
  for lo,hi in zip(cuts,cuts[1:]):
   mid=(lo+hi)/2; active=sorted([(z,t) for c,w,z,t in ops if abs(mid-c)<w/2-.001]); last=3.35
   for z,t in active+[(9.15,9.15)]:
    if z>last: box('east upper stucco',41.92,mid,(last+z)/2,.22,hi-lo,z-last,stucco)
    last=t
  for c,w,z,t in ops:
   box('east glass',42.0,c,(z+t)/2,.04,w,t-z,glass)
   for yy in [c-w/2,c+w/2]: box('east sash',42.05,yy,(z+t)/2,.08,.08,t-z,white)
   for zz in [z,(z+t)/2,t]: box('east sash',42.05,c,zz,.08,w,.08,white)
upper_side()
elevation('northeast return','y',41.03,10.72,14.57,9.35,std([12.5],[3.85]),brick)
for n,x1,x2,y1,y2,e,r,ax in [('West',.41,10.31,0,19.46,8.65,13.38,'y'),('Connector',10.31,14.81,0,10.5,8.8,13.44,'x'),('Center',14.09,21.49,-1.35,19.33,8.95,12.05,'y'),('Hall',21.49,41.03,0,14.57,9.35,15.73,'x'),('East',35,41.92,-1.95,10.72,9.15,12.64,'y')]: gable(n,x1,x2,y1,y2,e,r,ax)
# Tudor framing and cornice
box('jetty cornice',38.46,-2.04,3.35,7.1,.3,.22,white); box('east cornice',42.03,4.45,3.35,.3,12.5,.22,white)
for x in [35.2,36.1,37.05,40.3,41.2,41.82]: box('south Tudor post',x,-2.08,6.25,.13,.1,5.7,timber)
for z in [5.65,8.9]: box('Tudor rail',38.46,-2.08,z,6.9,.1,.13,timber)
for y in [0,1.1,3.8,4.9,7.6,8.6,10.6]: box('east Tudor post',42.08,y,6.2,.1,.13,5.7,timber)
# arched window upper transom and narrow mullions
for x,y in [(17.79,-1.50),(38.71,-1.90)]:
 w=3.7; spring=2.63; crown=2.93
 # Segmental arch with curved head; solid infill above curve within the opening.
 def archz(xx): return spring+(crown-spring)*math.sqrt(max(0,1-(xx/(w/2))**2))
 verts=[(x-w/2,y+.11,spring)]+[(x-w/2+w*i/24,y+.11,archz(-w/2+w*i/24)) for i in range(25)]+[(x+w/2,y+.11,spring)]
 # glass polygon includes the curved upper edge
 mesh('segmental glazing',[(x-w/2,y,.94),(x+w/2,y,.94)]+[(x+w/2-w*i/24,y,archz(w/2-w*i/24)) for i in range(25)], [tuple(range(27))],glass)
 for i in range(24):
  x1=-w/2+w*i/24; x2=-w/2+w*(i+1)/24
  mesh('arch spandrel',[(x+x1,y+.09,archz(x1)),(x+x2,y+.09,archz(x2)),(x+x2,y+.09,crown),(x+x1,y+.09,crown)],[(0,1,2,3)],brick)
  z1=archz(x1);z2=archz(x2)
  beam('curved arch frame',(x+x1,y-.06,z1),(x+x2,y-.06,z2),.075,white)
 for d in [-w/2,-1.11,-.37,.37,1.11,w/2]: box('five light mullion',x+d,y-.06,(.94+archz(d))/2,.07,.09,archz(d)-.94,white)
 for z in [.94,1.75,2.63]: box('window rail',x,y-.06,z,w,.09,.075,white)
 box('arched window sill',x,y-.09,.87,w+.2,.30,.12,stone)
# portal
box('oak entrance door',29.25,.22,1.85,.99,.1,2.05,wood)
for x in [28.63,29.87]: box('portal brick order',x,.12,1.98,.22,.30,2.3,brick)
# radial arch voussoirs
for i in range(13):
 a=math.pi*i/12; x=29.25+.67*math.cos(a); z=2.95+.55*math.sin(a); box('arched portal brick',x,.10,z,.17,.26,.18,stone if i==6 else brick)
for x in [24.4,33.8]:
 box('chimney breast',x,.02,4.8,2.05,.9,9.6,brick); box('chimney shaft',x,.12,11.55,1.62,.9,3.9,brick)
 for d in [-.65,0,.65]: box('chimney rib',x+d,-.38,11.65,.18,.18,3.5,brick)
 box('chimney cap',x,.1,13.55,1.95,1.1,.18,stone)
 for d in [-.45,.45]: box('chimney pot',x+d,.1,13.78,.28,.28,.34,stone)
 box('limestone plaque',x,-.47,2.0,.5,.08,.75,stone)
# terrace split at steps
box('terrace',28.35,-1.2,.41,13.7,2.4,.82,brick)
for x,w in [(24.25,5.5),(32.75,4.9)]: box('terrace parapet',x,-2.35,1.3,w,.25,1,brick); box('terrace coping',x,-2.35,1.84,w,.34,.12,stone)
for i in range(4): box('front steps',28.8,-2.5-i*.32,.72-i*.2,3.1,.35,.18,stone)
# dormers at eaves
for x in [26.4,29.25,32.1]:
 box('south dormer',x,.4,9.55,1.35,.55,1.5,white); box('dormer window',x,.08,9.55,1,.05,1.05,glass); box('dormer cap',x,.35,10.34,1.55,.8,.18,white)
for x in [25,28.8,32.7,36.6]:
 box('north dormer',x,14.2,9.55,1.4,.7,1.5,white); box('north dormer window',x,14.59,9.55,1,.05,1,glass)
for y in [5.9,9.74,13.7]:
 box('west dormer',.48,y,9.15,.9,2.2,1.5,white); box('west dormer window',-.01,y,9.2,.06,1.8,1.0,glass)
for y in [2.62,6.21,9.79]:
 for z in [5.65,8.6]: box('east window hood',42.14,y,z,.55,1.8,.15,roof)
# open courtyard decks
for z,depth in [(4.45,8.16),(7.13,4.3)]:
 box('deck floor',12.56,10.5+depth/2,z-.12,4.5,depth,.24,wood)
 for x in [10.45,14.67]:
  box('deck handrail',x,10.5+depth/2,z+1.1,.1,depth,.12,wood)
  for i in range(int(depth/.2)): box('deck baluster',x,10.55+i*.2,z+.55,.08,.07,1.1,wood)
 for i in range(21): box('end baluster',10.5+i*.2,10.5+depth,z+.55,.07,.08,1.1,wood)
 box('end rail',12.56,10.5+depth,z+1.1,4.5,.1,.12,wood)
for x in [10.5,14.6]:
 for y in [10.7,18.5]: box('deck post',x,y,2.2,.18,.18,4.4,wood)
# interior floor plates, positioned behind actual openings
for x1,x2,y1,y2 in [(.5,10.2,.15,19.3),(10.3,14.8,.15,10.4),(14.2,21.5,-1.2,19.2),(21.5,35.1,.5,14.4),(35.2,41.7,-1.6,14.4)]:
 for z in [.82,3.72,6.62]:
  if z==6.62 and x1 in (10.3,14.2): continue
  if x1==.5 and z>1:
   for a,b,c,d in [(.5,8.3,.15,19.3),(8.3,10.2,.15,10.9),(8.3,10.2,15.7,19.3)]: box('floor with stair opening',(a+b)/2,(c+d)/2,z-.1,b-a,d-c,.2,carpet)
  else: box('interior floor',(x1+x2)/2,(y1+y2)/2,z-.1,x2-x1,y2-y1,.2,tile if z<1 else carpet)
# first-floor rooms and openings: partition segments leave doorways
def partition_x(x,y1,y2,z=2.1): box('interior partition',x,(y1+y2)/2,z,.13,y2-y1,2.55,wall)
def partition_y(y,x1,x2,z=2.1): box('interior partition',(x1+x2)/2,y,z,x2-x1,.13,2.55,wall)
for x in [10.3,14.1,21.5,27.4,31.1,35.1]:
 partition_x(x,.55,4.1); partition_x(x,5.4,10.0)
for x1,x2 in [(.6,8.8),(10.5,19.7),(21.6,26),(32.5,40.9)]: partition_y(10.0,x1,x2)
# room identity: billiards, library, lounge, dining, bedroom group
box('billiards table',17.8,4,1.65,2.5,1.3,.2,wood); box('green felt',17.8,4,1.77,2.3,1.1,.05,fabric)
for x in [16.8,18.8]:
 for y in [3.55,4.45]: box('billiard leg',x,y,1.25,.12,.12,.8,wood)
for x in [36,37,40.5]:
 box('library bookcase',x,8.9,2.0,.8,.35,2.3,wood)
 for z in [1.2,1.65,2.1,2.55]: box('books',x,8.65,z,.7,.16,.3,roof)
for x in [23.5,33.8]:
 box('interior brick fireplace',x,1.1,2,1.8,.5,2.3,brick); box('firebox',x,1.4,1.35,.9,.07,.8,dark); box('mantel',x,1.4,2.25,2,.4,.12,wood)
for x in [23.2,27,30.8,34.6,38.4]:
 for y in [11.1,13]:
  box('dining table',x,y,1.6,2.0,.8,.13,wood)
  for yy in [y-.65,y+.65]:
   for xx in [x-.65,x+.65]: box('dining chair',xx,yy,1.25,.4,.4,.85,wood)
for z in [3.72,6.62]:
 for x in [2.2,5.1,8.0,16.3,19.3,23.5,26.8,30.1,33.5,37,40]:
  if z==6.62 and x in (16.3,19.3): continue
  box('bed frame',x,3.2,z+.28,1.1,2.05,.30,wood); box('mattress',x,3.2,z+.48,1.0,1.9,.2,white); box('desk',x,6.7,z+.72,1.2,.6,.1,wood)
# Common rooms: seating, library, dining servery and a representative kitchen.
def sofa(x,y):
 box('sofa base',x,y,1.22,2.2,.85,.42,fabric); box('sofa back',x,y+.36,1.65,2.2,.18,.9,fabric)
 for dx in [-1,1]: box('sofa arm',x+dx,y,1.48,.2,.85,.55,fabric)
for x,y in [(23.5,6.8),(33.2,6.8),(37.3,5.7),(4,6)]: sofa(x,y)
for x,y in [(23.5,5.4),(33.2,5.4),(37.3,4.3)]:
 box('coffee table',x,y,1.29,1.3,.65,.1,wood)
 for dx in [-.5,.5]:
  for dy in [-.24,.24]: box('coffee table leg',x+dx,y+dy,1.05,.07,.07,.5,wood)
for x in [35.9,36.9,38.0,39.1,40.2]:
 box('pine library shelf',x,8.9,1.95,.9,.35,2.25,wood)
 for z in [1.2,1.6,2.0,2.4,2.8]: box('library books',x,8.66,z,.78,.16,.25,roof)
# Night kitchen and serving fixtures are schematic; equipment plan is unverified.
for x in [15,16.1,17.2,18.3,19.4,20.5]:
 box('kitchen base cabinet',x,17.8,1.3,1,.6,.95,wood); box('kitchen worktop',x,17.8,1.83,1,.68,.1,stone)
box('kitchen range',16.8,17.45,1.9,.8,.7,.12,dark)
for x in [24,28,32,36]:
 box('dining sideboard',x,10.9,1.25,2,.5,.8,wood); box('sideboard top',x,10.9,1.68,2.1,.55,.08,stone)
# Estimated stair connections, with landings, in west wing (unphotographed).

# r02: photo-specific interior, architectural fixtures and estimated residential layout.
blue=mat('residential slate blue trim',(.27,.31,.36)); pine=mat('library knotty pine',(.36,.20,.10)); vault=mat('theatre amber wood',(.43,.24,.10)); ceiling=mat('ceiling white',(.82,.82,.79)); black=mat('charcoal bathroom stalls',(.08,.08,.075)); metal=mat('stainless steel',(.48,.5,.49)); sofa_black=mat('theatre black leather',(.055,.058,.06)); felt=mat('billiards red felt',(.43,.035,.04))
# Realistic translucent reflection rather than opaque blue panels.
glass.diffuse_color=(.28,.38,.40,1); bs=glass.node_tree.nodes.get('Principled BSDF'); bs.inputs['Roughness'].default_value=.19; bs.inputs['Transmission Weight'].default_value=.68
# Procedural brick courses in real building coordinates; no external texture dependency.
bs=brick.node_tree.nodes.get('Principled BSDF'); nodes=brick.node_tree.nodes; links=brick.node_tree.links
tex=nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=18; tex.inputs['Detail'].default_value=2
coord=nodes.new('ShaderNodeTexCoord'); ramp=nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.18; ramp.color_ramp.elements[0].color=(.24,.11,.08,1); ramp.color_ramp.elements[1].position=.82; ramp.color_ramp.elements[1].color=(.39,.20,.15,1)
links.new(coord.outputs['Generated'],tex.inputs['Vector']); links.new(tex.outputs['Fac'],ramp.inputs[0]); links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
# Portal fanlight with a true half-round opening in front of door.
mesh('portal fanlight',[(28.72,.04,2.91),(29.78,.04,2.91)]+[(29.25+.53*math.cos(math.pi*i/16),.04,2.91+.48*math.sin(math.pi*i/16)) for i in range(17)], [tuple(range(19))],glass)
for i in range(9):
 a=math.pi*i/8; beam('fanlight radial',(29.25,-.03,2.91),(29.25+.53*math.cos(a),-.03,2.91+.48*math.sin(a)),.035,white)
for z in [1.15,1.65,2.15,2.65]:
 for x in [29.02,29.48]: box('door raised panel',x,.14,z,.32,.04,.34,pine)
# First floor wainscot, casing, library pine boards and room ceilings.
for y in [7.35,14.35]:
 box('dining oak wainscot',31.2,y,1.31,19.0,.07,.95,wood)
 box('dining chair rail',31.2,y,1.82,19.0,.13,.09,wood)
 for x in [22+i*.9 for i in range(21)]: box('wainscot stile',x,y-.05,1.31,.05,.04,.85,pine)
for x in [14.25,21.35]:
 box('billiards wainscot',x,3,1.32,.08,7.4,.97,wood)
 box('billiards chair rail',x,3,1.83,.14,7.4,.09,wood)
for x in [35.3,41.6]:
 box('library pine wall',x,3.7,2.02,.055,6.5,2.4,pine)
 for y in [0.6+i*.23 for i in range(28)]: box('pine plank seam',x-.04,y,2.02,.02,.015,2.3,wood)
for room,x1,x2,y1,y2 in [('dining',21.6,40.9,10.1,14.35),('billiards',14.3,21.3,-1.15,9.8)]:
 # grid is suspended below next floor; thin strips maintain cutaway visibility
 for x in [x1+i*.61 for i in range(int((x2-x1)/.61)+1)]: box(room+' ceiling grid',x,(y1+y2)/2,3.14,.025,y2-y1,.025,ceiling)
 for y in [y1+i*.61 for i in range(int((y2-y1)/.61)+1)]: box(room+' ceiling grid',(x1+x2)/2,y,3.14,x2-x1,.025,.025,ceiling)
 for x in [x1+1.2+i*2.44 for i in range(int((x2-x1)/2.44))]: box(room+' ceiling light',x,(y1+y2)/2,3.15,.58,.58,.025,ceiling)
# Red felt, cue rack and dining/kitchen equipment.
box('red billiard cloth',17.8,4,1.80,2.26,1.06,.04,felt)
for x in [15.1,15.2,15.3,15.4,15.5]: beam('pool cue',(x,8.8,1.1),(x,8.8,2.55),.025,pine)
for x in [11,12,13,14]:
 box('night kitchen lower cabinets',x,9.6,1.27,.94,.58,.85,wood); box('night kitchen counter',x,9.6,1.73,.98,.64,.08,ceiling); box('night kitchen upper cabinets',x,9.75,2.65,.94,.38,.85,wood)
box('night kitchen tile floor',12.5,8.1,.84,4.1,3.2,.04,redtile)
for x in [16,17.2,18.4,19.6,20.6]: box('commercial stainless worktop',x,15.9,1.72,1.05,.72,.09,metal)
box('commercial exhaust hood',17.3,18.2,2.6,2.5,1.0,.4,metal)
# Vaulted theatre: evidence establishes a broad room; exact cross-roof junction is estimated.
box('theatre floor',15.9,5.25,7.08,11.0,10.1,.10,tile)
def theatre_height(x,y):
 vault_z=12.5-.75*abs(y-5.25)
 if x<=14.2: return vault_z
 # The intersecting north-south roof constrains this estimated ceiling.
 roof_z=8.95+3.10*max(0,1-abs(x-17.79)/3.70)
 return min(vault_z,roof_z-.20)
xs=[10.45,12.0,14.2,14.8,15.5,16.2,17.0,17.79,18.6,19.4,20.2,21.3]
ys=[.25+i*.25 for i in range(41)]
for xa,xb in zip(xs,xs[1:]):
 for ya,yb in zip(ys,ys[1:]):
  mesh('theatre timber vault',[(xa,ya,theatre_height(xa,ya)),(xb,ya,theatre_height(xb,ya)),(xb,yb,theatre_height(xb,yb)),(xa,yb,theatre_height(xa,yb))],[(0,1,2,3)],vault)
for x in [10.7,12.5,14.3,16.1,17.9,19.7,21.2]:
 for ya,yb in zip(ys[::4],ys[4::4]):
  beam('theatre white rafter',(x,ya,theatre_height(x,ya)-.08),(x,yb,theatre_height(x,yb)-.08),.10,ceiling)
 beam('theatre collar tie',(x,.65,8.55),(x,9.85,8.55),.10,ceiling)
for y in [3.0,7.5]:
 beam('suspended theatre light',(13,y,8.35),(18.2,y,8.35),.08,ceiling)
 for x in [13,18.2]: beam('theatre hanger',(x,y,8.35),(x,y,8.55),.025,metal)
box('theatre south low wall',15.9,.3,7.9,10.8,.12,1.6,ceiling)
box('theatre north low wall',15.9,10.3,7.9,10.8,.12,1.6,ceiling)
box('theatre blue door',20.9,10.21,8.1,.85,.06,2.0,blue)
box('theatre display',21.15,5.3,8.5,.07,2.5,1.4,sofa_black)
box('theatre sectional',15.8,1.1,7.45,4,.8,.55,sofa_black)
box('theatre sectional back',15.8,.75,7.9,4,.2,.9,sofa_black)
box('theatre sectional return',17.5,2,7.45,.8,2,.55,sofa_black)
box('theatre game table',12.3,7.7,7.88,1.1,1.1,.1,ceiling)
# Physically separated upper bedrooms with door openings facing corridor; positions estimated.
for floor in [3.72,6.62]:
 for x in [21.6,25.0,28.4,31.8,35.2,38.5,41.55]:
  box('estimated bedroom partition',x,3.3,floor+1.25,.12,5.7,2.5,wall)
 for x in [23.3,26.7,30.1,33.5,36.85,40]:
  box('bedroom corridor wall left',x-1.1,6.2,floor+1.25,1.2,.12,2.5,wall)
  box('bedroom corridor wall right',x+1.1,6.2,floor+1.25,1.2,.12,2.5,wall)
  box('bedroom door header',x,6.2,floor+2.35,1,.12,.3,wall)
  box('bedroom door ajar',x+.44,6.05,floor+1.05,.08,.25,2.1,blue)
  box('wardrobe',x+1.1,1.4,floor+1.05,.75,.6,2.1,pine)
  box('desk top',x-.6,5.35,floor+.78,1.1,.55,.08,wood)
  box('desk leg',x-.98,5.35,floor+.38,.06,.5,.76,metal);box('desk leg',x-.22,5.35,floor+.38,.06,.5,.76,metal)
 # communal restroom, partial stalls and vanity; location estimated
 for x in [2.0,3.3,4.6]:
  box('bath stall partition',x,16,floor+1.05,.06,1.6,2.1,black)
  box('bath toilet tank',x+.45,16.5,floor+.55,.38,.22,.48,ceiling)
  box('bath toilet bowl',x+.45,16.15,floor+.30,.38,.60,.35,ceiling)
 box('bath vanity',6.5,18.8,floor+.80,2.4,.55,.12,metal)
 for x in [5.7,6.5,7.3]:
  box('bath sink',x,18.8,floor+.88,.45,.35,.06,ceiling); box('bath mirror',x,19.08,floor+1.65,.55,.04,.72,glass)
# Open west staircase through the existing slab openings, two flights per storey.
for base in [.82,3.72]:
 for i in range(8):
  z=base+(i+1)*2.9/16; box('west stair lower tread',8.75,11.1+i*.29,z,.82,.30,.10,wood)
 for i in range(8):
  z=base+(i+9)*2.9/16; box('west stair upper tread',9.55,13.13-i*.29,z,.82,.30,.10,wood)
 box('stair half landing',9.15,13.55,base+1.45,1.7,.6,.12,wood)
 beam('stair handrail lower',(8.3,11,base+1),(8.3,13.35,base+2.45),.055,metal)
 beam('stair handrail upper',(10.0,13.35,base+2.45),(10.0,11,base+3.9),.055,metal)
# r03: photographic common-room details. Interior trim sits inside actual openings.
# Pine plank lining is interrupted at the east windows; study tables replace the generic sofa.
for o in list(coll.objects):
 if o.name.startswith(('sofa','coffee table')):
  q=o.location
  # box meshes use campus-world vertices, so inspect their bound center instead.
  center=sum((o.matrix_world @ Vector(v) for v in o.bound_box),Vector())/8
  u=(center.x-353.5739)*.999566-(center.y+150.7012)*.029457
  if 35.1<u<41.8: bpy.data.objects.remove(o,do_unlink=True)
for y1,y2 in [(-1.55,1.9),(3.35,5.4),(6.9,7.25)]:
 box('library east pine',41.57,(y1+y2)/2,2.0,.08,y2-y1,2.36,pine)
for y1,y2 in [(-1.55,7.25)]:
 for y in [y1+i*.18 for i in range(int((y2-y1)/.18))]: box('library board joint',35.39,y,2.0,.015,.015,2.25,wood)
box('library north pine',38.4,7.28,2.0,6.2,.08,2.36,pine)
box('library carpet',38.4,2.8,.85,6.3,8.5,.05,carpet)
for y in [.3,3.0,5.8]:
 box('library study table',38.1,y,1.60,4.4,.75,.09,wood)
 for x in [36.25,39.95]:
  for yy in [y-.3,y+.3]: box('study table leg',x,yy,1.22,.07,.07,.75,dark)
 for x in [36.7,38,39.3]:
  for yy in [y-.65,y+.65]:
   box('study chair seat',x,yy,1.27,.42,.42,.08,wood)
   box('study chair back',x,yy+(.19 if yy>y else -.19),1.60,.42,.06,.65,wood)
   for dx in [-.16,.16]:
    for dy in [-.15,.15]: box('chair steel leg',x+dx,yy+dy,1.05,.035,.035,.44,dark)
# Framed wood casing and venetian blinds inside the two large arches.
for x,y in [(17.79,-1.20),(38.71,-1.60)]:
 for xx in [x-1.85,x+1.85]: box('interior arch wood jamb',xx,y,1.8,.11,.1,1.8,wood)
 for i in range(17): box('interior wood blind',x,y,1.0+i*.09,3.55,.05,.025,wood)
# Dining windows use wood interiors, with paired mullions as photographed.
for x,w in [(24.8,1.02),(28.4,2),(32.3,2),(36.2,2),(39.2,1.02)]:
 for xx in [x-w/2,x+w/2]: box('dining wood window jamb',xx,14.43,1.75,.10,.10,1.65,wood)
 if w>1.5: box('dining paired mullion',x,14.43,1.75,.08,.10,1.60,wood)
# Replace block chairs with separated backs and slender legs.
for o in list(coll.objects):
 if o.name.startswith('dining chair'): bpy.data.objects.remove(o,do_unlink=True)
for x in [23.2,27,30.8,34.6,38.4]:
 for y in [11.1,13]:
  for yy in [y-.65,y+.65]:
   for xx in [x-.65,x+.65]:
    box('dining chair seat',xx,yy,1.27,.42,.42,.08,wood)
    box('dining chair back',xx,yy+(.19 if yy>y else -.19),1.58,.42,.06,.62,wood)
    for dx in [-.17,.17]:
     for dy in [-.16,.16]: box('dining chair leg',xx+dx,yy+dy,1.05,.035,.035,.42,dark)
  for dx in [-.8,.8]:
   for dy in [-.28,.28]: box('dining table steel leg',x+dx,y+dy,1.2,.045,.045,.78,dark)
# Five-light window glazing is set behind trim; pool table gets rails, pockets and balls.
for dx in [-1.18,1.18]: box('pool end rail',17.8+dx,4,1.82,.14,1.3,.13,wood)
for dy in [-.62,.62]: box('pool side rail',17.8,4+dy,1.82,2.45,.12,.13,wood)
for dx in [-1.1,0,1.1]:
 for dy in [-.55,.55]: box('pool pocket',17.8+dx,4+dy,1.90,.13,.13,.035,dark)
for i in range(8):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=.033,location=P(17.4+(i%4)*.15,3.8+(i//4)*.18,1.87)); o=bpy.context.object; o.name='billiard ball';
 for c in list(o.users_collection): c.objects.unlink(o)
 coll.objects.link(o); o.data.materials.append(white if i%2 else dark)
# Interior portal trim and east gable truss.
for dx in [-.51,.51]: box('portal recessed jamb',29.25+dx,.26,1.88,.09,.25,2.1,stone)
for z in [2.47]:
 for dx in [-.70,.70]: box('portal impost',29.25+dx,.02,z,.30,.36,.14,stone)
beam('gable king post',(38.46,-2.07,9.12),(38.46,-2.07,12.45),.13,timber)
beam('gable collar',(35.7,-2.07,9.45),(41.2,-2.07,9.45),.13,timber)
for x in [35.1,41.82]: beam('gable verge',(x,-2.15,9.15),(38.46,-2.15,12.64),.18,white)
for x in [36.5,40.42]: beam('gable brace',(x,-2.12,9.45),(38.46,-2.12,11.15),.12,timber)
# Estimated split-level steps in the rear connection.
for i in range(4): box('rear split level tread',20.7,9.5+i*.27,3.72+(i+1)*.1825,1.1,.28,.12,wood)
for i in range(3): box('theatre access tread',20.7,8.5+i*.27,6.62+(i+1)*.17,1.1,.28,.12,wood)
# Label estimated geometry on the collection for downstream inspection.
coll['interior_note']='Upper partitions, bath positions and stair arrangement are estimates; basement omitted; see revision_r03 notes.'

# lighting scene; preview camera kept outside linked collection
world=bpy.data.worlds.new('daylight') if not bpy.data.worlds else bpy.data.worlds[0]; scene.world=world; world.color=(.8,.8,.8)
bpy.ops.object.light_add(type='SUN', location=P(10,-30,40)); sun=bpy.context.object; sun.name='Review sun'; sun.rotation_euler=(math.radians(25),math.radians(-20),math.radians(-25)); sun.data.energy=2
bpy.ops.object.camera_add(); cam=bpy.context.object; scene.camera=cam
cam.location=P(22,-53,27); target=Vector(P(21,7,5)); cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=58
scene.render.engine='CYCLES'; scene.cycles.samples=12; scene.render.resolution_x=1400; scene.render.resolution_y=900; scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'; scene.render.image_settings.file_format='PNG'
out=os.path.dirname(os.path.abspath(__file__)); asset=os.path.abspath(os.path.join(out,'../../../../modular/buildings/'+ID+'.blend'))
scene.render.filepath='//'; bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=asset)

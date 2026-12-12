import bpy, math, os
from mathutils import Vector
ID='massing_alpha_kappa_lambda_88dda6c'
bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(__file__),ID+'.blend'))
bpy.context.preferences.filepaths.save_version=0
asset=bpy.data.collections['Asset_'+ID]
for o in list(asset.objects): bpy.data.objects.remove(o,do_unlink=True)
root=bpy.data.objects.new('AssetRoot',None); asset.objects.link(root)
def mat(n,c,rough=.7,metal=0):
 m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
 return m
brick=mat('AKL variegated red brown masonry',(.29,.115,.075)); roof=mat('AKL charcoal shingle',(.075,.078,.078)); white=mat('AKL painted ivory',(.82,.80,.74)); glass=mat('AKL glass',(.18,.26,.28),.24); stone=mat('AKL limestone',(.56,.52,.44)); wood=mat('AKL stained oak',(.18,.075,.035)); dark=mat('AKL black metal',(.035,.035,.033),.35); cream=mat('AKL interior plaster',(.72,.68,.59)); carpet=mat('AKL brown carpet',(.22,.18,.15)); tile=mat('AKL terrazzo',(.5,.47,.40)); upholstery=mat('AKL leather',(.20,.10,.075)); bedding=mat('AKL bedding',(.67,.65,.58)); membrane=mat('AKL white roof membrane',(.68,.69,.65))
def mesh(n,verts,faces,m):
 me=bpy.data.meshes.new(n); me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new(n,me); asset.objects.link(o); o.parent=root; o.data.materials.append(m); return o
def box(n,x1,x2,y1,y2,z1,z2,m):
 return mesh(n,[(x1,y1,z1),(x2,y1,z1),(x2,y2,z1),(x1,y2,z1),(x1,y1,z2),(x2,y1,z2),(x2,y2,z2),(x1,y2,z2)],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m)
def wall(n,axis,pos,a,b,z0,z1,opens):
 # tessellate wall around true openings; windows are inset into openings
 edges=sorted(set([a,b]+[v for q in opens for v in q[:2]])); zs=sorted(set([z0,z1]+[v for q in opens for v in q[2:4]]))
 for i in range(len(edges)-1):
  for j in range(len(zs)-1):
   l,r=edges[i:i+2]; lo,hi=zs[j:j+2]; mid=(l+r)/2; h=(lo+hi)/2
   if any(q[0]<mid<q[1] and q[2]<h<q[3] for q in opens): continue
   if axis=='x': box(n,pos-.14,pos+.14,l,r,lo,hi,brick)
   else: box(n,l,r,pos-.14,pos+.14,lo,hi,brick)
 for k,(l,r,lo,hi,typ) in enumerate(opens):
  def pane(label,aa,bb,zz0,zz1,depth,ma):
   if axis=='x': box(label,pos+depth-.025,pos+depth+.025,aa,bb,zz0,zz1,ma)
   else: box(label,aa,bb,pos+depth-.025,pos+depth+.025,zz0,zz1,ma)
  pane(n+' glazing',l,r,lo,hi,0, wood if typ=='door' else glass)
  for aa,bb in [(l,l+.07),(r-.07,r)]:
   for d in [-.16,.16]: pane(n+' jamb',aa,bb,lo,hi,d,white)
  for zz0,zz1 in [(lo,lo+.07),(hi-.07,hi)]:
   for d in [-.16,.16]: pane(n+' sill',l,r,zz0,zz1,d,white)
  if typ=='slide': pane(n+' mullion',(l+r)/2-.035,(l+r)/2+.035,lo,hi,.17,white)
  if typ=='sash': pane(n+' sash',l,r,(lo+hi)/2-.035,(lo+hi)/2+.035,.17,white)
def windows(vals, floors, width=1.3, typ='slide'):
 return [(p-width/2,p+width/2,z,z+1.25,typ) for p in vals for z in floors]
# Volume 1: two story formal house. Door is a true opening.
wall('V1 east', 'x',-383.85,131.5,143.8,0,6.75,[(132.7,133.9,2.35,3.95,'sash'),(135.55,136.65,2.35,4.15,'sash'),(136.95,138.95,1.78,4.45,'door'),(139.25,140.35,2.35,4.15,'sash'),(141.4,142.65,2.45,3.85,'slide')]+windows([133.3,142], [4.95],1.2,'sash'))
wall('V1 south','y',131.5,-396.1,-383.85,0,6.75,windows([-393.8,-389.2,-385.8],[2.35,4.95],1.15,'sash'))
wall('V1 west','x',-396.1,131.5,142.7,0,6.75,windows([133.5,137,140.7],[2.35,4.95],1.2,'sash'))
# The north boundary is open to the adjoining 1968 wing.
wall('V1 north','y',143.8,-393,-383.85,0,6.75,[])
# 1968 L wing, with structural perimeter and genuine glazed openings.
wall('V2 east','x',-385.65,143.8,152.85,0,8.35,windows([145.15],[4.9,7],1.4))
wall('V2 north arm','y',152.85,-393,-385.65,0,8.35,[( -388.35,-386.15,1.05,2.95,'slide'),(-388.35,-386.15,4.25,5.75,'slide'),(-388.35,-386.15,7,8.3,'slide')])
wall('V2 south west','y',142.7,-403.65,-396.1,0,8.35,windows([-399.85],[1.5,4.55,7.1],1.5))
wall('V2 west','x',-403.65,142.7,158,0,8.35,windows([144.6,147.3,150,152.7,155.4],[1.5,4.55,7.1],1.35))
wall('V2 stem east','x',-393,152.85,158,0,8.35,[(153.0,154.8,.15,2.95,'door')])
wall('V2 step north','y',158,-403.65,-401.55,0,8.35,[])
# North wing
wall('V3 west','x',-401.55,158,170.4,0,8.25,windows([160.5,167.2],[1.5,4.55,7.1],1.4))
wall('V3 east','x',-392.75,158,170.4,0,8.25,windows([160.5,167.2],[1.5,4.55,7.1],1.4))
wall('V3 north','y',170.4,-401.55,-392.75,0,8.25,[])
# Low sloping mansard rims and pale flat decks.
def mansard(n,x1,x2,y1,y2,low,top):
 inset=.5
 verts=[(x1,y1,low),(x2,y1,low),(x2,y2,low),(x1,y2,low),(x1+inset,y1+inset,top),(x2-inset,y1+inset,top),(x2-inset,y2-inset,top),(x1+inset,y2-inset,top)]
 mesh(n,verts,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],roof)
 box(n+' white deck',x1+inset,x2-inset,y1+inset,y2-inset,top-.08,top,membrane)
mansard('V2 west mansard',-403.65,-393,142.7,158,8.35,10.65)
mansard('V2 east mansard',-393,-385.65,143.8,152.85,8.35,10.65)
mansard('V3 mansard',-401.55,-392.75,158,170.4,8.25,9.94)
# hip roof: central ridge and four slopes
mesh('V1 hip roof',[(-396.45,131.15,6.75),(-383.5,131.15,6.75),(-383.5,144.15,6.75),(-396.45,144.15,6.75),(-391.4,136.8,9),(-391.4,143.8,9)],[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],roof)
box('chimney',-385.65,-385.05,146.45,147.75,0,12.86,brick); box('chimney cap',-385.75,-384.95,146.35,147.85,12.75,12.9,stone)
# Portico and terrace
box('raised terrace',-383.85,-379.8,133.35,143.8,0,1.78,stone)
for y in [135.3,136.95,139.0,140.65]:
 box('portico fluted column',-380.15,-379.79,y-.16,y+.16,1.78,6.5,white)
 for dy in [-.10,-.05,0,.05,.10]: box('column flute',-379.785,-379.755,y+dy-.012,y+dy+.012,1.95,6.3,stone)
 box('column capital',-380.23,-379.7,y-.24,y+.24,6.35,6.55,white)
box('portico entablature',-384.1,-379.55,135.0,140.95,6.48,6.82,white)
mesh('portico pediment', [(-379.55,135,6.82),(-379.55,140.95,6.82),(-379.55,138,8.22),(-384,135,6.82),(-384,140.95,6.82),(-384,138,8.22)],[(0,1,2),(0,3,4,1),(0,2,5,3),(1,4,5,2)],white)
for i in range(7): box('front step',-379.8+i*.32,-379.48+i*.32,136.15,139.85,0,(7-i)*1.78/7,stone)
for y in [133.55,143.6]:
 box('terrace rail',-383.5,-379.9,y-.035,y+.035,2.7,2.77,dark)
 for x in [-383.3,-382.8,-382.3,-381.8,-381.3,-380.8,-380.3]: box('terrace baluster',x-.025,x+.025,y-.025,y+.025,1.78,2.7,dark)
# Small white blind pediment in the east mansard, visible in InsideAKL 2022 p. 10.
mesh('east blind pediment',[(-385.02,149.1,9.0),(-385.02,151.6,9.0),(-385.02,150.35,10.98)],[(0,1,2)],white)
# Monument sign and its two brick piers.
for y in [139.8,142.1]:
 box('sign brick pier',-378.3,-377.5,y-.3,y+.3,0,2.0,brick)
 box('sign stone cap',-378.4,-377.4,y-.39,y+.39,2.0,2.15,stone)
box('sign limestone panel',-378.12,-377.7,140.1,141.8,.25,1.65,stone)
mesh('sign arched crown',[(-377.69,140.1,1.65),(-377.69,141.8,1.65),(-377.69,140.95,2.05)],[(0,1,2)],stone)
bpy.ops.object.text_add(location=(-377.65,140.3,.85),rotation=(math.pi/2,0,math.pi/2)); sign=bpy.context.object; sign.name='monument AKL'; sign.data.body='ΑΚΛ'; sign.data.size=.45; sign.data.extrude=.008; sign.data.materials.append(dark)
for c in list(sign.users_collection): c.objects.unlink(sign)
asset.objects.link(sign); sign.parent=root
# Mansard pent over east wall and its white letters.
mesh('east pent',[(-385.65,147.85,4.15),(-385.65,152.85,4.15),(-385.05,152.85,2.8),(-385.05,147.85,2.8)],[(0,1,2,3)],roof)
# text fronts +X, baseline along Y
bpy.ops.object.text_add(location=(-385.48,148.15,5.9),rotation=(math.pi/2,0,math.pi/2)); txt=bpy.context.object; txt.name='AKL Greek wall letters'; txt.data.body='Α Κ Λ'; txt.data.size=1.05; txt.data.extrude=.025; txt.data.materials.append(white)
for c in list(txt.users_collection): c.objects.unlink(txt)
asset.objects.link(txt); txt.parent=root
# upper floor plates, carved out around stair and foyer.
for z in [1.05,4.28,7.35]:
 box('interior floor west',-403.5,-393.05,142.85,157.85,z-.1,z,carpet)
 box('interior floor north',-401.4,-392.9,158.1,170.25,z-.1,z,carpet)
 if z==1.05: box('interior living floor',-393,-385.8,143.95,152.7,z-.1,z,carpet)
 else: box('interior upper east floor',-393,-385.8,143.95,148.5,z-.1,z,carpet)
for z in [1.78,4.55]:
 box('interior parlor floor',-395.95,-384,131.65,136.6,z-.1,z,carpet)
 box('interior north parlor floor',-395.95,-384,139.3,143.65,z-.1,z,carpet)
box('interior foyer connecting floor',-395.95,-388,136.6,139.3,1.68,1.78,carpet)
box('foyer marble floor',-388,-384,136.6,139.3,1.05,1.15,tile)
for i in range(3): box('foyer marble riser',-385.4-i*.3,-385.1-i*.3,136.7,139.2,1.15,1.78-i*.21,tile)
# Interior partitions use door gaps and remain within outer walls.
def partition(n,x1,x2,y1,y2,z0,z1): box('interior '+n,x1,x2,y1,y2,z0,z1,cream)
for floor in [1.05,4.28,7.35]:
 for y in [145.9,148.6,151.3,154,156.7]: partition('study divider',-403.48,-397.0,y,y+.1,floor,floor+2.35)
 # corridor wall, interrupted for each room entry
 for y in [142.9,145.9,148.6,151.3,154,156.7]: partition('corridor pier',-397,-396.9,y,y+.9,floor,floor+2.35)
 for y in [161.8,165.5,168.5]: partition('north dorm divider',-401.4,-397.9,y,y+.1,floor,floor+2.35)
# stairs from living hall to upper gallery, with handrail
for i in range(15): box('interior staircase',-392.8,-391.0,148.6+i*.25,148.85+i*.25,1.05,1.05+(i+1)*3.23/15,wood)
for i in range(14): box('interior upper staircase',-390.8,-389.3,148.7+i*.25,148.95+i*.25,4.28,4.28+(i+1)*3.07/14,wood)
# distinctive first floor: sofas, fireplace, oak reception panels, study room furniture
box('interior fireplace hearth',-386.1,-385.8,146.1,147.9,1.05,2.55,brick); box('interior mantel',-386.4,-385.8,145.95,148.05,2.45,2.58,wood)
def sofa(x,y,z):
 box('interior sofa seat',x,x+1.9,y,y+.75,z+.18,z+.55,upholstery); box('interior sofa back',x,x+1.9,y+.62,y+.82,z+.5,z+1,upholstery)
 for xx in [x,x+1.72]: box('interior sofa arm',xx,xx+.18,y,y+.8,z+.42,z+.78,upholstery)
sofa(-391.8,144.5,1.05); sofa(-394.8,132.2,1.78)
box('interior coffee table',-390.8,-389.5,145.7,146.35,1.45,1.53,wood)
box('interior reception wainscot',-401.35,-401.25,158.1,161.6,1.05,2.15,wood)
for floor in [1.05,4.28,7.35]:
 for y in [143.3,146.0,148.7,151.4,154.1]:
  for dy in [0,1.25]:
   box('interior study desk',-403.1,-402.15,y+dy,y+dy+.85,floor+.7,floor+.78,wood)
   for xx in [-403.05,-402.25]: box('interior desk leg',xx,xx+.06,y+dy+.08,y+dy+.15,floor,floor+.7,wood)
   box('interior chair',-401.8,-401.3,y+dy+.2,y+dy+.7,floor+.4,floor+.48,wood)
 for y in [162.2,164.0,166.0,168.0]:
  box('interior bunk frame',-401,-399,y,y+.9,floor+.32,floor+.42,wood)
  box('interior bunk mattress',-400.95,-399.05,y+.05,y+.85,floor+.42,floor+.57,bedding)
  box('interior upper bunk',-401,-399,y,y+.9,floor+1.25,floor+1.4,bedding)
  for x in [-401,-399.1]: box('interior bunk post',x,x+.1,y,y+.1,floor,floor+1.6,wood)
# Rooftop exhausts
for x,y in [(-398.6,144.8),(-396.4,150.8),(-399.6,152.6),(-398.6,155.4)]: box('roof exhaust',x-.3,x+.3,y-.3,y+.3,10.65,11.15,stone)
# Save without external dependencies.
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(__file__),ID+'.blend'))

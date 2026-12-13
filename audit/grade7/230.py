origin(-603.952,2041.221,-150.04)
storey(0,.15,3.42)
claret=mat('Claret',(.31,.027,.04))
B('Storefront canopy',14.36,-.56,3.38,10.98,2.42,.14,frame)
B('Marquee',14.36,-1.8,3.59,11.02,.22,.82,claret)
label('VILLAGE  BOTTLE  SHOPPE',14.36,-1.94,3.59,.59,linen)
for x in (9.23,19.52):
 B('Post',x,-1.46,1.73,.155,.155,3.36,frame)
 B('Post foot',x,-1.46,.37,.41,.41,.74,stone)
for x in [1.28,5.41,8.64,20.26,26.76]:
 B('Pier',x,.26,2.05,.51,.87,4.1,brick)
 B('Cap',x,.26,4,.68,1,.18,stone)
 B('Lantern',x,-.25,2.63,.31,.34,.64,frame)
 B('Lens',x,-.44,2.63,.22,.055,.49,light)
for x in [3.32,7.1]:
 B('Display frame',x,.24,2.14,2.49,.85,2.31,stone)
 B('Display',x,-.21,2.14,2.29,.08,2.11,navy)
 label('WINE' if x<4 else 'SPIRITS',x,-.27,2.77,.32,linen)
 for k in range(5):
  u=x-.74+k*.37
  B('Bottle silhouette',u,-.27,1.74,.243,.06,.69,claret if k%2 else moss)
  B('Bottle neck',u,-.27,2.17,.091,.06,.21,gold)
  B('Bottle label',u,-.31,1.78,.21,.04,.23,linen)
for x in [2.2,7.65,18.63,24.55]:
 B('Service trim',x,18.34,2.02,.47,.98,4.01,brick)
 B('Drainpipe',x,18.86,2,.14,.16,3.92,steel)
for x in [5,21.5]:
 B('Delivery surround',x,18.4,1.56,3.28,.92,3.12,frame)
 for j in range(14):B('Shutter',x,18.91,.21+j*.2,3,.13,.174,steel)
 B('Rain hood',x,19.28,3.25,3.64,1.48,.18,frame)
for x in [.36,27.78]:
 for y in [3,7,16]:
  B('Brick pier',x,y,2,.99,.42,4,brick)
  B('Pier cap',x,y,3.96,1.07,.58,.21,stone)
 B('Side band',x,9.4,3.69,.99,18.22,.19,stone)
for x in [4,12,20]:
 B('Roof vent',x,12,7.03,.78,.9,1.29,frame)
 B('Vent cover',x,12,7.71,1.12,1.24,.16,steel)
view((5,-17,3.1),(13,0,2.24),25)
view((12,2.2,1.72),(16,8,1.32))
view((18.75,2,1.74),(11,5,1.5))
view((25,5,1.61),(14,10,1.41))
# Clear bushes directly in front of the two new loading doors.
import bmesh
ob=next(o for o in asset.all_objects if o.name.startswith('VBS_Site_HVAC'))
bm=bmesh.new();bm.from_mesh(ob.data)
seen=set();discard=[]
for v in bm.verts:
 if v in seen:continue
 group={v};todo=[v]
 while todo:
  p=todo.pop()
  for e in p.link_edges:
   q=e.other_vert(p)
   if q not in group:group.add(q);todo.append(q)
 seen.update(group)
 pts=[ob.matrix_world@w.co for w in group]
 c=sum(pts,Vector())/len(pts)
 u=(c.x-OX)*U[0]+(c.y-OY)*U[1];v0=(c.x-OX)*V[0]+(c.y-OY)*V[1]
 if v0>17.85 and min(abs(u-x) for x in (5,21.5))<1.89 and c.z>.19:discard.extend(group)
bmesh.ops.delete(bm,geom=discard,context='VERTS')
bm.to_mesh(ob.data);bm.free()

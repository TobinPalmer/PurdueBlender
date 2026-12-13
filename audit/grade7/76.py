import bmesh
ob=next(o for o in asset.all_objects if o.type=='MESH')
bm=bmesh.new();bm.from_mesh(ob.data)
bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index>=7 or min((ob.matrix_world@v.co).z for v in f.verts)>7.12],context='FACES')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (ob.matrix_world@v.co).x>-379.1 or ((ob.matrix_world@v.co).z>.5 and v.link_faces and all(f.material_index in (1,2,5,6) for f in v.link_faces) and (ob.matrix_world@v.co).y>1)],context='VERTS')
bm.to_mesh(ob.data);bm.free()
origin(-391.226,-.324,-.85)
mesh('Hip roof',[(x,y,7.22) for x,y in [(-11.65,-.4),(11.65,-.4),(11.65,29.91),(-11.65,29.91)]]+[(0,7,10.48),(0,22.51,10.48)],[(0,1,4),(1,2,5,4),(2,3,5),(3,0,4,5)],roof)
B('Cornice',0,14.75,7.13,23.3,30.31,.22,white)
for x in (-8,8):
 B('Chimney',x,20,8.27,1.25,1.72,3.27,brick);B('Crown',x,20,9.94,1.53,1.93,.18,stone)
for j in range(2):
 storey(j,.27+3.39*j,3.39)
 slab(-11.16,11.14,.06,29.41,wood,(7,9.86,9,13.25) if j else None)
 if not j:stair(8.44,9,3.39)
 else:ceiling(-11.16,11.14,.06,29.41);rail(8.45,13.3,3)
 wall('x',8,-11.16,11.14,[(0,2.32),(8.4,2.8)],sage)
 wall('x',14,-11.16,11.14,[(0,2.32)],navy)
 for x in [-6,6]:
  lounge(x,4,blue if x<0 else moss);gallery(x,7.88,2.6);plant(x-3,7)
 for x in [-9,-5,0,5]:panel(x,11)
 library(-8,13.7,4);dining(-6,10.5)
 label('DELTA GAMMA',3.92,13.87,F+2.18,.43,gold)
 if j:
  for x in [-8.22,-2.74,2.74,8.22]:
   for y in [17.36,26.78]:suite(x,y,1);panel(x,y)
   if x<8:
    for y in [14,23.5]:wall('y',x+2.74,y,y+5.9)
  for y in (19.9,23.5):wall('x',y,-11.13,11.13,[(x,1.2) for x in [-8,-3,3,8]])
 else:
  for x in [-7,-2,3,8]:
   for y in [17,22]:dining(x,y);pendant(x,y)
  kitchen(-8,28.85,15);gallery(7,29.29,2.5)
 for x in [-9,-6,-3,0,3,6,9]:sash(x,29.5,F+.76)
 for sign in (-1,1):
  for y in [3,7,22,26]:side(sign*11.23,y,F+.74)
B('Portico trim',0,-2,3.63,5.53,4.47,.32,white)
B('Inscription',0,-4.18,3.66,5.5,.21,.61,navy)
label('DELTA GAMMA',0,-4.31,3.65,.41,gold)
for x in [-2.4,-1.91,1.91,2.4]:
 disk('Column',x,-3.77,1.81,.149,3.39,white)
 for z in [.3,3.32]:B('Column foot',x,-3.77,z,.41,.41,.26,stone)
view((11,-23,5),(0,0,4),29)
view((-.8,.9,1.96),(-6,5,1.56))
view((-9.9,14.7,2),(-1,22,1.46))
view((-8.66,23.91,5.26),(-8.22,27.6,4.85),18)
for j in range(2):
 for y in [11,15,18]:
  side(-11.23,y,1+j*3.39)
  side(10.63 if y==11 else 11.18,y,1+j*3.39)
for x in [-10.97,10.97]:
 B('Quoin',x,-.1,3.61,.42,.34,7,stone)
for x in [-9,-6,-3,0,3,6,9]:
 B('Keystone',x,29.74,6.28,.27,.26,.33,stone)

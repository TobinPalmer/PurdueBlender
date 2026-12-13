import bmesh
for ob in list(asset.all_objects):
 if 'Wing' not in ob.name or ob.type!='MESH':continue
 if not any(n in ob.name for n in ('Limestone_Base','Brick_Shaft','Limestone_Belt','Ceiling_Slab')):continue
 bm=bmesh.new();bm.from_mesh(ob.data)
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if abs(f.normal.z)>.98 and .3<(ob.matrix_world@f.calc_center_median()).z<15],context='FACES')
 bm.to_mesh(ob.data);bm.free()
for j in range(4):
 storey(j,.17+3.8*j,3.8)
 for x,y,n,p in [(-40.1,17.18,7,5.95),(34.55,17.18,7,5.95),(-41.1,-54.27,7,5.95),(34.4,-43.21,5,6.11)]:
  if not j and x<-41:
   stair(x-4.19,y+n*p+.4,3.8)
   continue
  t=y+n*p
  slab(x-6.4,x+6.4,y,t+5.36,wood,(x-5.65,x-2.74,t+.4,t+4.78) if j else None)
  hall(x,y,n,12.65,p,True)
  wall('x',t,x-6.39,x+6.39,[(x,2.31)],navy)
  label('TARK   /   '+str(j+1),x+3.12,t-.116,F+2.28,.34,gold)
  if j<3:stair(x-4.19,t+.4,3.8)
  else:ceiling(x-6.4,x+6.4,y,t+5.36);rail(x-4.19,t+4.8,3)
  kitchen(x+1,t+4.82,6);dining(x+3.49,t+2.25);panel(x+3.5,t+2.31)
 if j:
  slab(-21.27,14.48,-8.86,18.94,tile);slab(-21.27,15.6,19,32.8)
  if j==3:ceiling(-21.27,14.48,-8.86,18.94);ceiling(-21.27,15.6,19,32.8)
  wall('x',4,-21.27,14.48,[(x,2.1) for x in [-16,-4,8]],sage)
  for x in [-15,-4,7]:
   lounge(x,-2.5,blue);gallery(x,3.89,2.5);plant(x+3,2.95)
   seminar(x,7,3,4,j==2);screen(x,18.7,3.5)
   if x<7:wall('y',x+5.5,4,18.9)
   for y in [22,27]:dining(x,y);pendant(x,y)
  wall('x',18.84,-21.27,14.48,[(x,1.8) for x in [-18,-7,4]],navy)
  kitchen(-17,32.23,18);library(7,32.3,7)
view((70,-62,12),(35,-29,7),28)
view((-35.69,23.6,1.81),(-36.17,28,1.28),18)
view((32.91,35.43,5.67),(30.47,39.1,5.27),18)
view((-9,-7.47,9.39),(-4,-1.25,9.16))

def remove_schematic():
 for ob in list(asset.all_objects):
  if 'schematic' in ob.name.lower():bpy.data.objects.remove(ob,do_unlink=True)
def sash(x,y,z,w=1.39,h=1.79):
 B('Recess',x,y,z+h/2,w+.18,.21,h+.14,dark)
 B('Sash glass',x,y,z+h/2,w,.32,h,glass)
 for p in [-.18,.18]:trim(x,y+p,w,h,z)
def side(x,y,z,w=1.4,h=1.78):
 B('Sash',x,y,z+h/2,.29,w,h,glass)
 for v in [-w/2,0,w/2]:B('Muntin',x,y+v,z+h/2,.39,.07,h,white)
 for t in [0,h*.58,h]:B('Course',x,y,z+t,.42,w+.25,.12,stone)
def hall(x,y,n,width=12.6,pitch=5.4,common=False):
 for sign in [-1,1]:
  cx=x+sign*(width/4+.62)
  wall('y',x+sign*1.24,y,y+n*pitch,[(y+(k+.22)*pitch,1.12) for k in range(n)])
  for k in range(n):
   cy=y+(k+.5)*pitch
   if k:wall('x',cy-pitch/2,cx-width/4+.62,cx+width/4-.62,(),sage if k%2 else blue)
   if k==n//2 and common:
    if sign==1:kitchen(cx-1.61,cy+pitch/2-.52,5);dining(cx,cy-.46)
    else:lounge(cx,cy,blue);gallery(cx,cy+pitch/2-.109)
   else:
    suite(cx,cy+.59,1);gallery(cx,cy+pitch/2-.109)
   panel(cx,cy-.53)
   B('Room plate',x+sign*1.139,cy-.42,F+1.55,.056,.42,.26,navy)
   B('Number strip',x+sign*1.103,cy-.42,F+1.55,.02,.27,.06,gold)
   if sign==1:panel(x,cy)
def hvac(x,y,z):
 B('Mechanical plinth',x,y,z+.13,3.52,2.6,.26,frame)
 B('Air handler',x,y,z+.72,3.25,2.26,1,steel)
 for k in range(7):B('Vent',x,y-1.14,z+.33+.123*k,3.06,.09,.059,frame)
 for u in [x-.78,x+.78]:
  disk('Fan rim',u,y,z+1.25,.65,.11,frame)
  for k in range(7):B('Fan grate',u,y,z+1.314,1.23,.029,.02,steel,k*pi/7)

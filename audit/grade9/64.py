origin(-299.7981,221.7884,-1.65)
level='West'
for ob in list(asset.all_objects):
 if ob.name.startswith(('Fire escape','Stair baluster','Stair handrail')):remove(ob)
def guard(x,y,X,Y,z,Z,n):
 def pt(k,h):return (x+(X-x)*k/n,y+(Y-y)*k/n,z+(Z-z)*k/n+h)
 for k in range(n+1):
  rod('Angle post',pt(k,0),pt(k,1.02),.031,frame,N=4)
  if k:
   for h in [.12,1.02]:
    rod('Guard rail',pt(k-1,h),pt(k,h),.025,frame)
    rod('Cross brace',pt(k-1,h),pt(k,1.14-h),.014,frame,N=6)
for x in [-2.18,-1.14,-.16]:
 for y in [1.34,2.38,5.41,6.66]:
  h=6.57 if y>=5.4 else 3.56
  if x==-2.18 and y>=5.4:continue
  B('Column',x,y,h/2,.081,.081,h,frame)
  B('Base plate',x,y,.035,.21,.21,.07,steel)
for x,X,y,Y,z in [(-2.23,-.08,1.28,2.42,3.56),(-1.18,-.08,2.42,5.48,3.56),(-2.23,-.08,5.41,6.7,6.57),(-1.18,-.08,3.98,5.41,6.57)]:
 B('Landing',(x+X)/2,(y+Y)/2,z-.068,X-x,Y-y,.136,frame)
for x,y,X,Y,z,n in [(-2.18,1.34,-.16,1.34,3.56,2),(-1.14,2.42,-1.14,5.41,3.56,3),(-2.18,6.66,-.16,6.66,6.57,2),(-1.14,4,-1.14,5.41,6.57,2),(-1.14,4,-.16,4,6.57,1),(-2.18,5.41,-2.18,6.66,6.57,1),(-1.14,5.41,-.16,5.41,3.56,1)]:guard(x,y,X,Y,z,z,n)
for x,y,Y,z,Z,n in [(-1.66,2.42,5.41,3.56,6.57,15),(-1.66,6.95,2.42,0,3.56,18)]:
 # Lower flight runs outside the upper one.
 if not z:x=-2.71;B('Bridge',x,1.85,3.492,1.04,1.14,.136,frame);guard(-3.22,1.34,-2.18,1.34,3.56,3.56,1);guard(-3.22,1.34,-3.22,2.42,3.56,3.56,1)
 for k in range(n):B('Grate',x,y+(Y-y)*(k+.5)/n,z+(Z-z)*(k+.5)/n,1,abs(Y-y)/n,.044,frame)
 for u in [x-.5,x+.5]:
  rod('Stringer',(u,y,z-.075),(u,Y,Z-.075),.082,frame,N=4)
  guard(u,y,u,Y,z,Z,4)
# Retain the original hip planes and trim the three dormer openings.
import bmesh
ob=bpy.data.objects['Main hip roof']
bm=bmesh.new();bm.from_mesh(ob.data)
M=ob.matrix_world.copy()
for v in bm.verts:v.co=local(M@v.co)
openings=[(5.29,20.96,5.12,9.38),(10.82,16.38,.29,3.92),(.13,3.73,2.79,6.61)]
for l,r,b,t in openings:
 for p,n in [((l,0,0),(1,0,0)),((r,0,0),(1,0,0)),((0,b,0),(0,1,0)),((0,t,0),(0,1,0))]:
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=p,plane_no=n)
 for f in list(bm.faces):
  x,y,z=f.calc_center_median()
  if l<x<r and b<y<t:bm.faces.remove(f)
for v in bm.verts:v.co=M.inverted()@Vector(xyz(*v.co))
bm.to_mesh(ob.data);bm.free()
for x in [5.23,21.02]:
 mesh('Shed dormer return',[(x,5,10),(x,9.52,8.9),(x,9.52,6.76),(x,5,9.85)],[(0,1,2,3)],white)
B('Rear fascia',13.125,9.51,8.884,16.17,.2,.19,white)
B('North knee wall',13.12,9.369,6.672,15.79,.112,.424,cream)
B('Collar lining',13.12,8.078,8.844,15.67,3.064,.048,cream)
B('South lining',13.61,1.78,8.846,5.546,3.092,.052,cream)
B('East partition',21.18,4.72,7.64,.11,2.83,2.36,cream)
for x in [6.6,10.93,15.07,19.62]:B('Cased beam',x,6.19,8.757,.115,6.29,.143,wood)
for ob in list(asset.all_objects):
 if ob.name.startswith('L1 Riser'):ob.data.materials[0]=white
 if ob.name.split('.')[0] in ['Angle post','Guard rail','Cross brace','Stringer']:
  for v in ob.data.vertices:
   x,y,z=local(v.co);v.co=xyz(.696*x,y,z)
for (lev,n,m),(vs,fs) in batch.items():
 if lev=='West' and n not in ['Rear fascia','North knee wall','Collar lining','South lining','East partition','Cased beam']:vs[:]=[(.696*x,y,z) for x,y,z in vs]
level='Foyer'
for k in range(16):
 y=2.6+.27*k;z=.75+.181*k
 B('Painted riser',19.2,y-.12,z-.128,1.34,.04,.156,white)
 for x in [18.57,19.83]:
  for dy in [-.068,.068]:
   h=.895+dy*.181/.27
   B('Spindle',x,y+dy,z+h/2,.035,.035,h,white)
for x in [18.57,19.83]:
 for y,z in [(2.51,.62),(6.75,3.43)]:
  B('Newel',x,y,z+.59,.14,.14,1.18,dark)
  for h,w in [(1.13,.174),(1.2,.185),(1.236,.15),(.21,.16)]:B('Cap',x,y,z+h,w,w,.035,wood)
 for h,r in [(0,.042),(.042,.049)]:rod('Oak rail',(x,2.51,1.585+h),(x,6.75,4.427+h),r,dark)
storey('Cold dorm',6.46,2.54)
B('Collar ceiling',13,4.8,8.86,18,3.5,.08,cream)
for k,x in enumerate([5.62,7.44,9.26,11.42,13.28,15.15,16.88,18.69]):
 for s in ([1,-1] if 10<x<16 else [1]):
  y=4.7+s*1.95
  for dx in [-.457,.457]:
   for dy in [-.957,.957]:B('Bunk upright',x+dx,y+dy,7.36,.053,.053,1.8,dark)
  for z in [6.75,7.71]:
   B('Bunk deck',x,y,z,.95,1.98,.09,wood)
   B('Duvet',x,y,z+.13,.9,1.88,.17,linen)
   B('Pillow',x,y+s*.691,z+.256,.636,.361,.113,white)
   B('Throw',x,y-s*.539,z+.233,.93,.55,.047,[teal,wine,navy,ochre][k%4])
   for dx in [-.461,.461]:B('Side rail',x+dx,y,z+.398,.045,1.9,.089,wood)
  for dx in [-.41,-.059]:B('Ladder',x+dx,y-s*.998,7.29,.045,.046,1.66,wood)
  for j in range(6):B('Rung',x-.233,y-s*.998,6.657+.252*j,.356,.045,.044,wood)
for x in [5.5,9.5,13.5,17.5,21]:
 pendant(x,4.68,.22,.21)
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=50;data.color=(1,.84,.67);data.shadow_soft_size=.39
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,4.68,8.33)
views.extend([[[-286.7182029646955, 191.24571816085086, 4], [-286.7675879047365, 224.26082926361252, 4.8], 34], [[-279.175632406848, 221.4410576916442, 2.14], [-280.5037684721944, 227.08163874255789, 2.45], 17], [[-278.1307166532064, 222.29132298423906, 2.06], [-275.5146438762301, 225.93750773347543, 1.94], 16], [[-288.0447553313537, 226.80866037347596, 2.06], [-294.76427085028644, 224.49118088255864, 1.85], 20]])
view((-12,-4,6.1),(0,4.63,4.12),26)
view((17.65,4.61,7.83),(10.43,5.61,7.51),19)
view((6.7,4.49,7.88),(12.2,8.35,7.48),19)

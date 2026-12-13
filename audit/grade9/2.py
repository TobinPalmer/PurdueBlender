origin(0,0)
views.extend([[[66, 96, 18], [0, 8, 6], 32], [[7.69, 17.84, 2.95], [4.75, 16.73, 2.3], 19], [[5.85, 41.83, 1.81], [4.26, 43.06, 1.12], 18], [[-28.0, 10.3, 5.13], [-30.0, 13.73, 4.4], 19]])
view((-29,-6,9.6),(-5,-9,9.8),24)
view((-11.57,-8.37,9.63),(-5.44,-9.59,9.94),35)
view((-2.37,60.65,3.15),(8.02,48.09,6.24),30)
view((-38,-62,7),(-19,-19,8),31)
view((64,0,13),(31,7,5.5),31)
view((-25,-4,1.88),(-10,-6,5.42),18)
# Main pavilion profiles, in the measured plan frame.
origin(-33.664,13.689,39.347)
level='Pavilion'
ash=bpy.data.objects['ME_SP_1932_North_Wing_stone_portal'].data.materials[0]
shadow=mat('Recessed bed joint',(.205,.183,.148))
def arc(r,d,h,m):
 pts=[(54.07+r*cos(k*pi/64),d,5.15+r*sin(k*pi/64)) for k in range(65)]
 for p,q in zip(pts,pts[1:]):rod('Archivolt',p,q,h,m,N=8)
for s in [-1,1]:
 x=54.07+s*1.71
 for z in [.347,1.421,2.494,3.567,4.636]:B('Bed joint',x,.351,z,.738,.029,.017,shadow)
 for z,h,w,d in [(.332,.08,.827,.441),(.415,.077,.783,.411),(4.601,.069,.807,.412),(4.666,.045,.835,.447),(5.119,.059,.826,.434)]:
  B('Moulding',x,d-.083,z,w,.179,h,ash)
 for u,d in [(1.356,.346),(1.308,.261),(1.253,.204)]:
  B('Jamb profile',54.07+u*s,d,2.472,.073,.117,4.19,ash)
 for z in [1.07,1.92]:
  rod('Pull bracket',(54.07+s*.137,-.34,z),(54.07+s*.137,-.112,z),.022,steel)
 rod('Bronze pull',(54.07+s*.137,-.112,1.026),(54.07+s*.137,-.112,1.964),.027,dark)
 for k in range(5):
  u=x+(k-2)*.133
  for t in [-1,1]:rod('Scroll',(u,.401,4.858),(u+.058*t,.418,4.858+.111*(-1)**k),.024,ash)
for r,d,h,m in [(1.376,.345,.024,ash),(1.596,.367,.021,shadow),(1.646,.368,.034,ash),(2.043,.345,.019,ash)]:arc(r,d,h,m)
for k in range(1,11):
 t=k*pi/11
 rod('Radial joint',(54.07+1.681*cos(t),.348,5.15+1.681*sin(t)),(54.07+2.051*cos(t),.348,5.15+2.051*sin(t)),.009,shadow)
for k in range(5):
 u=54.07+(k-2)*.56
 B('Sill corbel',u,.128,12.952,.216,.154,.115,ash)
for k in range(16,36):
 for j in range(4):
  B('Terrazzo',k+.5,-9.282-j*.57,.054,.994,.565,.007,stone if (k+j)%2 else rug)
view((34.82,-9.292,1.708),(23.06,-11.164,1.58),21)
view((51.313,-9.213,5.13),(56.15,-11.17,5.18),22)
origin(0,0)
level='Gatewood'
# Reduce the face width of long transoms and vertical bars while preserving their endpoints.
import bmesh
ob=bpy.data.objects['ME_SP_Gatewood_frame']
bm=bmesh.new();bm.from_mesh(ob.data);seen=set()
for v in bm.verts:
 if v in seen:continue
 part={v};todo=[v]
 while todo:
  w=todo.pop()
  for e in w.link_edges:
   u=e.other_vert(w)
   if u not in part:part.add(u);todo.append(u)
 seen.update(part)
 if len(part)!=8:continue
 c=sum((w.co for w in part),Vector())/8
 axis=max((w.co-v.co for w in (e.other_vert(v) for e in v.link_edges)),key=lambda p:p.length)
 if axis.length<.45:continue
 axis.normalize()
 for w in part:
  p=w.co-c
  w.co-=.165*(p-p.dot(axis)*axis)
bm.to_mesh(ob.data);bm.free()
# Quarter-turn carpet tiles, using alternating warp directions.
m=bpy.data.materials['ME_R09_Atrium_Upper_Carpet']
nodes=m.node_tree.nodes;link=m.node_tree.links.new
def node(t):return nodes.new('ShaderNode'+t)
geo=node('NewGeometry');grid=node('TexChecker');grid.inputs['Scale'].default_value=1.64
link(geo.outputs['Position'],grid.inputs[0])
mix=node('MixRGB');link(grid.outputs['Fac'],mix.inputs[0])
for j,d in enumerate('XY'):
 wav=node('TexWave');wav.bands_direction=d;wav.inputs['Scale'].default_value=22;wav.inputs['Distortion'].default_value=.88
 link(geo.outputs['Position'],wav.inputs['Vector'])
 ramp=node('ValToRGB')
 ramp.color_ramp.elements[0].color=(.122,.111,.105,1)
 ramp.color_ramp.elements[1].color=(.327-j*.054,.311-j*.048,.299-j*.037,1)
 link(wav.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],mix.inputs[j+1])
link(mix.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
# Wooden side rails follow the existing glazing, leaving the clock sightline clear.
railmesh=bpy.data.objects['ME_SP_Interior_Gatewood_Atrium_rail_glass']
for j in range(5):
 vs=[railmesh.matrix_world@v.co for v in railmesh.data.vertices[j*8:j*8+8]]
 p,q=max(((p,q) for p in vs for q in vs if abs(p.z-q.z)<.01),key=lambda pair:(pair[0]-pair[1]).length)
 for z in [8.217,8.56,8.946]:rod('Oak rail',(p.x,p.y,z),(q.x,q.y,z),.034,wood)
 count=math.ceil((p-q).length/1.32)
 for k in range(count+1):
  w=p.lerp(q,k/count)
  rod('Stanchion',(w.x,w.y,7.91),(w.x,w.y,8.953),.023,steel)
# Clock movement viewed through the guard.
for yy,z,r in [(-9.52,8.924,.204),(-9.211,8.852,.124),(-9.804,8.821,.103)]:
 for k in range(32):
  t=k*pi/16
  y1=yy+r*cos(t);z1=z+r*sin(t)
  rod('Rim',(-5.367,y1,z1),(-5.367,yy+r*cos(t+pi/16),z+r*sin(t+pi/16)),.011,gold,N=7)
  rod('Tooth',(-5.367,y1,z1),(-5.367,yy+(r+.016)*cos(t),z+(r+.016)*sin(t)),.008,gold,N=6)
  if k%4==0:rod('Spoke',(-5.367,yy,z),(-5.367,y1,z1),.009,gold)
 rod('Arbor',(-5.394,yy,z),(-5.031,yy,z),.025,steel)
for j in range(5):
 x=-25.602+3.932*j;y=-6.909-.389*j
 data=bpy.data.lights.new('Pendant diffuser','AREA');data.energy=191;data.shape='SQUARE';data.size=2.32;data.color=(1,.957,.87)
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y,11.503)
for x,y,z,power in [(-6.9,-9.366,10.863,63),(-18,-6.2,6.35,284),(-23.5,-4.7,5.25,252),(-26,-9.3,10.5,166),(6.76,40.84,2.55,63),(4.58,17.22,3.22,88)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=power;data.shadow_soft_size=.783;data.color=(1,.862,.663)
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=(x,y,z);ob.visible_glossy=False;ob.visible_transmission=False
view((-7.49,-9.38,9.85),(-5.28,-9.492,8.914),36)
view((-12.3,-11.63,9.44),(-21.92,-7.45,8.69),19)
ob=bpy.data.objects['ME_SP_Interior_Gatewood_Atrium_carpet']
for v in ob.data.vertices:
 if abs(v.co.z-7.9)<.002:v.co.z+=.009
origin(-33.664,13.689,39.347)
level='History'
for j,(date,title) in enumerate([('1929','CENTRAL LAB'),('1932','MAIN WING'),('1942','EAST WING'),('1948','LINK')]):
 x=19.05+2*j
 label(date,x,-11.243,2.106,.193,gold,pi)
 label(title,x,-11.242,1.927,.077,linen,pi)
 for q in range(5+j):
  u=x+.522-q*1.044/(4+j)
  B('Elevation',u,-11.24,1.47,.065,.017,.337,stone)
  for z in [1.397,1.557]:B('Window',u,-11.219,z,.046,.017,.092,blue)
 for z in [1.264,1.681,1.726]:B('Floor',x,-11.249,z,1.167,.025,.025,gold)
for x in [17.71,22.16,27.35,32.46,55.76]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=45;data.shadow_soft_size=.38
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,-10.056,2.694 if x<40 else 6.686)
# Wall shelving in the ground-floor office.
for z in [1.219,1.56,1.892,2.236]:B('Shelves',46.481,-1.991,z,.345,2.646,.048,wood)
for k in range(3):
 for j in range(23):
  B('Binder',46.511,-3.133+.096*j,1.391+k*.339,.219,.083,.276,[teal,navy,dark,blue][(j//4+k)%4])
  B('Index',46.626,-3.133+.096*j,1.44+k*.339,.013,.058,.067,linen)
for x in [47.141,48.796]:
 B('Casing',x,-.551,1.517,.055,.095,2.791,wood)
B('Sill',47.966,-.578,.427,1.76,.231,.057,wood)
for k in range(9):B('Shade',47.966,-.578,2.493-.041*k,1.57,.093,.027,linen)
for u in [31.64]:
 for y in [-22.01,-24.72]:
  for k in range(6):
   x=u-1.312+k*.524
   for j in range(3):
    B('Drawer',x,y+.464,1.385+.24*j,.502,.041,.217,blue)
    B('Handle',x,y+.503,1.435+.24*j,.243,.035,.025,steel)
   B('Door',x,y-.481,1.636,.505,.057,.769,teal)
   B('Handle',x,y-.53,1.857,.24,.041,.032,steel)
for y in [-22,-24.72]:
 for x in [30.122,33.14]:
  B('Service column',x,y,3.767,.077,.094,1.747,silver)
  B('Service head',x,y,3.108,.163,.166,.313,ochre)
  for d in [-.051,.051]:B('Socket',x+.086,y+d,3.121,.01,.045,.125,frame)
view((22.212,-9.222,1.66),(21.649,-11.3,1.751),21)
view((49.228,-2.788,1.691),(46.865,-1.664,1.324),19)

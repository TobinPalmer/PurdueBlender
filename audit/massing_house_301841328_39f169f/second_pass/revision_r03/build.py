from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='33bfc056959ba422b51d882a85458357a56c3bcdd7a0353e7e6a55abb6d2b309'
orient(0)
orient(-10.1215)
def xyz(u,v,z):return (-1100.333722+u*U[0]+v*V[0],674.566003+u*U[1]+v*V[1],z)
import bmesh
ob=bpy.data.objects['TC_Ext_LimestoneTrim']
bm=bmesh.new();bm.from_mesh(ob.data)
old=[]
for v in bm.verts:
 p=ob.matrix_world@v.co-Vector(xyz(0,0,0));u=p.x*U[0]+p.y*U[1];w=p.x*V[0]+p.y*V[1]
 if 24.15<u<24.77 and -.30<w<-.243 and 4.59<p.z<5.39:old.append(v)
assert old
bmesh.ops.delete(bm,geom=old,context='VERTS');bm.to_mesh(ob.data);bm.free()
# Closed elliptical bronze-toned stone moulding.
vs=[];fs=[]
for j in range(64):
 t=j*pi/32
 for k in range(12):
  q=k*pi/6;vs.append((24.46+(.263+.032*cos(q))*cos(t),-.272+.031*sin(q),4.99+(.34+.032*cos(q))*sin(t)))
  a0=12*j+k;b0=12*j+(k+1)%12;fs.append((a0,b0,(b0+12)%768,(a0+12)%768))
o=mesh('Continuous theta',vs,fs,stone)
for p in o.data.polygons:p.use_smooth=True
B('Theta bar',24.46,-.274,4.99,.32,.06,.063,stone)
def rail(p,q,num):
 for j in range(num+1):
  x,y,z=Vector(p).lerp(Vector(q),j/num)
  B('Stanchion',x,y,z+.48,.039,.039,.96,frame)
 for h in [.42,.96]:rod('Rail',(*p[:2],p[2]+h),(*q[:2],q[2]+h),.034,frame)
for x in [33.31,38.53]:rail((x,-3.12,1.39),(x,-5.44,.14),7)
for y in [-2.28,3.09]:rail((39.11,y,1.39),(41.45,y,.14),7)
rail((26.67,-3.09,1.4),(33.3,-3.09,1.4),28)
rail((39.1,3.23,1.4),(39.1,6.69,1.4),15)
for y in [13.46,15.89]:rail((22.14,y,5.72),(25.46,y,8.15),11)
for n in ['TC_Int_FormalRoom','TC_Int_SuitesLibrary','TC_Int_DiningKitchen']:
 o=bpy.data.objects[n];mod=o.modifiers.new('Soft edges','BEVEL');mod.width=.019 if 'Formal' in n else .009;mod.segments=3;mod.use_clamp_overlap=False;mod.limit_method='ANGLE'
crimson=mat('Cardinal velvet',(.32,.022,.027))
for F in [2.75,5.5,8.15]:
 level+=1;H=2.46
 for x,r in [(4.1,8.7),(9,13.7),(14,19.3)]:
  for y,top in [(6.1,12.9),(16.5,23.7)]:
   u=x+.75
   B('Headboard',u,y+.279,F+.55,1.14,.117,1.1,blue)
   B('Bed frame',u,top-1.48,F+.17,1,2,.34,wood)
   B('Duvet',u,top-1.48,F+.45,1.04,2.01,.23,linen)
   B('Throw',u,top-2.09,F+.599,1.05,.71,.074,crimson)
   B('Pillow',u,top-.84,F+.65,.77,.44,.18,white)
   B('Headboard',u,top-.43,F+.55,1.14,.105,1.1,blue)
   B('Runner',x+2.15,y+3.22,F+.018,1.27,3.86,.035,rug)
   chair(r-1.42,y+1.47,pi/2,blue)
   B('Laptop',r-.62,y+1.37,F+.768,.35,.49,.035,frame)
   B('Monitor',r-.46,y+1.37,F+.94,.036,.49,.32,frame)
   B('Screen',r-.481,y+1.37,F+.94,.014,.45,.28,blue)
   disk('Lamp',r-.52,y+.82,F+.98,.021,.46,gold)
   disk('Shade',r-.52,y+.82,F+1.23,.134,.171,light)
   for k in [-1,1]:
    B('Wardrobe doors',r-.87,top-.825+k*.26,F+.98,.041,.49,1.9,linen)
    B('Pull',r-.92,top-.825+k*.07,F+.96,.056,.046,.28,gold)
   pendant((x+r)/2,y+3.4,.27,.24)
 for y in [18,19.5,21]:
  B('Mirror',.53,y,F+1.59,.07,1.25,.94,steel);B('Tap',.63,y,F+1.04,.055,.055,.38,gold)
 for y in [17.09,18.72,20.48,22.16]:B('Cubicles',3.07,y,F+1.03,1.41,.067,1.9,cream)
F=1.45;level=1;H=3.75
for y,k in [(1.8,1),(5.2,-1)]:
 for x in [21.95,23.25]:B('Upholstery',x,y-.077*k,F+.69,.41,.195,.38,crimson)
for x in [21.12,24.12]:
 table(x,1.92,.49,.51,dark);disk('Stem',x,1.92,2.49,.041,.54,gold);disk('Shade',x,1.92,2.8,.199,.28,light)
F=5.5;H=3.37;level=2
for y in [3.1,7.43]:pendant(23,y,.76,.35)
for k in range(5):
 t=math.radians(k*72+15);r=.16+.03*(k%2);h=2.457+.05*(k%2)
 for j in range(6):
  ang=j*pi/3+k
  verts=[]
  for u in range(6):
   for v in [-1,0,1]:
    d=u*.018;w=.036*sin(.04+u*.605)*v
    verts.append((22.6+r*cos(t)+d*cos(ang)-w*sin(ang),3.5+r*sin(t)+d*sin(ang)+w*cos(ang),h+.026*sin(u*.67)+.012*abs(v)))
  mesh('Petals',verts,[(b,b+1,b+4,b+3) for b in range(15) if b%3<2],linen if k%2 else crimson)
for F in [2.75,5.5,8.15]:
 for x in [4.1,9,14]:
  for y in [6.1,16.5]:
   for j in range(2):
    B('Wall frame',x+.1,y+2.79+j*1.26,F+1.63,.072,.98,.81,dark)
    B('Mount',x+.15,y+2.79+j*1.26,F+1.63,.037,.91,.74,linen)
    B('Print',x+.18,y+2.79+j*1.26,F+1.63,.038,.78,.61,[blue,crimson][j])
   B('Baseboard',x+.095,y+3.35,F+.075,.078,6.46,.15,white)
finish()

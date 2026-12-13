from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='e877dfa3616531af0aee7f808b822e4b5486ea8c13af1641da2b1032fcde1875'
orient(0)
import bmesh
orient(1.4183)
def xyz(u,v,z):return (-328.4901+u*U[0]+v*V[0],-290.2452+u*U[1]+v*V[1],z)
ob=next(o for o in asset.objects if o.type=='MESH')
# Parent builder appends 16 partition blocks and 8 table groups of 11 boxes.
bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=list(bm.verts)[-104*8:],context='VERTS')
# Remove the opaque plates directly behind glazing.
plates=[]
for f in bm.faces:
 if f.material_index==3 and f.calc_area()>.95:
  vs=set(f.verts)
  for v in f.verts:vs.update(e.other_vert(v) for e in v.link_edges)
  plates.extend(vs)
bmesh.ops.delete(bm,geom=list(set(plates)),context='VERTS')
bm.to_mesh(ob.data);bm.free()
ob.data.materials[0]=brick;ob.data.materials[2]=roof;ob.data.materials[4]=glass
F=.32;H=2.62;level=1
for x,stations in [(-8.99,[2.07,5.78,15.30,19.72,26.21,30.02]),(8.99,[1.8,5.1,8.5,13.4,21.3,27.4])]:
 for j,d in enumerate(stations):
  y=16.253-d;w=1.75 if x>0 and j==1 else .86
  sign=1 if x>0 else -1
  B('Tinted pane',x+.057*sign,y,2,.026,w-.085,1.2,glass)
  for k in [-1,1]:
   B('Reveal',x+.065*sign,y+k*w/2,2,.15,.065,1.32,frame)
   for b in range(7):B('Pinch pleat',x+.092*sign,y+k*(w*.49-b*.03),2,.021+.008*(b%2),.03,1.16,linen)
  if w>1:B('Paired mullion',x+.11,y,2,.1,.07,1.31,frame)
  for k in [-1,1]:
   B('Head and sill',x,y,2+.627*k,.18,w,.078,frame)
   for b in range(6):B('Curtain',x-.33*sign,y+k*(w/2-.035*b),1.94,.056+.06*(b%2),.046,1.48,linen)
  B('Interior casing',x-.26*sign,y,1.3,.24,w+.21,.08,wood)
for x in [-6,1,6]:
 B('Condenser pad',x,-16.99,.09,1.55,1.13,.18,stone)
 B('Condenser',x,-17,.72,1.31,.95,1.08,steel)
 for j in range(19):B('Intake',x,-17.49,.29+.048*j,1.17,.04,.022,frame)
 disk('Fan',x,-17,1.28,.38,.04,frame)
for x in [-8.4,8.4]:
 for y in [-15.7,15.7]:B('Drain hood',x,y,4.21,.4,.33,.16,steel)
B('ACT',0,0,3.01,17.65,32.15,.14,white)
for j in range(29):B('Grid',-8.54+j*.61,0,2.932,.023,32,.022,stone)
for j in range(27):B('Grid',0,-15.86+j*1.22,2.933,17.5,.023,.022,stone)
for x in [-6.41,-3.36,-.31,2.74,5.79]:
 for j in range(10):B('Troffer',x,-14.03+3.05*j,2.914,.53,1.08,.025,light)
wall('y',-2.48,9.36,16,[(11,1.55)])
wall('x',9.36,-8.8,-.14,[(-3.68,1.53)])
wall('y',-.14,.6,9.36,[(2.9,1.48),(7.26,1.32)])
for y in [9.36,5.15]:
 B('Folding track',4.25,y,2.88,8.81,.15,.1,dark)
 for x in [.05,8.57]:
  for j in range(8):B('Accordion',x+(.095*j if x<1 else -.095*j),y,1.6,.2,.049,2.54,rug,(-1)**j*1.04)
B('Dais',3.6,14.81,.4,9.7,2.21,.16,blue)
B('Lectern',3.69,14.23,.99,.94,.52,1.05,wood)
B('Lectern lip',3.69,14.23,1.56,1.1,.66,.1,dark)
for j in range(11):B('Reeding',3.34+j*.07,13.958,1,.028,.04,.88,dark)
B('Piano',.32,15.17,1.1,1.77,.65,1.24,dark)
B('Keyboard',.32,14.71,1.27,1.69,.28,.06,linen)
for j in range(36):
 if j%7 not in [2,6]:B('Key',-.46+j*.044,14.77,1.32,.028,.16,.044,frame)
for j in range(32):B('Oak backdrop',1.88+j*.116,15.86,1.64,.108,.1,2.56,wood)
for y in [12.3,11.3,10.3,8.54,7.54,6.54,4.45,3.45,2.45]:
 for x in [1.18,1.87,2.56,3.25,5.37,6.06,6.75,7.44]:chair(x,y,pi,blue)
wall('x',.6,-.14,8.8,[(1.3,1.3)])
wall('y',-4.55,-16,1.6,[(-2.35,1.23),(-7.6,1.22),(-13,1.3)])
for y in [1.6,-5.94,-11.85]:wall('x',y,-8.8,-4.55)
for y in [-3,-9,-14.5]:
 table(-6.5,y,1.72,.79);chair(-6.5,y+.8);chair(-6.5,y-.82,pi,blue);library(-6.5,y+1.74)
wall('y',-.15,-16,.6,[(-2,1.42),(-11,1.74)])
wall('x',-8,-.15,8.8,[(4,1.48)])
lounge(4,-4,navy);kitchen(1,-8.16,8)
for x in [2,6]:dining(x,-12.26)
table(-6.25,12.38);chair(-6.25,13.2);library(-6.2,15.56,3.6)
sofa(-5.53,8.48,blue);gallery(-5.8,9.23,1.95)
B('Foyer tile',-5.37,5.53,.337,5.65,3.42,.034,tile)
finish()

from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='a23a9b8de937eaa8502b8dcc64aa6714a32fe833a3b76a59573db4ab6e8582f9'
orient(0)
orient(-1.688)
def xyz(u,v,z):return (353.5739+u*U[0]+v*V[0],-150.7012+u*U[1]+v*V[1],z)
for o in list(asset.all_objects):
 if o.type!='MESH':continue
 pts=[o.matrix_world@Vector(p) for p in o.bound_box];c=(pts[0]+pts[6])/2;dx=c.x-353.5739;dy=c.y+150.7012;x=dx*U[0]+dy*U[1];y=dx*V[0]+dy*V[1]
 n=o.name.split('.')[0]
 if (n in ['dining oak wainscot','dining chair rail','wainscot stile'] and y<8) or (n=='interior floor' and 26<x<31 and c.z>3) or n in ['desk','dining sideboard','sideboard top','theatre collar tie','suspended theatre light','theatre hanger','library bookcase','books','pine library shelf','library books'] or (x>35 and n.startswith(('sofa','coffee'))) or (n!='dining chair rail' and n.startswith('dining ') and ('table' in n or 'chair' in n) and y<12 and 26<x<32):
  bpy.data.objects.remove(o,do_unlink=True);continue
 if o.data.materials:
  n=o.data.materials[0].name
  if 'masonry' in n:o.data.materials[0]=brick
  if 'slate shingles' in n:o.data.materials[0]=roof
  if 'glazing' in n:o.data.materials[0]=glass
for level,F in enumerate([.82,3.72,6.62],1):
 H=2.69
 if level<3:stair(29.22,7.56,2.9,.255)
 if level>1:
  for p in [(21.5,27.9,.5,14.4),(30.54,35.1,.5,14.4),(27.9,30.54,.5,7.56),(27.9,30.54,11.34,14.4)]:rect('Stair deck',*p,F-.1,.2,rug)
  for x in [27.91,30.53]:
   for j in range(24):B('Guard',x,7.64+j*.156,F+.45,.035,.035,.9,frame)
   B('Guard cap',x,9.44,F+.92,.069,3.8,.09,wood)
  B('Landing guard',29.22,11.37,F+.48,2.67,.13,.96,cream)
  for x in [23.5,26.8,30.1,33.5,37,40]:
   B('Duvet',x,3.2,F+.59,1.13,2.04,.13,linen)
   B('Pillow',x,2.48,F+.74,.84,.45,.17,white)
   B('Quilt',x,3.88,F+.68,1.15,.67,.064,blue)
   B('Headboard',x,2.13,F+.63,1.19,.11,1.26,dark)
   chair(x-.65,4.74,pi,blue);pendant(x,3.27,.28,.21)
F=.82;level=1
for x,y,w,d in [(31.18,12.23,19.31,4.33),(17.78,4.34,6.97,10.95),(38.4,3,6.4,8.7)]:B('Acoustic ceiling',x,y,3.43,w,d,.09,cream)
for x in [23,26,32,35,38]:
 for y in [11.5,13.3]:B('Diffuser',x,y,3.288,1.13,.55,.048,light)
for x in [16.2,17.8,19.4]:pendant(x,4,.61,.26)
library(38.32,7.04,5.2)
for y in [.3,3,5.8]:
 for x in [36.97,38.2,39.3]:B('Journals',x,y,1.68,.34,.23,.06,blue,.31)
 B('Library light',38.12,y,3.28,3,.33,.067,light)
F=7.13;level=3
for x in [12.4,16.84,18.68]:
 B('Vault tie',x,5.25,8.86,.093,8.86,.097,white)
 for y in [3,7.5]:disk('Theatre globe',x,y,8.78,.11,.13,light)
B('Cinema rug',16,5.27,7.15,5.32,3.9,.04,rug)
sofa(15.1,5.3,navy,pi/2);sofa(17.16,7.1,navy)
for k in [-1,1]:
 for j in [-1,1]:B('Game table support',12.3+k*.43,7.7+j*.43,7.48,.07,.07,.71,dark)
chair(12.3,8.6);chair(12.3,6.8,pi)
B('Courtyard return',21.49,16.97,4.56,.25,4.88,9.12,brick)
B('Tudor corner',41.46,10.69,4.58,.91,.24,9.16,brick)
B('West cheek',35.1,-.83,4.59,.26,2.47,9.18,cream)
for x in [14.09,21.49]:B('Center return',x,-.55,4.49,.26,1.83,8.98,brick)
for x,y in [(21.49,16.9),(41.03,12.5)]:
 for z in [.99,4.01,6.86]:
  if x>40 and z==4.01:continue
  B('Return sash',x+.14,y,z+.76,.044,1.07,1.52,navy)
  for dy in [-.55,0,.55]:B('Return upright',x+.19,y+dy,z+.76,.1,.067,1.61,white)
  for dz in [0,.76,1.52]:B('Return rail',x+.19,y,z+dz,.1,1.19,.073,white)
for x in [22,26,30.2,34.7,38.8]:
 for j in [-1,1]:B('Spout',x+j*.05,14.78,4.6,.098,.13,9.13,frame)
B('Stringcourse',31.3,14.69,6.28,19.61,.24,.2,stone)
B('Keystone',29.24,.06,3.26,.23,.59,.33,stone)
for x in [28.37,30.13]:
 B('Sconce',x,.015,2.66,.23,.24,.46,light)
 for z in [2.4,2.93]:B('Sconce cap',x,.015,z,.32,.35,.085,frame)
for o in list(asset.all_objects):
 if o.type!='MESH':continue
 c=sum((o.matrix_world@Vector(p) for p in o.bound_box),Vector())/8
 x=(c.x-353.5739)*U[0]+(c.y+150.7012)*U[1];y=(c.x-353.5739)*V[0]+(c.y+150.7012)*V[1]
 if 27.5<x<30.97 and 5<y<7.5 and .9<c.z<2.52:bpy.data.objects.remove(o,do_unlink=True)
finish()

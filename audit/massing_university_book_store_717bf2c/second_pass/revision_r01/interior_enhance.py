"""Add source-informed gondolas and lighting to the bookstore retail hall."""
import bpy, math
from mathutils import Vector
C=bpy.data.collections['Asset_massing_university_book_store_717bf2c']
def cube(n,loc,dim,mat):
 mesh=bpy.data.meshes.new(n); x,y,z=[v/2 for v in dim]; mesh.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(4,0,3,7)]); mesh.update(); ob=bpy.data.objects.new(n,mesh); C.objects.link(ob); ob.location=loc; ob.data.materials.append(mat); return ob
m=bpy.data.materials
wood=m['maple shelves']; white=m['painted white trim']; black=m['black merchandise']; gold=m['Purdue gold']; paper=m['book cream']; dark=m['dark sign and metal']
# Walls are white plaster behind retail display fixtures.
cube('interior west plaster',(-13.98,11.4,1.8),(.05,9,3.5),white)
cube('interior east plaster',(4.72,5.8,1.8),(.05,20,3.5),white)
# Grid joints and luminous diffusers retain the photographed acoustic ceiling character.
for x in [-12,-9,-6,-3,0,3]:
 for y in [-8,-4,0,4,8,12]:
  cube('fluorescent diffuser',(x,y,3.425),(.42,1.1,.02),white)
for y in [-11,-6,-1,4,9,14]:
 for x in [-11.5,-7.7]:
  cube('retail gondola back',(x,y,.85),(1.3,.18,1.55),wood)
  for z in [.25,.62,.99,1.36]:
   cube('retail gondola shelf',(x,y-.18,z),(1.35,.48,.05),wood)
   for j in range(4): cube('boxed shop goods',(x-.48+j*.32,y-.25,z+.12),(.24,.22,.22),[black,gold,paper][(j+int(y))%3])
# Hanging apparel on open metal rails.
for x,y in [(-11,-9),(-7,-3),(-10,7),(-7,11),(1,-4),(2,-10)]:
 for xx in [x-.72,x+.72]: cube('garment rack post',(xx,y,.85),(.055,.055,1.7),dark)
 cube('garment rack rail',(x,y,1.65),(1.5,.055,.055),dark)
 for j in range(7): cube('hanging sweatshirt',(x-.6+j*.2,y,1.18),(.16,.13,.7),[black,gold,paper][j%3])

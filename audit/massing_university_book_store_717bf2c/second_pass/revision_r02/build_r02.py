"""Apply R02 to the R01 asset. Open the R01 .blend in Blender 5.3.1 and run this script."""
import bpy, math, random
from mathutils import Vector
random.seed(68)
C=bpy.data.collections['Asset_massing_university_book_store_717bf2c']
bpy.context.preferences.filepaths.save_version=0
M=bpy.data.materials
brick=M['warm red masonry']; tan=M['camel tan EIFS']; white=M['painted white trim']; metal=M['aluminium']; dark=M['dark sign and metal']; wood=M['maple shelves']; gold=M['Purdue gold']; black=M['black merchandise']; paper=M['book cream']; blue=M['textbook sign blue']; floor=M['warm vinyl tile']
def box(n,loc,dim,mat):
 x,y,z=[v/2 for v in dim]; me=bpy.data.meshes.new(n); me.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.update(); o=bpy.data.objects.new(n,me); C.objects.link(o); o.location=loc; o.data.materials.append(mat); return o
def line(n,a,b,width,mat):
 d=Vector(b)-Vector(a); o=box(n,(Vector(a)+Vector(b))/2,(width,width,d.length),mat); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def label(name,body,loc,size,mat,rot):
 cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.006; ob=bpy.data.objects.new(name,cu); C.objects.link(ob); ob.location=loc; ob.rotation_euler=rot; cu.materials.append(mat)
def remove(prefix):
 for ob in list(C.objects):
  if ob.name.startswith(prefix): bpy.data.objects.remove(ob,do_unlink=True)
# Correct each seam by joining its exact sloping panel endpoints.
remove('standing seam')
for a,b in [(-11.1,-3.45),(-2.95,4.75),(5.25,12.95),(13.45,21.5)]:
 count=round((b-a)/.47)
 for i in range(count+1):
  y=a+(b-a)*i/count; line('west attached standing seam',(-14.26,y,4.67),(-15.61,y,3.67),.035,white)
for a,b,top,bot,depth in [(-9.4,-6.05,4.65,3.65,1.35),(-5.55,-1.45,6.5,3.5,1.65),(-.95,4.65,4.65,3.65,1.35),(5.1,19.65,3.95,2.95,1.2)]:
 count=round((b-a)/.47)
 for i in range(count+1):
  x=a+(b-a)*i/count; line('south attached standing seam',(x,-16.54,top+.02),(x,-16.53-depth,bot+.02),.035,white)
# A transmissive glass shader reveals actual openings, not opaque panels.
glass=M['store glazing']; glass.diffuse_color=(.45,.64,.65,.2); p=glass.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(.75,.87,.86,1); p.inputs['Roughness'].default_value=.08; p.inputs['Metallic'].default_value=0; p.inputs['Transmission Weight'].default_value=1; p.inputs['IOR'].default_value=1.45
# Plaster on the inside face formerly blocked the west doorway and display.
remove('interior west plaster')
# Widen the south entrance to fit the large central canopy, recess the doors and jambs.
for n in ('south brick pier','south entry header','south glass','south mullion','south rail','entry step'):
 for o in list(C.objects):
  if o.name.startswith(n) and ((n=='south brick pier' and -6.7<o.location.x<-4.7) or (n=='south entry header') or (n in ('south glass','south mullion','south rail') and -5.7<o.location.x<-2.3) or n=='entry step'): bpy.data.objects.remove(o,do_unlink=True)
box('south vestibule left reveal',(-5.50,-15.93,1.65),(.15,1.15,3.3),tan); box('south vestibule right reveal',(-1.48,-15.93,1.65),(.15,1.15,3.3),tan)
box('south recessed vestibule glass',(-3.49,-15.36,1.52),(3.95,.055,3.0),glass)
for x in [-5.45,-4.45,-3.49,-2.52,-1.53]: box('south vestibule door stile',(x,-15.40,1.55),(.07,.10,3.1),metal)
for z in [.1,2.7,3.06]: box('south vestibule door rail',(-3.49,-15.40,z),(4,.1,.07),metal)
for x in [-3.85,-3.15]: box('door pull',(x,-15.48,1.1),(.045,.12,.55),white)
for j in range(3): box('full width entrance step',(-3.49,-16.78-j*.27,.05+j*.055),(4.25,.55,.11),brick)
# Cornice layers, parapet caps and brick joints give the facades visible depth.
for z,d in [(6.55,.14),(6.72,.22),(6.88,.1)]:
 box('west molded frieze',(-14.54,5.3,z),(d,33.2,.09),white); box('south molded frieze',(-2.4,-16.78,z),(14.5,d,.09),white)
# Subtle running-bond material with scaled real-world bricks.
brick.use_nodes=True; nt=brick.node_tree; bs=nt.nodes.get('Principled BSDF'); tex=nt.nodes.new('ShaderNodeTexBrick'); tex.inputs['Color1'].default_value=(.32,.105,.065,1); tex.inputs['Color2'].default_value=(.43,.16,.09,1); tex.inputs['Mortar'].default_value=(.29,.24,.20,1); tex.inputs['Scale'].default_value=4; tex.inputs['Mortar Size'].default_value=.025; coord=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(coord.outputs['Generated'],tex.inputs['Vector']); nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
# Roof equipment: additional unit bodies, curbs and vents inferred from aerial.
for x,y,z in [(-10,5,4.92),(-7,12,4.92),(0,15,4.92),(1,1,4.92),(7,-4,6.83),(12,6,6.83),(17,-11,4.14)]:
 box('roof unit curb',(x,y,z+.08),(1.6,1.25,.16),dark); box('roof unit cabinet',(x,y,z+.48),(1.45,1.1,.72),metal)
 for i in range(4): box('roof unit grille',(x-.48+i*.32,y-.56,z+.48),(.035,.025,.55),dark)
# Denser department fixtures in both retail areas, preserving circulation aisles.
for x in [-12,-8,-1,2.4]:
 for y in [-8,-3,2,7,12]:
  box('display island base',(x,y,.18),(1.5,.75,.25),wood)
  for z in [.48,.84,1.2,1.56]:
   box('display island shelf',(x,y,z),(1.5,.75,.055),white)
   for i in range(5): box('display packaged merchandise',(x-.58+i*.29,y,z+.13),(.22,.48,.24),[black,gold,paper][(i+int(y))%3])
for x in [7,10.4,13.8,17.2]:
 for y in [-14.3,-11.4]:
  box('annex fixture base',(x,y,.2),(1.8,.65,.28),wood)
  for z in [.5,.85,1.2,1.55]:
   box('annex fixture shelf',(x,y,z),(1.8,.7,.055),white)
   for i in range(5): box('annex merchandise',(x-.7+i*.35,y,z+.11),(.27,.46,.2),[paper,black,gold][(i+int(x))%3])
for x in [6,9,12,15,18]:
 for y in [-15,-12,-10.3]: box('annex ceiling diffuser',(x,y,2.97),(.5,1,.035),white)
# Register lane, checkout equipment, textbook department portal and corner display.
box('checkout countertop',(-.9,-8,1.2),(4.2,1.25,.12),dark)
for x in [-2.1,-.5,.8]:
 box('register pedestal',(x,-7.92,1.24),(.15,.2,.18),dark); box('payment terminal',(x+.3,-8.32,1.31),(.22,.22,.1),black)
for x in [-3.8,3.8]: box('textbook portal post',(x,14.8,1.4),(.22,.25,2.8),blue)
box('textbook portal header',(0,14.8,2.8),(7.8,.3,.45),blue)
label('textbook portal lettering','TEXTBOOKS',(0,14.61,2.82),.34,white,(math.pi/2,0,0))
box('corner showcase plinth',(-11.9,-14, .55),(1.05,1.05,1.1),wood)
for i in range(3): box('corner totem display',(-11.9,-14,1.28+i*.45),(.65,.65,.4),[black,gold,paper][i])
box('postal service alcove counter',(3.5,11.7,.55),(1.3,2.0,1.1),wood)
label('postal alcove sign','POSTAL SERVICES',(3.4,11.65,2.55),.19,blue,(math.pi/2,0,math.pi/2))
# Cut the upper slab to form a plausible service stair opening, with treads and guardrails.
remove('upper floor east wing')
box('upper floor east west portion',(8.2,0,3.35),(5.1,18.6,.2),floor)
box('upper floor east north portion',(12.3,3.2,3.35),(3.1,12.2,.2),floor)
box('upper floor east south landing',(12.3,-8.4,3.35),(3.1,1.8,.2),floor)
for i in range(18):
 y=-7.1+i*.36; z=.095+i*.185; box('service stair tread',(12.1,y,z),(1.25,.38,.12),wood)
for x in [11.43,12.77]:
 line('service stair handrail',(x,-7.2,.95),(x,-.72,4.28),.06,metal)
 for i in range(0,18,3):
  y=-7.1+i*.36; z=.15+i*.185; line('service stair baluster',(x,y,z),(x,y,z+.92),.045,metal)
# keep only the designated library changed
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)

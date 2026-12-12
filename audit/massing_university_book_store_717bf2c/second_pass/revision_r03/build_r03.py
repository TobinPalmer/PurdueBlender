"""Apply once to the r02 asset (SHA in notes); save as r03 using Blender 5.3.1."""
import bpy, math, random
from mathutils import Vector
random.seed(717)
C=bpy.data.collections['Asset_massing_university_book_store_717bf2c']; M=bpy.data.materials
bpy.context.preferences.filepaths.save_version=0
brick=M['warm red masonry']; white=M['painted white trim']; metal=M['aluminium']; glass=M['store glazing']; tan=M['camel tan EIFS']; wood=M['maple shelves']; dark=M['dark sign and metal']; gold=M['Purdue gold']; black=M['black merchandise']; floor=M['warm vinyl tile']
def box(n,p,d,m):
 x,y,z=[v/2 for v in d]; me=bpy.data.meshes.new(n); me.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.update(); o=bpy.data.objects.new(n,me); C.objects.link(o); o.location=p; o.data.materials.append(m); return o
def line(n,a,b,w,m):
 d=Vector(b)-Vector(a); o=box(n,(Vector(a)+Vector(b))/2,(w,w,d.length),m); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
def remove(*names):
 for o in list(C.objects):
  if any(o.name.startswith(n) for n in names): bpy.data.objects.remove(o,do_unlink=True)
def mat(n,col,emit=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*col,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=.55
 if emit: p.inputs['Emission Color'].default_value=(*col,1); p.inputs['Emission Strength'].default_value=emit
 return m
def label(n,body,pos,size,rot,material,font=None):
 cu=bpy.data.curves.new(n,'FONT'); cu.body=body; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_line=.9; cu.extrude=.025
 if font: cu.font=font
 ob=bpy.data.objects.new(n,cu); C.objects.link(ob); ob.location=pos; ob.rotation_euler=rot; cu.materials.append(material); return ob
# Meter-scaled running bond projected from world position: horizontal coordinate is
# Y on west/east faces and X on north/south faces, with Z always as course height.
nt=brick.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); bs=nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value=.82; nt.links.new(bs.outputs[0],out.inputs['Surface'])
g=nt.nodes.new('ShaderNodeNewGeometry'); pos=nt.nodes.new('ShaderNodeSeparateXYZ'); norm=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],pos.inputs[0]); nt.links.new(g.outputs['Normal'],norm.inputs[0])
a=nt.nodes.new('ShaderNodeMath'); a.operation='ABSOLUTE'; nt.links.new(norm.outputs['X'],a.inputs[0]); mix=nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(a.outputs[0],mix.inputs[0]); nt.links.new(pos.outputs['X'],mix.inputs[1]); nt.links.new(pos.outputs['Y'],mix.inputs[2]); comb=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(mix.outputs[0],comb.inputs['X']); nt.links.new(pos.outputs['Z'],comb.inputs['Y']); tex=nt.nodes.new('ShaderNodeTexBrick'); tex.offset=.5; tex.offset_frequency=2; tex.inputs['Scale'].default_value=1; tex.inputs['Brick Width'].default_value=.215; tex.inputs['Row Height'].default_value=.066; tex.inputs['Mortar Size'].default_value=.004; tex.inputs['Color1'].default_value=(.32,.092,.052,1); tex.inputs['Color2'].default_value=(.46,.16,.092,1); tex.inputs['Mortar'].default_value=(.40,.35,.30,1); nt.links.new(comb.outputs[0],tex.inputs['Vector']); nt.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
# Restore measured west schedule; original geometry occupied door locations incorrectly.
remove('west masonry pier','west end masonry','west display glass','window sill masonry','white window jamb','white window rail','west door glazing','door stile')
openings=[(-3.55,-1.62,'win'),(-1.19,.51,'door'),(.94,2.87,'win'),(4.34,6.40,'win'),(8.39,10.46,'win'),(12.42,14.48,'win'),(19.05,20.92,'north')]; cursor=-11.4
for a,b,t in openings:
 if a>cursor: box('r03 west brick pier',(-14.17,(cursor+a)/2,1.75),(.3,a-cursor,3.5),brick)
 bottom,top=(1.15,3.05) if t=='win' and a<3 else ((1.28,3.21) if t=='win' else ((.25,3.4) if t=='north' else (.12,2.46)))
 if bottom: box('r03 west sill',(-14.17,(a+b)/2,bottom/2),(.3,b-a,bottom),brick)
 if top<3.5: box('r03 west lintel masonry',(-14.17,(a+b)/2,(top+3.5)/2),(.3,b-a,3.5-top),brick)
 xx=-14.10 if t=='win' else -13.96
 box('r03 west opening glazing',(xx,(a+b)/2,(bottom+top)/2),(.045,b-a,top-bottom),glass)
 for y in (a,(a+b)/2,b): box('r03 west frame',(xx-.035,y,(bottom+top)/2),(.1,.075,top-bottom),white if t=='win' else metal)
 for z in (bottom,top): box('r03 west frame',(xx-.035,(a+b)/2,z),(.1,b-a,.075),white if t=='win' else metal)
 if t=='north': box('r03 north transom rail',(xx-.04,(a+b)/2,2.52),(.1,b-a,.07),metal)
 if t!='win':
  for y in (a+.45,b-.45): box('r03 west door push bar',(xx-.09,y,1.12),(.09,.65,.045),metal)
 cursor=b
box('r03 west end pier',(-14.17,(cursor+21.95)/2,1.75),(.3,21.95-cursor,3.5),brick)
# Bright dimensional classic-serif signs, letter face toward street.
remove('west brick sign','west parapet sign','south sign')
font=bpy.data.fonts.load('C:/Windows/Fonts/georgia.ttf'); font.pack()
label('r03 south serif letters','UNIVERSITY\nBOOK STORE',(1.6,-16.625,2.35),.53,(math.pi/2,0,0),white,font)
label('r03 west serif letters','UNIVERSITY\nBOOK STORE',(-14.355,-6.6,2.4),.42,(math.pi/2,0,-math.pi/2),white,font)
label('r03 west raised sign','UNIVERSITY\nBOOK STORE',(-14.51,18.0,6.05),.39,(math.pi/2,0,-math.pi/2),white,font)
# Full-depth splayed glazed vestibule with readable double doors and transom.
remove('south vestibule','south recessed vestibule','door pull','full width entrance step')
for side in (-1,1):
 xo=-3.49+side*2.0; xi=-3.49+side*1.15
 line('r03 splayed jamb',(xo,-16.53,.42),(xo,-16.53,3.4),.08,metal); line('r03 splayed inner jamb',(xi,-15.35,.42),(xi,-15.35,3.4),.08,metal)
 for z in (.42,2.58,3.4): line('r03 splayed return frame',(xo,-16.53,z),(xi,-15.35,z),.065,metal)
 me=bpy.data.meshes.new('splayed glazing'); me.from_pydata([(xo,-16.53,.42),(xi,-15.35,.42),(xi,-15.35,3.4),(xo,-16.53,3.4)],[],[(0,1,2,3)]); ob=bpy.data.objects.new('r03 splayed glass',me); C.objects.link(ob); ob.data.materials.append(glass)
box('r03 recessed entrance glass',(-3.49,-15.35,1.91),(2.3,.035,2.98),glass)
for x in (-4.64,-3.49,-2.34): box('r03 double door stile',(x,-15.4,1.91),(.07,.09,2.98),metal)
for z in (.42,2.58,3.4): box('r03 entrance transom rail',(-3.49,-15.4,z),(2.3,.09,.07),metal)
for x in (-3.75,-3.23): box('r03 pull handle',(x,-15.47,1.4),(.04,.08,.48),metal)
for j in range(3): box('r03 porch step',(-3.49,-16.55-j*.28,.07+j*.07),(4.1,.55,.14),brick)
# Fix ground intersections without moving the building coordinate frame.
bpy.context.view_layer.update()
for o in C.objects:
 if o.type=='MESH':
  low=min((o.matrix_world @ Vector(v)).z for v in o.bound_box)
  if low < -.0001: o.location.z-=low
# Replace repetitive box stock with layered, varied objects and make circulation legible.
remove('display packaged merchandise','annex merchandise','corner totem display','checkout countertop','register pedestal','payment terminal')
fabric=[mat('r03 fabric '+str(i),c) for i,c in enumerate([(.035,.035,.035),(.68,.49,.18),(.76,.74,.68),(.24,.24,.25),(.38,.30,.2)])]
for x in (-12,-8,-1,2.4):
 for y in (-8,-3,2,7,12):
  for z in (.48,.84,1.2,1.56):
   for i in range(4):
    for k in range(2): box('r03 folded apparel',(x-.53+i*.35,y,z+.06+k*.065),(.30,.40,.06),fabric[(i+k+int(y))%5])
# Diverse hanging apparel: rail, hangers and shaped shirts in two merchandise zones.
for x,y in [(-11,-5),(-7,4),(-2,6),(1,-4),(7,-13),(14,-12)]:
 for xx in (x-.85,x+.85): line('r03 garment rack upright',(xx,y,.12),(xx,y,1.65),.045,metal)
 line('r03 garment rail',(x-.85,y,1.58),(x+.85,y,1.58),.045,metal)
 for i in range(8):
  xx=x-.7+i*.2; line('r03 hanger',(xx,y,1.55),(xx,y,1.42),.018,metal)
  box('r03 shirt',(xx,y,1.12),(.12,.48,.55),fabric[(i+int(x))%5])
# Real checkout with three registers and queue fixtures.
box('r03 checkout cabinet',(-6.3,-8, .55),(3.7,.9,1.1),wood); box('r03 checkout counter',(-6.3,-8,1.12),(3.9,1.05,.10),dark)
for x in (-7.5,-6.3,-5.1):
 box('r03 register stand',(x,-7.9,1.25),(.12,.16,.22),dark); box('r03 register screen',(x,-7.88,1.46),(.43,.10,.33),black); box('r03 card reader',(x+.3,-8.27,1.22),(.18,.2,.1),black)
# Photo-inspired carved totem and pedestal, visibly distinct from stacked cubes.
remove('corner showcase plinth'); box('r03 totem pedestal',(-11.9,-14,.53),(1.05,1.05,.9),white)
for z,r in ((1.25,.31),(1.78,.28),(2.27,.27)):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=r,location=(-11.9,-14,z)); o=bpy.context.object; o.name='r03 carved totem head';
 for c in list(o.users_collection): c.objects.unlink(o)
 C.objects.link(o); o.scale=(.86,.8,1.1); o.data.materials.append(wood)
 for dx in (-.1,.1): box('r03 totem eye',(-11.9+dx,-14.24,z+.035),(.07,.04,.045),black)
box('r03 totem cap',(-11.9,-14,2.55),(.52,.45,.12),dark)
# Ceiling grid, bright diffusers, tile joints, and usable lights saved in asset.
lightmat=mat('r03 luminous diffuser',(.86,.84,.75),1.5); grout=mat('r03 ceiling grid',(.63,.62,.58)); joint=mat('r03 subtle floor joints',(.50,.48,.44))
for x in [ -13.8+i*.61 for i in range(31) ]: box('r03 ceiling grid', (x,1.0,3.435),(.014,29,.012),grout)
for y in [ -12.9+i*1.22 for i in range(24) ]: box('r03 ceiling grid',(-4.7,y,3.435),(18.3,.014,.012),grout)
for x in (-11,-8,-2,1.5):
 for y in (-10,-6,-2,2,6,10,14): box('r03 lit troffer',(x,y,3.42),(.48,1.1,.024),lightmat)
for x in (-10,-4,2,9,16):
 for y in (-12,-4,5,13):
  d=bpy.data.lights.new('r03 retail light','AREA'); d.energy=110; d.shape='DISK'; d.size=2.2; o=bpy.data.objects.new('r03 retail light',d); C.objects.link(o); o.location=(x,y,2.9 if x<5 else 2.8)
for x in [-13.9+i*.61 for i in range(30)]: box('r03 floor tile joint',(x,1,.083),(.008,29,.004),joint)
for y in [-12.8+i*.61 for i in range(48)]: box('r03 floor tile joint',(-4.7,y,.083),(18,.008,.004),joint)
# Estimated upper-floor stockroom: accessible landing and simple office/overstock.
box('r03 upper work table',(8.1,4,3.9),(2,1,.12),wood)
for x in (6.4,8.4,10.4):
 for z in (3.75,4.2,4.65,5.1):
  box('r03 upper storage shelf',(x,7.7,z),(1.7,.6,.06),wood)
  for j in range(3): box('r03 stored carton',(x-.5+j*.5,7.7,z+.18),(.43,.45,.32),fabric[(j+2)%5])
# Complete the southwest ceiling around the open turret; keep grids off its void.
remove('r03 ceiling grid')
box('r03 south ceiling infill',(-7.18,-12.45,3.48),(4.75,8.0,.07),white)
box('r03 west ceiling infill',(-11.85,-9.9,3.48),(4.55,3.0,.07),white)
for x in [-13.8+i*.61 for i in range(31)]:
 y0 = -16.3 if x >= -9.55 else -11.4
 box('r03 ceiling grid',(x,(y0+15.5)/2,3.435),(.014,15.5-y0,.012),grout)
for y in [-16.0+i*1.22 for i in range(26)]:
 x0 = -13.9 if y >= -11.4 else -9.55
 box('r03 ceiling grid',((x0+4.5)/2,y,3.435),(4.5-x0,.014,.012),grout)
# Clear the obsolete checkout and open a route from the north entrance to retail.
remove('checkout counter','register screen','north stock partition')
box('r03 stock partition',(-3.65,16.4,1.7),(17,.15,3.4),white)
box('r03 north entry header',(-13.15,16.4,3.02),(2,.15,.76),white)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)

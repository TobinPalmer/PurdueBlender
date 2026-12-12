"""University Book Store second-pass reconstruction; dimensions in local metres.
Evidence and assumptions: research/second_pass/buildings/massing_university_book_store_717bf2c/.
Run with Blender 5.3 --background --python this file.
"""
import bpy, math, os, random
from mathutils import Vector
random.seed(68)
ID='massing_university_book_store_717bf2c'
root=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
out=os.path.join(root,'modular/buildings',ID+'.blend')
rev=os.path.join(root,'audit',ID,'second_pass/revision_r01')
os.makedirs(rev,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
 if c.name!='Collection': bpy.data.collections.remove(c)
col=bpy.data.collections.get('Collection'); col.name='Asset_'+ID
scene=bpy.context.scene; scene.name='Building_'+ID
scene.render.engine='CYCLES'; scene.cycles.samples=24
scene.render.resolution_x=1200; scene.render.resolution_y=850; scene.render.resolution_percentage=100
scene.world.color=(0.32,0.32,0.32)
def mat(n,c,metal=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=.65; p.inputs['Metallic'].default_value=metal; return m
brick=mat('warm red masonry',(.37,.13,.075)); stucco=mat('camel tan EIFS',(.66,.51,.34)); roof=mat('roof membrane',(.075,.074,.065)); white=mat('painted white trim',(.86,.84,.76)); silver=mat('aluminium',(.54,.57,.56),.45); glass=mat('store glazing',(.19,.29,.29),.15); dark=mat('dark sign and metal',(.035,.032,.027)); floor=mat('warm vinyl tile',(.72,.68,.59)); carpet=mat('charcoal carpet',(.17,.16,.14)); wood=mat('maple shelves',(.55,.36,.19)); blue=mat('textbook sign blue',(.05,.35,.8)); gold=mat('Purdue gold',(.72,.51,.12)); black=mat('black merchandise',(.055,.05,.045)); red=mat('book red',(.48,.11,.075)); paper=mat('book cream',(.82,.77,.64))
def box(n,loc,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m); return o
def mesh(n,verts,faces,m):
 me=bpy.data.meshes.new(n); me.from_pydata(verts,[],faces); me.update(); ob=bpy.data.objects.new(n,me); col.objects.link(ob); ob.data.materials.append(m); return ob
def text(n,body,loc,size,m,rot):
 cu=bpy.data.curves.new(n,'FONT'); cu.body=body; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=.008; ob=bpy.data.objects.new(n,cu); col.objects.link(ob); ob.location=loc; ob.rotation_euler=rot; cu.materials.append(m); return ob
def south_window(x,w,y=-16.5,z=2.05,h=2.5):
 box('south glass',(x,y,z),(w,.08,h),glass)
 for xx in [x-w/2,x,x+w/2]: box('south mullion',(xx,y-.07,z),(.065,.1,h+.12),silver)
 for zz in [z-h/2,z+h/2]: box('south rail',(x,y-.07,zz),(w,.1,.07),silver)
def west_window(y,w,z=2.18,h=1.93):
 box('west display glass',(-14.24,y,z),(.08,w,h),glass)
 for yy in [y-w/2,y,y+w/2]: box('white window jamb',(-14.31,yy,z),(.12,.085,h+.12),white)
 for zz in [z-h/2,z+h/2]: box('white window rail',(-14.31,y,zz),(.12,w,.09),white)
def awning_w(a,b):
 x=-14.25; verts=[(x,a,4.65),(x,b,4.65),(x-1.35,b,3.65),(x-1.35,a,3.65),(x,a,3.65),(x,b,3.65)]; mesh('west mansard canopy',verts,[(0,1,2,3),(4,5,2,3),(0,3,4),(1,5,2)],stucco)
 for i in range(int((b-a)/.47)+1):
  y=a+i*.47; o=box('standing seam',(-14.95,y,4.16),(.03,.025,1.70),white); o.rotation_euler[1]=math.radians(-53)
def awning_s(a,b,top=4.65,bottom=3.65,depth=1.35):
 y=-16.53; mesh('south mansard canopy',[(a,y,top),(b,y,top),(b,y-depth,bottom),(a,y-depth,bottom),(a,y,bottom),(b,y,bottom)],[(0,1,2,3),(4,5,2,3),(0,3,4),(1,5,2)],stucco)
 for i in range(int((b-a)/.47)+1):
  x=a+i*.47; o=box('standing seam',(x,y-depth/2,(top+bottom)/2),(.025,.03,math.hypot(depth,top-bottom)),white); o.rotation_euler[0]=math.atan2(depth,top-bottom)
# Floors and roof planes, independent structural zones. The real chamfer is retained.
box('main retail floor',(-4.65,2.8,.04),(19,38,.08),floor)
box('south east retail floor',(12.45,-13.1,.04),(15,6.8,.08),floor)
box('east wing floor',(9.7,.0,.04),(8.4,19,.08),floor)
box('main roof north',(-4.65,2.5,4.78),(19,27.8,.16),roof)
box('main roof south east',(-2.35,-13.9,4.78),(14.4,5,.16),roof)
box('north roof',(-4.65,19.2,4.64),(19,5.6,.12),white)
box('two storey wing roof',(9.7,0,6.75),(8.4,19,.14),roof)
box('one storey wing roof',(12.45,-13.1,4.06),(15,6.8,.14),roof)
# rear and east walls
box('north brick rear',(-4.65,21.95,2.53),(19,.28,5.06),brick)
box('east wing east wall',(13.9,0,3.4),(.25,19,6.8),brick)
box('east wing north wall',(9.6,9.45,3.4),(8.7,.25,6.8),brick)
box('east wing south upper wall',(9.6,-9.55,5.45),(8.7,.25,2.6),brick)
box('annex east wall',(19.9,-13.1,2.05),(.25,6.8,4.1),stucco)
box('annex north return',(17,-9.65,2.05),(5.8,.25,4.1),stucco)
# west wall segment construction with true openings; bay extents, glazing and doors
openings=[(-9.7,-7.6,'window'),(-5.9,-3.8,'window'),(-2.1,0,'window'),(1.1,3.2,'window'),(4.9,7,'door'),(8.2,10.3,'window'),(15.5,17.8,'door')]
# wall exists from -11.4 to 21.9; holes between sill and lintel
cursor=-11.4
for a,b,typ in openings:
 if a>cursor: box('west masonry pier',(-14.17,(cursor+a)/2,1.75),(.3,a-cursor,3.5),brick)
 if typ=='window': box('window sill masonry',(-14.17,(a+b)/2,.62),(.3,b-a,1.24),brick); west_window((a+b)/2,b-a)
 else:
  box('west door glazing',(-14.18,(a+b)/2,1.3),(.1,b-a,2.6),glass)
  for yy in [a,(a+b)/2,b]: box('door stile',(-14.28,yy,1.35),(.12,.07,2.7),silver)
 cursor=b
box('west end masonry',(-14.17,(cursor+21.95)/2,1.75),(.3,21.95-cursor,3.5),brick)
box('west high brick wall',(-14.17,5.3,3.96),(.3,33.3,.92),brick)
box('west tan parapet',(-14.17,5.3,5.75),(.6,33.3,2.55),stucco)
for y in [-11.3,-3.2,5.0,13.2,21.8]: box('west parapet pilaster',(-14.44,y,5.2),(.35,.38,3.7),stucco)
for a,b in [(-11.1,-3.45),(-2.95,4.75),(5.25,12.95),(13.45,21.5)]: awning_w(a,b)
text('west brick sign','UNIVERSITY\nBOOK STORE',(-14.38,-7.0,3.05),.36,white,(math.pi/2,0,-math.pi/2))
text('west parapet sign','UNIVERSITY BOOK STORE',(-14.50,17.2,6.93),.28,dark,(math.pi/2,0,-math.pi/2))
# south wall and openings
for a,b in [(-9.7,-9.0),(-6.6,-4.75),(-2.45,4.8)]: box('south brick pier',((a+b)/2,-16.46,1.75),(b-a,.28,3.5),brick)
box('south window sill',(-7.8,-16.46,.39),(2.4,.28,.78),brick)
box('south window header',(-7.8,-16.46,3.46),(2.4,.28,.28),brick)
box('south entry header',(-3.6,-16.46,3.46),(2.3,.28,.28),brick)
# glazing sits on facade; recess impressions in dark panel
for x,w in [(-7.8,2.4),(-3.6,2.3)]: south_window(x,w,z=2.05 if x == -7.8 else 1.53,h=2.5 if x == -7.8 else 2.86)
box('south parapet',(-2.4,-16.46,5.25),(14.6,.55,3.5),stucco)
for x in [-9.6,-5.8,-1.2,4.9]: box('south pilaster',(x,-16.75,5.1),(.42,.38,3.8),stucco)
awning_s(-9.4,-6.05); awning_s(-5.55,-1.45,6.5,3.5,1.65); awning_s(-.95,4.65)
for j in range(3): box('entry step',(-3.55,-17.6-j*.25,.07+j*.07),(3.2,.5,.14),brick)
text('south sign','UNIVERSITY\nBOOK STORE',(1.6,-16.64,2.55),.38,white,(math.pi/2,0,0))
box('annex south west pier',(6.65,-16.55,1.65),(3.4,.25,3.3),brick)
box('annex south east pier',(16.9,-16.55,1.65),(6,.25,3.3),brick)
box('annex south sill',(11,-16.55,.25),(5.5,.25,.5),brick)
box('annex south header',(11,-16.55,3.15),(5.5,.25,.3),brick)
south_window(11.0,5.5,-16.7,1.65,2.3)
awning_s(5.1,19.65,3.95,2.95,1.2)
# chamfered SW showcase tower with glass faces and octagonal lantern
p=[(-14.2,-11.4),(-14.2,-13.0),(-10.4,-16.55),(-9.6,-16.55)]
for i in range(3):
 a,b=p[i],p[i+1]; mid=((a[0]+b[0])/2,(a[1]+b[1])/2); length=math.dist(a,b); ang=math.atan2(b[1]-a[1],b[0]-a[0]);
 for z,h,m in [(0.39,.78,brick),(3.12,4.68,glass),(5.62,.32,stucco),(6.05,.55,glass),(6.85,1.05,stucco)]:
  o=box('tower faceted panel',(mid[0],mid[1],z),(length,.14,h),m); o.rotation_euler[2]=ang
 for t in [0,.5,1]:
  x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t; box('tower vertical mullion',(x,y,3.35),(.12,.12,5.3),silver)
 for z in [3.0,5.4,6.5]:
  o=box('tower horizontal rail',(mid[0],mid[1],z),(length,.18,.12),silver); o.rotation_euler[2]=ang
cx,cy=-11.95,-14.3; rad=1.75
for i in range(8):
 a=i*math.tau/8; b=(i+1)*math.tau/8; x1,y1=cx+rad*math.cos(a),cy+rad*math.sin(a); x2,y2=cx+rad*math.cos(b),cy+rad*math.sin(b); mid=((x1+x2)/2,(y1+y2)/2); length=math.hypot(x2-x1,y2-y1); ang=math.atan2(y2-y1,x2-x1)
 o=box('lantern glazing',(mid[0],mid[1],9.2),(length,.07,2.15),glass); o.rotation_euler[2]=ang
 box('lantern post',(x1,y1,9.2),(.11,.11,2.3),white)
 for z in [8.1,9.2,10.3]:
  o=box('lantern sash',(mid[0],mid[1],z),(length,.12,.1),white); o.rotation_euler[2]=ang
mesh('octagonal lantern roof',[(cx+rad*1.2*math.cos(i*math.tau/8),cy+rad*1.2*math.sin(i*math.tau/8),10.45) for i in range(8)]+[(cx,cy,12.7)],[(i,(i+1)%8,8) for i in range(8)],stucco)
box('chimney',(3.3,6,6.5),(1.05,1.05,3.7),brick); box('chimney cap',(3.3,6,8.4),(1.2,1.2,.14),white)
for x,y,z in [(-3,8,5),(1,-5,5),(10,3,6.9),(15,-12,4.2)]: box('roof HVAC',(x,y,z+.4),(1.5,1.1,.8),silver)
# interiors: merchandising, realistic circulation aisles and named departments.
box('main ceiling north',(-4.65,4,3.48),(19,24.7,.07),white)
box('main ceiling south',(0,-12.6,3.48),(9.6,8,.07),white)
box('annex ceiling',(12.45,-13.05,3.02),(14.7,6.6,.06),white)
box('upper floor east wing',(9.7,0,3.35),(8.1,18.6,.2),floor)
for y in [-10.8,-5,.8,6.6,12.4]:
 box('structural column',(-4.6,y,1.76),(.38,.38,3.35),white)
 box('slatwall column wrap',(-4.6,y,1.13),(.72,.72,2.1),wood)
for x in [-10.8,-7.2,-.7,2.5]:
 for y in [-7,-1,5,11]: box('fluorescent ceiling troffer',(x,y,3.41),(.55,1.17,.04),white)
# carpet rectangle and bookshelf gondolas
box('textbook carpet',(-.6,7,.09),(8.3,15,.03),carpet)
for x in [-2.8,.4,3.1]:
 for y in [3,7.5,12]:
  box('bookcase back',(x,y,1.0),(1.6,.25,1.8),wood)
  for z in [.3,.7,1.1,1.5]:
   box('bookcase shelf',(x,y-.18,z),(1.65,.5,.07),wood)
   for i in range(9): box('book volume',(x-.72+i*.17,y-.25,z+.15),(.13,.2,.27),[paper,black,red,gold][(i+int(y))%4])
text('department sign','TEXTBOOKS',(1,15.9,2.85),.55,blue,(math.pi/2,0,0))
for y in [-6,0,6]:
 box('display table',(-9,y,.82),(2,1,.12),wood)
 for x in [-9.8,-8.2]:
  for dy in [-.35,.35]: box('table leg',(x,y+dy,.43),(.08,.08,.8),dark)
 for j in range(5): box('folded apparel',(-9.7+j*.34,y,.94),(.28,.7,.12),[black,gold,paper][j%3])
box('checkout counter',(-.9,-8,.58),(4,1.1,1.16),wood)
for x in [-2.1,-.5,.8]: box('register screen',(x,-7.9,1.4),(.38,.1,.4),dark)
box('north stock partition',(-4.65,16.4,1.7),(19,.15,3.4),white)
# Shared enhancement script runs before the library is saved.
exec(compile(open(os.path.join(rev,'interior_enhance.py'), encoding='utf8').read(), 'interior_enhance.py', 'exec'))
# Lighting/cameras are not in exported asset collection.
aux=bpy.data.collections.new('Review setup'); scene.collection.children.link(aux)
def moveaux(o):
 for c in list(o.users_collection): c.objects.unlink(o)
 aux.objects.link(o)
def camera(name,pos,target,lens=38):
 bpy.ops.object.camera_add(location=pos); o=bpy.context.object; o.name=name; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler(); o.data.lens=lens; moveaux(o); return o
bpy.ops.object.light_add(type='AREA',location=(-25,-35,45)); light=bpy.context.object; light.data.energy=40000; light.data.shape='DISK'; light.data.size=30; moveaux(light)
bpy.ops.object.light_add(type='SUN',location=(0,0,25)); sun=bpy.context.object; sun.rotation_euler=(.4,-.5,-.5); sun.data.energy=2.0; moveaux(sun)
cam=camera('southwest overview',(-48,-59,28),(0,1,4),40); scene.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=out)
scene.render.filepath=os.path.join(rev,'southwest.png'); bpy.ops.render.render(write_still=True)
cam.location=(-43,35,22); cam.rotation_euler=(Vector((-3,2,4))-cam.location).to_track_quat('-Z','Y').to_euler(); scene.render.filepath=os.path.join(rev,'northwest.png'); bpy.ops.render.render(write_still=True)

cam.location=(-10,-12,2.1); cam.rotation_euler=(Vector((-2,5,1.7))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=20; scene.render.filepath=os.path.join(rev,'interior.png'); bpy.ops.render.render(write_still=True)

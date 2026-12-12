import bpy, math, os
from mathutils import Vector
ID='massing_alpha_kappa_lambda_88dda6c'
a=bpy.data.collections['Asset_'+ID]; root=bpy.data.objects['AssetRoot']
bpy.context.preferences.filepaths.save_version=0
def mat(n,c,r=.75):
 m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;return m
def box(n,x1,x2,y1,y2,z1,z2,m):
 me=bpy.data.meshes.new(n);me.from_pydata([(x1,y1,z1),(x2,y1,z1),(x2,y2,z1),(x1,y2,z1),(x1,y1,z2),(x2,y1,z2),(x2,y2,z2),(x1,y2,z2)],[],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]);me.update();o=bpy.data.objects.new(n,me);a.objects.link(o);o.parent=root;o.data.materials.append(m);return o
def beam(n,p,q,w,m):
 d=Vector(q)-Vector(p);bpy.ops.mesh.primitive_cube_add(size=1,location=(Vector(p)+Vector(q))/2);o=bpy.context.object;o.name=n;o.scale=(w,w,d.length);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection):c.objects.unlink(o)
 a.objects.link(o);o.parent=root;o.data.materials.append(m)
white=mat('r03 painted ivory',(.83,.82,.77)); oak=mat('r03 stained oak',(.20,.095,.048)); dark=mat('r03 dark metal',(.045,.043,.038)); stone=mat('r03 limestone',(.57,.55,.51)); textile=mat('r03 upholstery',(.25,.20,.17),.95); cushion=mat('r03 linen',(.57,.50,.39),.95); rug=mat('r03 woven rug',(.28,.20,.14),.95); cream=mat('r03 warm plaster',(.72,.68,.59)); light=mat('r03 luminous diffuser',(.9,.86,.72)); brick=bpy.data.materials['AKL variegated red brown masonry'];roof=bpy.data.materials['AKL charcoal shingle']
# Mortar pattern uses world coordinates: horizontal distance along either axis and vertical height.
nt=brick.node_tree; ns=nt.nodes; links=nt.links;p=ns.get('Principled BSDF');p.inputs['Roughness'].default_value=.9
geo=ns.new('ShaderNodeNewGeometry');sep=ns.new('ShaderNodeSeparateXYZ');links.new(geo.outputs['Position'],sep.inputs[0]);add=ns.new('ShaderNodeMath');add.operation='ADD';links.new(sep.outputs['X'],add.inputs[0]);links.new(sep.outputs['Y'],add.inputs[1]);comb=ns.new('ShaderNodeCombineXYZ');links.new(add.outputs[0],comb.inputs['X']);links.new(sep.outputs['Z'],comb.inputs['Y']);bt=ns.new('ShaderNodeTexBrick');bt.offset=0.5;bt.offset_frequency=2;bt.inputs['Scale'].default_value=5;bt.inputs['Brick Width'].default_value=1.03;bt.inputs['Row Height'].default_value=.34;bt.inputs['Mortar Size'].default_value=.025;bt.inputs['Color1'].default_value=(.20,.065,.04,1);bt.inputs['Color2'].default_value=(.37,.15,.09,1);bt.inputs['Mortar'].default_value=(.40,.36,.31,1);links.new(comb.outputs[0],bt.inputs['Vector']);links.new(bt.outputs['Color'],p.inputs['Base Color']);bump=ns.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.025;links.new(bt.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],p.inputs['Normal'])
p=roof.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.96;p.inputs['Specular IOR Level'].default_value=0.0
# Remove the dark, widely spaced terrace rails and replace with white pickets.
for o in list(a.objects):
 if o.name.startswith(('terrace rail','terrace baluster')):bpy.data.objects.remove(o,do_unlink=True)
for y in (133.55,143.6):
 for z in (1.88,2.68):box('r03 terrace horizontal rail',-383.5,-379.9,y-.035,y+.035,z,z+.06,white)
 for i in range(25):
  x=-383.45+i*.145;box('r03 terrace white picket',x,x+.035,y-.025,y+.025,1.82,2.72,white)
# Replace abbreviated sign with broader panel, plinth and lettered face.
for o in list(a.objects):
 if o.name.startswith(('sign limestone panel','sign arched crown','monument AKL')):bpy.data.objects.remove(o,do_unlink=True)
box('r03 monument panel',-378.12,-377.69,140.08,141.82,.25,1.91,stone)
box('r03 monument plinth',-378.22,-377.58,139.99,141.91,.12,.30,stone)
def text(body,y,z,size):
 bpy.ops.object.text_add(location=(-377.66,y,z),rotation=(math.pi/2,0,math.pi/2));o=bpy.context.object;o.name='r03 monument inscription';o.data.body=body;o.data.size=size;o.data.extrude=.002;o.data.materials.append(dark)
 for c in list(o.users_collection):c.objects.unlink(o)
 a.objects.link(o);o.parent=root
text('ΑΚΛ',140.36,1.04,.46);text('ALPHA KAPPA LAMBDA',140.19,.72,.115);text('KAPPA CHAPTER  EST. 1934',140.23,.55,.08)
# Fireplace opening and mantel; grounded upholstered furniture and textile details.
box('r03 fireplace dark opening',-386.43,-386.37,146.45,147.55,1.10,2.10,dark)
for x,y,z in [(-391.8,144.5,1.05),(-394.8,132.2,1.78)]:
 box('r03 sofa lower plinth',x+.08,x+1.82,y+.04,y+.76,z+.08,z+.23,textile)
 for xx in (x+.12,x+1.72):
  for yy in (y+.08,y+.66):box('r03 sofa foot',xx,xx+.08,yy,yy+.08,z,z+.12,oak)
 for i in range(3):box('r03 sofa cushion',x+.2+i*.5,x+.67+i*.5,y+.08,y+.59,z+.55,z+.64,cushion)
for x in (-390.7,-389.65):
 for y in (145.77,146.22):box('r03 coffee table leg',x,x+.07,y,y+.07,1.05,1.45,oak)
box('r03 living rug',-391.5,-388.8,144.8,147.1,1.052,1.065,rug)
# Oak casing, wainscot and baseboards in reception (placement inferred).
for x in (-392.75,-385.92):
 box('r03 reception baseboard',x-.045,x+.045,148.7,152.65,1.08,1.2,oak)
 for y in (149.0,149.7,150.4,151.1,151.8,152.5):
  for z in (1.25,1.99):box('r03 reception panel horizontal molding',x-.065,x+.065,y,y+.52,z,z+.035,oak)
# Hall furnishings: a sideboard, framed notice and table lamps, retaining clear circulation.
box('r03 sideboard cabinet',-388.7,-387.1,148.7,149.12,1.08,1.86,oak)
for x in (-388.62,-387.87,-387.16):box('r03 cabinet divider',x,x+.035,149.12,149.15,1.15,1.8,stone)
# Stair rails and balusters, connecting the modeled flights.
for x in (-392.78,-391.03):
 beam('r03 stair handrail',(x,148.65,2.0),(x,152.2,5.08),.07,oak)
 for i in range(8):
  y=148.7+i*.48;z=1.05+(i*2+1)*3.23/15;box('r03 stair baluster',x-.025,x+.025,y,y+.05,z,z+.85,white)
# Study desks gain drawer fronts and shelves. Original desk legs and chair legs retained.
for floor in (1.05,4.28,7.35):
 for y in (143.3,146.0,148.7,151.4,154.1):
  for dy in (0,1.25):
   box('r03 desk drawer',-402.8,-402.2,y+dy+.08,y+dy+.75,floor+.53,floor+.69,oak)
   box('r03 desk shelf',-403.2,-403.06,y+dy,y+dy+.84,floor+1.4,floor+1.46,oak)
# Window and foyer opening casing, and properly visible door knob.
for y in (136.90,138.95):box('r03 foyer casing',-384.08,-384.0,y-.055,y+.055,1.78,4.5,white)
box('r03 foyer door knob',-383.98,-383.91,138.20,138.27,2.72,2.79,stone)
for y in (135.5,136.65,139.2,140.35):box('r03 foyer window casing',-384.08,-384.01,y-.035,y+.035,2.3,4.2,white)
out=os.path.join(os.path.dirname(__file__),'candidate.blend');bpy.ops.wm.save_as_mainfile(filepath=out)

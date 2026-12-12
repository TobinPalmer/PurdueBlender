import bpy, math, os
from mathutils import Vector
ID='massing_alpha_kappa_lambda_88dda6c'
asset=bpy.data.collections['Asset_'+ID]
root=bpy.data.objects['AssetRoot']
bpy.context.preferences.filepaths.save_version=0
out=os.path.join(os.path.dirname(__file__),'candidate.blend')
def mat(n,c,rough=.7,metal=0):
 m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal; return m
def box(n,x1,x2,y1,y2,z1,z2,m):
 vs=[(x1,y1,z1),(x2,y1,z1),(x2,y2,z1),(x1,y2,z1),(x1,y1,z2),(x2,y1,z2),(x2,y2,z2),(x1,y2,z2)]; mesh(n,vs,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m)
def mesh(n,vs,fs,m):
 me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new(n,me); asset.objects.link(o); o.parent=root; o.data.materials.append(m); return o
def beam(n,a,b,width,m):
 mid=(Vector(a)+Vector(b))/2; d=Vector(b)-Vector(a); bpy.ops.mesh.primitive_cube_add(size=1,location=mid); o=bpy.context.object; o.name=n; o.scale=(width,width,d.length); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(o.users_collection): c.objects.unlink(o)
 asset.objects.link(o); o.parent=root; o.data.materials.append(m)
white=mat('r02 warm white paint',(.83,.82,.77)); plaster=mat('r02 pale plaster',(.78,.77,.72)); wood=mat('r02 honey oak',(.31,.14,.06)); dark=mat('r02 bronze frames',(.055,.045,.035),.35,.3); glass=mat('r02 reflective glazing',(.12,.19,.20),.16,.15); stone=mat('r02 limestone',(.58,.56,.50)); tile=mat('r02 VCT warm tile',(.59,.56,.49)); roof=bpy.data.materials['AKL charcoal shingle']; brick=bpy.data.materials['AKL variegated red brown masonry']
# Scaled procedural materials: generated texture coordinates are replaced with world coordinates.
def pattern(m,scale,c1,c2,mortar=False):
 nt=m.node_tree; nodes=nt.nodes; links=nt.links; p=nodes.get('Principled BSDF'); tex=nodes.new('ShaderNodeTexBrick' if mortar else 'ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=scale
 if mortar:
  tex.inputs['Color1'].default_value=(*c1,1); tex.inputs['Color2'].default_value=(*c2,1); tex.inputs['Mortar'].default_value=(.27,.23,.20,1); tex.inputs['Mortar Size'].default_value=.025; tex.inputs['Brick Width'].default_value=.55; tex.inputs['Row Height'].default_value=.24
 else:
  ramp=nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(*c1,1); ramp.color_ramp.elements[1].color=(*c2,1); links.new(tex.outputs['Fac'],ramp.inputs[0]); links.new(ramp.outputs[0],p.inputs['Base Color'])
 coord=nodes.new('ShaderNodeTexCoord'); links.new(coord.outputs['Object'],tex.inputs['Vector'])
 if mortar: links.new(tex.outputs['Color'],p.inputs['Base Color'])
 bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.17; bump.inputs['Distance'].default_value=.035; links.new(tex.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs['Normal'],p.inputs['Normal'])
pattern(brick,7,(.25,.085,.05),(.34,.125,.075)); pattern(roof,24,(.045,.046,.045),(.13,.13,.12))
# Stacked white opaque spandrel panels on the historic west and courtyard window bays.
for x,ys in [(-403.81,[144.6,147.3,150,152.7,155.4]),(-401.71,[160.5,167.2]),(-392.59,[160.5,167.2])]:
 for y in ys:
  for z0,z1 in [(2.75,4.55),(5.8,7.1)]:
   box('r02 opaque inter-floor spandrel',x-.025,x+.025,y-.675,y+.675,z0,z1,white)
  for yy in [y-.675,y,y+.675]: box('r02 stack mullion',x-.04,x+.04,yy-.025,yy+.025,1.5,8.35,white)
for z0,z1 in [(2.95,4.25),(5.75,7)]: box('r02 courtyard white spandrel',-388.35,-386.15,152.99,153.04,z0,z1,white)
for x in [-388.35,-387.25,-386.15]: box('r02 courtyard stack mullion',x-.035,x+.035,152.98,153.06,1.05,8.3,white)
# Alter existing solid door into a glazed assembly with oak center leaf and sidelights.
for o in list(asset.objects):
 if o.name.startswith('V1 east glazing') and o.data.materials and o.data.materials[0].name=='AKL stained oak': bpy.data.objects.remove(o,do_unlink=True)
x=-383.84
box('r02 front door oak',x-.03,x+.03,137.53,138.37,1.78,3.91,wood)
for y in [137.08,138.4]: box('r02 foyer sidelight',x-.025,x+.025,y,y+.42,1.79,3.91,glass)
box('r02 rectangular transom',x-.025,x+.025,137.02,138.88,3.93,4.45,glass)
for y in [137.02,137.5,138.39,138.88]: box('r02 door jamb',x-.12,x+.12,y-.035,y+.035,1.78,4.46,white)
for z in [3.92,4.45]: box('r02 transom rail',x-.12,x+.12,137,138.9,z-.035,z+.035,white)
# White interior plaster on entrance wall, frame and high triangular glazing.
for y1,y2 in [(131.65,136.92),(139,143.65)]: box('r02 white foyer wall lining',-384.02,-383.99,y1,y2,1.78,6.7,plaster)
box('r02 foyer upper plaster',-384.015,-383.99,136.92,139.0,4.45,6.7,plaster)
mesh('r02 triangular transom',[(-384.03,137.02,4.48),(-384.03,138.88,4.48),(-384.03,137.95,5.38)],[(0,1,2)],glass)
for a,b in [((x-.2,137.02,4.48),(x-.2,137.95,5.38)),((x-.2,137.95,5.38),(x-.2,138.88,4.48)),((x-.2,137.95,4.48),(x-.2,137.95,5.38))]: beam('r02 gable transom trim',a,b,.07,white)
box('r02 foyer crown',-384.13,-383.99,131.65,143.65,5.72,5.85,white)
for i in range(48):
 y=131.8+i*.245; box('r02 foyer dentil',-384.2,-384.02,y,y+.09,5.64,5.73,white)
# South cross gable and stepped chimney shoulder.
mesh('r02 south cross gable', [(-394.4,131.08,6.75),(-388.6,131.08,6.75),(-391.5,131.08,8.65),(-394.4,135.4,6.75),(-388.6,135.4,6.75),(-391.5,135.4,8.65)],[(0,1,2),(0,3,5,2),(1,2,5,4)],roof)
mesh('r02 chimney shoulder',[(-385.9,146.32,7),(-384.82,146.32,7),(-384.82,147.88,7),(-385.9,147.88,7),(-385.65,146.45,8),(-385.05,146.45,8),(-385.05,147.75,8),(-385.65,147.75,8)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],brick)
beam('r02 flagpole',(-378.5,145,0),(-378.5,145,10),.09,white)
# Reception room, inferred location in the courtyard wing, finished after I2.
box('r02 reception tile floor',-392.8,-385.85,148.6,152.69,1.05,1.075,tile)
box('r02 reception ceiling',-392.8,-385.85,148.65,152.68,3.60,3.64,plaster)
for x in [-392.7,-391.48,-390.26,-389.04,-387.82,-386.6]: box('r02 reception ceiling grid',x,x+.025,148.65,152.68,3.57,3.60,white)
for y in [148.7,149.31,149.92,150.53,151.14,151.75,152.36]: box('r02 reception ceiling grid',-392.8,-385.85,y,y+.025,3.57,3.60,white)
for x in [-391.5,-388.2]: box('r02 reception troffer',x,x+1.0,149.4,149.9,3.55,3.58,white)
for x in [-392.85,-385.82]:
 box('r02 reception plaster upper',x-.05,x+.05,148.7,152.65,2.25,3.58,plaster)
 box('r02 reception wainscot',x-.04,x+.04,148.7,152.65,1.08,2.17,wood); box('r02 wainscot cap',x-.09,x+.09,148.7,152.65,2.17,2.25,wood)
 for y in [148.85,149.55,150.25,150.95,151.65,152.35]: box('r02 raised panel stile',x-.075,x+.075,y,y+.055,1.15,2.12,wood)
# Court-facing exit uses glazed bronze frame in pre-existing opening.
box('r02 storefront glazing',-392.84,-392.79,153.03,154.75,1.08,2.93,glass)
for y in [153.03,153.85,154.75]: box('r02 storefront frame',-392.88,-392.75,y-.035,y+.035,1.08,2.95,dark)
box('r02 storefront transom bar',-392.88,-392.75,153.03,154.75,2.5,2.56,dark)
# Furnish reception and improve grounded chairs.
for x in [-392.1,-386.7]:
 for y in [149,150.15,151.3]:
  box('r02 reception chair seat',x,x+.5,y,y+.5,1.48,1.55,wood); box('r02 reception chair back',x,x+.5,y+.45,y+.52,1.55,2.02,wood)
  for xx in [x+.04,x+.42]:
   for yy in [y+.04,y+.42]: box('r02 chair leg',xx,xx+.04,yy,yy+.04,1.08,1.48,dark)
for o in list(asset.objects):
 if o.name.startswith('interior chair'):
  x1=min((o.matrix_world @ Vector(v)).x for v in o.bound_box); x2=max((o.matrix_world @ Vector(v)).x for v in o.bound_box); y1=min((o.matrix_world @ Vector(v)).y for v in o.bound_box); y2=max((o.matrix_world @ Vector(v)).y for v in o.bound_box); z=min((o.matrix_world @ Vector(v)).z for v in o.bound_box)
  for xx in [x1+.03,x2-.07]:
   for yy in [y1+.03,y2-.07]: box('r02 study chair leg',xx,xx+.04,yy,yy+.04,z-.4,z,dark)
  box('r02 study chair back',x1,x2,y2-.06,y2,z,z+.5,wood)
bpy.ops.wm.save_as_mainfile(filepath=out)

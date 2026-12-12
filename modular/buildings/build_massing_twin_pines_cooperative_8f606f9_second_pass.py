from pathlib import Path as _Path
import os as _os
_repo = _Path(__file__).resolve().parents[1]
import bpy, math, os
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
 if c.name!='Collection': bpy.data.collections.remove(c)
c=bpy.data.collections.new('Asset_massing_twin_pines_cooperative_8f606f9'); bpy.context.scene.collection.children.link(c); bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[c.name]
root=bpy.data.objects.new('AssetRoot',None); c.objects.link(root)
def mat(n,col,metal=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*col,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=.65; p.inputs['Metallic'].default_value=metal; return m
siding=mat('Warm gray sage clapboard',(.50,.55,.48)); white=mat('Warm white trim',(.86,.84,.77)); olive=mat('Olive shutters and door',(.10,.14,.11)); roof=mat('Weathered charcoal shingles',(.12,.14,.15)); brick=mat('Red brown brick',(.29,.14,.095)); stone=mat('Foundation stone',(.30,.29,.27)); glass=mat('Glazing',(.19,.27,.28)); wood=mat('Oak',(.34,.19,.09)); floor=mat('Floor',(.19,.105,.06)); plaster=mat('Interior warm white',(.77,.74,.67)); steel=mat('Stainless steel',(.45,.47,.46),.7); dark=mat('Iron',(.035,.04,.035))
def box(n,loc,dim,m):
 x,y,z=(v/2 for v in dim)
 verts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 me=bpy.data.meshes.new(n); me.from_pydata(verts,[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]);me.update()
 o=bpy.data.objects.new(n,me);c.objects.link(o);o.location=loc;o.data.materials.append(m);o.parent=root;return o
def mesh(n,verts,faces,m):
 me=bpy.data.meshes.new(n); me.from_pydata(verts,[],faces); me.update(); o=bpy.data.objects.new(n,me); c.objects.link(o); o.data.materials.append(m); o.parent=root; return o
def wall(n,axis,coord,a,b,openings):
 sign= -1 if (axis=='x' and coord<70) or (axis=='y' and coord<-330) else 1
 # Break wall into grid avoiding all window and door rectangles
 xs=sorted(set([a,b]+[v for x,z,w,h,t in openings for v in (max(a,x-w/2),min(b,x+w/2))])); zs=sorted(set([.64,5.9]+[v for x,z,w,h,t in openings for v in (max(.64,z),min(5.9,z+h))]))
 for l,r in zip(xs,xs[1:]):
  for lo,hi in zip(zs,zs[1:]):
   if r-l<.01 or hi-lo<.01: continue
   if any(abs((l+r)/2-x)<w/2-.001 and z+.001<(lo+hi)/2<z+h-.001 for x,z,w,h,t in openings):continue
   if axis=='x': box(n,((l+r)/2,coord,(lo+hi)/2),(r-l,.18,hi-lo),siding)
   else: box(n,(coord,(l+r)/2,(lo+hi)/2),(.18,r-l,hi-lo),siding)
 for x,z,w,h,t in openings:
  # external surface and casing
  sign= -1 if (axis=='x' and coord<70) or (axis=='y' and coord<-330) else 1
  def part(label,along,height,width,ht,depth,m):
   if axis=='x':box(label,(along,coord+sign*depth,height),(width,.045,ht),m)
   else:box(label,(coord+sign*depth,along,height),(.045,width,ht),m)
  part('Door' if t=='door' else 'Glass',x,z+h/2,w,h,.105,olive if t=='door' else glass)
  for xx in (x-w/2-.05,x+w/2+.05):part('Window casing',xx,z+h/2,.10,h+.2,.14,white)
  for zz in (z-.05,z+h+.05):part('Window casing',x,zz,w+.2,.10,.14,white)
  if t!='door':
   part('Sash rail',x,z+h/2,w,.055,.15,white)
   if t=='shutter':
    for xx in (x-w/2-.26,x+w/2+.26):part('Olive shutter',xx,z+h/2,.30,h,.12,olive)
 # horizontal siding lines
 for z in [0.75+i*.19 for i in range(28)]:
  # only make lines where no opening
  segments=[(a,b)]
  for x,oz,w,h,t in openings:
   if oz-.1<z<oz+h+.1:
    segments=[v for l,r in segments for v in ((l,min(r,x-w/2-.12)),(max(l,x+w/2+.12),r)) if v[1]-v[0]>.02]
  for l,r in segments:
   if axis=='x':box('Clapboard shadow line',((l+r)/2,coord+sign*.096,z),(r-l,.018,.018),white if False else siding)
   else:box('Clapboard shadow line',(coord+sign*.096,(l+r)/2,z),(.018,r-l,.018),siding)
# foundation and floor
box('Main foundation',(-328.65,72.5,.32),(22.9,8.9,.64),stone); box('NE wing foundation',(-322,78,.32),(9.6,2.1,.64),stone)
W=[(74.65,.64,.96,2.12,'door'),(70.85,1.28,1.38,1.56,'shutter'),(74.95,4.02,1.12,1.5,'shutter'),(70.85,4.02,1.12,1.5,'shutter')]
S=[(-337.65,2.15,.86,.65,'plain'),(-337.65,4.02,1.02,1.5,'plain'),(-333.15,1.32,1.52,1.5,'plain'),(-333.15,4.02,1.52,1.5,'plain'),(-329.55,.64,.92,1.52,'door')]+[(x,z,.98,1.45,'plain') for x in (-327.1,-324.8,-321.1,-319.7) for z in (1.35,4.02)]+[(-329.55,4.02,1,1.48,'shutter')]
N=[(x,z,1,1.5,'shutter') for x in (-329,-331.1,-333.1) for z in (1.32,4.02)]+[(-335.6,2.15,1,.65,'plain')]
NE=[(-321.2,1.32,1.05,1.48,'shutter'),(-324.4,1.95,.9,.85,'shutter'),(-320.8,4.02,1,1.48,'shutter'),(-324.6,4.02,1,1.48,'shutter')]
E=[(y,1.32,1,1.5,'plain') for y in (74.8,76.3,77.8)]+[(73.2,.64,.95,2.1,'door')]
wall('West wall','y',-340.1,68.04,76.97,W); wall('South wall','x',68.04,-340.1,-317.18,S); wall('North wall','x',76.97,-340.1,-326.82,N); wall('Wing north','x',79.09,-326.82,-317.18,NE); wall('Wing return','y',-326.82,76.97,79.09,[]); wall('East wall','y',-317.18,68.04,79.09,E)
# roofs, hipped main and wing
mesh('Main hipped roof',[(-340.45,67.7,5.9),(-316.85,67.7,5.9),(-316.85,77.28,5.9),(-340.45,77.28,5.9),(-335.65,72.48,10.19),(-321.85,72.48,10.19)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)],roof)
mesh('Northeast hipped roof',[(-327.1,76.85,5.9),(-316.85,76.85,5.9),(-316.85,79.4,5.9),(-327.1,79.4,5.9),(-321.85,74.55,10.07),(-321.85,72.48,10.19)],[(0,3,4,5),(3,2,4),(2,1,5,4)],roof)
mesh('West cross gable',[(-340.35,72.95,5.9),(-340.35,76.95,5.9),(-340.35,74.95,9.52),(-336.7,74.95,9.52)],[(0,1,2),(0,2,3),(2,1,3)],siding)
box('Chimney',(-329.6,71.95,9.6),(.85,.65,1.9),brick); box('Chimney cap',(-329.6,71.95,10.57),(1,.8,.12),stone)
# porch
box('Porch deck',(-341.15,72.61,.58),(2.12,7.82,.12),wood)
mesh('Porch shed roof',[(-342.35,68.5,3.35),(-342.35,76.7,3.35),(-340.0,76.7,3.8),(-340.0,68.5,3.8)],[(0,1,2,3)],roof)
for y in (69.05,73.10,76.15):
 box('Brick pier',(-341.85,y,1.03),(.68,.68,.8),brick); box('Pier cap',(-341.85,y,1.48),(.76,.76,.09),white)
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.16,depth=1.83,location=(-341.85,y,2.44)); o=bpy.context.object;o.name='Porch column';o.data.materials.append(white);o.parent=root
 box('Column capital',(-341.85,y,3.35),(.43,.43,.13),white)
for y in (69.05,76.15):
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.13,depth=2.2,location=(-340.27,y,2.55)); bpy.context.object.data.materials.append(white);bpy.context.object.parent=root
for i in range(4):box('Entry step',(-342.3-i*.25,74.55,.56-i*.14),(.45,2.0,.14),stone)
for z in (1.18,1.36):box('Porch railing',(-341.85,71.08,z),(.08,3.0,.07),white)
for y in [69.6+i*.23 for i in range(14)]:box('Rail picket',(-341.85,y,1.26),(.06,.05,.45),white)
# slabs and indicative rooms: layouts estimated
box('First floor',(-328.65,72.5,.65),(22.7,8.65,.12),floor)
box('Second floor west',(-338.1,72.45,3.49),(3.8,8.5,.12),floor);box('Second floor south',(-329.0,71.3,3.49),(14.3,6.1,.12),floor);box('Second floor east',(-320.5,73.4,3.49),(6.5,10.7,.12),floor)
for x in (-330.8,-325.8,-321.6):box('Estimated interior partition',(x,70.2,1.95),(.12,4,2.6),plaster)
# kitchen counters and stainless equipment
for x in (-329,-327.8,-326.6):box('Kitchen cabinet',(x,68.7,1.12),(1.1,.65,.95),white);box('Kitchen worktop',(x,68.7,1.63),(1.1,.7,.08),stone)
box('Range',(-324.8,68.7,1.14),(1,.7,1),steel);box('Kitchen hood',(-324.8,68.55,2.65),(1.4,.8,.35),steel);box('Refrigerator',(-323.4,68.6,1.65),(1,.8,2),steel)
# dining tables
for x in (-338,-335.5,-333):
 box('Dining table',(x,70.2,1.42),(1.5,1.0,.1),wood)
 for dx in (-.6,.6):
  for dy in (-.35,.35):box('Table leg',(x+dx,70.2+dy,1.03),(.07,.07,.75),wood)
# stairs rising east and landing
for i in range(12):box('Stair tread',(-336+i*.32,75.8,.78+i*.23),(.34,1.1,.1),wood)
for i in range(12):box('Stair baluster',(-336+i*.32,75.25,1.2+i*.23),(.045,.045,.8),white)
box('Stair handrail',(-334.25,75.25,2.44),(4,.07,.07),wood).rotation_euler[1]=-.60
# lounge furniture
box('Lounge sofa',(-320,77.8,1.05),(2.5,.8,.8),stone);box('Piano',(-318.0,75.4,1.25),(.6,1.5,1.2),wood)
# upper representative bedroom and bath
for x in (-338,-334,-330,-326,-322):
 box('Bedroom loft bed',(x,70.0,4.95),(1,2,.18),white)
 for dx in (-.45,.45):
  for dy in (-.9,.9):box('Loft leg',(x+dx,70+dy,4.32),(.08,.08,1.55),white)
box('Bath vanity',(-320,77.8,3.99),(2.4,.55,.85),olive);box('Vanity top',(-320,77.8,4.45),(2.5,.6,.08),stone)
# South projecting canted bay, based on S01/S08 and FID 766. The side lights remain simplified.
mesh('South canted bay', [(-335.2,68.04,.64),(-334.45,67.42,.64),(-331.85,67.42,.64),(-331.1,68.04,.64),(-335.2,68.04,5.9),(-334.45,67.42,5.9),(-331.85,67.42,5.9),(-331.1,68.04,5.9)],[(0,1,5,4),(2,3,7,6)],siding)
wall('Bay front','x',67.42,-334.45,-331.85,[(-333.15,z,1.52,1.5,'plain') for z in (1.32,4.02)])
mesh('South bay gable',[(-335.2,67.95,5.9),(-331.1,67.95,5.9),(-333.15,67.95,7.99),(-333.15,70,7.99)],[(0,1,2),(0,2,3),(1,3,2)],siding)
# Accessible ramp parallel to south wall, slope and handrails.
ramp=box('South ramp',(-335.85,67.05,.32),(12.7,1.2,.12),wood); ramp.rotation_euler[1]=.05
for x in [-341.6+i*.8 for i in range(16)]:
 z=.65+(x+341.6)*(-.05);box('Ramp post',(x,66.48,z+.4),(.08,.08,.9),white)
rail=box('Ramp handrail',(-335.65,66.48,1.02),(12.2,.09,.09),white);rail.rotation_euler[1]=.05
# Attic light in west cross-gable.
for y in (74.43,75.47):box('Attic window jamb',(-340.40,y,7.47),(.08,.08,1.12),white)
for z in (6.95,7.47,7.99):box('Attic window rail',(-340.4,74.95,z),(.08,1.1,.08),white)
box('Attic glazing',(-340.37,74.95,7.47),(.03,1.0,.96),glass)
bpy.context.scene.render.filepath='//'; bpy.context.scene.world.color=(.7,.7,.7)
bpy.ops.wm.save_as_mainfile(filepath=str(_repo / 'modular/buildings/massing_twin_pines_cooperative_8f606f9.blend'))

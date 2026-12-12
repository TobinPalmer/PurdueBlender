import bpy, math
from mathutils import Vector
from pathlib import Path
ID='massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451'
OUT=Path(__file__).parent/(ID+'.blend')
# Run with Blender opening the original or current library before --python.
coll=bpy.data.collections['Asset_'+ID]
for ob in list(coll.objects): bpy.data.objects.remove(ob,do_unlink=True)
# Coordinates in the footprint's measured local frame, transformed into campus coordinates.
angle=math.atan2(.4448,17.9645); co=math.cos(angle); si=math.sin(angle)
def world(x,y,z): return (-328.4901+co*x-si*y,-290.2452+si*x+co*y,z)
def material(name,color,rough=.8):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True; p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; return m
brick=material('Brick - red brown',(.24,.075,.045)); stone=material('Limestone',(.62,.59,.52)); roof=material('Charcoal brown shingles',(.075,.066,.057)); metal=material('Dark bronze frames',(.045,.038,.032),.4); glass=material('Dark glazing',(.10,.16,.17),.28); concrete=material('Concrete',(.55,.53,.49)); wall=material('Interior warm plaster',(.70,.67,.60)); carpet=material('Interior muted carpet',(.27,.25,.22)); oak=material('Oak',(.34,.19,.09)); upholstery=material('Upholstery',(.31,.33,.29)); white=material('White metal',(.77,.76,.71)); ceiling=material('Acoustic ceiling',(.78,.77,.72)); tile=material('Floor tile',(.56,.53,.47)); mats=[brick,stone,roof,metal,glass,concrete,wall,carpet,oak,upholstery,white,ceiling,tile]
# Brick texture is scaled in world meters and kept subtle.
n=brick.node_tree.nodes; l=brick.node_tree.links; p=n.get('Principled BSDF'); tex=n.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=180; ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(.19,.055,.035,1); ramp.color_ramp.elements[1].color=(.29,.095,.06,1); l.new(tex.outputs['Fac'],ramp.inputs['Fac']); l.new(ramp.outputs['Color'],p.inputs['Base Color'])
verts=[]; faces=[]; mids=[]
def mesh(v,fs,mat):
 k=len(verts); verts.extend(world(*p) for p in v); faces.extend(tuple(k+i for i in f) for f in fs); mids.extend([mats.index(mat)]*len(fs))
def box(x,y,z,sx,sy,sz,mat):
 v=[(x+sx*a/2,y+sy*b/2,z+sz*c/2) for c in (-1,1) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]; mesh(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
def panel_wall(axis,pos,lo,hi,openings):
 # Openings (center,width,bottom,top), filled with real lintels and sills.
 ends=sorted(set([lo,hi]+[max(lo,c-w/2) for c,w,b,t in openings]+[min(hi,c+w/2) for c,w,b,t in openings]))
 def seg(a,b,z0,z1):
  if b-a<.001 or z1-z0<.001:return
  if axis=='x':box(pos,(a+b)/2,(z0+z1)/2,.25,b-a,z1-z0,brick)
  else:box((a+b)/2,pos,(z0+z1)/2,b-a,.25,z1-z0,brick)
 for a,b in zip(ends,ends[1:]):
  op=next(((bottom,top) for c,w,bottom,top in openings if c-w/2 < (a+b)/2 < c+w/2),None)
  if op: seg(a,b,0,op[0]); seg(a,b,op[1],3)
  else: seg(a,b,0,3)
def window(axis,pos,c,w=.86):
 if axis=='x':
  box(pos,c,2,.06,w,1.3,metal);box(pos-.035,c,2,.025,w-.10,1.19,glass);box(pos-.07,c,1.315,.32,w+.12,.07,stone)
 else:
  box(c,pos,2,w,.06,1.3,metal);box(c,pos-.035,2,w-.10,.025,1.19,glass);box(c,pos-.07,1.315,w+.12,.32,.07,stone)
# West measured stations from NW, plus estimated east windows.
west=[16.253-s for s in (2.07,5.78,15.30,19.72,26.21,30.02)]; east=[16.253-s for s in (1.8,5.1,8.5,13.4,21.3,27.4)]
panel_wall('x',-8.985,-16.253,16.253,[(y,.86,1.35,2.65) for y in west]+[(16.253-10.215,4.73,.32,2.91)])
panel_wall('x',8.985,-16.253,16.253,[(y,1.75 if i==1 else .88,1.35,2.65) for i,y in enumerate(east)])
panel_wall('y',16.253,-8.985,8.985,[(-8.985+5.4,1.58,.15,2.91)])
panel_wall('y',-16.253,-8.985,8.985,[])
for y in west: window('x',-8.99,y)
for i,y in enumerate(east): window('x',8.99,y,1.75 if i==1 else .88)
# Recessed west glazed storefront and brick piers.
y=16.253-10.215
box(-8.23,y,1.615,.08,4.73,2.59,metal);box(-8.28,y,1.60,.03,4.61,2.47,glass)
for d in (-2.34,-1.30,-.91,0,.91,1.30,2.34): box(-8.31,y+d,1.615,.12,.055,2.59,metal)
for d in (-1.12,1.12):box(-8.45,y+d,1.615,.4,.38,2.59,brick)
for z in (.40,2.41,2.88):box(-8.32,y,z,.13,4.73,.055,metal)
for d in (-.12,.12):box(-8.39,y+d,1.34,.08,.035,.45,stone)
box(-9.13,16.253-13.74,2.01,.07,1.49,.80,stone)
# Plaque lettering is intentionally omitted rather than adding illegible pseudo-text.
box(-3.585,16.23,1.53,1.58,.08,2.76,metal);box(-3.585,16.28,1.52,1.47,.025,2.63,glass)
for x in (-4.34,-3.58,-2.82):box(x,16.32,1.53,.05,.10,2.76,metal)
box(-3.58,16.32,2.41,1.58,.10,.05,metal)
# Four-sided mansard; flat central deck and dark fascia.
def ring(outerx,outery,innerx,innery,z0,z1,mat):
 v=[(-outerx,-outery,z0),(outerx,-outery,z0),(outerx,outery,z0),(-outerx,outery,z0),(-innerx,-innery,z1),(innerx,-innery,z1),(innerx,innery,z1),(-innerx,innery,z1)];mesh(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
ring(9.365,16.633,9.365,16.633,3,3.15,metal); ring(9.365,16.633,8.655,15.923,3.15,4.15,roof)
box(0,0,4.075,17.31,31.846,.07,roof)
for x in (-8.655,8.655):box(x,0,4.15,.10,31.85,.08,metal)
for y in (-15.923,15.923):box(0,y,4.15,17.31,.10,.08,metal)
# West canopy projects outward while keeping same top elevation.
mesh([(-9.865,.13,3.15),(-9.865,8.94,3.15),(-8.655,8.54,4.15),(-8.655,.53,4.15)],[(0,1,2,3)],roof)
box(-9.85,4.535,3.075,.12,8.81,.15,metal)
# Small roof pipes based on aerial reference.
for x,y in ((4.4,-7.0),(4.6,-7.4)):box(x,y,4.32,.16,.16,.42,stone)
# West landing, steps, ramp and simple handrails.
box(-9.75,16.253-10.215,0.16,1.55,5.5,.32,concrete)
# corrected landing center at entrance
# (y was reused above by roof loop)
bpy_dummy=0
for i in range(3):box(-10.68-i*.29,8.18,.12-i*.04,.30,1.55,.24-i*.08,concrete)
# ramp wedge
mesh([(-10.53,5.86,.32),(-13.58,5.86,0),(-13.58,7.41,0),(-10.53,7.41,.32),(-10.53,5.86,0),(-10.53,7.41,0)],[(0,1,2,3),(0,4,1),(3,2,5),(0,3,5,4)],concrete)
def beam(a,b,r,mat):
 a=Vector(a);b=Vector(b);d=b-a;mid=(a+b)/2
 # Construct rectangular beam along arbitrary vector using perpendicular axes.
 u=d.normalized(); v=u.cross(Vector((0,1,0)))
 if v.length<.01:v=u.cross(Vector((1,0,0)))
 v.normalize();w=u.cross(v).normalized();q=[]
 for p in (a,b):
  for aa,bb in ((-1,-1),(1,-1),(1,1),(-1,1)):q.append(tuple(p+v*r*aa+w*r*bb))
 mesh(q,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
for yy in (5.88,7.39):
 for xx,zz in ((-13.52,0),(-12.02,.16),(-10.56,.32)):beam((xx,yy,zz),(xx,yy,zz+.9),.022,white)
 for h in (.45,.9):beam((-13.52,yy,h),(-10.56,yy,h+.32),.022,white)
# Interior is an explicitly speculative, historical-reference-informed interpretation.
box(0,0,.20,17.72,32.25,.24,carpet)
# east/west partitions with open corridor, kept below roof for cutaway reviews
for yy in (11,4,-3,-10):
 box(-5.45,yy,1.68,6.8,.12,2.72,wall);box(5.45,yy,1.68,6.8,.12,2.72,wall)
for xx in (-2.0,2.0):
 for yy in (-11.8,-4.8,2.2,9.2):box(xx,yy,1.68,.12,5.25,2.72,wall)
# Plain fixtures based on historical institute photos, not claims of present layout.
for yy in (-12,-5,2,9):
 for xx in (-6,5):
  box(xx,yy,1.05,1.5,.65,.08,oak)
  for dx in (-.6,.6):
   for dy in (-.22,.22):box(xx+dx,yy+dy,.70,.06,.06,.7,oak)
  for dx in (-.55,0,.55):
   box(xx+dx,yy-1,.57,.45,.45,.12,upholstery);box(xx+dx,yy-1.22,.87,.45,.08,.65,oak)
# Single mesh maintains collection/export contract.
me=bpy.data.meshes.new('Institute geometry');me.from_pydata(verts,[],faces);me.materials.clear()
for m in mats:me.materials.append(m)
for p,idx in zip(me.polygons,mids):p.material_index=idx
me.update();ob=bpy.data.objects.new('The Church of Jesus Christ of Latter-day Saints',me);coll.objects.link(ob)
ob['interior_evidence']='Room layout and furnishings are interpretive; historical 1975–81 photos and generic standards are not a current floor plan.'
from mathutils import Matrix
for line,z,sz in [('THE CHURCH OF JESUS CHRIST',2.21,.105),('OF LATTER-DAY SAINTS',2.03,.11),('INSTITUTE OF RELIGION',1.85,.10)]:
 curve=bpy.data.curves.new('Plaque inscription','FONT');curve.body=line;curve.size=sz;curve.align_x='CENTER';curve.align_y='CENTER';curve.extrude=.001
 txt=bpy.data.objects.new('Plaque '+line,curve);coll.objects.link(txt);txt.data.materials.append(metal)
 txt.matrix_world=Matrix(((si,0,-co,world(-9.175,16.253-13.74,z)[0]),(-co,0,-si,world(-9.175,16.253-13.74,z)[1]),(0,1,0,z),(0,0,0,1)))
bpy.context.scene['revision_notes']='Second pass: 2017–23 exterior references; inferred interior. See audit notes.'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))

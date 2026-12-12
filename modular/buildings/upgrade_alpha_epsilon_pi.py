"""Apply second-pass edits to supplied 8074f7c2 baseline. Blender 5.3.
Usage: blender -b input.blend -t 3 --python upgrade_alpha_epsilon_pi.py -- output.blend
Preserves local placement and GIS shell. Details are historical or representative;
see research/second_pass/buildings/alpha_epsilon_pi/README.md.
"""
import bpy, math, sys
from mathutils import Vector
asset=bpy.data.collections['Asset_alpha_epsilon_pi']; root=bpy.data.objects['AssetRoot_alpha_epsilon_pi']
def mat(name,col,rough=.7):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough
 return m
def box(name,loc,dims,angle,material):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler[2]=angle
 for c in list(o.users_collection):c.objects.unlink(o)
 asset.objects.link(o);o.parent=root;o.data.materials.append(material);return o
siding=mat('AEPi second pass | historic gray green bay cladding',(.27,.31,.29))
brown=mat('AEPi second pass | dark brown bay fascia',(.12,.095,.075))
metal=mat('AEPi second pass | air conditioner metal',(.45,.47,.45),.55)
white=mat('AEPi second pass | warm white sash',(.8,.8,.74))
# The 2009 photo shows four continuous paired window stacks, clad rather than
# separate brick bays. The long GIS edge 07 is the closest modeled elevation;
# exact correspondence is provisional pending another geolocated view.
for i in range(1,5):
 base=f'AEPi_Facade_07_Bay_{i}'
 low=bpy.data.objects.get(base+'_L2_BayBody');high=bpy.data.objects.get(base+'_L3_BayBody')
 if not low or not high:continue
 for body in (low,high):
  body.data.materials.clear();body.data.materials.append(siding)
 a=low.rotation_euler.z; n=Vector((-math.sin(a),math.cos(a),0))
 # Normal selected from the existing front glass position.
 glass=bpy.data.objects.get(base+'_L2_FrontGlass'); v=glass.location-low.location
 if n.dot(v)<0:n=-n
 p=(low.location+high.location)/2+n*.21; p.z=(low.location.z+high.location.z)/2
 box(base+'_Historic_Continuous_Spandrel',p,(1.42,.10,1.05),a,siding)
 for j in range(13):
  t=(j-6)*.105; q=p+Vector((math.cos(a)*t,math.sin(a)*t,0))+n*.057
  box(base+f'_Historic_Spandrel_Seam_{j}',q,(.012,.012,1.02),a,brown)
 # Two air conditioners beneath the upper paired sashes, as pictured.
 for j in (-1,1):
  q=high.location+n*.33+Vector((math.cos(a)*j*.31,math.sin(a)*j*.31,0));q.z=high.location.z-.91
  box(base+f'_Historic_Upper_AC_{j}',q,(.53,.32,.25),a,metal)
  q+=n*.17
  for k in range(4):
   t=(k-1.5)*.105; vq=q+Vector((math.cos(a)*t,math.sin(a)*t,0))
   box(base+f'_Historic_AC_Grille_{j}_{k}',vq,(.012,.012,.19),a,brown)
 # Dark fascia around the vertical stack.
 for j in (-1,1):
  q=(low.location+high.location)/2+n*.27+Vector((math.cos(a)*j*.76,math.sin(a)*j*.76,0))
  box(base+f'_Historic_Fascia_{j}',q,(.10,.11,4.85),a,brown)
# Measured interior not available. Add modest functional details to the existing
# representative common room, retaining its existing local frame and heights.
axis=math.radians(-57.2);ca=math.cos(axis);sa=math.sin(axis)
def uv(u,v,z):return (u*ca-v*sa,u*sa+v*ca,z)
def ib(name,u,v,z,l,d,h,m):return box('AEPi_SecondPass_Interior_'+name,uv(u,v,z),(l,d,h),axis,m)
wood=mat('AEPi second pass | honey oak',(.34,.20,.10));fabric=mat('AEPi second pass | neutral fabric',(.52,.49,.42));paper=mat('AEPi second pass | book pages',(.78,.73,.62));black=mat('AEPi second pass | dark metal',(.055,.06,.055))
# A bookcase with shelves, books and feet, in the existing lounge.
ib('Bookcase_Back',-7.9,2.6,1.95,1.5,.10,2.12,wood)
for x in (-8.62,-7.18):ib('Bookcase_Side',x,2.48,1.95,.08,.34,2.12,wood)
for z in (1.0,1.45,1.9,2.35,2.87):ib('Bookcase_Shelf',-7.9,2.48,z,1.5,.36,.08,wood)
for j in range(12):
 for k in range(3):
  ib(f'Book_{j}_{k}',-8.48+j*.105,2.27,1.64+k*.45,.085,.18,.30+(j%3)*.035,paper if j%3 else brown)
# Credenza, framed wall display and lounge side tables.
ib('Credenza',-4.9,3.98,1.36,2.5,.44,.86,wood)
for j in range(3):ib(f'Credenza_Panel_{j}',-5.7+j*.8,3.74,1.38,.68,.04,.63,brown)
ib('Wall_Frame',-4.9,4.02,2.56,1.6,.08,.78,brown)
ib('Wall_Display',-4.9,3.96,2.56,1.4,.04,.59,fabric)
for u in (-7.3,-1.8):
 ib('SideTable',u,-2.4,1.40,.62,.62,.08,wood)
 for x in (-.23,.23):
  for y in (-.23,.23):ib('SideTableLeg',u+x,-2.4+y,1.14,.06,.06,.50,black)
scene=bpy.context.scene
scene['second_pass_notes']='2009 photo number 1051 ties image to address; GIS Chi Phi name unresolved; interior illustrative.'
scene['second_pass_identity']='Historic 1051 AEPi photo; current occupancy unverified'
out=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.save_as_mainfile(filepath=out)

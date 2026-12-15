"""Reconcile PSYC's north screen and its earlier envelope. Run on the bays review."""
import hashlib
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils import Vector

base = Path(bpy.data.filepath)
out = Path(sys.argv[-1]).resolve()
assert base != out
assert hashlib.sha256(base.read_bytes()).hexdigest() == 'd022bb056640a00ab59a2cfee280525d8cbeefe22d5ef0afde09cfe21bfe194b'
objects = bpy.data.objects
col = objects['PSYC_Base_F1_Glass'].users_collection[0]


def take(name, count, start=0):
    """Detach the north boxes, retaining the other entrances in their batches."""
    o = objects[name]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    verts = [bm.verts[i] for i in range(start,start+8*count)]
    points = [o.matrix_world @ v.co for v in verts]
    assert all(-9.85<p.x<-6.19 and 23.28<p.y<23.56 for p in points)
    assert all(e.other_vert(v) in verts for v in verts for e in v.link_edges)
    bmesh.ops.delete(bm,geom=verts,context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return [points[i:i+8] for i in range(0,len(points),8)]


take('PSYC_Base_F1_Glass',1,224)
take('PSYC_Base_F1_Frame',7,896)
panes = take('Refinement Concourse Door Window glass',2)
rails = take('Refinement Concourse Door Storefront bronze',10)
pulls = take('Refinement Concourse Door Stainless.001',8)

# A thin sheet with an angled reflection so the interior stays visible at normal incidence.
glass = bpy.data.materials.new('PSYC North laminated glazing')
glass.use_nodes = True
nt = glass.node_tree
nt.nodes.clear()
clear = nt.nodes.new('ShaderNodeBsdfTransparent')
clear.inputs[0].default_value = (.83,.89,.91,1)
reflect = nt.nodes.new('ShaderNodeBsdfAnisotropic')
reflect.inputs['Roughness'].default_value = .065
fresnel = nt.nodes.new('ShaderNodeFresnel')
mix = nt.nodes.new('ShaderNodeMixShader')
for i,node in enumerate((fresnel,clear,reflect)):
    nt.links.new(node.outputs[0],mix.inputs[i])
nt.links.new(mix.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
objects['Refinement Concourse Sidelight Window glass'].data.materials[0] = glass

def piece(center,size,index):
    """Append to the active batch in coordinates relative to its origin."""
    verts = bmesh.ops.create_cube(bm,size=1)['verts']
    for v in verts:
        v.co = Vector(center) - hinge + Vector([a*b for a,b in zip(v.co,size)])
        for f in v.link_faces:
            f.material_index = index

for i,(side,pivot,angle) in enumerate((('east',-6.378,-90.),('west',-8.074,90.))):
    hinge = Vector((pivot,23.45,.18))
    bm = bmesh.new()

    # Keep hardware anchored to the moving leaf. Allow clearance above the mat.
    for index,batch in enumerate(([panes[i]],rails[5*i:5*i+5],pulls[4*i:4*i+4])):
        for corners in batch:
            lo,hi = (Vector([fn(c) for c in zip(*corners)]) for fn in (min,max))
            lo.z,hi.z = max(lo.z,.185),min(hi.z,2.371)
            if index == 1 and hi.x-lo.x < .1:
                if lo.x > -6.4:
                    lo.x,hi.x = -6.428,-6.358
                if lo.x < -8.11:
                    lo.x,hi.x = -8.094,-8.024
            if index == 2 and hi.x-lo.x > .7:
                lo.x,hi.x = max(lo.x,-8.018),min(hi.x,-6.40)
            lo.x,hi.x = max(lo.x,-8.094),min(hi.x,-6.358)
            if i==0:
                lo.x = max(lo.x,-7.204)
            else:
                hi.x = min(hi.x,-7.222)
            assert min(hi-lo) > 0
            piece((lo+hi)/2,hi-lo,index)
    for z in (.43,1.29,2.11):
        piece((pivot,23.451,z),(.031,.038,.139),2)
    name = 'PSYC North door '+side
    mesh = bpy.data.meshes.new(name)
    for material in (glass,bpy.data.materials['Storefront bronze'],bpy.data.materials['Stainless.001']):
        mesh.materials.append(material)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    door = objects.new(name,mesh)
    col.objects.link(door)
    door.location = hinge
    door['campus_id'] = 'psychological_sciences/north/'+side
    door['campus_action'],door['campus_role'] = 'swing','door'
    door['campus_axis'],door['campus_open_deg'] = 'Z',angle

# Fixed jambs close the remaining gaps, with hinge clearance at both sides.
bm = bmesh.new()
for x0,x1 in ((-8.193,-8.116),(-6.336,-6.197)):
    for v in bmesh.ops.create_cube(bm,size=1)['verts']:
        v.co = ((x0+x1)/2+v.co.x*(x1-x0),23.36+v.co.y*.059,1.27+v.co.z*2.24)
mesh = bpy.data.meshes.new('North jambs')
mesh.materials.append(bpy.data.materials['Storefront bronze'])
bm.to_mesh(mesh)
bm.free()
col.objects.link(objects.new('PSYC North fixed jambs',mesh))
# The five west waiting chairs were split between the first-pass cushions
# and a separate batch of supports. Keep their footprint and face the desk.
for name,expected in [('Photographic revision 24',400),('PSYC_Waiting_Seat_S0',40)]:
    original = objects[name]
    bm = bmesh.new()
    bm.from_mesh(original.data)
    remove = [v for v in bm.verts if -33<v.co.x<-27 and 5.7<v.co.y<6.5 and v.co.z<1.25]
    assert len(remove)==expected and all(e.other_vert(v) in remove for v in remove for e in v.link_edges)
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(original.data)
    bm.free()
    original.data.update()

bm = bmesh.new()
hinge = Vector()
piece((0,0,-.064),(.608,.60,.128),0)
piece((0,.267,.198),(.608,.102,.462),0)
for side in (-1,1):
    for y in (-.23,.23):
        piece((side*.281,y,-.317),(.039,.042,.394),1)
        piece((side*.316,y,.044),(.034,.039,.30),1)
    piece((side*.298,0,-.11),(.077,.532,.044),1)
    piece((side*.313,0,.207),(.065,.552,.056),2)
bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.012,segments=3,profile=.55,affect='EDGES')
mesh = bpy.data.meshes.new('PSYC waiting armchair')
for name in ('Deep teal','Satin aluminum','Oak.001'):
    mesh.materials.append(bpy.data.materials[name])
bm.to_mesh(mesh)
bm.free()
mesh.update()
for j in range(5):
    chair = objects.new(f'PSYC Waiting armchair {j+1}',mesh)
    col.objects.link(chair)
    chair.location = (-32.6+1.3*j,6.1,.664)
    chair['campus_id'] = f'psychological_sciences/waiting/seat-{j+1:02}'
    chair['campus_action'],chair['campus_role'] = 'sit','seat'

# Keep the surveyed solid east infills. Improve the dark slot reflections
# and expose the existing aggregate variation on the surrounding panels.
for name in ('PSYC_Base_Upper_Glass','PSYC_Stem_Upper_Glass'):
    o = objects[name]
    if name.startswith('PSYC_Base'):
        tint = o.data.materials[0].copy()
        tint.name = 'PSYC upper solar glazing'
        bsdf = tint.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Specular IOR Level'].default_value = .85
        bsdf.inputs['Coat Weight'].default_value = .4
        bsdf.inputs['Transmission Weight'].default_value = .29
    o.data.materials[0] = tint
stone = bpy.data.materials['PSYC_SP_Precast']
ramp = next(n.color_ramp for n in stone.node_tree.nodes if n.type=='VALTORGB')
for stop,mult in zip(ramp.elements,(.885,1.065)):
    stop.color = (*[c*mult for c in stop.color[:3]],1)

# The old waiting-room counter floated 370 mm above the tiles. Maintain
# the footprint, with a lower end for seated visitors and a staffed return.
take_counter = objects['PSYC_Reception_Counter_S0']
bm = bmesh.new()
bm.from_mesh(take_counter.data)
old = [v for v in bm.verts if -32<v.co.x<-28 and v.co.y>8]
assert len(old)==8
bmesh.ops.delete(bm,geom=old,context='VERTS')
bm.to_mesh(take_counter.data)
bm.free()
take_counter.data.update()

bm = bmesh.new()
hinge = Vector((30,-8.45,0))
piece((0,0,.21),(3.23,.62,.12),0)
for x,width,h in ((-1.15,1.06,.92),(.53,2.30,1.23)):
    piece((x,0,(.27+h)/2),(width,.71,h-.27),1)
    piece((x,0,h+.028),(width+.018,.82,.056),2)
    piece((x,-.36,h-.079),(width,.013,.026),0)
for j in range(11):
    piece((-.48+j*.192,-.371,.668),(.035,.036,.753),1)
piece((.65,.063,1.302),(.4,.224,.032),0)
piece((.65,.068,1.402),(.056,.06,.18),0)
piece((.65,.068,1.565),(.547,.052,.33),0)
piece((.65,.097,1.565),(.51,.012,.296),3)
for j in range(3):
    x = -.43+j*.194
    piece((x,-.09,1.404),(.178,.122,.236),0)
    piece((x,-.108,1.486),(.145,.042,.155),3 if j!=1 else 2)
    piece((x,-.131,1.532),(.117,.006,.022),2 if j!=1 else 3)
bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.0025,segments=2,profile=.55,affect='EDGES')
mesh = bpy.data.meshes.new('PSYC split height counter')
for name in ('Storefront bronze','Oak.001','Limestone trim.001','Deep teal'):
    mesh.materials.append(bpy.data.materials[name])
bm.to_mesh(mesh)
bm.free()
mesh.update()
col.objects.link(objects.new('PSYC West reception counter',mesh))

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

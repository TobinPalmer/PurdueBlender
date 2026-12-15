"""Harrison Garage. Run on 2570c5ad with -- output.blend."""
import bpy,bmesh,hashlib,sys,math
from mathutils import Matrix,Vector
from pathlib import Path
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='2570c5ad5575fb0e494eb830c78c74b0b0ab05df5b50b578c6b314f7567385db'
frame=Matrix.Translation((-332.3828,-704.9396,0))@Matrix.Rotation(math.radians(-.945),4,'Z')
anchor=bpy.data.objects['PGH_StructCol_ConcreteWall']
mats=[bpy.data.materials['PGH_'+m] for m in ('Charcoal','StripeWhite','GalvSteel','Aluminum','ConcreteDeck')]
levels=(-3.30,0,3.63,6.90,10.17,13.43)
bm=bmesh.new()
def put(label,at,angle=0,data=None):
    global bm
    if data is None:
        data=bpy.data.meshes.new('PGH '+label)
        for m in mats:data.materials.append(m)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('PGH '+label,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)@Matrix.Rotation(angle,4,'Z')
    return data

def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts']:
        for f in v.link_faces:f.material_index=m

def lettering(s,x,y,z,size,m):
    curve=bpy.data.curves.new('sign face','FONT')
    curve.body=s
    curve.align_x='CENTER'
    curve.align_y='CENTER'
    curve.size=size
    curve.resolution_u=4
    o=bpy.data.objects.new('temporary type',curve)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mat=Matrix.Translation((x,y,z))@Matrix.Rotation(math.pi/2,4,'X')
    vs=[bm.verts.new(mat@v.co) for v in mesh.vertices]
    for poly in mesh.polygons:
        bm.faces.new([vs[i] for i in poly.vertices]).material_index=m
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.curves.remove(curve)
    bpy.data.meshes.remove(mesh)

# Photo on p. 11 shows white square level markers just above the column guards.
# Derive the locations from the actual shaft mesh, including B1 omissions.
xf=frame.inverted()@anchor.matrix_world
per_floor={}
for f in anchor.data.polygons:
    if f.normal.z<.99:continue
    x,y,z=xf@f.center
    i=min(range(5),key=lambda j:abs(z-levels[j+1]+.675))
    assert abs(z-levels[i+1]+.675)<.002
    per_floor.setdefault(i,[]).append((x,y))
assert len(per_floor)==5 and sum(map(len,per_floor.values()))==133, list(map(len,per_floor.values()))
for i,pts in per_floor.items():
    tag=str(i) if i else 'B1'
    box(0,0,0,.428,.016,.513,1)
    lettering('LEVEL',0,-.009,.167,.076,0)
    lettering(tag,0,-.009,-.047,.416 if i else .313,0)
    plate=None
    for k,(x,y) in enumerate(sorted(pts)):
        # Approach from the south in the west bay, north in the east.
        side=-1 if x<0 else 1
        plate=put(f'{tag} column {k+1:02d}',(x,y+side*.289,levels[i]+1.624),
                  math.pi if side==1 else 0,plate)

# Suspended black panel and triangular arrowheads from the same photograph.
box(0,0,0,2.385,.058,.324,0)
box(0,-.031,0,.012,.003,.307,1)
lettering('Park',-.575,-.032,.008,.275,1)
lettering('Exit',.489,-.032,.008,.275,1)
for x in (-1.02,-.164,.936):
    # In the local XZ plane the left arrow is the rotated up arrow.
    outline=[(-.025,-.086),(.025,-.086),(.025,.016),(.086,.016),(0,.106),(-.086,.016),(-.025,.016)]
    vs=[bm.verts.new((x+(-b if x<-.9 else a),-.032,a if x<-.9 else b)) for a,b in outline]
    bm.faces.new(vs).material_index=1
for x in (-.89,.89):
    box(x,0,.327,.021,.021,.33,0)
    box(x,0,.493,.088,.076,.01,2)
sign=None
for i in range(5):
    for x,y in ((-18.61,-2.9),(-18.61,22.75),(16.02,-24.8),(16.02,17.92)):
        sign=put(f'direction {i} {x} {y}',(x,y,levels[i+1]-.738),math.pi if x>0 else 0,sign)
# Close 40 mm slots where the ramp meshes stopped short of the deck edges.
for i in range(5):
    box(-1.30,-29.5,levels[i+1]-.12,16.56,.04,.24,4)
    if i:
        box(-1.30,27.5,levels[i]-.12,16.56,.04,.24,4)
    for x in (-18.725,16.115):
        for y in (-29.51,27.51):
            box(x,y,levels[i+1]-.12,18.21 if x<0 else 18.19,.02,.24,4)
put('ramp transition joints',(0,0,0))

# Clinic Drive photograph sv_05. Projecting returns at the belt course,
# wall pack with dark cap, and striped guards at the middle pier.
mats.extend(bpy.data.materials['PGH_'+m] for m in ('LimestoneTrim','WarmGlow','SafetyYellow'))
for y in (-9.995,-3.305,3.388):
    box(-28.509,y,1.017,.078,.978,.158,5)
    for side in (-1,1):
        box(-28.176,y+side*.507,1.017,.664,.048,.158,5)
    box(-28.512,y,2.873,.084,.34,.186,0)
    box(-28.58,y,2.882,.052,.323,.132,2)
    box(-28.58,y,2.801,.051,.304,.03,6)
for y in (-3.696,-2.914):
    box(-28.573,y,.486,.162,.135,.972,0)
    for i in range(5):
        box(-28.659,y,.112+.18*i,.01,.135,.073,7)
    box(-28.573,y,.984,.172,.148,.024,3)
put('Clinic Drive pier details',(0,0,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

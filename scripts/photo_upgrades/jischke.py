"""Innovation Wing furnishings. Run on e782763f with -- output.blend."""
import bpy,bmesh,math,sys,hashlib
from mathutils import Matrix,Vector
from pathlib import Path

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='e782763fa17583c5b4d9c9cd6da3b577ea52946828e8bcc6ec58b30561b596f0'
origin=Matrix.Translation((-655.1952,-607.9069,0))
turn=Matrix.Rotation(math.radians(97.39),4,'Z')
mats=[bpy.data.materials['MJIS_'+n] for n in ('Dark_Steel','Brushed_Stainless','Lab_Bench_Ivory',
       'Lab_Maple_Casework','LED_Light_Strip','Charcoal_Upholstery','White_TableTop','Int_Navy_Carpet','Purdue_Gold')]
def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=32 if r>.3 else 10,cap_ends=True,radius1=r,radius2=r,
                                   depth=axis.length,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def put(name,transform,data=None):
    if data is None:
        data=bpy.data.meshes.new(name)
        for mat in mats:
            data.materials.append(mat)
        bm.to_mesh(data)
        bm.free()
        data.update()
    obj=bpy.data.objects.new(name,data)
    anchor.users_collection[0].objects.link(obj)
    obj.parent=anchor.parent
    obj.matrix_world=origin@transform
    return obj


def align_displays(obj,z):
    # The original panel helper ignored the angle of the desk and stand.
    mesh=obj.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    local=origin.inverted()@obj.matrix_world
    inverse=local.inverted()
    for x in (63.,70.5,77.5):
        center=Vector((x,20.8,z))+turn.to_3x3()@Vector((.65,-.44,0))
        vertices=[]
        for v in bm.verts:
            p=local@v.co-center
            if abs(p.x)<.281 and abs(p.y)<.031 and 1.063<p.z<1.381:
                vertices.append(v)
        assert len(vertices)==16,len(vertices)
        for v in vertices:
            v.co=inverse@(center+turn.to_3x3()@(local@v.co-center))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def workstation():
    # Keyboard, cord, mouse, bracketed shelf lighting and casework hardware.
    box(.65,-.644,.925,.423,.158,.029,0)
    for j in range(5):
        for k in range(14):
            box(.463+.0285*k,-.702+.029*j,.943,.024,.023,.007,5)
    box(.992,-.637,.93,.07,.112,.038,0)
    box(.992,-.637,.95,.002,.08,.003,1)
    for a,b in [((.65,-.57,.921),(.65,-.531,.923)),((.65,-.531,.923),(.65,-.473,.967)),
                ((.992,-.58,.925),(.913,-.466,.922)),((.913,-.466,.922),(.696,-.418,.975))]:
        rod(a,b,.004,0)
    for x in (-1.95,1.95):
        for s in (-1,1):
            for dz in (.28,.52,.76):
                for offset in (-.084,.084):
                    rod((x+offset,.743*s,dz),(x+offset,.79*s,dz),.009,1)
                rod((x-.084,.79*s,dz),(x+.084,.79*s,dz),.011,1)
            box(x,.729*s,.091,.972,.016,.161,0)
        box(x+(1 if x>0 else -1)*.51,0,.466,.018,1.372,.769,3)
    for s in (-1,1):
        for x in (-1.57,0,1.57):
            box(x,s*.206,1.698,1.425,.062,.044,1)
            box(x,s*.206,1.672,1.38,.051,.009,4)
        for z in (1.396,1.756):
            box(0,s*.236,z,4.664,.017,.021,1)
    for x in (-1.68,-.26,.36,1.55):
        for j in range(3):
            box(x+.093*j,.087,1.837,.081,.188,.167,[6,7,2][j])
            box(x+.093*j,-.009,1.84,.062,.006,.033,1)
    for x in (-.183,.183):
        for j in range(5):
            box(x,0,2.215+j*.042,.009,.185,.016,0)
    # Perforated tower face with recessed panels on the grey ceiling column.
    for s in (-1,1):
        box(0,s*.145,2.15,.247,.009,.361,1)
        for x in (-.067,.067):
            for h in (2.065,2.178):
                box(x,s*.153,h,.076,.012,.081,0)
    box(0,0,1.845,.345,.245,.174,2)


prototype=None
for level,z in [(2,5.49),(3,10.36)]:
    anchor=bpy.data.objects[f'MJIS_Interior_F{level}_Furnishings']
    align_displays(anchor,z)
    for i,x in enumerate((63.,70.5,77.5)):
        if prototype is None:
            bm=bmesh.new()
            workstation()
        item=put(f'MJIS F{level} island {i+1} casework and desktop',Matrix.Translation((x,20.8,z))@turn,prototype)
        prototype=item.data
    # Fascia below the write-up desks, modesty-panel clips and lower rails.
    bm=bmesh.new()
    for x in (63.4,67.2,71.):
        for side in (-1,1):
            box(x,5.5+side*.697,.687,2.662,.048,.07,1)
            for dx in (-1.11,1.11):
                box(x+dx,5.5+side*.026,.811,.052,.018,.102,1)
            box(x,5.5+side*.105,.582,2.48,.167,.13,0)
        for dx in (-1.35,1.35):
            box(x+dx,5.5,.178,.049,1.362,.059,1)
    put(f'MJIS F{level} writing desk aprons and cable trays',Matrix.Translation((0,0,z)))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

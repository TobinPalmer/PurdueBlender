"""690 Waldron, chapter gallery DSC03331 and DSC03337. Run on e2455668 with -- output.blend."""
import bpy, bmesh, hashlib, sys
from mathutils import Matrix, Vector
from pathlib import Path

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'e2455668d3f3e44882bfe12c0eb7f79023f7da98bc494ed88703365c48b9f0bf'
mats=[bpy.data.materials['Mat_SigEp_'+s] for s in
      ('Chrome','Mirror','Porcelain','BlackIron','StallGray','BookBlue','Steel')]
for name,rgb in [('Sand counter',(.74,.59,.43)),('Smoke border',(.085,.09,.10)),('Pewter field',(.36,.35,.34))]:
    mat=bpy.data.materials.new('690 '+name)
    mat.diffuse_color=(*rgb,1)
    mat.roughness=.32
    shader=mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=(*rgb,1)
    shader.inputs["Roughness"].default_value=.32
    mats.append(mat)


def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=10,cap_ends=True,radius1=r,radius2=r,
                                   depth=axis.length,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def finish(name,origin):
    mesh=bpy.data.meshes.new(prefix+name)
    for mat in mats:
        mesh.materials.append(mat)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh)
    floor.users_collection[0].objects.link(obj)
    obj.parent=floor.parent
    obj.matrix_world=Matrix.Translation(origin)
    return obj


for level,z in [(1,.38),(2,4.08)]:
    prefix=f'Restroom_L{level}_'
    floor=bpy.data.objects[prefix+'Floor']
    for obj in list(bpy.context.scene.objects):
        if not obj.name.startswith(prefix):
            continue
        part=obj.name[len(prefix):]
        if part.startswith(('Van','Pull_','Soap','Mir','Bin','TowelD','LedBar')):
            bpy.data.objects.remove(obj,do_unlink=True)
        elif part.startswith('Cnt'):
            obj.material_slots[0].link='OBJECT'
            obj.material_slots[0].material=mats[7]
    bm=bmesh.new()
    # Coordinates relative to the back edge of the existing twin basin.
    box(0,-.578,.742,3.70,.022,.09,7)
    box(0,-.026,.899,3.70,.033,.127,7)
    for x in (-1.77,0,1.77):
        box(x,-.287,.766,.04,.534,.037,6)
        rod((x,-.03,.4),(x,-.49,.75),.017,6)
    for x in (-1,1):
        box(x,-.035,1.55,.785,.046,1.09,0)
        box(x,-.061,1.55,.748,.009,1.053,1)
        box(x-.504,-.085,1.258,.118,.12,.244,3)
        box(x-.504,-.145,1.265,.024,.006,.095,4)
        rod((x-.504,-.107,1.141),(x-.504,-.107,1.10),.018,0)
        path=[(-.29,.68),(-.29,.41),(-.266,.361),(-.208,.351),(-.169,.38),(-.169,.48),(-.01,.48)]
        for (a,b),(c,d) in zip(path,path[1:]):
            rod((x,a,b),(x,c,d),.025,2)
        for y,h in [(-.29,.55),(-.169,.436)]:
            rod((x,y,h-.02),(x,y,h+.02),.033,2)
    box(-1.55,-.314,.287,.322,.395,.58,5)
    box(-1.55,-.314,.588,.34,.415,.04,3)
    for h,height,material in [(1.735,.104,8),(1.94,.305,9),(2.145,.104,8)]:
        box(.025,-.017,h,4.08,.012,height,material)
        for x in (-3.368,2.06):
            box(x,-2.046,h,.012,4.046,height,material)
    for i in range(17):
        box(-1.97+i*.25,-.024,1.94,.004,.003,.51,2)
        for x in (-3.36,2.052):
            box(x,-.05-i*.246,1.94,.003,.004,.51,2)
    box(.025,-.024,1.94,4.08,.003,.005,2)
    finish('Floating vanity and tile inlay',(-318.7,380.96,z))
    if level==1:
        continue
    for i,cy in enumerate((377.52,378.68)):
        bm=bmesh.new()
        box(.48,0,.024,.94,1.115,.046,2)
        box(.027,0,1.114,.038,1.115,2.16,2)
        for side in (-1,1):
            box(.485,side*.54,1.12,.9,.032,2.155,2)
            box(1.01,side*.509,1.036,.083,.096,2.07,4)
        rod((.8,-.51,2.04),(.8,.51,2.04),.015,0)
        rod((.04,0,1.87),(.24,0,1.8),.016,0)
        rod((.22,0,1.814),(.26,0,1.748),.057,0)
        rod((.04,0,1.09),(.104,0,1.09),.067,0)
        rod((.47,0,.045),(.47,0,.05),.063,6)
        for j in range(8):
            box(.80+(-1)**j*.013,.30+j*.027,1.061,.036,.03,1.865,2)
            rod((.8,.30+j*.027,1.98),(.8,.30+j*.027,2.06),.006,0)
        finish(f'Shower {i+1}',(-322.055,cy,z))
        bm=bmesh.new()
        box(0,.421,1.068,.033,.829,1.64,4)
        for h in (.42,1.71):
            rod((.018,0,h),(.018,0,h+.112),.014,0)
        for side in (-1,1):
            box(side*.037,.775,1.12,.042,.052,.107,0)
        leaf=finish(f'Shower {i+1} door',(-321.028,cy-.412,z))
        leaf['campus_id']=f'sigep/l2/shower/{i+1}/door'
        leaf['campus_role'],leaf['campus_action']='door','swing'
        leaf['campus_axis'],leaf['campus_open_deg']='Z',-90.

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

"""VA2 vestibule furniture and canopy finishes. Run on 4749d3d0 with -- output.blend."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='4749d3d0ab08977a81c6c9f236727881604d6bec78ca2f99f907ef8282ae17d6'
frame=Matrix.Rotation(-.02208793,4,'Z')
anchor=bpy.data.objects['VA2_Int_L1']
mats=[bpy.data.materials['VA2_'+m] for m in ('Locker_SlateBlue','Chrome','Frame_SteelGray','Anodized_DarkBronze','LED_WarmWall')]
bm=bmesh.new()
def put(name,at,data=None,door=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('VA2 '+name)
        for mat in mats:data.materials.append(mat)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('VA2 '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)
    if door:
        o['campus_id']='va2/vestibule/'+name
        o['campus_role'],o['campus_action']='door','swing'
        o['campus_axis'],o['campus_open_deg']='Z',90.
    return data
def paint(vs,m):
    for v in vs:
        for f in v.link_faces:f.material_index=m
def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts'],m)
def rod(a,b,r,m,n=12):
    vec=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@vec.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=n,radius1=r,radius2=r,depth=vec.length,cap_ends=True,matrix=mat)['verts'],m)

# Keep the existing number markers and fittings with their corresponding leaf.
markers=bpy.data.objects['Photographic revision 155']
for mat in list(anchor.data.materials)+list(markers.data.materials):
    if mat not in mats:mats.append(mat)
xs=[-5.60+i*.62 for i in range(5)]
fronts=[[] for x in xs]
for obj in (anchor,markers):
    src=bmesh.new()
    src.from_mesh(obj.data)
    xf=frame.inverted()@obj.matrix_world
    dead=[]
    for v in src.verts:
        if v.tag:continue
        group={v}
        queue=[v]
        while queue:
            a=queue.pop()
            a.tag=True
            for e in a.link_edges:
                u=e.other_vert(a)
                if u not in group:group.add(u);queue.append(u)
        p=sum((xf@a.co for a in group),Vector())/len(group)
        for n,x in enumerate(xs):
            if not x<p.x<x+.56:continue
            if obj==anchor and abs(p.y+17.74)<.001 and abs(p.z-1.02)<.001:
                assert len(group)==8
                dead.extend(group)
            elif -17.46<p.y<-17.41 and .24<p.z<1.89:
                origin=Vector((x+.012,-17.46,.04))
                points={u:(xf@u.co-origin) for u in group}
                faces=[([u for u in f.verts],mats.index(obj.data.materials[f.material_index])) for f in {f for u in group for f in u.link_faces}]
                fronts[n].append((points,faces))
                dead.extend(group)
    print(obj.name,len(dead))
    bmesh.ops.delete(src,geom=dead,context='VERTS')
    src.to_mesh(obj.data)
    src.free()
for n,x in enumerate(xs):
    box(.28,-.28,.03,.56,.56,.06,2)
    for dx in (.009,.551):box(dx,-.299,.999,.018,.522,1.878,0)
    box(.28,-.551,.99,.524,.018,1.86,0)
    for z in (.069,.402,1.534,1.929):box(.28,-.289,z,.524,.504,.018,0)
    rod((.028,-.291,1.42),(.532,-.291,1.42),.014,1)
    put(f'Locker case {n+1}',(x,-17.46,.04))
    assert len(fronts[n])>=7,len(fronts[n])
    box(.268,-.013,1.001,.536,.026,1.862,0)
    for z in (.24,1.,1.75):rod((0,0,z-.046),(0,0,z+.046),.009,1)
    for z in (1.075,1.195):box(.448,.008,z,.021,.016,.017,1)
    for pts,faces in fronts[n]:
        remap={v:bm.verts.new(p) for v,p in pts.items()}
        for verts,mat in faces:bm.faces.new([remap[v] for v in verts]).material_index=mat
    put(f'locker-{n+1}',(x+.012,-17.46,.04),door=True)
# Match the existing bronze trim and close the gaps between posts and fascia.
for side,edge,post,z in ((-1,19.8993,19.7293,2.52),(1,20.0993,19.9693,2.68)):
    for x in (-2.51,2.51):
        box(x,side*post,z-.005,.17,.17,.01,3)
        box(x,side*post,.03,.22,.22,.02,3)
    box(0,side*(edge+.015),z+.068,5.4,.03,.156,3)
    for x in (-1.81,-.91,0,.91,1.81):
        box(x,side*(edge+18.511)/2,z-.009,.023,edge-18.511,.018,3)
    for x in (-1.35,1.35):
        y=side*(edge+18.511)/2
        rod((x,y,z-.038),(x,y,z),.111,3,24)
        rod((x,y,z-.043),(x,y,z-.038),.088,4,24)
    put('South canopy' if side<0 else 'North canopy',(0,0,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

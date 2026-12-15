"""NSERL east lettering and break room. Run on ac46ea3c with -- output.blend."""
import bpy,bmesh,hashlib,sys,math
from pathlib import Path
from mathutils import Matrix, Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='ac46ea3c5781ef34386670dee5acb50ff78cfe69d8d68544eb3670db3e1950dc'
frame=Matrix.Rotation(math.radians(-1.986699),4,'Z')
shell=bpy.data.objects['NSERL_Exterior_Brick_Shell']
xf=frame.inverted()@shell.matrix_world
inv=xf.inverted()
# S01 shows the three upper lines aligned on a common axis south of the door.
# Preserve the original glyph contours and individually mounted pins.
satin=bpy.data.materials['NSERL_Brushed_Cast_Aluminum'].copy()
satin.name='NSERL lettering satin faces'
bs=next(n for n in satin.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for key,val in [('Base Color',(.76,.775,.78,1)),('Roughness',.39),('Metallic',.36)]:
    for link in list(bs.inputs[key].links):satin.node_tree.links.remove(link)
    bs.inputs[key].default_value=val
shell.data.materials.append(satin)
sign_index=len(shell.data.materials)-1
moved=set()
for f in shell.data.polygons:
    if shell.data.materials[f.material_index].name!='NSERL_Brushed_Cast_Aluminum':continue
    x,y,z=xf@f.center
    if not (31.99<x<32.05 and 1.8<y<11.5 and 2.76<z<4.56):continue
    moved.update(f.vertices)
    if (xf.to_3x3()@f.normal).x>.93:f.material_index=sign_index
assert len(moved)>1000
for i in moved:
    v=shell.data.vertices[i]
    x,y,z=xf@v.co
    if z>4.27:y+=5.39-6.65
    elif z>3.60:y+=5.39-4.48
    v.co=inv@Vector((x,y,z))
shell.data.update()
anchor=bpy.data.objects['NSERL_Interior_Lobby_Offices_Seminar']
mats=[bpy.data.materials['NSERL_'+m] for m in ('Honey_Oak_Wood','Polished_Chrome','Brushed_Stainless',
    'Porcelain_White','Accent_Charcoal_Navy','Walnut_Wood','Cherry_Wood','Broom_Concrete')]
bm=bmesh.new()
def put(name,at,data=None,door=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('NSERL '+name)
        for mat in mats:data.materials.append(mat)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('NSERL '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)
    if door:
        o['campus_id']='nserl/breakroom/'+name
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

src=bmesh.new()
src.from_mesh(anchor.data)
xf=frame.inverted()@anchor.matrix_world
for v in src.verts:
    x,y,z=xf@v.co
    v.tag=10.24<x<13.96 and -24.34<y<-23.865 and 1.58<z<2.405
assert all(len({v.tag for v in f.verts})==1 for f in src.faces)
dead=[v for v in src.verts if v.tag]
print(len(dead))
assert len(dead)==8+5*(8+16+16+16)
bmesh.ops.delete(src,geom=dead,context='VERTS')
src.to_mesh(anchor.data)
src.free()
# Five real cabinet openings replace decorative fronts on a solid volume.
box(0,-.199,.40,3.70,.016,.80,5)
for z in (.012,.788):
    box(0,.008,z,3.70,.398,.024,0)
for i in range(6):
    box(-1.80+i*.72,.008,.40,.035,.398,.752,0)
for i in range(5):
    x=-1.44+.72*i
    box(x,.006,.388,.685,.394,.022,0)
    for j in range(3):
        u=x+(j-1)*.17
        for h in range(4):
            rod((u,.043,.024+h*.014),(u,.043,.038+h*.014),.076,3,24)
        rod((u,.044,.399),(u,.044,.5),.046,4 if i%2 else 3,24)
        rod((u,.044,.50),(u,.044,.501),.04,5,24)
        for k in range(8):
            def handle(t):
                return (u+.043+.033*math.sin(t),.044,.45+.033*math.cos(t))
            rod(handle(k*math.pi/8),handle((k+1)*math.pi/8),.005,1)
put('oak wall cabinet',(12.10,-24.126,1.592))
box(.33,-.017,.36,.66,.016,.72,0)
for x in (.028,.632):
    box(x,-.0045,.36,.056,.009,.72,0)
for z in (.028,.692):
    box(.33,-.0045,z,.548,.009,.056,0)
for z in (.08,.20):
    rod((.58,-.009,z),(.58,.038,z),.007,1)
rod((.58,.038,.06),(.58,.038,.22),.009,1)
leaf=None
for k in range(5):
    leaf=put('cupboard-'+str(k+1),(10.33+.72*k,-23.891,1.632),leaf,True)
# Rounded carafe handle, spout, warming plate and controls.
rod((13.29,-23.69,1.062),(13.29,-23.69,1.064),.085,4,24)
for z in (1.094,1.239):
    rod((13.345,-23.69,z),(13.411,-23.69,z),.009,4)
rod((13.411,-23.69,1.094),(13.411,-23.69,1.239),.01,4)
rod((13.29,-23.69,1.272),(13.29,-23.69,1.289),.065,4,24)
rod((13.29,-23.69,1.345),(13.29,-23.69,1.352),.052,4,16)
for j in range(3):
    rod((13.16+.041*j,-23.58,1.405),(13.16+.041*j,-23.57,1.405),.013,4)
rod((12.2,-23.78,1.292),(12.2,-23.78,1.244),.014,1)
for i in range(4):
    for j in range(3):
        box(10.976+.04*j,-23.544,1.09+i*.032,.03,.009,.023,2)
put('break room fittings',(0,0,0))
# The solid oak base filled most of the stainless bowl in the saved file.
# Lower its top below the drain, then reinstate the supports around the cut.
lowered=0
for v in anchor.data.vertices:
    x,y,z=xf@v.co
    if (min(abs(x-10.25),abs(x-13.95))<.0002 and
        min(abs(y+24.06),abs(y+23.42))<.0002 and abs(z-.972)<.0002):
        v.co=xf.inverted()@Vector((x,y,.819))
        lowered+=1
assert lowered==4
for left,right in ((10.25,11.85),(12.55,13.95)):
    box((left+right)/2,-23.74,.8965,right-left,.64,.155,0)
for back,front in ((-24.06,-23.94),(-23.48,-23.42)):
    box(12.20,(back+front)/2,.8965,.70,front-back,.155,0)
for i in range(5):
    for z in (.75,.85):
        rod((10.90+.72*i,-23.397,z),(10.90+.72*i,-23.38,z),.005,1)
put('sink supports and lower pulls',(0,0,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

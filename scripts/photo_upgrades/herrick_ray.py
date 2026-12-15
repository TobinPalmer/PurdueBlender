"""Ray W. Herrick high bay. Run on ad06bd36 and pass -- output.blend."""
import bpy, bmesh, math, sys, hashlib
from pathlib import Path
from mathutils import Matrix, Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='ad06bd364f751862130df3a398a1d810d1068c0360400e8dc3eba4504af3b871'
anchor=bpy.data.objects['HLAB_Int_HighBay_Equipment']
# Pull the east bench and screen clear of the equipment doorway at X 6.2.
for o,n in ((anchor,40),(bpy.data.objects['HLAB_Signage_And_Displays'],8)):
    moved=0
    for v in o.data.vertices:
        x,y,z=o.matrix_world@v.co
        if 4.49<x<6.71 and -.41<y<.56 and .16<z<1.5:
            v.co-=o.matrix_world.to_3x3().inverted()@Vector((.8,0,0))
            moved+=1
    assert moved==n,moved
mats=[bpy.data.materials['HLAB_'+n] for n in ('Dark_Steel','Galvanized_Steel','Anodized_Aluminum','Machinery_Blue',
    'Brushed_Stainless','Fire_Pipe_Red','Crane_Safety_Yellow','Chair_Fabric_Charcoal','Laminate_White')]
bm=bmesh.new()
def put(name,at,mesh=None,seat=False):
    global bm
    if mesh is None:
        mesh=bpy.data.meshes.new('Herrick '+name)
        for m in mats:
            mesh.materials.append(m)
        bm.to_mesh(mesh)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('Herrick '+name,mesh)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=Matrix.Translation(at)
    if seat:
        o['campus_id']='herrick-ray/highbay/'+name
        o['campus_action'],o['campus_role']='sit','seat'
    return mesh

def paint(verts,m):
    for v in verts:
        for f in v.link_faces:f.material_index=m

def box(x,y,z,w,d,h,m):
    frame=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=frame)['verts'],m)

def rod(a,b,r,m,segments=12):
    v=Vector(b)-Vector(a)
    frame=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=segments,cap_ends=True,radius1=r,radius2=r,depth=v.length,matrix=frame)['verts'],m)

# S09B. Duct collars, wall rail, conduit drops and hangers.
for i in range(17):
    x=-13.8+1.55*i
    rod((x-.023,.72,6.35),(x+.023,.72,6.35),.384,4,32)
for y,z,r,mat in ((1.085,4.84,.09,1),(.825,4.84,.048,0),(.665,4.84,.034,5)):
    rod((-14.2,y,z),(11.6,y,z),r,mat)
for x in (-11.5,-4.5,2.5,9.5):
    box(x,.927,4.724,.075,.706,.052,1)
    rod((x,.624,4.70),(x,1.28,4.18),.023,1)
    for dx in (-.225,.225):
        rod((x+dx,.72,6.676),(x+dx,.72,7.552),.017,1)
        box(x+dx,1.02,7.567,.049,.686,.054,1)
for x in (-9.8,-5.8,1.6,4.8):
    for dx in (-.182,.182):
        rod((x+dx,1.514,2.37),(x+dx,1.514,4.84),.023,1)
        rod((x+dx,1.514,4.84),(x+dx,1.08,4.84),.023,1)
    box(x,1.492,2.11,.58,.216,.523,2)
    box(x,1.375,2.11,.52,.018,.468,1)
    for j in range(4):
        box(x-.171+j*.114,1.353,2.11,.077,.027,.104,0)
    for z in (2.75,3.57,4.35):
        box(x,1.477,z,.492,.032,.038,4)
        for dx in (-.226,.226):
            box(x+dx,1.547,z,.031,.105,.038,4)
# An exposed ceiling grid above the two girders, with transverse service runs.
for y in (-7.45,-4.95,-2.34):
    rod((-14.3,y,9.021),(11.75,y,9.021),.043,5)
    for i in range(9):
        x=-13.5+3*i
        rod((x,y,9.062),(x,y,9.25),.013,1)
        rod((x-.044,y,9.021),(x+.044,y,9.021),.059,1)
for x in (-11.5,-8.5,-5.5,-2.5,.5,3.5,6.5,9.5):
    for y in (-7.15,-4.45,-1.75):
        box(x,y,8.931,.071,2.50,.075,2)
put('high bay suspended services',(0,0,0))

# Linked bench insert with mobile drawers, keyboard and display housing.
box(0,.317,1.283,.639,.034,.44,0)
box(.667,.034,.592,.462,.748,.646,3)
for i in range(5):
    z=.344+i*.124
    box(.667,-.352,z,.442,.024,.11,0)
    box(.667,-.379,z+.027,.339,.03,.023,4)
for x in (.505,.829):
    for y in (-.26,.322):
        rod((x-.026,y,.224),(x+.026,y,.224),.054,0)
box(0,-.173,1.093,.454,.164,.026,0)
for i in range(5):
    for j in range(13):
        box(-.196+j*.0325,-.231+i*.029,1.109,.028,.024,.007,2)
box(.324,-.176,1.097,.061,.106,.034,0)
for x in (-1.02,1.02):
    box(x,.075,.426,.046,.818,.066,0)
box(0,.49,.426,2,.059,.066,0)
insert=None
for i,x in enumerate((-9.8,-5.8,1.6,4.8)):
    insert=put('bench-'+str(i+1),(x,0,0),insert)
# Black wheeled seating in Flad's bay photo.
rod((0,0,-.078),(0,0,0),.215,7,32)
rod((0,0,-.419),(0,0,-.078),.031,4)
for i in range(5):
    t=i*math.tau/5
    x,y=.268*math.cos(t),.268*math.sin(t)
    rod((0,0,-.372),(x,y,-.435),.022,0)
    rod((x-.024,y,-.466),(x+.024,y,-.466),.044,0)
box(0,-.195,.087,.044,.034,.308,0)
box(0,-.182,.245,.359,.069,.188,7)
chair=None
for i,x in enumerate((-9.8,-5.8,1.6,4.8)):
    chair=put('chair-'+str(i+1),(x,-.908,.68),chair,True)

# The Flad photos show daylight through both ends. Release the 4x4 central
# lights from each curtain wall and shorten the three continuous center posts.
mats.append(
            bpy.data.objects['HLAB_Ext_Curtainwall_Glazing'].data.materials[0])
for sign,x,label in ((1,12.23,'east'),(-1,-14.85,'west')):
    for kind in ('Glazing','Frames'):
        o=bpy.data.objects['HLAB_Ext_Curtainwall_'+kind]
        b=bmesh.new()
        b.from_mesh(o.data)
        dead=[]
        shortened=0
        for v in b.verts:v.tag=False
        for v in b.verts:
            if v.tag:continue
            island={v}
            todo=[v]
            while todo:
                a=todo.pop()
                a.tag=True
                for edge in a.link_edges:
                    u=edge.other_vert(a)
                    if u not in island:
                        todo.append(u)
                        island.add(u)
            c=sum((o.matrix_world@u.co for u in island),Vector())/len(island)
            if abs(c.x-x)>.17 or not -7.05<c.y<-1.4:continue
            if abs(c.x-x)<.02 and abs(c.z-4.5)<.001 and min((o.matrix_world@u.co).z for u in island)<1:
                for u in island:
                    if (o.matrix_world@u.co).z<1:
                        u.co+=o.matrix_world.to_3x3().inverted()@Vector((0,0,5.766))
                shortened+=1
            elif .14<c.z<5.90:
                dead.extend(island)
        print(label,kind,len(dead),shortened)
        assert (len(dead),shortened)==((16*8,0) if kind=='Glazing' else (17*8,3))
        bmesh.ops.delete(b,geom=dead,context='VERTS')
        b.to_mesh(o.data)
        b.free()
    # Each local leaf extends downward from its top pivot. Saved in the raised pose.
    pivot=Vector((x+sign*.11,-4.225,5.803))
    length=2.805
    for half in ('upper','lower'):
        for y in (-2.76,-1.38,0,1.38,2.76):
            box(0,y,-length/2,.114,.075,length,2)
        for y in (-2.07,-.69,.69,2.07):
            for z in (-.049,-length/2,-length+.049):
                box(0,y,z,.114,1.305,.098,2)
            for z in (-.72575,-2.07925):
                box(0,y,z,.024,1.305,1.2555,9)
        turn=Matrix.Rotation(math.radians(sign*(-76 if half=='upper' else 76)),4,'Y')
        ident=label+' fold '+half
        put(ident,pivot)
        leaf=bpy.data.objects['Herrick '+ident]
        leaf.matrix_world=Matrix.Translation(pivot)@turn
        leaf['panel_length_m']=length
        leaf['fold_pair']=label
        pivot+=turn.to_3x3()@Vector((0,0,-length))
        if half=='upper':
            rod((0,-2.8,0),(0,2.8,0),.061,0,24)
            put(label+' center hinge',pivot)
    box(0,0,0,.26,5.65,.047,1)
    put(label+' sill',(x-sign*.04,-4.225,.1465))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

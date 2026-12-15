"""Restore Henni's lounge seating and separate the glazed entry. Pass -- output.blend."""
import bpy, bmesh, sys, hashlib, math
from mathutils import Vector, Matrix
from pathlib import Path

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='fc3a3e79c8a57d4c93f1c5ab422238366940e35a42488c04f5ee65a3dc5f3059'
def p(x,y,z):
    s,t=x/11.77,y/6.35
    return Vector((462.3789+11.7972*s+.1103*t-.0679*s*t,-309.4907-.0888*s+6.4736*t-.211*s*t,z))

def uv(pt):
    x,y=pt.x-462.3789,pt.y+309.4907
    t=y/6.4
    for _ in range(4):
        s=(x-.1103*t)/(11.7972-.0679*t)
        t=(y+.0888*s)/(6.4736-.211*s)
    return (11.77*s,6.35*t,pt.z)

salon=bpy.data.objects['HENNI_Floor1_Salon_Furnishings']
def place(name,frame,data):
    o=bpy.data.objects.new('Henni '+name,data)
    salon.users_collection[0].objects.link(o)
    o.parent=salon.parent
    o.matrix_world=frame
    return o

def take(obj,select,frame):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        v.tag=select(*uv(obj.matrix_world@v.co)) and (obj!=salon or all(obj.data.materials[f.material_index].name in ("HENNI_Salon_Black_Leather","HENNI_Curved_Mahogany") for f in v.link_faces))
    assert all(len({v.tag for v in f.verts})==1 for f in bm.faces)
    copy=bm.copy()
    for mesh,keep in ((bm,False),(copy,True)):
        bmesh.ops.delete(mesh,geom=[v for v in mesh.verts if v.tag!=keep],context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    copy.transform(frame.inverted()@obj.matrix_world)
    data=bpy.data.meshes.new('Henni extracted '+obj.name)
    for m in obj.data.materials:
        data.materials.append(m)
    copy.to_mesh(data)
    copy.free()
    print(obj.name,len(data.vertices))
    return data

hinge=Matrix.Translation(p(11.725,3.666,.028))
for suffix,n in [('Exterior_Trim_Windows',80),('Exterior_Glazing',8)]:
    data=take(bpy.data.objects['HENNI_'+suffix],
              lambda x,y,z:11.6<x<11.8 and 2.833<y<3.667 and .027<z<2.097,hinge)
    assert len(data.vertices)==n
    o=place('entry '+suffix,hinge,data)
    if n==80:
        leaf=o
        leaf['campus_id']='henni/storefront/door'
        leaf['campus_role'],leaf['campus_action']='door','swing'
        leaf['campus_axis'],leaf['campus_open_deg']='Z',90.
    else:
        # Join glass into the moving mesh, retaining its printed UV layer.
        bpy.ops.object.select_all(action='DESELECT')
        for part in (leaf,o):
            part.select_set(True)
        bpy.context.view_layer.objects.active=leaf
        bpy.ops.object.join()

centers=[(10.92,5.2),(10.92,4.42),(9.95,5.56)]
old=take(salon,lambda x,y,z:any(abs(x-a)<.28 and abs(y-b)<.28 and z<.99 for a,b in centers)
        ,Matrix.Identity(4))
bpy.data.meshes.remove(old)
mats=[bpy.data.materials['HENNI_'+s] for s in ('Salon_Black_Leather','Curved_Mahogany','Black_Aluminum',
       'LED_Warm','Ceramic_Pot_Gray','SnakePlant_Light','SnakePlant_Dark','Bottle_Plum','Brushed_Brass')]
def mesh(name):
    data=bpy.data.meshes.new(name)
    for m in mats:
        data.materials.append(m)
    bm.to_mesh(data)
    bm.free()
    return data

def paint(verts,mat):
    for v in verts:
        for f in v.link_faces:
            f.material_index=mat

def rod(a,b,r,mat,r2=None):
    v=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=12,cap_ends=True,radius1=r,radius2=r if r2 is None else r2,
          depth=v.length,matrix=m)['verts'],mat)

def cushion(center,dims,rad):
    sub=bmesh.new()
    bmesh.ops.create_cube(sub,size=1,matrix=Matrix.Diagonal((*dims,1)))
    bmesh.ops.bevel(sub,geom=list(sub.edges),offset=rad,segments=5,affect='EDGES')
    vs={v:bm.verts.new(Vector(center)+v.co) for v in sub.verts}
    for f in sub.faces:
        bm.faces.new([vs[v] for v in f.verts]).smooth=True
    sub.free()

bm=bmesh.new()
cushion((0,0,-.056),(.478,.48,.112),.052)
cushion((.196,0,.184),(.105,.48,.414),.049)
for side in (-.258,.258):
    for x in (-.231,.231):
        rod((x,side,-.52),(x,side,.025),.015,1,.022)
    points=[(-.231,side,.025)]
    for i in range(17):
        a=i*math.pi/16
        points.append((-.231*math.cos(a),side,.052+.103*math.sin(a)))
    points.append((.231,side,.025))
    for a,b in zip(points,points[1:]):
        rod(a,b,.021,1)
    rod((-.232,side,-.08),(.232,side,-.08),.021,1)
for x in (-.177,.177):
    rod((x,-.258,-.1),(x,.258,-.1),.019,1)
chair=mesh('Henni curved mahogany lounge chair')
for i,(x,y) in enumerate(centers):
    o=place('waiting '+str(i+1),Matrix.Translation(p(x,y,.58))@Matrix.Rotation(math.pi/2 if i==2 else 0,4,'Z'),chair)
    o['campus_id']='henni/waiting/'+str(i+1)
    o['campus_action'],o['campus_role']='sit','seat'

# Replace the rectangular sign backing with an oval rim and retain the original art.
old=take(bpy.data.objects['HENNI_Awning_And_Signage'],
         lambda x,y,z:11.46<x<11.51 and 4.49<y<5.05 and 1.47<z<3.151,Matrix.Identity(4))
assert len(old.vertices)==32
bpy.data.meshes.remove(old)
bm=bmesh.new()
mats.append(bpy.data.materials['HENNI_Sign_Open_Neon_Mat'])
uvlayer=bm.loops.layers.uv.new()
rings=[]
for x in (-.018,.018):
    rings.append([bm.verts.new((x,.303*math.cos(i*math.pi/32),.168*math.sin(i*math.pi/32))) for i in range(64)])
front=bm.faces.new(rings[1])
front.material_index=9
for loop in front.loops:
    loop[uvlayer].uv=(.5+loop.vert.co.y*.464/.303,.5+loop.vert.co.z*.433/.168)
bm.faces.new(rings[0][::-1]).material_index=2
for i in range(64):
    bm.faces.new([rings[0][i-1],rings[0][i],rings[1][i],rings[1][i-1]]).material_index=2
for side in (-1,1):
    rod((0,.186*side,.13),(0,.361*side,1.54),.003,1)
place('OPEN oval',Matrix.Translation(p(11.485,4.77,1.61)),mesh('Henni window sign'))

# Black pendant frame and flanking plants in the shop's shelf photograph.
bm=bmesh.new()
rod((0,0,3.15),(0,0,2.37),.005,2)
rod((0,0,2.37),(0,0,2.28),.031,8)
rod((0,0,2.28),(0,0,2.13),.027,3)
for i in range(6):
    a,b=i*math.pi/3,(i+1)*math.pi/3
    def pt(t,r,z):
        return (r*math.cos(t),r*math.sin(t),z)
    rod(pt(a,.048,2.33),pt(a,.118,2.06),.006,2)
    for r,z in ((.048,2.33),(.118,2.06)):
        rod(pt(a,r,z),pt(b,r,z),.006,2)
place('retail cage pendant',Matrix.Translation(p(10.98,1.28,0)),mesh('Henni pendant'))
for side in (-1,1):
    bm=bmesh.new()
    rod((0,0,0),(0,0,.021),.123,2)
    rod((0,-.156,.01),(0,0,.01),.01,2)
    rod((0,-.15,-.082),(0,-.067,.006),.009,2)
    rod((0,0,.021),(0,0,.14),.073,4,.095)
    rod((0,0,.14),(0,0,.16),.099,4)
    for i in range(13):
        a=i*2.4
        r=.09+i*.008
        h=.37-i*.016
        mid=(r*.56*math.cos(a),r*.56*math.sin(a),h)
        rod((0,0,.15),mid,.003,6)
        points=[(0,0,.165),(r*math.cos(a),r*math.sin(a),h-.061)]
        va,vb=[bm.verts.new(v) for v in points]
        center=bm.verts.new(mid)
        for sign in (1,-1):
            edge=bm.verts.new(Vector(mid)+Vector((.04*sign*math.sin(a),-.04*sign*math.cos(a),-.026)))
            for tri in ((va,edge,center),(center,edge,vb)):
                bm.faces.new(tri if sign==1 else tri[::-1]).material_index=7 if side==1 and i%3==0 else 5+i%2
    place('retail planter '+str(side),Matrix.Translation(p(10.2+side*.884,.398,2.22)),mesh('Henni price board pot'))

# In the lounge photograph the pot rises above the arms between the chairs.
# Put the book on the quartz counter, freeing the original corner table.
for v in salon.data.vertices:
    x,y,z=uv(salon.matrix_world@v.co)
    if 10.73<x<10.99 and 5.65<y<5.89 and .574<z<.599:
        v.co=salon.matrix_world.inverted()@p(x-.735,y-3.49,z+.640)
    elif 10.212<x<10.627 and 5.55<y<5.97 and z<1.1:
        v.co=salon.matrix_world.inverted()@p(x+.48,y+.03,.515+z+.32*max(0,z-.426))
# Retail wall photograph shows clusters by brand, mostly black, blue and white.
for f in salon.data.polygons:
    x,y,z=uv(salon.matrix_world@f.center)
    if 9.25<x<11.15 and .33<y<.43 and 1.151<z<2.12:
        if salon.data.materials[f.material_index].name.startswith('HENNI_Bottle_'):
            name=('Black_Aluminum' if x>10.82 else 'Bottle_Teal' if 10.11<x<10.45 else 'Bottle_White') if z>1.83 else ('Bottle_White' if int(x*4)%3 else 'Bottle_Plum')
            f.material_index=salon.data.materials.find('HENNI_'+name)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

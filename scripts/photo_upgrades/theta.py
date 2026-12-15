"""607 Russell. Fall 2016 Theta Kite p.3. Blender 5.3.1 on d0438861 -- output.blend."""
import bpy, bmesh, hashlib, math, sys
from mathutils import Matrix,Vector
from pathlib import Path
from math import pi,sin,cos

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='d04388618959f4962b5d4d10da067b3b039542d1eaa90c301415c8aa527aee2f'
frame=Matrix.Translation((-15.5042,-19.7565,0))@Matrix.Rotation(math.radians(.5229),4,'Z')
anchor=bpy.data.objects['Refinement Loggia Landing Indiana limestone']
mats=[bpy.data.materials[n] for n in ('Bronze frames.002','Brushed brass.002','Oak.002','Walnut.002',
    'Painted warm white.002','Lounge navy.001','Opal glass.002','Merlot','Ochre enamel','Ivory linen.002','Private dining sage.001')]
for name,rgb in [('Polished ebony',(.017,.012,.011)),('Rose foyer',(.416,.091,.055))]:
    mat=bpy.data.materials.new('Theta '+name)
    mat.diffuse_color=(*rgb,1)
    shader=mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=mat.diffuse_color
    shader.inputs['Roughness'].default_value=.22 if name=='Polished ebony' else .69
    mats.append(mat)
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


def put(name,x,y,z,data=None):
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
    obj.matrix_world=frame @ Matrix.Translation((x,y,z))
    return obj


# A single solid blank originally backed both leaves, sidelights and transom.
for part in ('Door Bronze frames.002','Panel Lounge navy.001','Pull Brushed brass.002','Portal Painted warm white.002'):
    bpy.data.objects.remove(bpy.data.objects['Refinement Loggia '+part],do_unlink=True)
bm=bmesh.new()
box(0,0,3.98,.245,2.36,1.09,12)
box(0,0,2.856,.245,2.36,.046,4)
for side in (-1,1):
    box(0,side*1.147,1.79,.245,.066,2.13,4)
    box(0,side*.794,1.79,.245,.044,2.13,4)
    box(0,side*.957,1.039,.245,.31,.555,12)
    box(0,side*.957,2.803,.245,.31,.052,4)
    box(0,side*1.146,3.156,.245,.066,.554,4)
    box(0,side*.558,3.156,.245,.036,.554,4)
    box(-.14,side*1.165,2.58,.043,.093,3.63,4)
box(0,0,3.156,.245,.036,.554,4)
box(0,0,.747,.25,1.54,.026,1)
put('Theta entrance jambs and fanlight',29.478,20.3,0)
for side in (-1,1):
    bm=bmesh.new()
    box(-.034,-side*.379,1.028,.068,.742,2.052,0)
    for h in (.57,1.53):
        for d in (-.076,.008):
            box(d,-side*.379,h,.016,.61,.807,5)
    for x in (-.126,.058):
        rod((x,-side*.665,.873),(x,-side*.665,1.16),.017,1)
        for z in (.9,1.13):
            rod((x,-side*.665,z),(-.034,-side*.665,z),.012,1)
    o=put('Theta loggia '+('north' if side>0 else 'south'),29.675,20.3+side*.759,.775)
    o['campus_role'],o['campus_action']='door','swing'
    o['campus_id']='theta/loggia/'+('north' if side>0 else 'south')
    o['campus_axis'],o['campus_open_deg']='Z',side*90.

# Black outlined kite with stepped tiers of gold candle arms and drops.
bm=bmesh.new()
rod((0,0,0),(0,0,-1.48),.022,1)
rod((0,0,-.068),(0,0,0),.123,1)
for i in range(4):
    a=i*pi/2+pi/4
    pt=(.59*cos(a),.59*sin(a),-.57)
    rod((0,0,-.14),pt,.024,11)
    rod(pt,(0,0,-1.43),.024,11)
    rod(pt,(.59*cos(a+pi/2),.59*sin(a+pi/2),-.57),.012,11)
for n,h,r in [(6,-.757,.285),(4,-1.074,.172)]:
    for i in range(n):
        a=2*pi*i/n
        x,y=r*cos(a),r*sin(a)
        rod((0,0,h-.091),(x,y,h),.016,1)
        rod((x,y,h),(x,y,h+.04),.065,11)
        rod((x,y,h+.04),(x,y,h+.185),.018,6)
        rod((x,y,h-.104),(x,y,h),.008,1)
        rod((x,y,h-.145),(x,y,h-.104),.019,1)
fixture=put('Theta kite chandelier',27.51,20.3,4.516)
light=bpy.data.lights.new('Theta foyer glow','POINT')
light.color=(1,.75,.48)
light.energy=97
light.shadow_soft_size=.39
obj=bpy.data.objects.new(light.name,light)
anchor.users_collection[0].objects.link(obj)
obj.parent=fixture
obj.location=(0,0,-.863)

# Rounded bass rim, short treble return, closed lid, lyre and fallboard.
bm=bmesh.new()
rim=[(-.748,-.05),(.748,-.05),(.748,.45),(.697,.606),(.574,.747),(.371,.862),
     (.205,.951),(.095,1.119),(-.031,1.284),(-.173,1.356),(-.411,1.368),
     (-.574,1.315),(-.703,1.184),(-.748,1.011)]
for z,h,m in [(.655,.258,11),(.913,.009,1),(.922,.039,11)]:
    rings=[[bm.verts.new((x,y,t)) for x,y in rim] for t in (z,z+h)]
    for loop in [rings[0][::-1],rings[1]]:
        bm.faces.new(loop).material_index=m
    for i in range(len(rim)):
        a,b=rings
        bm.faces.new([a[i-1],a[i],b[i],b[i-1]]).material_index=m
for x,y in ((-.655,.008),(.655,.008),(-.317,1.217)):
    box(x,y,.359,.086,.086,.598,11)
    rod((x-.026,y,.036),(x+.026,y,.036),.036,1)
    rod((x,y,.061),(x,y,.095),.062,1)
box(0,-.161,.666,1.49,.245,.065,11)
for side in (-1,1):
    box(side*.68,-.161,.736,.125,.238,.121,11)
    box(side*.085,.104,.382,.035,.04,.55,11)
box(0,.104,.102,.266,.112,.082,11)
for x in (-.065,0,.065):
    rod((x,-.079,.084),(x,.062,.099),.015,1)
box(0,.132,1.066,.81,.037,.218,11)
box(0,.081,.982,.863,.104,.035,11)
put('Theta 1907 Baldwin baby grand',15.01,11.18,.76)
bm=bmesh.new()
box(0,0,-.044,.81,.369,.088,11)
for x in (-.341,.341):
    for y in (-.132,.132):
        box(x,y,-.277,.046,.046,.398,11)
bench=put('Theta piano bench',15.01,10.535,1.236)
bench['campus_role'],bench['campus_action'],bench['campus_id']='seat','sit','theta/baldwin/bench'
keys={}
whites=0
for midi in range(21,109):
    dark=midi%12 in (1,3,6,8,10)
    if dark not in keys:
        bm=bmesh.new()
        box(0,-.071 if dark else -.112,.012,.013 if dark else .0226,.139 if dark else .221,.024,11 if dark else 9)
    x=15.01+(whites-26+(0 if dark else .5))*.0235
    o=put(f'Theta Baldwin key {midi:03}',x,11.13,1.483 if dark else 1.459,keys.get(dark))
    keys[dark]=o.data
    o['campus_role'],o['campus_action']='piano_key','play_note'
    o['campus_id'],o['campus_midi_note']=f'theta/baldwin/key/{midi}',midi
    whites+=int(not dark)
assert whites==52
bm=bmesh.new()
box(0,0,.781,1.29,1.02,.062,3)
for x in (-.561,.561):
    for y in (-.434,.434):
        box(x,y,.375,.058,.058,.75,3)
for x in (-.36,.36):
    box(x,0,.823,.245,.321,.022,7)
    box(x,.009,.839,.233,.282,.01,9)
put('Theta north alcove card table',18.87,11.4,.76)
bpy.data.objects['Refinement 1957 Rafter Painted warm white.002'].material_slots[0].material=mats[3]
bm=bmesh.new()
for x in (13.58,18.45,22.69,25.68):
    for j in range(9):
        u=x+(j-4)*.083
        box(u,.263+.04*(j%2),2.211,.085,.058,2.84,7 if j%3 else 8)
        for z in (1.245,1.326,2.573,2.652,3.261):
            box(u,.296+.04*(j%2),z,.085,.009,.031,2)
    box(x,.345,2.051,.774,.043,.115,1)
put('Theta striped drapery',0,0,0)

# Page 3, two sage ottomans tucked under a white three-drawer console.
bm=bmesh.new()
box(0,0,.796,2.12,.488,.052,4)
for dx in (-.998,.998):
    for dy in (-.19,.19):
        box(dx,dy,.385,.048,.048,.77,4)
for dx in (-.662,0,.662):
    box(dx,0,.679,.648,.419,.173,4)
    rod((dx,.212,.679),(dx,.254,.679),.021,1)
put('Theta parlor console',22.36,7.412,.76)
bm=bmesh.new()
box(0,0,-.246,.567,.511,.398,10)
box(0,0,-.082,.599,.537,.03,3)
box(0,0,-.034,.601,.539,.068,10)
stool=None
for side in (-1,1):
    stool=put('Theta parlor ottoman',22.36+side*.473,7.571,1.205,stool.data if stool else None)
    mod=stool.modifiers.new('Piping','BEVEL')
    mod.width=.016
    mod.segments=2
# Opposing chairs at the card table, clear of the piano bench.
for side in (-1,1):
    bm=bmesh.new()
    box(0,0,-.04,.479,.439,.08,10)
    for dx in (-.204,.204):
        for dy in (-.19,.19):
            box(dx,dy,-.26,.04,.042,.36,3)
        box(dx,side*.199,.19,.04,.042,.455,3)
    for d in (-1,1):
        rod((d*.196,side*.199,.012),(-d*.196,side*.199,.385),.015,3)
    box(0,side*.199,.433,.461,.048,.08,3)
    seat=put('Theta study chair',18.87,11.4+side*.831,1.2)
    seat['campus_id']='theta/cards/'+('north' if side>0 else 'south')
    seat['campus_role'],seat['campus_action']='seat','sit'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

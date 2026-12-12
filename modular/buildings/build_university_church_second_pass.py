"""University Church. Blender --background --python FILE -- BASE OUT REPO REPORT."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import bmesh
import bpy
from mathutils import Vector

BASE, OUT, REPO, REPORT = map(Path, sys.argv[sys.argv.index('--')+1:])
BASE_SHA = '7e0e88769d49aa3524206ae9bf498a73ef6e45e35df9a78996ae9b101b6c8fd9'
BID = 'massing_university_church_84b2a1b'
if hashlib.sha256(BASE.read_bytes()).hexdigest() != BASE_SHA or BASE.resolve() == OUT.resolve():
    raise RuntimeError('Build requires the exact baseline and a separate output file')
spec = importlib.util.spec_from_file_location('sp_kit',REPO/'scripts/second_pass/sp_kit.py')
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)
A = K.Asset(str(BASE),BID,prefix='UC')
A.path = str(OUT)
if A.root is None:
    A.root=bpy.data.objects.new('AssetRoot',None)
    A.col.objects.link(A.root)
A.root['survey_basis']='Purdue GIS FID 797, 2018 Indiana 3DEP, dated architecture photographs and Purdue UC plans'
A.root['detail_limits']='Private F2 and modern historic-room furnishings are estimated.'
P=[(-24.54,18.86),(-24.56,21.24),(-13.77,21.34),(-13.75,19),(-10.73,19.03),(-10.69,15.58),
   (9.58,15.77),(9.63,10.03),(23.07,10.16),(23.32,-15.57),(9.21,-15.71),(9.03,2.73),
   (-10.77,2.54),(-10.57,-17.37),(-12.79,-17.39),(-12.75,-21.23),(-24.85,-21.35),
   (-24.89,-17.47),(-27.19,-17.49),(-27.54,18.83)]
NAV=K.ccw([P[j] for j in (18,13,4,3,2,1,0,19)])
EAST=K.ccw([P[j] for j in (10,9,8,7)])
CON=K.ccw([(-10.75,4.63),(9.06,4.81),P[6],P[5]])
NAVE_INNER=K.ccw([(-26.85,-16.94),(-11.13,-16.8),(-11.23,18.55),(-14.24,18.55),
                  (-14.24,20.88),(-23.90,20.88),(-23.90,18.55),(-27.00,18.55)])
TOWER_CENTER=(-8.53,10.54)
TOWER=[(-11.19,7.64),(-5.63,7.64),(-5.63,13.44),(-11.19,13.44)]

K.standard_materials(A,brick=(.315,.093,.057),stone=(.68,.63,.53),frame=(.83,.82,.74),
    roof=(.074,.082,.088),extra={
      'warm_stone':(.52,.47,.38),'copper':(.145,.263,.206),'dark_copper':(.082,.127,.103),
      'plaster':(.61,.625,.64),'moulding':(.73,.705,.641),'ceiling':(.78,.77,.726),
      'carpet':(.117,.098,.083),'tile':(.25,.244,.231),'base':(.042,.049,.052),
      'seat':(.036,.041,.05),'tablet':(.26,.153,.086),'screen':(.88,.88,.84),
      'organ':(.093,.071,.043),'bronze':(.42,.257,.081),'bulb':(.95,.83,.64),
      'fabric':(.244,.22,.18),'wood':(.248,.12,.057),'blue':(.087,.21,.31),'exit':(.61,.036,.013),
    })
for material_key, color in list(A.mats.items()):
    if isinstance(color, tuple):
        A.mats[material_key]=K.mat_plain('UC | '+material_key,color,.63,.55 if material_key=='bronze' else 0)
A.mats['glass']=K.mat_plain('UC | white-sash daylight glazing',(.44,.59,.67),.13)
nt=A.mat('glass').node_tree
p=nt.nodes.get('Principled BSDF')
p.inputs['Transmission Weight'].default_value=.52
trans=nt.nodes.new('ShaderNodeBsdfTransparent')
trans.inputs[0].default_value=(.90,.95,1,1)
mix=nt.nodes.new('ShaderNodeMixShader')
mix.inputs[0].default_value=.55
nt.links.new(p.outputs[0],mix.inputs[1])
nt.links.new(trans.outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
p=A.mat('bulb').node_tree.nodes.get('Principled BSDF')
p.inputs['Emission Color'].default_value=(1,.82,.57,1)
p.inputs['Emission Strength'].default_value=.75

def subtract(ob,poly,z0,z1,label):
    bm=bmesh.new(); K.bm_prism(bm,K.ccw(poly),z0,z1)
    cutter=A.add_mesh('Temporary '+label,bm,[A.mat('plaster')])
    mod=ob.modifiers.new(label,'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    mod.material_mode='TRANSFER'
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old=ob.data;ob.modifiers.clear();ob.data=mesh;mesh.name=old.name
    bpy.data.meshes.remove(old);bpy.data.objects.remove(cutter,do_unlink=True)


class Mesh:
    def __init__(self,name):
        self.name=name
        self.bms={}

    def bm(self,key):
        if key not in self.bms:
            self.bms[key]=bmesh.new()
        return self.bms[key]

    def prism(self,poly,z0,z1,key):
        if z1-z0>=.0001:
            K.bm_prism(self.bm(key),K.ccw(poly),z0,z1)

    def box(self,x0,x1,y0,y1,z0,z1,key):
        if x1-x0>.0001 and y1-y0>.0001:
            self.prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,key)

    def beam(self,p0,p1,r,key,div=10):
        tangent=Vector(p1)-Vector(p0)
        if tangent.length<.0001:
            return
        d=tangent.normalized()
        u=d.cross(Vector((0,0,1)) if abs(d.z)<.85 else Vector((1,0,0))).normalized()
        v=d.cross(u)
        bm=self.bm(key)
        lo,hi=([bm.verts.new(Vector(p)+r*(math.cos(i*math.tau/div)*u+math.sin(i*math.tau/div)*v)) for i in range(div)]
                  for p in (p0,p1))
        for i in range(div):
            j=(i+1)%div;bm.faces.new((lo[i],lo[j],hi[j],hi[i]))
        bm.faces.new(lo[::-1]);bm.faces.new(hi)

    def oriented(self,a,t,n,u0,u1,z0,z1,d0,d1,key):
        if u1-u0>.0001 and z1-z0>.0001:
            K.bm_box_oriented(self.bm(key),a,t,n,u0,u1,z0,z1,d0,d1)

    def plate(self,poly,holes,z0,z1,key):
        bm=bmesh.new();K.bm_prism(bm,K.ccw(poly),z0,z1)
        ob=A.add_mesh('Temporary room plate',bm,[A.mat(key)])
        for x0,x1,y0,y1 in holes:
            subtract(ob,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0-.03,z1+.03,'Interior floor void')
        self.bm(key).from_mesh(ob.data);bpy.data.objects.remove(ob,do_unlink=True)

    def finish(self,col=None):
        for key,bm in self.bms.items():
            if not len(bm.faces):
                bm.free();continue
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            ob=A.add_mesh(self.name+' | '+key,bm,[A.mat(key)])
            K.uv_walls(ob)
            if col is not None:
                col.objects.link(ob);A.col.objects.unlink(ob)
        self.bms.clear()



def section(m, axis, pos0, pos1, profile, mat):
    if axis=='x':
        K.bm_profile_extrude(m.bm(mat),(0,0),(1,0),(0,1),profile,pos0,pos1)
    else:
        K.bm_profile_extrude(m.bm(mat),(0,0),(0,1),(1,0),profile,pos0,pos1)


def ellipse(cx,cz,rx,rz,div=36):
    return [(cx+rx*math.cos(i*math.tau/div),cz+rz*math.sin(i*math.tau/div)) for i in range(div)]


def ring_shape(m,a,t,n,un,z,rx,rz,wide,front,mat='stone',semi=False):
    u=math.pi if semi else math.tau
    count=24 if semi else 36
    for i in range(count):
        a0=u*i/count
        a1=u*(i+1)/count
        p=[(un+(rx+d)*math.cos(g),z+(rz+d)*math.sin(g))
           for d,g in ((0,a0),(0,a1),(wide,a1),(wide,a0))]
        K.bm_profile_extrude(m.bm(mat),a,t,n,p,front-.085,front)


def curve_head(w,h,z,spring):
    return [(-w/2,z),(w/2,z)]+[(w/2*math.cos(math.pi*i/24),spring+(h-spring)*math.sin(math.pi*i/24))
                                for i in range(25)]


def pos(wing,i,x,y):
    a,t,n,_=wing.edge(i)
    return (x-a[0])*t[0]+(y-a[1])*t[1]


def profile2(m,w,i,u,profile,mat,d0,d1):
    a,t,n,_=w.edge(i)
    K.bm_profile_extrude(m.bm(mat),a,t,n,[(u+x,z) for x,z in profile],d0,d1)


def cut(w,i,u,profile,depth=.92):
    a,t,n,_=w.edge(i)
    w.cutters.append((a,t,n,[(u+x,z) for x,z in profile],depth))


def arch(m,w,i,u,width,z0,spring,top,cols=3,rows=6):
    a,t,n,_=w.edge(i)
    p=curve_head(width,top,z0,spring)
    cut(w,i,u,p)
    profile2(m,w,i,u,p,'glass',-.207,-.184)
    def pt(x,z,d=-.173):return (a[0]+t[0]*(x+u)+n[0]*d,a[1]+t[1]*(x+u)+n[1]*d,z)
    for p0,p1 in zip(p,p[1:]+p[:1]):
        m.beam(pt(*p0),pt(*p1),.029,'frame',6)
    for k in range(1,cols):
        x=-width/2+width*k/cols
        m.beam(pt(x,z0),pt(x,spring),.018,'frame',6)
    for k in range(1,rows+1):
        z=z0+(spring-z0)*k/rows
        m.beam(pt(-width/2,z),pt(width/2,z),.016,'frame',6)
    for k in range(1,6):
        angle=math.pi*k/6
        m.beam(pt(0,spring),pt(width/2*math.cos(angle),spring+(top-spring)*math.sin(angle)),.018,'frame',6)
    ring_shape(m,a,t,n,u,spring,width/2,top-spring,.145,.035,'brick',True)
    m.oriented(a,t,n,u-width/2-.10,u+width/2+.10,z0-.088,z0,-.09,.115,'stone')
    m.oriented(a,t,n,u-width/2-.075,u-width/2+.008,z0,spring,-.2,.009,'warm_stone')
    m.oriented(a,t,n,u+width/2-.008,u+width/2+.075,z0,spring,-.2,.009,'warm_stone')
    ring_shape(m,a,t,n,u,spring,width/2,top-spring,.084,-.30,'moulding',True)


def oval(m,w,i,u,zc,rx,rz):
    p=ellipse(0,zc,rx,rz)
    cut(w,i,u,p)
    profile2(m,w,i,u,p,'glass',-.18,-.16)
    a,t,n,_=w.edge(i)
    ring_shape(m,a,t,n,u,zc,rx,rz,.13,.115)
    m.oriented(a,t,n,u-rx,u+rx,zc-.027,zc+.027,-.17,-.13,'frame')
    m.oriented(a,t,n,u-.027,u+.027,zc-rz,zc+rz,-.17,-.13,'frame')


def sash(wing,i,u,z,w,h,depth=.86,**kwargs):
    wing.opening(i,u,z,w,h,depth=.25,**kwargs)
    a,t,n,profile,_=wing.cutters[-1]
    wing.cutters[-1]=(a,t,n,profile,depth)


def door(m,w,i,u,width,z0,z1,transom=0.,surround=.16):
    a,t,n,_=w.edge(i)
    l,r=u-width/2,u+width/2
    p=[(-width/2,z0),(width/2,z0),(width/2,z1+transom),(-width/2,z1+transom)]
    cut(w,i,u,p)
    d0,d1=-.16,-.108
    def b(x0,x1,a0,a1,key='frame',s0=d0,s1=d1):
        m.oriented(a,t,n,x0,x1,a0,a1,s0,s1,key)
    b(l,r,z0+.018,z1-.028,'dark',-.188,-.16)
    for x0,x1 in ((l+.02,u-.017),(u+.017,r-.02)):
        b(x0,x1,z0+.027,z1-.03)
        for x in (x0+.10,(x0+x1)*.5):
            for row in range(4):
                z=z0+.24+row*(z1-z0-.58)/4
                b(x+.024,x+(x1-x0)*.44,z,z+(z1-z0-.71)/4,'warm_stone',-.106,-.101)
                b(x+.044,x+(x1-x0)*.44-.02,z+.02,z+(z1-z0-.71)/4-.02,'frame',-.102,-.095)
    if transom:
        b(l,r,z1+.048,z1+transom-.039,'glass',-.184,-.167)
        for j in range(1,6):
            x=l+width*j/6
            b(x-.018,x+.018,z1,z1+transom)
        b(l,r,z1-.018,z1+.052)
    b(l-surround,l+.012,z0,z1+transom,'stone',-.15,.077)
    b(r-.012,r+surround,z0,z1+transom,'stone',-.15,.077)
    b(l-surround,r+surround,z1+transom,z1+transom+surround,'stone',-.15,.077)


def cylinder(m,x,y,rings,key,segments=36):
    bm=m.bm(key)
    verts=[[bm.verts.new((x+r*math.cos((i+.5)*math.tau/segments),y+r*math.sin((i+.5)*math.tau/segments),z))
            for i in range(segments)] for z,r in rings]
    bm.faces.new(verts[0][::-1])
    for low,high in zip(verts,verts[1:]):
        for i in range(segments):
            j=(i+1)%segments
            bm.faces.new((low[i],low[j],high[j],high[i]))
    bm.faces.new(verts[-1])


def mesh_cut(ob,axis,d0,d1,profile,label):
    bm=bmesh.new()
    a,t,n=((0,0),(1,0),(0,1)) if axis=='x' else ((0,0),(0,1),(1,0))
    K.bm_profile_extrude(bm,a,t,n,profile,d0,d1)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    cutter=A.add_mesh('Temporary '+label,bm,[A.mat('plaster')])
    mod=ob.modifiers.new(label,'BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.solver='EXACT'
    mod.object=cutter
    bpy.context.view_layer.update()
    mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old=ob.data
    ob.modifiers.clear()
    ob.data=mesh
    mesh.name=old.name
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(cutter,do_unlink=True)


def gable_cut(ob,axis,lo,hi,mid,eave,ridge,d0,d1):
    mesh_cut(ob,axis,d0,d1,[(lo-1,eave-(ridge-eave)/(mid-lo)),(mid,ridge),
                          (hi+1,eave-(ridge-eave)/(hi-mid)),(hi+1,40),(lo-1,40)],'Sloped gable')
    K.uv_walls(ob)


def roof(m,axis,lo,hi,mid,eave,ridge,d0,d1):
    eave -= .12
    section(m,axis,d0,d1,[(lo,eave),(mid,ridge),(hi,eave),(hi,eave+.175),
                          (mid,ridge+.205),(lo,eave+.175)],'roof')
    for a,b in ((lo,mid),(mid,hi)):
        z0,z1=(eave+.03,ridge+.03) if a==lo else (ridge+.03,eave+.03)
        for d in (d0+.025,d1-.025):
            pts=((a,d,z0),(b,d,z1)) if axis=='x' else ((d,a,z0),(d,b,z1))
            m.beam(*pts,.074,'metal',6)


def walls(wing,inner,bottom,top):
    result=wing.build()
    ob=bpy.data.objects[f'UC_{wing.name}_Walls']
    if inner:
        subtract(ob,inner,bottom,top,'Interior void')
    K.uv_walls(ob)
    return ob


def band_portal(m,x,y,width,base,head):
    m.box(x-width/2-.14,x-width/2+.015,y-.13,y+.018,base,head,'moulding')
    m.box(x+width/2-.015,x+width/2+.14,y-.13,y+.018,base,head,'moulding')
    m.box(x-width/2-.20,x+width/2+.20,y-.15,y+.018,head,head+.13,'moulding')
    section(m,'x',y-.15,y+.025,[(x-width/2-.20,head+.13),(x+width/2+.20,head+.13),(x,head+.52)],'moulding')


def exterior_steps(m,x0,x1,y0,y1,depth,rise,n):
    profile=[(y0,0),(y1,0),(y1,rise)]
    for i in range(n-1,-1,-1):
        y=y0+i*depth
        profile.append((y,rise*(i+1)/n))
        if i:profile.append((y,rise*i/n))
    section(m,'y',x0,x1,profile,'stone')


def exterior():
    m=Mesh('Exterior | courses, sash and architectural ornament')
    n=K.Wing(A,'Nave',NAV,0,15.46)
    e=K.Wing(A,'East',EAST,0,13.83)
    c=K.Wing(A,'Connector',CON,0,7.72)
    t=K.Wing(A,'Tower',TOWER,0,17.42)
    n.band(.20,.60,.055,edges=[0,1,2,3,4,5,6,7])
    n.band(9.61,1.03,.084, edges=[1,7])
    n.band(10.43,.21,.21, edges=[1,7])
    for x in (-22.37,-18.80,-15.23):
        u=pos(n,0,x,-17.42)
        door(m,n,0,u,1.76,1.34,3.85,.63,.14)
        sash(n,0,u,7.79,1.34,1.30,depth=.81,mull=(4,3),frame_w=.088,head=.10)
    for i,ys in ((1,(-10.8,-5.4,0)),(7,(-10.8,-5.4,0,5.4,10.8))):
        for y in ys:
            arch(m,n,i,pos(n,i,-19,y),1.42,1.91,6.92,7.88)
    door(m,n,7,pos(n,7,-27.4,16.5),1.07,.91,3.09)
    cut(n,1,pos(n,1,-10.69,10.54),[(-.90,1.34),(.90,1.34),(.90,3.66),(-.90,3.66)])
    cut(n,1,pos(n,1,-10.69,16.05),[(-.53,1.34),(.53,1.34),(.53,3.44),(-.53,3.44)])
    for step in range(5):
        m.box(-28.42+step*.19,-27.35,15.82,17.18,.02,.91*(step+1)/5,'stone')
    ob=walls(n,NAVE_INNER,1.265,12.0)
    gable_cut(ob,'x',-27.52,-10.65,-19.03,10.64,15.44,-18.1,19.045)
    gable_cut(ob,'x',-24.57,-13.76,-19.08,10.64,13.55,19.045,21.9)
    roof(m,'x',-27.80,-10.40,-19.03,10.64,15.44,-17.78,19.08)
    roof(m,'x',-24.83,-13.51,-19.08,10.64,13.55,18.68,21.62)

    x0,x1=-25.02,-12.60
    exterior_steps(m,x0,x1,-23.61,-17.34,.33,1.34,7)
    for x in (-24.15,-20.58,-17.02,-13.45):
        y=-20.83
        m.box(x-.54,x+.54,y-.54,y+.54,1.34,1.49,'stone')
        cylinder(m,x,y,[(1.49,.492),(1.58,.492),(1.72,.459),(1.86,.46),(1.89,.459),
                        (3.4,.452),(5.5,.434),(7.5,.409),(9.22,.39),(9.30,.41),(9.43,.49)],'stone')
        m.box(x-.53,x+.53,y-.53,y+.53,9.42,9.56,'stone')
    m.box(x0,x1,-21.40,-17.34,9.55,9.78,'stone')
    m.box(x0+.08,x1-.08,-21.35,-17.34,9.78,10.32,'stone')
    m.box(x0-.12,x1+.12,-21.53,-17.34,10.32,10.64,'stone')
    for k in range(55):
        x=x0+.16+k*(x1-x0-.32)/54
        m.box(x-.045,x+.045,-21.45,-21.27,10.18,10.35,'stone')
    oculus=ellipse(-18.80,12.20,.618,.618)
    p=bmesh.new()
    K.bm_profile_extrude(p,(0,0),(1,0),(0,1),[(x0,10.64),(x1,10.64),(-18.80,14.08)],-21.40,-17.37)
    bmesh.ops.recalc_face_normals(p,faces=p.faces)
    ob=A.add_mesh('UC_Portico_Pediment',p,[A.mat('stone')])
    mesh_cut(ob,'x',-21.64,-20.56,oculus,'Pediment oculus')
    ring_shape(m,(0,-21.42),(1,0),(0,-1),-18.80,12.20,.62,.62,.17,.087)
    section(m,'x',-21.24,-21.211,oculus,'dark')
    for slope in (-1,1):
        for k in range(-4,5):
            o=k*.183
            a=math.sqrt(.599*.599-o*o/2)/math.sqrt(2) if abs(o)<.599*math.sqrt(2) else 0
            m.beam((-18.8+o/2-a,-21.36,12.2-slope*o/2-slope*a),
                   (-18.8+o/2+a,-21.36,12.2-slope*o/2+slope*a),.016,'frame',6)
    for lo,hi in ((x0,-18.80),(-18.80,x1)):
        z0,z1=(10.64,14.08) if lo==x0 else (14.08,10.64)
        section(m,'x',-21.58,-17.28,[(lo,z0-.105),(hi,z1-.105),(hi,z1+.12),(lo,z0+.12)],'stone')
    roof(m,'x',x0-.13,x1+.13,-18.80,10.70,14.16,-21.54,-17.26)
    cylinder(m,-18.80,-17.47,[(5.62,.20),(5.71,.20),(5.83,.27),(6.06,.23),(6.20,.14),(6.32,.18),(6.43,.061)],'stone',24)
    for x in (-22.37,-15.23):
        m.box(x-1.16,x+1.16,-17.60,-17.30,5.06,5.29,'stone')
        m.box(x-1.24,x+1.24,-17.65,-17.30,5.29,5.36,'stone')
    m.box(-20.04,-17.56,-17.63,-17.31,5.06,5.27,'stone')
    m.box(-19.13,-18.47,-17.63,-17.28,5.50,5.62,'stone')
    for sign in (-1,1):
        ps=[(-18.8+sign*dx,-17.56,z) for dx,z in
            ((1.17,5.23),(.96,5.36),(.77,5.55),(.53,5.71),(.365,5.73),(.30,5.63),(.355,5.54))]
        for a,b in zip(ps,ps[1:]):
            m.beam(a,b,.080,'stone',10)
    m.box(-19.42,-18.18,-17.539,-17.518,4.02,4.39,'dark')

    for i in (0,1,2,3):
        t.band(6.84,.15,.12,edges=[i])
        t.band(16.12,.21,.11,edges=[i])
        t.band(17.13,.29,.20,edges=[i])
        u=t.edge_len(i)/2
        sash(t,i,u,8.14,1.97,7.63,depth=.36,mull=(3,6),frame_w=.148,head=.19,
                  surround={'w':.22,'proj':.145})
    cut(t,3,pos(t,3,-11.43,10.54),[(-.90,1.265),(.90,1.265),(.90,3.66),(-.90,3.66)],1.15)
    cut(t,0,pos(t,0,-8.53,7.64),[(-.77,.45),(.77,.45),(.77,2.75),(-.77,2.75)],.85)
    walls(t,[(-11.03,8.02),(-6.01,8.02),(-6.01,13.06),(-11.03,13.06)],.39,6.75)
    tx,ty=TOWER_CENTER
    m.box(tx-2.45,tx+2.45,ty-2.45,ty+2.45,17.42,17.70,'stone')
    m.box(tx-2.15,tx+2.15,ty-2.15,ty+2.15,17.70,20.48,'stone')
    m.box(tx-2.29,tx+2.29,ty-2.29,ty+2.29,20.48,20.80,'stone')
    for ax in (-1,1):
        for ay in (-1,1):
            x,y=tx+ax*2.42,ty+ay*2.42
            m.box(x-.30,x+.30,y-.30,y+.30,17.53,17.84,'stone')
            cylinder(m,x,y,[(17.84,.137),(18.10,.128),(18.21,.22),(18.48,.25),(18.64,.19),
                            (18.72,.12),(18.82,.095),(18.94,.035)],'stone',20)
    for axis in ('x','y'):
        for sign in (-1,1):
            d=(ty if axis=='x' else tx)+sign*2.15
            u=(tx if axis=='x' else ty)
            section(m,axis,d-.017,d+.017,[(u-.71,18.12),(u+.71,18.12),(u+.71,19.86),(u-.71,19.86)],'dark')
            for j in range(10):
                z=18.26+j*.155
                section(m,axis,d-.032,d+.032,[(u-.64,z),(u+.64,z),(u+.64,z+.062),(u-.64,z+.062)],'warm_stone')
    cylinder(m,tx,ty,[(20.8,2.08),(21.01,2.16),(21.26,1.78),(23.39,1.72),(23.55,1.85)],'copper',8)
    for k in range(8):
        a=math.tau*k/8
        x,y=tx+1.63*math.cos(a),ty+1.63*math.sin(a)
        m.beam((x,y,21.2),(x,y,23.48),.038,'dark_copper',6)
    cylinder(m,tx,ty,[(23.55,1.75),(24.23,1.71),(24.92,1.61),(25.62,1.51),(26.32,1.37),(27.02,1.22),
                      (27.72,1.07),(28.42,.91),(29.12,.75),(29.82,.60),(30.52,.44),(31.22,.29),(32.05,.12)],'copper',8)
    for k in range(8):
        angle=math.tau*(k+.5)/8
        points=[(tx+r*math.cos(angle),ty+r*math.sin(angle),z) for z,r in
                ((23.55,1.75),(25.62,1.51),(27.72,1.07),(29.82,.60),(32.05,.12))]
        for p,q in zip(points,points[1:]):m.beam(p,q,.021,'dark_copper',6)
    cylinder(m,tx,ty,[(32.05,.09),(32.1,.15),(32.2,.18),(32.28,.105)],'bronze',24)
    m.beam((tx,ty,32.2),(tx,ty,33.62),.043,'dark_copper',8)
    m.beam((tx-.47,ty,33.13),(tx+.47,ty,33.13),.039,'dark_copper',8)

    for k in range(6):
        x=-9.12+3.30*k
        u=pos(c,0,x,4.7)
        if k in (1,5):door(m,c,0,u,1.08,.45,2.78,.13,.09)
        else:sash(c,0,u,1.01,1.95,1.74,depth=.69,mull=(4,3),frame_w=.07,head=.08)
    for x in (-8.8,-3.1,2.2,5.0,7.9):
        sash(c,2,pos(c,2,x,15.7),1.18,1.24,1.60,depth=.66,mull=(2,3),frame_w=.079,head=.09)
    door(m,c,2,pos(c,2,-6.35,15.7),1.0,.45,2.60)
    for y in (9.83,13.63):
        sash(c,1,pos(c,1,9.5,y),1.18,1.24,1.60,depth=.70,mull=(2,3),head=.08)
    ob=walls(c,[(-10.28,5.08),(8.64,5.28),(9.08,15.43),(-10.46,15.19)],.39,4.35)
    gable_cut(ob,'y',4.73,15.75,10.22,4.0,7.72,-11.01,10.0)
    roof(m,'y',4.49,16.01,10.22,4.0,7.72,-10.91,9.83)
    a,tt,nn=(-10.77,2.54),(1,.0096),(.0096,-1)
    for k in range(7):
        u=3.30*k
        m.oriented(a,tt,nn,u-.24,u+.24,.0,2.95,-.53,.04,'stone')
        m.oriented(a,tt,nn,u-.28,u+.28,2.79,2.95,-.55,.077,'stone')
    for k in range(6):
        u=1.65+3.30*k
        top=3.35
        prof=[(u-1.41,2.95)]+[(u+1.41*math.cos(math.pi*i/24),2.95+.40*math.sin(math.pi*i/24))
                                  for i in range(23,-1,-1)]+[(u+1.41,3.72),(u-1.41,3.72)]
        K.bm_profile_extrude(m.bm('stone'),a,tt,nn,prof,-.53,.04)
        ring_shape(m,a,tt,nn,u,2.95,1.41,.40,.095,.065,'stone',True)
    m.oriented(a,tt,nn,-.26,20.00,3.72,4.04,-2.43,.095,'stone')
    m.box(-10.52,8.74,2.60,4.91,.03,.45,'stone')
    section(m,'y',6.89,9.05,[(1.04,.014),(2.65,.014),(2.65,.45)],'stone')
    m.beam((8.63,1.26,.91),(8.63,2.58,1.34),.026,'metal')
    for k in range(7):
        x=-4.72+2.12*k
        m.beam((x,1.50,1.03),(x,1.50,max(.07,.12+.022*(x+5))),.019,'metal',8)
    m.beam((-4.72,1.50,.99),(8.43,1.50,1.24),.024,'metal')
    m.box(-2.09,.29,14.88,15.80,3.88,7.93,'brick')
    m.box(-2.19,.39,14.77,15.91,7.73,7.93,'stone')

    u=pos(e,0,16.26,-15.65)
    door(m,e,0,u,1.91,1.66,4.6,.53,.23)
    a,tt,nn,_=e.edge(0)
    m.oriented(a,tt,nn,u-1.81,u+1.81,5.15,5.45,-.09,.22,'stone')
    m.oriented(a,tt,nn,u-1.94,u+1.94,5.45,5.62,-.09,.28,'stone')
    arch(m,e,0,u,2.18,6.53,9.56,10.99,3,4)
    for dx in (-1.97,1.97):
        v=u+dx
        sash(e,0,v,6.53,1.04,2.82,depth=.79,mull=(2,4),frame_w=.084,
                  surround={'w':.15,'proj':.14},head=.135)
        m.oriented(a,tt,nn,v-.69,v+.69,9.35,9.60,-.06,.21,'stone')
    m.oriented(a,tt,nn,u-2.67,u+2.67,6.36,6.53,-.08,.24,'stone')
    ring_shape(m,a,tt,nn,u,9.56,2.03,2.80,.223,.21,'stone',True)
    for dx in (-2.18,2.18):
        m.oriented(a,tt,nn,u+dx-.11,u+dx+.11,5.61,9.56,-.01,.215,'stone')
    m.oriented(a,tt,nn,u-.32,u+.32,5.81,6.13,.036,.116,'dark')
    for k in range(5):
        left=u-1.80+.72*k
        right=left+.69
        m.oriented(a,tt,nn,left,left+.033,6.19,6.52,.046,.12,'stone')
        for j in (0,1):
            q=(left,6.21+j*.27)
            r=(right,6.48-j*.27)
            def facepoint(uz):
                x,z=uz
                return (a[0]+tt[0]*x+nn[0]*.14,a[1]+tt[1]*x+nn[1]*.14,z)
            m.beam(facepoint(q),facepoint(r),.021,'stone',6)
    for x in (11.65,20.88):
        v=pos(e,0,x,-15.67)
        oval(m,e,0,v,7.345,.46,.655)
        m.oriented(a,tt,nn,v-.76,v+.76,2.45,4.58,-.046,.055,'warm_stone')
        m.oriented(a,tt,nn,v-.70,v+.70,2.52,4.48,.049,.106,'brick')
        m.oriented(a,tt,nn,v-.88,v+.88,4.56,4.73,-.04,.20,'stone')
        cylinder(m,x,-15.81,[(4.73,.16),(4.81,.16),(4.96,.095),(5.05,.19),(5.22,.215),(5.41,.13),
                             (5.50,.19),(5.60,.105),(5.66,.035)],'stone',20)
    exterior_steps(m,14.70,17.85,-18.31,-15.53,.34,1.66,8)
    for y in (-13.20,-9.84,-6.47,-3.10,.27,3.64):
        for base,height in ((.39,.86),(2.35,2.10),(6.15,2.10)):
            sash(e,3,pos(e,3,9.4,y),base,1.36,height,depth=.88,mull=(3,4 if height>1 else 2),
                      frame_w=.076,head=.10,head_mat='brick')
    for y in (-9.8,-6.55,-2.80,1.13):
        for base,height in ((2.35,2.1),(6.15,2.1)):
            sash(e,1,pos(e,1,23.18,y),base,1.36,height,depth=.88,mull=(3,4),frame_w=.075,head=.085,head_mat='brick')
    for y in (-13.2,8):door(m,e,1,pos(e,1,23.18,y),1.08,1.25,3.57,.26)
    for x in (11.33,14.24,18.39,21.29):
        for base in (2.35,6.15):
            sash(e,2,pos(e,2,x,10.1),base,1.36,2.10,depth=.81,mull=(3,4),head=.085,head_mat='brick')
    e.band(9.46,.30,.16,edges=[1,2,3])
    for l,r in ((0.,u-2.27),(u+2.27,e.edge_len(0))):
        m.oriented(a,tt,nn,l,r,9.46,9.76,-.025,.16,'stone')
    e.band(1.12,.18,.085)
    ei=[(9.71,-15.23),(22.82,-15.11),(22.59,9.67),(10.11,9.54)]
    ob=walls(e,ei,1.56,11.55)
    gable_cut(ob,'x',9.21,23.32,16.26,9.76,13.80,-16.1,10.65)
    roof(m,'x',8.99,23.53,16.26,9.76,13.80,-16.01,10.42)
    m.box(16.00,17.41,8.94,9.98,11.5,15.55,'brick')
    m.box(15.9,17.51,8.84,10.08,15.35,15.55,'stone')
    m.finish()


def collection(name,parent):
    col=bpy.data.collections.new(name)
    parent.children.link(col)
    return col


def wall_x(m,y,a,b,z0,z1,doors=(),material='plaster'):
    start=a
    for c,w in sorted(doors):
        lo,hi=c-w/2,c+w/2
        m.box(start,lo,y-.075,y+.075,z0,z1,material)
        m.box(lo,hi,y-.075,y+.075,z0+2.28,z1,material)
        start=hi
    m.box(start,b,y-.075,y+.075,z0,z1,material)


def wall_y(m,x,a,b,z0,z1,doors=(),material='plaster'):
    start=a
    for c,w in sorted(doors):
        lo,hi=c-w/2,c+w/2
        m.box(x-.075,x+.075,start,lo,z0,z1,material)
        m.box(x-.075,x+.075,lo,hi,z0+2.28,z1,material)
        start=hi
    m.box(x-.075,x+.075,start,b,z0,z1,material)


def frame_panel(m,x0,x1,y,z0,z1,th=.055,mat='moulding'):
    m.box(x0,x0+th,y-.042,y+.015,z0,z1,mat)
    m.box(x1-th,x1,y-.042,y+.015,z0,z1,mat)
    m.box(x0,x1,y-.042,y+.015,z0,z0+th,mat)
    m.box(x0,x1,y-.042,y+.015,z1-th,z1,mat)


def seat(m,x,y,z,left=False):
    m.box(x-.239,x+.239,y-.227,y+.217,z+.412,z+.500,'seat')
    section(m,'y',x-.243,x+.243,[(y-.248,z+.436),(y-.193,z+.449),
                         (y-.208,z+.940),(y-.275,z+.933)],'seat')
    m.box(x-.19,x-.134,y-.129,y-.064,z+.038,z+.425,'base')
    m.box(x+.134,x+.19,y-.129,y-.064,z+.038,z+.425,'base')
    for off in (-.256,.256):
        m.box(x+off-.018,x+off+.018,y-.203,y+.19,z+.64,z+.677,'base')
        m.box(x+off-.022,x+off+.022,y-.121,y-.068,z+.431,z+.645,'base')
    dx=-.14 if left else .14
    m.box(x+dx-.145,x+dx+.145,y+.090,y+.358,z+.694,z+.724,'tablet')


def wheel_space(m,x,y,z):
    for dx in (-.415,.415):
        m.box(x+dx-.028,x+dx+.028,y-.48,y+.48,z+.002,z+.005,'blue')
    for dy in (-.48,.48):
        m.box(x-.44,x+.44,y+dy-.028,y+dy+.028,z+.002,z+.005,'blue')
    cylinder(m,x-.014,y+.17,[(z+.005,.036),(z+.008,.036)],'frame',12)
    m.beam((x-.014,y+.121,z+.011),(x+.027,y-.02,z+.011),.016,'frame',8)
    m.beam((x+.024,y+.038,z+.011),(x+.132,y+.038,z+.011),.016,'frame',8)
    m.beam((x+.022,y-.023,z+.011),(x+.103,y-.023,z+.011),.014,'frame',8)
    m.beam((x+.101,y-.023,z+.011),(x+.158,y-.112,z+.011),.014,'frame',8)
    for k in range(18):
        a0,a1=(.70+(k+j)*4.67/18 for j in (0,1))
        pts=[(x-.029+.1*math.cos(a),y-.062+.1*math.sin(a),z+.013) for a in (a0,a1)]
        m.beam(*pts,.012,'frame',6)


def stair_y(m,x0,x1,a,b,z0,z1,n):
    for j in range(n):
        ya=a+(b-a)*j/n
        yb=a+(b-a)*(j+1)/n
        z=z0+(z1-z0)*(j+1)/n
        m.box(x0,x1,min(ya,yb),max(ya,yb),z0,z,'tile')
    for x in (x0+.035,x1-.035):
        m.beam((x,a,z0+.92),(x,b,z1+.92),.023,'bronze',8)


def chandelier(m,x,y):
    m.beam((x,y,10.28),(x,y,6.57),.022,'bronze',12)
    cylinder(m,x,y,[(6.30,.045),(6.39,.09),(6.51,.118),(6.63,.087),(6.80,.048),(6.90,.025)],'bronze',16)
    for n,r,z,offset in ((8,.55,6.62,0),(4,.33,7.04,math.pi/4)):
        for k in range(n):
            a=k*math.tau/n+offset
            pts=[(x+r*j*math.cos(a),y+r*j*math.sin(a),z+d) for j,d in ((0,-.15),(.45,-.18),(.83,-.11),(1,0))]
            for p,q in zip(pts,pts[1:]):m.beam(p,q,.016,'bronze',8)
            xx,yy,_=pts[-1]
            cylinder(m,xx,yy,[(z,.059),(z+.035,.062),(z+.055,.041)],'bronze',12)
            cylinder(m,xx,yy,[(z+.056,.039),(z+.122,.065),(z+.167,.067),(z+.217,.045),(z+.257,.043)],'bulb',16)


def louver(m,x0,x1,y,z0,z1):
    m.box(x0,x1,y-.024,y+.011,z0,z1,'organ')
    frame_panel(m,x0-.055,x1+.055,y-.013,z0-.044,z1+.056,.063)
    for j in range(1,14):
        x=x0+(x1-x0)*j/14
        m.box(x-.013,x+.013,y-.046,y-.020,z0,z1,'bronze')
    for j in range(1,4):
        z=z0+(z1-z0)*j/4
        m.box(x0,x1,y-.065,y-.025,z-.042,z+.042,'moulding')


def nave_interior(parent):
    floors=collection('UC F1 | 114, chancel, narthex',parent)
    gallery=collection('UC gallery | balcony and stairs',parent)
    ceilings=collection('UC ceiling | sanctuary vault',parent)
    m=Mesh('UC114 | sanctuary, chancel and narthex')
    m.prism(NAVE_INNER,1.22,1.34,'carpet')
    x0,x1=-26.85,-11.23
    for x in (x0,x1):
        def strip(y0,y1,z0,z1,depth,key):
            lo,hi=(x,x+depth) if x==x0 else (x-depth,x)
            m.box(lo,hi,y0,y1,z0,z1,key)
        strip(-16.90,18.52,1.34,1.455,.049,'base')
        strip(-16.90,15.27,8.75,8.98,.186,'moulding')
        strip(-16.90,15.27,8.98,9.20,.31,'moulding')
        for j in range(220):
            y=-16.81+j*.145
            strip(y,y+.071,8.925,8.99,.232,'moulding')
        for y in (-11.76,-7.95,-2.70,2.70,7.87,13.50):
            strip(y-.305,y+.305,1.45,1.63,.22,'moulding')
            strip(y-.26,y+.26,1.63,8.71,.14,'moulding')
            strip(y-.32,y+.32,8.71,8.79,.224,'moulding')
        for y in (-8.0,-2.6,2.6,7.9):
            strip(y-.173,y+.173,2.63,2.98,.183,'dark')
    for y in (5.0,6.70):
        p=curve_head(1.32,7.70,1.92,6.82)
        section(m,'y',-11.38,-11.22,[(y+a,b) for a,b in p],'ceiling')
        ring_shape(m,(-11.237,0),(0,1),(-1,0),y,6.82,.66,.88,.09,.071,'moulding',True)
    section(m,'x',15.14,15.31,[(-25.61,9.17),(-12.59,9.17)]+
            [(-19.10+6.51*math.cos(math.pi*i/32),9.17+2.19*math.sin(math.pi*i/32))
             for i in range(1,32)],'plaster')
    for u in (9.64,11.44):
        m.box(-11.35,-11.13,u-.063,u+.063,1.34,3.73,'moulding')
    m.box(-11.35,-11.13,9.53,11.56,3.68,3.79,'moulding')
    wall_x(m,15.26,-26.84,-23.91,1.34,9.20,[(-25.4,1.22)])
    wall_x(m,15.26,-14.23,-11.23,1.34,9.20,[(-12.7,1.22)])
    for x in (-25.4,-12.7):
        band_portal(m,x,15.20,1.23,1.34,3.62)
        louver(m,x-.57,x+.57,15.157,4.65,8.43)
    for side,ys in ((-26.89,(-10.8,-5.4,0,5.4,10.8)),(-11.19,(-10.8,-5.4,0))):
        inward=1 if side < -20 else -1
        for y in ys:
            for sign in (-1,1):
                py=y+sign*.745
                section(m,'y',min(side-inward*.43,side+inward*.02),max(side-inward*.43,side+inward*.02),
                    [(py-sign*.041,1.91),(py+sign*.044,1.91),(py+sign*.044,6.92),(py-sign*.041,6.92)],'plaster')
            ring_shape(m,(side,0),(0,1),(inward,0),y,6.92,.70,.96,.085,.025,'plaster',True)
    wall_y(m,-23.90,15.24,18.53,1.87,9.03,[(16.99,.94)])
    wall_y(m,-14.24,15.24,18.53,1.87,9.03,[(16.99,.94)])
    for x in (-23.90,-14.24):
        sign=1 if x==-23.90 else -1
        for step in range(3):
            y0=15.90+step*1.33
            for row in range(4):
                z0=4.65+row*.87
                m.box(min(x,x+sign*.075),max(x,x+sign*.075),y0,y0+1.22,z0,z0+.76,'organ')
                for rib in range(1,11):
                    y=y0+.11*rib
                    m.box(min(x,x+sign*.099),max(x,x+sign*.099),y-.015,y+.015,z0+.032,z0+.724,'bronze')
    for k in range(3):
        y=13.60+.48*k
        rr=.60-k*.13
        m.prism([(-23.9+rr,y),(-14.24-rr,y),(-14.24,y+.42),(-14.24,20.86),
                 (-23.90,20.86),(-23.90,y+.42)],1.34,1.52+.18*k,'wood')
    for k,y in enumerate((16.06,16.87,18.47,19.29)):
        m.box(-23.87,-14.27,y,20.86,1.88,1.98+.108*k,'wood')
    m.box(-23.89,-14.24,20.82,20.88,2.21,9.24,'moulding')
    for x in (-23.62,-20.66,-17.49,-14.53):
        m.box(x-.133,x+.133,20.65,20.83,2.24,8.68,'moulding')
        m.box(x-.19,x+.19,20.60,20.84,2.24,2.51,'moulding')
        for k in range(5):
            xx=x-.10+k*.05
            m.box(xx-.013,xx+.013,20.624,20.655,2.51,8.57,'warm_stone')
    for x0,x1 in ((-23.36,-20.9),(-20.41,-17.75),(-17.21,-14.79)):
        frame_panel(m,x0,x1,20.67,3.14,8.40,.106)
        frame_panel(m,x0+.18,x1-.18,20.65,3.35,8.17,.042)
    m.box(-23.92,-14.21,20.54,20.88,8.65,8.91,'moulding')
    m.box(-23.92,-14.21,20.49,20.88,8.91,9.10,'moulding')
    for x in (-22.37,-18.80,-15.23):
        band_portal(m,x,-11.84,1.86,1.34,3.74)
    wall_x(m,-11.77,-26.84,-11.23,1.34,6.10,[(-22.37,1.86),(-18.80,1.86),(-15.23,1.86)])
    wall_y(m,-23.86,-16.93,-11.78,1.34,5.95,[(-13.32,1.18)])
    wall_y(m,-14.29,-16.93,-11.78,1.34,5.95,[(-13.32,1.18)])
    m.box(-23.81,-23.29,-12.145,-11.85,2.45,3.04,'frame')
    m.box(-23.71,-23.42,-12.169,-12.14,2.58,2.94,'exit')
    m.box(-23.74,-22.89,-12.022,-11.85,1.50,2.10,'moulding')
    for k in range(12):
        x=-23.68+k*.062
        m.box(x,x+.015,-12.026,-12.019,1.58,2.02,'base')
    lectern_x=-13.4
    m.box(lectern_x-.47,lectern_x+.47,12.84,13.57,1.34,2.38,'wood')
    m.box(lectern_x-.52,lectern_x+.52,12.77,13.62,2.38,2.46,'tablet')
    m.box(lectern_x-.34,lectern_x+.16,13.00,13.14,2.50,2.77,'base')
    m.box(-23.56,-14.42,14.922,14.985,2.51,7.61,'screen')
    frame_panel(m,-23.58,-14.40,14.925,2.48,7.65,.049,'base')
    m.box(-23.67,-14.31,14.845,15.02,7.65,7.78,'base')
    m.finish(floors)

    chairs=Mesh('UC114 | 273 fixed lecture chairs')
    xs=[x+.73*k for x in (-25.97,-20.87,-15.77) for k in range(5)]
    ys=[10.66-1.07*k for k in range(8)]+[.55-1.11*k for k in range(10)]
    count=0
    for y in ys:
        for i,x in enumerate(xs):
            seat(chairs,x,y,1.34,i in (4,14));count+=1
    for x in xs[:3]:
        seat(chairs,x,11.78,1.34);count+=1
    assert count==273
    chairs.finish(floors)
    m=Mesh('UC114 | 5 marked wheelchair locations')
    for x in (-22.99,-20.45,-18.38,-15.29,-13.21):wheel_space(m,x,11.78,1.34)
    m.finish(floors)
    m=Mesh('South balcony | gallery tiering and panelled parapet')
    for k in range(6):
        y=-11.02-k*.94
        m.box(-26.85,-11.23,y-.95,y,5.95,6.40+k*.21,'carpet')
        if k<5:
            for l,r in ((-25.92,-20.1),(-18.25,-12.08)):
                m.box(l,r,y-.63,y-.34,6.82+k*.21,6.92+k*.21,'wood')
                m.box(l,r,y-.69,y-.60,6.85+k*.21,7.25+k*.21,'wood')
    m.box(-26.85,-11.23,-11.10,-10.98,6.1,7.29,'moulding')
    m.box(-26.87,-11.20,-11.15,-10.92,7.29,7.37,'moulding')
    for j in range(9):
        x=-26.65+j*1.72
        for a,b,y0,y1 in ((x,x+.054,-10.98,-10.944),(x+1.45,x+1.504,-10.98,-10.944)):
            m.box(a,b,y0,y1,6.43,7.11,'warm_stone')
        for z in (6.43,7.07):m.box(x,x+1.50,-10.98,-10.944,z,z+.046,'warm_stone')
    louver(m,-21.50,-16.63,-11.75,9.52,10.85)
    for x in (-26.48,-13.90):
        stair_y(m,x,x+1.00,-16.45,-12.97,1.34,3.92,14)
        stair_y(m,x+1.12,x+2.12,-12.75,-16.46,3.92,6.4,14)
        m.box(x,x+2.12,-13.04,-11.94,3.77,3.92,'tile')
    m.finish(gallery)
    m=Mesh('UC114 | barrel vault, soffits and ceiling acoustics')
    a,b=-25.60,-12.60
    xz=[(a+(b-a)*i/40,9.18+2.17*math.sin(math.pi*i/40)) for i in range(41)]
    section(m,'x',-16.91,15.27,xz+[(x,z+.103) for x,z in reversed(xz)],'ceiling')
    m.box(-26.86,a,-16.91,15.27,9.16,9.28,'ceiling')
    m.box(b,-11.23,-16.91,15.27,9.16,9.28,'ceiling')
    m.box(-23.90,-14.24,15.25,20.87,9.17,9.26,'ceiling')
    for y in [round(-16.9+.305*j,3) for j in range(1,105)]:
        for a,b in zip(xz[::4],xz[4::4]):
            m.beam((a[0],y,a[1]-.007),(b[0],y,b[1]-.007),.003,'moulding',4)
    m.finish(ceilings)
    m=Mesh('UC114 | eight historic brass chandeliers')
    for x in (-23.82,-14.39):
        for y in (-8.15,-2.95,2.50,7.93):chandelier(m,x,y)
    m.finish(floors)
    return count


def table_set(m,x,y,z,width=1.42,length=.72):
    m.box(x-width/2,x+width/2,y-length/2,y+length/2,z+.735,z+.79,'tablet')
    for dx in (-width/2+.11,width/2-.11):
        for dy in (-length/2+.11,length/2-.11):
            m.box(x+dx-.024,x+dx+.024,y+dy-.024,y+dy+.024,z+.018,z+.74,'base')
    for dx in (-.38,.38):
        m.box(x+dx-.19,x+dx+.19,y-.75,y-.39,z+.39,z+.47,'fabric')
        m.box(x+dx-.19,x+dx+.19,y-.785,y-.74,z+.45,z+.84,'fabric')
        m.box(x+dx-.18,x+dx-.132,y-.71,y-.43,z+.02,z+.40,'base')
        m.box(x+dx+.132,x+dx+.18,y-.71,y-.43,z+.02,z+.40,'base')


def sofa(m,x,y,z,width):
    m.box(x-width/2,x+width/2,y-.47,y+.47,z+.13,z+.49,'fabric')
    m.box(x-width/2,x+width/2,y+.265,y+.47,z+.43,z+.97,'fabric')
    for dx in (-width/2,width/2-.17):
        m.box(x+dx,x+dx+.17,y-.49,y+.39,z+.49,z+.71,'fabric')
    for dx in (-width/2+.185,width/2-.185):
        m.box(x+dx-.045,x+dx+.045,y-.36,y+.3,z+.04,z+.14,'wood')


def connector_interior(parent):
    col=collection('UC F1 | loggia, parlor and tower stair',parent)
    ceilings=collection('UC ceiling | connector',parent)
    m=Mesh('Connector | CAD partitions, floor and fireplace lounge')
    m.box(-10.23,8.59,5.14,15.18,.37,.45,'tile')
    wall_x(m,7.65,-5.55,4.18,.45,3.60,[(-.34,1.46)])
    wall_x(m,8.24,4.18,8.95,.45,3.60,[(6.45,1.04)])
    wall_y(m,4.18,7.65,15.18,.45,3.60,[(11.72,1.01)])
    wall_y(m,-5.23,8.23,15.18,.45,3.60,[(9.01,.68),(10.36,.68),(11.70,.68),(13.05,.68)])
    wall_y(m,5.96,8.24,15.18,.45,3.60,[(10.03,.85),(13.20,.95)])
    wall_x(m,11.42,5.96,9.02,.45,3.6,[(7.04,.9)])
    wall_x(m,13.11,-10.25,-5.63,.45,3.60,[(-7.87,1.14)])
    wall_x(m,7.65,-10.25,-5.63,.45,3.60,[(-8.53,1.54)])
    m.box(-1.45,.45,14.44,15.14,.45,2.74,'brick')
    m.box(-1.27,.28,14.08,14.46,.45,.55,'stone')
    m.box(-1.18,.18,14.418,14.452,.57,1.42,'dark')
    m.box(-1.54,.54,14.26,14.48,1.48,1.57,'wood')
    m.box(-1.42,.42,14.36,14.46,1.58,2.71,'moulding')
    m.box(-3.00,2.06,9.69,13.68,.452,.464,'carpet')
    sofa(m,-2.77,12.68,.45,2.36)
    sofa(m,1.62,10.46,.45,2.16)
    table_set(m,-.47,11.61,.45,1.45,.65)
    for x in (-8.8,-7.65):
        stair_y(m,x,x+.83,8.23,11.03,.46,1.66,7)
    m.box(-9.15,-6.64,11.01,11.84,1.51,1.66,'tile')
    stair_y(m,7.66,8.91,6.20,8.55,.45,1.66,7)
    m.finish(col)
    m=Mesh('Connector | acoustic ceiling and lighting')
    m.box(-10.23,8.63,5.14,15.18,3.55,3.63,'ceiling')
    for x in (-8,-4,0,4,8):
        m.box(x-.36,x+.36,6.47,6.62,3.50,3.552,'bulb')
    m.finish(ceilings)


def east_interior(parent):
    f1=collection('UC F1 | East Wing CAD rooms',parent)
    f2=collection('UC F2 | East Wing estimated rooms',parent)
    ceiling=collection('UC ceiling | East Wing',parent)
    m=Mesh('East Wing F1 | former chapel, corridors and office plan')
    m.box(9.82,22.63,-15.25,9.35,1.56,1.66,'tile')
    m.box(9.86,15.42,-8.62,5.39,1.659,1.677,'carpet')
    m.box(9.87,15.42,4.18,5.38,1.677,1.87,'wood')
    m.box(9.87,15.42,4.47,5.38,1.87,2.02,'wood')
    for x,y in ((15.46,-13.47),(15.46,-9.54),(15.46,-7.52),(17.51,-10.13),(17.51,-5.1),
                (17.51,1.46),(17.51,4.35)):
        m.box(x-.09,x+.09,y-.53,y+.53,3.94,4.01,'moulding')
    wall_y(m,15.46,-15.25,5.41,1.66,5.28,[(-13.47,.98),(-9.54,.98),(-7.52,1.03)])
    wall_y(m,17.51,-15.25,6.04,1.66,5.28,[(-13.45,1.01),(-10.13,.98),(-5.10,1.10),(1.46,1.02),(4.35,1.02)])
    for y in (-11.77,-8.63,5.41,6.92):
        wall_x(m,y,9.84,15.46,1.66,5.28,[(12.5,1.03)] if y>=5.4 else [])
    for y in (-11.89,-8.60,-.43,2.8,6.04):
        wall_x(m,y,17.51,22.63,1.66,5.28)
    wall_x(m,-8.63,15.46,17.51,1.66,5.28,[(16.48,1.27)])
    for y in (-7.68,-5.30,-2.93,-.54,1.82,4.14):
        m.box(9.86,15.38,y-.095,y+.095,4.86,5.27,'wood')
    for x in (11.24,13.86):
        for y in (-5.93,-2.41,1.05):
            table_set(m,x,y,1.68,1.50,.88)
    for x in (18.69,20.87):
        for y in (-6.24,-2.73):
            table_set(m,x,y,1.66,1.45,.73)
    m.box(18.05,21.70,2.11,2.69,1.68,2.63,'wood')
    m.box(18.02,21.73,2.08,2.72,2.63,2.70,'stone')
    m.box(19.8,20.32,2.23,2.55,2.699,2.719,'metal')
    for x in (17.66,20.99):
        stair_y(m,x,x+1.20,6.41,8.85,1.66,3.655,11)
    stair_y(m,18.90,20.42,8.87,6.40,3.655,5.65,11)
    m.box(17.66,22.2,8.78,9.34,3.495,3.655,'tile')
    stair_y(m,18.02,19.31,-15.01,-12.16,1.66,3.655,11)
    stair_y(m,19.48,20.78,-12.13,-14.98,3.655,5.65,11)
    m.box(18.01,20.78,-12.23,-11.96,3.495,3.655,'tile')
    m.finish(f1)

    m=Mesh('East Wing F2 | Palladian hall and window-aligned rooms')
    m.box(9.83,22.61,-15.24,-8.63,5.45,5.65,'carpet')
    m.box(9.83,22.61,-8.63,6.04,5.45,5.65,'carpet')
    m.box(9.92,17.58,6.04,9.35,5.45,5.65,'carpet')
    m.box(21.0,22.57,6.04,9.35,5.45,5.65,'carpet')
    wall_x(m,-8.63,9.84,22.61,5.65,9.12,[(16.47,1.25)])
    wall_y(m,15.46,-8.62,5.42,5.65,9.12,[(-6.06,1.01),(.09,1.01)])
    wall_y(m,17.51,-8.62,6.04,5.65,9.12,[(-4.89,1.03),(1.53,1.03)])
    wall_x(m,-1.54,9.84,15.46,5.65,9.12)
    wall_x(m,-.96,17.51,22.59,5.65,9.12)
    for x in (11.42,20.63):
        sofa(m,x,-12.52,5.65,2.27)
        table_set(m,x,-10.61,5.65,1.44,.67)
    for x in (11.91,19.68):
        for y in (-5.91,-3.19,1.55,4.36):table_set(m,x,y,5.65)
    m.finish(f2)
    m=Mesh('East Wing | vaulted Palladian volume and flat room ceilings')
    section(m,'x',-15.24,-8.63,[(9.85,9.15),(16.26,11.42),(22.60,9.15),(22.60,9.26),
                                (16.26,11.52),(9.85,9.26)],'ceiling')
    m.box(9.84,22.62,-8.61,9.32,9.13,9.26,'ceiling')
    m.finish(ceiling)


def finish_preview():
    for col in list(bpy.data.collections):
        if col.name.startswith('Preview_'):
            for ob in list(col.all_objects):
                bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.collections.remove(col)
    scene=bpy.context.scene
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                rv=area.spaces.active.region_3d
                rv.view_location=(0,0,8)
                rv.view_distance=81
    scene['modeled_floors']='Nave F1 and gallery; connector F1; East Wing F1 and estimated F2'
    scene['seating_basis']='Purdue Registrar UC114 seating chart, 2026'
    A.col['baseline_sha256']=BASE_SHA


exterior()
interior=collection('Interior_University_Church',A.col)
stations=nave_interior(interior)
connector_interior(interior)
east_interior(interior)
finish_preview()
A.save()
REPORT.write_text(json.dumps({
    'baseline_sha256':BASE_SHA,'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest(),
    'asset_collection':A.col.name,'gis_fid':797,'uc114_fixed_seats':stations,
    'uc114_wheelchair_locations':5,'modeled_chandeliers':8,'source_precision':'FID vertices rounded to 0.01 metres',
    'current_fit_out_limits':'Private east wing upper floor and secondary furniture are source-constrained estimates'},
    indent=2)+'\n',encoding='utf-8')

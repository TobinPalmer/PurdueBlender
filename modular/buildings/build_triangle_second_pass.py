"""Triangle Fraternity Hall. Blender --background --python FILE -- BASE OUT REPO REPORT."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

BASE, OUT, REPO, REPORT = map(Path,sys.argv[sys.argv.index('--')+1:])
BASE_SHA='04ea9d4626d5edb190b5d0706683f990957f22236151d16ae9a7267772cf90d2'
BID='massing_triangle_fraternity_8477ad9'
if hashlib.sha256(BASE.read_bytes()).hexdigest()!=BASE_SHA or BASE.resolve()==OUT.resolve():
    raise RuntimeError('Build requires the exact first-pass SHA and a separate output file')
spec=importlib.util.spec_from_file_location('sp_kit',REPO/'scripts/second_pass/sp_kit.py')
K=importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
GEO=[(-86.9172366921182, 40.425330489531), (-86.9172556564622, 40.4253307912052), (-86.9172543525403, 40.4253789912224), (-86.9172334846203, 40.4253786868134), (-86.9172319668991, 40.4254408036053), (-86.9172173484664, 40.4254406179105), (-86.9172165778142, 40.4254764662705), (-86.9171632044321, 40.4254758130653), (-86.9171605849645, 40.4255623586843), (-86.9168208115417, 40.4255554190281), (-86.9168246779376, 40.4254440881062), (-86.9170292241299, 40.4254482255509), (-86.9170295749401, 40.4254370814324), (-86.9169982192659, 40.4254365147726), (-86.9170023586748, 40.4253017146659), (-86.9170294759275, 40.4253021927982), (-86.9170301810616, 40.4252784771211), (-86.9171405538163, 40.4252803926577), (-86.917139847116, 40.4253048495321), (-86.9172373617497, 40.4253064718938)]
campus=[Vector(((lon+86.9137)*111412.84*math.cos(math.radians(40.4274)),(lat-40.4274)*111040)) for lon,lat in GEO]
origin=campus[19]
e=(campus[9]-campus[8]).normalized()
n=Vector((-e.y,e.x))
M=Matrix(((e.x,n.x,0,origin.x),(e.y,n.y,0,origin.y),(0,0,1,0),(0,0,0,1)))
P=[((q-origin).dot(e),(q-origin).dot(n)) for q in campus]
SW=[P[j] for j in (19,18,17,16,15,14,13,12)]+[(14.48,14.96),(14.48,16.209),(5.79,16.209),(5.79,14.94),P[4]]
NORTH=[(5.79,16.210),P[10],P[9],P[8]]
HYPHEN=[(14.48,14.96),P[12],P[11],(14.48,16.208)]
GARAGE=[P[5],(5.79,14.938),P[7],P[6]]
assert all(K.ccw(p)==p for p in (SW,NORTH,HYPHEN,GARAGE))

A=K.Asset(str(BASE),BID,prefix='Triangle')
A.path=str(OUT)
root=bpy.data.objects.new('AssetRoot',None)
A.col.objects.link(root); A.root=root
root['survey_basis']='Purdue FID 777, 2018 3DEP; post-2023 exterior photograph and 2026 lounge'


def mat(name,rgb,r=.70,m=0):
    A.mats[name]=K.mat_plain('Triangle | '+name,rgb,r,m)


def materials():
    for key,rgb,r,metal in (
        ('stone',(.43,.39,.33),.79,0),('wall',(.70,.69,.64),.76,0),('black',(.019,.021,.027),.58,.16),
        ('black_panel',(.025,.029,.038),.56,.13),('cream_panel',(.64,.53,.41),.65,0),
        ('trim',(.014,.016,.019),.42,.30),('white',(.84,.84,.80),.48,.09),('cedar',(.166,.068,.027),.62,0),
        ('green',(.030,.063,.037),.53,.28),('roofwhite',(.68,.68,.65),.82,0),('roofdark',(.022,.023,.024),.91,0),
        ('concrete',(.27,.30,.294),.43,0),('ceilblack',(.018,.018,.019),.83,0),('walnut',(.157,.072,.032),.49,0),
        ('oak',(.49,.365,.26),.64,0),('sofa',(.79,.765,.711),.89,0),('greysofa',(.209,.195,.175),.87,0),
        ('metal',(.40,.46,.48),.41,.48),('piano',(.012,.014,.018),.145,.05),('rug',(.20,.227,.225),.88,0),
        ('warmwhite',(.89,.73,.51),.41,0),('gold',(.66,.37,.10),.5,.42),('red',(.52,.028,.017),.49,0),
        ('carpet',(.173,.161,.147),.92,0),('marble',(.026,.026,.032),.30,0),('roller',(.185,.17,.15),.92,0),
        ('books',(.27,.12,.047),.83,0),('slate',(.11,.15,.18),.83,0),
    ):
        mat(key,rgb,r,metal)
    A.mats['brick']=K.mat_brick('Triangle | warm buff brick',(.56,.42,.265),(.45,.416,.355),.14,.213,.0762)
    A.mats['painted_brick']=K.mat_brick('Triangle | charcoal painted brick',(.024,.025,.031),(.034,.034,.037),.12,.213,.0762)
    A.mats['cmu']=K.mat_brick('Triangle | charcoal split-face block',(.028,.030,.034),(.056,.059,.064),.19,.406,.203)
    mat('glass',(.43,.56,.57),.12,.0)
    nt=A.mat('glass').node_tree
    p=nt.nodes.get('Principled BSDF')
    p.inputs['Transmission Weight'].default_value=.67
    transparent=nt.nodes.new('ShaderNodeBsdfTransparent')
    transparent.inputs[0].default_value=(.83,.91,.94,1)
    mix=nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value=.52
    nt.links.new(p.outputs[0],mix.inputs[1]);nt.links.new(transparent.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
    nt=A.mat('warmwhite').node_tree
    p=nt.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(1,.85,.62,1)
    p.inputs['Emission Strength'].default_value=2.25
    for mk,scale,delta,bump in (('roofwhite',12,.15,.009),('roofdark',42,.23,.004),
                                 ('cedar',26,.23,.003),('concrete',8,.26,.004),('oak',50,.13,.002),
                                 ('walnut',27,.19,.003),('marble',7,.62,.004),('sofa',130,.092,.002)):
        nt=A.mat(mk).node_tree
        p=nt.nodes.get('Principled BSDF')
        coord=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
        noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale
        nt.links.new(coord,noise.inputs['Vector'])
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        col=p.inputs['Base Color'].default_value
        for el,factor in zip(ramp.color_ramp.elements,(1-delta,1+delta)):
            el.color=tuple(v*factor for v in col[:3])+(1,)
        nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
        q=nt.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=.32;q.inputs['Distance'].default_value=bump
        nt.links.new(noise.outputs['Fac'],q.inputs['Height']);nt.links.new(q.outputs['Normal'],p.inputs['Normal'])


def subtract(ob,poly,z0,z1,label):
    bm=bmesh.new(); K.bm_prism(bm,K.ccw(poly),z0,z1)
    cutter=A.add_mesh('Temporary '+label,bm,[A.mat('wall')])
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


def opening(wing,index,s,width,z0,z1,depth=.68):
    a,t,n,L=wing.edge(index);w=width/2
    wing.cutters.append((a,t,n,[(s-w,z0),(s+w,z0),(s+w,z1),(s-w,z1)],depth))


def window(m,wing,i,s,w,z0,z1,bar,frame='trim',pair=True,shade=False):
    opening(wing,i,s,w,z0,z1)
    a,t,n,L=wing.edge(i)
    x0,x1=s-w/2,s+w/2
    def bx(b,c,p,q,mat=frame,back=-.144,front=-.089):
        m.oriented(a,t,n,b,c,p,q,back,front,mat)
    bx(x0+.031,x1-.031,z0+.028,z1-.028,'glass',-.131,-.120)
    for b,c in ((x0,x0+.050),(x1-.050,x1)):
        bx(b,c,z0,z1)
    for z in (z0+.026,bar,z1-.026):
        bx(x0+.051,x1-.051,z-.026,z+.026)
    if pair:
        bx(s-.025,s+.025,z0+.053,z1-.053)
    if shade:
        bx(x0+.06,x1-.06,z0+.123,bar-.045,'roller',-.48,-.459)


def wall(m,axis,c,lo,hi,z0,z1,doors=(),mat='wall',wide=.15):
    def bx(a,b,p,q,key,t=wide,d=0):
        if axis=='x':m.box(a,b,c-t/2+d,c+t/2+d,p,q,key)
        else:m.box(c-t/2+d,c+t/2+d,a,b,p,q,key)
    prev=lo
    spans=[]
    for u,w,leaf in sorted(doors):
        a,b=max(lo,u-w/2),min(hi,u+w/2)
        spans.append((prev,a));prev=b
        z=min(z0+2.13,z1-.04)
        bx(a,b,z,z1,mat)
        for x,y in ((a,a+.045),(b-.045,b)):
            bx(x,y,z0,z,'trim',wide+.038)
        bx(a+.045,b-.045,z-.042,z,'trim',wide+.038)
        if leaf:
            bx(a+.053,b-.053,z0+.018,z-.052,leaf,.049)
            bx(b-.21,b-.11,z0+.99,z0+1.024,'metal',.065)
    spans.append((prev,hi))
    for a,b in spans:
        bx(a,b,z0,z1,mat)
        for d in (-wide/2-.005,wide/2+.005):
            bx(a,b,z0+.005,z0+.099,'white',.012,d)


def light(col,name,x,y,z,power,size=.8,color=(1,.90,.74)):
    b=bpy.data.lights.new(name,'AREA');b.energy,b.size,b.color=power,size,color
    ob=bpy.data.objects.new(name,b);ob.location=(x,y,z);ob.parent=A.root
    col.objects.link(ob)


def label(col,value,x,y,z,size,angle=0,mat='trim'):
    d=bpy.data.curves.new(value,'FONT');d.body=value;d.size=size;d.align_x='CENTER';d.extrude=.020
    d.materials.append(A.mat(mat))
    ob=bpy.data.objects.new(value,d);ob.location=(x,y,z);ob.rotation_euler=(math.pi/2,0,angle)
    ob.parent=A.root;col.objects.link(ob)


def put_delta(mesh,x,y,z,w,h,mat,plane='x'):
    def p(s,d):
        return (x,y+s,z+d) if plane=='x' else (x+s,y,z+d)
    for a,b in ((p(-w/2,0),p(w/2,0)),(p(-w/2,0),p(0,h)),(p(w/2,0),p(0,h)),
                (p(-.40*w,.56*h),p(.40*w,.56*h)),(p(0,.12*h),p(0,.56*h))):
        mesh.beam(a,b,.028*w,mat,4)


def through(w,edge,s,z,width=1.25,height=2.20):
    opening(w,edge,s,width,z,z+height,.77)


def shell(w):
    ob=w.build('EXACT')
    subtract(ob,K.offset_poly(K.ccw(w.P),-.33),-.04,w.z1+.12,'Interior masonry cavity')
    if w.name=='EntryHyphen':
        subtract(ob,[(-70,-70),(70,-70),(70,70),(-70,70)],-1.0,0.0,'Close masonry at grade')
    return ob


def roof(m,poly,z_low,z_high,rim,soffit,overhang,topkey,direction='y'):
    eave=K.offset_poly(K.ccw(poly),overhang)
    c=K.offset_poly(eave,-.082)
    bm=m.bm('black')
    for j in range(len(eave)):
        k=(j+1)%len(eave)
        m.prism([eave[j],eave[k],c[k],c[j]],soffit,rim,'black')
    head=K.offset_poly(eave,-.10)
    lo=min(p[1] if direction=='y' else p[0] for p in head)
    hi=max(p[1] if direction=='y' else p[0] for p in head)
    def deck(x,y):
        return z_low+(z_high-z_low)*(hi-(y if direction=='y' else x))/(hi-lo)
    slope_plate(m,head,deck,.19,topkey)
    m.prism(head,soffit,soffit+.032,'black')
    return rim


def slope_plate(m,poly,z_function,thickness,matkey):
    bm=m.bm(matkey)
    a=[bm.verts.new((x,y,max(0,z_function(x,y)-thickness))) for x,y in poly]
    b=[bm.verts.new((x,y,z_function(x,y))) for x,y in poly]
    bm.faces.new(a[::-1]);bm.faces.new(b)
    for j in range(len(poly)):
        k=(j+1)%len(poly);bm.faces.new((a[j],a[k],b[k],b[j]))


def exterior():
    m=Mesh('Measured exterior trim and glazing')
    sw=K.Wing(A,'SouthWest',SW,0,8.43,'brick')
    nw=K.Wing(A,'North',NORTH,0,10.08,'brick')
    hy=K.Wing(A,'EntryHyphen',HYPHEN,0,7.78,'brick')
    ga=K.Wing(A,'WorkshopGarage',GARAGE,0,3.73,'brick')
    # Eight surveyed storefront bays and nine projecting charcoal brick pilasters.
    a,t,no,L=sw.edge(5)
    for s in (2.27,3.93,5.60,7.26,8.92,10.58,12.25,13.91):
        window(m,sw,5,s,1.12,1.45,4.65,3.77,shade=True)
        window(m,sw,5,s,1.12,6.41,8.33,7.71)
        m.oriented(a,t,no,s-.56,s+.56,4.65,6.41,-.021,.005,'cream_panel')
        m.oriented(a,t,no,s-.585,s+.585,1.376,1.447,-.026,.048,'stone')
    for i in range(9):
        s=1.19+i*1.663
        m.oriented(a,t,no,s,min(s+.54,L-.016),.02,8.41,-.025,.14,'painted_brick')
        if i in (1,3,5,7):
            x,y=a+t*(s+.27)+no*.185
            m.beam((x,y,4.65),(x,y,4.94),.058,'black')
    m.oriented(a,t,no,.014,L-.018,0,1.04,-.011,.075,'cmu')
    m.oriented(a,t,no,.014,L-.018,1.04,1.2,-.010,.105,'stone')
    # Verified west facade light vs dark frames and the restricted upper schedule.
    li=12
    l=sw.edge(li)[3]
    for k in (1.21,2.87,4.53):
        window(m,sw,li,k,1.08,1.45,4.65,3.77,'white')
    for k in (1.55,4.89,8.10,12.90):
        window(m,sw,li,k,1.12,6.41,8.33,7.71,'white')
    for k in (l-.70,l-1.83):
        window(m,sw,li,k,.52,2.05,4.45,3.70,'trim',False)
    for k in (2.06,3.72,5.38):
        a,t,no,_=sw.edge(li)
        m.oriented(a,t,no,k-.26,k+.26,0,8.36,-.02,.14,'brick')
    # Main bar south channels and the approximate six-channel north repeat.
    for idx,centres,rev in ((0,[17.225-5.79+s for s in (2.12,6.29,10.46,14.63)],False),
                            (2,[3.99,8.16,12.33,16.50,20.67,24.84],True)):
        a,t,no,L=nw.edge(idx)
        for j,s0 in enumerate(centres):
            s=L-s0 if rev else s0
            low=1.45 if idx==0 and j==3 else 2.26
            for zb,zt,bar in ((low,3.83,2.75),(4.89,6.64,5.39),(7.95,9.99,8.40)):
                window(m,nw,idx,s,1.36,zb,zt,bar,pair=False)
            for z0,z1 in ((3.83,4.89),(6.64,7.95)):
                m.oriented(a,t,no,s-.68,s+.68,z0,z1,-.044,.010,'black_panel')
            for u in (s-.667,s+.667):
                m.oriented(a,t,no,u-.024,u+.024,low,9.999,-.030,.018,'trim')
        if idx==0:
            m.oriented(a,t,no,11.7,L-.05,0,1.04,-.014,.045,'cmu')
    # Glass door with visible cedar siding and a second floor window at the split-level lobby.
    window(m,hy,1,.605,1.02,1.2,3.39,3.05,pair=False)
    window(m,hy,1,.620,1.02,5.15,6.75,6.28,pair=False)
    a,t,no,L=hy.edge(1)
    for z0,z1 in ((0,1.2),(3.39,5.15),(6.75,7.79)):
        for i in range(13):
            u=.018+i*L/13
            m.oriented(a,t,no,u,min(u+L/13-.004,L),z0,z1,-.004,.023,'cedar')
    put_delta(m,17.27,15.58,2.00,.67,.57,'maple' if 'maple' in A.mats else 'cedar','x')
    # Access in the internal shared walls on both discretely documented floor datums.
    for z in (1.20,4.25):
        through(nw,0,9.51,z,1.59)
        through(hy,2,1.52,z,1.59)
    for z in (1.20,5.35):
        through(sw,7,1.32,z,1.67)
    through(hy,0,1.43,1.20,1.67)
    through(hy,0,1.43,4.25,1.67,3.25)
    # White overhead workshop panel and short service pad.
    a,t,no,L=ga.edge(3)
    opening(ga,3,1.92,2.46,.05,2.18)
    for k in range(4):
        za=.05+k*.531
        m.oriented(a,t,no,.693,3.147,za+.008,za+.526,-.155,-.080,'white')
    for z in (.59,1.13,1.65,2.17):
        m.oriented(a,t,no,.71,3.13,z-.012,z+.012,-.078,-.075,'black')
    m.prism([P[0],P[1],P[2],P[3]],.0,.08,'concrete')
    # Actual brick shells were apertured before subtraction of their inner cavity.
    for w in (sw,nw,hy,ga):
        shell(w)
    roof(m,NORTH,10.50,10.60,10.79,9.99,.55,'roofwhite')
    roof(m,SW,8.58,8.76,8.93,8.33,.55,'roofdark','x')
    roof(m,HYPHEN,7.806,7.828,7.94,7.65,.11,'roofdark')
    # Lower the membrane behind the fascia on both roof tiers.
    # Recessed plate and sloped upper surface are separate from the eave edge.
    garage_eave=K.offset_poly(GARAGE,.37)
    shed=lambda x,y: 4.11-(y-14.94)*.138
    slope_plate(m,garage_eave,shed,.113,'green')
    for i in range(12):
        x=.85+i*.448
        m.beam((x,14.59,shed(x,14.59)+.015),(x,19.28,shed(x,19.28)+.015),.015,'green',4)
    for i in range(4):
        x,y=garage_eave[i]
        u,v=garage_eave[(i+1)%4]
        m.beam((x,y,shed(x,y)-.13),(u,v,shed(u,v)-.13),.049,'white',4)
    # Roof plant positions registered to the local frame from the aerial.
    m.box(7.95,9.14,3.10,10.12,8.86,10.45,'metal')
    for x,y,w,h in ((10.25,6.25,1.04,.94),(12.13,7.12,.98,.83),(9.66,12.88,.88,.71),(11.13,12.95,.88,.71)):
        m.box(x-w/2,x+w/2,y-w/2,y+w/2,8.87,8.87+h,'metal')
    for x,y in ((18.86,23.54),(9.08,22.54),(11.38,18.58)):
        m.box(x-.53,x+.53,y-.53,y+.53,10.82,11.40,'metal')
        m.box(x-.58,x+.58,y-.57,y+.57,11.35,11.45,'stone')
    # Triangle chapter insignia and diagonal south wing lettering.
    put_delta(m,34.68,19.48,6.47,2.07,1.84,'white','x')
    for ch,s in zip('TRIANGLE',range(8)):
        label(A.col,ch,9.48+.75*s,-2.732-.006*s,5.82-.37*s,.48,0,'black')
    m.finish()


def stairs(m,axis,x0,x1,a,b,z0,z1,num,back=False,rail=True,material='stone'):
    d=(x1-x0)/num
    rise=(z1-z0)/num
    lines=([],[])
    for j in range(num):
        k=num-j-1 if back else j
        q=x0+k*d
        top=z0+(j+1)*rise
        if axis=='x':
            m.box(q,q+d,a,b,max(0,top-.19),top,material)
        else:
            m.box(a,b,q,q+d,max(0,top-.19),top,material)
        if rail:
            for line,off in zip(lines,(a+.06,b-.06)):
                p=(q+d/2,off,top+.96) if axis=='x' else (off,q+d/2,top+.96)
                if j%3==0 or j==num-1:
                    m.beam((p[0],p[1],top),p,.022,'black')
                line.append(p)
    if rail:
        for line in lines:
            m.beam(line[0],line[-1],.043,'black')


def terrace():
    m=Mesh('Terrace, concrete stair and cedar entry canopy')
    m.box(19.955,28.00,7.75,14.91,.0,1.04,'cmu')
    m.box(19.94,28.06,7.708,14.95,1.04,1.20,'stone')
    m.box(17.271,20.011,14.99,16.178,0,1.035,'cmu')
    m.box(17.265,20.03,14.95,16.182,1.035,1.20,'stone')
    for a,b,y in ((19.96,28.0,7.77),(23.40,27.99,14.89)):
        m.beam((a,y,2.249),(b,y,2.249),.044,'black',4)
        count=math.ceil((b-a)/.117)
        for k in range(count+1):
            x=a+(b-a)*k/count
            m.beam((x,y,1.20),(x,y,2.25),.015,'black',4)
    for a,b in ((7.78,10.99),(13.05,14.89)):
        m.beam((27.972,a,2.247),(27.972,b,2.247),.042,'black',4)
        count=math.ceil((b-a)/.115)
        for k in range(count+1):
            y=a+(b-a)*k/count
            m.beam((27.972,y,1.20),(27.972,y,2.25),.016,'black',4)
    stairs(m,'x',28.03,30.13,10.99,13.05,.155,1.20,6,True)
    for v in (10.57,13.05):
        m.box(27.83,28.65,v,v+.41,0,1.82,'cmu')
        m.box(27.797,28.681,v-.026,v+.436,1.82,1.935,'stone')
    ramp=[(27.70,14.72),(34.58,14.72),(34.58,16.174),(27.70,16.174)]
    slope=lambda x,y:1.2-(x-27.70)*.1452
    slope_plate(m,ramp,slope,.24,'stone')
    cheek=[(27.70,14.63),(34.58,14.63),(34.58,14.77),(27.70,14.77)]
    slope_plate(m,cheek,slope,1.20,'cmu')
    m.beam((27.72,14.69,2.14),(34.55,14.69,1.15),.041,'black')
    for t in (0,.25,.5,.75,1):
        x=27.71+6.84*t
        m.beam((x,14.69,slope(x,14.69)),(x,14.69,slope(x,14.69)+.94),.024,'black')
    # East-facing open king-post gable. The clad entrance sits in the re-entrant notch.
    for y in (13.72,16.05):
        m.box(20.10,20.29,y-.09,y+.09,1.2,3.85,'black')
    for x in (17.172,20.36):
        for y in (13.53,16.24):
            m.beam((x,y,3.85),(x,14.89,5.25),.121,'black',4)
    for x in (17.22,20.30):
        m.beam((x,13.55,3.83),(x,16.21,3.83),.085,'black',4)
        m.beam((x,14.89,3.84),(x,14.89,5.25),.081,'black',4)
        m.beam((x,14.29,4.18),(x,15.49,4.18),.065,'black',4)
    left=[(17.144,13.53),(20.46,13.53),(20.46,14.89),(17.144,14.89)]
    right=[(17.144,14.89),(20.46,14.89),(20.46,16.25),(17.144,16.25)]
    slope=lambda x,y:5.27-1.02*abs(y-14.89)
    for p in (left,right):
        slope_plate(m,p,slope,.10,'black')
    for i in range(7):
        x=17.20+.495*i
        for y in (13.54,16.24):
            m.beam((x,y,slope(x,y)+.012),(x,14.89,5.279),.017,'black',4)
    m.beam((19.46,14.9,5.05),(19.46,14.9,4.01),.019,'black')
    m.beam((19.46,14.9,4.03),(19.46,14.9,3.83),.10,'warmwhite')
    m.finish()


def ellipse(m,x,y,rx,ry,z0,z1,key,count=36):
    m.prism([(x+rx*math.cos(k*math.tau/count),y+ry*math.sin(k*math.tau/count)) for k in range(count)],z0,z1,key)


def panel(m,x0,x1,y,z0,z1):
    m.box(x0,x1,y-.027,y+.013,z0,z1,'walnut')
    m.box(x0+.047,x1-.047,y-.036,y-.025,z0+.049,z1-.044,'oak')


def sofa(m,x,y,flip=1):
    p=[(x-1.75,y-.38),(x-1.83,y-.02),(x-1.73,y+.40),(x-1.30,y+.61),(x-.55,y+.44),
       (x+.57,y+.42),(x+1.24,y+.59),(x+1.69,y+.39),(x+1.79,y-.04),(x+1.66,y-.36),
       (x+1.30,y-.52),(x-1.32,y-.52)]
    if flip<0:p=[(u,2*y-v) for u,v in p]
    m.prism(p,1.25,1.58,'sofa')
    back=[(-1.64,.11),(-1.46,.31),(-.69,.32),(0,.29),(.68,.32),(1.43,.30),(1.64,.10),
          (1.56,-.02),(1.34,.12),(.68,.14),(0,.13),(-.70,.14),(-1.34,.12),(-1.56,-.02)]
    m.prism([(x+u,y+v*flip) for u,v in back],1.535,2.04,'sofa')
    for u in (x-.53,x+.38):
        ellipse(m,u,y+flip*.063,.247,.11,1.595,1.879,'gold',12)
    for u in (x-1.40,x+1.40):
        ellipse(m,u,y+flip*.05,.39,.47,1.539,1.937,'sofa',28)


def table(m,x,y,z=1.20):
    ellipse(m,x,y,.66,.66,z+.73,z+.778,'walnut')
    m.beam((x,y,z+.036),(x,y,z+.737),.052,'black')
    for a in (0,math.tau/3,2*math.tau/3):
        m.beam((x,y,z+.18),(x+.39*math.cos(a),y+.39*math.sin(a),z+.022),.029,'black')


def seat(m,x,y,z=1.20):
    m.box(x-.198,x+.198,y-.185,y+.181,z+.422,z+.481,'walnut')
    m.box(x-.194,x+.194,y+.135,y+.185,z+.485,z+.91,'walnut')
    for a in (x-.163,x+.163):
        for b in (y-.152,y+.147):
            m.beam((a,b,z+.01),(a,b,z+.425),.017,'black',6)


def lounge(c):
    m=Mesh('2026 main lounge, fireplace, bookcase and Delta foyer')
    plan=[(.39,.34),(19.59,.34),(19.54,14.61),(14.55,14.61),(14.55,9.28),(.42,9.28)]
    m.prism(plan,1.201,1.218,'concrete')
    m.box(.412,4.42,.38,9.24,1.218,1.232,'oak')
    # Interleaved plank modules reproduce the visible herringbone border without external textures.
    for j in range(21):
        for i in range(5):
            x=.52+i*.74+(j%2)*.039
            y=.50+j*.407
            if y<8.91:
                p=[(x,y),(x+.32,y+.29),(x+.27,y+.358),(x-.05,y+.068)]
                m.prism(p,1.232,1.234,'oak' if (j+i)%3 else 'walnut')
    wall(m,'x',.34,.39,19.55,1.22,4.76,[(16.10,.97,'black')])
    wall(m,'x',9.28,.41,14.53,1.22,4.76,[(11.78,1.06,'walnut')])
    wall(m,'v',14.54,9.28,14.91,1.22,4.76)
    wall(m,'x',14.72,14.62,19.53,1.22,4.73,[(16.98,3.28,None)])
    m.prism(plan,4.74,4.82,'wall')
    m.box(3.98,18.39,.97,8.78,4.63,4.741,'ceilblack')
    m.box(14.92,18.46,8.78,13.35,4.63,4.741,'ceilblack')
    for x in (5.8,9.85,13.70,17.06):
        m.box(x-.045,x+.045,2.23,5.61,4.136,4.197,'walnut')
        m.box(x-.027,x+.027,2.38,5.47,4.117,4.138,'warmwhite')
        for y in (2.52,5.25):
            m.beam((x,y,4.197),(x,y,4.63),.006,'black')
        light(c,'Main lounge linear light',x,3.94,4.102,136,1.23)
    for x,y in ((3.26,1.82),(17.98,4.00),(18.07,8.11),(17.97,11.61)):
        m.beam((x,y,4.65),(x,y,4.0),.018,'metal')
        for j in range(8):
            a=j*math.tau/8
            m.beam((x,y,4.0),(x+.42*math.cos(a),y+.42*math.sin(a),4.0+(.072 if j%2 else -.067)),.022,'warmwhite')
        light(c,'Sputnik chandelier',x,y,3.91,113,.79)
    # West fireplace, mantle, separate birch niche and five shelves.
    m.box(.327,.537,4.67,7.22,1.23,4.58,'marble')
    m.box(.34,.85,4.63,7.27,1.231,1.58,'walnut')
    m.box(.537,.613,5.01,6.87,1.60,2.46,'trim')
    m.box(.612,.628,5.09,6.79,1.65,2.39,'glass')
    for y in (5.12,5.66,6.24,6.78):
        m.box(.626,.649,y-.011,y+.011,1.65,2.395,'trim')
    m.box(.537,.85,4.69,7.23,2.57,2.68,'walnut')
    m.box(.535,.578,5.27,6.61,2.86,3.93,'walnut')
    m.box(.574,.592,5.32,6.56,2.92,3.85,'oak')
    for v in range(5):
        for u in range(9):
            m.box(.591,.599,5.39+u*.122,5.46+u*.122,3.04+v*.146,3.128+v*.146,'books' if (u+v)%3 else 'cream_panel')
    m.box(.34,.60,2.68,4.46,1.24,4.57,'walnut')
    m.box(.34,.59,4.45,4.67,1.24,4.57,'walnut')
    for z in (1.35,1.89,2.49,3.09,3.69):
        m.box(.57,.81,2.72,4.44,z,z+.047,'walnut')
        for j in range(8):
            y=2.78+.192*j
            m.box(.59,.735,y,y+.111,z+.047,z+.15+.07*(j%3),('books','oak','slate')[j%3])
    for j in range(30):
        z=1.42+.101*j
        for t in range(2):
            y=4.50+.075*t
            m.beam((.548,y,z),(.672,y,z),.039,'oak',9)
    m.box(.36,1.02,7.31,9.16,1.235,1.61,'walnut')
    # Rounded white 2026 sofas on a geometric neutral rug; piano and study furniture.
    m.box(7.15,13.84,3.13,7.25,1.218,1.224,'rug')
    for i in range(8):
        a=i*math.tau/8
        m.prism([(10.42,5.16),(10.42+3.19*math.cos(a),5.16+1.96*math.sin(a)),
                 (10.42+2.66*math.cos(a+.19),5.16+1.63*math.sin(a+.19))],1.224,1.227,'sofa')
    sofa(m,10.52,4.02,-1);sofa(m,10.52,6.56,1)
    for x,y in ((7.78,4.78),(13.1,4.77),(12.3,6.40)):
        ellipse(m,x,y,.57,.55,1.235,1.685,'sofa')
    bx,by=12.90,1.88
    poly=[(bx-1.17,by-.54),(bx+1.11,by-.54),(bx+1.11,by+.12),(bx+.80,by+.72),(bx+.34,by+1.06),
          (bx-.33,by+1.13),(bx-.87,by+.84),(bx-1.17,by+.30)]
    m.prism(poly,2.017,2.31,'piano');m.prism(poly,2.311,2.352,'piano')
    m.box(bx-.96,bx+.96,by-.432,by-.14,2.04,2.093,'white')
    for i in range(29):
        x=bx-.94+i*.065
        if i%7 not in (2,6):
            m.box(x+.006,x+.041,by-.286,by-.145,2.090,2.127,'piano')
    for x,y in ((bx-.99,by-.38),(bx+.91,by-.38),(bx-.22,by+.84)):
        m.beam((x,y,1.24),(x,y,2.029),.066,'piano')
    m.box(bx-.47,bx+.47,by-.99,by-.67,1.57,1.67,'piano')
    for x in (bx-.395,bx+.395):
        m.beam((x,by-.83,1.22),(x,by-.83,1.58),.044,'piano')
    for x,y in ((17.44,3.02),(17.33,7.15),(17.29,11.78),(4.81,2.05)):
        table(m,x,y)
        for v in (y-.94,y+.94):seat(m,x,v)
    for a,b in ((5.25,6.44),(7.13,8.34),(9.,10.1)):
        panel(m,a,b,.452,2.72,3.81)
    # Foyer wall behind the principal portal, and a timber frieze holding the backlit delta.
    wall(m,'x',16.845,14.61,19.55,1.20,4.24,[(17.16,1.35,None)],'ceilblack')
    m.box(14.58,17.16,15.06,16.73,3.92,4.094,'walnut')
    m.box(15.22,16.62,16.335,16.777,1.24,1.61,'black')
    put_delta(m,15.91,16.741,2.35,1.12,.97,'gold',plane='y')
    light(c,'Warm Delta sign wash',15.92,16.21,3.83,72,.55,(1,.70,.43))
    label(c,'EXIT',16.09,.449,3.49,.13,math.pi,'red')
    m.finish(c)


def interior():
    interior_c=bpy.data.collections.new('Interior_Triangle');A.col.children.link(interior_c)
    floorcols=[]
    for name in ('F1 lounge and common spaces','F2 split-level floor','F3 north wing','Garage workshop'):
        c=bpy.data.collections.new(name);interior_c.children.link(c);floorcols.append(c)
    stair_hole=(9.08,17.24,-2.44,-.16)
    north_hole=(6.34,9.71,18.3,22.9)
    for i,z in enumerate((1.20,4.25,7.15)):
        m=Mesh(f'North wing F{i+1} floor slabs and corridors')
        m.plate(K.offset_poly(NORTH,-.29),[north_hole] if i else [],z-.28,z,'concrete')
        top=(3.82,6.72,9.995)[i]
        m.plate(K.offset_poly(NORTH,-.31),[north_hole] if i<2 else [],top,top+.06,'white')
        # Program-constrained layout. Upper rooms follow the outside fenestration module.
        for j,y in enumerate((21.46,23.09)):
            positions=(9.5,12.6,16.9,21.07,25.24,29.41,32.25)
            wall(m,'x',y,6.15,34.18,z,top,[(x,1.00,None if j==1 and j==i else 'walnut') for x in positions])
        for x in (10.27,14.91,18.98,23.22,27.39,31.57):
            wall(m,'v',x,16.55,21.38,z,top)
        for x in (11.91,16.06,20.23,24.42,28.59,32.72):
            wall(m,'v',x,23.17,28.25,z,top)
        for x in (8.3,12.7,17.2,21.3,25.7,29.8,33.1):
            m.box(x-.30,x+.30,22.02,22.54,top-.024,top-.006,'warmwhite')
            light(floorcols[i],'North corridor ceiling pool',x,22.28,top-.08,42,.8)
        if i:
            for x in (12.45,16.35,21.1,25.2,29.4,32.10):
                for y in (18.1,25.4):
                    m.box(x-.48,x+.48,y-.91,y+.96,z+.013,z+.376,'walnut')
                    m.box(x-.47,x+.47,y-.87,y+.87,z+.368,z+.56,'sofa')
                    m.box(x-.41,x+.41,y-.76,y-.43,z+.56,z+.657,'white')
                    table(m,x+1.04,y-.35,z);seat(m,x+1.04,y+.48,z)
                    light(floorcols[i],'Residential ceiling pool',x,y,top-.08,36,.8)
        m.finish(floorcols[i])
    # Connected south wing: documented taller first floor and raised second floor.
    for i,z in enumerate((1.20,5.35)):
        m=Mesh(f'South West wing F{i+1} slab and interior arrangements')
        m.plate(K.offset_poly(SW,-.30),[stair_hole] if i else [],z-.29,z,'concrete')
        m.plate(K.offset_poly(HYPHEN,-.12),[],z-.24,z,'concrete')
        if i:
            for x in (11.7,13.42):
                wall(m,'v',x,.42,14.56,z,8.37,[(v,1.01,'walnut') for v in (2.8,6.3,9.5,12.6)])
            for y in (3.10,6.43,9.75,13.08):
                wall(m,'x',y,13.50,19.53,z,8.37)
            for y in (3.21,6.44,9.76,13.00):
                wall(m,'x',y,.40,11.61,z,8.37)
            for y in (1.91,5.0,8.15,11.40,13.50):
                for x in (7.2,17.46):
                    table(m,x,y,z);seat(m,x,y+.88,z)
                    light(floorcols[i],'South West upper room lighting',x,y,8.24,62,.90)
        else:
            for x in (2.2,5.2,8.4,11.7):
                for y in (10.83,13.15):
                    table(m,x,y);seat(m,x,y-.86);seat(m,x,y+.86)
                    light(floorcols[i],'Dining room warm light',x,y,4.64,74,.92)
            m.box(.40,14.55,9.34,14.75,4.73,4.795,'wall')
            wall(m,'v',11.98,9.32,15.16,1.2,4.73,[(11.26,1.2,'walnut')])
            for y in (10.3,11.5,13.9):
                m.box(13.72,14.39,y-.45,y+.42,1.2,2.12,'metal')
                m.box(13.67,14.43,y-.48,y+.46,2.121,2.178,'metal')
        m.finish(floorcols[i])
    circulation=Mesh('Residential stairs and north to south split level transition')
    stairs(circulation,'x',9.35,16.85,-2.32,-1.41,1.2,3.275,12)
    circulation.box(16.85,17.30,-2.32,-.25,3.085,3.275,'stone')
    stairs(circulation,'x',9.35,16.85,-1.32,-.40,3.275,5.35,12,True)
    circulation.box(8.39,9.35,-1.37,-.37,5.15,5.35,'stone')
    for low,high in ((1.20,4.25),(4.25,7.15)):
        mid=(low+high)/2
        stairs(circulation,'v',18.52,21.97,6.48,7.91,low,mid,9)
        circulation.box(6.48,9.58,21.97,22.76,mid-.22,mid,'stone')
        stairs(circulation,'v',18.52,21.97,8.06,9.50,mid,high,9,True)
    stairs(circulation,'v',14.58,16.46,15.14,16.40,4.25,5.35,6,True)
    circulation.finish(floorcols[1])
    lounge(floorcols[0])
    garage=Mesh('Workshop floor and generic workbench')
    garage.plate(K.offset_poly(GARAGE,-.29),[],0,.055,'concrete')
    garage.box(2.15,4.76,18.08,18.49,.86,.92,'walnut')
    for x in (2.30,4.60):
        garage.box(x-.043,x+.043,18.17,18.40,.06,.86,'metal')
    light(floorcols[3],'Garage strip',3.86,16.78,3.14,122,1.05)
    garage.finish(floorcols[3])


def main():
    materials()
    exterior()
    terrace()
    interior()
    bpy.context.view_layer.update()
    for ob in list(A.col.all_objects):
        if ob==root:continue
        ob.parent=root
        if ob.type=='MESH':
            ob.data.transform(M)
        else:
            ob.matrix_world=M@ob.matrix_world
    bpy.context.view_layer.update()
    points=[ob.matrix_world@Vector(p) for ob in A.col.all_objects if ob.type=='MESH' for p in ob.bound_box]
    report={'baseline':BASE_SHA,'bounds_min':[min(p[j] for p in points) for j in range(3)],
            'bounds_max':[max(p[j] for p in points) for j in range(3)],
            'building_frame':{'origin':list(origin),'east':list(e),'north':list(n)},
            'surveyed_wings':{'north_roof':[10.5,10.6,10.8],'south_roof':[8.58,8.76,8.95]},
            'levels':{'south':[1.2,5.35],'north':[1.2,4.25,7.15],'garage':.05},
            'e13_bays':8,'e10_channels':4,'e08_channels_estimated':6,
            'lower_basement_included':False,'objects':len(A.col.all_objects)}
    bpy.context.preferences.filepaths.save_version=0
    A.save()
    report['sha256']=hashlib.sha256(OUT.read_bytes()).hexdigest()
    REPORT.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('TRIANGLE_BUILD',report['sha256'],report['objects'])


main()

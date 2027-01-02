# McCutcheon basement traced from research/second_pass/buildings/mccutcheon_hall/references/mcut-b.pdf.
# Depth (3 m) is estimated. Run once on a model without MCUT_Basement_* objects.
import bpy,bmesh,math
from mathutils import Vector
import os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','mccutcheon_hall.blend')
bpy.ops.wm.open_mainfile(filepath=P)
root=bpy.data.objects['AssetRoot_mccutcheon_hall'];coll=bpy.data.collections['Asset_mccutcheon_hall']
Z=-2.85;TOP=-0.12
def xy(u,v): return (-5.94+(504-v)*0.0996, 36.25-(u-243)*0.1015)
def L(x,y): return xy((364+x)/2,(370+y)/2)
def R(x,y): return xy((1820+x-276)/2,(370+y)/2)
mats={}
def mat(n):
    if n not in mats: mats[n]=bpy.data.materials[n]
    return mats[n]
groups={}
def add(g,m,verts,faces):
    G=groups.setdefault((g,m),([],[]));n=len(G[0]);G[0].extend(verts);G[1].extend([[i+n for i in f] for f in faces])
F=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
def prism(g,m,q,z0,z1): add(g,m,[(x,y,z0) for x,y in q]+[(x,y,z1) for x,y in q],F)
def box(g,m,a,b,z0,z1):
    x0,x1=sorted((a[0],b[0]));y0,y1=sorted((a[1],b[1]));prism(g,m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1)
def wall(a,b,t=0.14,g='Walls',m='MCUT_Interior_Gypsum'):
    a=Vector(a);b=Vector(b);d=(b-a).normalized();n=Vector((-d.y,d.x))*t/2
    prism(g,m,[tuple(a-n),tuple(b-n),tuple(b+n),tuple(a+n)],Z,TOP)
def slab(a,b): box('Floor','MCUT_Concrete_Paver',a,b,Z-0.15,Z)
def run(T,pts,t=0.14):
    for (a,b) in zip(pts,pts[1:]): wall(T(*a),T(*b),t)
def col(T,x,y): c=T(x,y);box('Columns','MCUT_Concrete_Paver',(c[0]-.18,c[1]-.18),(c[0]+.18,c[1]+.18),Z,TOP)
def stair(T,x0,x1,y0,y1,rev):
    # enclosure, one visible flight rising from basement to floor 1 along the sheet's tread run
    n=14
    for i in range(n):
        k=n-1-i if rev else i
        a=x0+(x1-x0)*i/n;b=x0+(x1-x0)*(i+1)/n
        box('Stairs','MCUT_Concrete_Paver',T(a,(y0+y1)/2),T(b,y1-4),Z,Z+(0.15-Z)*(k+1)/n)
def lift(T,x0,x1,y0,y1,door):
    wall(T(x0,y0),T(x0,y1));wall(T(x1,y0),T(x1,y1))
    for y in (y0,y1):
        if y==door:
            wall(T(x0,y),T(x0+12,y));wall(T(x1-12,y),T(x1,y))
        else: wall(T(x0,y),T(x1,y))
    box('Elevators','MCUT_Brushed_Stainless',T(x0+7,y0+7),T(x1-7,y1-7),Z,Z+0.04)
# towers
slab(L(3,18),L(236,1262)); slab(R(278,10),R(515,1262))
for T,x0,x1,top in ((L,3,236,18),(R,278,515,10)):
    run(T,[(x0,top),(x1,top)],.3);run(T,[(x0,1262),(x1,1262)],.3)
run(L,[(3,18),(3,1262)],.3);run(R,[(515,10),(515,1262)],.3)
run(L,[(236,18),(236,385)],.3);run(L,[(236,455),(236,1262)],.3)
run(R,[(278,10),(278,385)],.3);run(R,[(278,455),(278,1262)],.3)
# north tower (left on sheet)
for y in (165,1112): run(L,[(3,y),(96,y)]);run(L,[(146,y),(236,y)])
run(L,[(3,675),(88,675)])
run(L,[(88,90),(88,388)]);run(L,[(88,420),(88,868)]);run(L,[(88,892),(88,1112)])
run(L,[(155,235),(155,385),(165,385)]);run(L,[(190,385),(236,385)])
run(L,[(155,535),(155,718)]);run(L,[(155,745),(155,848)]);run(L,[(155,898),(155,968)]);run(L,[(155,1015),(155,1040)])
for y0,y1 in ((165,235),(1040,1110)):
    run(L,[(130,y0),(236,y0)]) if y0>500 else None
    run(L,[(155,y1 if y1<500 else y0),(236,y1 if y1<500 else y0)])
    run(L,[(157,y0),(157,y1)]) if y0<500 else run(L,[(157,y0+40),(157,y1)])
stair(L,160,228,165,235,False); stair(L,160,228,1040,1110,False)
lift(L,145,200,482,527,527); lift(L,143,193,853,893,893); lift(L,147,192,972,1012,972)
# south tower (right on sheet)
for y,t in ((160,0),(1112,0)): run(R,[(278,y),(375,y)]);run(R,[(422,y),(515,y)])
run(R,[(430,675),(515,675)])
run(R,[(430,90),(430,420)]);run(R,[(430,450),(430,868)]);run(R,[(430,892),(430,1112)])
run(R,[(365,235),(365,380),(352,380)]);run(R,[(330,380),(278,380)])
run(R,[(365,530),(365,752)]);run(R,[(365,778),(365,848)]);run(R,[(365,898),(365,968)]);run(R,[(365,1015),(365,1040)])
run(R,[(278,235),(365,235)]);run(R,[(364,165),(364,235)])
run(R,[(278,1040),(388,1040)]);run(R,[(364,1040),(364,1110)])
stair(R,292,360,165,235,True); stair(R,292,360,1040,1110,True)
lift(R,320,370,482,525,525); lift(R,325,373,853,893,893); lift(R,327,371,972,1012,972)
for T,a,b in ((L,88,155),(R,365,430)):
    for y in (90,165,235,310,385,455,530,600,675,745,815,890,968,1040,1112,1190):
        for x in (a,b):
            if not (y in(455,890,968) and x==(155 if T is L else 365)): col(T,x,y)
# connector corridor BHL2, link tunnel, stem to the north service core
S=xy
def W(a,b,t=.2): wall(S(*a),S(*b),t)
slab(S(303,378),S(913,411)); W((304,378),(333,378));W((357,378),(604,378));W((636,378),(912,378))
W((304,411),(420,411));W((436,411),(912,411))
slab(S(333,190),S(357,378)); W((333,190),(333,378));W((357,190),(357,378));W((333,190),(357,190))
slab(S(604,256),S(636,378)); W((604,256),(604,378));W((636,256),(636,378))
slab(S(579,210),S(700,258)); W((579,210),(700,210),.3);W((579,210),(579,258));W((700,210),(700,258));W((579,258),(604,258));W((636,258),(700,258))
W((668,213),(668,240))
for i in range(12): box('Stairs','MCUT_Concrete_Paver',S(675,215+i*3),S(695,218+i*3),Z,Z+3.0*(i+1)/12)
lift(lambda u,v:S(u,v),618,636,214,233,233) if False else None
for a,b in (((618,214),(636,214)),((618,214),(618,233)),((636,214),(636,233))): W(a,b,.14)
box('Elevators','MCUT_Brushed_Stainless',S(621,217),S(633,230),Z,Z+.04)
# ring tunnel round the central unexcavated block
for a,b in ((S(418,411),S(435,745)),(S(780,411),S(797,745)),(S(418,718),S(797,745))): slab(a,b)
W((418,411),(418,745),.3);W((797,411),(797,745),.3);W((418,745),(797,745),.3)
W((435,430),(435,718));W((780,430),(780,718));W((435,718),(780,718))
# unexcavated blocks: foundation walls only, no floor
for a,b in (((418,210),(579,210)),((418,210),(418,378)),((700,210),(797,210)),((797,210),(797,378))): W(a,b,.3)
for u in (468,516,578,636,694,746):
    for v in (457,540,623,660):
        c=S(u,v);box('Columns','MCUT_Concrete_Paver',(c[0]-.2,c[1]-.2),(c[0]+.2,c[1]+.2),Z,TOP)
for (g,m),(vs,fs) in groups.items():
    me=bpy.data.meshes.new(f'MCUT_Basement_{g}');me.from_pydata(vs,[],fs);me.materials.append(mat(m))
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    o=bpy.data.objects.new(me.name,me);coll.objects.link(o);o.parent=root;o.matrix_parent_inverse.identity()
    o.matrix_world=o.matrix_world  # coordinates authored in asset space
print('root',root.matrix_world)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=P,compress=True)

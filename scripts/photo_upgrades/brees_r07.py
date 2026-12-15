import bpy,bmesh,math,sys,hashlib,random
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='3a0c367369d6f975449cf9754422a2923e9ddda069fadf2d6e77906a47b91163'
frame=Matrix.Rotation(math.radians(2.735),4,'Z')
anchor=bpy.data.objects['BRES_Interior_1F_Furnishings']
b=bmesh.new()
b.from_mesh(anchor.data)
xf=frame.inverted()@anchor.matrix_world
dead=[]
for v in b.verts:
    if v.tag:continue
    group={v}
    queue=[v]
    while queue:
        a=queue.pop()
        a.tag=True
        for e in a.link_edges:
            u=e.other_vert(a)
            if u not in group:group.add(u);queue.append(u)
    x,y,z=sum((xf@u.co for u in group),Vector())/len(group)
    if min(abs(y-5.4-2.8*i) for i in range(6))<.55 and -4.2<x<-3.59 and any(abs(z-a)<.001 for a in (.344,1.004,.7575)):
        dead.append(group)
assert len(dead)==42,len(dead)
bmesh.ops.delete(b,geom=[v for group in dead for v in group],context='VERTS')
b.to_mesh(anchor.data)
b.free()
mats=[bpy.data.materials['BRES_'+m] for m in ('Taupe_Fabric','Charcoal_Fabric','Black_Storefront','White_Laminate','Brushed_Stainless','Boston_Ivy_Bright','Boston_Ivy_Deep','OldGold_AccentWall')]
bm=bmesh.new()
def place(name,at=(0,0,0),angle=0,data=None,seat=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('BRES '+name)
        for m in mats:data.materials.append(m)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('BRES '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)@Matrix.Rotation(angle,4,'Z')
    if seat:
        o['campus_id']='bres/vanguard/'+name
        o['campus_role'],o['campus_action']='seat','sit'
    return data

def surface(name,color):
    mat=bpy.data.materials.new('BRES_'+name)
    mat.use_nodes=True
    mat.diffuse_color=(*color,1)
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=mat.diffuse_color
    shader.inputs['Roughness'].default_value=.74
    mats.append(mat)

def paint(verts,m):
    for v in verts:
        for f in v.link_faces:f.material_index=m

def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    verts=bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts']
    paint(verts,m)
    return verts

def rod(a,b,r,m,n=12):
    v=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=n,cap_ends=True,radius1=r,radius2=r,depth=v.length,matrix=mat)['verts'],m)
# White acoustic screen wraps into a radiused corner over the gold plinth.
# The original chair, task lamp and dark edge strips stay in place.
def surround(bottom,top,mat):
    nose=[-4.5-.12*math.cos(i*math.pi/20) for i in range(11)]
    points=[(x,-.485) for x in nose]
    for sign in (-1,1):
        for j in range(13):
            a=(j/12-(1 if sign<0 else 0))*math.pi/2
            points.append((-3.805+.19*math.cos(a),sign*.295+.19*math.sin(a)))
    points.extend((x,.485) for x in reversed(nose))
    rings=[]
    for i,(x,y) in enumerate(points):
        a=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])
        u,v=a.normalized()
        cap=top
        if mat==3 and x< -4.5:
            cap=top-.12+math.sqrt(max(0,.12**2-(x+4.5)**2))
        ring=[bm.verts.new((x-v*w,y+u*w,z)) for w,z in [(-.055,bottom),(.055,bottom),(.055,cap),(-.055,cap)]]
        if rings:
            last=rings[-1]
            for j in range(4):bm.faces.new([last[j-1],last[j],ring[j],ring[j-1]]).material_index=mat
        rings.append(ring)
    bm.faces.new(rings[0][::-1]).material_index=mat
    bm.faces.new(rings[-1]).material_index=mat
# Stop the dark front edge below the curved shoulder.
trim=bpy.data.objects['BRES Carrel trims and reading lights']
for v in trim.data.vertices:
    if v.co.x< -4.61 and v.co.z>1.2:
        v.co.z=1.218
trim.data.update()

# Warmer pale brushed metal to match S01, leaving the ivy and brass pins intact.
gold=bpy.data.materials['BRES_Purdue_Gold_Metal']
shader=gold.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value=(.91,.73,.37,1)
shader.inputs['Roughness'].default_value=.43
shader.inputs['Metallic'].default_value=.43

surround(.02,.66,7)
surround(.66,.673,2)
surround(.673,1.34,3)
vs=box(-4.114,0,.7575,.752,.842,.035,3)
edges=[e for e in {e for v in vs for e in v.link_edges} if abs(e.verts[0].co.z-e.verts[1].co.z)>.03]
bmesh.ops.bevel(bm,geom=edges,offset=.096,segments=8,affect='EDGES',material=3)
box(-3.71,0,.733,.086,.55,.065,2)
for side in (-1,1):
    box(-4.1,.416*side,.699,.59,.028,.052,2)
    for z in (.828,.924):
        rod((-3.679,.28*side,z),(-3.666,.28*side,z),.027,2)
box(-3.77,.31,.78,.115,.114,.01,2)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
data=None
for i in range(6):
    data=place('Vanguard curved carrel '+str(i+1),(-0.0,5.4+i*2.8,0),data=data)

# S01 shows turf rising toward the north end of the ivy wall. Confine
# the profile to the planted area below the NW arrival landing.
surface('West turf',(.14,.195,.042))
nt=mats[-1].node_tree
noise=nt.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=84
noise.inputs['Detail'].default_value=4
ramp=nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.045,.08,.018,1)
ramp.color_ramp.elements[1].color=(.29,.337,.059,1)
nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
grid={}
for i in range(31):
    for j in range(101):
        t=i/30
        y=-1.3+j*.246
        x=-31.937-t*6.75
        h=min(1,max(0,(y+1.3)/16))**1.55*min(1,(23.3-y)/4.5)
        z=.001+h*(1.82+.12*math.sin(y*.73))*(1-t**1.8)
        grid[i,j]=bm.verts.new((x,y,z))
        if i and j:
            f=bm.faces.new([grid[i-1,j-1],grid[i-1,j],grid[i,j],grid[i,j-1]])
            f.material_index=8
            f.smooth=True
place('West planted slope')
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

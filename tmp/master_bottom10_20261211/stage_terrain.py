"""Stage 3 evidence-backed terrain proposals without saving over the live master."""
import bisect
import hashlib
import json
from pathlib import Path

import bpy
import bmesh

work=Path(__file__).parent
root=work.parents[1]
data=json.loads((work/'site-patch-proposals.json').read_text())
before=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert before==data['master_sha256']
scene=bpy.context.scene
terrain_marker=scene.objects['SiteModule_terrain_campus_wabash']
assert terrain_marker.matrix_world.is_identity
terrain=terrain_marker.instance_collection.objects['Campus_Terrain_Subgrade_Graded']
assert terrain.library is None and terrain.matrix_world.is_identity
grass=terrain.data.materials[0]
asphalt=bpy.data.materials.get('Mat_Asphalt_Road_Weathered')
concrete=bpy.data.materials.get('Mat_Concrete_Sidewalk_Sawcut_5ft')
assert asphalt and concrete
samara=data['sites']['192']

def on_grid(site,x,y):
    xx,yy,zz=(site[n] for n in ('x_m','y_m','elev_m'))
    if not (xx[0]<=x<=xx[-1] and yy[0]<=y<=yy[-1]):
        return site['modeled_contact_plane_m']
    i=min(len(xx)-2,max(0,bisect.bisect_right(xx,x)-1))
    j=min(len(yy)-2,max(0,bisect.bisect_right(yy,y)-1))
    u=(x-xx[i])/(xx[i+1]-xx[i]); v=(y-yy[j])/(yy[j+1]-yy[j])
    return ((1-u)*(1-v)*zz[j][i]+u*(1-v)*zz[j][i+1]+(1-u)*v*zz[j+1][i]+u*v*zz[j+1][i+1])

terrain.data=terrain.data.copy()
bm=bmesh.new()
try:
    bm.from_mesh(terrain.data)
    xmin,ymin,xmax,ymax=samara['xy_bounds_m']
    edges=set()
    for face in bm.faces:
        xs=[v.co.x for v in face.verts]; ys=[v.co.y for v in face.verts]
        if min(xs)<=xmax and max(xs)>=xmin and min(ys)<=ymax and max(ys)>=ymin:
            edges.update(face.edges)
    assert edges
    bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=12,use_grid_fill=True)
    moved=0
    for v in bm.verts:
        x,y,z=v.co
        delta=on_grid(samara,x,y)-samara['modeled_contact_plane_m']
        if abs(delta)>0.00009:
            v.co.z=z+delta
            moved+=1
    assert moved>100
    bm.to_mesh(terrain.data)
    terrain.data.update()
    print('SAMARA graded terrain vertices',moved,flush=True)
finally:
    bm.free()
terrain['bottom_ten_local_grade']='SAMARA exterior DTM relative to documented entrance approach; review pending.'

group=bpy.data.collections.new('Site_04_Off_Campus_Ground')
scene.collection.children.link(group)

def within_polygon(x,y,vertices):
    inside=False
    for (x0,y0),(x1,y1) in zip(vertices, vertices[1:]+vertices[:1]):
        if (y0>y)!=(y1>y) and x < x0+(x1-x0)*(y-y0)/(y1-y0):
            inside=not inside
    return inside

def add_site(site):
    rank=site['rank']
    xx,yy,zz=(site[n] for n in ('x_m','y_m','elev_m'))
    n=len(xx)
    verts=[(x,y,zz[j][i]) for j,y in enumerate(yy) for i,x in enumerate(xx)]
    faces=[]
    for j in range(len(yy)-1):
        for i in range(n-1):
            a=j*n+i
            faces.extend(((a,a+1,a+n+1),(a,a+n+1,a+n)))
    name=f"SiteGround_{rank}_{site['title'].replace(' ','_')}"
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(grass)
    mesh.materials.append(concrete)
    mesh.materials.append(asphalt)
    apron=site.get('concrete_apron_xy_m',[])
    road=site.get('asphalt_xy_m',[])
    for polygon in mesh.polygons:
        polygon.use_smooth=True
        x,y=polygon.center.xy
        if within_polygon(x,y,apron):
            polygon.material_index=1
        elif any(within_polygon(x,y,p) for p in road):
            polygon.material_index=2
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    obj['source']='Indiana 2018 3DEP bare-earth DEM with a provisional exterior threshold tie'
    obj['linked_building_rank']=rank
    obj['anchor_raw_survey_feet']=site['exterior_raster_anchor_ft']
    obj['anchor_campus_grade_m']=site['anchor_model_grade_m']
    obj['approved_building_sha256']=site['asset_hash']
    group.objects.link(obj)
    print(name,'vertices',len(verts),'faces',len(faces),flush=True)

for r in ('196','198'):
    add_site(data['sites'][r])
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=root/'purdue_campus_master_bottom10_terrain_stage.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
assert hashlib.sha256((root/'purdue_campus_master.blend').read_bytes()).hexdigest()==before

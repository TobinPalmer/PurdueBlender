"""Stage SAMARA site grading with a terrain cap along existing roads and curbs."""
import bisect
import hashlib
import json
from pathlib import Path

import bpy
import bmesh

work=Path(__file__).parent
root=work.parents[1]
data=json.loads((work/'samara-road-proposal.json').read_text())
before=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
assert before==data['master_sha256']
scene=bpy.context.scene
terrain_marker=scene.objects['SiteModule_terrain_campus_wabash']
assert terrain_marker.matrix_world.is_identity
terrain=terrain_marker.instance_collection.objects['Campus_Terrain_Subgrade_Graded']
assert terrain.library is None and terrain.matrix_world.is_identity
samara=data['sites']['192']
road_guard=data['road_guard']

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
    xmin,ymin,xmax,ymax=road_guard['xy_bounds_m']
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
        new_z=z+delta
        protection=on_grid(road_guard,x,y)
        new_z-=protection*max(0,new_z-road_guard['terrain_cap_m'])
        if abs(new_z-z)>0.00009:
            v.co.z=new_z
            moved+=1
    assert moved>100
    bm.to_mesh(terrain.data)
    terrain.data.update()
    print('SAMARA graded terrain vertices',moved,flush=True)
finally:
    bm.free()
terrain['bottom_ten_local_grade']='SAMARA provisional exterior DTM with adjacent road and curb clearance guard.'


bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=root/'purdue_campus_master_bottom10_samara_road_stage.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
assert hashlib.sha256((root/'purdue_campus_master.blend').read_bytes()).hexdigest()==before

import bpy
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
from mathutils import Matrix, Vector

work = Path(__file__).parent
graded = "--graded" in sys.argv
corrected = "--corrected" in sys.argv or graded
checked = json.loads((work / "fairway-planar-roof-verified.json").read_text())
scene = bpy.context.scene
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == checked["master_sha256"]
depsgraph = bpy.context.evaluated_depsgraph_get()
ranks = {"140","150","152","190","192","196","198","200","204","206"}
buildings = {rank: row for rank, row in checked["buildings"].items() if rank in ranks}
padded = np.array([v["actual_bounds"][:2] for v in buildings.values()])
site_only = "--site-only" in sys.argv
both = "--both" in sys.argv
def nearby(lo, hi, padding=18):
    return np.any(np.all((padded[:, :, 0] - padding <= hi[:2]) & (padded[:, :, 1] + padding >= lo[:2]), axis=1))
triangles = {}
index = []
def add(obj, matrix, category, key, clip_flat=False, prune_xy=False):
    if obj.type != 'MESH' or obj.hide_render:
        return
    bounds = np.array([tuple(matrix @ v) for v in map(Vector, obj.bound_box)])
    if not nearby(bounds.min(axis=0),bounds.max(axis=0)):
        return
    ev = obj.evaluated_get(depsgraph)
    mesh = ev.to_mesh()
    try:
        if not mesh or not mesh.polygons:
            return
        mesh.calc_loop_triangles()
        count = len(mesh.vertices)
        pts = np.empty(3*count, dtype=np.float32)
        mesh.vertices.foreach_get("co", pts)
        pts = pts.reshape((-1,3))
        a = np.array(matrix,dtype=np.float32)
        world = pts @ a[:3,:3].T + a[:3,3]
        inds = np.empty(3*len(mesh.loop_triangles),dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices',inds)
        tri = world[inds.reshape((-1,3))]
        if clip_flat:
            tri = tri[(tri[:,:,2].min(axis=1) < 5) & (tri[:,:,2].max(axis=1) > -1)]
            if not len(tri):
                return
        if clip_flat or prune_xy:
            low=tri[:,:,:2].min(axis=1)
            high=tri[:,:,:2].max(axis=1)
            keep=np.zeros(len(tri),dtype=bool)
            for box in padded:
                keep |= np.all((box[:,0]-20<=high) & (box[:,1]+20>=low),axis=1)
            tri=tri[keep]
        if not len(tri):
            return
        oid=str(len(index))
        triangles[oid]=tri
        index.append(dict(id=oid,name=obj.get("source_component",obj.name),category=category,building=key,count=len(tri)))
    finally:
        ev.to_mesh_clear()

def short_lib(c):
    return Path(bpy.path.abspath(c.library.filepath)).name if c.library else None

live = {}
override=bpy.data.collections["MasterOverride_Fairway_Retained_House"]
override_key=(override.name,None)
live[override_key]=(override,Matrix.Identity(4))
for c in scene.collection.children_recursive:
    if c.library:
        live[(c.name,short_lib(c))]=(c,Matrix.Identity(4))
for marker in scene.objects:
    c=marker.instance_collection
    if c and c.library and marker.name.startswith('Placement_'):
        live[(c.name,short_lib(c))]=(c,marker.matrix_world @ Matrix.Translation(-c.instance_offset))
rank_by_key={(b['collection'],Path(b['library']).name):rank for rank,b in buildings.items()}
rank_by_key[override_key]="206"
manifest_path = work.parents[1]/'modular/manifest.json'
manifest=json.loads(manifest_path.read_text())
record_by_key={(r['collection'],Path(r['file']).name):r for r in manifest['assets']}
for key,(c,matrix) in ([] if site_only else live.items()):
    rank=rank_by_key.get(key)
    if rank:
        cat='target'
        label=rank
    elif key in record_by_key and record_by_key[key]['kind'] in {'massing','detailed','detailed_world'}:
        record=record_by_key[key]
        b=record.get('bounds_world_m')
        if b and not nearby(np.asarray(b)[:,0], np.asarray(b)[:,1]):
            continue
        cat='neighbor'
        label=record['id']
    else:
        continue
    for obj in c.all_objects:
        add(obj,matrix @ obj.matrix_world,cat,label,clip_flat=cat=='neighbor')
    if rank:
        print('TARGET',rank,flush=True)

def save(stem):
    if graded:
        stem = 'fairway-planar-roof-' + stem
    elif corrected:
        stem = 'corrected-' + stem
    np.savez_compressed(work/f'{stem}.npz',**triangles)
    (work/f'{stem}_index.json').write_text(json.dumps(dict(master_sha256=checked['master_sha256'],objects=index),indent=2))
    print('TRIANGLES EXPORTED',stem,len(index),sum(len(t) for t in triangles.values()),flush=True)

if not site_only:
    for item in scene.collection.children["MasterOverride_Fairway_Addition_Trial"].all_objects:
        add(item,item.matrix_world,"addition","206")
    save('world_triangles')
    triangles.clear()
    index.clear()

site_rx=re.compile(r'asphalt|road|street|lane|drive|paving|parking|terrain|grade|ground|curb|sidewalk',re.I)
if site_only or both:
    for marker in scene.objects:
        collection=marker.instance_collection
        if not collection or not marker.name.startswith('SiteModule_'):
            continue
        base=marker.matrix_world @ Matrix.Translation(-collection.instance_offset)
        is_terrain=marker.name.startswith('SiteModule_terrain_')
        for obj in collection.all_objects:
            if is_terrain or site_rx.search(obj.name):
                add(obj,base @ obj.matrix_world,'site',marker.name,prune_xy=True)
        print('SITE',marker.name,flush=True)
    save('site_triangles')

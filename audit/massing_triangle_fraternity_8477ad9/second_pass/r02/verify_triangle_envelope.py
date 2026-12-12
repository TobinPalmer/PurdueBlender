"""Audit the saved Triangle envelope and interior vertices against FID 777's measured wing polygons."""
import ast
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

source = Path(__file__).with_name('build_triangle_second_pass.py')
names = {'GEO','campus','origin','e','n','M','P','SW','NORTH','HYPHEN','GARAGE'}
tree = ast.parse(source.read_text(encoding='utf-8'))
nodes = [node for node in tree.body if isinstance(node,ast.Assign)
         and any(isinstance(t,ast.Name) and t.id in names for t in node.targets)]
scope={'Vector':Vector,'Matrix':Matrix,'math':math}
exec(compile(ast.Module(body=nodes,type_ignores=[]),source.name,'exec'),scope)
envelope = [scope[k] for k in ('SW','NORTH','HYPHEN','GARAGE')]
im = scope['M'].inverted()

def inside(x,y,poly):
    hit = False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>y)!=(b[1]>y):
            if x<a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]):
                hit=not hit
    return hit

def edge_distance(x,y,poly):
    best=1e9
    for a,b in zip(poly,poly[1:]+poly[:1]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        t=min(1,max(0,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
        best=min(best,math.hypot(x-a[0]-t*dx,y-a[1]-t*dy))
    return best

outliers={}
max_dev=0
for obj in bpy.data.collections['Interior_Triangle'].all_objects:
    if obj.type!='MESH':
        continue
    over=[]
    for v in obj.data.vertices:
        x,y,z=im@obj.matrix_world@v.co
        if not any(inside(x,y,p) for p in envelope):
            dist=min(edge_distance(x,y,p) for p in envelope)
            max_dev=max(max_dev,dist)
            if dist>.075:
                over.append((dist,x,y,z))
    if over:
        outliers[obj.name]=[round(q,4) for q in max(over)]
report={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        'max_interior_xy_overshoot_m':round(max_dev,5),'interior_outliers_over_75_mm':outliers}
out=Path(sys.argv[sys.argv.index('--')+1])
out.write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))

import bpy,json,sys,hashlib
from pathlib import Path
c=bpy.data.collections['Asset_alpha_epsilon_pi']; names=['AEPi_Foundation_GIS_754','AEPi_Continuous_Exterior_And_Interior_Walls','AEPi_Ground_Floor_GIS_754']
r={}
for n in names:
 o=bpy.data.objects[n]; coords=[tuple(round(x,6) for x in v.co) for v in o.data.vertices];r[n]={'vertices':len(coords),'mesh_sha256':hashlib.sha256(repr(coords).encode()).hexdigest(),'matrix':[[round(x,6) for x in row] for row in o.matrix_world]}
r['root_props']={k: str(v) for k,v in bpy.data.objects['AssetRoot_alpha_epsilon_pi'].items()};r['collection_props']={k:str(v) for k,v in c.items()}
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(r,indent=2))

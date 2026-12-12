from pathlib import Path as _Path
import os as _os
_repo = _Path(__file__).resolve().parents[1]
import bpy, json, hashlib
from mathutils import Vector
from pathlib import Path
p=Path(str(_repo / 'modular/buildings/massing_house_301841249_f827941.blend'));bpy.ops.wm.open_mainfile(filepath=str(p));c=bpy.data.collections['Asset_massing_house_301841249_f827941']; obs=list(c.all_objects); coords=[o.matrix_world @ Vector(corner) for o in obs if o.type=='MESH' for corner in o.bound_box]
r={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scene':bpy.context.scene.name,'collection':c.name,'objects':len(obs),'mesh_objects':sum(o.type=='MESH' for o in obs),'world_bounds':[[min(v[i] for v in coords),max(v[i] for v in coords)] for i in range(3)],'root_identity':list(c.objects['AssetRoot'].location)==[0,0,0] and list(c.objects['AssetRoot'].scale)==[1,1,1],'unpacked_file_images':[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'unparented':[o.name for o in obs if o.name!='AssetRoot' and o.parent!=c.objects['AssetRoot']],'features':{key:sum(key.lower() in o.name.lower() for o in obs) for key in ['Main hip roof','South dormer','North dormer','Eyebrow','Sunroom','Fire escape','French door','Stair tread','Communal dining table','Estimated dorm bunk']}}
out=Path(str(_repo / 'audit/massing_house_301841249_f827941/second_pass/r02/fresh_open_probe.json'));out.write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))

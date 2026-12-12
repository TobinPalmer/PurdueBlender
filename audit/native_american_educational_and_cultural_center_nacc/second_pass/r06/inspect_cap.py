import bpy
from mathutils import Vector
s=bpy.context.scene
cam=Vector((19.4,24.6,12.3))
graph=bpy.context.evaluated_depsgraph_get()
for target in [(5.37,0,7.6),(5.17,0,7.6),(5.33,-2,7.3),(5.19,2.1,7.0)]:
    result=s.ray_cast(graph,cam,(Vector(target)-cam).normalized())
    if result[0]:
        hit,point,normal,idx,obj,matrix=result
        face=obj.evaluated_get(graph).data.polygons[idx]
        print(target,point[:],obj.name,idx,face.material_index,obj.data.materials[face.material_index].name)
for name in ("Broad long-ridge dark roof","University Street white siding gable end"):
    obj=bpy.data.objects[name]
    print(name,[(v.index,tuple(v.co)) for v in obj.data.vertices])
    print([(p.index,list(p.vertices),p.material_index,tuple(p.normal)) for p in obj.data.polygons])

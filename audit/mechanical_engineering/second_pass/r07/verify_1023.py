import bpy
import json
import sys
from mathutils import Vector

origin = Vector((-33.664155767518345, 13.689118456048618, 0))
u_axis = Vector((0.7733475922121757, 0.6339822565495271, 0))
v_axis = Vector((0.6339822565495271, -0.7733475922121757, 0))
up = Vector((0,0,1))
scene = bpy.context.scene
depsgraph = bpy.context.evaluated_depsgraph_get()
def p(a,b,z):
    return origin + a*u_axis + b*v_axis + z*up
def ray(start, direction, distance):
    hit, location, normal, face, obj, _ = scene.ray_cast(depsgraph,start,direction,distance=distance)
    return (obj.name, round(float((location-origin).dot(v_axis)), 3), round(location.z,3)) if hit else None
for a in (40.45, 41.85, 43.20):
    for z in (5.23, 5.85, 6.93):
        print("portal pass", a, z, ray(p(a,19.1,z),v_axis,1.65))
for b in (11.8,12.4,13.0,13.8,14.75,15.6,17.0,19.05,19.6,20.2):
    print("walk surface", b, ray(p(41.85,b,6),-up,3.2))

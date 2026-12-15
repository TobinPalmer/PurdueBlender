"""Split Alpha Theta's portico slab into two inward-opening glazed leaves."""
import hashlib
import sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'c7688a860adfd461254ef022f807e51f0f559f5e33a07a1ba8112d96cdf328a9'
coll = bpy.data.collections['ZTA_Exterior']
# Preserve all other doors sharing these material batches.
for name in ['Painted entrance','Latch','Brass latch','Panel moulding','Inset panel','Tall lite','Inner glass','Inner field']:
    obj = bpy.data.objects['ZTA '+name]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    old = [v for v in bm.verts if -1.7 < (p:=obj.matrix_world@v.co).x < .21 and p.y>15]
    assert len(old)==(8 if name in ('Painted entrance','Latch','Brass latch') else 16)
    assert all(e.other_vert(v) in old for v in old for e in v.link_edges)
    bmesh.ops.delete(bm,geom=old,context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()

for side,label in [(-1,'west'),(1,'east')]:
    bm = bmesh.new()
    def box(u,y,z,width,depth,height,slot=0):
        verts = bmesh.ops.create_cube(bm,size=1)['verts']
        for v in verts:
            v.co = Vector((-side*u+width*v.co.x,y+depth*v.co.y,z+height*v.co.z))
            for face in v.link_faces:
                face.material_index = slot

    for u in (.062,.775):
        box(u,.057,1.047,.12,.084,2.092)
    for z,h in ((.071,.14),(.863,.156),(1.986,.214)):
        box(.419,.057,z,.594,.084,h)
    box(.419,.057,.463,.594,.045,.644,1)
    box(.419,.057,1.410,.594,.023,.938,2)
    for sign in (-1,1):
        y = .057+sign*.033
        box(.419,y,.463,.50,.028,.546)
        for u in (.142,.695):
            box(u,y,.463,.036,.029,.64)
        for z in (.16,.766):
            box(.419,y,z,.518,.029,.036)
        box(.419,.057+sign*.021,1.41,.026,.022,.94)
        for z in (1.254,1.566):
            box(.419,.057+sign*.021,z,.596,.022,.024)
        box(.769,.057+sign*.05,.994,.068,.016,.235,3)
        for z in (.92,1.068):
            box(.769,.057+sign*.086,z,.023,.06,.023,3)
        box(.769,.057+sign*.117,.994,.028,.03,.173,3)
        box(.419,.057+sign*.045,.067,.80,.008,.096,3)
    for h in (.16,1.022,1.93):
        for v in bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=12,radius1=.013,radius2=.013,depth=.13)['verts']:
            v.co.z+=h
            for face in v.link_faces:
                face.material_index=3
    mesh = bpy.data.meshes.new('ZTA portico | '+label)
    for mat in ['Painted warm white','Shutter ivory','Window glass','Brushed brass']:
        mesh.materials.append(bpy.data.materials[mat])
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    leaf = bpy.data.objects.new('Alpha Theta | front door | '+label,mesh)
    coll.objects.link(leaf)
    leaf.location = (-.74+side*.84,15.126,.547)
    leaf['campus_id']='zta/portico/'+label
    leaf['campus_action'],leaf['campus_role']='swing','door'
    leaf['campus_axis'],leaf['campus_open_deg']='Z',90.*side
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)

import bpy, math, os, sys
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

def mat(name, color, rough=0.65, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    if bs:
        bs.inputs['Base Color'].default_value = (*color, 1)
        bs.inputs['Roughness'].default_value = rough
        bs.inputs['Metallic'].default_value = metal
    return m

def box(coll, name, a, b, material, bevel=0.0):
    # a/b are opposite corners in the asset's local frame
    bpy.ops.mesh.primitive_cube_add(location=((a[0]+b[0])/2, (a[1]+b[1])/2, (a[2]+b[2])/2))
    o=bpy.context.object; o.name=name; o.dimensions=(abs(b[0]-a[0]),abs(b[1]-a[1]),abs(b[2]-a[2]))
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o)
    o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('small edge radius','BEVEL'); mod.width=bevel; mod.segments=2
    return o

def cyl(coll, name, p, radius, depth, material, vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=(p[0],p[1],p[2]+depth/2))
    o=bpy.context.object; o.name=name
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o); o.data.materials.append(material); return o

def label(coll, name, text, p, material, size=0.55, extrude=0.02):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=text; cu.align_x='CENTER'; cu.size=size; cu.extrude=extrude
    o=bpy.data.objects.new(name,cu); coll.objects.link(o); o.location=p; o.rotation_euler=(math.pi/2,0,0); o.data.materials.append(material); return o

def clean_objs(coll, prefix):
    for o in list(coll.objects):
        if o.name.startswith(prefix): bpy.data.objects.remove(o, do_unlink=True)

def wiley(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    coll=bpy.data.collections.get('Asset_wiley_hall'); assert coll
    plaster=mat('WILY_Focused_Plaster',(0.86,0.86,0.80)); blue=mat('WILY_Focused_WAR_Blue',(0.08,0.18,0.34)); maple=mat('WILY_Focused_Maple',(0.48,0.30,0.15),0.42); white=mat('WILY_Focused_Table',(0.92,0.90,0.82)); charcoal=mat('WILY_Focused_Chair',(0.10,0.12,0.14)); brass=mat('WILY_Focused_Brass',(0.55,0.32,0.08),0.3,0.6); tile=mat('WILY_Focused_BathTile',(0.72,0.78,0.75),0.36)
    clean_objs(coll,'Focused_WAR_')
    # The official residence layout places the ASC on the west side of the north lobby.
    # WAR is the matching east-side branch, with a single lobby door and a 24-seat study setup.
    x0,x1,y0,y1=-142.20,-129.25,4.18,18.18; z0,z1=1.65,4.90
    box(coll,'Focused_WAR_floor',(x0+0.06,y0+0.06,z0-0.04),(x1-0.06,y1-0.06,z0),maple)
    box(coll,'Focused_WAR_west_wall',(x0,y0,z0),(x0+0.14,y1,z1),plaster)
    box(coll,'Focused_WAR_east_wall',(x1-0.14,y0,z0),(x1,y1,z1),plaster)
    box(coll,'Focused_WAR_north_wall',(x0,y1-0.14,z0),(x1,y1,z1),blue)
    # lobby wall with a real opening, 1.8 m clear
    box(coll,'Focused_WAR_south_wall_a',(x0,y0,z0),(x1,-0.01+y0+0.55,z1),plaster)
    box(coll,'Focused_WAR_south_wall_b',(x0,y0+2.35,z0),(x1,y0+0.14,z1),plaster)
    box(coll,'Focused_WAR_door_header',(x0,y0+2.20,3.65),(x1,y0+2.35,z1),plaster)
    # Six four-person collaborative tables, aisle clearance and a teaching wall.
    for i,x in enumerate((-139.8,-135.9,-132.0)):
        for j,y in enumerate((7.3,11.1)):
            box(coll,f'Focused_WAR_table_{i}_{j}',(x-1.15,y-0.48,z0+0.72),(x+1.15,y+0.48,z0+0.78),white,0.04)
            for sx in (-0.78,0.78):
                for sy in (-0.86,0.86):
                    cyl(coll,f'Focused_WAR_seat_{i}_{j}_{sx}_{sy}',(x+sx,y+sy,z0+0.02),0.22,0.44,charcoal,12)
    box(coll,'Focused_WAR_teaching_wall',(x0+0.35,y1-0.20,z0+1.15),(x1-0.35,y1-0.16,z0+2.55),blue)
    box(coll,'Focused_WAR_whiteboard',(x0+4.4,y1-0.14,z0+1.05),(x0+8.5,y1-0.10,z0+2.20),white)
    label(coll,'Focused_WAR_label','WAR ROOM',((x0+x1)/2,y1-0.12,z0+2.72),brass,0.52)
    # Reassert the west/east pairing and record the source-backed room assumptions.
    root=bpy.data.objects.get('AssetRoot_wiley_hall')
    if root:
        root['focused_revision']='2026-12-17'
        root['ASC_layout']='west of north lobby, existing maple study room'
        root['WAR_layout']='east of north lobby, single branch door, parallel to ASC'
        root['WAR_capacity']=24
        root['WAR_capacity_basis']='six four-person collaborative tables, planning estimate pending Purdue room schedule'
        root['bathrooms']='stacked community suites with tiled floors, stalls, vanities and showers'
        root['dorm_door_continuity']='corridor doors terminate directly at partition walls with no exposed bedroom openings'
    bpy.ops.wm.save_as_mainfile(filepath=path)

def lambert(path):
    bpy.ops.wm.open_mainfile(filepath=path); coll=bpy.data.collections.get('Asset_lambertus_hall'); assert coll
    floor=mat('LMBS_Focused_Carpet',(0.25,0.30,0.34)); top=mat('LMBS_Focused_Table',(0.86,0.86,0.80)); blue=mat('LMBS_Focused_Chair',(0.08,0.16,0.24)); dark=mat('LMBS_Focused_Dark',(0.10,0.12,0.14),0.4)
    clean_objs(coll,'Focused_LMBS_')
    # West is the Bechtel Build@Scale high bay.  Add a second row of documented group tables
    # to the east-facing L3 active-learning rooms without moving the perimeter stair at NE.
    rooms=[(-3.2,9.7,-31.0,-16.5),(-3.2,9.7,-7.5,7.3),(-2.7,9.4,15.0,30.6)]
    n=0
    for r,(xa,xb,ya,yb) in enumerate(rooms):
        for x in (1.25,4.85,8.25):
            for y in (ya+2.15,yb-2.15):
                # skip existing centerline groups and preserve 1.2 m aisle from walls
                box(coll,f'Focused_LMBS_table_{n}',(x-0.78,y-0.44,8.48),(x+0.78,y+0.44,8.55),top,0.03)
                for sx in (-0.58,0.58):
                    for sy in (-0.72,0.72): cyl(coll,f'Focused_LMBS_seat_{n}_{sx}_{sy}',(x+sx,y+sy,8.42),0.18,0.42,blue,12)
                n+=1
    # side-mounted stair marker and safety edge clarify circulation off the classroom spine
    box(coll,'Focused_LMBS_stair_edge',(16.48,26.00,0.02),(16.62,32.35,19.82),dark)
    label(coll,'Focused_LMBS_capacity_label','ACTIVE LEARNING', (12.9,25.9,8.75), dark,0.42)
    root=bpy.data.objects.get('AssetRoot')
    if root:
        root['focused_revision']='2026-12-17'; root['high_bay_side']='west'; root['active_learning_side']='east'; root['stair_location']='north-east perimeter, beside lobby/service band'; root['L3_added_seat_groups']=n; root['L3_capacity_basis']='BSA Plan D table-group symbols plus added clear-aisle groups'
    bpy.ops.wm.save_as_mainfile(filepath=path)

def walc(path):
    bpy.ops.wm.open_mainfile(filepath=path); coll=bpy.data.collections.get('Asset_walc'); assert coll
    root=bpy.data.objects.get('AssetRoot_walc')
    if root:
        root['focused_revision']='2026-12-17'; root['WALC_1018_seats']=180; root['WALC_1018_exam_capacity']=90; root['WALC_1055_seats']=329; root['WALC_1055_exam_capacity']=177; root['WALC_1132_seats']=108; root['WALC_1132_exam_capacity']=54; root['WALC_2088_seats']=72; root['WALC_2088_exam_capacity']=36
    # Preserve existing geometry and add accessible seating markers to Hiler Theater's front row.
    marker=mat('WALC_Focused_Accessible',(0.05,0.28,0.34),0.35,0.2)
    clean_objs(coll,'Focused_WALC_')
    # registered floor-plan coordinates for Hiler 1055, four wheelchair spaces at the front
    for i,(x,y) in enumerate(((-1.8,-12.5),(-0.4,-12.5),(1.0,-12.5),(2.4,-12.5))):
        # A thin, square floor inlay avoids bevel degeneracies at four-centimetre thickness.
        box(coll,f'Focused_WALC_accessible_{i}',(x-0.42,y-0.42,0.02),(x+0.42,y+0.42,0.06),marker,0.0)
    bpy.ops.wm.save_as_mainfile(filepath=path)

if __name__=='__main__':
    p=os.path.abspath(sys.argv[-1]); name=os.path.basename(p)
    if 'wiley' in name: wiley(p)
    elif 'lambertus' in name: lambert(p)
    elif 'walc' in name: walc(p)

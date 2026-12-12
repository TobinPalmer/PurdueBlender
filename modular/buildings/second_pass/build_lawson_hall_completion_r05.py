"""Lawson Commons fit-out and above-grade NE/SW enclosed stair connections."""
import math

import bmesh
import bpy
from mathutils import Vector

import build_lawson_hall_lib as L
from build_lawson_hall_interiors_r04 import box, guard, light, prism, tube

# s runs from the portal to the half-landing. t crosses the two flights.
STAIRS = {
    "northeast": ((8.62, 35.87), (1, 0), (0, 1), 5.98, 4.31, 4.73),
    "southwest": ((-15.02, -27.63), (0, 1), (1, 0), 7.78, 4.11, 6.05),
}
LEVELS = (.90, 5.40, 10.00)


def frame(config, s, t):
    (x, y), u, v, *_ = config
    return x + s*u[0] + t*v[0], y + s*u[1] + t*v[1]


def framed_box(material, config, s0, s1, t0, t1, z0, z1):
    boundary = [frame(config,s,t) for s,t in ((s0,t0),(s1,t0),(s1,t1),(s0,t1))]
    prism(material,boundary,z0,z1)


def stair_flights(config):
    _, _, _, full_depth, width, flight_depth = config
    middle = width/2
    min_t, max_t = .045, width-.045
    tread_count = 12
    for base, top in zip(LEVELS, LEVELS[1:]):
        landing_z = (base+top)/2
        rise = (top-base)/(2*tread_count)
        going = flight_depth/tread_count
        for i in range(tread_count):
            s0,s1=i*going,(i+1)*going
            low, high = base+(i+1)*rise, top-i*rise
            framed_box("stair",config,s0,s1,min_t,middle-.055,low-.23,low)
            framed_box("stair",config,s0,s1,middle+.055,max_t,high-.23,high)
            framed_box("nosing",config,s0,s0+.032,min_t,middle-.055,low,low+.004)
            framed_box("nosing",config,s0,s0+.032,middle+.055,max_t,high,high+.004)
        framed_box("stair",config,flight_depth,full_depth,min_t,max_t,landing_z-.23,landing_z)
        for t,source in ((min_t+.035,base),(middle-.061,base),(middle+.061,top),(max_t-.035,top)):
            a=(*frame(config,.025,t),source)
            b=(*frame(config,flight_depth,t),landing_z)
            tube("structure", (a[0],a[1],a[2]-.23), (b[0],b[1],b[2]-.23), .11, 4)
            tube("steel",(a[0],a[1],a[2]+.98),(b[0],b[1],b[2]+.98),.028)
            for s in (0.42, flight_depth/2, flight_depth-.32):
                z=source+(landing_z-source)*s/flight_depth
                xy=frame(config,s,t)
                tube("steel",(*xy,z),(*xy,z+.98),.019,8)
    # L3 terminates against the upper flight. Protect the remaining open shaft edge.
    guard([(*frame(config,0,t),10.0) for t in (min_t,middle/2,middle+.05)])


def cut_core(floor, config, label, cut_slab):
    _, _, _, depth, width, _ = config
    p0,p1=frame(config,0,0),frame(config,depth,width)
    xa,xb=sorted((p0[0],p1[0]))
    ya,yb=sorted((p0[1],p1[1]))
    cut_slab(floor,[((xa,0,0),(1,0,0)),((xb,0,0),(1,0,0)),((0,ya,0),(0,1,0)),((0,yb,0),(0,1,0))],
             lambda p:xa<p.x<xb and ya<p.y<yb,
             label)


def data_center(coll):
    wall=coll.all_objects["LWSN_R8_Floor_2_Plan_Derived_Partitions"]
    bm=bmesh.new()
    bm.from_mesh(wall.data)
    mw=wall.matrix_world.copy()
    bm.transform(mw)
    def is_old_storefront(face):
        center=face.calc_center_median()
        return -14.46<=center.y<=-5.69 and (-1.66<=center.x<=-1.52 or 1.15<=center.x<=1.29)
    bmesh.ops.delete(bm,geom=[face for face in bm.faces if is_old_storefront(face)],context="FACES")
    bm.transform(mw.inverted())
    bm.to_mesh(wall.data)
    wall.data.update()
    bm.free()
    x,y0,y1=-1.60,-14.44,-5.71
    box("white",x-.08,x+.08,y0,y1,5.4,6.12)
    box("white",x-.08,x+.08,y0,y1,8.32,8.48)
    for y in (y0,y1):
        box("white",x-.08,x+.08,y-.065,y+.065,6.12,8.32)
    for i in range(8):
        a=y0+(y1-y0)*i/8
        b=y0+(y1-y0)*(i+1)/8
        box("steel",x-.037,x+.037,a,a+.037,6.12,8.32)
        L.opoly(L.A("serverglass"),[(x,a+.035,6.13),(x,b-.005,6.13),
                                   (x,b-.005,8.32),(x,a+.035,8.32)],(1,0,0))
    box("steel",x-.04,x+.04,y0,y1,6.11,6.15)
    box("steel",x-.04,x+.04,y0,y1,8.30,8.34)
    box("white",-6.4,-1.63,y0,y1,8.46,8.51)
    box("structure",-6.1,-5.97,y0,y1,5.41,8.51)
    for i in range(12):
        center=y0+.38+i*.69
        box("rack",-3.63,-2.74,center-.27,center+.27,5.40,7.28)
        box("rackface",-2.74,-2.71,center-.245,center+.245,5.55,7.20)
        for j in range(13):
            z=5.61+j*.118
            box("structure",-2.708,-2.697,center-.222,center+.222,z,z+.012)
            box("status",-2.695,-2.690,center+.151,center+.180,z+.018,z+.030)


def furniture(coll):
    removed=[]
    for ob in list(coll.all_objects):
        name=ob.name
        x,y,_=ob.matrix_world.translation
        commons_fixture=name.startswith(("LWSN_Commons_Table","LWSN_Commons_Chair"))
        commons_support=name.startswith(("LWSN_Chair_Base","LWSN_Chair_Support","LWSN_Table_Leg")) and 1.45<x<15 and -19.5<y<-.8
        if commons_fixture or commons_support:
            removed.append(name)
            bpy.data.objects.remove(ob,do_unlink=True)
    floor=.924
    for x,y in ((6.5,-3.0),(6.85,-7.0),(6.95,-12.0),(8.25,-16.15),(11.77,-4.85),(12.90,-9.28)):
        tube("oak",(x,y,1.65),(x,y,1.708),.54,32)
        tube("structure",(x,y,floor+.04),(x,y,1.65),.044,12)
        for angle in (0,math.tau/3,2*math.tau/3):
            dx,dy=math.cos(angle),math.sin(angle)
            tube("structure",(x,y,floor+.025),(x+.31*dx,y+.31*dy,floor+.025),.023,8)
            cx,cy=x+.98*dx,y+.98*dy
            ax,ay=(.235*dx,.235*dy),(-.23*dy,.23*dx)
            L.obox(L.A("ochre"),(cx,cy),ax,ay,0,floor+.417,floor+.466)
            L.obox(L.A("ochre"),(cx+.194*dx,cy+.194*dy),(.03*dx,.03*dy),ay,0,floor+.53,floor+.87)
            for u in (-1,1):
                for v in (-1,1):
                    foot=(cx+u*.82*ax[0]+v*.82*ay[0],cy+u*.82*ax[1]+v*.82*ay[1])
                    tube("structure",(*foot,floor+.019),(*foot,floor+.435),.015,8)
    for x,y,sign in ((11.44,-15.91,-1),(13.30,-14.78,1),(9.91,-9.31,1),(11.2,-11.95,-1)):
        box("slate",x-.39,x+.39,y-.40,y+.40,floor+.085,floor+.39)
        box("taupe",x-.33,x+.33,y-.32,y+.31,floor+.39,floor+.53)
        edge=x+.31*sign
        box("slate",edge-.10,edge+.10,y-.38,y+.38,floor+.32,floor+.97)
        for sy in (-.36,.36):
            box("slate",x-.38,x+.38,y+sy-.065,y+sy+.065,floor+.34,floor+.65)
            for sx in (-.31,.31):
                tube("steel",(x+sx,y+sy*.84,floor+.018),(x+sx,y+sy*.84,floor+.11),.023,8)
    return removed


def carpet_pattern():
    material=bpy.data.materials["Lawson r04 commons_carpet"]
    nt=material.node_tree
    shader=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    for link in list(shader.inputs["Base Color"].links):
        nt.links.remove(link)
    tc=nt.nodes.new("ShaderNodeTexCoord")
    xy=nt.nodes.new("ShaderNodeVectorMath")
    xy.operation="MULTIPLY"
    xy.inputs[1].default_value=(1,1,0)
    nt.links.new(tc.outputs["Object"],xy.inputs[0])
    pattern=nt.nodes.new("ShaderNodeTexVoronoi")
    pattern.voronoi_dimensions="2D"
    pattern.inputs["Scale"].default_value=2.95
    pattern.inputs["Randomness"].default_value=.37
    nt.links.new(xy.outputs[0],pattern.inputs["Vector"])
    ramp=nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation="LINEAR"
    colors=((.19,(.038,.052,.078,1)),(.40,(.065,.076,.105,1)),(.44,(.16,.149,.112,1)),(.50,(.11,.121,.116,1)))
    for i,(offset,rgba) in enumerate(colors):
        element=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(offset)
        element.position=offset
        element.color=rgba
    nt.links.new(pattern.outputs["Distance"],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],shader.inputs["Base Color"])


def build(coll, root, cut_slab, report):
    debris=[]
    for ob in list(coll.all_objects):
        name=ob.name
        if name.startswith("LWSN_Stair_Flight") or (name.startswith("LWSN_R3_Stair_") and name.endswith(("_1","_3"))):
            debris.append(name)
            bpy.data.objects.remove(ob,do_unlink=True)
    bpy.context.view_layer.update()
    for level in (2,3):
        floor=coll.all_objects[f"LWSN_R8_Floor_{level}_GIS_Outline_Slab"]
        for key,config in STAIRS.items():
            cut_core(floor,config,f"F{level} {key} enclosed stair well per Purdue upper-floor plans",cut_slab)
    L.ACC.clear()
    removed=furniture(coll)
    for config in STAIRS.values():
        stair_flights(config)
    data_center(coll)
    carpet_pattern()
    swatches={
        "structure":((.055,.06,.071),.6,.35),"stair":((.38,.40,.405),.79,0),
        "nosing":((.075,.084,.09),.64,0),"white":((.63,.59,.51),.82,0),
        "rack":((.038,.049,.055),.45,.45),"rackface":((.067,.078,.09),.52,.59),
        "steel":((.52,.56,.59),.35,.7),"oak":((.53,.34,.156),.46,0),
        "ochre":((.38,.165,.062),.58,0),"slate":((.13,.23,.31),.76,0),
        "taupe":((.31,.30,.28),.76,0),
    }
    mats={key:L.mat_plain("Lawson r05 "+key,rgb,rough,metal) for key,(rgb,rough,metal) in swatches.items()}
    mats["status"]=L.mat_emit("Lawson r05 data status LED",(.09,.50,.74),.8)
    mats["serverglass"]=L.mat_glass("Lawson r05 data center glass",(.73,.81,.87),(.72,.75,.78),.15,.052)
    mats["clear"]=bpy.data.materials["Lawson r04 clear frameless glass"]
    report["r05_meshes"]=[ob.name for ob in L.flush(coll,root,mats,prefix="LWSN_R05_")]
    report["r05_old_stair_and_furniture_removed"]=debris+removed
    for name,config in STAIRS.items():
        for level in (2,3):
            z=LEVELS[level-2]+3.15
            for s in (1.0,config[3]-.72):
                xy=frame(config,s,config[4]/2)
                light(coll,root,f"LWSN_R05_{name}_F{level}_{s}",(*xy,z),145,(.92,.95,1),1.15)
    for y in (-12.7,-9.8,-6.9):
        light(coll,root,f"LWSN_R05_DataCenter_{y}",(-2.69,y,8.38),125,(.72,.89,1),1.2)
    report["r05_enclosed_above_grade_stair_frames"]=STAIRS

"""AGAD 1908 structure and current administrative interior.

Datums, named interior zones and plan references are recorded in interior_sources.md.
Geometry is in the original asset-local east/north frame.
"""
import math
from collections import defaultdict

import bmesh
import bpy
from mathutils import Vector

def build(asset, kit, ring, upper_ring, offset_ring, boolean):
    root=asset.root
    output=asset.col
    groups={}
    components=defaultdict(lambda:([],[]))

    def material(name, rgb, rough=.67, metal=0, emission=0, transmission=0):
        mat=kit.mat_plain("AGAD Interior "+name,rgb,rough,metal)
        shader=mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Emission Color"].default_value=(*rgb,1)
        shader.inputs["Emission Strength"].default_value=emission
        shader.inputs["Transmission Weight"].default_value=transmission
        return mat

    cream=material("Warm cream plaster",(.68,.63,.52))
    trim=material("Stained oak trim",(.13,.061,.027),.44)
    walnut=material("Muted walnut",(.15,.071,.032),.40)
    linen=material("Light commercial upholstery",(.48,.47,.42),.82)
    navy=material("Charcoal blue upholstery",(.055,.072,.095),.75)
    gold=material("Aged gold textile",(.43,.27,.065),.69)
    tile=material("Warm terrazzo",(.38,.34,.278),.43)
    carpet=material("Taupe carpet",(.113,.105,.092),.87)
    grid=material("Acoustic ceiling T-bars",(.50,.48,.43),.73)
    white=material("Chalk ceiling tiles",(.79,.77,.73),.82)
    slate=material("Slate stair treads",(.084,.086,.094),.63)
    metal=material("Bronzed ironwork",(.07,.067,.06),.39,.68)
    brass=material("Dark plaque bronze",(.36,.23,.105),.39,.72)
    diffuse=material("Warm lit troffer",(.99,.91,.79),.40,emission=2.1)
    concrete=material("Clay and concrete slabs",(.22,.202,.176))
    glass=material("Door glass",(.955,.979,.991),.045,transmission=1)
    back=material("Blue-gray cabinet enamel",(.21,.24,.27),.44)
    paper=material("Paper and drawings",(.72,.70,.64),.72)
    for mat,strength,scale in ((tile,.22,34),(carpet,.24,57),(slate,.16,27)):
        nodes=mat.node_tree.nodes
        noise=nodes.new("ShaderNodeTexNoise")
        coord=nodes.new("ShaderNodeTexCoord")
        noise.inputs["Scale"].default_value=scale
        bump=nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value=strength
        bump.inputs["Distance"].default_value=.015
        links=mat.node_tree.links
        links.new(coord.outputs["Object"],noise.inputs["Vector"])
        links.new(noise.outputs["Fac"],bump.inputs["Height"])
        links.new(bump.outputs["Normal"],nodes.get("Principled BSDF").inputs["Normal"])

    def category(name):
        col=bpy.data.collections.new(name)
        output.children.link(col)
        groups[name]=col
        return col

    col=category("AGAD B raised basement and terrace")

    def obj(name,vertices,faces,mat):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(vertices,[],faces)
        mesh.update()
        mesh.materials.append(mat)
        ob=bpy.data.objects.new(name,mesh)
        col.objects.link(ob)
        ob.parent=root
        return ob

    def add_part(name,vertices,faces,mat):
        vv,ff=components[col,name,mat]
        n=len(vv)
        vv.extend(vertices)
        ff.extend(tuple(n+i for i in face) for face in faces)

    cube_faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    def box(name,x0,x1,y0,y1,z0,z1,mat):
        if x1<=x0 or y1<=y0 or z1<=z0:
            return
        add_part(name,[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],
                 cube_faces,mat)

    def rod(name,p,q,w,mat):
        aa,bb=Vector(p),Vector(q)
        tangent=bb-aa
        orient=Vector((0,0,1)).rotation_difference(tangent)
        corner=[orient@Vector((x*w/2,y*w/2,0)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        add_part(name,[tuple(p+offset) for p in (aa,bb) for offset in corner],cube_faces,mat)

    def cylinder(name,x,y,z,r,h,mat,r2=None,count=32):
        vertices=[(x+rr*math.cos(i*math.tau/count),y+rr*math.sin(i*math.tau/count),zz)
                  for zz,rr in ((z,r),(z+h,r if r2 is None else r2)) for i in range(count)]
        faces=[tuple(range(count-1,-1,-1)),tuple(range(count,count*2))]
        faces.extend((i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count))
        add_part(name,vertices,faces,mat)

    def light(name,x,y,z,w,power):
        data=bpy.data.lights.new(name,"AREA")
        data.shape="RECTANGLE"
        data.size=w
        data.size_y=w*.55
        data.energy=power
        data.color=(1,.93,.82)
        ob=bpy.data.objects.new(name,data)
        col.objects.link(ob)
        ob.parent=root
        ob.location=(x,y,z)

    cavities=[(24.48,29.36,2.09,6.72),(-34.31,-29.56,4.27,7.64),(-4.61,-.78,-3.69,1.85),
              (14.22,17.66,-8.48,-4.02)]
    vestibule=(-5.62,.46,12.03,14.85)

    def slab(name,outside,z0,z1,mat,holes=()):
        bm=kit.bm_prism(bmesh.new(),outside,z0,z1)
        shell=asset.add_mesh(name,bm,[mat])
        output.objects.unlink(shell)
        col.objects.link(shell)
        for x0,x1,y0,y1 in holes:
            cut=kit.bm_prism(bmesh.new(),[(x0,y0),(x0,y1),(x1,y1),(x1,y0)],z0-.13,z1+.13)
            boolean(shell,cut,name=name+" pocket")
        assert shell.data.polygons, name
        return shell

    # Keep floor plates behind their relevant exterior window datums. The 
    # two occupied upper slabs have open stair cores and a separate elevator shaft.
    outline=offset_ring(upper_ring,-.46)
    low=offset_ring(ring,-.40)
    slab("B lower-level walking surface",low,.013,.025,tile)
    for idx,z in enumerate((2.5,7.53,12.48),1):
        col=category("AGAD "+("F01 administration and advising","F02 extension and ceremonial room","F03 storage attic")[idx-1])
        holes=cavities+([vestibule] if idx==1 else [])
        if idx==3:
            holes=[cavities[2]]
        slab("AGAD floor %02d structural slab"%idx,outline,z-.28,z,concrete,holes)
        slab("AGAD floor %02d finish"%idx,outline,z,z+.008,tile if idx==3 else carpet,holes)

    # Alignment of the north/south bearing walls follows the registered Sanborn axis.
    def corridor_wall(name,start,end,z,ceiling,doors=(),width=.15):
        x0,y0=start
        x1,y1=end
        a=Vector((x0,y0));b=Vector((x1,y1))
        d=(b-a).normalized()
        n=Vector((-d.y,d.x))
        span=(b-a).length
        def piece(lo,hi,low,high,mat=cream,half=None):
            if hi-lo<.005 or high-low<.005:
                return
            h=(width/2 if half is None else half)
            p=[a+d*u+n*r for u,r in ((lo,-h),(hi,-h),(hi,h),(lo,h))]
            add_part(name,[(x,y,zv) for zv in (low,high) for x,y in p],cube_faces,mat)
        cursor=0
        for c,gap,openleaf in sorted(doors):
            start=max(0,c-gap/2)
            end=min(span,c+gap/2)
            piece(cursor,start,z,ceiling)
            piece(cursor,start,z+.08,z+.20,trim,width/2+.012)
            piece(start,end,z+2.19,ceiling)
            if openleaf:
                center=a+d*(start+.043)
                face=center+n*.82
                rod("Open oak suite door",(center.x,center.y,z+.04),(face.x,face.y,z+.04),.044,trim)
                p=[center+dn for dn in (-d*.023,n*.82-d*.023,n*.82+d*.023,d*.023)]
                add_part("Open oak suite door",[(x,y,h) for h in (z+.025,z+2.12) for x,y in p],cube_faces,trim)
            else:
                piece(start+.043,end-.043,z+.025,z+2.12,trim,.027)
            piece(start-.04,start+.04,z,z+2.19,trim,width/2+.022)
            piece(end-.04,end+.04,z,z+2.19,trim,width/2+.022)
            piece(start-.04,end+.04,z+2.13,z+2.19,trim,width/2+.022)
            cursor=end
        piece(cursor,span,z,ceiling)
        piece(cursor,span,z+.08,z+.20,trim,width/2+.012)

    steps=(
        ("East iron and slate stair",24.56,28.86,2.10,6.68),
        ("Middle iron and slate stair",-4.59,-.82,-3.65,1.82),
        ("West iron and slate stair",-33.92,-29.62,4.29,7.62),
    )

    def dogleg(name,x0,x1,y0,y1,levels):
        span=y1-y0
        width=x1-x0
        for z0,z1 in zip(levels,levels[1:]):
            half=(z1-z0)/2
            run=span-.97
            for leg in range(2):
                start=x0+width*leg/2+.10
                end=start+width/2-.20
                base=z0+leg*half
                count=max(5,round(half/.181))
                for i in range(count):
                    t=i/count
                    y=(y0+.49+t*run if leg==0 else y1-.49-(i+1)*run/count)
                    ht=base+(i+1)*half/count
                    box(name+" closed risers",start,end,y,y+run/count,ht-half/count-.095,ht,slate)
                    box(name+" bullnose tread",start-.014,end+.014,y-.02,y+.028,ht-.027,ht,slate)
                    if i%2==0:
                        rail_x=end-.07 if leg==0 else start+.07
                        rod(name+" iron balusters",(rail_x,y,ht),(rail_x,y,ht+.91),.026,metal)
                rail_x=end-.07 if leg==0 else start+.07
                start_y=y0+.49 if leg==0 else y1-.49
                end_y=y1-.49 if leg==0 else y0+.49
                rod(name+" inclined iron stringers",(start,start_y,base-.06),(start,end_y,base+half-.06),.10,metal)
                rod(name+" inclined oak handrail",(rail_x,start_y,base+.93),(rail_x,end_y,base+half+.93),.048,trim)
            box(name+" central landing",x0+.07,x1-.07,y1-.49,y1-.020,z0+half-.15,z0+half,slate)
            box(name+" floor landing",x0+.07,x1-.07,y0+.02,y0+.49,z1-.15,z1,slate)

    def table(name,x,y,z,w,d,mat=walnut):
        box(name,x-w/2,x+w/2,y-d/2,y+d/2,z+.718,z+.778,mat)
        for dx in (-w/2+.14,w/2-.14):
            for dy in (-d/2+.12,d/2-.12):
                box(name,x+dx-.045,x+dx+.045,y+dy-.044,y+dy+.044,z,z+.737,metal)

    def chair(name,x,y,z,mat=navy,face=1,w=.50):
        box(name,x-w/2,x+w/2,y-.23,y+.23,z+.409,z+.487,mat)
        yf=y+face*.19
        box(name,x-w/2+.027,x+w/2-.027,yf-.032,yf+.032,z+.48,z+.92,mat)
        for dx in (-w/2+.07,w/2-.07):
            for dy in (-.15,.15):
                rod(name,(x+dx,y+dy,z),(x+dx,y+dy,z+.44),.035,metal)

    def workstation(x,y,z,variation=0):
        table("Office stained oak desk",x,y,z,1.53,.71)
        chair("Task chair",x,y-.65,z)
        box("Drawer unit",x+.30,x+.67,y-.26,y+.28,z+.066,z+.705,walnut)
        box("Monitor black frame",x-.31,x+.22,y+.18,y+.24,z+.914,z+1.28,metal)
        box("Monitor screen",x-.28,x+.19,y+.174,y+.181,z+.948,z+1.25,back)
        box("Monitor stand",x-.12,x+.03,y+.14,y+.24,z+.778,z+.96,metal)
        box("Documents and keyboard",x-.56,x-.26,y-.23,y+.043,z+.778,z+.792,paper)
        k=x+1.22 if variation==0 else x-1.23
        box("Office cabinet",k-.31,k+.31,y+.37,y+.73,z+.07,z+1.34,walnut)
        for dz in (.316,.61,.91,1.20):
            box("Office cabinet brass pulls",k-.103,k+.103,y+.34,y+.375,z+dz,z+dz+.036,brass)

    def troffer(x,y,z,power=110):
        box("2x4 acoustic-grid troffers",x-.605,x+.605,y-.302,y+.302,z-.044,z-.006,grid)
        box("2x4 recessed diffuser",x-.559,x+.559,y-.278,y+.278,z-.049,z-.042,diffuse)
        light("Warm-neutral troffer light",x,y,z-.067,1.12,power)

    for foot,ceil,name in ((.025,2.18,"AGAD B raised basement and terrace"),
                           (2.51,6.74,"AGAD F01 administration and advising"),
                           (7.54,11.64,"AGAD F02 extension and ceremonial room")):
        col=groups[name]
        # 1951 axis with a cross-lobby opening and three office/egress runs.
        for label,(x0,y0),(x1,y1) in [
            ("North main bearing corridor",(-29.60,7.46),(-5.70,7.05)),
            ("North main bearing corridor",(.43,6.98),(24.43,6.28)),
            ("South main bearing corridor",(-29.60,4.24),(-27.00,4.20)),
            ("South main bearing corridor",(-23.62,4.18),(-5.70,3.83)),
            ("South main bearing corridor",(.43,3.84),(17.53,3.44)),
            ("South main bearing corridor",(21.19,3.37),(24.42,3.30)),
            ("West wing bearing corridor",(-26.82,4.15),(-27.10,-9.20)),
            ("West wing bearing corridor",(-23.62,4.14),(-23.94,-9.20)),
            ("East wing bearing corridor",(17.61,3.38),(17.18,-24.92)),
            ("East wing bearing corridor",(21.23,3.32),(20.79,-24.96)),
        ]:
            if foot==2.51 and label=="North main bearing corridor" and x0<0:
                x0,y0=-18.23,7.27
            length=math.hypot(x1-x0,y1-y0)
            ds=[(float(i),.95,((idx%4)==0)) for idx,i in enumerate(range(3,math.ceil(length)-2,5))]
            corridor_wall(label,(x0,y0),(x1,y1),foot,ceil,ds)
        for x,y0,y1 in [(-29.29,7.50,16.08),(-24.70,7.40,16.02),(-19.55,7.38,15.86),
                       (-12.95,7.18,14.01),(-7.57,7.03,13.99),(3.60,7.02,13.50),
                       (8.68,6.79,13.43),(15.54,6.64,14.78),(21.17,6.44,14.60)]:
            if foot==2.51 and x in (-29.29,-24.70,-19.55,21.17):
                continue
            corridor_wall("Pier-aligned office partitions",(x,y0),(x,y1),foot,ceil)
        for y in (-3.82,-8.80,-14.37,-19.28):
            corridor_wall("East wing transverse division",(21.28,y),(28.20,y-.13),foot,ceil)
            corridor_wall("East wing transverse division",(11.28,y),(17.40,y-.13),foot,ceil)
        for y in (-.13,-5.31):
            corridor_wall("West wing transverse division",(-33.46,y),(-26.96,y-.10),foot,ceil)
            corridor_wall("West wing transverse division",(-23.80,y),(-17.35,y-.12),foot,ceil)
        for x in (-22.98,-15.85,-10.31,4.37,10.62):
            corridor_wall("Courtyard-facing office division",(x,-2.92),(x,3.73),foot,ceil)
        for x in (-23.8,-18.8,-13.8,-8.8,4.6,9.6,14.6,19.6):
            box("Main corridor acoustic ceiling",x-2.5,x+2.50,4.31,6.59,ceil,ceil+.077,white)
            troffer(x,5.41,ceil,88 if foot<.2 else 120)
        for ix in range(45):
            x=-28.3+ix*1.21
            box("Acoustic ceiling longitudinal grid",x-.011,x+.011,4.31,6.59,ceil-.014,ceil,grid)
        for x,y in ((-25.25,-5.4),(-25.25,.1),(19.52,-20.5),(19.52,-14.0),(19.52,-9.2),(19.52,-4.0),(19.52,.3)):
            box("Wing corridor acoustic ceiling",x-1.47,x+1.47,y-2.19,y+2.19,ceil,ceil+.08,white)
            troffer(x,y,ceil,100)
        for x,y in ((-30.0,11.15),(-24.0,11.18),(-19,11.24),(-13.15,10.8),(-9.65,10.2),(6.1,10.2),(11.2,10.15),
                    (17.8,11.0),(23.25,10.8),(-29.75,-2.16),(-20.45,-3.1),(-13.5,-1.23),(6.95,-.68),
                    (14.40,-11.8),(15.0,-17.65),(14.1,-22.50),(24.4,-22.35),(24.17,-17.6),(24.0,-12.2),(25.0,-6.2)):
            if foot==2.51 and (x<-16 and y>8 or x>14 and y>8):
                continue
            workstation(x,y,foot,int(x)%2)
            box("Office acoustic ceiling panels",x-1.91,x+1.91,y-1.4,y+1.4,ceil,ceil+.056,white)
            troffer(x,y,ceil,84)
        for x,y in [(-16.33,5.62),(9.24,6.78),(-8.41,3.77)]:
            box("Recessed cabinet face",x-.27,x+.27,y-.049,y+.049,foot+.54,foot+1.48,back)
        for xx,yy in ((-25.04,-9.02),(19.70,-23.98),(-3.20,-2.92)):
            box("Corridor ceiling exit sign",xx-.24,xx+.24,yy-.07,yy+.07,ceil-.31,ceil-.12,metal)
        for x,j in ((-9.72,0),(-8.62,1),(-7.66,2)):
            box("West core restroom privacy partition",x-.028,x+.028,-2.67,-.33,foot+.20,foot+2.03,back)
            cylinder("Lavatory vitreous fixtures",x+.32,-2.12,foot+.12,.23,.27,white)
        box("East elevator surrounding masonry",14.19,17.72,-8.47,-8.27,foot,ceil,cream)
        box("East elevator jamb",14.19,14.40,-8.47,-4.03,foot,ceil,cream)
        box("East elevator jamb",17.48,17.72,-8.47,-4.03,foot,ceil,cream)
        box("East elevator metal panel",15.02,16.93,-4.09,-4.02,foot+.03,foot+2.24,metal)
        box("East elevator central meeting seam",15.955,15.977,-4.011,-3.994,foot+.032,foot+2.24,slate)
        box("East elevator call plate",17.09,17.24,-4.032,-4.015,foot+.98,foot+1.25,brass)

    col=category("AGAD Vertical circulation and formal entry")
    for label,x0,x1,y0,y1 in steps:
        levels=[.025,2.50,7.53]+([12.48] if label.startswith("Middle") else [])
        dogleg(label,x0,x1,y0,y1,levels)
    box("North limestone vestibule landing",-4.39,.33,13.52,14.57,1.47,1.67,tile)
    for i in range(4):
        y=13.53-(i+1)*.336
        z=1.67+(i+1)*.2075
        box("Four formal vestibule risers",-4.39,.33,y,y+.336,1.47,z,tile)
        box("Four limestone tread nosings",-4.39,.33,y-.018,y+.056,z-.026,z,tile)
    box("North upper landing",-4.39,.33,11.96,12.19,2.24,2.505,tile)
    for x in (-4.21,.17):
        rod("Formal entry brass handrail",(x,13.46,2.59),(x,12.17,3.41),.040,brass)
    for x in (-4.39,-3.49,-2.44,-1.54,-.57,.33):
        box("North inner bronze glazed assembly frames",x-.045,x+.045,11.92,12.00,2.52,5.45,metal)
    for z in (2.56,3.55,4.62,5.40):
        box("North inner bronze glazed assembly rails",-4.39,.33,11.92,12.00,z-.038,z+.038,metal)
    box("North internal vestibule vision glass",-4.37,.31,11.963,11.970,2.53,5.42,glass)
    box("Lobby limestone inset",-5.68,.36,3.52,12.14,2.514,2.532,tile)
    box("Formal entry ceiling",-5.68,.47,3.5,14.38,6.74,6.80,white)
    for y in (4.64,7.46,10.65,13.50):
        troffer(-2.11,y,6.73,122)
    for y in (5.25,6.62,7.97,9.29,10.57):
        for x in (-5.62,.35):
            box("Oak portrait gallery frames",x-.036,x+.036,y-.33,y+.33,3.87,4.76,trim)
            box("Portrait mount",x-.041,x+.041,y-.28,y+.28,3.93,4.70,paper)
            box("Archival portrait silhouette mount",x-.043,x+.043,y-.197,y+.197,4.00,4.59,back)
            box("Bronze title strip",x-.048,x+.048,y-.15,y+.15,3.91,3.97,brass)
    box("Hovde Award bronze plaque",-5.61,-5.55,8.79,9.59,3.91,4.67,brass)
    for z in (4.03,4.13,4.23,4.40,4.53):
        box("Plaque incised typography rows",-5.549,-5.545,8.94,9.43,z,z+.018,trim)
    box("East entry vestibule warm terrazzo",24.66,28.87,2.47,6.39,.027,.057,tile)
    for y in (2.59,3.45,4.47,5.43,6.25):
        box("East inner bronze vestibule stile",26.16,26.23,y-.037,y+.037,.056,4.42,metal)
    for z in (.088,1.10,2.13,3.39,4.36):
        box("East inner bronze vestibule rail",26.16,26.23,2.71,6.27,z-.039,z+.039,metal)
    box("East vestibule interior glazing",26.182,26.19,2.63,6.27,.06,4.4,glass)
    for y in (3.54,5.51):
        cylinder("East entrance can lights",27.78,y,4.77,.103,.039,diffuse)
        light("East entrance downlight",27.78,y,4.75,.30,50)

    col=category("AGAD Named administrative and ceremonial spaces")
    z=7.54
    slab("North ceremonial room walnut flooring",[(-7.32,7.04),(-7.32,13.93),(3.36,13.85),(3.36,7.04)],z+.003,z+.025,walnut)
    box("North arch room high plaster ceiling",-7.36,3.34,7.09,14.13,12.03,12.11,white)
    corridor_wall("North ceremonial room partition",(-7.35,7.08),(3.34,7.08),z,12.05,[(4.65,1.61,True)])
    for xa,xb in ((-7.37,-6.97),(3.0,3.37)):
        box("Ceremonial dark chair rail",xa,xb,7.13,14.10,z+.976,z+1.05,trim)
    cx,cy=-1.98,10.72
    outline_ct=[(cx+2.42*math.cos(i*math.tau/48),cy+1.13*math.sin(i*math.tau/48)) for i in range(48)]
    slab("Long oval walnut conference table",list(reversed(outline_ct)),z+.725,z+.785,walnut)
    for x in (cx-1.38,cx+1.38):
        cylinder("Conference pedestal",x,cy,z+.035,.30,.72,metal)
    for i in range(7):
        x=cx-2.06+i*.69
        chair("Ceremonial chair",x,cy-1.35,z,navy,-1,.59)
        chair("Ceremonial chair",x,cy+1.35,z,navy,1,.59)
        box("Conference pale folios",x-.19,x+.14,cy-.34,cy-.06,z+.786,z+.809,paper)
    cylinder("Contemporary saucer pendant stem",cx,cy,10.53,.033,1.45,metal)
    cylinder("Contemporary white saucer pendant",cx,cy,10.37,.32,.13,diffuse,.20)
    light("North arch room pendant",cx,cy,10.34,.48,350)
    for x,y in ((-5.44,8.7),(1.71,8.7),(-4.76,12.02),(.87,12.02)):
        light("North arch room indirect fill",x,y,11.91,1.3,130)
    box("Ceremonial room built-in credenza",-6.72,-4.20,12.44,13.02,z+.07,z+.82,walnut)

    z=2.51
    # Hageman advising hall occupies the documented NW pavilion continuous zone.
    box("Hageman advising reception counter",-29.79,-25.09,8.13,9.19,z,z+1.10,walnut)
    box("Hageman pale counter top",-29.87,-24.99,8.07,9.25,z+1.09,z+1.15,tile)
    box("Hageman Old Gold reception accent",-29.79,-25.06,9.21,9.24,z+.23,z+.95,gold)
    for x0,x1 in ((-33.31,-27.70),(-25.84,-18.19)):
        box("Hageman glazed corridor wall",x0,x1,7.49,7.503,z+.07,z+3.55,glass)
    box("Hageman entry glazed transom",-27.70,-25.84,7.49,7.503,z+2.18,z+3.55,glass)
    box("Hageman dark glazed entry header",-27.70,-25.84,7.46,7.53,z+2.11,z+2.18,metal)
    for x in (-33.31,-31.47,-29.58,-27.70,-25.84,-23.96,-22.07,-20.12,-18.19):
        box("Hageman dark glazed partitions",x-.042,x+.042,7.46,7.53,z,z+3.64,metal)
    for x,y in ((-30.41,13.73),(-26.75,12.84),(-23.37,12.96),(-20.11,13.74)):
        table("Advising group study table",x,y,z,1.71,1.00)
        for xo in (-.47,.47):
            chair("Advising lounge seats",x+xo,y-.83,z,navy,-1,.57)
            chair("Advising lounge seats",x+xo,y+.83,z,gold,1,.57)
        troffer(x,y,6.72,145)
    for x in (-31.7,-28.4,-24.9,-21.7):
        box("Hageman ceiling tile lining",x-1.6,x+1.6,8.10,15.48,6.74,6.79,white)
    # Dean's reception and office occupy the opposite pavilion.
    box("Dean suite ebonized reception desk",16.13,20.02,7.98,8.99,z,z+1.11,walnut)
    box("Dean suite honed limestone counter",16.06,20.11,7.92,9.06,z+1.10,z+1.17,tile)
    workstation(24.60,11.63,z)
    workstation(26.46,13.72,z,1)
    table("Dean suite meeting table",20.99,11.9,z,2.25,1.06)
    for x in (20.23,21.00,21.74):
        chair("Dean conference chair",x,11.09,z,navy,-1)
        chair("Dean conference chair",x,12.69,z,navy)
    for x in (17.97,20.93,24.11,26.43):
        box("Executive suite acoustic ceiling",x-1.48,x+1.48,7.91,14.65,6.74,6.80,white)
        troffer(x,11.41,6.71,132)

    col=groups["AGAD F03 storage attic"]
    for x,y in ((-13.25,10.75),(7.41,10.96)):
        box("Attic timber storage partition",x-2.65,x+2.65,y-.074,y+.074,12.49,14.32,trim)
        for yi in (y+.53,y+2.0):
            for dz in (12.78,13.18,13.63):
                box("Attic storage shelving",x-2.02,x+2.02,yi-.29,yi+.29,dz,dz+.055,walnut)
            for i in range(5):
                xx=x-1.65+i*.69
                box("Attic archival storage cartons",xx-.22,xx+.22,yi-.20,yi+.21,12.835,13.116,tile)
        light("Storage utility light",x,y-.8,14.18,.39,55)

    for (collection,name,mat),(vertices,faces) in components.items():
        col=collection
        ob=obj(name,vertices,faces,mat)
        if mat in (navy,gold,linen) and any(word in name.lower() for word in ("chair","seat")):
            mod=ob.modifiers.new("Upholstery edge ease","BEVEL")
            mod.width=.026
            mod.segments=2
    output["AGAD release"]="R03 exterior and interior"
    output["Interior sources"]="Purdue archives; 1951 Sanborn sheet 65 registered to GIS; current exterior glazing photographs"
    output["Placement frame"]="Inherited local metres"
    output["Model limitations"]="Basement upper daylight volume modeled at grade; true subgrade rooms, current exact restricted partitions, and archival-only fit-outs are qualified."

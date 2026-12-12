"""Bailey Hall R05 interior, in the preserved FID 411 local coordinate system."""
from collections import defaultdict
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

def build(asset,kit,walls,foot,plans,upper,roofs,inset):
    meshes=defaultdict(lambda:([],[]))
    groups={}
    root=asset.root
    outer=asset.col
    def zone(name):
        col=bpy.data.collections.new(name)
        outer.children.link(col)
        groups[name]=col
        return col

    def material(name,c,rough=.57,metal=0,emit=0,trans=0):
        m=kit.mat_plain("BALY Interior "+name,c,rough,metal)
        shader=m.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Emission Color"].default_value=(*c,1)
        shader.inputs["Emission Strength"].default_value=emit
        shader.inputs["Transmission Weight"].default_value=trans
        return m

    cream=material("Biscuit painted gypsum",(.58,.52,.40))
    white=material("Acoustic tile",(.71,.70,.67),.85)
    gold=material("Purdue Gold paint",(.47,.34,.09),.71)
    slate=material("Rohrman slate drywall",(.135,.153,.170),.80)
    fabric=material("Oatmeal acoustic panels",(.39,.34,.27),.9)
    tile=material("Cream porcelain and terrazzo",(.52,.46,.36),.39)
    carpet=material("Oatmeal modular carpet",(.24,.19,.14),.83)
    black=material("Charcoal riser deck",(.035,.038,.045),.73)
    glossy=material("Black piano lacquer",(.008,.009,.011),.16)
    brass=material("Amber donor bronze",(.54,.35,.10),.32,.74)
    veneer=material("Dark mahogany veneer",(.12,.044,.026),.48)
    oak=material("Honey oak acoustic doors",(.34,.17,.065),.52)
    aluminum=material("Neutral anodized rail",(.66,.67,.68),.39,.53)
    clear=material("Clear storefront glass",(.95,.98,.98),.037,0,0,1)
    screen=material("Glazing shadow box",(.065,.093,.093),.53)
    lamp=material("Neutral light diffusers",(.94,.93,.88),.44,0,2.1)
    steel=material("Charcoal painted steel",(.065,.065,.075),.44,.55)
    cushion=material("Cream lounge upholstery",(.57,.50,.39),.80)
    umber=material("Brown lounge upholstery",(.19,.105,.059),.79)
    mirror=material("Silver choreography mirror",(.87,.89,.91),.053,.96)
    concrete=material("Structural concrete",(.34,.33,.30),.75)
    paper=material("Ivory archival mounts",(.80,.74,.63))

    def mesh(name,v,f,m,col):
        data=bpy.data.meshes.new(name)
        data.from_pydata(v,[],f)
        data.update()
        data.materials.append(m)
        obj=bpy.data.objects.new(name,data)
        col.objects.link(obj)
        obj.parent=root
        return obj

    col=outer
    faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
    def add(name,v,f,m):
        vertices,polys=meshes[col,name,m]
        n=len(vertices)
        vertices.extend(v)
        polys.extend(tuple(n+j for j in p) for p in f)

    def box(name,x0,x1,y0,y1,z0,z1,m):
        if x1>x0 and y1>y0 and z1>z0:
            add(name,[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],faces,m)

    def prism(name,ring,z0,z1,m):
        n=len(ring)
        vec=[Vector(q) for q in ring]
        if sum(a.x*b.y-a.y*b.x for a,b in zip(vec,vec[1:]+vec[:1]))<0:
            ring=list(reversed(ring))
        fs=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
        fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        return mesh(name,[(x,y,z) for z in (z0,z1) for x,y in ring],fs,m,col)

    def subtract(obj,ring,z0,z1):
        cutter=prism("Temporary BALY aperture",ring,z0,z1,cream)
        bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new("Documented clear interior","BOOLEAN")
        mod.object=cutter
        mod.solver="EXACT"
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
        assert obj.data.polygons,obj.name

    def rect(x0,x1,y0,y1):
        return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]

    # Hollow the inherited solid wing meshes at the documented furring layers,
    # leaving the exterior ring at grade and the structural roof plates intact.
    for wing,o in walls.items():
        poly=plans[wing]
        cavity=inset(poly,[.39]*len(poly))
        subtract(o,cavity,.17,roofs[wing]-.18)
        o.data.materials.append(cream)
        for surface in o.data.polygons:
            p=Vector(surface.center[:2])
            if abs(surface.normal.z)>.2:
                continue
            for a,b in zip(cavity,cavity[1:]+cavity[:1]):
                a,b=Vector(a),Vector(b)
                d=b-a
                t=(p-a).dot(d)/d.length_squared
                if -.001<t<1.001 and (p-a-t*d).length<.006:
                    surface.material_index=len(o.data.materials)-1
                    break
    # Upper south recess volumes behind their new flush windows must also be hollow.
    infill=bpy.data.objects["BALY_SouthRecessInfill"]
    subtract(infill,rect(-1.99,.35,-16.24,-15.76),5.55,8.12)
    subtract(infill,rect(1.465,3.81,-16.24,-16.05),5.55,8.12)
    # Keep the flush window bays visually and physically clear where the retained
    # door recess changes the plan of the inner masonry directly behind the upper wall.
    for x0,x1 in ((-2.72,-1.54),(1.34,2.52),(3.98,5.16)):
        for wall in (walls["MAIN"],infill):
            subtract(wall,rect(x0+.003,x1-.003,-16.82,-15.11),6.36,7.80)
    for w,x0,x1,y0,y1 in (
        ("MAIN",1.03,1.93,-4.88,-3.42),("LR1",1.03,1.93,-4.88,-3.42),
        ("MAIN",1.03,1.93,3.89,4.91),("LR1",1.03,1.93,3.89,4.91),
        ("MAIN",7.43,8.29,-9.23,-8.15),("WELL",7.43,8.29,-9.23,-8.15),
        ("LR1",10.58,11.96,-5.69,-4.93),("WELL",10.58,11.96,-5.69,-4.93)):
        subtract(walls[w],rect(x0,x1,y0,y1),.606,2.81)
    shader=asset.mat("glass").node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=(.88,.95,.94,1)
    shader.inputs["Roughness"].default_value=.052
    shader.inputs["Transmission Weight"].default_value=.96
    shader.inputs["IOR"].default_value=1.49

    def beam(name,p,q,r,m):
        a,b=Vector(p),Vector(q)
        rot=Vector((0,0,1)).rotation_difference(b-a)
        d=[rot@Vector((x*r/2,y*r/2,0)) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        add(name,[tuple(o+c) for o in (a,b) for c in d],faces,m)

    def cylinder(name,x,y,z,r,h,m,n=24):
        vv=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+dz) for dz in (0,h) for i in range(n)]
        ff=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
        ff.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
        add(name,vv,ff,m)

    def light(name,x,y,z,w,p):
        data=bpy.data.lights.new(name,"AREA")
        data.energy=p
        data.shape="RECTANGLE"
        data.size=w
        data.size_y=w*.55
        data.color=(1,.96,.88)
        obj=bpy.data.objects.new(name,data)
        col.objects.link(obj)
        obj.parent=root
        obj.location=(x,y,z)

    def troffer(x,y,z,p=105):
        box("Acoustic tile diffuser",x-.59,x+.59,y-.295,y+.295,z-.039,z-.012,lamp)
        light("Recessed LED light",x,y,z-.057,.71,p)

    def partition(name,axis,k,u0,u1,z,top,gaps=(),mat=cream):
        def panel(a,b,z0,z1,m,th=.125):
            if axis=="x":
                box(name,a,b,k-th/2,k+th/2,z0,z1,m)
            else:
                box(name,k-th/2,k+th/2,a,b,z0,z1,m)
        u=u0
        for a,b in sorted(gaps):
            panel(u,a,z,top,mat)
            panel(u,a,z+.015,z+.115,steel,.14)
            panel(a,b,z+2.16,top,mat)
            panel(a-.029,a+.032,z,z+2.17,aluminum,.157)
            panel(b-.029,b+.032,z,z+2.17,aluminum,.157)
            u=b
        panel(u,u1,z,top,mat)
        panel(u,u1,z+.015,z+.115,steel,.14)

    def office_doors(name,k,y0,y1,z):
        box(name,k-.028,k+.028,y0,y1,z+.03,z+2.14,oak)

    col=zone("BALY structural floors and thresholds")
    outline=list(reversed(foot))
    floor=prism("BALY first-floor structural plate",inset(outline,[.30]*len(outline)),.40,.62,concrete)
    for area in (rect(-2.08,.43,-16.73,-13.47),rect(1.38,3.90,-16.73,-15.75),
                 rect(13.33,14.11,-4.73,-3.68),rect(13.33,14.13,-11.22,-10.12)):
        subtract(floor,area,.37,.66)
    top=prism("BALY second-floor C plate",inset(upper,[.31]*len(upper)),4.78,5.02,concrete)
    for area in (rect(-4.77,.30,12.66,18.44),rect(3.52,7.49,-10.14,-5.61),rect(3.83,6.97,7.88,10.37)):
        subtract(top,area,4.75,5.06)

    def ramp(name,x0,x1,y0,y1,low,high,along_y=True):
        r=rect(x0,x1,y0,y1)
        levels=[low,low,high,high] if along_y else [high,low,low,high]
        add(name,[(x,y,z) for (x,y),z in zip(r,[.17]*4)]+[(x,y,z) for (x,y),z in zip(r,levels)],faces,tile)
    ramp("South entry upward floor transition",-1.99,.35,-15.83,-13.44,.18,.62)
    ramp("Smith east egress threshold transition",12.68,13.97,-4.68,-3.76,.18,.62,False)
    ramp("Mechanical east service threshold transition",12.68,14.0,-11.13,-10.21,.18,.62,False)
    ramp("Loading threshold to equipment storage",1.46,3.80,-16.25,-15.72,.18,.62)
    box("West entrance flush threshold",-11.22,-8.64,6.08,10.09,.60,.622,tile)

    col=zone("BALY Deufel Lobby and Hazleton Stair")
    box("West entrance charcoal mat",-11.14,-8.78,6.18,10.04,.623,.635,black)
    for yy0,yy1 in ((6.40,7.37),(9.02,9.59)):
        box("West vestibule fixed glazed sidelight",-8.754,-8.745,yy0,yy1,.66,2.71,clear)
        for y in (yy0,yy1):
            box("West vestibule aluminum jamb",-8.793,-8.706,y-.035,y+.035,.625,3.68,aluminum)
    box("West vestibule transom vision glass",-8.754,-8.744,6.40,9.59,2.79,3.64,clear)
    for z in (2.73,3.67):
        box("West vestibule transom cross rail",-8.788,-8.716,6.41,9.58,z-.031,z+.031,aluminum)
    for y in (7.37,9.02):
        box("West inner open leaf glass",-8.70,-7.98,y-.006,y+.006,.80,2.69,clear)
        for x in (-8.71,-7.98):
            box("West open leaf stile",x-.036,x+.036,y-.030,y+.030,.64,2.72,aluminum)
        for z in (.72,1.63,2.68):
            box("West leaf cross rails",-8.71,-7.98,y-.028,y+.028,z-.028,z+.028,aluminum)
    box("Lobby porcelain floor",-8.70,3.74,6.07,18.22,.624,.635,tile)
    for x in (-4.55,-1.15):
        box("Painted lobby columns",x-.16,x+.16,9.59,9.91,.632,3.92,cream)
    partition("Reception gold rear wall","x",6.05,-8.63,-2.45,.632,3.92,mat=gold)
    box("Reception welcome monitor",-4.98,-3.96,6.097,6.144,2.31,2.91,glossy)
    for i in range(7):
        a=math.pi*.5*i/7
        b=math.pi*.5*(i+1)/7
        px,py=-3.32,6.62
        basepoly=[(px-r*math.sin(t),py+r*math.cos(t)) for t,r in ((a,1.94),(b,1.94),(b,1.43),(a,1.43))]
        prism("Reception faceted ivory panel",basepoly,.69,1.65,white)
        prism("Reception black toe kick",basepoly,.635,.69,glossy)
        prism("Reception black stone transaction cap",basepoly,1.65,1.69,glossy)
    box("Donor recognition feature wall",.35,.49,12.00,17.0,.634,7.85,veneer)
    for y in (12.47,13.74,15.02,16.31):
        box("Tall brushed donor plaque",.323,.349,y-.31,y+.31,1.35,3.56,brass)
        for i in range(7):
            z=1.59+.235*i
            box("Donor panel inscription rows",.32,.323,y-.22,y+.22,z,z+.016,veneer)
    box("Stewart bust display pedestal",-4.00,-3.30,13.15,13.85,.633,1.77,veneer)
    box("Stewart black granite cap",-4.03,-3.27,13.12,13.88,1.77,1.82,glossy)
    bm=bmesh.new()
    for pos,scale in (((-3.65,13.48,1.99),(.24,.153,.16)),((-3.65,13.48,2.23),(.12,.115,.175))):
        bmesh.ops.create_uvsphere(bm,u_segments=18,v_segments=12,radius=1,
            matrix=Matrix.Translation(pos)@Matrix.Diagonal(Vector((*scale,1))))
    bust=asset.add_mesh("Stewart commemorative bronze bust silhouette",bm,[brass])
    outer.objects.unlink(bust)
    col.objects.link(bust)
    def flight(label,x0,x1,first,last,z0,z1,m=tile):
        for i in range(12):
            a=first+(last-first)*i/12
            b=first+(last-first)*(i+1)/12
            zz=z0+(z1-z0)*(i+1)/12
            box(label+" nosed tread",x0,x1,min(a,b),max(a,b),zz-(z1-z0)/12-.035,zz,m)
            box(label+" edge nosing",x0-.01,x1+.01,min(a,b)-.016,min(a,b)+.039,zz-.025,zz,m)
            mid=(a+b)*.5
            for x in (x0+.055,x1-.055):
                for dy in (-.097,.097):
                    beam(label+" square picket", (x,mid+dy,zz),(x,mid+dy,zz+.925),.019,aluminum)
        for x in (x0+.055,x1-.055):
            beam(label+" continuous stringer",(x,first,z0+.007),(x,last,z1+.007),.09,aluminum)
            beam(label+" handrail",(x,first,z0+.932),(x,last,z1+.932),.041,aluminum)
    flight("Hazleton northbound lower flight",-3.05,-1.55,12.65,16.55,.62,2.82)
    flight("Hazleton southbound upper flight",-1.45,.25,16.55,12.65,2.82,5.02)
    box("Hazleton north half landing",-3.05,.25,16.55,18.10,2.65,2.82,tile)
    box("Hazleton upper bridge landing",-1.52,.34,12.19,12.82,4.80,5.02,tile)
    for y in (16.79,17.02,17.24,17.47,17.70,17.93,18.05):
        beam("Half landing vertical guard picks",(-3.02,y,2.82),(-3.02,y,3.89),.022,aluminum)
    beam("Half landing top rail",(-3.02,16.57,3.89),(-3.02,18.12,3.89),.045,aluminum)
    box("Curtain-wall spandrel backing",-4.67,1.82,18.025,18.057,3.93,6.025,screen)
    box("Lobby acoustic lay-in ceiling",-8.61,3.69,6.06,12.33,3.923,3.987,white)
    for x in (-8.03,-7.42,-6.81,-6.20,-5.59,-4.98,-4.37,-3.76,-3.15,-2.54,-1.93,-1.32,-.71,-.10,.51,1.12,1.73,2.34,2.95,3.56):
        box("Lobby ceiling slender tile seams",x-.007,x+.007,6.072,12.32,3.916,3.923,aluminum)
    for y in (6.69,7.30,7.91,8.52,9.13,9.74,10.35,10.96,11.57,12.18):
        box("Lobby ceiling slender tile seams",-8.60,3.68,y-.007,y+.007,3.916,3.923,aluminum)
    for y in (7.3,9.63,11.38):
        for x in (-6.64,-3.39,.82):
            troffer(x,y,3.925,112)
    for y in (13.65,16.77):
        for x in (-3.69,-.44,1.15):
            troffer(x,y,8.025,180)

    col=zone("BALY Stewart Lounge and history gallery")
    box("Stewart resilient floor",-11.86,-5.54,11.23,18.48,.622,.636,tile)
    partition("Stewart Gold feature wall","y",-5.54,11.25,18.45,.634,3.922,mat=gold)
    partition("Stewart lounge south wall","x",11.26,-11.86,-5.59,.634,3.92,[(-7.39,-5.75)])
    for x in (-10.41,-7.43):
        for y in (14.36,17.43):
            cylinder("Lounge espresso cafe tabletops",x,y,1.365,.49,.048,veneer)
            cylinder("Lounge pedestal",x,y,.65,.047,.72,steel)
            for dx in (-.58,.58):
                box("Cafe seats",x+dx-.21,x+dx+.21,y-.23,y+.23,1.03,1.11,black)
                beam("Cafe stool pedestal",(x+dx,y,.634),(x+dx,y,1.04),.045,steel)
            troffer(x,y,3.923,95)
    for y in (12.51,13.53,14.55,15.58):
        box("Stewart rounded club chair base",-6.68,-5.85,y-.37,y+.37,.67,.83,umber)
        box("Stewart club chair upholstery",-6.67,-5.86,y-.35,y+.35,.85,1.12,cushion)
        box("Stewart club chair back",-5.97,-5.83,y-.35,y+.35,1.11,1.60,cushion)
    box("Coffee table",-7.76,-6.97,13.07,14.28,1.01,1.08,veneer)
    box("Low coffee table base",-7.62,-7.08,13.19,14.13,.64,1.02,veneer)
    box("Lounge beverage vending machine",-11.82,-11.18,11.57,12.48,.64,2.55,black)
    box("Lounge glossy vending front",-11.172,-11.143,11.65,12.39,.93,2.38,glossy)
    box("Gallery corridor carpet",-2.32,.53,-13.43,6.01,.622,.641,carpet)
    for y0,y1,k in ((-3.40,3.70,.55),(-3.40,3.70,-2.35),(-11.8,-8.85,-2.35)):
        inward=1 if k>0 else -1
        a,b=sorted((k,k+inward*.74))
        box("Dark recessed display case back",a,b,y0,y1,.648,2.87,veneer)
        d=k-inward*.018
        for i in range(4):
            z=.90+.50*i
            box("Museum case display edge",d-.05,d+.06,y0+.02,y1-.02,z,z+.032,brass)
            for j in range(max(1,int((y1-y0)/.67))):
                y=y0+.30+j*.66
                box("Mounted performance memorabilia",d-.057,d+.078,y-.118,y+.118,z+.025,z+.32,paper)
        box("Glazed display face",d-.064,d-.057,y0+.05,y1-.05,.92,2.85,clear)
    for y in (-11.16,-7.45,-3.77,0,3.64):
        box("History corridor lay-in ceiling",-2.34,.54,y-1.85,y+1.85,3.552,3.62,white)
        troffer(-.94,y,3.556,115)
    partition("South vestibule wall","x",-13.20,-2.05,.43,.62,3.55,[(-1.73,.17)])
    box("South egress exit sign",-1.30,-.20,-13.16,-13.12,2.90,3.06,lamp)

    def piano(x,y,z,upright=False):
        if upright:
            box("Upright piano lacquer",x-.80,x+.80,y-.24,y+.19,z+.05,z+1.33,glossy)
        else:
            outline=[(x-.75,y-.65),(x+.75,y-.65),(x+.75,y+.55),(x+.51,y+1.08),
                     (x+.13,y+1.37),(x-.31,y+1.39),(x-.60,y+1.18),(x-.74,y+.75)]
            prism("Black grand piano case",outline,z+.59,z+1.06,glossy)
            prism("Grand piano hinged lid",outline,z+1.061,z+1.111,glossy)
            for dx,dy in ((-.59,-.42),(.60,-.42),(-.11,1.11)):
                cylinder("Piano tapered lacquer legs",x+dx,y+dy,z+.09,.055,.53,glossy)
        box("Piano key bed",x-.72,x+.72,y-.75,y-.59,z+.72,z+.758,white)
        for j in range(45):
            xx=x-.70+j*.031
            box("Piano key spacing",xx,xx+.003,y-.748,y-.597,z+.755,z+.764,glossy)
        for i in range(30):
            xx=x-.67+i*.043
            box("Piano black keys",xx,xx+.016,y-.662,y-.597,z+.758,z+.783,glossy)
        box("Piano black bench",x-.42,x+.42,y-1.19,y-.87,z+.46,z+.51,glossy)
        for dx in (-.32,.32):
            beam("Piano bench legs",(x+dx,y-1.02,z),(x+dx,y-1.02,z+.47),.045,glossy)

    for room,x0,x1,y0,y1,ceil,pianox,pianoy,paint in (
        ("117 Smith High-Bay Rehearsal",1.55,13.61,-5.10,5.55,6.65,7.8,2.50,cream),
        ("118 Linda Rohrman Rehearsal",-11.89,-3.15,-5.05,5.55,4.58,-6.8,-2.8,slate),
        ("128A Luhman Handbell Rehearsal",-11.89,-2.97,-16.30,-8.85,4.56,-8.36,-13.89,cream),
        ("128 Small Rehearsal",-11.85,-5.49,-8.63,-5.32,4.55,-8.6,-6.28,cream)):
        col=zone("BALY "+room)
        box("Resilient rehearsal floor",x0,x1,y0,y1,.622,.639,tile)
        box("Rehearsal acoustic ceiling",x0,x1,y0,y1,ceil,ceil+.079,white)
        if room.startswith("117"):
            partition("Smith west acoustic wall","y",x0,y0,y1,.637,ceil,[(-4.87,-3.43),(3.90,4.90)],paint)
        else:
            door=(y1-1.60,y1-.46)
            partition("Rehearsal corridor acoustic wall","y",x1,y0,y1,.637,ceil,[door],paint)
        partition("Rehearsal north acoustic wall","x",y1,x0,x1,.637,ceil,mat=paint)
        if room[:3] in ("117","118"):
            partition("Rehearsal south acoustic wall","x",y0,x0,x1,.637,ceil,mat=paint)
        count=max(3,int((x1-x0)/1.98))
        for i in range(count):
            x=x0+(i+1)*(x1-x0)/(count+1)
            for y in (y0+.09,y1-.09):
                box("Fabric-wrapped tall acoustic panel",x-.59,x+.59,y-.033,y+.033,ceil-2.7,ceil-.32,fabric)
        for x in (x0+1.68,(x0+x1)*.5,x1-1.67):
            for y in (y0+.85,(y0+y1)*.5,y1-.83):
                troffer(x,y,ceil,150)
        piano(pianox,pianoy,.638,room.startswith("128 Small"))
        if room.startswith(("117","118")):
            if room.startswith("117"):
                a,b,sgn=10.18,13.25,1
                steps=4
            else:
                a,b,sgn=-11.54,-8.82,-1
                steps=3
                box("Rohrman choreography mirror",x1-.084,x1-.065,y0+.50,y1-.70,1.00,3.27,mirror)
                box("Rohrman mirror bottom rail",x1-.094,x1-.06,y0+.50,y1-.70,.977,1.02,aluminum)
            for j in range(steps):
                xx=a+(b-a)*j/steps if sgn==1 else a
                xx1=b if sgn==1 else b-(b-a)*j/steps
                for lo,hi,inset_y in ((-4.07,-1.63,.18),(-1.63,1.59,0),(1.59,4.13,.18)):
                    box("Three-segment choral riser tiers",xx+inset_y*sgn,xx1,lo+.085,hi-.085,.637,.637+.188*(j+1),black)
            for j in range(8):
                x=x0+1.03+j*.43
                for i in range(8):
                    z=.832+i*.365
                    box("Open white choir cubbies",x-.171,x+.20,y1-.555,y1-.02,z,z+.025,white)
                box("Cubbies ivory divider",x-.184,x-.151,y1-.555,y1-.02,.814,3.53,white)
            box("Gold rehearsal cubby backing",x0+.845,x0+4.30,y1-.13,y1-.081,.812,3.54,gold)
        if room.startswith("128A"):
            for x,y in ((-10.20,-14.92),(-7.24,-14.92),(-4.29,-14.92),(-4.29,-12.25),(-10.20,-12.25)):
                box("Black draped handbell table",x-1.14,x+1.14,y-.40,y+.40,.68,1.41,black)
                for j in range(8):
                    xx=x-.91+.26*j
                    cylinder("Bronze handbell",xx,y,1.41,.071,.084,brass,16)
                    cylinder("Handbell black handle",xx,y,1.492,.018,.039,steel,12)

    col=zone("BALY support rooms and south stair")
    partition("Sound lock east wall","y",-3.15,-8.72,-5.20,.628,3.55,[(-7.65,-6.56)])
    partition("Restroom corridor inner wall","y",3.1,10.50,18.53,.627,3.55,[(11.62,12.60),(15.87,16.83)])
    partition("Restroom dividing wall","x",14.66,3.15,7.44,.627,3.55)
    for y in (12.40,16.60):
        for x in (5.13,6.28):
            box("Restroom toilet cubicle",x-.019,x+.019,y-.47,y+.76,.85,2.42,slate)
            cylinder("Sanitary fixture",x+.38,y+.23,.68,.24,.29,white)
        box("Washroom double vanity",3.74,5.03,y-.77,y-.33,1.28,1.46,tile)
    for z in (.62,5.02):
        box("Lee elevator shaft north enclosure",3.85,6.94,10.21,10.35,z,z+3.29,cream)
        box("Lee elevator shaft south enclosure",3.85,6.94,7.90,8.02,z,z+3.29,cream)
        box("Lee elevator closed brushed cabin doors",3.84,3.90,8.38,9.88,z+.014,z+2.18,aluminum)
        box("Elevator center door split",3.832,3.842,9.119,9.137,z+.024,z+2.14,steel)
    partition("Electrical and plumbing divider","x",-9.72,8.06,13.59,.628,4.74,[(10.59,11.96)])
    for y in (-14.25,-12.57,-10.69,-8.68):
        box("Equipment room storage cabinet",11.98,12.58,y-.42,y+.42,.633,2.63,slate)
    for y in (-14.81,-13.56,-12.42):
        for z in (1.05,1.79,2.53):
            box("Equipment storage rack",4.4,8.81,y-.23,y+.23,z,z+.077,steel)
    flight("South protected lower stair",3.64,5.40,-9.72,-6.15,.62,2.82,concrete)
    flight("South protected upper stair",5.57,7.36,-6.15,-9.72,2.82,5.02,concrete)
    box("South half landing",3.63,7.38,-6.17,-5.67,2.67,2.82,tile)
    box("South upper exit landing",3.62,7.39,-10.19,-9.70,4.88,5.02,tile)

    col=zone("BALY second-floor office, practice and library zones")
    box("Second-floor central carpet",-4.39,-2.02,-12.19,12.62,5.021,5.034,carpet)
    partition("Upper west corridor bearing wall","y",-4.42,-11.52,12.62,5.029,8.02,
              [(y-.46,y+.46) for y in (-9.59,-6.54,-3.04,.19,3.43,6.78,10.68)])
    partition("Upper east corridor bearing wall","y",-2.02,-10.35,6.24,5.029,8.02,
              [(y-.46,y+.46) for y in (-8.85,-4.76,-.87,3.69)])
    for y in (-11.7,-8.05,-5.19,-1.87,1.62,5.21,8.81,12.37,15.55):
        partition("West upper office divider","x",y,-11.64,-4.48,5.029,8.02)
    for y in (-8.42,-4.20,.13,3.84):
        partition("Upper east practice divider","x",y,-1.98,1.30,5.029,8.02)
    for j,(x,y) in enumerate(((-9.2,-13.85),(-8.49,-10.30),(-8.60,-6.67),(-8.87,-3.87),(-8.85,.04),
                    (-8.49,3.57),(-8.75,6.68),(-8.85,10.63),(-8.25,13.97),(-8.65,16.82),
                    (-.40,-12.82),(1.75,-14.22),(4.74,-14.19),(-.24,-4.19),(-.44,1.96))):
        if j in (1,2,4,7,13):
            piano(x,y,5.027,True)
            box("Upper practice acoustic panel",x-1.02,x+1.08,y+.45,y+.51,6.0,7.59,fabric)
        else:
            box("Administrative oak table",x-.75,x+.75,y-.35,y+.35,5.74,5.81,oak)
            box("Administrative desk pedestal",x+.25,x+.63,y-.32,y+.32,5.051,5.75,oak)
            box("Task chair seat",x-.28,x+.28,y-.76,y-.41,5.40,5.49,black)
            box("Task chair back",x-.27,x+.27,y-.79,y-.72,5.48,5.91,black)
            box("Staff desktop display",x-.39,x+.10,y+.21,y+.26,5.81,6.21,glossy)
        troffer(x,y,8.02,100)
    for x in (1.00,2.03,3.05,4.12):
        for z in (5.26,5.67,6.08,6.49,6.90,7.31):
            box("Kroemer sheet music shelving",x-.31,x+.31,11.63,16.78,z,z+.038,veneer)
            for j in range(13):
                y=11.73+j*.36
                box("Choral sheet music folders",x-.20,x+.20,y,y+.16,z+.043,z+.33,paper if j%3 else black)
    for x0,x1,y0,y1 in ((-11.83,-4.51,-16.26,18.5),(-4.39,1.32,-12.15,12.65),(.37,7.44,12.82,18.46)):
        box("Second floor white lay-in ceiling",x0,x1,y0,y1,8.027,8.09,white)

    for (group,name,mat),(v,f) in meshes.items():
        created=mesh(name,v,f,mat,group)
        if mat in (cushion,umber,fabric):
            mod=created.modifiers.new("Small eased edges","BEVEL")
            mod.width=.016
            mod.segments=2
    outer["BALY revision"]="R05"
    outer["Coverage"]="Documented first-floor layout with room furniture; second-floor perimeter and cores documented, private room partitioning estimated."
    outer["Sources"]="Schmidt Associates P3 First Floor / D8, P11–P16 photo and tour, Purdue contract and building inventory."

"""Build the American Railway Building r03 from the reviewed r02 library.

Blender 5.3: blender -b <r02.blend> --python this_file.py -- <r03.blend>
The building frame and archival references are documented in the building's
interior_layout.md and second-pass source index, particularly S11 and S21–S25.
"""
from pathlib import Path
import hashlib
import math
import sys

import bpy
from mathutils import Vector

BASE = "d3daff2cde170e842a3b2509231e2f0787f640d3e5be812c22a0643ab7e7051d"
COLLECTION = "Asset_american_railway_building"
ANGLE = math.radians(39.37)
ORIGIN = Vector((-0.478138, -0.657878, 0.0))
DX = Vector((math.cos(ANGLE), math.sin(ANGLE), 0.0))
DY = Vector((-DX.y, DX.x, 0.0))
L, W = 15.855, 8.282
C = bpy.data.collections[COLLECTION]
ROOT = C.objects["AssetRoot"]
M = {}

def xyz(p):
    return ORIGIN + DX * (p[0] - L / 2) + DY * (p[1] - W / 2) + Vector((0, 0, p[2]))

def plan(p):
    v = p - ORIGIN
    return v.dot(DX) + L / 2, v.dot(DY) + W / 2, p.z

def surface(name, color, rough=.65, metal=0, emission=0):
    m = bpy.data.materials.new("RAIL3 | " + name)
    m.diffuse_color = (*color, 1)
    nt = m.node_tree
    shader = nt.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = emission
    return m

def shade_glass(name, color, reflection):
    m = surface(name, color, .13)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    o = nt.nodes.get("Material Output")
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (*color, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = reflection
    nt.links.new(clear.outputs[0], mix.inputs[1])
    nt.links.new(p.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], o.inputs["Surface"])
    return m

def woven(name, base, frequency, direction):
    m = surface(name, base, .91)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.bands_direction = direction
    wave.inputs["Scale"].default_value = frequency
    wave.inputs["Distortion"].default_value = 1.3
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = frequency * 2.3
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = .40
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[v * .66 for v in base], 1)
    ramp.color_ramp.elements[1].color = (*[v * 1.32 for v in base], 1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .15
    bump.inputs["Distance"].default_value = .008
    for n in (wave, noise):
        nt.links.new(uv.outputs["Object"], n.inputs["Vector"])
    nt.links.new(wave.outputs["Color"], mix.inputs[1])
    nt.links.new(noise.outputs["Color"], mix.inputs[2])
    nt.links.new(mix.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m

class Mesh:
    def __init__(self, name):
        self.name = name
        self.verts, self.faces, self.index, self.materials = [], [], [], []

    def polyhedron(self, points, faces, key):
        material = M[key]
        if material not in self.materials:
            self.materials.append(material)
        base = len(self.verts)
        self.verts.extend(tuple(xyz(p)) for p in points)
        self.faces.extend(tuple(base + v for v in f) for f in faces)
        self.index.extend([self.materials.index(material)] * len(faces))

    def box(self, a, b, key):
        x0,y0,z0 = a
        x1,y1,z1 = b
        assert x1 > x0 and y1 > y0 and z1 > z0, (self.name, a, b)
        points = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
                  (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        self.polyhedron(points, faces, key)

    def tube(self, a, b, radius, key, n=10):
        start, end = Vector(a), Vector(b)
        axis = (end - start).normalized()
        p = axis.orthogonal().normalized()
        q = axis.cross(p)
        unit = [p*math.cos(t*2*math.pi/n) + q*math.sin(t*2*math.pi/n) for t in range(n)]
        points = [tuple(v+r*radius) for v in (start,end) for r in unit]
        faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
        self.polyhedron(points, faces, key)

    def finish(self):
        me = bpy.data.meshes.new("RAIL3_" + self.name)
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        for mat in self.materials:
            me.materials.append(mat)
        for p, idx in zip(me.polygons, self.index):
            p.material_index = idx
        ob = bpy.data.objects.new(me.name, me)
        C.objects.link(ob)
        ob.parent = ROOT
        return ob

def materials():
    colors = {
        "gypsum": (.56,.54,.50), "soffit": (.47,.49,.50), "deck": (.62,.60,.58),
        "black": (.026,.025,.029), "base": (.034,.033,.038),
        "teal": (.043,.176,.22), "oak": (.44,.24,.103), "tableoak": (.57,.46,.33),
        "laminate": (.75,.73,.67), "graypanel": (.34,.34,.33), "seatgray": (.36,.39,.39),
        "orange": (.49,.137,.033), "seateal": (.022,.224,.255), "lockers": (.225,.24,.26),
        "concrete": (.31,.296,.277), "baffle": (.75,.75,.72), "shade": (.72,.70,.63),
        "cream": (.63,.58,.48), "red": (.49,.035,.022), "minttile": (.14,.32,.34),
        "bluegray": (.108,.167,.225), "tracker": (.115,.12,.13),
    }
    for key,color in colors.items():
        M[key] = surface(key, color)
    M["steel"] = surface("satin aluminum", (.46,.48,.49), .32, .67)
    M["stair"] = surface("slate blue stair steel", (.09,.13,.17), .40, .42)
    M["glass"] = shade_glass("interior pod vision glazing", (.976,.986,.983), .08)
    M["screen"] = shade_glass("frosted aqua screens", (.61,.76,.77), .36)
    M["led"] = surface("LED linear diffuser", (.86,.84,.78), .45, emission=2.0)
    M["green"] = surface("exit panel green", (.045,.51,.132), .45, emission=1.1)
    for level,color in (("1",(.155,.134,.111)),("2",(.14,.145,.154))):
        for axis in "XY":
            M["carpet"+level+axis]=woven("carpet "+level+" "+axis,color,44,axis)
    M["vinyl"] = woven("warm taupe vinyl plank", (.19,.151,.122), 27, "Y")

def room_wall(batch, axis, line, a0, a1, openings=(), thickness=.12):
    def block(u0,u1,z0,z1,key):
        if u1-u0 < .001 or z1-z0 < .001:
            return
        if axis=="x":
            batch.box((u0,line-thickness/2,z0),(u1,line+thickness/2,z1),key)
        else:
            batch.box((line-thickness/2,u0,z0),(line+thickness/2,u1,z1),key)
    start = a0
    for at in sorted(openings):
        lo,hi = at-.47,at+.47
        block(start,lo,.08,2.68,"gypsum")
        block(lo,hi,2.22,2.68,"gypsum")
        block(lo,lo+.048,.08,2.23,"black")
        block(hi-.048,hi,.08,2.23,"black")
        block(lo,hi,2.17,2.23,"black")
        block(lo+.053,hi-.053,.095,2.165,"oak")
        p = (lo+.20,line-thickness/2-.033,1.02) if axis=="x" else (line-thickness/2-.033,lo+.20,1.02)
        q = (p[0]+.105,p[1],p[2]) if axis=="x" else (p[0],p[1]+.105,p[2])
        batch.tube(p,q,.012,"steel")
        start = hi
    block(start,a1,.08,2.68,"gypsum")

def areas():
    # Slabs follow the photographed wall datums. Four rectangles around the
    # rectangular switchback well and shaft keep the stair opening unobstructed.
    b=Mesh("floor_plates_2_84m")
    b.box((.395,.395,.020),(15.46,7.887,.078),"concrete")
    for a,c in [((.395,.395),(15.46,4.55)),((4.35,4.55),(15.46,7.887)),
                ((.395,4.55),(3.45,4.95)),((3.75,5.45),(4.35,7.887))]:
        b.box((*a,2.68),(*c,2.838),"deck")
    b.finish()
    floors=Mesh("alternating_carpet_and_vinyl")
    def tiling(x0,y0,x1,y1,z,level):
        for i in range(math.ceil((x1-x0)/.61)):
            for j in range(math.ceil((y1-y0)/.61)):
                xa,ya=x0+i*.61,y0+j*.61
                xb,yb=min(xa+.61,x1),min(ya+.61,y1)
                if xb-xa>.004 and yb-ya>.004:
                    floors.box((xa+.001,ya+.001,z-.002),(xb-.001,yb-.001,z),f"carpet{level}"+("Y" if (i+j)%2 else "X"))
    tiling(.395,.395,15.46,7.887,.080,"1")
    for a,c in [((.395,.395),(15.46,4.55)),((4.35,4.55),(15.46,7.887)),
                ((.395,4.55),(3.45,4.95)),((3.75,5.45),(4.35,7.887))]:
        tiling(*a,*c,2.840,"2")
    floors.box((.40,3.45,.0805),(3.55,4.95,.084),"vinyl")
    floors.box((.40,4.95,.0805),(3.49,7.88,.084),"vinyl")
    floors.box((.44,3.64,.084),(1.28,4.55,.093),"base")
    floors.finish()
    w=Mesh("partitioned_first_floor_support_rooms")
    room_wall(w,"x",3.45,.395,6.35,(2.1,4.70))
    room_wall(w,"y",6.35,.395,3.45,(1.89,))
    for x in (2.35,4.45):
        room_wall(w,"y",x,.57,3.45)
    room_wall(w,"x",2.85,9.25,15.46,(10.41,13.91))
    room_wall(w,"y",9.25,.57,2.85)
    room_wall(w,"y",12.35,.57,2.85)
    room_wall(w,"x",4.65,12.25,15.46)
    # Protect open glazing pockets behind perimeter shades.
    for x in (5.51,10.35):
        for y0,y1 in ((.395,.655),(7.625,7.887)):
            w.box((x-.33,y0,.08),(x+.33,y1,2.68),"gypsum")
            w.box((x-.33,y0,2.84),(x+.33,y1,6.85),"gypsum")
    w.box((3.45,4.55,.08),(4.35,5.45,6.85),"teal")
    w.box((3.44,5.45,2.44),(3.76,7.887,2.68),"teal")
    for z in (.08,2.84):
        for y in (.40,7.83):
            w.box((.40,y,z),(15.45,y+.04,z+.095),"base")
        for x in (.40,15.40):
            w.box((x,.44,z),(x+.04,7.83,z+.095),"base")
    w.finish()

def stair():
    b=Mesh("Corner_D_stair_8_plus_8_and_guard")
    b.box((.405,4.95,1.29),(1.45,7.88,1.46),"stair")
    b.box((.405,4.975,1.434),(1.45,7.855,1.46),"concrete")
    def rail(a,c,guards=False):
        va,vb=Vector(a),Vector(c)
        for i in range(6):
            z=.18+i*.118
            b.tube(tuple(va+Vector((0,0,z))),tuple(vb+Vector((0,0,z))),.008,"steel",8)
        for f in (0,.33,.67,1):
            pos=va.lerp(vb,f)
            b.tube(tuple(pos),tuple(pos+Vector((0,0,1.055 if guards else .935))),.028,"stair",4)
        h=1.07 if guards else .95
        b.tube(tuple(va+Vector((0,0,h))),tuple(vb+Vector((0,0,h))),.039,"oak",6)
    def flight(x0,x1,y0,y1,z0,z1):
        step=(x1-x0)/8
        for j in range(8):
            a,c=sorted((x0+step*j,x0+step*(j+1)))
            z=z0+(z1-z0)*(j+1)/8
            b.box((a,y0,z-.085),(c,y1,z),"stair")
            b.box((a+.008,y0+.022,z-.016),(c-.008,y1-.022,z+.004),"concrete")
        for y in (y0+.045,y1-.045):
            b.tube((x0,y,max(.095,z0-.14)),(x1,y,z1-.14),.102,"stair",4)
        rail((x0,y0+.045,z0),(x1,y0+.045,z1))
        rail((x0,y1-.045,z0),(x1,y1-.045,z1))
    flight(3.55,1.45,4.95,6.40,.08,1.46)
    flight(1.45,3.75,6.44,7.88,1.46,2.84)
    rail((.475,5.00,1.46),(1.45,5.00,1.46))
    rail((3.77,5.47,2.84),(3.77,6.42,2.84),True)
    rail((.44,4.95,2.84),(3.44,4.95,2.84),True)
    ob=b.finish()
    ob["risers"] = "8 lower + 8 upper"

def pod(x,y0,y1,split,name):
    b=Mesh(name)
    b.box((x-.028,y0,.081),(x+.026,y1,2.49),"glass")
    for at in [y0,y1-.052,*split]:
        b.box((x-.045,at,.08),(x+.045,at+.052,2.50),"steel")
    for z in (.083,2.444):
        b.box((x-.045,y0,z),(x+.045,y1,z+.056),"steel")
    yc=(y0+y1)/2
    for y in (yc-.14,yc+.14):
        b.tube((x-.085,y,.89),(x-.085,y,1.24),.011,"steel",8)
    b.box((x-.040,y0,2.495),(x+.04,y1,2.68),"gypsum")
    b.box((x-.075,y0+.075,.99),(x-.055,y0+.235,1.225),"black")
    b.finish()

def chair(b,x,y,z,seat="seateal",high=False):
    h=.73 if high else .45
    b.box((x-.205,y-.205,z+h),(x+.205,y+.205,z+h+.046),seat)
    b.box((x-.213,y+.16,z+h+.03),(x+.213,y+.212,z+h+.40),"seatgray" if high else seat)
    for dx in (-.16,.16):
        for dy in (-.16,.16):
            b.tube((x+dx*1.16,y+dy*1.16,z+.012),(x+dx,y+dy,z+h),.013,"steel",7)
    if high:
        b.tube((x-.186,y-.20,z+.22),(x+.186,y-.20,z+.22),.013,"steel")

def table(b,x0,y0,x1,y1,z,top="laminate",height=.74):
    b.box((x0,y0,z+height-.046),(x1,y1,z+height),top)
    for x in (x0+.04,x1-.084):
        for y in (y0+.04,y1-.084):
            b.box((x,y,z),(x+.044,y+.044,z+height-.046),"steel")

def cabinets(b,x0,y0,x1,y1,z,top,h,front="oak"):
    b.box((x0,y0,z),(x1,y1,z+h-.033),front)
    b.box((x0-.012,y0-.012,z+h-.033),(x1+.012,y1+.012,z+h),top)
    n=max(2,round((x1-x0)/.46))
    for i in range(n):
        x=x0+(x1-x0)*(i+.5)/n
        b.box((x-.06,y0-.02,z+h-.14),(x+.06,y0-.012,z+h-.115),"steel")

def lockers(b,x0,x1,y,z,n,rows):
    b.box((x0,y,z),(x1,y+.42,z+rows*.515),"lockers")
    for i in range(n):
        xa=x0+(x1-x0)*i/n
        xb=x0+(x1-x0)*(i+1)/n
        for j in range(rows):
            za=z+j*.515
            b.box((xa+.008,y-.010,za+.009),(xb-.008,y-.002,za+.505),"lockers")
            b.box((xa+.035,y-.017,za+.36),(xa+.105,y-.009,za+.39),"steel")
    return

def workspace():
    b=Mesh("work_cafe_and_kitchenette")
    cabinets(b,1.66,4.98,3.40,5.53,.083,"laminate",.91)
    b.box((2.19,5.08,.995),(2.67,5.45,1.006),"steel")
    b.box((2.24,5.13,1.006),(2.62,5.40,1.012),"graypanel")
    b.tube((2.43,5.44,1.00),(2.43,5.44,1.22),.015,"steel")
    b.tube((2.43,5.44,1.22),(2.43,5.30,1.22),.015,"steel")
    for i in range(11):
        for j in range(3):
            x,z=1.68+i*.154,1.00+j*.152
            b.box((x,5.50,z),(x+.151,5.524,z+.149),("cream","teal","orange","bluegray")[(i*3+j*7)%4])
    b.box((4.65,5.15,1.035),(7.05,6.25,1.073),"tableoak")
    for x in (4.65,6.998):
        b.box((x,5.15,.085),(x+.052,6.25,1.039),"tableoak")
    b.box((5.76,5.63,1.074),(6.02,5.79,1.079),"steel")
    for x in (5.06,5.85,6.65):
        for y in (4.80,6.59):
            chair(b,x,y,.08,"orange",True)
    lockers(b,.55,1.95,3.51,.08,4,3)
    cabinets(b,3.10,3.49,4.28,3.93,.083,"laminate",.88)
    cabinets(b,3.10,3.50,4.28,3.84,1.53,"oak",.62)
    b.finish()
    pod(12.25,4.65,7.886,(5.55,6.72),"Teaming_pod_satin_glass")
    pod(12.95,2.85,4.65,(3.76,),"Focus_pod_satin_glass")
    d=Mesh("first_floor_desks_and_pod_furniture")
    d.tube((13.85,6.45,.08),(13.85,6.45,.80),.27,"black",28)
    d.tube((13.85,6.45,.798),(13.85,6.45,.834),.76,"tableoak",48)
    d.box((13.64,6.37,.835),(14.06,6.53,.839),"steel")
    for x,y in ((12.85,6.45),(14.85,6.45),(13.85,5.43),(13.85,7.45)):
        chair(d,x,y,.08,"seatgray")
    table(d,13.66,3.76,14.91,4.40,.08)
    d.box((13.89,4.53,1.28),(14.53,4.572,1.69),"black")
    chair(d,14.32,3.39,.08,"orange")
    for x in (7.45,8.82,10.19):
        for y in (5.22,6.015):
            table(d,x,y,x+1.36,y+.775,.08)
            chair(d,x+.67,y+(-.43 if y<6 else 1.10),.08)
            d.box((x+.15,y+.32,.818),(x+.43,y+.43,.846),"tracker")
    d.box((7.45,5.983,.81),(11.55,6.01,1.245),"screen")
    table(d,9.42,.70,10.68,1.29,.08)
    table(d,10.91,2.06,12.24,2.62,.08)
    d.finish()
    f=Mesh("support_room_fixtures_estimated")
    for x,y in ((.91,1.18),(2.96,1.18)):
        f.tube((x,y,.08),(x,y,.38),.13,"cream",12)
        f.tube((x,y,.38),(x,y,.46),.192,"cream",16)
        f.box((x-.18,y-.17,.37),(x+.18,y-.08,.87),"cream")
        f.box((x+.35,y+.06,.83),(x+.86,y+.43,.92),"cream")
        f.box((x+.46,y+.049,1.12),(x+.78,y+.061,1.62),"steel")
    f.box((4.62,.79,.08),(5.40,1.18,1.75),"graypanel")
    f.box((13.0,.49,.08),(14.98,.59,2.50),"oak")
    for x in (13.17,14.20):
        f.box((x,.60,.088),(x+.59,1.24,1.997),"black")
        for j in range(14):
            z=.30+j*.107
            f.box((x+.045,1.238,z),(x+.545,1.253,z+.064),"tracker")
    f.tube((6.22,3.32,.08),(6.22,3.32,2.65),.033,"red")
    f.finish()

def graduate_studio():
    b=Mesh("graduate_studio_twenty_desks")
    z=2.84
    for i in range(6):
        x=4.88+i*1.49
        for j in range(2):
            y=2.42+j*1.75
            table(b,x+.06,y+.06,x+1.37,y+.68,z)
            chair(b,x+.70,y+.98,z,"seateal")
            b.box((x+.10,y+.07,3.583),(x+.70,y+.098,4.018),"tracker")
            b.box((x+.13,y+.10,z+.09),(x+.49,y+.64,z+.70),"lockers")
            if i in (0,3):
                b.box((x+.014,y+.04,z),(x+.055,y+1.65,z+1.35),"graypanel")
        b.box((x,4.10,z),(x+1.47,4.14,z+1.35),"graypanel")
        b.box((x+.013,4.10,z+1.35),(x+1.46,4.14,z+1.67),"screen")
    # Eight hot desks bring the second-floor total to Purdue's stated 20.
    for x,y in ((.67,1.25),(4.25,7.11),(6.60,7.11),(8.80,7.11),(11.40,7.11),(13.52,7.11),
                (11.50,.61),(13.66,.61)):
        table(b,x,y,x+1.25,y+.56,z)
        chair(b,x+.63,y+(.92 if y<6 else -.32),z,"seateal")
        b.box((x+.30,y+.12,z+.74),(x+.96,y+.16,z+1.05),"screen")
    lockers(b,4.85,8.85,5.76,z,10,2)
    lockers(b,4.85,8.85,1.79,z,10,2)
    b.finish()

def lights():
    b=Mesh("open_decks_mechanical_baffles_and_linear_fixtures")
    b.box((.399,.399,6.85),(15.455,7.884,7.00),"black")
    for y in (.61,7.56):
        b.box((.44,y,.082),(15.39,y+.088,.294),"deck")
    for x in (5.51,10.35):
        b.box((x-.12,.398,6.51),(x+.12,7.885,6.845),"black")
    for x in (.55,2.01,3.44,4.92,6.39,7.86,9.33,10.80,12.32,13.79,15.24):
        b.box((x-.04,.40,6.775),(x+.04,7.88,6.846),"black")
    for y,z in ((2.0,6.65),(5.95,6.52)):
        b.tube((.42,y,z),(15.43,y,z),.175,"black",20)
        for k in range(1,12):
            x=k*1.3
            b.tube((x-.015,y,z),(x+.015,y,z),.182,"bluegray",20)
    for x in (4.64,8.24,11.92):
        for y in (1.70,3.88,6.95):
            b.box((x-.98,y-.024,6.02),(x+.98,y+.024,6.35),"baffle")
            for dx in (-.71,.71):
                b.tube((x+dx,y,6.35),(x+dx,y,6.84),.005,"steel",6)
    for x in (2.20,5.60,9.00,12.40):
        for y in (2.10,5.65):
            if x < 3.75 and y > 4.95:
                continue
            for z in (2.53,6.03):
                if z < 3 and x > 8.0 and y < 2.8:
                    continue
                b.box((x-.98,y-.034,z),(x+.98,y+.034,z+.028),"led")
                b.box((x-.98,y-.036,z+.028),(x+.98,y+.036,z+.077),"baffle")
                b.tube((x-.71,y,z+.077),(x-.71,y,z+.146 if z<3 else 6.80),.005,"steel",6)
                b.tube((x+.71,y,z+.077),(x+.71,y,z+.146 if z<3 else 6.80),.005,"steel",6)
                area(x,y,z-.009,11 if z<3 else 21)
    for x in (4.72,7.15,9.58,12.08):
        for y in (5.02,6.20,7.34):
            b.box((x-.93,y-.019,2.49),(x+.93,y+.019,2.68),"baffle")
    b.box((.395,3.63,2.50),(4.71,4.51,2.679),"soffit")
    b.box((.427,3.82,2.345),(.455,4.46,2.46),"green")
    b.finish()

def area(x,y,z,energy):
    data=bpy.data.lights.new("RAIL3_fixture", "AREA")
    data.shape="RECTANGLE"
    data.energy=energy
    data.color=(1.0,.93,.86)
    data.size=1.8
    data.size_y=.18
    ob=bpy.data.objects.new(data.name,data)
    C.objects.link(ob)
    ob.parent=ROOT
    ob.location=xyz((x,y,z))
    # The default normal of an area light points in local -Z.

def refine_exterior():
    bpy.context.view_layer.update()
    # Separate the inherited interior face material from the exterior masonry tint.
    source=bpy.data.materials["RAIL2 | Brick running bond"]
    warm=source.copy()
    warm.name="RAIL3 | exposed interior brick"
    shell=C.objects["RAILX_Shell_Brick"]
    slot=next(i for i,m in enumerate(shell.data.materials) if m.name=="RAIL2 | Plaster")
    shell.data.materials[slot]=warm
    toned=(.87,.87,.99)
    for m in bpy.data.materials:
        if not m.name.startswith("RAIL2 | Brick"):
            continue
        for n in m.node_tree.nodes:
            if n.type=="BSDF_PRINCIPLED":
                p=n.inputs["Base Color"]
                rgb=tuple(p.default_value)
                p.default_value=(*(rgb[i]*toned[i] for i in range(3)),1)
            if n.type=="VALTORGB":
                for e in n.color_ramp.elements:
                    rgb=tuple(e.color)
                    e.color=(*(rgb[i]*toned[i]*(.78 if e.position<.23 else 1.0) for i in range(3)),1)
    stone=bpy.data.materials["RAIL2 | Limestone"]
    nt=stone.node_tree
    p=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    rgb=tuple(p.inputs["Base Color"].default_value)
    variation=nt.nodes.new("ShaderNodeTexNoise")
    variation.inputs["Scale"].default_value=18
    ramp=nt.nodes.new("ShaderNodeValToRGB")
    for e,scale in zip(ramp.color_ramp.elements,(.88,1.00)):
        e.color=(*(rgb[i]*scale for i in range(3)),1)
    nt.links.new(variation.outputs["Fac"],ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"],p.inputs["Base Color"])
    # S11 4K additionally resolves a hairline joint between AMERICAN and RAILWAY.
    M["joint"]=surface("ashlar joint",tuple(v*.64 for v in rgb[:3]))
    j=Mesh("tablet_fourth_ashlar_joint")
    j.box((-.0225,6.018,7.155),(-.020,6.030,7.545),"joint")
    j.finish()

    ob=C.objects["RAILX_Glazing"]
    ob.data.materials.append(M["glass"])
    clear=len(ob.data.materials)-1
    upper=Mesh("discrete_visible_roller_shades")
    for p in ob.data.polygons:
        x,y,z=plan(ob.matrix_world @ p.center)
        mat=ob.data.materials[p.material_index]
        if z>3.35 and x<.14 and (y<2.6 or y>5.6):
            p.material_index=clear
    for y in (.0,8.282):
        for i,x in enumerate((2.05,4.17,6.85,9.01,11.68,13.81)):
            yp=.30 if y==0 else 7.961
            upper.box((x-.561,yp,4.76+.12*(i%3)),(x+.561,yp+.018,5.367),"shade")
    for x in (.0,15.855):
        xp=.315 if x==0 else 15.520
        for y in (1.912,6.37):
            upper.box((xp,y-.41,4.77),(xp+.017,y+.41,5.365),"shade")
    upper.box((.34,1.48,1.40),(.355,2.36,2.344),"shade")
    upper.box((15.510,3.726,1.40),(15.528,4.64,2.35),"shade")
    upper.finish()
    # The SW fixture shares a single joined mesh with its SE counterpart. Resize
    # each of the two actual SW shades about its own centre, leaving the arms.
    lamp=C.objects["RAILX_Lights_CardReader"]
    candidates=[(v,plan(lamp.matrix_world@v.co)) for v in lamp.data.vertices]
    for group in (
        [(v,q) for v,q in candidates if q[0]<-.19 and q[1]<4.13 and q[2]>1.70],
        [(v,q) for v,q in candidates if q[0]<-.19 and q[1]>4.13 and q[2]>1.70]):
        if not group:
            continue
        cx=(min(q[0] for v,q in group)+max(q[0] for v,q in group))/2
        cy=(min(q[1] for v,q in group)+max(q[1] for v,q in group))/2
        for v,(x,y,z) in group:
            v.co=lamp.matrix_world.inverted() @ xyz((cx+(x-cx)*.87,cy+(y-cy)*.84,z))
    lamp.data.update()

def archive_previous_interior():
    hidden=bpy.data.collections.new("RAIL_r02_archived_illustrative_interior")
    C.children.link(hidden)
    hidden.hide_render=True
    hidden.hide_viewport=True
    archived=[]
    for ob in list(C.objects):
        if ob is ROOT:
            continue
        if ob.name.startswith("RAILX_") and ob.name not in (
            "RAILX_Upper_Ceiling", "RAILX_Pendant_Cords", "RAILX_SW_Arch_Curtain"):
            continue
        hidden.objects.link(ob)
        C.objects.unlink(ob)
        ob.hide_render=True
        archived.append(ob)
    return len(archived)

def main():
    source=Path(bpy.data.filepath)
    if hashlib.sha256(source.read_bytes()).hexdigest()!=BASE:
        raise RuntimeError("Expected the exact reviewed r02 American Railway Building library")
    out=Path(sys.argv[sys.argv.index("--")+1])
    if out.resolve()==source.resolve():
        raise RuntimeError("Provide an r03 output file distinct from the r02 baseline")
    n_archived=archive_previous_interior()
    materials()
    refine_exterior()
    areas()
    stair()
    workspace()
    graduate_studio()
    lights()
    ROOT["second_pass_revision"]="r03"
    ROOT["second_pass_evidence"]="S11 4K; S21a-d; S22a-b; S23; S24; S25"
    ROOT["archived_illustrative_interiors"]=n_archived
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

if __name__=="__main__":
    main()

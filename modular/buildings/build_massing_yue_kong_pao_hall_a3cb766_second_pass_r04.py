"""Pao Hall r04: audited r02 exterior and plan-derived above-grade interior.
Run Blender in the background with this file and arguments <base.blend> <out.blend>
<repo> <build_report.json>. Keep the two r04 part scripts alongside this file.
"""
import importlib.util
import hashlib
import json
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
BID = 'massing_yue_kong_pao_hall_a3cb766'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if not argv:
    raise SystemExit('usage: ... -- <ABS base.blend> [<ABS out.blend>]')
BASE = os.path.abspath(argv[0])
OUT = os.path.abspath(argv[1]) if len(argv) > 1 else None


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


REPO = os.path.abspath(argv[2])
REPORT = os.path.abspath(argv[3])
K = load('sp_kit', os.path.join(REPO, 'scripts', 'second_pass', 'sp_kit.py'))
# revision copies (..._second_pass_rNN.py) load the matching ..._partN_rNN.py files, so each rNN set is frozen
_m = re.search(r'(_r\d\d)\.py$', os.path.basename(__file__))
SUF = _m.group(1) if _m else ''
P2 = load('ykp_part2', os.path.join(HERE, 'build_' + BID + '_second_pass_part2' + SUF + '.py'))
P3 = load('ykp_part3', os.path.join(HERE, 'build_' + BID + '_second_pass_part3' + SUF + '.py'))
print('YKP_BUILDER', os.path.basename(__file__), 'parts suffix', repr(SUF))

# ---------------------------------------------------------------- frame (measured, modeler_measurements.md 1)
T = math.radians(-1.968)
M_UV = Matrix.Translation((14.0, -570.0, 0.0)) @ Matrix.Rotation(T, 4, 'Z')
CT, ST = math.cos(T), math.sin(T)


def to_uv(x, y):
    dx, dy = x - 14.0, y + 570.0
    return (CT * dx + ST * dy, -ST * dx + CT * dy)


# ---------------------------------------------------------------- south arc (LS fit of GIS south edge, rms 1.7 mm)
CEN = (45.675, -267.390)
RAD = 273.434


def v_arc(u):
    return CEN[1] + math.sqrt(RAD * RAD - (u - CEN[0]) ** 2)


# chord break points (grid u): every opening sits on one straight chord (chords <= 4.4 m, sagitta <= 9 mm).
# r01: side bays moved onto the 4.256 m bay module (modeler_measurements.md 8), breaks re-placed around them
BREAKS = [7.062, 10.8, 14.3, 18.078, 22.334, 26.59, 28.9, 31.2, 35.102, 39.358, 43.614, 47.87, 52.126, 56.382,
          60.3, 62.584, 64.894, 69.15, 73.406, 77.184, 80.684, 84.849]
ARC = [(u, v_arc(u)) for u in BREAKS]
SOUTH = ARC + [(88.588, 24.4), (3.350, 24.4)]          # arc edges 0..20, SE wall 21, north 22, SW wall 23
MAIN = [(3.350, 24.4), (88.588, 24.4), (89.141, 27.534), (87.55, 27.534), (87.55, 39.0), (92.71, 39.0),
        (92.70, 50.95), (-0.932, 50.95), (-0.935, 39.25), (4.166, 39.25), (4.166, 27.5), (2.784, 27.618)]
# r01: box A north face 37.45, fly tower east 85.65 / north 37.6, box C south 6.65 (0.5 m LiDAR edge grids,
# modeler_measurements.md section 7; builder 4c6d5fc6 had 37.9 / 86.1 / 37.9 / 7.0)
BOXA = [(16.25, 24.38), (59.7, 24.38), (59.7, 37.45), (32.0, 37.45), (32.0, 41.0), (16.25, 41.0)]
FLY = [(59.5, 24.38), (85.65, 24.38), (85.65, 37.6), (59.5, 37.6)]
BOXC = [(62.0, 6.65), (85.0, 6.65), (85.0, 24.6), (62.0, 24.6)]
TOWER_W = [(-0.936, 28.8), (4.166, 28.8), (4.166, 39.25), (-0.936, 39.25)]
TOWER_E = [(87.55, 28.7), (92.73, 28.7), (92.73, 39.0), (87.55, 39.0)]
NW = [(-0.93, 50.75), (8.69, 50.75), (8.69, 61.37), (-0.93, 61.37)]
NE = [(50.93, 50.75), (92.69, 50.75), (92.69, 63.98), (75.30, 63.98), (75.2, 59.52), (50.93, 59.52)]
DOCK = [(67.5, 59.3), (75.25, 59.3), (75.25, 66.0), (67.5, 66.0)]
CANOPY = [(8.69, 50.95), (50.93, 50.95), (50.93, 59.6), (8.69, 59.6)]
H = dict(south=(10.71, 12.55), main=(15.59, 16.30), boxa=(21.0, 21.4), fly=(23.5, 24.5), boxc=(13.48, 13.92),
         tower=(14.72, 15.0), nw=(10.7, 12.45), ne=(10.75, 11.5), dock=(4.75, 5.0))   # deck / parapet top (LiDAR)

KEEP = (r'^(Black-box |Classroom worktable|Dance |Entry lobby ceiling soffit|Flexible studio floor|Gallery display wall|'
        r'Interior floor plate|Lobby pendant|Lobby welcome desk|Music classroom floor|Studio mirror wall|Studio theatre seat)')


def materials(A):
    mp, mb = K.mat_plain, K.mat_brick
    d = {
        'brick': mb('YKPAO_SP_BrickRusset', (0.34, 0.185, 0.10), mortar=(0.40, 0.38, 0.35), var=0.12),
        'buff': mb('YKPAO_SP_BrickBuff', (0.565, 0.445, 0.296), mortar=(0.52, 0.50, 0.46), var=0.08),
        'stone': mp('YKPAO_SP_LightCoping', (0.72, 0.72, 0.70), 0.5, 0.2),
        'frame': mp('YKPAO_SP_SilverMullion', (0.578, 0.610, 0.644), 0.28, 0.75),
        'glass': K.mat_glass('YKPAO_SP_BlueGlass', (0.035, 0.07, 0.10), 0.05),
        'glass_t': mp('YKPAO_SP_ClearGlass', (0.08, 0.13, 0.16), 0.04),
        'roof_white': mp('YKPAO_SP_WhiteTPO', (0.70, 0.71, 0.70), 0.6),
        'roof_grey': mp('YKPAO_SP_GreyMembrane', (0.102, 0.105, 0.098), 0.9),
        'metal': mp('YKPAO_SP_RibbedMetal', (0.62, 0.65, 0.67), 0.4, 0.3),
        'collar': mp('YKPAO_SP_TanPanel', (0.578, 0.462, 0.296), 0.6),
        'boxc': mp('YKPAO_SP_PaleGreyPanel', (0.55, 0.52, 0.46), 0.6),
        'dark': mp('YKPAO_SP_DarkLouver', (0.03, 0.032, 0.035), 0.7),
        'spandrel': mp('YKPAO_SP_Spandrel', (0.017, 0.023, 0.030), 0.5, 0.2),
        'red': mp('YKPAO_SP_TerracottaWall', (0.479, 0.056, 0.023), 0.8),
        'steel': mp('YKPAO_SP_DarkSteel', (0.05, 0.05, 0.05), 0.5, 0.5),
        'precast': mp('YKPAO_SP_CreamPrecast', (0.70, 0.66, 0.56), 0.7),
        'letters': mp('YKPAO_SP_BrushedLetters', (0.70, 0.71, 0.72), 0.35, 0.8),
        'joint': mp('YKPAO_SP_ControlJoint', (0.10, 0.085, 0.075), 0.9),
        'bronze': mp('YKPAO_SP_BronzeCoping', (0.08, 0.06, 0.045), 0.45, 0.5),
        'membrane': mp('YKPAO_SP_CanopyMembrane', (0.06, 0.06, 0.06), 0.85),
    }
    p = d['glass_t'].node_tree.nodes.get('Principled BSDF')
    p.inputs['Alpha'].default_value = 0.42
    if hasattr(d['glass_t'], 'surface_render_method'):
        d['glass_t'].surface_render_method = 'BLENDED'
    A.mats.update(d)


# ---------------------------------------------------------------- helpers shared with the parts
ACC = {}            # object name -> (bmesh, material key)
OPEN = {}           # (wing name, edge) -> [(s0, s1, z0, z1)]


def acc(name, key):
    if name not in ACC:
        ACC[name] = (bmesh.new(), key)
    return ACC[name][0]


def op(W, i, s, zb, w, h, **kw):
    OPEN.setdefault((W.name, i), []).append((s - w / 2, s + w / 2, zb, zb + h))
    W.opening(i, s, zb, w, h, **kw)


def chord_s(W, i, u):
    """Distance along edge i of wing W of the point on that chord at grid u."""
    a, t, n, L = W.edge(i)
    return (u - a.x) / t.x


def strips(W, i, zs, h=0.012, key='joint', s0=0.0, s1=None, extra=()):
    """Thin dark control-joint strips on edge i at heights zs, interrupted by recorded openings."""
    a, t, n, L = W.edge(i)
    s1 = L if s1 is None else s1
    for z in zs:
        cuts = sorted([(o0 - 0.05, o1 + 0.05) for o0, o1, z0, z1 in OPEN.get((W.name, i), []) + list(extra)
                       if z0 - 0.05 <= z <= z1 + 0.05])
        cur = s0
        for c0, c1 in cuts + [(s1, s1)]:
            if c0 > cur + 0.05:
                K.bm_box_oriented(W.part(key), a, t, n, cur, min(c0, s1), z, z + h, -0.01, 0.002)
            cur = max(cur, c1)


def vstrips(W, i, ss, z0, z1, w=0.012, key='joint'):
    """Thin dark vertical control-joint strips on edge i at distances ss, interrupted by recorded openings."""
    a, t, n, L = W.edge(i)
    for s in ss:
        cuts = sorted([(zb - 0.05, zt + 0.05) for o0, o1, zb, zt in OPEN.get((W.name, i), [])
                       if o0 - 0.05 <= s <= o1 + 0.05])
        cur = z0
        for c0, c1 in cuts + [(z1, z1)]:
            if c0 > cur + 0.05:
                K.bm_box_oriented(W.part(key), a, t, n, s - w / 2, s + w / 2, cur, min(c0, z1), -0.01, 0.002)
            cur = max(cur, c1)


def flush(A):
    for name, (bm, key) in ACC.items():
        if len(bm.verts):
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            ob = A.add_mesh('YKPAO_' + name, bm, [A.mat(key)])
            K.uv_walls(ob)
        else:
            bm.free()
    ACC.clear()


def pip(P, u, v):
    inside = False
    for k in range(len(P)):
        (x0, y0), (x1, y1) = P[k], P[(k + 1) % len(P)]
        if (y0 > v) != (y1 > v) and u < x0 + (v - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside


# Above-grade interiors use the same plan grid and exterior bounds as the r02 envelope.
# Theatre elevations and room programs: Purdue Theatre Facilities pp. 8-20, Rueff gallery plan.
FLOOR_LEVELS = (.12, 5.49, 10.36)
OUTER_WALL = .36
K_WING_BUILD = K.Wing.build
K_BOX = K.box


def subtract_mesh(A, ob, poly, z0, z1, name):
    bm=bmesh.new()
    K.bm_prism(bm,K.ccw(poly),z0,z1)
    cutter=A.add_mesh('Temporary '+name,bm,[A.mat('ina')])
    mod=ob.modifiers.new(name,'BOOLEAN')
    mod.object=cutter
    mod.operation='DIFFERENCE'
    mod.solver='EXACT'
    mod.material_mode='TRANSFER'
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    data=bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    old=ob.data
    ob.modifiers.clear()
    ob.data=data
    data.name=old.name
    bpy.data.meshes.remove(old)
    bpy.data.objects.remove(cutter,do_unlink=True)


def pass_at(wing, edge, centre, width, zb, zt):
    a,t,n,L=wing.edge(edge)
    lo,hi=centre-width/2,centre+width/2
    if lo<.05 or hi>L-.05:
        raise ValueError((wing.name,edge,lo,hi,L))
    wing.cutters.append((a,t,n,[(lo,zb),(hi,zb),(hi,zt),(lo,zt)],.90))


def build_envelope(wing,solver='EXACT'):
    if wing.name not in ('SouthWing','MainBand','NWBlock','NEBlock','Dock'):
        return K_WING_BUILD(wing,solver)
    if wing.name=='SouthWing':
        sw_edge=len(BREAKS)+1
        # Through openings for the south facade and SW studio glazing. Blind SE niches are retained.
        true_faces=[wing.edge(i)[0] for i in list(range(len(BREAKS)-1))+[sw_edge]]
        wing.cutters=[(a,t,n,p,.61 if any((a-v).length<.004 for v in true_faces) else d)
                      for a,t,n,p,d in wing.cutters]
        edge=len(BREAKS)
        for z in FLOOR_LEVELS[:2]:
            for u in (12.,33.1,58.2):
                pass_at(wing,edge,88.588-u,2.4,z,z+2.23)
        pass_at(wing,edge,88.588-74.20,12.20,.12,8.68)
    elif wing.name=='MainBand':
        wing.cutters=[(a,t,n,p,.66) for a,t,n,p,d in wing.cutters]
        for z in FLOOR_LEVELS[:2]:
            for u in (12.,33.1,58.2):
                pass_at(wing,0,u-3.350,2.4,z,z+2.23)
            for u in (4.00,71.0):
                pass_at(wing,6,92.70-u,2.20,z,z+2.15)
        pass_at(wing,0,74.20-3.350,12.20,.12,8.68)
        # Remove the internal shell seam across the full width of the two measured high rooms.
        pass_at(wing,6,92.70-59.10,15.55,.11,10.28)
        pass_at(wing,6,92.70-85.86,13.01,.11,10.39)
        for i in (3,9):
            for z in FLOOR_LEVELS:
                pass_at(wing,i,9.70 if i==3 else 2.09,1.82,z,z+2.24)
    elif wing.name=='NWBlock':
        wing.cutters=[(a,t,n,p,.66) for a,t,n,p,d in wing.cutters]
        for z in FLOOR_LEVELS[:2]:
            pass_at(wing,0,4.93,2.20,z,z+2.15)
    elif wing.name=='NEBlock':
        wing.cutters=[(a,t,n,p,.66) for a,t,n,p,d in wing.cutters]
        for z in FLOOR_LEVELS[:2]:
            for u in (71.0,):
                pass_at(wing,0,u-50.93,2.20,z,z+2.15)
        pass_at(wing,0,59.10-50.93,15.55,.11,10.28)
        pass_at(wing,0,85.86-50.93,13.01,.11,10.39)
    shell=K_WING_BUILD(wing,solver)
    subtract_mesh(wing.A,shell,K.offset_poly(K.ccw(wing.P),-OUTER_WALL),-.12,wing.z1+.12,'Clear interior')
    return shell


def envelope_box(A,name,poly,z0,z1,mat):
    ob=K_BOX(A,name,poly,z0,z1,mat)
    if name in ('BoxC','FlyTower','FlyTower_Collar'):
        # These three formerly solid volumes house auditorium or rigging space.
        if not ob:
            ob=bpy.data.objects.get('YKPAO_'+name)
        inset=.31 if name!='FlyTower_Collar' else .33
        subtract_mesh(A,ob,K.offset_poly(K.ccw(poly),-inset),z0-.12,z1+.12,'Clear theatre volume')
    return ob


def cut_shared_roof(A, prefix, volume, z0, z1):
    for ob in list(A.col.objects):
        if ob.name.startswith(prefix) and ('roof' in ob.name.lower() or 'deck' in ob.name.lower()):
            subtract_mesh(A,ob,K.offset_poly(K.ccw(volume),-.43),z0,z1,'Open theatre ceiling')


def setup_interior_materials(A):
    src={
        'ina':((.64,.57,.46),.72),'gallery':((.71,.70,.67),.77),'tile_in':((.43,.35,.27),.38),
        'trrt':((.43,.19,.16),.44),'maple':((.40,.28,.18),.41),'cherry':((.205,.080,.056),.48),
        'black':((.019,.020,.027),.82),'navy':((.016,.026,.067),.61),
        'mauve':((.231,.151,.159),.72),'sage':((.172,.180,.143),.89),
        'seat':((.39,.047,.047),.82),'acousticred':((.29,.018,.026),.72),
        'forest':((.05,.135,.087),.75),'act':((.64,.64,.61),.88),'grey':((.24,.24,.23),.64),
        'bluegrey':((.24,.28,.31),.46),'darkrail':((.047,.051,.063),.39),
        'plight':((.86,.84,.79),.41),'alum':((.57,.60,.63),.40),
        'paper':((.84,.78,.67),.76),'portrait':((.23,.155,.106),.69),
        'ink':((.055,.085,.12),.80),'artifact':((.36,.15,.071),.68),
        'cream':((.56,.49,.36),.70),'scrim':((.044,.043,.049),.81),
    }
    for key,(rgb,r) in src.items():
        A.mats[key]=K.mat_plain('Pao Interior '+key,rgb,r,.63 if key in ('alum','darkrail') else 0)
    p=A.mat('plight').node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(1,.93,.82,1)
    p.inputs['Emission Strength'].default_value=1.85
    for key in ('glass','glass_t'):
        m=A.mat(key)
        nt=m.node_tree
        bsdf=nt.nodes.get('Principled BSDF')
        bsdf.inputs['Alpha'].default_value=1
        bsdf.inputs['Base Color'].default_value=(.25,.38,.43,1)
        bsdf.inputs['Transmission Weight'].default_value=.45
        bsdf.inputs['Roughness'].default_value=.16
        tr=nt.nodes.new('ShaderNodeBsdfTransparent')
        tr.inputs['Color'].default_value=(.82,.89,.90,1)
        mix=nt.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=.60 if key=='glass_t' else .48
        nt.links.new(bsdf.outputs[0],mix.inputs[1])
        nt.links.new(tr.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    for key,pitch in (('tile_in',.62),('trrt',.305),('maple',.14),('act',.61),('bluegrey',.305)):
        nt=A.mat(key).node_tree
        shader=nt.nodes.get('Principled BSDF')
        coord=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
        direction=nt.nodes.new('ShaderNodeVectorRotate')
        direction.inputs['Axis'].default_value=(0,0,1)
        direction.inputs['Angle'].default_value=math.radians(45) if key=='maple' else 0
        nt.links.new(coord,direction.inputs['Vector'])
        tile=nt.nodes.new('ShaderNodeTexBrick')
        tile.offset=0 if key!='maple' else .5
        tile.inputs['Scale'].default_value=1
        tile.inputs['Brick Width'].default_value=2.8 if key=='maple' else pitch
        tile.inputs['Row Height'].default_value=pitch
        tile.inputs['Mortar Size'].default_value=.005 if key in ('act','tile_in') else .0018
        col=shader.inputs['Base Color'].default_value
        for label,v in (('Color1',.90),('Color2',1.055),('Mortar',.62)):
            tile.inputs[label].default_value=tuple(c*v for c in col[:3])+(1,)
        nt.links.new(direction.outputs[0],tile.inputs['Vector'])
        nt.links.new(tile.outputs['Color'],shader.inputs['Base Color'])


class BuildMesh:
    def __init__(self,A,name):
        self.A,self.name=A,name
        self.parts={}

    def bm(self,mat):
        if mat not in self.parts:
            self.parts[mat]=bmesh.new()
        return self.parts[mat]

    def prism(self,poly,z0,z1,mat):
        if z1-z0>.0001:
            K.bm_prism(self.bm(mat),K.ccw(poly),z0,z1)

    def box(self,u0,u1,v0,v1,z0,z1,mat):
        if u1-u0>.0002 and v1-v0>.0002 and z1-z0>.0001:
            self.prism([(u0,v0),(u1,v0),(u1,v1),(u0,v1)],z0,z1,mat)

    def tube(self,p,q,r,mat):
        tangent=Vector(q)-Vector(p)
        if tangent.length<.003:
            return
        tangent.normalize()
        a=tangent.cross(Vector((0,0,1)) if abs(tangent.z)<.91 else Vector((1,0,0))).normalized()
        b=tangent.cross(a)
        mesh=self.bm(mat)
        rings=[]
        for c in (p,q):
            rings.append([mesh.verts.new(Vector(c)+r*(math.cos(i*math.tau/10)*a+math.sin(i*math.tau/10)*b))
                          for i in range(10)])
        lo,hi=rings
        for i in range(10):
            j=(i+1)%10
            mesh.faces.new((lo[i],lo[j],hi[j],hi[i]))
        mesh.faces.new(lo[::-1])
        mesh.faces.new(hi)

    def sheet(self,poly,holes,z0,z1,mat):
        # Cut the base slab polygon once, including non-orthogonal envelope edges.
        temp=self.A.add_mesh('Interior slab staging',bmesh.new(),[self.A.mat(mat)])
        bm=bmesh.new()
        K.bm_prism(bm,K.ccw(poly),z0,z1)
        bm.to_mesh(temp.data); bm.free()
        for u0,u1,v0,v1 in holes:
            subtract_mesh(self.A,temp,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],z0-.02,z1+.02,'Floor levels cutout')
        self.bm(mat).from_mesh(temp.data)
        bpy.data.objects.remove(temp,do_unlink=True)

    def finish(self,coll):
        for mat,bm in self.parts.items():
            if not len(bm.faces):
                bm.free()
                continue
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            ob=self.A.add_mesh(self.name+' | '+mat,bm,[self.A.mat(mat)])
            ob.data.transform(M_UV)
            coll.objects.link(ob)
            self.A.col.objects.unlink(ob)
        self.parts.clear()


def interior_wall(m,axis,c,lo,hi,z0,z1,doors=(),mat='ina',t=.17):
    def piece(a,b,za,zb,mk,t0=t,d=0):
        if axis=='u':
            m.box(a,b,c-t0/2+d,c+t0/2+d,za,zb,mk)
        else:
            m.box(c-t0/2+d,c+t0/2+d,a,b,za,zb,mk)
    last=lo
    spans=[]
    for centre,width,fill in sorted(doors):
        start,end=max(lo,centre-width/2),min(hi,centre+width/2)
        if end<=start:
            continue
        spans.append((last,start));last=end
        head=min(z1-.005,z0+2.26)
        piece(start,end,head,z1,mat)
        for a,b in ((start,start+.05),(end-.05,end)):
            piece(a,b,z0,head,'darkrail',t+.04)
        piece(start+.05,end-.05,head-.052,head,'darkrail',t+.04)
        if fill:
            piece(start+.055,end-.055,z0+.018,head-.053,fill,.049)
            piece(end-.21,end-.11,z0+1.0,z0+1.033,'alum',.078)
    spans.append((last,hi))
    for a,b in spans:
        if b-a<.005:
            continue
        piece(a,b,z0,z1,mat)
        for d in (-t/2-.004,t/2+.004):
            piece(a,b,z0,z0+.10,'darkrail',.012,d)


def light(A,c,name,u,v,z,power,size=1.0,color=(1.0,.92,.80)):
    data=bpy.data.lights.new(name,'AREA')
    data.energy,data.size,data.color=power,size,color
    ob=bpy.data.objects.new(name,data)
    ob.location=M_UV@Vector((u,v,z))
    ob.parent=A.root
    c.objects.link(ob)


def sign(A,c,txt,u,v,z,size,depth=.004,mat='alum'):
    data=bpy.data.curves.new(txt,'FONT')
    data.body,data.size,data.align_x,data.extrude=txt,size,'CENTER',depth
    data.materials.append(A.mat(mat))
    ob=bpy.data.objects.new(txt,data)
    ob.parent=A.root
    ob.location=M_UV @ Vector((u,v,z))
    ob.rotation_euler=(math.pi/2,0,T)
    c.objects.link(ob)


def strip(m,u,v,z,horiz=True):
    w,d=(1.22,.44) if horiz else (.44,1.22)
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,z-.025,z,'alum')
    m.box(u-w/2+.026,u+w/2-.026,v-d/2+.017,v+d/2-.017,z-.039,z-.018,'plight')


def stair(m,axis,begin,end,side_a,side_b,z0,z1,n,back=False,material='grey'):
    dz=(z1-z0)/n
    step=(end-begin)/n
    rails=[[],[]]
    for i in range(n):
        k=n-i-1 if back else i
        a,b=begin+k*step,begin+(k+1)*step
        z=z0+(i+1)*dz
        if axis=='u':
            m.box(a,b,side_a,side_b,max(0,z-.17),z,material)
        else:
            m.box(side_a,side_b,a,b,max(0,z-.17),z,material)
        for line,d in zip(rails,(side_a+.06,side_b-.06)):
            p=((a+b)/2,d,z+.98) if axis=='u' else (d,(a+b)/2,z+.98)
            line.append(p)
            if i%3==0 or i==n-1:
                m.tube((p[0],p[1],z),p,.020,'darkrail')
    for line in rails:
        m.tube(line[0],line[-1],.036,'darkrail')


def table(m,u,v,z,w,d):
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,z+.712,z+.755,'maple')
    for x in (u-w/2+.065,u+w/2-.065):
        for y in (v-d/2+.075,v+d/2-.075):
            m.box(x-.027,x+.027,y-.027,y+.027,z,z+.712,'darkrail')


ATRIUM=(31.55,59.94,-2.,7.60)
HANSEN=(60.0,88.45,10.5,36.20)
MALLETT=(50.93,67.25,40.2,59.55)
SHOP=(79.2,92.70,39.2,64.01)
DANCE=(31.50,49.80,39.2,50.99)
STAIRS=((-.95,4.19,28.79,39.53),(87.55,92.76,28.7,39.52))
GRAND=(39.94,51.58,7.59,16.45)
LIFT=(40.50,43.20,33.0,36.21)


def slabs(A,cols):
    roofz=[4.55,8.64,13.40]
    regions=[SOUTH,MAIN,NW,NE]
    for i,z in enumerate(FLOOR_LEVELS):
        top=roofz[i]
        plate=BuildMesh(A,f'F{i+1} structural slab')
        ceiling=BuildMesh(A,f'F{i+1} acoustic ceiling')
        if i==2:
            ps=[MAIN]
            holes=[(59.70,86.0,24.30,36.24),*STAIRS,LIFT]
        else:
            ps=regions
            holes=[] if i==0 else [ATRIUM,HANSEN,MALLETT,SHOP,DANCE,*STAIRS,GRAND,LIFT]
        for p in ps:
            shape=K.offset_poly(K.ccw(p),-.18)
            plate.sheet(shape,holes,max(0,z-.24),z-.015,'grey')
            plate.sheet(shape,holes,z-.015,z,'tile_in')
            ceiling_holes=[HANSEN,MALLETT,SHOP,DANCE,*STAIRS,GRAND,
                           (31.5,59.94,-2,21.52),(60.0,85.2,2.8,10.56)]
            if i<=1:
                ceiling_holes += [(3.0,31.75,2.1,23.5), (34.5,55.2,10,21.6)]
            ceiling.sheet(shape,ceiling_holes,top,top+.045,'act')
        # Floor strips at the paired east/west spines connect the separately rebuilt wing shells.
        if i<=1:
            for x in (12.0,33.1,58.2):
                plate.box(x-1.17,x+1.17,24.18,24.63,z-.05,z-.0003,'grey')
            for x in (4.0,57.2,71.0,83.5):
                plate.box(x-1.08,x+1.08,50.72,51.14,z-.05,z-.0003,'grey')
        plate.finish(cols[i])
        ceiling.finish(cols[i])


def levels(A,cols):
    for n,z in enumerate(FLOOR_LEVELS):
        c=cols[n]
        ceiling=(4.55,8.64,13.40)[n]
        m=BuildMesh(A,f'F{n+1} academic spine and program rooms')
        # Clear, through-going east-west hall and matching north-south cross routes.
        for v in (36.18,39.20):
            spans=[(4.22,31.58),(34.55,56.75),(59.82,87.50)]
            for a,b in spans:
                if n==0 and v<38 and a>57:
                    a=60.75
                if n<=1 and v>38 and a>57:
                    a=67.27
                doors=[(u,1.13,None if (v>38 and n==0) else 'cherry') for u in (7.25,15.0,24.,38.5,46.,54.4,69.7,78.7,85.) if a+.8<u<b-.6]
                interior_wall(m,'u',v,a,b,z,ceiling,doors)
        if n<=1:
            for u,a,b in ((31.64,9.8,36.08),(34.62,21.52,36.08),(56.78,10.0,36.10),(59.80,10.64,36.1)):
                interior_wall(m,'v',u,a,b,z,ceiling,[(v,1.12,'cherry') for v in (13.,19.4,27.,31.) if a+.8<v<b-.85])
            if n==0:
                for u in (7.0,13.6,19.1):
                    interior_wall(m,'v',u,14.0,23.82,z,4.68,[(20.,1.10,'cherry')])
                interior_wall(m,'u',14.05,5.15,19.1,z,4.68,[(9.,1.30,None)])
                interior_wall(m,'v',31.49,39.24,50.55,z,9.31,[(41.4,1.15,'cherry')])
                interior_wall(m,'v',40.36,39.24,50.55,z,9.31,[(41.4,1.29,'cherry')])
                interior_wall(m,'v',49.82,39.24,50.55,z,9.31)
                interior_wall(m,'v',79.20,39.30,62.68,z,9.75,[(44.1,1.35,'cherry'),(55.3,1.35,None)],mat='cream')
                interior_wall(m,'u',48.6,67.36,78.97,z,4.71,[(72.4,1.29,'cherry')])
            else:
                for u in (15.0,29.97):
                    interior_wall(m,'v',u,7.2,23.96,z,9.46,[(17.5,1.19,'cherry')])
                for v in (12.7,21.35):
                    interior_wall(m,'u',v,6.02,31.53,z,9.46,[(9.3,1.1,'cherry'),(20.5,1.1,'cherry'),(27.6,1.1,'cherry')])
                for u in (40.02,51.57):
                    interior_wall(m,'v',u,10.02,29.73,z,8.67,[(18.2,1.09,'cherry')])
                interior_wall(m,'v',79.16,40.00,61.37,z,9.12,[(43.3,1.13,'cherry')])
                interior_wall(m,'u',40.00,67.28,79.17,z,9.12,[(71.9,1.16,'cherry')])
        else:
            for u in (10.4,22.50,31.8,42.5,52.,58.8,86.52):
                interior_wall(m,'v',u,24.81,36.13,z,ceiling)
            for u in (9.4,18.6,28.1,37.2,47.0,57.1,68.6,80.2):
                interior_wall(m,'v',u,39.27,50.52,z,ceiling)
        # Stacked lift and adjacent washroom partitions.
        for u in (40.50,43.19,49.18,55.20):
            interior_wall(m,'v',u,33.08,36.12,z,ceiling)
        interior_wall(m,'u',33.10,40.50,55.20,z,ceiling)
        interior_wall(m,'u',36.12,40.50,55.20,z,ceiling,[(41.85,1.24,'alum'),(45.20,1.11,'cherry'),(51.50,1.11,'cherry')])
        for u in range(8,86,6):
            strip(m,u,37.72,ceiling)
            light(A,c,'Academic hall troffer',u,37.72,ceiling-.09,75,1.18)
        for u in (33.0,58.24):
            if n<2:
                for v in (12.1,17.4,23.,29.6,34.5):
                    strip(m,u,v,ceiling,False)
                    light(A,c,'Cross-hall troffer',u,v,ceiling-.08,65,.90)
        m.finish(c)


def grand_and_galleries(A,col1,col2):
    m=BuildMesh(A,'Central stair, balcony and Rueff galleries')
    z=.121
    m.box(43.9,47.68,8.36,12.04,2.15,2.40,'grey')
    stair(m,'u',39.99,43.9,8.36,10.01,.12,2.40,13)
    stair(m,'u',47.68,51.51,8.36,10.01,.12,2.40,13,True)
    for a,b in ((43.9,45.72),(45.86,47.68)):
        stair(m,'v',12.02,16.42,a,b,2.40,5.49,17)
    m.box(43.90,47.68,16.42,17.03,5.24,5.49,'grey')
    # The galleries use the dimensioned extents around a 3.23 m under-stair enclosure.
    for u,a,b in ((34.78,10.12,18.59),(55.49,10.12,17.59)):
        interior_wall(m,'v',u,a,b,z,3.94,[(16.96,1.06,'gallery')] if u>50 else (),mat='gallery')
    interior_wall(m,'u',18.58,34.79,55.49,z,3.94,mat='gallery')
    interior_wall(m,'u',10.12,34.79,42.49,z,3.94,[(37.00,1.76,None)],mat='gallery')
    interior_wall(m,'u',10.12,47.63,55.49,z,3.94,[(53.21,1.76,None)],mat='gallery')
    interior_wall(m,'v',42.49,10.12,13.35,z,3.94,mat='gallery')
    interior_wall(m,'v',47.63,10.12,13.35,z,3.94,mat='gallery')
    interior_wall(m,'u',13.35,42.49,47.63,z,3.94,[(44.50,.93,'gallery')],mat='gallery')
    interior_wall(m,'v',42.56,15.15,18.56,z,3.94,mat='gallery')
    for u0,u1,v0,v1 in ((34.86,42.46,10.20,18.51),(42.62,47.59,13.47,18.51),(47.71,55.41,10.22,18.51)):
        m.box(u0,u1,v0,v1,.121,.137,'maple')
        m.box(u0,u1,v0,v1,3.938,3.989,'act')
    for u0,u1 in ((35.61,41.55),(48.45,54.84)):
        for v in (11.48,15.67,17.75):
            m.tube((u0,v,3.76),(u1,v,3.76),.021,'gallery')
            for j in range(4):
                u=u0+(j+.47)*(u1-u0)/4
                m.tube((u,v,3.75),(u,v+.11,3.56),.048,'alum')
                m.tube((u,v+.11,3.56),(u,v+.15,3.515),.046,'plight')
            light(A,col1,'Rueff track-light pool',(u0+u1)/2,v,3.64,97,1.13)
    for u,v in ((36.7,14.58),(39.1,16.34),(49.9,13.75),(53.2,15.65)):
        m.box(u-.28,u+.28,v-.26,v+.26,.137,1.06,'gallery')
    for i,u in enumerate((35.98,37.55,39.25,49.45,51.05,53.18)):
        m.box(u-.43,u+.43,18.47,18.50,1.43,2.44,'ink')
        m.box(u-.37,u+.37,18.45,18.473,1.51,2.37,('paper','grey','artifact')[i%3])
    # Stylized three-dimensional bust proxy, in the photographed pedestal palette.
    m.box(45.35,46.04,7.15,7.78,.12,1.37,'stone')
    m.box(45.34,46.05,7.14,7.79,1.37,1.43,'stone')
    m.box(45.45,45.94,7.141,7.152,.81,1.02,'artifact')
    m.tube((45.69,7.45,1.43),(45.69,7.45,1.62),.253,'artifact')
    m.tube((45.69,7.45,1.62),(45.69,7.45,1.78),.14,'artifact')
    for j in range(12):
        a=-math.pi/2+j*math.pi/12
        b=a+math.pi/12
        radius=.192*math.cos((a+b)/2)
        m.tube((45.69,7.45,1.92+.20*math.sin(a)),(45.69,7.45,1.92+.20*math.sin(b)),max(.011,radius),'artifact')
    m.finish(col1)
    rail=BuildMesh(A,'F2 curved concourse balcony guards')
    for a,b in ((31.7,39.92),(51.60,59.77)):
        for z in (5.73,6.03,6.30,6.55):
            rail.tube((a,7.70,z),(b,7.70,z),.028,'alum')
        for i in range(9):
            u=a+(b-a)*i/8
            rail.tube((u,7.70,5.49),(u,7.70,6.56),.026,'alum')
    for u in (32.1,39.62,51.83,58.95):
        rail.tube((u,7.78,.12),(u,7.78,5.44),.17,'ina')
        light(A,col2,'Concourse ceiling pool',u,7.25,10.12,110,1.45)
    rail.finish(col2)


def chair(m,u,v,z,angle=0,mat='seat'):
    t=(math.cos(angle),math.sin(angle)); n=(-t[1],t[0])
    def box(a,b,c,d,low,high,key):
        points=[(u+x*t[0]+y*n[0],v+x*t[1]+y*n[1]) for x,y in ((a,c),(b,c),(b,d),(a,d))]
        m.prism(points,z+low,z+high,key)
    box(-.221,.221,-.205,.19,.39,.472,mat)
    box(-.225,.225,-.234,-.141,.458,.944,mat)
    box(-.105,.105,-.12,.12,.014,.055,'darkrail')
    box(-.055,.055,-.044,.051,.049,.404,'darkrail')
    for x in (-.249,.249):
        box(x-.021,x+.021,-.174,.171,.473,.535,'cherry')


def hansen(A,c):
    m=BuildMesh(A,'Hansen theatre - auditorium, stage and fly galleries')
    m.box(60.35,85.45,10.6,24.38,.121,.16,'black')
    m.box(60.05,86.35,24.36,36.18,.12,.196,'black')
    for u in (60.50,85.45):
        interior_wall(m,'v',u,10.61,24.34,.12,12.12,[(12.9,1.22,None),(17.51,1.25,None)],'black',.22)
        for v in (12.92,15.38,17.85,20.39,22.91):
            s=.11 if u<70 else -.11
            m.prism([(u+s,v-.87),(u+s*2.7,v-.87),(u+s*4.1,v-.13),(u+s,v+.84)],2.12,6.78,'cherry')
        m.box(u-1.10 if u>70 else u,u if u>70 else u+1.10,11.05,23.78,3.02,3.22,'cherry')
    # House rear with acoustic panels and the glazed 5.18 m control booth.
    interior_wall(m,'u',10.67,60.48,69.42,.12,12.24,[(63.05,1.29,None)],'black',.26)
    interior_wall(m,'u',10.67,78.84,85.52,.12,12.24,[(84.28,1.28,None)],'black',.26)
    m.box(69.42,78.84,10.54,10.80,.12,5.179,'black')
    m.box(69.42,78.84,10.54,10.80,6.522,12.24,'black')
    m.box(69.45,78.81,8.9,10.69,5.02,5.18,'black')
    for u in (71.14,74.3,77.26):
        m.box(u-.55,u+.55,9.61,9.96,5.64,5.73,'darkrail')
        light(A,c,'Control booth lamp',u,9.47,6.62,61,.46,(.78,.91,1.0))
    for a,b in ((61.47,69.44),(78.82,85.31)):
        m.box(a,b,10.832,10.902,4.76,6.86,'acousticred')
    m.box(69.46,78.80,10.77,10.87,4.76,5.18,'acousticred')
    m.box(69.46,78.80,10.77,10.87,5.18,6.52,'glass_t')
    for u in (69.46,71.14,72.82,74.5,76.19,77.9,78.80):
        m.box(u-.021,u+.021,10.751,10.903,5.18,6.52,'darkrail')
    for u in (63.12,67.01,71.70,76.70,81.1,84.5):
        m.tube((u,11.01,4.73),(u,11.01,4.65),.046,'plight')
        light(A,c,'Hansen rear wall pool',u,11.38,6.96,121,.67,(1.0,.73,.59))
    # Floor-level proscenium aperture and theatre side lining; below-grade orchestra pit is omitted.
    for a,b in ((60.12,68.09),(80.31,86.48)):
        m.box(a,b,24.11,24.30,.13,11.60,'black')
    m.box(68.09,80.31,24.12,24.28,8.68,11.62,'black')
    interior_wall(m,'u',36.12,60.13,86.30,.12,14.92,[(79.5,2.2,None)],'black')
    m.box(77.10,82.04,35.86,36.00,.16,5.57,'maple')
    for i in range(1,18):
        u=77.10+4.94*i/18
        m.box(u-.009,u+.009,35.845,35.863,.16,5.56,'cherry')
    for u in (60.38,85.33):
        interior_wall(m,'v',u,24.61,36.0,.12,15.10,mat='black')
        for z in (7.32,10.36,15.85,18.29,20.12):
            a,b=(u,u+1.15) if u<70 else (u-1.15,u)
            m.box(a,b,24.62,35.91,z-.16,z,'black')
            edge=b if u<70 else a
            m.tube((edge,24.62,z+.97),(edge,35.91,z+.97),.029,'darkrail')
            for j in range(1,9):
                v=24.62+j*11.29/9
                m.tube((edge,v,z),(edge,v,z+.97),.019,'darkrail')
    for v in (13.0,17.22,21.44):
        m.box(60.6,85.31,v-.42,v+.42,7.77,7.94,'black')
        for u in (63.,66.,69.,72.,75.,78.,81.,84.):
            m.tube((u,v,7.74),(u,v,7.56),.10,'black')
            m.tube((u,v,7.56),(u,v,7.52),.075,'plight')
            light(A,c,'Hansen overhead lighting',u,v,7.47,257,1.35,(1,.86,.79))
    for v in range(25,36):
        m.tube((60.6,v,20.12),(85.20,v,20.12),.043,'darkrail')

    # Trace the individual chairs illustrated on Purdue's public seating chart.
    # 287 chair symbols are visible, independent of the posted 300-person capacity.
    rows=[('BB',10,3,3),('A',11,6,6),('B',11,6,6),('C',12,6,6),('D',12,6,6),
          ('E',13,6,6),('F',13,3,3),('G',13,0,0),('H',14,5,5),
          ('J',14,5,5),('K',14,5,5),('L',8,5,5),('M',6,6,6)]
    count=0
    for i,(row,mid,west,east) in enumerate(rows):
        v=23.15-i*.86-(.58 if i>=7 else 0)
        z=.18+i*.163+(.47 if i>=7 else 0)
        for x0,x1 in ((62.05,69.14),(69.48,78.90),(79.22,86.02)):
            m.box(x0,x1,v-.43,v+.43,.157,z,'black')
        for n in range(mid):
            if row in ('L','M'):
                u=70.73+n*.58 if n<mid/2 else 77.67-(mid-n-1)*.58
            else:
                u=74.20+(n-(mid-1)/2)*.562
            chair(m,u,v,z);count+=1
        for side,num in ((-1,west),(1,east)):
            for n in range(num):
                u=74.20+side*(7.25+(n-(num-1)/2)*.57)
                offset=(abs(u-74.2)-6.0)*.19
                chair(m,u,v-offset,z,-side*.20);count+=1
        if i in (5,6):
            for u in (67.22,81.18):
                m.box(u-.24,u+.24,v-.36,v+.34,z+.001,z+.009,'cream')
        if i>0:
            for u in (69.24,79.04):
                m.box(u-.08,u+.08,v+.385,v+.42,z-.024,z,'plight')
    for side in (-1,1):
        for n in range(6):
            chair(m,61.80 if side<0 else 85.02,13.17+n*1.54,3.22,-side*.20);count+=1
    m.box(72.96,75.46,11.34,12.20,2.64,3.51,'cherry')
    m.box(73.22,75.23,11.59,12.22,3.51,3.57,'darkrail')
    assert count==287,count
    m.finish(c)
    return count


def mennen(A,c):
    m=BuildMesh(A,'Mennen Lobby and ticket office')
    x0,x1=60.04,84.72
    floorline=[(x,v_arc(x)+.30) for x in [x0]+[b for b in BREAKS if x0<b<x1]+[x1]]
    def back(x):
        return 10.52-.65*((x-72.5)/12.5)**2
    upper=[(x,back(x)) for x in sorted([x0,x1]+list(range(61,85)),reverse=True)]
    m.prism(floorline+upper,.121,.138,'sage')
    m.prism(floorline+upper,3.53,3.60,'act')
    door_centres=(65.5,81.9)
    for a in range(61,84):
        b=a+1
        ya,yb=back(a),back(b)
        door=any(a-.01<x<b+.01 for x in door_centres)
        m.prism([(a,ya-.12),(b,yb-.12),(b,yb+.09),(a,ya+.09)],2.37 if door else .12,3.53,'mauve')
        if door:
            m.prism([(a+.07,ya-.13),(b-.07,yb-.13),(b-.07,yb-.08),(a+.07,ya-.08)],.124,2.36,'cherry')
        m.prism([(a,ya-.39),(b,yb-.39),(b,yb-.12),(a,ya-.12)],2.77,3.11,'cherry')
    for u in (67.83,77.2):
        m.box(u-1.04,u+1.04,8.49,9.01,.14,.42,'cherry')
        m.box(u-1.08,u+1.08,8.45,9.05,.419,.56,'forest')
    m.box(71.57,72.43,10.355,10.388,1.26,2.22,'cherry')
    m.box(71.63,72.37,10.336,10.356,1.34,2.15,'portrait')
    interior_wall(m,'u',7.8,60.20,64.45,.12,3.48,[(62.10,1.20,None)],'mauve')
    m.box(60.9,63.84,7.20,7.55,.34,1.11,'cherry')
    m.box(60.86,63.89,7.17,7.58,1.10,1.20,'cherry')
    for u in (62.2,66.9,72.0,77.1,82.0):
        for v in (7.0,9.15):
            if v>v_arc(u)+.36:
                strip(m,u,v,3.53)
                light(A,c,'Mennen lobby downlight',u,v,3.43,126,1.27)
    sign(A,c,'NANCY T. HANSEN THEATRE',73.20,10.378,2.572,.285)
    sign(A,c,'TICKETS',62.26,7.68,2.36,.20)
    m.finish(c)


def mallett(A,c):
    m=BuildMesh(A,'Mallett blue drum lobby and black-box theatre')
    c_u,c_v=58.56,40.55
    # Curved portal soffit and flat rear portrait wall between the angled soundlocks.
    ring=[(c_u+4.01*math.cos(math.pi+i*math.pi/24),c_v+2.31*math.sin(math.pi+i*math.pi/24))
          for i in range(25)]
    ring+= [(62.57,41.06),(54.55,41.06)]
    m.prism(ring,.121,.139,'trrt')
    m.prism(ring,3.06,3.26,'navy')
    interior_wall(m,'u',40.52,54.69,62.42,.12,3.06,[(55.4,1.12,'cherry'),(61.70,1.12,'cherry')],'navy',.18)
    for u in (54.89,62.20):
        interior_wall(m,'v',u,38.78,40.47,.12,3.08,mat='navy',t=.25)
    m.tube((58.57,39.20,3.052),(58.57,39.20,3.016),.61,'plight')
    m.box(58.06,59.08,40.40,40.44,1.11,1.87,'cherry')
    m.box(58.13,59.01,40.383,40.406,1.18,1.81,'portrait')
    sign(A,c,'CAROLE AND GORDON',58.56,40.408,2.46,.133)
    sign(A,c,'MALLETT THEATRE',58.56,40.407,2.17,.25)
    light(A,c,'Mallett oculus',58.57,39.22,3.00,157,1.23,(.85,.91,1.0))
    # In-the-round capacity depends on configuration. This is a 120-seat thrust setup.
    u0,u1,v0,v1=51.23,66.98,41.03,59.18
    for u in (u0,u1):
        interior_wall(m,'v',u,v0,v1,.12,10.21,mat='black',t=.18)
    for v in (v0,v1):
        interior_wall(m,'u',v,u0,u1,.12,10.21,[(55.38,1.05,None),(61.79,1.05,None)] if v<v1 else (),mat='black')
    m.box(u0,u1,v0,v1,.122,.158,'black')
    m.box(54.77,63.22,53.14,58.50,.158,.31,'black')
    m.box(56.91,61.11,48.74,53.15,.16,.31,'black')
    for a,b,y,d in ((u0,u1,v0,v0+1.05),(u0,u1,v1-1.05,v1),(u0,u0+1.08,v0+1.06,v1-1.06),
                    (u1-1.08,u1,v0+1.06,v1-1.06)):
        m.box(a,b,y,d,4.07,4.27,'black')
    for u in (u0+1.10,u1-1.10):
        for z in (4.64,5.00,5.26):
            m.tube((u,v0+1.07,z),(u,v1-1.07,z),.023,'darkrail')
        for v in range(43,59,2):
            m.tube((u,v,4.27),(u,v,5.27),.021,'darkrail')
    stair(m,'v',43.11,49.18,51.28,52.32,.16,4.27,23,material='black')
    for i in range(47):
        u=u0+.33*i
        m.tube((u,v0,6.10),(u,v1,6.10),.0065,'darkrail')
    for i in range(56):
        v=v0+.32*i
        m.tube((u0,v,6.10),(u1,v,6.10),.0065,'darkrail')
    for u in (54.1,58.9,63.7):
        for v in (44.1,48.2,52.2,56.9):
            m.tube((u,v,6.31),(u,v,6.14),.11,'black')
            light(A,c,'Black box adjustable light',u,v,5.96,210,1.0,(.94,.87,1.0) if u<56 else (1.0,.83,.72))
    seats=0
    for row in range(4):
        v=46.92-.83*row
        z=.16+.20*row
        m.box(53.33,65.05,v-.41,v+.42,.158,z,'black')
        for i in range(12):
            chair(m,54.25+.865*i,v,z);seats+=1
    for sign_ in (-1,1):
        for row in range(3):
            u=58.99+sign_*(4.17+.76*row)
            z=.16+.19*row
            m.box(u-.365,u+.365,47.26,54.95,.158,z,'black')
            for n in range(12):
                chair(m,u,47.54+.64*n,z,sign_*math.pi/2);seats+=1
    assert seats==120
    m.finish(c)
    return seats


def studios(A,cols):
    m=BuildMesh(A,'Dance 1179, paired movement studios and scene shop')
    for u0,u1,v0,v1,zmax in ((19.21,31.42,5.99,23.41,4.80),(31.67,40.27,39.27,50.56,9.3),
                              (40.51,49.65,39.27,50.56,9.3)):
        m.box(u0,u1,v0,v1,.121,.141,'scrim')
        m.box(u0,u1,v0,v1,zmax,zmax+.07,'act')
        for x in (u0,u1):
            interior_wall(m,'v',x,v0,v1,.12,zmax,mat='ina')
        for v in (v0,v1):
            if v==v1 and v1>40:
                continue
            interior_wall(m,'u',v,u0,u1,.12,zmax,[(u0+.93,.95,'cherry')] if v==v0 else (),mat='ina')
        for i in range(7):
            x=u0+.25+(u1-u0-.50)/7*i
            xx=u0+.25+(u1-u0-.50)/7*(i+1)
            m.box(x+.012,xx-.010,v0+.104,v0+.116,.27,2.45,'glass_t')
        m.tube((u0+.30,v0+.24,1.07),(u1-.30,v0+.24,1.07),.035,'cherry')
        for x in (u0+.38,(u0+u1)/2,u1-.38):
            m.tube((x,v0+.13,1.0),(x,v0+.24,1.07),.018,'alum')
        for v in (v0+2.50,(v0+v1)/2,v1-2.5):
            for u in (u0+2,(u0+u1)/2,u1-2):
                strip(m,u,v,zmax)
                light(A,cols[0],'Dance studio lighting',u,v,zmax-.1,132,1.1)
    for v in (43.4,47.80,52.34,56.61,60.1):
        for u in (81.,88.3):
            table(m,u,v,.12,2.04,.92)
        m.tube((80.5,v,9.93),(92.00,v,9.93),.085,'darkrail')
        light(A,cols[0],'Scene shop overhead',86.8,v,9.79,295,1.18)
    m.finish(cols[0])

    upper=BuildMesh(A,'Costume and design labs, stepped SW classrooms, and weaving and drawing studios')
    for v in (42.9,47.0,51.45,55.82,59.1):
        table(upper,72.15,v,5.49,2.15,1.17)
        table(upper,76.2,v,5.49,1.69,1.06)
        light(A,cols[1],'Costume lab troffer',74.2,v,8.54,127,1.2)
        strip(upper,74.2,v,8.64)
    for u in (36.9,52.7):
        for v in (16.3,20.3,23.7,27.6):
            table(upper,u,v,5.49,1.72,.74)
            light(A,cols[1],'Design teaching ceiling pool',u,v,8.54,112,1.1)
    for u in (7.1,20.0):
        for r in range(4):
            v=7.6+.92*r
            z=5.49+.135*r
            upper.box(u-.47,u+7.09,v-.46,v+.46,5.49,z,'grey')
            for i in range(9):
                x=u+.73*i
                chair(upper,x,v,z,math.pi,'forest')
                upper.box(x-.30,x+.30,v-.38,v-.18,z+.696,z+.731,'maple')
        for v in (7.1,9.35,11.60):
            light(A,cols[1],'Tiered studio lighting',u+3,v,9.90,179,1.42)
    for v in (7.65,10.78,13.91,17.04,20.17,23.3):
        for z in (9.38,10.22):
            upper.tube((7.12,v,z),(30.67,v,z),.052,'act')
        for i in range(17):
            x=7.18+i*1.35
            upper.tube((x,v,9.40),(x+.65,v,10.19),.027,'act')
            upper.tube((x+.65,v,10.19),(x+1.35,v,9.40),.027,'act')
    upper.finish(cols[1])
    z=10.36
    m=BuildMesh(A,'Third floor drawing, weaving and design studio fit-out')
    for u in (6.6,14.6,23.9,31.6,40.2,48.8,57.4,67.6,77.8,86.8):
        for v in (41.7,46.5):
            table(m,u,v,z,1.48,.78)
            table(m,u+1.55,v,z,1.10,.72)
        light(A,cols[2],'Upper studio troffer',u,45.2,13.28,152,1.25)
        strip(m,u,45.2,13.40)
    for cu,cv in ((8.2,30.06),(16.0,30.22)):
        for i in range(7):
            a=i*math.tau/7
            u,v=cu+2.45*math.cos(a),cv+2.08*math.sin(a)
            for x in (u-.18,u+.18):
                m.tube((x,v-.07,z),(u,v,z+1.68),.024,'maple')
            m.tube((u,v+.29,z),(u,v,z+1.66),.024,'maple')
            m.box(u-.28,u+.28,v-.058,v-.025,z+.65,z+1.34,'paper')
        light(A,cols[2],'Figure studio light',cu,cv,13.26,196,1.25)
    for u in (53.4,54.7,55.99):
        for v in (41.85,46.70):
            for x in (u-.30,u+.30):
                for y in (v-.30,v+.30):
                    m.box(x-.031,x+.031,y-.031,y+.031,z,z+1.24,'maple')
                m.tube((u-.29,v,z+.81),(u+.29,v,z+.81),.032,'cherry')
            for i in range(13):
                x=u-.266+i*.043
                m.tube((x,v-.30,z+1.03),(x,v+.31,z+.82),.005,'paper')
    m.finish(cols[2])


def build_interior(A):
    root=bpy.data.collections.new('Interior_Pao_Hall')
    A.col.children.link(root)
    levels_coll=[]
    for n in (1,2,3):
        c=bpy.data.collections.new(f'Pao F{n}')
        root.children.link(c)
        levels_coll.append(c)
    theatres=bpy.data.collections.new('Pao theatres')
    root.children.link(theatres)
    h=bpy.data.collections.new('Hansen auditorium and tower')
    theatres.children.link(h)
    m=bpy.data.collections.new('Mallett theatre and lobby')
    theatres.children.link(m)
    slabs(A,levels_coll)
    levels(A,levels_coll)
    grand_and_galleries(A,*levels_coll[:2])
    mennen(A,levels_coll[0])
    hc=hansen(A,h)
    mc=mallett(A,m)
    studios(A,levels_coll)
    A.root['interior_evidence']='Purdue Theatre Facilities and Rueff Galleries plan, with room-level approximations'
    return {'finished_z_m':FLOOR_LEVELS,'f2_cutout_regions':['atrium','Hansen','Mallett','scene shop','movement studios','stair towers'],
            'Hansen_chart_seat_symbols_mapped':hc,'Hansen_published_capacity':300,'Mallett_flexible_setup':mc,
            'below_grade_modeled':False,
            'evidence':['https://www.cla.purdue.edu/theatre/documents/PurdueTheatreFacilities.pdf',
                        'https://www.cla.purdue.edu/academic/rueffschool/rueffgalleries/Requests/index.html']}


# ---------------------------------------------------------------- build
base_sha = hashlib.sha256(open(BASE, 'rb').read()).hexdigest()
if base_sha != 'b7b9c7be7abad3ad2c25588b299330ff721d81bcb47ced1ed2aa6c7d6e04378d':
    raise RuntimeError(f'Unexpected starting asset: {base_sha}')
if os.path.normcase(BASE) == os.path.normcase(OUT):
    raise ValueError('Output must be a separate file')
A = K.Asset(BASE, BID, prefix='YKPAO')

kept = [o for o in A.col.all_objects if not o.name.startswith('AssetRoot')]
if A.root is None:
    root = bpy.data.objects.new('AssetRoot', None)
    root.empty_display_type = 'PLAIN_AXES'
    A.col.objects.link(root)
    root.matrix_world = Matrix.Identity(4)
    A.root = root
materials(A)
setup_interior_materials(A)
K.Wing.build = build_envelope
K.box = envelope_box
WG = {
    'south': K.Wing(A, 'SouthWing', SOUTH, 0.0, H['south'][0], 'brick'),
    'main': K.Wing(A, 'MainBand', MAIN, 0.0, H['main'][0], 'buff'),
    'nw': K.Wing(A, 'NWBlock', NW, 0.0, H['nw'][0], 'buff'),
    'ne': K.Wing(A, 'NEBlock', NE, 0.0, H['ne'][0], 'buff'),
    'dock': K.Wing(A, 'Dock', DOCK, 0.0, H['dock'][0], 'buff'),
}
C = dict(K=K, A=A, WG=WG, acc=acc, op=op, strips=strips, vstrips=vstrips, chord_s=chord_s, v_arc=v_arc,
         BREAKS=BREAKS, H=H, SOUTH=SOUTH, MAIN=MAIN, BOXA=BOXA, FLY=FLY, BOXC=BOXC, TOWER_W=TOWER_W,
         TOWER_E=TOWER_E, NW=NW, NE=NE, DOCK=DOCK, CANOPY=CANOPY, CEN=CEN, RAD=RAD)
P2.run(C)
P3.run(C)
WG['south'].build()
P2.south_roof(C)                     # open parapet ring: no parapet against the L3 step wall (v 24.4)
ROOFS = [('main', MAIN, 'buff', 'bronze', 'roof_grey'),
         ('nw', NW, 'buff', 'bronze', 'roof_grey'), ('ne', NE, 'buff', 'bronze', 'roof_grey'),
         ('dock', DOCK, 'buff', 'bronze', 'roof_grey')]
for key, P, wall, cop, deck in ROOFS:
    WG[key].build()
    z, top = H[key]
    K.flat_roof(A, WG[key].name, P, z, parapet=top - 0.08 - z, coping=0.08, wall_mat=wall, coping_mat=cop,
                deck_mat=deck, thick=0.35)
flush(A)
new_objs = [o for o in A.col.all_objects if o.name.startswith('YKPAO_')]

cut_shared_roof(A, 'YKPAO_South', BOXC, 10.5, 11.05)
cut_shared_roof(A, 'YKPAO_MainBand', FLY, 15.40, 15.90)
interior_report = build_interior(A)
for o in new_objs:
    if o.type == 'MESH':
        o.data.transform(M_UV)
for o in A.col.all_objects:
    if o is not A.root:
        o.parent = A.root
        o.matrix_parent_inverse = Matrix.Identity(4)
        o['ykp_sp_evidence'] = P3.evidence(o.name) if o.name.startswith('YKPAO_') else 'kept first-pass interior'

# ---------------------------------------------------------------- report
VOLS = [(SOUTH, H['south'][0]), (MAIN, H['main'][0]), (BOXA, 21.0), (FLY, 23.5), (BOXC, 13.48), (NW, 10.7),
        (NE, 10.75), (TOWER_W, 14.72), (TOWER_E, 14.72)]
bpy.context.view_layer.update()
for o in kept:
    bad = 0
    for v in o.data.vertices:
        w = o.matrix_world @ v.co
        u, vv = to_uv(w.x, w.y)
        if not any(pip(P, u, vv) and w.z < zt - 0.03 for P, zt in VOLS):
            bad += 1
    if bad:
        print('INTERIOR_OUTSIDE', o.name, bad, 'of', len(o.data.vertices))
lo = Vector((1e9, 1e9, 1e9)); hi = -lo
for o in A.col.all_objects:
    if o.type == 'MESH':
        zmin = 1e9
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
            zmin = min(zmin, w.z)
        if zmin < -0.001:
            print('YKP_BELOW_GRADE', o.name, round(zmin, 4))
print('YKP_OBJECTS', len(A.col.all_objects), 'new', len(new_objs), 'kept', len(kept))
print('YKP_BOUNDS', [round(c, 3) for c in lo], [round(c, 3) for c in hi])
if OUT:
    A.path = OUT
    A.save()
    print('YKP_SAVED', OUT)
    sha = hashlib.sha256(open(OUT, 'rb').read()).hexdigest()
    with open(REPORT, 'w', encoding='utf-8') as stream:
        json.dump({'revision':'r04','baseline_sha256':base_sha,'sha256':sha,
                   'bounds_min':list(lo),'bounds_max':list(hi),
                   'objects':len(A.col.all_objects),'interior':interior_report}, stream, indent=2)
else:
    print('YKP_DRY_RUN (not saved)')

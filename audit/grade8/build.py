"""Blender 5.3 background script. Pass rank, original blend path and output path after --."""
from pathlib import Path
import json,sys,hashlib,bpy,math
from mathutils import Vector
folder=Path(__file__).resolve().parent
rank,src,dst=sys.argv[sys.argv.index('--')+1:]
rec=json.loads((folder/'queue.json').read_text(encoding='utf8'))[rank]
assert hashlib.sha256(Path(src).read_bytes()).hexdigest()==rec['old']
bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()),use_scripts=False,load_ui=False)
exec((folder.parent/'solo_pass7/components.py').read_text().split('def finish():')[0]+(folder.parent/'solo_pass7/components.py').read_text().split("compress=True)\n")[1])
rank=int(rank)
OX=OY=0
def xyz(u,v,z):return (OX+u*U[0]+v*V[0],OY+u*U[1]+v*V[1],z)
def origin(x,y,deg=0):
 global OX,OY
 OX,OY=x,y;orient(deg)
views=[]
def view(p,q,lens=21):views.append([xyz(*p),xyz(*q),lens])
def storey(j,z,rise):
 global level,F,H
 level=j;F=z;H=rise-.18
def slab(x1,x2,y1,y2,m=wood,hole=None):
 def part(l,r,b,t):
  if min(r-l,t-b)>.01:rect('Finished floor',l,r,b,t,F-.07,.14,m)
 if hole:
  l,r,b,t=hole;part(x1,l,y1,y2);part(r,x2,y1,y2);part(l,r,y1,b);part(l,r,t,y2)
 else:part(x1,x2,y1,y2)
def ceiling(x1,x2,y1,y2):
 rect('Acoustic ceiling',x1,x2,y1,y2,F+H+.016,.032,white)
def panel(x,y,w=1.6):
 B('Light housing',x,y,F+H-.055,w+.08,.45,.11,frame)
 B('Diffuser',x,y,F+H-.12,w,.39,.035,light)
def screen(x,y,w=2.5):
 B('Display surround',x,y,F+1.73,w,.12,1.45,frame)
 B('Display',x,y-.069,F+1.73,w-.1,.024,1.35,navy)
 for j in range(4):B('Slide',x-w*.14,y-.085,F+2.06-j*.18,w*(.55-.06*j),.012,.045,gold if not j else white)
 for j in range(4):B('Plot',x+w*.22+j*.115,y-.086,F+1.32+j*.065,.08,.013,.16+j*.13,blue if j%2 else gold)
def terminal(x,y):
 B('Monitor',x,y,F+1.19,.64,.052,.4,frame)
 B('Desktop',x,y-.032,F+1.19,.59,.015,.35,blue)
 B('Monitor foot',x,y,F+.91,.08,.055,.2,steel)
 B('Keyboard',x,y-.22,F+.835,.42,.15,.03,frame)
def seminar(x,y,cols=3,rows=3,pcs=False):
 for j in range(rows):
  for k in range(cols):
   xx=x+(k-(cols-1)/2)*2.65;yy=y+j*1.65
   table(xx,yy,2.14,.7,stone)
   for dx in (-.51,.51):
    chair(xx+dx,yy-.61,pi,blue)
    if pcs:terminal(xx+dx,yy+.075)
  panel(x,y+j*1.65,2.55)
def rail(x,y,w):
 B('Rail cap',x,y,F+1.05,w,.08,.09,dark)
 for j in range(int(w/.24)+1):B('Spindle',x-w/2+j*w/int(w/.24),y,F+.52,.03,.03,1.04,frame)
def counter(x,y,w,title):
 B('Desk',x,y,F+.52,w,.88,1.04,dark)
 for k in range(int(w/.12)):B('Reeded oak',x-w/2+.065+k*.12,y-.46,F+.49,.066,.06,.94,wood)
 B('Return counter',x,y,F+1.065,w+.14,1.04,.08,stone)
 B('Nameplate',x,y-.51,F+.65,w*.79,.034,.37,navy)
 label(title,x,y-.54,F+.65,min(.19,w*1.05/len(title)),gold)
 for dx in (-w*.27,w*.27):
  B('Desk screen',x+dx,y,F+1.41,.52,.072,.34,frame)
  B('Support',x+dx,y,F+1.18,.065,.09,.18,steel)
  chair(x+dx,y+.99,0,navy)
def plant(x,y):
 disk('Planter',x,y,F+.26,.27,.52,stone)
 for k in range(7):
  u=x+.23*cos(k*2.4);v=y+.23*sin(k*2.4)
  rod('Branch',(x,y,F+.46),(u,v,F+.85+k*.08),.017,dark)
  rod('Leaves',(u,v,F+.77+k*.08),(u+.12*cos(k*2.4),v+.12*sin(k*2.4),F+1.12+k*.08),.08,moss)
def trim(x,y,w,h,z=0):
 B('Lintel',x,y,z+h+.085,w+.35,.25,.17,stone)
 B('Sill',x,y,z-.07,w+.27,.32,.14,stone)
 for dx in (-w/2,0,w/2):B('Mullion',x+dx,y,z+h/2,.052,.13,h,frame)
 B('Transom',x,y,z+h*.69,w,.12,.055,frame)
def finish_asset():
 for existing in asset.all_objects:
  if existing.type=="MESH":existing.data.validate(verbose=True)
 for (lev,name,m),(vs,fs) in batch.items():
  ob=mesh(f'Fitout {lev} {name} {m.name}',vs,fs,m,i)
  if name in ('Tabletop','Desk','Chairs','Upholstery','Duvet','Pillow','Cocktail table','Headboard','Vanity','Throw','Armrests','Return counter'):
   mod=ob.modifiers.new('Soft edges','BEVEL');mod.width=.018;mod.segments=2
 bpy.context.preferences.filepaths.save_version=0
 bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(Path(dst).resolve()),compress=True,relative_remap=False)
 Path(dst).with_suffix('.views.json').write_text(json.dumps(views))
exec((folder.parent/'grade7/common.py').read_text())
exec((folder/'detail.py').read_text())
exec((folder/'plans.py').read_text())
finish_asset()

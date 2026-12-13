storey(0,.11,6.61)
clay=mat('Clay',(.49,.17,.085))
leaf=mat('Young foliage',(.24,.48,.07))
slab(-46.96,-35.51,-26.78,45.74,tile);ceiling(-46.96,-35.51,-26.78,45.74)
for k in range(6):
 y=-26.74+k*12.04
 wall('x',y+11.97,-46.9,-35.54,[(-37,1.79)],sage)
 kitchen(-46.02,y+11.36,9)
 for v in [y+3,y+7]:
  table(-42.03,v,5.2,1.35,steel);panel(-42,v,4)
  for u in range(7):
   x=-44+u*.64
   disk('Clay pot',x,v,1.06,.22,.34,clay);disk('Lip',x,v,1.22,.24,.075,clay)
   disk('Soil',x,v,1.26,.197,.04,dark)
   for g in range(5):
    a1=g*2.4
    rod('Leaves',(x,v,1.27),(x+.22*cos(a1),v+.22*sin(a1),1.47+.071*g),.072,leaf if g%2 else moss)
 label('PLANT SCIENCES   /   '+str(k+1),-42,y+11.83,3.33,.39,white)
 hvac(-41,y+4,7.04)
for k,(l,r,b,t) in enumerate([(14,47.57,48.21,60.34),(-35.12,47.24,33.52,46.29),(-35.12,47.24,16.29,32.67),(-35.12,47.24,2.45,13.31),(-25.98,47.24,-13.08,-2.02),(-25.98,47.24,-27.56,-16.7),(-30.27,31.24,-60.76,-35.86)]):
 for y in [b+.44,t-.44]:
  for z in [.61,.91,2.82]:B('Supply pipe',(l+r)/2,y,z,r-l,.095,.095,steel)
  for x in range(int(l)+1,int(r),5):
   B('Upright',x,y,1.61,.072,.09,3.22,frame)
   B('Drip feed',x,y+.14,2.63,.052,.34,.055,blue)
  B('Cooling bank',r+.08,y+(.94 if y<t-1 else -.94),2.25,.29,2.13,1.95,frame)
  cy=y+(.94 if y<t-1 else -.94)
  rod('Fan casing',(r+.21,cy,2.25),(r+.32,cy,2.25),.846,steel,N=32)
  for n in range(8):
   q=n*pi/4
   rod('Blade',(r+.33,cy,2.25),(r+.33,cy+.69*cos(q),2.25+.69*sin(q)),.104,frame)
  for n in range(9):B('Grille',r+.47,cy,1.56+n*.17,.061,1.81,.036,steel)
 mid=(t+b)/2
 B('Entry frame',r+.12,mid,1.46,.28,2.69,2.92,frame)
 for n in [-1,1]:
  B('Door',r+.28,mid+n*.622,1.39,.09,1.16,2.62,glass)
  B('Pull',r+.38,mid+n*.16,1.36,.13,.05,.75,steel)
  B('Kick plate',r+.34,mid+n*.622,.35,.08,1.16,.43,steel)
 B('Range ID',r+.29,mid,3.07,.23,3.74,.55,moss)
 label('RANGE  '+str(k*2+1).zfill(2),r+.427,mid,3.06,.38,white,pi/2)
 for x in range(int(l)+4,int(r)-1,9):
  B('Controller',x,mid+.81,1.87,.75,.21,.54,stone)
  B('Sensor',x,mid+.68,1.87,.58,.06,.36,navy)
  B('Readout',x,mid+.64,1.87,.44,.018,.1,leaf)
  B('Support',x,mid+.91,1.16,.074,.08,2.32,steel)
view((62,27,5),(47,39,2.54),25)
view((40.2,39.13,1.84),(33,36.2,1.57))
view((-45.74,-25.78,1.91),(-41,-21,1.61))
view((10.1,7.16,1.83),(16,5.2,1.67))
for y in [-22,-10,2,14,26,38]:
 for k in range(3):side(-47.12,y+2.75*k,2.07,1.86,2.44)
B('Institute sign',-47.43,9.47,4.59,.31,9,.99,moss)
label('LIFE SCIENCE RANGES',-47.61,9.47,4.59,.63,white,-pi/2)
pots=next(o for o in asset.all_objects if o.name=='Pots')
for f in pots.data.polygons:
 p=pots.matrix_world@f.center
 if p.z<1.32 or f.normal.z<.9:continue
 for k in range(7):
  theta=2.4*k+p.x
  u,v=cos(theta),sin(theta)
  h=p.z+.13+k*.059
  verts=[(p.x,p.y,h),(p.x+u*.14-v*.085,p.y+v*.14+u*.085,h+.076),(p.x+u*.31,p.y+v*.31,h+.20),(p.x+u*.14+v*.085,p.y+v*.14-u*.085,h+.076),(p.x+u*.15,p.y+v*.15,h+.15)]
  vs,fs=batch[(level,'Seedling',leaf if k%3 else moss)]
  b=len(vs);vs.extend(verts)
  for n in range(4):fs.append((b+n,b+(n+1)%4,b+4))

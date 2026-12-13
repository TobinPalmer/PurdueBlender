# Delta Gamma. Work in campus coordinates. Plan from the Chapter 3 survey.
import bmesh
origin(0,0)
level='1959'
shell=bpy.data.objects['House_301840872']
wall=shell.data.materials[0]
masonry(wall)
# Remove the unsupported south portico and its detached decorations.
for ob in list(asset.all_objects):
 if (ob.type=='FONT' and ob.location.y<0) or ob.name.startswith(('Hip roof','Fitout 0 Chimney','Fitout 0 Crown','Column','Fitout 1 Portico','Fitout 1 Inscription','Fitout 1 Column','Fitout Detail Shutter','Fitout Detail Louvre','Fitout Detail Dentil','Fitout 0 Cornice')):
  remove(ob);continue
 if ob.type!='MESH':continue
 l,r,b,t,z,h=boxbounds(ob)
 if t<-2:remove(ob);continue
 if ob!=shell and b>=-2:continue
 bm=bmesh.new();bm.from_mesh(ob.data)
 cut=set()
 for v in bm.verts:
  if (ob.matrix_world@v.co).y<(-.81 if ob==shell else -2):cut.add(v)
 if ob==shell:
  for f in bm.faces:
   if (f.material_index==1 and -.65<(ob.matrix_world@f.calc_center_median()).y<-.41 and -392.31<(ob.matrix_world@f.calc_center_median()).x<-390.14) or f.material_index in [2,5,6] or (f.material_index==4 and (ob.matrix_world@f.calc_center_median()).y<0):cut.update(f.verts)
 todo=list(cut)
 while todo:
  v=todo.pop()
  for e in v.link_edges:
   q=e.other_vert(v)
   if q not in cut:cut.add(q);todo.append(q)
 bmesh.ops.delete(bm,geom=list(cut),context='VERTS')
 if bm.verts:bm.to_mesh(ob.data)
 else:remove(ob)
 bm.free()
assert len(shell.data.polygons)>=14
stucco=mat('Warm greige',(.551,.478,.395))
shingle=mat('Brown architectural shingle',(.188,.134,.102))
membrane=mat('EPDM',(.021,.024,.028))
trim=mat('Porcelain trim',(.82,.803,.737))
def sheet(n,vs,m,d=.067):
 ob=mesh(n,vs,[list(range(len(vs)))],m)
 ob.modifiers.new('Thickness','SOLIDIFY').thickness=d
 return ob
# Fascia infill above the existing second-floor datum.
B('Attic brick',-391.01,14.411,7.593,22.414,29.461,1.023,wall,-.01486)
B('Higher eastern plate',-387.68,14.366,8.35,15.749,29.455,.716,wall,-.01486)
l,r,b,t=-402.9,-379.12,-.88,29.762
L,R,S,T=-395.60,-385.85,5.75,23.25
B('Membrane',-390.725,14.5,10.694,9.75,17.5,.113,membrane)
for x in [L,R]:B('Deck flashing',x,14.5,10.822,.127,17.64,.232,frame)
for y in [S,T]:B('Deck flashing',-390.725,y,10.822,9.77,.131,.232,frame)
for y,q,peak,sg in [(b,S,10.93,-1),(t,T,10.85,1)]:
 sheet('Main hip',[(l,y,8.06),(L,y,8.06),(L,q,10.75)],shingle)
 sheet('Main hip',[(L,y,8.8),(r,y,8.8),(R,q,10.75),(L,q,10.75)],shingle)
 for x,w,z in [(-399.25,7.3,8.06),(-387.36,16.48,8.8)]:
  B('Boxed eave',x,y-sg*.344,z-.117,w,.8,.226,trim)
  B('Gutter',x,y+sg*.063,z-.042,w,.129,.134,stone)
 # Local cross gable. Ridges terminate at the raised deck.
 m=-395.55
 sheet('Gable', [(-399.50,y,8.023),(m,y,peak),(-392.8,y,8.76),(-392.8,y,7.93)],wall)
 for x,z in [(-399.5,8.06),(-392.8,8.8)]:
  sheet('Gable roof',[(x,y+sg*.133,z),(m,y+sg*.133,peak),(m,q,10.75),(x,q,9.35 if x<m else 10.39)],shingle)
  rod('Bargeboard',(x,y+sg*.178,z),(m,y+sg*.178,peak),.086,trim,N=8)
 for j in range(13):B('Attic louver',m,y+sg*.13,9.044+j*.097,2.48-.177*j,.146,.063,white)
for x,u,z,sg in [(l,L,8.06,-1),(r,R,8.8,1)]:
 sheet('Side hip',[(x,b,z),(x,t,z),(u,T,10.75),(u,S,10.75)],shingle)
 for a0,a1 in ([(b,12.52),(15.89,t)] if sg>0 else [(b,t)]):
  B('Side eave',x-sg*.343,(a0+a1)/2,z-.119,.859,a1-a0,.23,white)
  B('Side gutter',x+sg*.063,(a0+a1)/2,z-.047,.139,a1-a0,.151,stone)
for y,z in [(3.52,11.66),(22.60,12.41)]:
 x=-385.1
 B('Chimney',x,y,(8+z-.48)/2,.75,.95,z-.48-8,wall)
 for k in range(3):B('Corbel',x,y,z-.731+k*.102,.783+k*.066,.98+k*.066,.093,wall)
 B('Crown',x,y,z-.411,1.022,1.201,.136,stone)
 for off in [-.219,.219]:
  B('Clay flue',x,y+off,z-.18,.32,.305,.359,brick)
  B('Throat',x,y+off,z,.257,.243,.006,frame)
for x,y in [(-393,9.7),(-388.2,9.8),(-393.2,17.1),(-388.2,17.1)]:
 B('Skylight curb',x,y,10.85,1.163,1.163,.231,steel)
 ob=box('Opal dome',x,y,11.011,1.06,1.06,.231,white);soften(ob,.112)
for y in [8,14,19]:
 disk('Roof vent',-390.7,y,10.976,.117,.451,steel)
 disk('Vent cap',-390.7,y,11.20,.185,.07,steel)
# Georgian south elevation
for j,x in enumerate([-399.78,-396.174,-391.234,-386.82,-382.464]):
 y=-.157-(x+402.442)*.0149
 for z in (2.056,5.528):
  w=1.24;h=1.932
  B('Casing',x,y-.084,z,w+.174,.154,h+.18,trim)
  B('Sash',x,y-.179,z,w,.067,h,vision)
  for k in range(-1,2):B('Glazing bar',x+k*.311,y-.225,z,.033,.048,h,trim)
  for k in range(-1,2):B('Meeting rail',x,y-.225,z+k*.481,w,.044,.042,trim)
  B('Stone sill',x,y-.166,z-1.074,1.574,.324,.09,stone)
  if j>=2:
   for side in [-1,1]:
    u=x+side*.944
    B('Shutter',u,y-.149,z,.395,.136,2.047,trim)
    for k in [-1,1]:B('Field',u,y-.228,z+k*.486,.293,.037,.856,white)
# E09 barrel vault with radial muntins and standing seams
level='Waldron'
cy=14.206
def arch(x,ry,rz,k):return (x,cy+ry*cos(k*pi/24),8.445+rz*sin(k*pi/24))
for k in range(24):
 sheet('Barrel', [arch(x,1.65,1.385,j) for x,j in [(-379.012,k),(-383.25,k),(-383.25,k+1),(-379.012,k+1)]],membrane)
 for x in [-379.011,-380.19,-380.84,-381.49,-382.14]:
  rod('Metal seam',arch(x,1.66,1.394,k),arch(x,1.66,1.394,k+1),.023,frame,N=6)
 rod('Lunette',arch(-379.101,.986,1.123,k),arch(-379.101,.986,1.123,k+1),.052,trim,N=8)
for x,w,h,m in [(-379.154,1.637,1.377,stucco),(-379.128,.967,1.117,vision)]:
 sheet('Arched head',[arch(x,w,h,j)for j in range(25)],m,.026)
for k in [4,8,12,16,20]:rod('Fanlight',(-379.094,cy,8.448),arch(-379.094,.971,1.117,k),.019,white)
B('Pavilion',-379.964,cy,4.211,1.061,9.34,8.436,stucco)
B('Tower',-379.837,cy,4.214,1.287,3.244,8.452,stucco)
for y in [11.156,cy,17.256]:
 main=y==cy
 x=-379.158 if main else -379.397
 w=1.809 if main else .989
 B('Portal',x,y,2.553,.18,w+.309,3.126,trim)
 B('Entry glazing',x+.105,y,2.513,.061,w,2.922,glass)
 for k in range(2 if main else 1):
  u=y+(.453*(2*k-1) if main else 0)
  B('Door',x+.165,u,2.09,.078,.89,2.14,white)
  for j in range(2):
   for v in [-.2,.2]:B('Door field',x+.217,u,1.551+j*.993,.059,.312,.827,cream)
  B('Brass pull',x+.277,u+(.295 if not k else -.295),2.116,.059,.055,.309,gold)
 for j in range(7):B('Leaded light',x+.153,y+w*(j-3)*.144,3.367,.063,.027,.392,white)
 for j in range(3):B('Entablature',x+.103,y,3.789+.104*j,.285+.042*j,w+.544+.085*j,.104,trim)
 B('Keystone',x+.325,y,3.832,.135,.263,.487,stone)
 for k in ([-1,0,1] if main else [0]):
  u=y+.773*k
  B('Surround',x+.043,u,6.492,.192,.794,1.889,trim)
  B('Glazing',x+.15,u,6.492,.049,.684,1.75,vision)
  for d in [-1,0,1]:B('Sash rail',x+.19,u,6.492+d*.433,.042,.717,.034,white)
  for d in [-1,1]:B('Sash bar',x+.19,u+d*.119,6.492,.042,.033,1.75,white)
 B('Lintel',x+.154,y,7.547,.3,2.64 if main else 1.185,.141,trim)
for y in [9.601,12.533,15.876,18.793]:
 B('Pilaster',-379.348,y,4.635,.256,.259,7.317,cream)
 for z in [1.1,7.93,8.17]:B('Capital',-379.3,y,z,.364,.373,.167,trim)
for y in [12.978,15.435]:
 B('Coach light',-378.964,y,2.984,.276,.219,.495,light)
 for z in [2.731,3.238]:B('Hood',-378.962,y,z,.334,.27,.063,frame)
 for d in [-.103,.103]:B('Edge',-378.816,y+d,2.984,.021,.024,.497,frame)
label('Δ Γ',-379.095,cy,4.858,.772,gold,pi/2)
B('Patio',-375.425,cy,.505,8.85,9.5,1.01,stone)
for k in range(8):B('Patio joint',-379.57+k*1.121,cy,1.014,.014,9.34,.009,rug)
for sg in [-1,1]:
 y=cy+sg*4.644
 B('Patio return',-375.435,y,.792,8.85,.327,1.584,wall)
 B('Cap',-375.435,y,1.629,8.91,.424,.099,stone)
 B('Wall',-371.153,cy+sg*2.95,.79,.32,3.67,1.58,wall)
 B('Cap',-371.153,cy+sg*2.95,1.628,.421,3.731,.101,stone)
 y=cy+sg*1.019
 for x,z in [(-370.873,1.02),(-369.255,.17)]:
  rod('Post',(x,y,z),(x,y,z+.872),.031,frame)
 rod('Handrail',(-370.873,y,1.893),(-369.255,y,1.042),.036,frame)
for k in range(6):B('Steps',-370.847+k*.317,cy,.085*(6-k),.325,2.236,.17*(6-k),stone)
B('Address stone',-370.978,16.41,.992,.119,1.021,.554,stone)
label('303',-370.904,16.41,.997,.27,frame,pi/2)
# Hearth faces the existing parlor group. Keep the table and clear the aisle.
level='Parlor'
# Use the measured SE chimney line. Shift the seated group by the same
# displacement and pull the isolated chair away from the firebox.
for ob in list(asset.all_objects):
 if ob.type!='MESH' or ob==shell:continue
 n=ob.name
 if n.startswith('Fitout 0 ') and any(k in n for k in ['Area rug','Rug binding','Upholstery','Cocktail','Brass legs','Books','Chairs']):
  inv=ob.matrix_world.inverted()
  for vert in ob.data.vertices:
   p=ob.matrix_world@vert.co
   if p.x>-391 and p.y<6:
    p.x-=2.915
    if 'Chairs' in n:p.y-=1.558
    vert.co=inv@p
 elif n.startswith(('Glazed vase','Stem','Shade','Rim','Branch','Leaves','Planter')):
  l,r,b,t,z,h=boxbounds(ob)
  if l>-390 and t<7.4 and h<3.6:
   ob.location.x+=1.346 if b>5 else -2.915
 elif n.startswith('Fitout Detail'):
  inv=ob.matrix_world.inverted()
  for vert in ob.data.vertices:
   p=ob.matrix_world@vert.co
   if -386<p.x<-384.6 and 3.18<p.y<4.01 and .71<p.z<1.492:
    p.x-=2.915;vert.co=inv@p

B('Chimney breast',-385.1,3.54,1.867,.666,2.81,3.212,wall)
B('Hearth',-385.825,3.54,.331,1.174,2.47,.126,stone)
B('Firebox',-385.473,3.54,.966,.146,1.381,1.189,frame)
for d in [-1,1]:
 B('Mantel jamb',-385.537,3.54+d*.89,1.107,.281,.301,1.47,white)
 for k in range(5):B('Reed',-385.693,3.54+d*.89+k*.047-.092,1.111,.035,.021,1.241,stone)
for z,w in [(1.81,2.187),(1.923,2.314),(2.012,2.46)]:B('Mantel',-385.592,3.54,z,.383,w,.097,trim)
B('Looking glass',-385.465,3.54,2.746,.132,1.685,1.187,gold)
B('Mirror',-385.544,3.54,2.746,.033,1.565,1.061,steel)
for k in range(11):B('Fire screen',-385.608,2.952+k*.119,.681,.038,.024,.602,steel)
B('Upright',-393.752,7.018,.936,1.627,.432,1.332,dark)
B('Key bed',-393.752,6.64,.944,1.621,.414,.127,frame)
for k in range(52):
 x=-394.459+k*.0277
 B('Ivory',x,6.631,1.027,.026,.335,.041,linen)
 if k%7 not in [1,4] and k<51:B('Ebony',x+.014,6.685,1.059,.015,.206,.031,frame)
B('Bench',-393.752,6.019,.733,1.04,.407,.105,navy)
for x in [-394.191,-393.312]:
 for y in [5.851,6.185]:B('Feet',x,y,.471,.061,.061,.407,dark)
for ob in list(asset.all_objects):
 if ob.type!='MESH':continue
 if ob.name.startswith('Fitout 1 Tabletop Painted'):
  vs=ob.data.vertices
  for j in range(0,len(vs),8):
   v=sum((ob.matrix_world@p.co for p in vs[j:j+8]),Vector())/8
   study(v.x-.359,v.y,4.478,pi)
 if ob.name.split('.')[0]=='Shade':
  l,r,b,t,z,h=boxbounds(ob)
  data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=56;data.color=(1,.853,.69);data.shadow_soft_size=.2
  ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=((l+r)/2,(b+t)/2,z-.091)
views.extend([[[-380.5684098041765, -23.48465135564817, 5], [-391.226, -0.324, 4], 29], [[-392.01256068815354, 0.5877687666571101, 1.96], [-397.1511659814813, 4.764458321721493, 1.56], 21], [[-400.906839703086, 14.521246466231357, 2], [-391.8995253605443, 21.688413851931454, 1.46], 21], [[-399.5303480652497, 23.71183789284624, 5.26], [-399.03565623929103, 27.394904549496594, 4.85], 18]])
view((-355,6,5.6),(-379.8,14.2,4.073),29)
view((-367.014,16.089,2.09),(-379.2,14.199,4.408),26)
view((-369.1,10.892,9.367),(-380,14.156,7.928),35)
view((-389.229,1.598,1.918),(-385.514,3.604,1.701),23)
view((-391.36,4.215,1.849),(-390.931,6.994,1.126),24)
view((-390.704,5.924,1.97),(-385.598,3.43,1.477),22)
# White paneled shutters and divided sashes flanking E09.
for y in [2.51,6.51,21.505,25.505]:
 x=-379.99+y*.01484
 for z in [1.90,5.29]:
  B('Sash backing',x+.223,y,z,.068,1.382,1.774,vision)
  for k in range(-2,3):
   B('Vertical sash',x+.268,y+k*.346,z,.049,.042,1.803,white)
   B('Horizontal sash',x+.268,y,z+k*.444,.047,1.417,.046,white)
  for sg in [-1,1]:
   B('Shutter',x+.152,y+sg*.995,z,.173,.365,1.865,white)
   for dz in [-.446,.446]:B('Shutter panel',x+.248,y+sg*.995,z+dz,.046,.267,.792,cream)
  B('Drip sill',x+.113,y,z-.975,.415,1.636,.117,stone)
for y in [3.61,10.71,17.7,24.81]:
 x=-402.466+y*.015
 rod('Downpipe',(x-.148,y,.135),(x-.148,y,7.677),.061,white)
 rod('Kickout',(x-.148,y,.135),(x-.334,y,.06),.061,white)
 rod('Collector',(x-.148,y,7.677),(l,y,7.966),.062,white)
# Reading lights mounted over the two sleeping bays.
for k in range(4):
 for j in range(2):
  x=-399.217+5.48*k+.14*j
  y=15.096+9.419*j-k*.082
  B('Study light base',x+.181,y,4.502,.217,.146,.044,gold)
  B('Stem',x+.181,y,4.785,.033,.038,.529,gold)
  B('Library shade',x+.10,y,5.03,.346,.154,.105,teal if k%2 else wine)
  B('Diffuser',x+.10,y,4.973,.283,.128,.019,light)
views[-1]=[(-390.383,5.617,1.836),(-385.6,3.47,1.572),23]

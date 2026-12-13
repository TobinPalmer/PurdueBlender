from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='d65d3537ed789b3782c0409f774e64738903b8b5e13df7c16b4b9fd7fafc54ac'
orient(0)
# The r04 builder batched independent box meshes by material. Keep the aisle clear.
for n in ['Terrazzo floor','Metal','Seat upholstery','Oak']:
 me=bpy.data.objects[n].data
 for j in range(0,len(me.vertices)-7,8):
  vs=list(me.vertices[j:j+8]);x,y,z=sum((v.co for v in vs),Vector())/8
  if -304.1<x<-291 and -428.6<y<-414.3 and z<3 and (n!='Terrazzo floor' or z>.96):
   for v in vs:
    v.co.x=-303.57+(v.co.x+304)*.787
    if n=='Seat upholstery' and max(u.co.z for u in vs)-min(u.co.z for u in vs)>.45:v.co.x+=.286
 me.update()
bpy.data.objects['Reflective blue grey glass'].data.materials[0]=glass
texture(roof,.26,.41,(.31,.076,.027),(.52,.19,.081),(.14,.044,.018),.007)
bpy.data.objects['Terracotta roof'].data.materials[0]=roof
for x in [-305.7,-285.62,-249.24,-229.44]:
 B('Quoin',x,-403.4,3.03,.47,.37,5.8,stone)
for x0 in [-305.7,-249.24]:
 for j in range(5):
  x=x0+2.3+3.05*j
  B('Sill',x,-403.27,1.68,1.98,.41,.14,stone)
  for z in [2.61,3.56]:B('Sash',x,-403.25,z,1.68,.07,.055,frame)
for y in range(-437,-404,3):
 B('Sill',-229.25,y,1.68,.43,1.94,.14,stone)
 B('Mullion',-229.23,y,2.94,.06,.066,2.4,frame)
for x in [-285.24,-249.64]:
 B('Leader',x,-411.51,4.46,.14,.19,8.84,frame)
for x in [-269.21,-265.65]:
 B('Bronze sconce',x,-411.39,3,.28,.24,.77,frame);B('Diffuser',x,-411.24,3,.18,.08,.58,light)
F=.95;H=3.12;level=1
for x,y,w,d,z in [(-299,-421.54,12.5,15.31,4.68),(-296.7,-459.21,20.42,39.97,3.81),(-267.7,-442,21.94,16.92,3.87),(-267.43,-422.3,35.8,20.47,8.35)]:
 B('Ceiling',x,y,z,w,d,.11,cream)
 for j in range(int(w/1.2)):
  B('T grid',x-w/2+j*1.2,y,z-.06,.025,d,.022,stone)
 for j in range(int(d/.61)):B('T grid',x,y-d/2+j*.61,z-.06,w,.025,.022,stone)
for y in [-414,-429]:
 wall('x',y,-305.36,-292.75,[(-294,1.37)],blue)
for x in [-303,-300,-297,-294]:
 for y in [-426,-422,-418]:B('Acoustic troffer',x,y,4.55,.58,2.31,.084,light)
for j in range(18):
 B('Stage fins',-305.22,-427.82+j*.756,2.8,.14,.61,3.61,wood)
B('Chalk tray',-304.66,-421.5,1.46,.24,6.32,.067,white)
B('Lectern',-304.41,-425.48,1.48,.7,1.12,1.05,wood)
B('Lectern top',-304.41,-425.48,2.05,.88,1.27,.08,dark)
for y in [-475.8,-470,-464,-458,-452,-446,-441]:
 for x in [-302,-297.35,-292,-288]:
  B('Lab strips',x,y,3.68,.38,2.48,.092,light)
 for x in [-291]:
  for k in [-1,1]:
   disk('Stool',x+k*.71,y-.96,1.57,.257,.094,blue);disk('Stool post',x+k*.71,y-.96,1.25,.053,.6,steel);disk('Foot',x+k*.71,y-.96,.983,.24,.052,frame)
  for j in range(5):
   disk('Bottle',x-.87+j*.19,y,2.006,.068,.18,[moss,steel,white][j%3])
   disk('Stopper',x-.87+j*.19,y,2.126,.034,.064,frame)
  B('Lab wall cabinet',-286.69,y+1.88,2.26,.56,1.52,2.54,blue)
  for j in range(6):B('Drawer',-286.99,y+1.88,1.2+j*.36,.052,1.4,.32,linen)
for y in [-448,-444,-440,-436]:
 for x in [-275,-269,-264,-260]:B('Creamery strips',x,y,3.74,1.33,.29,.1,light)
 for x in [-264.6,-258.1]:
  disk('Steel vat',x,y,1.93,.57,1.77,steel, i,40)
  for z in [1.18,2.67,2.83]:disk('Band',x,y,z,.602,.064,frame)
  disk('Lid',x,y,2.91,.28,.15,steel)
  rod('Line',(x,y,2.92),(x,y,3.46),.077,steel,i)
for x in [-264.6,-258.1]:rod('Header',(x,-449,3.47),(x,-435,3.47),.092,steel,i)
for y in [-448,-444,-440,-436]:label('H07',-270.34,y,2.46,.19,navy,pi/2)
for x in [-243,-239,-235,-231]:
 for y in [-415,-417.5]:B('Studio luminaire',x,y,4.22,1.82,.14,.08,light)
library(-235.22,-410,5.21);gallery(-231.59,-409.56,1.72)
F=4.85;H=3.45;level=2
for x in [-273.5,-268,-262.5,-257]:
 for l,r in [(-432.4,-425.1),(-419.4,-412)]:wall('y',x,l,r,[(l+1.35,1.13)])
for x in [-276,-270,-265,-259,-254]:
 pendant(x,-416,.71)
 for y in [-422,-428]:B('Panel light',x,y,8.16,1.88,.42,.1,light)
for y in [-417.5,-414.6]:
 for x in [-272.86,-267.23,-261.83,-256.36]:
  B('Pinboard',x-.49,y,6.62,.16,2.22,1.45,dark)
  B('Felt',x-.38,y,6.62,.09,2.09,1.31,blue)
  for k in range(5):B('Course notice',x-.32,y-.83+k*.405,6.72-.18*(k%2),.016,.31,.43,linen)
for x in [-271,-265,-259]:
 B('Monitor',x,-415.84,6.01,.78,.08,.47,frame);B('Stand',x,-415.8,5.77,.12,.1,.28,steel)
for y in [-477.9+j*4.68 for j in range(9)]:
 B('Brick pilaster',-307.28,y,2.73,.35,.48,5.46,brick)
 B('Plinth',-307.3,y,.62,.41,.51,1.24,stone)
for y in [-436,-430,-424,-418,-412,-406]:B('Drainpipe',-305.91,y,2.85,.15,.16,5.7,frame)
for z in [1.14,5.38]:B('Belt course',-307.27,-459.24,z,.33,40.4,.165,stone)
for x in [-291.47,-289.22]:
 B('Sink faucet',x,-470.11,2.13,.055,.055,.48,steel)
 B('Sink spout',x,-470.21,2.36,.055,.24,.057,steel)
B('Lab chalkboard',-291,-468.18,2.37,4.68,.13,1.42,navy)
B('Tray',-291,-468.32,1.69,4.82,.19,.08,steel)
vs=bpy.data.objects['Seat upholstery'].data.vertices
for j in range(0,len(vs)-7,8):
 ps=[v.co for v in vs[j:j+8]]
 if abs(max(p.z for p in ps)-min(p.z for p in ps)-.10)<.002:
  x,y,z=sum(ps,Vector())/8
  for dx in [-.182,.182]:
   for dy in [-.172,.172]:B('Chair leg',x+dx,y+dy,z-.271,.033,.033,.45,frame)
for l,r in [(-432.5,-423.22),(-420.78,-412)]:
 rect('Upper infill',-285.39,-280.8,l,r,4.74,.22,stone)
B('Stair landing',-284.41,-422,4.74,1.94,2.44,.22,stone)
for y in [-423.17,-420.83]:
 B('Handrail',-282.13,y,5.81,2.63,.055,.067,frame)
 for j in range(17):B('Post',-283.39+j*.16,y,5.33,.032,.032,.96,frame)
finish()

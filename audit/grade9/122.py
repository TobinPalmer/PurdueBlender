origin(-447.22,556.79)
level='Cary stair extension'
ob=next(o for o in asset.all_objects if o.name.startswith('Fitout 0 Finished floor'))
finish=ob.data.materials[0];remove(ob)
for l,r,b,t in [(-6.28,-5.95,-42.11,42.1),(-3.15,6.28,-42.11,42.1),(-5.95,-3.15,-42.11,-1),(-5.95,-3.15,3.34,42.1)]:
 block('First floor around stair',l,r,b,t,1.26,1.38,finish)
storey('Cary lower commons',-1.74,3.12)
stair(-4.55,-1,3.12)
slab(-6.29,6.29,-14,14,stone)
for s in (-1,1):
 B('Foundation',s*6.216,0,-.858,.152,28,1.78,stone)
 B('End wall',0,s*13.91,-.24,12.48,.18,3,cream)
 for y in (-3.91,3.91,10.1,-10.1):
  disk('Plaster column',s*2.28,y,F+1.5,.317,3,cream,i,32)
  disk('Column shoe',s*2.28,y,F+.066,.336,.132,steel,i,32)
carpet=mat('Cary patterned carpet',(.35,.195,.094))
for l,r,b,t in [(-6.134,-1.39,-13.81,-3.2),(1.39,6.134,-13.81,4.2),(-6.134,-1.39,3.5,13.81)]:
 rect('Patterned carpet',l,r,b,t,F+.006,.012,carpet)
 for j in range(int((t-b)/.61)):
  for k in range(7):
   x=l+.39+k*.638+.15*(j%2);y=b+.33+j*.61
   for radius,z,m in [(.196,.014,[wine,navy,ochre][(k+j)%3]),(.112,.018,carpet)]:
    disk('Carpet roundel',x,y,F+z,radius,.004,m,i,12)
for j in range(-11,12):
 B('Tile joint',0,1.2*j,F+.004,2.79,.036,.008,cream)
for x in (-1.38,0,1.38):B('Border',x,0,F+.008,.054,27.62,.016,cream)
for x,y in [(-3.79,-7),(3.69,-7),(-3.69,7)]:
 lounge(x,y,linen);books(x,y,F+.506)
for y in (-11.7,.19):dining(3.86,y,ochre)
dining(-3.92,11.65,navy)
# Bowed soffit with glazed, patterned panels and an open passage to the utility rooms.
for k in range(16):
 t=-.74+k*.095
 x=3.71+3.3*sin(t);y=7.5-3.3*cos(t)
 B('Curved ceiling',x,y,1.106,.335,.43,.302,cream,t)
 B('Cove',x,y,.946,.327,.147,.023,light,t)
 if 6<=k<=10:continue
 B('Frosted screen',x,y,-.394,.318,.041,2.68,glass,t)
 B('Aluminum stile',x-.155*cos(t),y-.155*sin(t),-.394,.031,.069,2.68,silver,t)
 for z in (-1.55,-.47,.798):B('Rails',x,y,z,.321,.068,.046,steel,t)
 for j in range(7):B('Etched band',x,y,-1.4+.3*j,.31,.05,.048,cream,t)
kitchen(1.94,13.78,5)
B('Laundry wall',5.91,8.55,F+1.5,.15,6.34,3,teal)
for j in range(5):
 y=6.48+.852*j
 B('Washer',5.42,y,F+.49,.801,.805,.98,white)
 B('Hinged lid',5.32,y,F+.991,.54,.67,.034,silver)
 B('Machine console',5.728,y,F+1.067,.18,.79,.19,cream)
 for dy in (-.18,0,.18):rod('Wash selector',(5.643,y+dy,F+1.089),(5.59,y+dy,F+1.089),.052,frame,i)
table(3.28,9.09,1.94,.947)
for k in range(4):B('Folded towels',3.38,9.09,F+.852+k*.078,.53,.36,.077,linen if k%2 else teal)
for x in (-4,0,4):
 for y in range(-12,13,3):
  if x==-4 and -1<=y<=3:continue
  disk('Can trim',x,y,1.215,.209,.079,steel,i)
  disk('Can lens',x,y,1.17,.173,.019,light,i)
  bulb=bpy.data.lights.new('Commons wash','POINT');bulb.energy=87;bulb.shadow_soft_size=.66;bulb.color=(1,.882,.706)
  ob=bpy.data.objects.new('Pendant diffuser commons',bulb);i.objects.link(ob);ob.location=xyz(x,y,.94);ob.visible_glossy=False
views.extend(json.load(open(folder.parent/'five/122.json'))['views'][2:])
view((-.3,-2.7,-.18),(3.6,4.6,-.27),19)
view((-.4,-11.8,-.22),(-3.6,-6,-.86),22)
view((2.18,6.01,-.23),(5.31,9.7,-.87),21)
view((3.96,10.35,-.25),(4.27,13.8,-.67),20)
view((-4.82,-3.31,-.12),(-4.55,2.1,.21),19)

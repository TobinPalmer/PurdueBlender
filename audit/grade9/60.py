# Waldron Street, west porch and attached wings. Dossier S01–S12, S15 and S18.
origin(0,0)
level='Waldron'
olive=mat('Olive enamel',(.131,.161,.10))
for ob in list(asset.all_objects):
 if ob.name.startswith('Olive shutter'):
  l,r,b,t,z,h=boxbounds(ob);west=l<-340
  x=(l+r)/2;y=(b+t)/2
  def shutter(u,v,w,d):
   B('Louver',l-.014 if west else x+u,y+u if west else (b-.014 if y<70 else t+.014),v,.038 if west else w,w if west else .038,d,olive)
  for side in [-1,1]:shutter(side*.13,(z+h)/2,.035,h-z)
  for v in [z+.036,(z+h)/2,h-.036]:shutter(0,v,.25,.07)
  for k in range(int((h-z-.1)/.057)):shutter(0,z+.094+.057*k,.239,.029)
 if ob.name.startswith(('Porch column','Brick pier','Pier cap','Entry step','Stair tread')):soften(ob,.009)
 if ob.name.startswith('Glass'):
  l,r,b,t,z,h=boxbounds(ob)
  if r-l>.15 and t-b>.15:continue
  west=r-l<t-b
  x=(l+r)/2;y=(b+t)/2
  B('Drip sill',x,y,z-.071,.245 if west else r-l+.265,t-b+.265 if west else .245,.069,white)
  for j in range(5):
   B('Blind',x+(.05 if x<-335 else -.05) if west else x,y if west else y+(.05 if y<71 else -.05),h-.063-j*.052,.046 if west else r-l-.016,t-b-.016 if west else .046,.024,cream)
for y in (69.05,73.10,76.15):
 for z,w,h in [(1.545,.433,.065),(1.621,.371,.09),(3.175,.357,.055),(3.235,.394,.044)]:
  B('Porch moulding',-341.85,y,z,w,w,h,white)
 for k in range(8):
  B('Bed joint',-341.85,y,.676+.098*k,.689,.689,.011,stone)
  for j in range(3):
   B('Head joint',-342.194,y-.276+.221*j+.109*(k%2),.725+.098*k,.012,.011,.086,stone)
for y in [73.61,75.49]:
 for x,z in [(-343.18,.21),(-342.31,.64)]:
  B('Handrail post',x,y,z+.43,.046,.046,.89,frame)
  B('Shoe',x,y,z+.012,.108,.108,.033,frame)
 for z in [.45,1.08]:rod('Step rail',(-343.18,y,z),(-342.31,y,z+.43),.026,frame)
B('Shed fascia',-342.371,72.61,3.376,.104,8.28,.164,white)
for x,y,w,d,z in [(-342.44,72.61,.116,8.32,3.43),(-340.47,72.5,.131,9.64,5.94),(-316.82,73.6,.135,11.58,5.94),(-322,79.42,10.4,.14,5.94),(-333.8,77.35,13.48,.14,5.94)]:
 B('Gutter',x,y,z,w,d,.121,stone)
for y in [68.71,76.46]:
 rod('Offset',(-342.44,y,3.43),(-342.075,y,3.14),.054,white)
 rod('Leader',(-342.075,y,3.14),(-342.075,y,.18),.054,white)
 rod('Splash elbow',(-342.075,y,.18),(-342.384,y,.084),.054,white)
for y in (68.18,78.91):
 rod('Rear outlet',(-316.82,y,5.94),(-317.006,y,5.66),.055,white)
 rod('Rear leader',(-317.006,y,5.66),(-317.006,y,.12),.055,white)
# Lidar ridge curb and gable vent in the east hip
B('Exhaust flashing',-321.01,73.60,9.61,.64,1.11,.58,roof)
B('Lid',-321.01,73.6,9.942,.73,1.185,.095,steel)
x=-319.392
mesh('Vent cheeks',[(u,y,z)for u in [x-1.46,x] for y,z in [(73.24,7.81),(74.36,7.81),(74.36,8.435),(73.8,8.908),(73.24,8.435)]],[(4,3,2,1,0),(5,6,7,8,9)]+[(j,(j+1)%5,(j+1)%5+5,j+5) for j in range(5)],white)
for y in (73.16,74.44):
 ob=box('Vent slope',x-.705,(y+73.8)/2,8.69,1.62,.866,.081,roof)
 pivot=Vector((x-.705,(y+73.8)/2,8.69))
 from mathutils import Matrix
 ob.data.transform(Matrix.Translation(pivot)@Matrix.Rotation(.692 if y<73.8 else -.692,4,'X')@Matrix.Translation(-pivot))
B('Vent throat',x+.012,73.8,8.285,.045,.74,.503,frame)
for j in range(7):B('Vent louver',x+.05,73.8,8.077+.068*j,.067,.723,.026,stone)
# Under-stair closet and hall
storey(1,.71,2.90)
for j in range(12):
 h=.83+j*.23
 B('Spandrel',-336+j*.32,75.301,(.71+h)/2,.32,.11,h-.71,cream)
 B('Nosing',-336.172+j*.32,75.8,h-.015,.033,1.12,.035,wood)
B('Closet door',-333.02,75.198,1.696,.765,.089,1.966,white)
for k in range(5):
 B('Recess',-333.02,75.147,.944+k*.372,.604,.017,.298,stone)
 B('Panel',-333.02,75.13,.944+k*.372,.545,.023,.244,white)
B('Mortise',-333.344,75.114,1.641,.064,.034,.183,gold)
rod('Knob',(-333.344,75.105,1.652),(-333.344,75.034,1.652),.038,gold)
label('Tp',-334.39,75.199,1.454,.422,white)
for x in [-336.087,-332.307]:
 z=.71 if x<-334 else 3.36
 B('Newel',x,75.196,z+.482,.145,.144,.961,wood)
 B('Cap',x,75.196,z+.986,.188,.19,.06,dark)
for x in [-338.13,-336.76,-335.39,-334.02,-332.65]:
 B('Hall runner',x,74.293,.724,1.37,1.101,.02,blue)
 for y in [73.81,74.77]:B('Runner border',x,y,.736,1.37,.034,.008,linen)
 for k in range(6):B('Knot',x-.562+k*.225,74.293,.738,.126,.126,.008,rug,pi/4)
for x in [-330.11,-328.8,-327.49,-326.18,-324.87]:
 B('Wainscot',x,68.194,1.235,1.3,.063,1.05,sage)
 B('Raised field',x,68.237,1.235,1.154,.047,.865,cream)
 B('Chair rail',x,68.247,1.779,1.31,.139,.07,white)
for x in [-322.88,-321.76,-320.64]:
 B('Island front',x+.51,75.42,1.064,1.114,.057,.694,wood)
 B('Island pull',x+.51,75.37,1.328,.326,.053,.028,gold)
for x in [-321.65,-319.66]:
 disk('Crock',x,75.92,1.653,.111,.246,cream)
 for k in range(5):rod('Spoon',(x,75.92,1.68),(x+(k-2)*.058,75.966,1.947-.018*k),.016,wood)
storey(2,3.55,2.4)
study(-337.71,71.74,4.373,pi)
books(-338.268,71.74,4.375)
for x in [-338.064,-319.343]:
 disk('Lamp base',x,68.856,4.21,.127,.04,gold)
 disk('Lamp neck',x,68.856,4.393,.021,.334,gold)
 disk('Shade',x,68.856,4.625,.173,.219,linen)
views.extend([[[-357.0, 66.0, 3], [-340.0, 73.0, 4.3], 33], [[-332.0, 72.48, 2.17], [-336.0, 70.4, 1.82], 19], [[-339.6, 73.59, 2.16], [-335.0, 75.5, 2.19], 19], [[-330.56, 75.71, 2.2], [-327.0, 71.4, 1.9], 19]])
view((-347,72.1,2.29),(-340.6,73.41,2.13),24)
view((-310,64,11),(-321,74,7.3),34)
view((-337.09,73.185,2.17),(-334.09,75.29,1.996),24)
view((-337.15,72.132,5.12),(-338.26,68.656,4.477),20)
view((-323.495,74.114,2.399),(-320.779,78.234,2.067),22)
# Clear misplaced kitchen picture and planters obstructing the sloped walk.
import bmesh
for ob in list(asset.all_objects):
 if ob.name.startswith(('Fitout Detail Gallery frame','Fitout Detail Art glass','Fitout Detail Botanical','Fitout Detail Coping','Fitout Detail Bed ')):
  bm=bmesh.new();bm.from_mesh(ob.data)
  trash=[]
  for v in bm.verts:
   x,y,z=ob.matrix_world@v.co
   if (y<67.8 and x<-329.5) or (y>76.55 and x>-324.1 and ('Gallery frame' in ob.name or 'Art glass' in ob.name)):trash.append(v)
  bmesh.ops.delete(bm,geom=trash,context='VERTS');bm.to_mesh(ob.data);bm.free()
level='Porch'
B('Porch skirt',-341.15,72.61,.253,2.083,7.79,.506,stone)
for y in [69.98,71.86,75.96]:
 B('Underfloor vent',-342.203,y,.284,.032,.716,.237,frame)
 for j in range(4):B('Vent blade',-342.226,y,.196+j*.055,.041,.682,.023,white)
for k in range(15):
 x=-341.6+k*.8
 z=.6-k*.04
 B('Ramp piling',x,67.054,z*.5,.127,1.135,z,wood)
for k in range(60):
 x=-341.6+k*.20
 B('Ramp spindle',x,66.48,1.016-k*.01,.039,.052,.77,white)
B('Ramp landing',-341.127,68.174,.312,2.144,1.068,.624,wood)
# Expose the kitchen work surface and retain the island seats.
for x in [-323.42,-322.45,-321.58]:
 for j in range(4):
  disk('Plate stack',x,78.45,1.672+.026*j,.157,.023,linen)
view((-345.01,61.53,2.4),(-334.19,67.52,1.563),25)

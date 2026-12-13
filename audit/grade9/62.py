origin(0,0,-50.669)
level='Northwestern'
for x in [-6.15,-1.19]:
 for z,w,d,h in [(1.145,.91,.54,.39),(1.39,.86,.51,.11),(1.5,.78,.46,.09),(8.51,.78,.45,.09),(8.64,.86,.51,.16),(8.75,.95,.55,.07)]:
  B('Pilaster course',x,-10.87,z,w,d,h,cream)
 for s in [-1,1]:B('Quirk',x+s*.278,-11.047,5.018,.04,.047,6.94,white)
for z in [4.18,5.16,8.83]:B('Lintel bead',-3.67,-11.069,z,4.23,.113,.075,white)
for j in range(24):B('Standing seam',-6.545+.25*j,-10.815,9.423,.031,1.197,.041,steel)
for x in [-4.58,-2.76]:
 for z in [1.14,2.09,3.04]:B('Hinge',x,-10.493,z,.055,.057,.152,steel)
level='Chapter dinner'
def chandelier(x,y,z,r,n):
 disk('Suspension',x,y,(z+5.24)/2,.019,5.24-z,gold)
 disk('Canopy',x,y,5.12,.167,.082,gold)
 disk('Hub',x,y,z,.105,.34,gold)
 for j in range(n):
  t=j*2*pi/n
  u,v=x+r*cos(t),y+r*sin(t)
  rod('Branch',(x,y,z),(u,v,z-.13),.022,gold)
  disk('Stem',u,v,z+.01,.021,.28,gold)
  disk('Cup',u,v,z+.147,.079,.039,gold)
  disk('Candle',u,v,z+.28,.044,.242,light)
for x in [-14.3,-10.1]:
 for y in [-8.62,-5.175,-1.675]:
  chandelier(x,y,3.866,.487,6)
  for j in range(3):
   disk('Foot',x+.159*(j-1),y,1.846,.053,.023,gold)
   disk('Votive',x+.159*(j-1),y,1.91,.044,.118,cream)
for y in [-10.4,-6.89,-3.43,.09]:B('Cross beam',-12.54,y,5.06,9.28,.24,.184,white)
level='Formal living'
chandelier(4.3,-6.64,4.068,.653,12)
for x in [1.18,3.19,5.41,7.83]:B('Beam',x,-6.57,5.211,.2,8.64,.324,white)
for y in [-10.67,-7.97,-5.31,-2.61]:B('Coffer',4.48,y,5.212,6.84,.181,.32,cream)
for x in [3.881,5.919]:
 B('Jamb',x,-2.671,1.697,.315,.272,1.37,white)
 for z in [1.1,2.28]:B('Return',x,-2.681,z,.387,.328,.15,cream)
B('Hearth',4.9,-2.943,1.061,2.492,.893,.091,dark)
for k in range(13):B('Fire screen',4.18+.12*k,-2.764,1.37,.019,.032,.53,steel)
for z in [1.174,1.627]:B('Rail',4.9,-2.764,z,1.49,.042,.043,gold)
for ob in asset.all_objects:
 if ob.name=='F1 Upholstery':ob.data.materials[0]=linen
for x,y in [(-5.36,9.75),(-5.36,6.44),(-13.6,6.22)]:
 for s in [-1,1]:
  for j in range(6):
   u=x-2.23+.892*j
   B('Stainless front',u,y+s*.551,1.501,.862,.037,.788,silver)
   B('Pull',u,y+s*.607,1.772,.286,.066,.038,steel)
   B('Recess',u,y+s*.572,1.331,.692,.014,.22,steel)
   for k in range(4):B('Louver',u,y+s*.584,1.253+.052*k,.69,.023,.022,silver)
views.extend([[[-8.097644319299999, 3.8238536729, 10.6], [-14.1002222135, 5.0592721555, 10.39], 21], [[-23.809533521, -10.071549887, 2.72], [-10.109936855099999, -3.9917511727, 4.94], 28], [[-2.0516198941, 0.8787239823, 7.14], [2.9870465717, -2.3359051471000005, 6.94], 17], [[-3.910550315, 9.711055392, 2.57], [3.0481368837000002, 8.5867899699, 2.44], 20]])
view((1.52,-9.69,2.59),(4.88,-3.67,2.79),19)
view((-16.45,-10.37,2.62),(-10.44,-3.35,2.78),20)
view((-14,-26,4.38),(-4,-9.3,5.93),26)
for x,y,z in [(4.9,-2.605,3.69),(-.35,2.547,7.39),(1.22,2.547,7.39),(5.13,2.547,7.39)]:
 for j in range(3):
  u=x+(j-1)*.215
  h=z+.29-abs(j-1)*.154
  rod('Stem',(x,y,z-.37),(u,y,h),.01,teal)
  for k in range(6):
   t=k*pi/3
   rod('Petal',(u+.065*cos(t),y,h+.065*sin(t)),(u+.065*cos(t),y-.008,h+.065*sin(t)),.044,[gold,coral,ochre][j],N=14)
  rod('Centre',(u,y,h),(u,y-.019,h),.043,wine,N=16)
for x,y,z,power in [(x,y,3.71,91) for x in [-14.3,-10.1] for y in [-8.62,-5.175,-1.675]]+[(4.3,-6.64,3.82,121),(-5.36,7.92,3.38,167),(-13.6,7.11,3.38,108)]:
 data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=power;data.shadow_soft_size=.61;data.color=(1,.932,.84)
 ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,z)

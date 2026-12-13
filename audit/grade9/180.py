import mathutils
origin(0,0)
level='Entrance'
lime=mat('Chartreuse felt',(.45,.572,.056))
ink=mat('Lab blue',(.035,.195,.39))
masonry(brick)
for ob in list(asset.all_objects):
 n=ob.name
 if any(s in n for s in ['stone entry pier','vestibule steel support','Enamel sign','20 ft cantilever','visible imaging','visible optics','glazed entrance doors','lobby vertical mullion','lobby horizontal transom','shifting curtainwall','vestibule threshold','entry step']) or (ob.type=='FONT' and 'FLEX LAB' in ob.data.body):
  remove(ob);continue
 if ob.type!='MESH':continue
 if 'brick plane' in n or 'brick return' in n:ob.data.materials[0]=brick
 if 'Partitions Interior walls' in n:ob.data.materials[0]=glass
 if ('Finished floor' in n or 'Acoustic ceiling' in n or 'roof cap' in n) and 'Fitout' in n:
  # Stop the slabs at the glass line in the recessed entrance.
  M=ob.matrix_world;inv=M.inverted()
  for v in ob.data.vertices:
   p=M@v.co
   if p.y< -45.86:p.y=-45.84;v.co=inv@p
# Entry glulam-free aluminum frame, open well between two soffit panels.
for x in [-5.193,4.015]:
 B('Cantilever',x,-50.47,4.935,.558,9.21,.566,silver)
 B('Reveal',x,-50.46,4.635,.39,9.17,.051,frame)
 B('Slot light',x,-50.46,4.601,.073,8.732,.034,light)
for y,d in [(-54.08,2.12),(-46.806,1.914)]:
 B('End beam',-.588,y,4.922,8.697,d,.554,silver)
 B('Soffit',-.588,y,4.632,8.477,d-.112,.063,white)
 for k in range(13):B('Reglet',-4.51+.654*k,y,4.594,.013,d-.132,.013,steel)
for x in [-5.84,4.67]:
 B('Blade extension',x,-50.88,6.71,.496,3.47,15.037,brick)
 B('Blade cap',x,-50.88,14.256,.559,3.51,.11,steel)
B('Apron',-.585,-50.551,-.914,10.154,9.76,.172,stone)
for x in [-5.302,4.124]:
 B('Sidelight',x,-47.52,1.933,.072,3.241,5.462,glass)
for k in range(8):
 l=-5.338+1.1875*k
 for j,(z,Z) in enumerate([(-.81,2.01),(2.01,4.665),(4.665,9.66),(9.66,14.46)]):
  if not j and k in [3,4]:continue
  B('Lobby vision',l+.594,-45.853,(z+Z)/2,1.168,.044,Z-z,glass)
 for x in [l,l+1.1875]:
  B('Post',x,-45.91,6.806,.047,.136,15.28,frame)
for z in [2.015,4.676,9.645,14.356]:B('Horizontal',-.588,-45.923,z,9.53,.135,.089,steel)
for x in [-1.182,.006]:
 B('Leaf',x,-46.014,.598,1.165,.052,2.791,glass)
 for dx in [-.549,.549]:B('Door frame',x+dx,-46.061,.581,.088,.113,2.8,steel)
 for z in [-.695,1.937]:B('Rail',x,-46.073,z,1.17,.116,.166,silver)
 u=x+(.411 if x<-.58 else -.411)
 rod('Handle',(u,-46.272,.082),(u,-46.272,1.032),.029,steel)
 for z in [.157,.96]:rod('Fixing',(u,-46.27,z),(u,-46.089,z),.025,steel)
B('Transom panel',-.588,-46.027,2.519,2.402,.086,.97,stone)
label('F L E X   L A B',-.588,-46.109,2.542,.295,frame)
for x in [-9.443,8.366]:
 B('Spandrel base',x,-49.398,.105,5.31,.117,.335,frame)
 for k in range(7):
  u=x-2.361+.786*k
  B('Blade',u,-49.598,7.33,.039,.387,14.303,steel)
  B('Fin nose',u,-49.799,7.33,.048,.028,14.303,silver)
for x in [-9.38,7.33]:
 for z in [-.82,4.12,9.06]:B('Window apron',x,-47.494,z-.091,5.778,3.344,.178,tile)
for j in range(3):
 storey(j,-.82+4.94*j,4.94)
 for x in [-2.28,1.76]:
  for y in range(-36,37,12):
   for dy in [-5.93,-4.27,-2.61,-.972,.972,2.61,4.27]:
    B('Office stile',x,y+dy,F+2.327,.176,.068,4.653,steel)
   for h in [2.463,3.426,4.627]:B('Office rail',x,y,F+h,.191,11.992,.059,steel)
   for s in [-1,1]:
    B('Frit',x,y+s*3.45,F+1.353,.156,4.963,.151,white)
    B('Manifestation',x,y+s*3.45,F+1.47,.156,4.963,.032,lime)
   B('Glazed door',x,y,F+1.193,.063,1.764,2.364,glass)
   for dy in [-.855,.855]:B('Door',x,y+dy,F+1.191,.114,.066,2.382,steel)
   B('Handle',x+(.105 if x<0 else -.105),y+.691,F+1.137,.052,.05,.57,steel)
   u=x+(.128 if x<0 else -.128)
   B('Sign',u,y-1.444,F+1.707,.047,.586,.327,ink)
   label(str((j+1)*100+22+y//6+(x>0)),u+(.037 if x<0 else -.037),y-1.444,F+1.71,.157,white,pi/2 if x<0 else -pi/2)
 for k in range(22):
  y=-41.2+4.081*k
  for x in [-1.45,.94]:
   B('Suspended channel',x,y,F+3.578,.124,3.242,.127,white)
   B('Linear light',x,y,F+3.504,.097,3.189,.026,light)
   for dy in [-1.337,1.337]:B('Wire',x,y+dy,F+4.191,.012,.012,1.181,steel)
 for y in [-38,-13,13,38]:
  for dy in [-3.648,3.648]:
   B('Club carpet',13.18,y+dy,F+.018,4.964,3.731,.034,rug)
   disk('Coffee table',13.18,y+dy,F+.479,.527,.095,wood)
   disk('Base',13.18,y+dy,F+.225,.243,.45,dark)
   for k in range(4):
    t=pi*k/2
    chair(13.18-1.105*sin(t),y+dy+1.105*cos(t),t,[teal,ink,lime,ochre][k])
  for k in range(14):B('Timber screen',10.639,y+2.037+k*.226,F+1.91,.143,.079,3.82,wood,.36)
  B('Screen head',10.638,y+3.491,F+3.847,.187,3.135,.093,wood)
  for dx in [-1.035,0,1.035]:study(13.14+dx,y,F+.821)
 for y in [-37,-14,13,37]:
  for x in [-.3,13.18]:
   data=bpy.data.lights.new('Pendant diffuser','POINT');data.energy=145;data.shadow_soft_size=.81;data.color=(1,.898,.765)
   ob=bpy.data.objects.new('Pendant diffuser',data);asset.objects.link(ob);ob.location=xyz(x,y,F+3.28)
for ob in list(asset.all_objects):
 if 'south facade foundation sill' in ob.name or 'low planter planting' in ob.name:remove(ob);continue
 if ob.type!='MESH':continue
 if 'foundation plinth' in ob.name or 'Botanical' in ob.name or 'Cast urn' in ob.name:
  M=ob.matrix_world;inv=M.inverted()
  for v in ob.data.vertices:
   p=M@v.co
   if 'foundation plinth' in ob.name and p.y< -45:p.z=min(-.861,p.z)
   elif p.y< -50:p.z-=.238
   v.co=inv@p
for x in [-9.226,8.05]:B('Window base',x,-49.384,-.52,6.675,.247,.96,stone)
for x in [-5.84,4.67]:
 B('Plinth',x,-50.88,-.873,.51,3.49,.25,stone)
for x in [-4.81,3.67]:
 B('Pedestal',x,-51.47,-.812,.879,.879,.029,stone)
for k in range(11):B('Paving seam',-.588,-54.84+.84*k,-.825,9.88,.014,.01,steel)
for x in [-3.6,-2.08,-.588,.907,2.42]:B('Joint',x,-50.53,-.824,.012,9.643,.009,steel)
for j in range(3):
 storey(j,-.82+4.94*j,4.94)
 # Slatted lounge dividers, alternating coloured thresholds and acoustic panels.
 for k,y in enumerate([-30,-18,-6,6,18,30]):
  m=[lime,ink,teal][k%3]
  B('Threshold',-.26,y,F+.007,3.81,1.42,.014,m)
  for s,x in [(-1,-2.13),(1,1.61)]:
   for q in range(14):
    B('Oak fins',x,y-.765+.116*q,F+1.836,.118,.047,3.666,wood,.24*s)
   B('Trim',x,y,F+3.687,.182,1.687,.068,dark)
   B('Band',x,y,F+.068,.193,1.698,.131,dark)
 for x in [-4.383,3.743]:
  for z in [.96,1.37]:B('Entry frit',x,-45.994,F+z,1.76,.027,.066,white)
 for y in [-38,-13,13,38]:
  for k in range(11):B('Slat',10.662,y-4.863+k*.119,F+1.893,.117,.063,3.786,wood,.31)
  for t in [-1,1]:
   B('Divider',10.681,y+t*3.855,F+3.824,.196,2.422,.068,dark)
   B('Pendant',13.14,y+t*3.67,F+2.958,2.28,.164,.137,light)
   for dx in [-.884,.884]:B('Cable',13.14+dx,y+t*3.67,F+3.891,.012,.012,1.733,steel)
 for y in [-40.42,-16.98,8.21,32.18]:
  B('Column',1.42,y,F+2.38,.31,.34,4.76,stone)
# Original base datum was -1.0. Move all saved geometry and cameras together.
bpy.context.view_layer.update()
for ob in list(asset.all_objects):
 if ob.type=='MESH':
  inv=ob.matrix_world.inverted().to_3x3()
  ob.data.transform(mathutils.Matrix.Translation(inv@Vector((0,0,1))))
 elif ob.type in ['FONT','LIGHT']:ob.location.z+=1
for vs,fs in batch.values():vs[:]=[(x,y,z+1) for x,y,z in vs]
view((32,-66,7),(0,-40,6),28)
view((-.57,-59.47,1.94),(-.58,-46.09,4.14),21)
view((-10.8,-41.12,2.09),(-6.85,-36,1.54),21)
view((-.53,-42.16,11.768),(1.25,-30.114,11.54),20)
view((15.14,-43.38,11.727),(12.7,-37.28,11.321),18)
view((-10.48,-40.79,6.89),(-7,-32,6.43),21)
view((-.642,-51.771,1.721),(-.588,-45.91,1.853),22)
view((-.6,-61,2.04),(-.588,-46.26,6.17),17)

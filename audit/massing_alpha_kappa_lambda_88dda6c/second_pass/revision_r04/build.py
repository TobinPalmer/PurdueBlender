from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='cbd08bdf013d439d5008f296c52b97415c8d8994cc4627a57d764ff53da0656b'
orient(0)
for o in list(asset.all_objects):
 n=o.name
 if n.startswith(('r02 reception chair','r02 reception troffer','r03 stair','interior staircase','interior sofa','interior coffee','r03 coffee','r03 living','r03 sofa')):bpy.data.objects.remove(o,do_unlink=True);continue
 if o.type!='MESH':continue
 if 'glazing' in n:o.data.materials[0]=glass
 if 'hip roof' in n or ('mansard' in n and 'deck' not in n):o.data.materials[0]=roof
 if n.startswith('r02 reception ceiling'):
  for v in o.data.vertices:
   p=o.matrix_world@v.co
   if p.x< -390.78:
    p.x=-390.78
    v.co=o.matrix_world.inverted()@p
 if n.startswith('interior study desk'):
  x,y,z=(o.matrix_world@Vector(o.bound_box[0])+o.matrix_world@Vector(o.bound_box[6]))/2
  B('Desk mat',x,y,z+.047,.71,.52,.012,navy)
  B('Notebook',x+.09,y,z+.076,.28,.31,.046,linen,.13)
  B('Lamp base',x-.22,y+.27,z+.079,.17,.17,.07,frame)
  B('Lamp stem',x-.22,y+.27,z+.27,.028,.03,.4,gold)
  B('Lamp head',x-.22,y+.18,z+.475,.11,.26,.06,light)
for y in [135.3,136.95,139,140.65]:
 for z,r,h in [(1.99,.283,.16),(2.13,.237,.126),(6.25,.241,.105),(6.34,.28,.074)]:disk('Entasis ring',-379.97,y,z,r,h,white)
for j in range(26):B('Portico dentil',-379.75,135.14+j*.224,6.58,.19,.095,.132,white)
for y in [147.1]:
 for j in range(7):B('Chimney shoulder',-385.35,y,9.16+j*.225,.73,2.37-.15*j,.23,brick)
for z in [12.16,12.47]:B('Stack band',-385.35,147.1,z,.72,1.5,.119,stone)
F=1.78;H=2.67
lounge(-391.07,134.17,linen);dining(-391.12,141.55,blue);pendant(-391.12,141.55,.63)
for y,k in [(136.59,-1),(139.32,1)]:
 B('Gallery fascia',-389.96,y,4.49,11.92,.16,.26,dark)
 for j in range(63):B('Baluster',-395.77+j*.185,y,5.01,.042,.048,.91,white)
 B('Gallery oak',-389.96,y,5.51,11.92,.108,.104,wood)
 for x in [-395.77,-392,-388.2,-384.24]:
  B('Newel',x,y,5.04,.125,.125,1.13,dark)
  B('Finial',x,y,5.64,.16,.16,.07,gold)
for y in [134.44,141.41]:
 B('Panel',-384.14,y,3.04,.12,2.11,2.54,dark)
 for j in [-1,1]:
  for z in [2.42,3.58]:B('Raised oak field',-384.22,y+j*.49,z,.08,.84,1.03,wood)
for j in [-1,1]:
 B('Portal',-384.13,137.95+j*1.19,3.19,.18,.13,2.91,white)
 for z in [2.39,3.29]:B('Door panel',-383.91,137.95+j*.194,z,.052,.34,.73,dark)
disk('Foyer pendant',-387.84,137.95,5.42,.43,.31,light)
disk('Foyer stem',-387.84,137.95,6.28,.022,1.55,gold)
F=1.05;H=3.13
lounge(-389.64,146.18,navy)
for j in range(16):
 y=148.73+j*.237;z=1.05+(j+1)*3.23/16
 B('Oak stair',-391.92,y,z-.102,1.68,.238,.204,wood)
 B('Stair guard',-391.09,y,z+.45,.043,.044,.9,frame)
rod('Oak stair rail',(-391.09,148.73,2.15),(-391.09,152.285,5.18),.047,wood,i)
B('Landing',-391.91,152.52,4.2,2.23,.44,.16,wood)
for y in [149.5,150.54,151.58]:
 for x in [-390.27,-386.43]:chair(x,y,pi/2 if x<-388 else -pi/2,blue)
table(-388.42,150.71,1.48,2.13,wood)
for x in [-389.75,-387.23]:B('Troffer',x,150.46,3.54,1.06,.67,.078,light)
for F in [1.05,4.28,7.35]:
 level+=1;H=2.82
 for y in [162.65,164.45,166.45,168.45]:
  for z in [.617,1.442]:
   B('Quilt',-399.51,y,F+z,.77,.87,.093,blue)
   B('Pillow',-400.62,y,F+z+.033,.43,.69,.14,linen)
  B('Locker',-393.61,y,F+1.06,.86,1.46,2.12,wood)
  for k in [-1,1]:
   B('Door',-394.07,y+k*.36,F+1.06,.064,.68,2.05,cream)
   B('Pull',-394.13,y+k*.087,F+1.06,.052,.045,.29,gold)
  pendant(-397,y,.28,.22)
  for x in [-400.95,-399.05]:B('Bed post',x,y+.39,F+.89,.083,.083,1.78,dark)
  for dy in [-.304,.304]:B('Ladder',-398.96,y+dy,F+.88,.066,.049,1.76,wood)
  for j in range(5):B('Rung',-398.94,y,F+.24+j*.286,.07,.61,.061,dark)
  B('Bunk guard',-400,y-.394,F+1.72,1.94,.048,.11,wood)
  B('Runner',-397.02,y,F+.015,2.11,1.48,.027,blue)
level=1;F=1.05
gallery(-389.67,152.5,1.35)
for x in [-391.38,-388.94,-386.51]:
 B('Frame',x,144.12,2.74,1.4,.09,1.41,dark)
 B('Mat',x,144.175,2.74,1.26,.04,1.28,linen)
 B('Print',x,144.212,2.74,1.09,.044,.95,blue)
 B('Landscape',x,144.241,2.49,1.09,.024,.43,moss)
 rod('Sun',(x+.25,144.25,2.96),(x+.25,144.29,2.96),.117,gold,i,24)
for j in range(4):B('Albums',-388.49,150.66,1.92+j*.05,.36,.31,.048,[navy,linen][j%2],.11*j)
finish()

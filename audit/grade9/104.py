origin(-425.2839,65.0183,1.4017)
level='Tower'
for m in bpy.data.materials:
 if m.name.startswith('ATO_Brick_Revive') and m.use_nodes:
  for node in m.node_tree.nodes:
   if node.type=='TEX_BRICK':
    node.inputs['Color1'].default_value=(.185,.052,.036,1)
    node.inputs['Color2'].default_value=(.081,.022,.016,1)
    node.inputs['Mortar'].default_value=(.34,.259,.214,1)
   if node.type=='BSDF_PRINCIPLED':
    slot=node.inputs['Base Color']
    if slot.is_linked:
     links=m.node_tree.links;mix=m.node_tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.68;mix.inputs[2].default_value=(.74,.64,.65,1)
     links.new(slot.links[0].from_socket,mix.inputs[1]);links.new(mix.outputs[0],slot)
    else:slot.default_value=(.184,.05,.031,1)
for y in [.79,2.23]:
 B('Door stile',-11.501,y,2.21,.072,.087,2.09,dark)
for z in [1.29,1.97,2.53,3.26]:B('Door rail',-11.504,1.51,z,.074,1.47,.077,dark)
for y in [1.04,1.97]:
 for z in (1.63,2.25):B('Fielded panel',-11.524,y,z,.063,.316,.403,wood)
for y in [1.19,1.35,1.51,1.67,1.83]:B('Wrought grille',-11.55,y,2.94,.045,.027,.55,frame)
for z in (2.67,2.85,3.03,3.21):B('Grille rail',-11.55,1.51,z,.05,.67,.027,frame)
for y in [.34,2.68]:
 for k in range(10):B('Jamb joints',-11.628,y,1.38+.322*k,.027,.258,.013,rug)
for k in range(6):
 B('Lantern cage',-11.8+.077*cos(k*pi/3),3.17+.077*sin(k*pi/3),3.11,.013,.013,.295,frame)
level='Oak portal'
for x in [-6.35,-3.25]:
 B('Oak pier',x,3.64,2.37,.193,.359,2.44,dark)
 for z,w,h in [(1.31,.275,.29),(2.21,.235,.064),(3.21,.263,.104),(3.31,.28,.071)]:
  B('Moulded pier',x,3.64,z,w,.413,h,wood)
for s in (-1,1):
 for j in range(24):
  u=j/24;v=(j+1)/24
  def knot(t):return (-4.8+s*1.53*t,3.63,3.68-.19*t-.298*t**6)
  rod('Tudor arch',knot(u),knot(v),.098,dark)
  x,y,z=knot((u+v)*.5)
  B('Spandrel',x,y,(z+3.74)*.5,.066,.171,3.74-z,wood)
for x in (-8.73,-8.06,-7.39,-6.72):
 B('Dado',x,3.56,1.71,.64,.102,1.07,dark)
 B('Field',x,3.495,1.71,.51,.036,.893,wood)
B('Cap rail',-7.71,3.47,2.248,2.76,.151,.079,dark)
storey('Manor',1.16,3.16)
for x in (-2.05,4.4):
 for y in (11.9,16.2):
  disk('Corner motif',x,y,1.184,.2,.011,gold)
  disk('Inlay',x,y,1.192,.145,.009,navy)
for x in (-.24,2.25):
 B('Mantel stop',x,17.47,2.53,.145,.41,.51,dark)
B('Mantel shelf',1,17.43,2.736,2.92,.54,.11,wood)
for x in (-.02,2.02):
 disk('Candle base',x,17.3,2.836,.1,.09,gold)
 disk('Candle stick',x,17.3,3.002,.036,.32,gold)
 disk('Wax',x,17.3,3.254,.044,.21,linen)
for x in (-6.45,-3.65):
 table(x,14.01,2.05,.95)
 for u in (-.54,.54):
  chair(x+u,14.83,0,navy);chair(x+u,13.21,pi,navy)
 study(x-.48,14.05,1.975)
 books(x+.58,14.05,1.975)
 pendant(x,14.01,.86,.34)
for k,z in enumerate([1.17,4.27,7.32,10.37]):
 storey('Revive '+str(k),z,2.86)
 for x in (-21.93,-14.8,-8.1,-1.6,7.34):
  B('Woven runner',x+1.47,-16.2,z+.018,2.52,1.64,.027,linen)
  for j in range(13):B('Pile',x+1.47,-16.92+j*.118,z+.035,2.39,.025,.012,blue if j%3 else rug)
  books(x+1.31,-16.15,z+.421)
  for u in [1.53,2.17,2.81,3.45]:
   for dz in [.77]:
    B('Cabinet faces',x+u,-12.319,z+dz,.621,.037,.192 if dz<1 else .262,dark)
    B('Pull',x+u,-12.361,z+dz,.223,.06,.025,steel)
   for u2 in [-.145,.145]:
    B('Base doors',x+u+u2,-12.316,z+.38,.278,.032,.519,dark)
    B('Pull',x+u+u2*.45,-12.36,z+.537,.021,.062,.142,steel)
  for u in (1.53,2.81,3.45):
   B("Wall unit",x+u,-12.142,z+1.825,.621,.39,.73,dark)
   B("Front panel",x+u,-12.347,z+1.825,.549,.029,.624,wood)
   B("Upper pull",x+u,-12.384,z+1.589,.221,.058,.026,steel)
  B('Toe kick',x+2.6,-12.311,z+.068,2.68,.033,.125,frame)
  B('Refrigerator',x+.802,-12.331,z+.906,.816,.058,1.768,steel)
  B('Recess',x+.802,-12.373,z+1.135,.816,.033,.029,frame)
  B('Grip',x+1.127,-12.421,z+.85,.035,.129,.48,frame)
  B('Kitchen mat',x+2.9,-12.88,z+.019,2.35,.62,.029,teal)
  for j in range(4):
   disk('Spice jar',x+1.31+j*.134,-12.11,z+1.037,.057,.215,[wine,teal,navy,linen][j])
   disk('Cap',x+1.31+j*.134,-12.11,z+1.151,.059,.032,steel)
  panel(x+2.18,-13.27,1.24)
views.extend([[[-465.27193057695297, 64.03982640471192, 5.6], [-431.28210458654297, 64.87152896070678, 5.8], 28], [[-434.34725384749635, 67.4973355050045, 2.72], [-427.839090675714, 63.15523784034338, 2.25], 21], [[-429.3175965676797, 74.52247234691635, 2.75], [-424.7122814335147, 82.53752521729912, 2.55], 22], [[-421.7583627677208, 68.1054649168474, 2.75], [-424.166127397621, 64.30542945819678, 2.01], 21]])
view((-17.72,.18,2.7),(-11.45,1.58,2.88),31)
view((-6.57,.39,2.69),(-4.61,4.47,2.61),21)
view((-8.61,16.66,2.61),(-4.97,12.35,2.33),25)
view((-18.79,-14.35,2.65),(-20.51,-17.66,2.03),23)
view((-18.39,-15.54,2.63),(-19.91,-11.47,2.19),24)
view((26,-34,7),(5,-15,6),29)
for x,y in [(-5,14),(-4,2),(.4,15.7),(1,-1)]:
 data=bpy.data.lights.new('Warm interior','POINT');data.energy=132;data.shadow_soft_size=.93;data.color=(1,.86,.67)
 ob=bpy.data.objects.new('Pendant diffuser manor',data);i.objects.link(ob);ob.location=xyz(x,y,3.69);ob.visible_glossy=False

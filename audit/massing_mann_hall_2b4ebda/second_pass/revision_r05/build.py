from pathlib import Path
exec((Path(__file__).parents[3]/'solo_pass7/components.py').read_text())
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='5696c3e26567eb078957b760936361774cba012107fb8c73edb616df9a45f19d'
orient(0)
def tint(name,mul):
 m=bpy.data.materials[name];t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');v=p.inputs['Base Color']
 if v.is_linked:
  incoming=v.links[0].from_socket;b=t.nodes.new('ShaderNodeMixRGB');b.blend_type='MULTIPLY';b.inputs[0].default_value=1;t.links.new(incoming,b.inputs[1]);b.inputs[2].default_value=(*mul,1);t.links.new(b.outputs[0],v)
 else:v.default_value=(*[a*b for a,b in zip(v.default_value,mul)],1)
 return p
tint('MANN_Brick_Red',(.68,.53,.46))
v=tint('MANN_Glass_Vision',(.47,.67,.74));v.inputs['Transmission Weight'].default_value=.61
tint('MANN_Int_Cherry',(.56,.41,.31))
p=tint('Tex_F2_Geo_Carpet',(.83,.74,.72));t=bpy.data.materials['Tex_F2_Geo_Carpet'].node_tree
g=t.nodes.new('ShaderNodeGamma');g.inputs[1].default_value=1.41;t.links.new(p.inputs[0].links[0].from_socket,g.inputs[0]);t.links.new(g.outputs[0],p.inputs[0])
for m in bpy.data.materials:
 if 'MANN_LED_' in m.name:
  for node in m.node_tree.nodes:
   if node.type=='EMISSION':node.inputs['Strength'].default_value=.95
   if node.type=='BSDF_PRINCIPLED':node.inputs['Emission Strength'].default_value=.95
for j,c in enumerate([(.018,.4,.82),(.93,.103,.01),(.022,.65,.27),(.9,.46,.036)]):
 ma=mat('Art glass',c);p=ma.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=1.08
 for y,z,w in [(-478.45,2.35,1.66),(-475.72,3.96,1.71),(-470.4,4.1,1.75),(-477.4,7.55,2.1),(-473.5,8.1,2.25),(-471,6.05,1.9),(-478.6,5.65,1.85)]:
  B('Colored strip',-759.984,y+w*(j-1.5)/4,z,.035,w/4-.019,.055,ma)
for j in range(12):
 a0=math.radians(178+118*j/12);a1=a0+math.radians(118/12);mid=(a0+a1)/2
 def pt(a,r,z):return (-764.48+r*cos(a),-473.48+r*sin(a),z)
 for z,h,m in [(.132,.102,dark),(1.04,.065,steel),(2.97,.067,steel),(4.13,.095,dark)]:
  B('Cherry perimeter',*pt(mid,4.556,z),.794,.062,h,m,mid+pi/2)
 for k in range(7):
  t0=a0+k*(a1-a0)/7
  for z,h in [(.59,.81),(3.54,1.066)]:B('Veneer joint',*pt(t0,4.586,z),.009,.038,h,dark,t0+pi/2)
 if 2<=j<=9:
  B('Window reveal',*pt(a0,4.587,2),.076,.113,1.89,frame,a0+pi/2)
  B('Transom',*pt(mid,4.57,2.12),.804,.092,.052,frame,mid+pi/2)
  B('Mullion base',*pt(a0,4.55,1.1),.114,.127,.092,steel,a0+pi/2)
 if j%2:
  x,y,z=pt(mid,4.29,4.012)
  disk('Downlight',x,y,z,.103,.04,light)
  disk('Collar',x,y,4.136,.133,.21,steel)
F=.08;H=4.07;level=1
for x in [-766.55,-765.16]:
 B('Notepad',x,-480.02,.867,.32,.34,.031,linen,.13)
 B('Laptop',x,-480.48,.871,.435,.319,.047,frame)
 B('Display',x,-480.6,1.02,.435,.028,.27,navy)
B('Suspended bar',-765.84,-480.25,3.17,2.51,.19,.074,light)
for x in [-766.92,-764.76]:B('Suspension',x,-480.25,3.68,.017,.017,.98,steel)
for x,y,z in [(-761.37,-468.97,.08),(-769.78,-478.14,4.58)]:
 disk('Brushed planter',x,y,z+.28,.257,.56,steel)
 for k in range(18):
  ang=k*2.4;h=.67+.3*sin(k*5);r=.32+.17*cos(k*.7)
  vs=[]
  for j in range(7):
   u=j/6
   for sign in [-1,0,1]:
    w=.072*sign*sin(pi*u);vs.append((x+cos(ang)*u*r-w*sin(ang),y+sin(ang)*u*r+w*cos(ang),z+.48+h*(1.54*u-.78*u*u)-abs(w)*.49))
  mesh('Leaf',vs,[(p,p+1,p+4,p+3) for p in range(18) if p%3!=2],moss if k%2 else sage)
o=bpy.data.objects['Mann_Int_Rotunda_Stairs_Bridge']
for j,m in enumerate(o.data.materials):
 if m.name=='MANN_Glass_Clear':o.data.materials[j]=glass
B('Conference broadloom',-765.88,-480.324,.102,5.41,3.71,.021,blue)
for y in [-481.99,-478.64]:B('Binding',-765.88,y,.115,5.13,.055,.005,rug)
for j in range(9):B('Glazing gasket',-759.984,-469.91,3.32+j*.027,.044,.74,.009,steel)
finish()

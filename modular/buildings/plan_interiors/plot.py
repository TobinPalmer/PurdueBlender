import json,sys,math
from PIL import Image,ImageDraw
d=json.load(open(sys.argv[1])); out=sys.argv[2]; cuts=[float(v) for v in sys.argv[3].split(',')]
C={'wall':(20,20,20),'core':(0,0,0),'stair':(30,60,200),'rail':(150,60,20),'metal':(120,120,120),'desk':(170,110,40),'chair':(90,90,90),'fixture':(0,150,150),'partition':(0,120,140),'column':(200,0,0),'glass':(0,170,200),'shelf':(120,60,0),'door':(210,100,0),'service':(0,120,0),'bench':(80,80,80),'slab':(200,200,200),'ramp':(150,150,150)}
pts=[p for b in d['boxes'] for p in (b['a'],b['b'])]
x0=min(p[0] for p in pts)-1;x1=max(p[0] for p in pts)+1;y0=min(p[1] for p in pts)-1;y1=max(p[1] for p in pts)+1
S=1600/(x1-x0); T=lambda p:((p[0]-x0)*S,(y1-p[1])*S)
for z in cuts:
    im=Image.new('RGB',(1600,int((y1-y0)*S)),'white');dr=ImageDraw.Draw(im)
    for p in d['polys']:
        if z-2.0<p['z1']<=z:
            dr.polygon([T(v) for v in p['outer']],fill=(232,232,225))
            for h in p['holes']: dr.polygon([T(v) for v in h],fill=(255,235,235),outline=(255,0,0))
    for b in sorted(d['boxes'],key=lambda b:b['z1']):
        if b['z0']<=z and b['z1']>=z-1.6 and b['mat']!='slab' or (b['mat']=='stair' and z-2<b['z1']<z+1.5):
            dr.line([T(b['a']),T(b['b'])],fill=C.get(b['mat'],(0,0,0)),width=max(1,int(b['t']*S)))
    im.save(f'{out}_{z:g}.png')

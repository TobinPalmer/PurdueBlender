"""Make a reproducible gallery from review.py's PNG files. Requires Pillow."""
from pathlib import Path
import hashlib,json,sys
from PIL import Image, ImageDraw, ImageFont
here=Path(__file__).resolve().parent
source=Path(sys.argv[1])
titles="""Southeast overview
Northwest overview
Stadium Avenue approach
North lounge elevation
Northeast entrance
East residential wing
Wiley connection
South receiving court
West courtyard
Roof plan
Standard double
East residential hall
Ground stair approach
Closets and storage
Upper landing
Shared washroom
Laundry
Pete's Za
Recreation lounge
North lounge
Piano and score
Front desk
Reading area
Computer lab
Glazed vestibule
East wing lettering
West stair tower
West link
Kitchenette
Study desk
Ovens and prep
East courtyard
Club display
West end wall
East link directory
Stair flight
Loggia fins
Room entry
Plant screen
East wing south wall
West residential wing
Northwest entrance
North corridor transition
North end window
Second-floor triple
Single room
Linen room
Wiley link study""".splitlines()
probe=json.loads((source/'probe.json').read_text())
assert len(probe['views'])==len(titles)
probe['renders']=[]
for j,name in enumerate(titles):
    image=Image.open(source/f'{j}.png').convert('RGB')
    assert image.size==(960,640)
    target=here/f'{j:02}.jpg'
    image.save(target,quality=94,subsampling=0,optimize=True)
    probe['renders'].append(dict(file=target.name,caption=name,sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
(here/'probe.json').write_text(json.dumps(probe,indent=2)+'\n')
groups=[('Exterior',[1,2,3,36,25,33,4,41,5,26,40,39,6,7,8,31,0,9,38]),
        ('Residence',[10,13,29,37,11,42,43,15,12,14,35,24,27,34,44,45]),
        ('Commons',[19,22,20,32,21,17,30,18,16,23,28,46,47])]
font=ImageFont.load_default(size=20)
for stem,indices in groups:
    sheet=Image.new('RGB',(1464,((len(indices)+2)//3)*368+10),'#151b22')
    draw=ImageDraw.Draw(sheet)
    for k,j in enumerate(indices):
        x=8+486*(k%3);y=8+368*(k//3)
        sheet.paste(Image.open(here/f'{j:02}.jpg').resize((480,320),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+5,y+329),f'{j:02}    {titles[j]}',font=font,fill='#f1deaf')
    sheet.save(here/(stem+'.jpg'),quality=91,optimize=True)

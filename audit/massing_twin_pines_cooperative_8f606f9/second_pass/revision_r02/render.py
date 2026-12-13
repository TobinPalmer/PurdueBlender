from pathlib import Path
from math import radians,cos,sin
t=radians(0)
def point(x,y,z):return (cos(t)*x-sin(t)*y,sin(t)*x+cos(t)*y,z)
views=[(n,point(*p),point(*q),l) for n,p,q,l in [["extFront",[-357,66,3],[-340,73,4.3],33],["extSouth",[-345,43,8],[-329,72,4.5],31],["extNorth",[-310,100,16],[-328,74,4],30],["lounge",[-332,72.48,2.17],[-336,70.4,1.82],19],["foyer",[-339.6,73.59,2.16],[-335,75.5,2.19],19],["dining",[-330.56,75.71,2.2],[-327,71.4,1.9],19],["kitchen",[-323.35,73.34,2.22],[-320,77.5,2],19],["bath",[-322.47,75.93,5.03],[-324.48,78.4,4.87],16],["suite",[-336,72.68,5.03],[-337.62,69.5,4.55],17]]]
exec((Path(__file__).parents[3]/'solo_pass7/reopen.py').read_text())

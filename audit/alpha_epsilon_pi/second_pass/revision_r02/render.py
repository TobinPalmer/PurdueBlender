from pathlib import Path
from math import radians,cos,sin
t=radians(32.8)
def point(x,y,z):return (cos(t)*x-sin(t)*y,sin(t)*x+cos(t)*y,z)
views=[(n,point(*p),point(*q),l) for n,p,q,l in [["extStreet",[-40,-19,4],[-6,-2,5],28],["extRear",[32,34,19],[0,0,4],30],["extEntry",[16,-42,7],[0,-7,4],34],["lounge",[-3,2,2.14],[-7,7,1.8],21],["dining",[-11,-4,2.1],[-4,-1.6,1.7],18],["room",[5.9,5.12,5.24],[4,8.8,4.8],18],["stair",[0,-2.6,2.2],[0,3,2.6],18],["study",[0.6,-5.4,8.4],[2.8,-10,8],18],["hall",[-2,-14.8,2.1],[-1,-9,1.8],20]]]
exec((Path(__file__).parents[3]/'solo_pass7/reopen.py').read_text())

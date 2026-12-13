from pathlib import Path
from math import radians,cos,sin
t=radians(0)
def point(x,y,z):return (cos(t)*x-sin(t)*y,sin(t)*x+cos(t)*y,z)
views=[(n,point(*p),point(*q),l) for n,p,q,l in [["extStreet",[-349,115,11],[-392,148,5],36],["extRear",[-425,192,18],[-394,150,5],32],["extPortal",[-366,132,4],[-382,138,4.58],34],["foyer",[-391.44,138,3.31],[-383.8,138,3.76],19],["living",[-386.7,148.47,2.51],[-390.41,145.5,2.24],18],["study",[-399.43,150.2,5.81],[-402.46,150.28,5.49],18],["bunks",[-395.67,162.21,2.61],[-399.68,166.51,2.14],20],["reception",[-390.43,148.91,2.56],[-387.24,151.48,2],17]]]
exec((Path(__file__).parents[3]/'solo_pass7/reopen.py').read_text())

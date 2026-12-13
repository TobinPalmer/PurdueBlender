from pathlib import Path
from math import radians,cos,sin
t=radians(0)
def point(x,y,z):return (cos(t)*x-sin(t)*y,sin(t)*x+cos(t)*y,z)
views=[(n,point(*p),point(*q),l) for n,p,q,l in [["extNE",[-714,-432,9],[-761,-480,6.2],34],["extWest",[-814,-468,6.5],[-769,-486,7.2],28],["extRear",[-716,-541,26],[-761,-491,5],32],["bridge",[-770.2,-480.8,6.2],[-767.6,-468.5,6.6],20],["pod",[-762.2,-469.2,1.72],[-765.8,-476.8,1.9],22],["art",[-766.5,-473.45,1.73],[-759.91,-473.42,4.18],17],["conference",[-763.29,-481.87,1.71],[-766.95,-479.79,1.44],16],["curve",[-762.33,-476.47,1.68],[-767.01,-476.89,1.92],19]]]
exec((Path(__file__).parents[3]/'solo_pass7/reopen.py').read_text())

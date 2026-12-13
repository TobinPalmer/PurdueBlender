from pathlib import Path
from math import radians,cos,sin
t=radians(0)
def point(x,y,z):return (cos(t)*x-sin(t)*y,sin(t)*x+cos(t)*y,z)
views=[(n,point(*p),point(*q),l) for n,p,q,l in [["extSW",[-43,-48,17],[0,0,3],37],["extSE",[47,-39,18],[2,0,3],35],["extEntry",[-10,-33,3.6],[-2,-16,3.14],31],["extWest",[-45,4,6],[-14,3,3.2],24],["main",[-10,-12,1.77],[-3,7,1.82],19],["books",[0,10,1.75],[-4,-5,1.77],19],["annex",[17,-13.02,1.72],[7,-12.38,1.52],19],["stairs",[12,-9.47,1.7],[12,-4,2.24],17],["stock",[12.66,2.1,4.97],[8.41,7.54,4.58],19]]]
exec((Path(__file__).parents[3]/'solo_pass7/reopen.py').read_text())

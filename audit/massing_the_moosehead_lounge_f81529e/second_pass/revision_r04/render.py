from pathlib import Path
from math import radians,cos,sin
t=radians(0)
def point(x,y,z):return (cos(t)*x-sin(t)*y,sin(t)*x+cos(t)*y,z)
views=[(n,point(*p),point(*q),l) for n,p,q,l in [["extPorch",[280,142,3],[294,152,3.58],32],["extNorth",[337,175,12],[307,151,3],31],["extSouth",[289,118,8],[307,151,3.3],32],["main",[299.65,151.54,2.37],[296.65,154,1.89],18],["wing",[320.98,148.7,1.6],[318,151,1.33],18],["upper",[303,151.51,5.21],[305.5,149.9,4.82],17],["stair",[300.87,149.93,2.25],[300.8,154,3.22],17],["kitchen",[302.55,152.92,2.3],[306.31,155.26,2],18]]]
exec((Path(__file__).parents[3]/'solo_pass7/reopen.py').read_text())

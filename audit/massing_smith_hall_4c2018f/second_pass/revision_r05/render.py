from pathlib import Path
from math import radians,cos,sin
t=radians(0)
def point(x,y,z):return (cos(t)*x-sin(t)*y,sin(t)*x+cos(t)*y,z)
views=[(n,point(*p),point(*q),l) for n,p,q,l in [["extNorth",[-229,-299,28],[-267,-431,5],42],["extRear",[-358,-533,44],[-272,-447,5],32],["extEntrance",[-256,-388,3],[-267,-412,5],32],["auditorium",[-293.41,-421.53,3.46],[-305,-421.66,2.29],19],["lab",[-294.92,-472.91,2.49],[-288,-469,2.01],18],["creamery",[-266.83,-445.74,2.54],[-260,-442,2.2],19],["studio",[-239.16,-418.4,2.43],[-234,-411,2],18],["upper",[-272.9,-418.78,6.41],[-270,-414,6],18]]]
exec((Path(__file__).parents[3]/'solo_pass7/reopen.py').read_text())

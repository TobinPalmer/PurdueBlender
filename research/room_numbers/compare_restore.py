"""Compare an apply_room_numbers.py report with the saved labels, after re-adding them.
usage: python3 compare_restore.py <building_id> report.json
Lists saved labels that did not come back and labels that landed more than 1 m from where they were.
A clean result does not prove each number is in the right room: compare the floor with its plan sheet."""
import csv,json,math,os,sys
bid,rep=sys.argv[1],json.load(open(sys.argv[2]))
here=os.path.dirname(os.path.abspath(__file__))
saved=[r for r in csv.DictReader(open(os.path.join(here,'labels.csv'))) if r['building']==bid]
left={}
for f,n,x,y,z in rep['placed']: left.setdefault((f,n),[]).append((x,y,z))
missing=[];moved=[]
for r in saved:
    c=left.get((r['floor'],r['room']))
    if not c: missing.append((r['floor'],r['room'])); continue
    p=(float(r['x']),float(r['y']),float(r['z']))
    q=min(c,key=lambda q:math.dist(p,q)); c.remove(q)
    if math.dist(p,q)>1.0: moved.append((r['floor'],r['room'],round(math.dist(p,q),2)))
print('saved',len(saved),'placed',len(rep['placed']),'missing',len(missing),'moved',len(moved))
for m in missing: print('missing floor %s room %s'%m)
for m in moved: print('moved floor %s room %s by %s m'%m)

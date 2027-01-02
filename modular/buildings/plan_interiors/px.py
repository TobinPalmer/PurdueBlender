import pymupdf
import os
REPO=os.environ.get('REPO','/tmp/repo')
PDF=os.path.join(REPO,'research/second_pass/buildings/physics_building/references/current_evacuation_floor_plans_physics_dept.pdf')
def subpaths(g):
    out=[]; cur=[]
    for it in g['items']:
        if it[0]=='re': r=it[1]; out.append([(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1),(r.x0,r.y0)]); continue
        if it[0]=='qu': q=it[1]; out.append([tuple(q.ul),tuple(q.ur),tuple(q.lr),tuple(q.ll),tuple(q.ul)]); continue
        a=tuple(it[1]); b=tuple(it[-1])
        if not cur or abs(cur[-1][0]-a[0])+abs(cur[-1][1]-a[1])>0.5:
            if cur: out.append(cur)
            cur=[a]
        cur.append(b)
    if cur: out.append(cur)
    return out
def kind(g):
    f=g.get('fill'); c=g.get('color')
    if f:
        if abs(f[0]-0.89)<.03 or abs(f[0]-0.64)<.03: return 'room'
        if f[0]==0 and f[1]==0: return 'black'
        return 'other'
    return 'line' if c and c[0]<0.3 and c[1]<0.3 else 'other'
def page(i):
    P=pymupdf.open(PDF)[i]
    res={'room':[],'black':[],'line':[],'other':[]}
    for g in P.get_drawings():
        for s in subpaths(g):
            xs=[p[0] for p in s]; ys=[p[1] for p in s]
            res[kind(g)].append((s,(min(xs),min(ys),max(xs),max(ys)),g.get('width')))
    return res, P.get_text('words')

def icons(i):
    from PIL import Image
    d=pymupdf.open(PDF); P=d[i]; out=[]
    T={}
    for n,k in ((0,'stair'),(6,'man'),(7,'woman'),(8,'freight'),(10,'elev'),(13,'wheel'),(15,'park')):
        t=pymupdf.Pixmap(d,d[3].get_image_info(xrefs=True)[n]['xref'])
        if t.n>3: t=pymupdf.Pixmap(pymupdf.csRGB,t)
        T[k]=list(Image.frombytes('RGB',(t.width,t.height),t.samples).convert('L').resize((20,20)).getdata())
    for x in P.get_image_info(xrefs=True):
        pm=pymupdf.Pixmap(d,x['xref'])
        if pm.n>3: pm=pymupdf.Pixmap(pymupdf.csRGB,pm)
        a=list(Image.frombytes('RGB',(pm.width,pm.height),pm.samples).convert('L').resize((20,20)).getdata())
        k=min(T,key=lambda k:sum(abs(p-q) for p,q in zip(a,T[k])))
        b=x['bbox']; out.append((k,(b[0]+b[2])/2,(b[1]+b[3])/2))
    return out

L=110.23
def uvf(x0,y0,w,pre=lambda p:p):
    s=L/w
    def f(p):
        x,y=pre(p); return (-57.15+(x-x0)*s, 25.2-(y-y0)*s)
    return f
TF={2:uvf(59,80,889,lambda p:(308+(p[0]-305)*.976,117+(p[1]-121)*.991)),3:uvf(59,80,889),4:uvf(70,101,852),5:uvf(69,125,825),6:uvf(43,99,924)}

"""Prepare local site grading proposals from Indiana 3DEP and asset grade geometry."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from shapely import distance, points, union_all, polygons
from shapely.geometry import Polygon, box

w=Path(__file__).parent
origin=json.loads(Path('modular/manifest.json').read_text())['origin']
snapshot=json.loads((w.parent/'master_10of10_20261211'/'graded-verified.json').read_text())
survey_foot=1200/3937

def xy(lon,lat):
    return ((lon-origin['lon'])*origin['longitude_to_meters'],(lat-origin['lat'])*origin['latitude_to_meters'])

def lookup(grid, x, y, xx, yy):
    cols=np.interp(x,xx,np.arange(len(xx)))
    rows=np.interp(y,yy,np.arange(len(yy)))
    c=np.minimum(cols.astype(int),len(xx)-2)
    r=np.minimum(rows.astype(int),len(yy)-2)
    u,v=cols-c,rows-r
    return (1-u)*(1-v)*grid[r,c]+u*(1-v)*grid[r,c+1]+(1-u)*v*grid[r+1,c]+u*v*grid[r+1,c+1]

def proj(t):
    a,b=t[:,1]-t[:,0],t[:,2]-t[:,0]
    return union_all(polygons(t[np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>0.001]),grid_size=0.01)

def smooth(a):
    a=np.clip(a,0,1)
    return a*a*(3-2*a)

# Image points are on exterior circulation surfaces, not in the roofs.
config={
    192:dict(title='SAMARA', anchor_pixels=[(366,445),(374,435),(383,429)],
             anchor_model_grade_m=0.04, pad_extent=12, terrain_join=11.5, blend=5.0,
             components=[('Samara_Foundations_Slabs_Terraces','Samara_Cherokee_Concrete'),
                         ('Samara_Foundations_Slabs_Terraces','Samara_Driveway_Brick_Paver')]),
    196:dict(title='Faith West Community Center',anchor_pixels=[(271,402),(277,412),(283,418)],
             anchor_model_grade_m=0.00, pad_extent=16, blend=6.0,
             components=[('FW_Structural_Slabs_And_Floors',None),('FW_Patio_And_Playground',None)]),
    198:dict(title='Redeemer Lutheran Church',anchor_pixels=[(466,686),(478,689),(491,692)],
             anchor_model_grade_m=0.00, pad_extent=16, blend=9.0,
             components=[('RLC_Int_Structure',None),('RLC_Ext_Shell','RLC_Concrete')]),
}
result={}
for r,c in config.items():
    dm=json.loads((w/f'{r}-bare-earth.json').read_text())
    g=np.asarray(Image.open(w/f'{r}-bare-earth.tif')).astype(float)[::-1]
    e=dm['extent']
    width,height=g.shape[1],g.shape[0]
    raster_x,raster_y=xy(e['xmin']+(np.arange(width)+.5)*(e['xmax']-e['xmin'])/width,
                         e['ymin']+(np.arange(height)+.5)*(e['ymax']-e['ymin'])/height)
    img=json.loads((w/f'{r}-ortho.json').read_text())['extent']
    def pixel_world(p):
        a,b=p
        return xy(img['xmin']+a*(img['xmax']-img['xmin'])/1000,img['ymax']-b*(img['ymax']-img['ymin'])/1000)
    anchor_xy=np.array([pixel_world(point) for point in c['anchor_pixels']])
    anchor_heights=lookup(g,*anchor_xy.T,raster_x,raster_y)
    locator=json.loads((w/f'{r}-by-material.json').read_text())
    data=np.load(w/f'{r}-by-material.npz')
    parts=[]
    for record in locator:
        name,material=record['object'],record['material']
        if not any(name==n and (m is None or material==m) for n,m in c['components']):
            continue
        t=data[record['id']]
        low=t[(t[:,:,2].max(axis=1)<=0.175)&(t[:,:,2].min(axis=1)>= -0.08),:,:2]
        if len(low): parts.append(proj(low))
    contact=union_all(parts,grid_size=.01)
    assert contact.area>35
    snap=snapshot['buildings'][str(r)]
    bx,by,_=snap['actual_bounds']
    pad=c['pad_extent']
    xmin,ymin,xmax,ymax=bx[0]-pad,by[0]-pad,bx[1]+pad,by[1]+pad
    clip=box(xmin,ymin,xmax,ymax)
    xx=np.linspace(xmin,xmax,max(2,round((xmax-xmin)/.65)+1))
    yy=np.linspace(ymin,ymax,max(2,round((ymax-ymin)/.65)+1))
    X,Y=np.meshgrid(xx,yy)
    distances=distance(points(X,Y),contact)
    source=(lookup(g,X,Y,raster_x,raster_y)-np.median(anchor_heights))*survey_foot+c['anchor_model_grade_m']
    # Preserve the fixed model block's contact band close to its slab edges.
    # Overhead roof projections are excluded from the contact constraint.
    weight=smooth((distances-.95)/c['blend'])
    Z=-.020+(source+.020)*weight
    if r==192:
        blend_back=smooth((c['terrain_join']-distances)/4)
        Z=-.020+(Z+.020)*blend_back
    row={**c,'rank':r,'xy_bounds_m':[xmin,ymin,xmax,ymax],
         'building_file':snap['library'],'asset_hash':snap['sha256'],
         'modeled_contact_plane_m':-.020,'site_anchor_xy_m':anchor_xy.tolist(),
         'exterior_raster_anchor_ft':anchor_heights.tolist(),
         'source_query':dm['query_url'],'contact_mesh_union_area_m2':contact.area,
         'site_relative_height_range_m':[float(np.min(Z)),float(np.max(Z))],
         'terrain_anchoring_status':'Provisional photo-matched exterior grade tie. Terrain raster uses US survey feet. Campus Z is a separate local datum.',
         'x_m':np.round(xx,4).tolist(),'y_m':np.round(yy,4).tolist(),'elev_m':np.round(Z,4).tolist()}
    # Use the 2023 visible driveway apron boundary for review and check the
    # actual geometry separately from a hypothetical centerline buffer.
    if r==198:
        p=json.loads((w/'198-driveway-measured.json').read_text())['driveway_inferred_pixels']
        row['concrete_apron_xy_m']=[pixel_world(x) for x in p]
    if r==196:
        # Visible asphalt bands of the north/east loop and west/south access,
        # digitized in the registered 2023 image; the terrain object is clipped
        # to the local DEM crop by its grid.
        bands=[
          [(246,218),(760,231),(808,249),(822,496),(822,807),(780,808),(784,277),(736,266),(245,252)],
          [(128,183),(193,186),(217,487),(194,490),(171,423),(155,340)],
          [(235,565),(266,633),(305,695),(353,723),(432,744),(757,765),(789,762),
           (789,808),(737,807),(429,784),(365,770),(310,746),(275,710),(228,640),(201,581)],
        ]
        row['asphalt_xy_m']=[[pixel_world(point) for point in boundary] for boundary in bands]
    if r==198:
        bands=[[(0,0),(409,0),(550,106),(594,212),(551,267),(504,297),(250,313),(124,353),(0,414)]]
        row['asphalt_xy_m']=[[pixel_world(point) for point in boundary] for boundary in bands]
    result[r]=row
    print(r,'anchor ft',np.round(anchor_heights,3),'height m range',row['site_relative_height_range_m'],
          'slab area',round(contact.area,1),'grid',[len(xx),len(yy)],flush=True)
(w/'site-patch-proposals.json').write_text(json.dumps(dict(master_sha256=snapshot['master_sha256'],sites=result),separators=(',',':')))

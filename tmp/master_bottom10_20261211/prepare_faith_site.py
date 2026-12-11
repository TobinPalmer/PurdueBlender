"""Mesh the Faith West parcel using measured patio datum and mapped paving edges."""
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from shapely import box, constrained_delaunay_triangles, distance, points, polygons, union_all
from shapely.geometry import Polygon, shape
from shapely.strtree import STRtree

WORK=Path(__file__).parent
SITE=WORK/"offcampus_site_control"
ORIGIN=json.loads((WORK.parents[1]/"modular/manifest.json").read_text())["origin"]
ORTHO=json.loads((SITE/"196-context-ortho.json").read_text())
EXTENT=ORTHO["extent"]
PIXEL_FRAME=(1240,594)
ASPHALT=[
 [(139,159),(257,105),(312,107),(315,122),(260,121),(159,180),(151,174)],
 [(312,113),(969,143),(994,164),(989,440),(658,458),(375,449),(348,426),(329,399),
  (298,359),(282,319),(260,274),(249,231),(231,228),(225,196),(244,174),(298,164)],
]
CONCRETE=[
 [(159,179),(244,139),(258,139),(255,153),(173,197)],
 [(201,243),(276,231),(287,245),(213,261)],
 [(347,211),(368,210),(370,266),(408,278),(407,291),(360,288),(344,262)],
 [(344,349),(357,351),(373,375),(401,402),(433,418),(487,426),(638,435),
  (639,445),(484,437),(430,431),(397,420),(364,396),(345,368)],
 [(633,149),(648,151),(649,437),(637,443)],
 [(988,153),(1000,156),(999,410),(990,420)],
]
# Islands and the building/patio area are not part of the access asphalt.
EXCLUDE=[
 [(349,140),(600,150),(632,215),(633,427),(481,419),(417,410),(367,379),
  (343,335),(331,282),(332,226)],
 [(246,202),(278,188),(283,233),(255,234)],
 [(693,246),(706,242),(707,257),(688,259)],
 [(799,216),(823,215),(823,227),(799,226)],
 [(936,203),(950,203),(951,240),(934,240)],
 [(937,280),(951,280),(951,321),(937,321)],
 [(936,341),(949,341),(949,367),(936,368)],
 [(899,386),(914,387),(915,424),(899,424)],
]

def world(lon,lat):
    return np.stack(((lon-ORIGIN["lon"])*ORIGIN["longitude_to_meters"],
                     (lat-ORIGIN["lat"])*ORIGIN["latitude_to_meters"]),axis=-1)

def trace(boundary):
    x,y=np.array(boundary,dtype=float).T/np.array(PIXEL_FRAME)[:,None]
    return Polygon(world(EXTENT["xmin"]+x*(EXTENT["xmax"]-EXTENT["xmin"]),
                         EXTENT["ymax"]-y*(EXTENT["ymax"]-EXTENT["ymin"])))

def project(triangles):
    xy=triangles[:,:,:2]
    det=np.abs(np.linalg.det(xy[:,1:]-xy[:,:1]))
    return union_all(polygons(xy[det>1e-5]))

def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)

parcels=json.loads((SITE/"parcel_boundaries_campus_xy.geojson").read_text())["features"]
parcel=shape(next(row["geometry"] for row in parcels if row["properties"]["rank"]==196))
asphalt=union_all([trace(b).buffer(0) for b in ASPHALT]).intersection(parcel)
asphalt=asphalt.difference(union_all([trace(b).buffer(0) for b in EXCLUDE]))
walks=union_all([trace(b).buffer(0) for b in CONCRETE]).intersection(parcel)
with np.load(WORK/"196-by-material.npz") as arrays:
    rows=json.loads((WORK/"196-by-material.json").read_text())
    patio=union_all([
        project(arrays[row["id"]]) for row in rows
        if row["object"]=="FW_Patio_And_Playground" and row["material"] in {
            "Ext_Patio_Concrete","Ext_Play_Green","Ext_Mulch_Tan","Ext_Trim_White",
        }
    ])
    slab=np.concatenate([
        arrays[row["id"]] for row in rows
        if row["object"]=="FW_Structural_Slabs_And_Floors"
    ])
low=slab[(slab[:,:,2].max(axis=1)<=.23)]
base=project(low).buffer(.22)
occupied=base.union(patio)
walks=walks.difference(occupied)
asphalt=asphalt.difference(walks.union(occupied))
grass=parcel.difference(walks.union(asphalt))
surfaces=[grass,asphalt,walks]

xmin,ymin,xmax,ymax=parcel.bounds
resolution=.8
grid=np.meshgrid(np.arange(xmin,xmax,resolution),np.arange(ymin,ymax,resolution))
cells=box(grid[0].ravel(),grid[1].ravel(),grid[0].ravel()+resolution,grid[1].ravel()+resolution)
cell_tree=STRtree(cells)
vert_lookup={}
vertices=[]
faces=[]
materials=[]
for material,surface in enumerate(surfaces):
    for index in cell_tree.query(surface,predicate="intersects"):
        clipped=surface.intersection(cells[index])
        if clipped.area<=1e-9:
            continue
        for face in constrained_delaunay_triangles(clipped).geoms:
            coords=np.array(face.exterior.coords[:-1])
            if np.linalg.det(coords[1:]-coords[:1])<0:
                coords=coords[::-1]
            ids=[]
            for point in coords:
                key=tuple(np.round(point,6))
                if key not in vert_lookup:
                    vert_lookup[key]=len(vertices)
                    vertices.append(key)
                ids.append(vert_lookup[key])
            if len(set(ids))==3:
                faces.append(ids)
                materials.append(material)

xy=np.array(vertices)
cloud=np.load(WORK/"lidar/196-usgs-2018-context.npz")["points"]
ground=cloud[cloud[:,3]==2]
tree=cKDTree(world(ground[:,0],ground[:,1]))
dist,near=tree.query(xy,k=12)
datum=217.9-.12 # Median same-feature control on the actual west patio, minus exact model patio top.
z=np.median(ground[near,2],axis=1)-datum
# No bare-earth return means no measured floor inside the building.
# The existing approved model's slab is preserved and receives subgrade support.
weight=smooth((distance(points(xy),occupied)-.4)/1.9)
z=-.02+(z+.02)*weight
report={
 "master_sha256":"aee8445996f09f945210c3148e39f4960f0d59aee6d6b15a06d18dd95987ca5e",
 "vertices":np.column_stack((xy,z)).tolist(),"faces":faces,"materials":materials,
 "parcel_id":"79-07-07-355-007.000-026",
 "parcel_area_m2":parcel.area,"basis":"Tax parcel perimeter with visible paving traces and 2018 ground-return interpolation.",
 "paving_source":ORTHO["source_query"],"paving_trace_display_pixels":{"frame":PIXEL_FRAME,"asphalt":ASPHALT,"concrete":CONCRETE,"asphalt_exclusions":EXCLUDE},
 "paving_limits":"Approximate trace. Parking-striping and curb structural details are excluded. Pavement terminates at the parcel boundary.",
 "surface_areas_m2":{name:surface.area for name,surface in zip(("grass","asphalt","concrete"),surfaces)},
 "ground_neighbor_max_dist_p50_p95_max_m":np.percentile(dist[:,-1],[50,95,100]).tolist(),
 "patio_reference_pixels":[[274,411],[286,431],[306,452]],
 "median_patios_class2_usgs_elevation_m":217.9,"model_patio_top_z_m":.12,
 "z_datum_local_elevation_m":datum,
 "z_datum_scope":"Local relative datum backed by matching west patio elevations. The 2018 point classifications/interpolation and approximate image registration limit survey accuracy.",
}
(WORK/"faith-site-r2-proposal.json").write_text(json.dumps(report,separators=(",",":")))
print(len(vertices),len(faces),report["surface_areas_m2"],report["ground_neighbor_max_dist_p50_p95_max_m"])

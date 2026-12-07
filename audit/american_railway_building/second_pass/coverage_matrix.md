# American Railway Building: coverage matrix (second pass, exterior-only)

Source ids refer to [reference_index.json](reference_index.json). Face names follow the GIS FID 107 rectangle:
**SW** = entrance face (8.28 m), **SE** = long face with the side storefront door (15.86 m), **NE** = short face toward the ME building, **NW** = long face on the alley side.

## Faces x sources (S01-S08, first research round)

| Face / feature | S01 1926 photo | S02 2015 plans (pp.105/106/109-112) | S02 p.104 photo (pre-2015) | S03 Emergency photo (current) | S05 Structurepoint 2017 photo | S06 Esri aerial | S07 LiDAR 2018 | S08 GIS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SW entrance face | full, oblique | openings measured (both floors) | full, near-frontal, camera fitted | full, oblique, **camera fitted** (matched view) | - | top edge | - | footprint edge |
| SE long face | full, oblique (1926 pattern, centre door with steps) | openings measured (both floors) | - | full, oblique, ground floor partly hidden by shrubs | full, oblique, **camera fitted, heights measured**; frieze and corner block B measured on 4-9x zooms, storefront measured with a projected u-ruler | top edge | - | footprint edge |
| NE short face | - | openings measured (both floors) | - | - | strongly foreshortened; tops of the two ground windows visible above the fence | top edge | - | footprint edge |
| NW long face | - | openings measured (both floors) | steep, low-resolution oblique (pre-2015): six arched upper windows, ground windows, continuous frieze and cornice | - | - | top edge | - | footprint edge |
| Cornice, parapet, coping | yes | - | yes | yes | yes (coping sky edge fitted = 9.654 m) | parapet outline | coping 9.66 m | - |
| Frieze belts, corner blocks, keystones | yes (belts visible) | - | yes (x3-x4 crops: belts, keystone width, tablet joints, serif letters) | yes (course analysis, tablet z and joints by camera ray) | yes (corner B dark-line profile: band 6.675-7.035, belt lines 7.61/7.70, cornice 7.83; corner block size) | - | - | - |
| Roof surface | - | - | - | - | - | membrane colour, 2-3 vents | membrane 9.25 m | - |
| Equipment yard (FID 110) | - | Mech room behind the blank NE wall | - | black slatted chain-link deeper in the yard beyond the east corner | light bronze/khaki slat fence, double gate, sign; NE ground window heads visible above the fence | yard outline | returns 2.0-2.7 m | polygon FID 110 |
| Through-glazing view | dark | - | - | interior faintly visible (pendant) through the SW arch | pale green film glass, little visible | - | - | - |

## Sources added by the research lead (S10-S16, split research mode)

"Viewed" means I opened the image and checked the feature myself; otherwise the entry is the research lead's finding as recorded in reference_index.json and `research/second_pass/buildings/american_railway_building/findings_r02_requests.md`.

| Source | Faces / areas | What it settles for the model | Used in r02 for | Checked by me |
| --- | --- | --- | --- | --- |
| S10 2018 master-plan photo (leaf-off) | SW full, SE full length, yard gate at B | SE storefront (single door, two sidelights), concrete landing pad (~2.6 x 1.7 m) with dark mat, both SW blocks inscribed '1926', 3-stone tablet with a recessed border, 3-course (~0.21 m) soldier water table on SW and SE, khaki gate with a black metal fence behind it, bricked-in pre-2015 SW louver | storefront (kept), landing pad + mat, second '1926', tablet margin, water table, fence colours | viewed (zoom sheet `dev/r02d/zoom_base_s10_s11.jpg`: water table near corner C, light strip below it) |
| S11 2018 Flickr photo | SW near-frontal, NW bays 5-6 near corner D | NW treatments match SE (3-tier arched sash, rectangular keystones, impost blocks, rowlock rings, soldier lintels, frieze belts, water table); active 8-blade louver in the NW frieze over the 6th NW arch (~0.41 x 0.50 m, z ~7.10-7.60); both '1926' blocks centred over the upper SW windows | NW louver, water table on NW, second '1926' | viewed (zoom sheet `dev/r02d/zoom_louver_block_s11.jpg`; my brick count gives a louver width of ~0.34-0.36 m against the research lead's 0.41-0.43 m; 0.41 used) |
| S12 2005 Flickr photo (pre-renovation) | SW frontal, NW full length raking | six NW bays on both storeys, no NW door; symmetric '1926' blocks | NW counts (already modelled from the plans) | not viewed (research lead) |
| S13 1926 archive scan | SW, SE | higher-resolution S01: frieze belts, corner blocks, keystones, both date stones | consistency check only | not viewed (research lead) |
| S14 2023 3-inch ortho | roof, yard, SE pad | exactly two pipe vents (~0.20-0.25 m, ~0.40-0.45 m tall) at u_from_SW 5.92 / 9.23, v_from_SE 3.94 / 3.71, one low drain at u 1.74, v 3.73; no hatch, no rooftop unit; SE pad | roof vents and drain (replace the r01 estimates), pad size | positions taken from the research lead's homography; converted to the building frame (x = -L/2 + u, y = -W/2 + v) |
| S15 2025 6-inch ortho | roof, NW alley, yard | same two vents in 2025; paved alley up to the NW wall, no NW doors or ground equipment; fenced yard perimeter with a condensing pad; the small canopy at the right of S05 belongs to the ME building | no NW ground objects; S05 canopy not modelled | not viewed (research lead) |
| S16 historic DB + GIS phases | footprint, yard | footprint unchanged since 1926; the FID 110 yard is the 1997 air-conditioning addition | no change (yard kept as a fenced enclosure) | not viewed (research lead) |

## What is measured and what is estimated

| Face | Opening counts and centres | Opening sizes | Vertical datums | Details | Status |
| --- | --- | --- | --- | --- | --- |
| SW | measured (plans; confirmed by S01, S02 p.104, S03, S11, S12) | measured (plans: rect 0.87 m, arch 1.52 m, door 0.89 m in plan / 1.0 m in photo) | S03 fit (matched view) | tablet, both '1926' blocks, keystone, door surround, lamps, stoop, water table: photos (S03, S10, S11) | measured |
| SE | measured (plans; confirmed by S01, S03, S05, S10) | measured (plans: 1.17 m openings; storefront 2.44 m from the S05 u-ruler) | **measured** (S05 fit: sill top 3.48, transom 5.37, crown 6.06, ground windows 1.39-2.35, lintel top 2.57, door head 2.35, cornice 7.83-8.31, coping 9.65; corner B profile: frieze band 6.675-7.035, keystone top 6.673, corner block 6.675-7.095, belt lines 7.61 / 7.70) | photos (S05, S10); landing pad S10/S14 | measured |
| NE | measured (plans: upper rect-arch-rect; ground only two windows near B, the A end is blank behind the yard) | measured (plans) | **estimate**: same sill course, cornice and coping as the photographed faces | by symmetry with SW (no tablet: the tablet is documented only on the entrance face); the wall below the fence is in no photograph | estimate for elevation details |
| NW | measured (plans; six bays, no door, confirmed by S02 p.104, S12, S15) | measured (plans: 1.17 m openings, same centres as SE) | same datums as SE (frieze, cornice, water table continuous: S02 p.104, S11) | treatments as SE, confirmed for bays 5-6 by S11; louver from S11 | measured for bays 5-6, by symmetry elsewhere |
| Roof | - | - | membrane 9.25, coping 9.66 (LiDAR) | two pipe vents and one drain at the S14 positions (research lead's measurement); membrane slope not modelled (flat at the LiDAR median) | measured positions, estimated vent detail |
| Equipment yard | - | - | fence ~1.95 m (S05: the NE ground window heads show above it) | khaki slat gate and SE run (S05, S10); black metal fence on the NW and NE runs (S03, S10); condensing units are **estimates** | estimate inside the yard |

## Remaining gaps

1. The NE face below the fence line is in no photograph; its ground windows come from the plans and their lintel heads from S05.
2. NW bays 1-4 are seen only in the pre-renovation raking views (S02 p.104, S12); their details follow bays 5-6 (S11) and the SE face.
3. No as-built elevations or sections; heights come from photogrammetric fits (S05, S03) anchored to LiDAR (coping 9.66 m) and the door threshold.
4. Equipment inside the yard is not visible in any source; the condensing units are generic estimates.
5. Interior: out of scope (exterior-only mode, brief 1.6). The first-pass interior objects are kept; only what shows through the glazing matters.

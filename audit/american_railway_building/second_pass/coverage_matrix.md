# American Railway Building: coverage matrix (second pass, exterior-only)

Source ids refer to [reference_index.json](reference_index.json). Face names follow the GIS FID 107 rectangle:
**SW** = entrance face (8.28 m), **SE** = long face with the side storefront door (15.86 m), **NE** = short face toward the ME building, **NW** = long face on the alley side.

## Faces x sources

| Face / feature | S01 1926 photo | S02 2015 plans (pp.105/106/109-112) | S02 p.104 photo (pre-2015) | S03 Emergency photo (current) | S05 Structurepoint 2017 photo | S06 Esri aerial | S07 LiDAR 2018 | S08 GIS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SW entrance face | full, oblique | openings measured (both floors) | full, near-frontal, camera fitted | full, oblique | - | top edge | - | footprint edge |
| SE long face | full, oblique (1926 pattern, centre door with steps) | openings measured (both floors) | - | full, oblique, ground floor partly hidden by shrubs | full, oblique, **camera fitted, heights measured**; r02: frieze and corner block B measured on 4-9x zooms, storefront measured with a projected u-ruler | top edge | - | footprint edge |
| NE short face | - | openings measured (both floors) | - | - | strongly foreshortened; tops of the two ground windows visible above the fence | top edge | - | footprint edge |
| NW long face | - | openings measured (both floors) | steep, low-resolution oblique (pre-2015): six arched upper windows, ground windows, continuous frieze and cornice | - | - | top edge | - | footprint edge |
| Cornice, parapet, coping | yes | - | yes | yes | yes (coping sky edge fitted = 9.654 m) | parapet outline | coping 9.66 m | - |
| Frieze belts, corner blocks, keystones (r02) | yes (belts visible) | - | yes (x3-x4 crops: belts, keystone width, tablet joints, serif letters) | yes (course analysis, tablet z and joints by camera ray) | yes (corner B dark-line profile: band 6.675-7.035, belt lines 7.61/7.70, cornice 7.83; corner block size) | - | - | - |
| Roof surface | - | - | - | - | - | membrane colour, 2-3 vents | membrane 9.25 m | - |
| Equipment yard (FID 110) | - | Mech room behind the blank NE wall | - | black slatted chain-link deeper in the yard beyond the east corner | light bronze/khaki slat fence, double gate, sign, small canopy; NE ground window heads visible above the fence | yard outline | returns 2.0-2.7 m | polygon FID 110 |
| Through-glazing view | dark | - | - | interior faintly visible (pendant) through the SW arch | pale green film glass, little visible | - | - | - |

## What is measured and what is estimated

| Face | Opening counts and centres | Opening sizes | Vertical datums | Details | Status |
| --- | --- | --- | --- | --- | --- |
| SW | measured (plans; confirmed by S01, S02 p.104, S03) | measured (plans: rect 0.87 m, arch 1.52 m, door 0.89 m in plan / 1.0 m in photo) | 2015-photo fit (sills 3.69, crown 6.37), to be reconciled with the continuous sill course of the SE fit (3.48) | tablet text, '1926' block, keystone, door surround, lights, stoop: photos | measured, heights partly reconciled |
| SE | measured (plans; confirmed by S01, S03, S05) | measured (plans: 1.17 m openings; storefront 2.44 m from the S05 u-ruler, r02) | **measured** (S05 fit: sill top 3.48, transom 5.37, crown 6.06, ground windows 1.39-2.35, lintel top 2.57, door head 2.35, cornice 7.83-8.31, coping 9.65; r02 corner B profile: frieze band 6.675-7.035, keystone top 6.673, corner block 6.675-7.095, belt lines 7.61 / 7.70) | photos | measured |
| NE | measured (plans: upper rect-arch-rect; ground only two windows near B, the A end is blank behind the yard) | measured (plans) | **estimate**: same sill course, cornice and coping as the photographed faces | by symmetry with SW (no tablet assumed: the tablet is documented only on the entrance face) | estimate for elevation details |
| NW | measured (plans: six upper arched windows and six ground windows, no door; counts confirmed by the p.104 oblique) | measured (plans: 1.17 m openings, same centres as SE) | **estimate**: same datums as SE (the sill course, frieze and cornice run round the building; p.104 shows them continuous) | by symmetry with SE | estimate for elevation details |
| Roof | - | - | membrane 9.25, coping 9.66 (LiDAR) | vent count/position approximate (aerial) | measured heights, estimated equipment |
| Equipment yard | - | - | fence ~1.95 m (S05: the NE ground window heads show above it; LiDAR 2.0-2.7 m includes posts/equipment) | gate and SE fence from S05/S03; NW screen fence and the condensing units are **estimates** | estimate |

## Remaining gaps

1. The NW face appears only in the steep, low-resolution pre-2015 oblique of S02 p.104, and the NE face below the fence line in no photograph. Their opening schedules come from the 2015 plans (measured); their elevation details follow the photographed faces by symmetry.
2. No as-built elevations or sections; heights come from photogrammetric fits (S05, S02 p.104) anchored to LiDAR (coping 9.66 m) and the door threshold.
3. Rooftop vents and hatches are approximate (aerial at about 0.15-0.3 m/px).
4. Equipment inside the yard is not visible in any source; the condensing units are generic estimates.
5. Interior: out of scope (exterior-only mode, brief 1.6). The first-pass interior objects are kept; only what shows through the glazing matters.

# Discrepancy & Quality Checklist — R194 Delta Delta Delta (`massing_house_301841333_affe21e`)

## Baseline vs. Real-World Discrepancies Fixed in `revision_r01`
| ID | Baseline Issue | Real-World Evidence | Second-Pass Resolution |
|---|---|---|---|
| **D01** | Flat roof slab (`Z=7.85`) + undersized central hipped box (`Z=10.05`) | `esri_z19_aerial.png`, all 4 `bing_birdseye_z21_*.jpg` | Full analytical double-cruciform cross-gabled architectural shingle roof with 6 triangular gable ends, white rakes/cornice returns, gable attic vents, 8 crisp valleys, ridge & NW kitchen exhaust vents (`Z_RIDGE = 10.65 m` matching GIS 35 ft = `10.67 m`) |
| **D02** | Single uniform dark-tan brick across both stories | `bing_birdseye_z21_south/east_closeup.jpg`, `panhellenic_ddd_exterior_arched_windows.jpg` | Calibrated two-tone masonry: warm buff-tan running-bond brick on 1F + lighter warm cream-buff brick on 2F & gables, separated by a crisp continuous white limestone belt course |
| **D03** | Generic rectangular openings / flat box arch stones | `panhellenic_ddd_exterior_arched_windows.jpg`, `bing_birdseye_z21_south/east_closeup.jpg` | True recessed tall semicircular-arched 1F sunburst windows with white radial fanlight mullions & radiating soldier-course brick arch surrounds on all South & SE front/side bays; crisp white multi-pane 2F & rear windows with sills/lintels; 100% unblocked transparent glazing |
| **D04** | Oversized portico slab (`Y=-14.05..-2.85`) and blocky entry stairs | `bing_birdseye_z21_south/west_closeup.jpg` | Monumental 4-column semicircular 2-story classical portico with fluted Tuscan/Doric columns, plinth bases, capitals, curved white entablature with raised `Δ Δ Δ` lettering, dark charcoal flat membrane roof & crisp white semicircular parapet rim, curved limestone entry plaza with iron patio sets, and central limestone front steps |
| **D05** | Missing East end enclosed brick exit stair & North rear vestibule detailing | `bing_birdseye_z21_east_closeup.jpg`, `bing_birdseye_z21_north_closeup.jpg` | Sloping brick egress stair parapet enclosure at East end gable (kept within `local_bounds_m` envelope) and flat-roofed 1-story North rear entry vestibule with parapet coping & concrete walkway |
| **D06** | 1,328 fragmented objects + leaked `Collection` & `Presentation_Camera_Lights` (camera + 2 lights) | `baseline.blend` inspection | Consolidated 7-mesh hierarchy parented to identity `AssetRoot_massing_house_301841333_affe21e`, sole collection `Asset_massing_house_301841333_affe21e`, 0 cameras, 0 fonts, 100% invisible native Cycles AREA lights |
| **D07** | Flat 2-node untextured shaders & empty schematic interior | `baseline.blend` inspection | 100% procedural PBR + bump/roughness materials (0 flat shaders) + custom packed RGBA textures (`DDD_Crest`, `DDD_Composite`, `DDD_Landscape`, `DDD_WovenRug`); full walkable 2-story furnished interior with continuous baseboards & crown molding |

## Zero-Defect Technical Gates Enforced Before Handoff
- [ ] Fresh-open contract (`Building_massing_house_301841333_affe21e`, sole collection `Asset_massing_house_301841333_affe21e`, identity root at `(0,0,0)`, local coordinates preserved, 0 cameras/fonts/stray/unparented/visible lights)
- [ ] 0/0/0 SAT same-normal coplanar overlaps at BOTH 4 mm & 6 mm
- [ ] 0 inverted closed mesh shells (centroid-referenced signed volume)
- [ ] 0 floating furniture/fixture islands (>= 2 cm detached from floor/wall/support)
- [ ] 0 blocked exterior glazing panes (3×3 raycast)
- [ ] 0 interior containment violations (strictly inside footprint & below roof slopes)
- [ ] 0 flat 2-node untextured shaders & 100% packed RGBA images (0 external paths)
- [ ] Visual inspection via `read_file` of every exterior, interior, and floorplan cutaway render

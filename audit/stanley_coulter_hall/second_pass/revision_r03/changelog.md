# Stanley Coulter Hall (`stanley_coulter_hall`) — Second-Pass Changelog (`r03`)

- **Asset Path:** `modular/buildings/stanley_coulter_hall.blend`
- **Exported Collection:** `Asset_stanley_coulter_hall` (`AssetRoot_stanley_coulter_hall` identity root)
- **Builder Script:** `modular/buildings/build_stanley_coulter_hall_second_pass.py`
- **Review Renderer:** `audit/stanley_coulter_hall/second_pass/render_sc_review.py`
- **Asset SHA-256 (`r03`):** `eb4e8435da04ea4e4db2d5c58f9d682491ccf5e056e588076cc2144fd5afd49b`
- **Local Bounds (`r03`):** `X ∈ [-29.2296, 29.3429]`, `Y ∈ [-25.9483, 31.5346]`, `Z ∈ [-0.2000, 16.2500]` (`58.57 × 57.48 × 16.45 m`)
- **Portability:** 44 objects (14 mesh objects, 1 3D inscription font object, 28 calibrated interior area lights, 1 identity root), 44 procedural PBR materials, 0 materialless meshes, 0 external/unpacked images.

## Summary of Changes (`baseline` -> `r01` -> `r02` -> `r03`)
- **Exterior (10/10 target):**
  - Corrected baseline 90° rotated orientation error (main facade faces **South** onto Oval Drive, strictly matching Purdue GIS FID 56 `+0.890453° CCW` footprint with exact 12-vertex `SC_Foundation_Limestone_Plinth` and removed foreign sidewalk slabs).
  - Corrected story count to 2 principal stories over raised daylight Ground/Basement level (`G: 0.00–2.38 m`, `1F: 2.55–6.18 m`, `2F: 6.36–10.12 m`, 1994 eave `10.55 m`, 1917 eave `11.15 m`, ridge `15.65 m`, rooftop penthouses `16.25 m`, matching GIS `F01/F02/R` & 2018 LiDAR `p50/p90/p99`).
  - Modeled Hero South Portico matching `purdue_english_front.jpg`: limestone border frame + upper corner blocks, 3D engraved `"STANLEY COULTER HALL"`, two smooth tapering columns with molded bases & capitals, stepped voussoir arch, arched glazed transom, paired aluminum/glass double doors, 6 limestone steps, cheek walls, 3 smooth tubular steel handrails, wall sconces.
  - Modeled exact punched masonry window/door openings on all 4 outer facades (South 5 recessed 3-light/arched-transom bays + 3+3 pavilion bays; North 1994 NE portal w/ open iron rail + 2-story corner stairwell glass + 6 pairs + 1 NW window with individual pale limestone sills, sunken brick/CMU service enclosure w/ iron gate, 2 basement intake grilles, NW areaway & yellow bollards; East/West 3 pavilion bays + SE/SW limestone stairwell portals + 7 main bays + 1994 step-in & NE East-return corner glass) and all 4 courtyard inner walls.
  - Modeled exact aerial-matched multi-zone roof: U-shaped 1917 terracotta hipped roof w/ SW/SE pavilion hips, flush south inner mechanical deck + 4 pale-metal louvered penthouses, 1994 north U-rim + flat gray membrane roof, open central courtyard (`32.1 × 15.5 m`) with brick planters, benches, and hollow glass circular skylight drum with radial mullions over the basement rotunda.
- **Interior (10/10 target — `r03` slab & completeness refinements):**
  - Rewrote `add_wing_slab` with **100% disjoint non-overlapping slab rectangles** (eliminating all `V_JUNC` coplanar slab overlap/z-fighting) and clean architectural cutouts for **all 3 switchback stairwells (`S02`, `S03`, `S04`), East Elevator Shaft (`E01`), South Entry Vestibule (`1H02`), and Central Courtyard**.
  - Verified zero clipping across every punched window and door (SC 239 film wall windowless behind screen; SC 231 whiteboard on solid east partition; vestibule slab cut clear of South entrance doors; all partitions anchored on solid brick piers).
  - Furnished all 3 floors completely based on 2022 Purdue BOT Exhibit C plans & ITaP/CLA records: South Entry Lobby `1H02` (8 steps, 3 open tubular brass rails, directory, wainscoting, globe pendants), Sunlit 2F South Gallery `2H01`, SC 239 tiered lecture/screening auditorium + hollow rear projection booth `239C/D`, SC 231 + North Wing computer labs (`179/183/189`, `277/283/289`, `G046`), SC 134 seminar room, SC 136 English Dept lounge (leggy coffee table, open-front filled bookcases, reception desk, sofa), Basement Circular Rotunda bathed in real overhead courtyard skylight daylight, Grad Hub `G063/G073`, Mechanical Room `G097`, restrooms, and all outer + inner courtyard faculty offices on Floors 1 & 2.

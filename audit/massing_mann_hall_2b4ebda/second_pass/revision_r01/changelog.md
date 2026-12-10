# R156 Gerald D. and Edna E. Mann Hall (`MANN`, `massing_mann_hall_2b4ebda`) — Second-Pass `revision_r01` Changelog

- **Building:** Gerald D. and Edna E. Mann Hall (`MANN`, Building `#1414`, SMAS `BID0000958`, Purdue GIS `FID 635`)
- **Address:** 203 S. Martin Jischke Drive, Discovery Park, West Lafayette, IN 47907
- **Architect & Interior Designer:** Brenner Design Incorporated (2007)
- **Builder Script:** `modular/buildings/build_massing_mann_hall_2b4ebda_second_pass.py`
- **Texture Generator:** `audit/massing_mann_hall_2b4ebda/second_pass/revision_r01/generate_textures.py` (`8/8` 2×-supersampled portable RGBA PNGs)
- **Audit & Render Script:** `audit/massing_mann_hall_2b4ebda/second_pass/revision_r01/audit_and_render.py`
- **Verified Asset:** `modular/buildings/massing_mann_hall_2b4ebda.blend` (`2,361,738` bytes)
- **Verified SHA-256:** `f3e306073fe90dc1af517ad5e65ce442a070b47c766efb676dcefa164b3d3d3c`

---

## 1. Exterior Architectural Upgrade (`P01..P04`, `PLAN1`, `MAP1`, `A01`, `D2..D4`, GIS `FID 635`)
- **Exact Campus-World GIS Contract Preserved:** Built directly from the 40 deduplicated Purdue GIS `FID 635` footprint vertices in Campus World XY (`X ∈ [-779.7341, -746.2299]`, `Y ∈ [-519.2284, -455.9673]`, `Z ∈ [0.0026, 15.4564] m`, zero subterranean geometry `< 0.000 m`), sole top-level collection `Asset_massing_mann_hall_2b4ebda`, identity `AssetRoot_massing_mann_hall_2b4ebda` at `(0, 0, 0)`.
- **Continuous `0.86 m` Buff Indiana Limestone Plinth (`MANN_Limestone_Plinth`):** 2-course ashlar plinth wrapping all four elevations and cleanly omitted across exterior doors (`MANN-6`, `W2`, `W3` service door, `W6`, `MANN-8`).
- **North Elevation (`V38..V33`, `P01, P04`):**
  - 1-story NE red-brick wing (`V37→V38`) with recessed `6×3` silver aluminum ribbon window + grounded white 2-rail painted-steel terrace guardrail (`+6.25 m`).
  - 2-story solid windowless red-brick North Tower (`V35→V36`, `+10.08 m` w/ silver coping) and East cheek F2 `4`-lite ribbon window (`V36→V37`).
  - 2-story `7`-bay green-tinted curtain wall (`V33→V34`) with clear-anodized satin silver aluminum mullions, inter-story silver spandrel, deep-teal upper spandrel, and `MANN-6` double glazed entry doors.
  - **Post-2007 dark charcoal-slate North entrance canopy (`MANN_Canopy_Dark`)** supported by 2 grounded square painted-steel posts with concrete footings and 2 recessed soffit downlights.
- **East Elevation (`V38..V11`, `P01, A01`):**
  - Three stepped 1-story terracotta-red brick research wings (`V38→V39`, `V02→V03`, `V06→V07`) each featuring recessed `4×3` silver aluminum windows with limestone sills & sealed interior white drywall reveal liners.
  - Three recessed East courtyard notches (`V39..V02` 1-st slot, `V03..V06` & `V07..V10` deep `4.57 × 3.05 m` pockets with 2-story 2-col glazed back walls), set-back 2-story East-Central red-brick wall (`X=-750.90`) with F2 `4`-lite and `6`-lite ribbon windows overlooking white TPO terraces, and SE 1-story wing (`V10→V11`) combining a North brick shoulder with a `6`-col green-tinted curtain wall.
- **South Elevation (`V11→V19→V20`, `A01, P03`):**
  - Continuous 1-story (`+5.89 m`) `18`-column green-tinted curtain-wall pavilion (`14` straight cols + `4` angled SSW cols housing `MANN-8` ADA entrance doors & grounded concrete apron; **zero** South canopy).
- **West `6.9°`-Splayed 7-Module Sawtooth Elevation (`V20..V33`, `P02, P03, P04`):**
  - `W1` 8-col 2-story NW curtain wall exposing the sculptural NW atrium stair, `W2`/`W4`/`W6` recessed 2-col glazed slots flanked by silver composite metal cheeks (`W6` with grounded concrete stoop & brushed-stainless pipe handrails), `W3` & `W5` 2-story `5×4` blank silver composite metal rainscreen bays with dark reveal joints (`W3` Col 1 flush silver service door), and stepped `W7` (North 4 cols 2-story returning East along `Y = -511.93` with F2 glazed south cheek; South 4 cols stepping down to 1-story `+5.89 m`).
- **White TPO Roofs, North-Rising Sloped Clerestory Monitor (`+10.52 → +11.88 m`) & Signature `14.33 m` Tilted Cylindrical Glass Rotunda Drum (`+13.62 N → +15.43 m S`):**
  - Bright white single-ply TPO decks (`MANN_Roof_TPO`) cleanly cut around the clerestory and rotunda openings so natural daylight floods the double-height interiors.
  - Continuous `1.52 m`-module silver-mullioned clerestory ribbons under a `1.8°` North-rising white TPO shed roof.
  - `24`-facet `4`-ring clear-anodized silver aluminum cylindrical glass drum (`Center (-764.48, -473.48), R = 7.163 m`) crowned by an exact `7.28°` SSE-rising brushed-silver fascia, light-grey flat cap (`MANN_Roof_Drum_Cap`), warm white circular interior soffit with 12 recessed downlights, and slender brushed-stainless vertical exhaust flue braced on the ESE flank (`P01, D2`).

---

## 2. Walkable 2-Story Interiors (`P05..P08`, Purdue 2026 BEP Rooms `120–266`)
- **NW Double-Height Entry Atrium & Open Sculptural Staircase (`P06`):** Cream terrazzo apron, cherry/granite PARI security reception desk w/ dual monitors, wall-mounted bronze dedication plaque (`Tex_Lobby_Plaque`), and open-riser maple-and-steel L-turn staircase w/ twin dark-steel stringers, grounded mid-landing steel columns, double tubular brushed-aluminum handrails, and perforated stainless wire-mesh balustrades (`>= 6.88 m` headroom).
- **Central Rotunda Atrium, Monumental Slate LED Wall, Elevator & Curved Cherry Conference Pod (`MANN 160`, `P05, P08`):**
  - Circular cream terrazzo inlay meeting fine speckled slate-blue commercial carpet (`Tex_F1_Blue_Carpet`).
  - Continuous 2-story+ dark charcoal slate-tile feature wall (`MANN_Int_Slate_Wall`) studded with `14` staggered recessed cyan/amber/emerald glowing LED sculptural light bars, brushed-stainless passenger elevator (`"1"` / `"2"` floor badges & illuminated hall call stations), and wall-mounted building directory (`Tex_Elev_Directory`).
  - Iconic curved honey-cherry wood Rotunda Conference Pod (`MANN 160`) accented with `11` vertical brushed-silver standoff rods and multi-pane clear interior glass, housing a beveled walnut conference table, 8 rolling ergonomic chairs, 75" live `Tex_PARI_Screen` HDTV, and glass `Tex_Whiteboard`.
- **Floor 2 Collaborative Bridge Lounge (`P07`):** Sweeping curved mezzanine bridge clad in Brenner Design interlocking tan/brown/dusty-blue geometric carpet (`Tex_F2_Geo_Carpet`), curved pale-sage mezzanine fascia w/ dark linear HVAC grilles, continuous tubular brushed-aluminum + perforated stainless wire-mesh guardrails along 100% of open rotunda & atrium edges, brushed-aluminum oval high-top collaboration bar + 4 sculpted white swivel barstools, olive-charcoal club armchairs + maple cube table, round aluminum café bistro sets, smooth organic potted ficus plants, slate-teal (`#3E5C66`) accent walls, and suspended floating white gypsum ceiling clouds w/ square frosted-glass pendants under the sloped clerestory.
- **East 1-Story Research Labs (`153` DCTC, `154` Applied Hypersonics, `166` Peraton Labs):** Articulated steel/epoxy lab benches, dual-monitor `Tex_Telemetry_Screen` CAD/CFD workstations, 4-spoke chrome lab stools, compute/telemetry equipment racks, glass whiteboards, sealed drywall window reveals, and `2×2` ACT ceilings.
- **South/SE Sunlit Seminar & Break Commons (`MANN-8`):** Modular seminar tables & 4-leg chairs plus breakroom kitchenette (5-door articulated walnut upper/lower cabinets, granite countertop, 5-wall hollowed stainless sink & gooseneck faucet, stainless microwave, coffee brewer & double-door stainless refrigerator).
- **F1 & F2 Multi-Stall ADA Restrooms, F2 PARI Admin (`225/225H`) & `266` Research Suite, F2 SW Clerestory Studio & `W6` Egress Stairwell:** 4-wall glossy white subway tile restrooms with pure-white 5-wall hollowed porcelain vanity sinks & chrome drains, concave wall-hung porcelain urinals w/ Sloan flushometers & privacy screens, barrel-hinged stalls w/ 24-seg porcelain toilets & wall-flanged ADA grab bars; F2 Room 225 executive PARI boardroom; F2 SW clerestory studio; and `W6` enclosed switchback fire stairwell (`>= 3.11 m` headroom) with illuminated `Tex_Exit_Sign` signage.

---

## 3. Verifier-Parity Fresh-Open Forensic Audit (`audit_report.json`) — ALL LITERAL ZEROES!
- **Contract:** `Scene = Building_massing_mann_hall_2b4ebda`, sole top-level `Asset_massing_mann_hall_2b4ebda`, identity `AssetRoot_massing_mann_hall_2b4ebda` (`0` unparented), `6` semantic meshes (`72,464` verts / `56,068` polys / `125,260` tris / `4,917` closed watertight shells), `22/22` camera/glossy-invisible AREA lights, `51` calibrated multi-node PBR materials, `8/8` portable packed 2× RGBA images (`//textures/MANN_*.png` in BOTH `img.filepath` & `img.packed_files[*].filepath`).
- **True Plane-Bucketed AABB-Sweep 2D-Clipped SAT (`125,260` tris):** **`4 mm = 0 / 0 / 0`** · **`6 mm = 0 / 0 / 0`**
- **True Symmetric Surface-to-Surface BVH BFS Floating (from `Z <= 0.12 m`):** **`18 mm = 0 / 4,917`** · **`25 mm = 0 / 4,917`**
- `non_manifold_edges = 0` · `inverted_shells = 0` · `smooth_gt65 = 0` · `mirrored_img_uvs = 0` · `sky_leaks = 0 / 12` · `stair_headroom_min = 3.11 m` · `flat_2node_materials = 0` · `wave_wood_shaders = 0` · `obj_coord_tex_brick = 0` · `unpacked_images = 0` · `non_portable_images = 0` · `camera_visible_lights = 0` · `stale_renders = 0 / 22` · **`ALL_GATES_PASS = true`**!

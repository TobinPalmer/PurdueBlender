# Independent Second-Pass Visual Review (`review_r03`) — R184 Utility Plant Office Facility (`UPOF`)

- **Asset ID:** `massing_utility_plant_office_facility_e219ef5`
- **Revision Reviewed:** `revision_r03`
- **Exact Saved Asset:** `modular/buildings/massing_utility_plant_office_facility_e219ef5.blend`
- **Verified SHA-256:** `1a8fb3234058e37827a38d0551f6545b499da7465e2f05ef0d76c1b3690eb5a0` (matches `revision_r03/metadata.json`)
- **Reviewer:** `verifier-2` (independent Gemini visual reviewer, Blender 5.3.1)
- **Exterior Score:** **9.4 / 10.0** (up from 8.6 in `review_r02`)
- **Interior Score:** **8.6 / 10.0** (up from 7.87 in `review_r02`)
- **Overall Score:** **9.0 / 10.0** · **Acceptance Threshold:** `10.0 / 10.0` (both ext & int) · **Verdict:** **NOT ACCEPTED**

---

## 1. Resolution Status of `review_r02` Findings (F01–F08)

| r02 ID | Summary | r03 Status | Verification Evidence |
|---|---|---|---|
| **F01** | Mirrored vestibule display (`ELECTRICAL DISTRIBUTION 12.47 kV`) | **RESOLVED** | 0 mirrored suspects across all image-textured polygons (`inspect_audit.py`); visually confirmed left-to-right in `i01_vestibule_display_f01.png`, `i03`, `i06`, `i08`. |
| **F02** | Blocky lounge/task chairs & crude urinals | **PARTIAL** | Lounge chairs (`i01`, `int_21`) and 5-star caster task/conference chairs (`i03`, `i06`, `i08`) are much improved; Men's urinals remain bucket-on-board with exposed front pipe (`i05_mens_urinals_closeup.png` → **r03 F04**). |
| **F03** | Clipart wall art & uniform books | **RESOLVED** | 5 custom utility/Purdue prints (`UPOF_WallArt0/3/4/5/6.png`) and varied multi-height/color books (`int_14`, `i08`, `c01`). |
| **F04** | Uniform white/grey interior finishes | **RESOLVED** | Distinct per-room flooring, corridor teal wainscot + chair rail, ADA room plates, evacuation maps, and fire extinguishers. |
| **F05** | East pavilion planter blocking glazing | **RESOLVED** | 0/171 exterior panes blocked within 0.45 m (`inspect_audit.py`); verified in `i02_vestibule_planters_f05.png`. |
| **F06** | Exterior limestone material exposed indoors | **RESOLVED** | 0 exposed exterior materials indoors across all interior light raycasts (`inspect_audit.py`, `i07_breakroom_f06.png`). |
| **F07** | Plain facade detail | **PARTIAL (minor regressions)** | Added F2 louvers, South meter/disconnect/Knox box, door wall-packs, West junction box; however, louvers expose bright silver `Ext_Metal_Rib` backing, wall-packs leave ~5 cm rib stubs below them, and South meter conduit dead-ends on F2 siding (**r03 F05, F06**). |
| **F08** | No ground-level photo references | **EXTERNAL LIMITATION** | Honestly disclosed in `sources/README.md` and independently confirmed via web search that no public/openly licensed ground-level photos of 419 S. Grant St. exist (Street View cannot be harvested). |

---

## 2. Independent Technical & Portability Gates

- **Fresh-open & Export Contract:** PASS (`Building_massing_utility_plant_office_facility_e219ef5`, `Asset_massing_utility_plant_office_facility_e219ef5`, identity `AssetRoot_*`, 0 unparented objects, 0 cameras/fonts/curves).
- **Portability:** PASS (25 packed RGBA images, 0 unpacked external images, 0 external libraries, 100 PBR materials, 0 flat untextured).
- **World Footprint & Roof Alignment:** PASS (`bounds_world_m` within `<= 3.1 cm` of `manifest.json` / OSM Way `301832277`; monoslope standing-seam roof `8.25–9.85 m` matches Purdue GIS `R = 32.5 ft` and Esri z19 trapezoidal shadow).
- **SAT Coplanar Overlaps / Protrusions / Glazing / Mirrors / Exterior-Indoors:** PASS (0 SAT overlaps at 4 mm and 6 mm across all 6 categories, 0 interior protrusions, 0 below-slab vertices, 0/171 blocked glazing panes, 0 mirrored image panels, 0 exposed exterior materials indoors).
- **Zero Floating Geometry:** **FAIL** (see **F01** and **F02** below).

---

## 3. Score Breakdown

### Exterior — `9.4 / 10.0`
| Criterion | Max | Awarded | Notes |
|---|---:|---:|---|
| Windows & openings | 3.0 | 2.8 | Clean frames/mullions/sills/frosted restroom glass, 0 blocked panes; `-0.2` ground-level window rhythm photo-unverified (no public street photos). |
| Signature architecture | 2.5 | 2.2 | Crisp East pavilion, 3D signage, ADA ramp/canopy; `-0.3` for bright silver louver backing (`F05`), South conduit F2 dead-end (`F06`), and wall-pack rib stubs (`F05`). |
| Proportions, roof & silhouette | 2.0 | 2.0 | Exact campus world footprint, monoslope roof, curbed RTUs, pavilion silhouette match Esri z19 + GIS FID 296. |
| Materials, color & depth | 1.5 | 1.4 | 100% PBR, rich brick/limestone/metal-rib/bronze depth; `-0.1` louver backing material mismatch + unverified ground-level hue. |
| Whole-building consistency | 1.0 | 1.0 | Cohesive across all 4 elevations, obliques, aerial, and roof ortho. |

### Interior — `8.6 / 10.0`
| Criterion | Max | Awarded | Notes |
|---|---:|---:|---|
| Layout, circulation & floorplan | 2.0 | 1.8 | Authentic 2-story BEP program; `-0.2` for 14.2 cm vertical partition T-junction gap in F1 reception north wall (`F03`). |
| Furnishings, fixtures & equipment | 2.0 | 1.7 | Strong lounge/task chairs, SCADA wall, server racks, archive; `-0.3` for crude Men's urinals & unbracketed divider + rolling office chairs at breakroom cafe tables (`F04`). |
| Materials, lighting, trim & signage | 2.0 | 2.0 | 25 packed textures, 0 mirrored panels, room-by-room finish variety, ADA plates, evacuation maps, balanced troffers. |
| Zero clipping, floating & errors | 2.0 | 1.2 | 0 SAT/protrusions, but `-0.8` for 3-piece floating F1 & F2 hydration stations (`F01`) and floating restroom/room/plotter hardware (`F02`). |
| Cutaway & room-by-room polish | 2.0 | 1.9 | Clean F1/F2 cutaways; `-0.1` for occluded black `int_17` / mislabeled `int_19` builder cameras and saturated salmon-pink office carpet (`F07`). |

---

## 4. Concrete Actionable Findings (`review_r03`)

- **F01 [Major · Interior · Floating Geometry] — F1 & F2 Corridor Hydration Stations Split into 3 Floating Pieces:**
  - *Locations:* F1 West Corridor (`u=7.795..8.100, v=9.710..10.190, z=0.890..1.420`) and F2 West Corridor (`u=7.795..8.100, v=21.360..21.840, z=4.740..5.270`).
  - *Defect:* Independent closeup renders (`i04_f1_hydration_closeup.png`, `i09_f2_corridor_art_hydration.png`) and component bounds show a 3.0 cm open air gap between the lower stainless cabinet (`z=0.89..1.19`) and the basin tray (`z=1.22..1.24`, floating 7.1 cm off the wall at `u=7.779`), an 8.0 cm air gap to the upper bottle-filler head (`z=1.32..1.42`, floating 4.1 cm off the wall with no vertical alcove/backplate), and a 2.0 cm gap to the floating sensor bar (`u=8.02..8.04`).
  - *Required Fix:* Join the lower cabinet, basin deck, recessed bottle-filler vertical backplate/sidewalls, upper dispenser housing, and sensor bar into one solid wall-mounted unit flush against `u=7.779`.

- **F02 [Moderate · Interior · Floating Hardware] — Restroom Grab Bars, Towel Dispenser, Stall Door, Room 102 Soundbar & F2 Plotter Basket Float Detached:**
  - *Locations:* Verified by `deep_audit.py`:
    - Women's & Men's ADA grab bars (`u=3.10..3.86, v=2.182..2.218 & 0.682..0.718`; `u=6.68..7.56, v=0.662..0.698`) float 4.3–7.7 cm off walls with no standoff flanges.
    - Men's paper towel dispenser (`u=4.148..4.262, v=3.95..4.30, z=1.32..1.74`) floats 4.7 cm off the wall.
    - Women's stall #1 open door (`u=2.299..3.181, v=0.77..1.39, z=0.48..2.18`) floats 4.3 cm from its pilaster with no hinges.
    - Room 102 soundbar (`u=13.9..15.3, v=6.52..6.60, z=1.14..1.21`, visible in `i06_room102_soundbar_chairs.png`) floats 4.1 cm off the north wall.
    - F2 Plan Archive plotter catch-basket sling (`u=6.751..7.129, v=6.68..7.72, z=4.608..4.732`) floats 11.0 cm away from the plotter frame.
  - *Required Fix:* Add mounting flanges/standoffs to grab bars, flush-mount towel dispenser and soundbar, add hinges connecting Women's stall #1 door to the pilaster, and attach the plotter catch-basket sling to its side arms.

- **F03 [Moderate · Interior · Partition Gap] — F1 Reception North Wall Vertical T-Junction Gap:**
  - *Location:* `u=[12.799, 12.941], v=[13.201, 13.341], z=[0.200, 3.300]` (`i01_vestibule_display_f01.png`, `int_16`, `int_20`).
  - *Defect:* Both east-west drywall segments stop on either side of the stairwell partition (`v=13.341`), leaving a 14.2 cm × 14 cm floor-to-ceiling vertical notch and broken baseboard right next to the lobby display wall.
  - *Required Fix:* Close the T-junction cleanly with continuous drywall and baseboard across `u=[12.799, 12.941]`.

- **F04 [Moderate · Interior · Fixtures] — Men's Urinals & Breakroom Cafe Seating:**
  - *Location:* Men's Restroom (`i05_mens_urinals_closeup.png`) & Breakroom 104 (`i07_breakroom_f06.png`).
  - *Defect:* Men's urinals read as open cylindrical buckets + cones on flat vertical boards/discs with the chrome flush pipe running straight down the front face into the open rim, and the privacy divider has no wall mounting brackets. Breakroom round cafe tables use rolling 5-star office task chairs.
  - *Required Fix:* Model sculpted wall-hung vitreous china urinals with hooded top-spud flushometer inlets (pipe entering top spud), add wall brackets to the privacy screen, and use 4-leg cafe chairs in Breakroom 104.

- **F05 [Moderate · Exterior · Cladding/Louvers] — Bright Silver Louver Backing & Wall-Pack Rib Stubs:**
  - *Locations:* West F2 louver (`u=0.065..0.154, v=4.40..5.10, z=5.10..6.30`), South F2 louver (`u=7.05..7.56, v=0.065..0.161, z=5.20..6.20`), West & South door wall-packs (`x11_west_service_close.png`, `ext_closeup_south_door.png`).
  - *Defect:* Both louver backing panels use bright silver `Ext_Metal_Rib` showing between the bronze blades instead of a dark plenum box, and vertical cladding ribs leave ~5 cm orphaned stubs below both door wall-pack fixtures.
  - *Required Fix:* Assign a dark matte plenum material behind both louvers (suppressing ribs inside louver bounds) and terminate the vertical rib cleanly at the top of each wall-pack housing.

- **F06 [Minor · Exterior · Conduit] — South Electric Meter Conduit Dead-Ends on F2 Siding:**
  - *Location:* South facade (`u=9.8..10.9, v=0.08..0.15`, `ext_elev_south.png`, `ext_closeup_south_meter.png`).
  - *Defect:* Conduit rises across the dark-bronze F2 belt band and dead-ends into blank F2 siding with no LB body or weatherhead.
  - *Required Fix:* Terminate the conduit cleanly into an LB wall-penetration fitting on F1 below the F2 belt band.

- **F07 [Minor · Interior · Presentation/Palette] — Occluded Builder Cameras & Office Carpet Hue:**
  - *Location:* `int_17_stair_midlanding.png` (solid black), `int_19_f1_east_offices.png` (shows stairwell), NE executive offices (`100.07` & F2 Director).
  - *Required Fix:* Fix r04 render camera positions/labels and shift the bright salmon-pink executive office carpet to a grounded institutional wool tone (charcoal, slate, or muted warm grey/burgundy).

---

## 5. Uncertainties & External Reference Policy Note
- Independent web verification confirms `sources/README.md`: no openly licensed or publicly downloadable ground-level photos of UPOF (419 S. Grant St.) exist (Purdue/Wikimedia/Flickr have none, and Google Street View cannot be harvested). Once `F01`–`F07` are resolved in `revision_r04`, the coordinator/user should confirm whether the lawful Esri z19 + Purdue GIS `FID 296` + OSM Way `301832277` + OEP BEP evidence bundle suffices for full `10.0/10.0` exterior acceptance on this utility facility.

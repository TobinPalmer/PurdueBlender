# Northwest Chiller Plant (`NWCP`, Rank 207) — Second-Pass Ground-Truth Research Dossier

## 1. Identity, Manifest Contract & Authoritative Footprint
- **Official Building Name:** Northwest Chiller Plant (Purdue Code: `NWCP`, Facility ID: `4000-WINF-1396`)
- **Street Address:** **1254 3rd Street, West Lafayette, IN 47907** (NW corner of 3rd Street & McCormick Road, West Lafayette campus)
- **Built / Expanded:** Built 2001–2003 (Ellis Corporation, ~$8.55M); major chilled-water capacity expansion 2012 & pump/system improvements 2022–2024 (~26,250 GSF, ~14,000 tons / 49.6 MW nominal cooling capacity supporting campus chilled-water distribution alongside Wade Utility Plant).
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `northwest_chiller_plant`
  - `kind`: `detailed` (**LOCAL coordinates**, placed in `purdue_campus_master.blend` at `placement_origin_xy_m = [-994.953, 200.167]`)
  - `file`: `buildings/northwest_chiller_plant.blend`
  - `scene`: `Scene` (exact manifest scene name preserved!)
  - `collection`: `Asset_northwest_chiller_plant`
  - `root_empty`: `AssetRoot_northwest_chiller_plant` at `(0.0, 0.0, 0.0)`
  - Adjacent separate campus asset: East 3-cell cooling tower (`massing_house_1196645144_a743419`) begins at `local X >= +28.44 m` -> NWCP geometry stays strictly within `local X <= +25.0 m` with zero overlap!

### Exact 6-Vertex Purdue GIS FID 74 L-Shaped Local Footprint
Verified to `0.0001 m` affine precision against `gis_feature_74.json` (EPSG:4326) and existing `northwest_chiller_plant_official_GIS_shell`:
| Vertex | Local X (m) | Local Y (m) | Corner |
|---|---:|---:|---|
| `V0` | `+20.4937` | `-18.5665` | SE Corner (3rd St) |
| `V1` | `-17.0048` | `-18.4994` | SW Corner (3rd St & McCormick Rd) |
| `V2` | `-16.9335` | `+21.4540` | NW Corner (McCormick Rd) |
| `V3` | `+10.7130` | `+21.4046` | North Wing NE Corner |
| `V4` | `+10.6823` | `+4.2351` | Inner NE Notch Corner |
| `V5` | `+20.4309` | `+4.2177` | South High Bay NE Corner |

- **South High Bay (Chiller Hall):** `37.50 m (E-W) × 22.78 m (N-S)` (`X = -17.00..+20.49`, `Y = -18.56..+4.23`)
- **North Lower Curved Wing (Control, Switchgear, Pumps & Workshop):** `27.65 m (E-W) × 17.17 m (N-S)` (`X = -16.93..+10.71`, `Y = +4.23..+21.45`)
- **NE Equipment Notch Pad:** `9.75 m × 17.17 m` (`X = +10.70..+20.45`, `Y = +4.23..+21.40`)

---

## 2. Ground-Truth Architectural Discovery (Correcting the Legacy Placeholder)
The legacy placeholder `.blend` erroneously modeled NWCP as a flat-roofed gray precast box with 5 invented rooftop cooling cells. Direct inspection of **Esri World Imagery z20 (`esri_z20_clean.png`, `esri_z20_gis_overlay.png`)**, **2018 Indiana 5-ft 3DEP LiDAR NDHM (`ndhm_heights_nwcp_2018.json`, `ndhm_nwcp_heatmap.png`)**, and **10 multi-angle Google Street View captures (`sv_01..10`)** proves the true architecture:

1. **Dual Sweeping Convex Barrel-Vault Standing-Seam Metal Roofs (`sv_05`, `sv_06`, `sv_09`, `sv_10`):**
   - **South High Bay Roof:** Graceful convex curved standing-seam bronze-taupe metal roof rising from **`Z = 7.45 m`** at the South 3rd Street eave (`Y = -18.5 m`) to a peak of **`Z = 10.95 m`** near `Y = +1.0 m` and landing at **`Z = 10.80 m`** at the North ridge (`Y = +4.2 m`), framed by a crisp dark bronze curved edge fascia (`0.38 m` deep) with longitudinal standing-seam ribs.
   - **Signature Full-Width North Clerestory Window (`sv_06`, `sv_09`, `sv_10`):** Running the entire `36 m` width of the South High Bay North step (`Y = +4.2 m`, `Z = 7.30..10.15 m`): **24 vertical bays × 2 horizontal rows** of silver-gray aluminum mullions with reflective architectural glass flooding the Chiller Hall with natural North skylight.
   - **North Lower Curved Wing Roof:** Matching convex standing-seam bronze-taupe curved roof tucked directly under the clerestory sill (`Z = 6.95 m` at `Y = +4.2 m`), arcing smoothly down to **`Z = 4.65 m`** at the North eave (`Y = +21.4 m`), projecting over the recessed NW Staff Entrance with exposed white tubular diagonal roof-truss bracing visible beneath the curved gable eave (`sv_06`, `sv_09`), plus twin white gooseneck roof vent pipes and a stainless exhaust stack.
2. **Purdue Red Brick + Indiana Limestone Banding + Vertical Soldier-Course Frieze (`sv_01..06`):**
   - Variegated Purdue reddish-brown running-bond brick on all 4 facades over a `1.05 m` brick plinth capped by a crisp continuous projecting **Indiana limestone belt course (`Z = 1.05..1.20 m`)**.
   - Continuous upper vertical brick **soldier-course frieze (`~0.80 m` tall)** beneath the South eave and wrapping the upper East/West facades (`sv_01`, `sv_04`).
3. **Exact Verified Fenestration & Doors (`sv_01..10`):**
   - **South (3rd St):** Two massive **`6-wide × 5-tall` multi-pane silver-mullioned industrial curtain walls** (`Z = 1.20..5.80 m`) with limestone lintels flanking a recessed **warm-brown sectional overhead truck/chiller delivery door** (`~4.6 m × 4.6 m`) with twin cream steel bollards, wide concrete driveway to 3rd St, and exterior bronze wall-pack light (`sv_01`, `sv_04`, `sv_05`).
   - **West (McCormick Rd):** Three tall **`4-wide × 5-tall` industrial windows** along the South High Bay (`sv_02`, `sv_03`, `sv_04`) + one **`4-wide × 3-tall` square Control Room window** and the recessed **NW Staff Entrance** (`tan steel commercial door w/ vision lite`) under the cantilevered curved roof overhang (`sv_06`, `sv_09`), plus red fire hydrant & gray utility standpipe on the West lawn (`sv_02`).
   - **East & NE Notch:** Clean curved-parapet brick South-East wall with high bronze exhaust louver (`sv_05`), concrete service apron, chain-link boundary fence along the East edge, and the NE outdoor equipment pad hosting auxiliary heat-exchanger/condenser skids & insulated manifold risers entering the North Wing (`esri_z20`, `ndhm_heights`).
   - **Landscaping (`sv_01..05`, `sv_09`, `esri_z20`):** 3 mature deciduous campus trees along the South 3rd Street lawn + 4 mature deciduous trees lining the West McCormick Road lawn, plus clean concrete walks & NW planter curb.

---

## 3. Verified 2018 Indiana 5-ft 3DEP LiDAR NDHM Heights (`in2018_29951885_12_ndhm.tif`)
| Zone | Local Region | Measured Min (m) | Median (m) | P90 (m) | Max (m) | Architectural Interpretation |
|---|---|---:|---:|---:|---:|---|
| South High Bay — South Eave | `Y = -17..-12` | `7.55` | `8.29` | `8.92` | `8.99` | Curved barrel-vault roof rising North from `7.45 m` eave |
| South High Bay — Mid | `Y = -10..-2` | `9.20` | `9.95` | `10.46` | `10.54` | Mid-span rise of South curved barrel-vault roof |
| South High Bay — North Crest | `Y = -1..+3` | `10.51` | `10.71` | `10.81` | `10.84` | Crest of South barrel-vault roof (`10.85–10.95 m`) |
| North Wing — South Join | `Y = +6..+12` | `6.27` | `6.62` | `6.83` | `7.85` | Curved lower roof tucked below North clerestory (`~6.95 m`) |
| North Wing — North Eave | `Y = +14..+20` | `4.86` | `5.64` | `6.16` | `7.53` | Curved lower roof descending to `4.65 m` North eave |
| NE Notch Outdoor Pad | `X = 12..19, Y = 6..19` | `0.00` | `0.02` | `3.67` | `4.44` | Open concrete equipment yard + `3.7–4.4 m` outdoor chiller/pipe skids |

---

## 4. Authentic Walkable Interior Architecture Plan (10/10 Second-Pass Scope)
Every square meter of the L-shaped interior will be built as a fully walkable, brightly daylit & troffer-lit industrial Purdue utility plant matching real university district chiller plants (and zero raw exterior brick indoors except clean industrial painted CMU / concrete masonry / drywall liners):
1. **Main High-Bay Chiller Hall (South Bay, `36.5 m × 22.0 m`, clear height `7.1–10.4 m` under curved exposed white steel bowstring roof trusses & 24-bay North Clerestory):**
   - **4 Giant 3,500-Ton Centrifugal Water Chillers (Chillers #1–#4)** on raised housekeeping concrete pads: sculpted horizontal steel evaporator & condenser pressure vessels (`16-seg` cylindrical shells w/ bolted end heads & sight glasses), multi-stage centrifugal compressor volutes, electric drive motors, local color touchscreen PLC control panels (`tex_nwcp_chiller_hmi.png`), and insulated ANSI color-coded piping (**Safety Blue** Chilled Water Supply `42°F`, **Light Cyan** Chilled Water Return `54°F`, **Emerald Green** Condenser Water Supply/Return `85°F/95°F`, **Safety Yellow** handrails/crane!).
   - **15-Ton Overhead Double-Girder Yellow Bridge Crane** spanning the entire Chiller Hall on elevated steel crane runway rails with hoist trolley, cable drum & lifting hook!
   - **Elevated Galvanized Steel Maintenance Catwalk & Pipe Bridge** along the North Chiller Hall wall (`Z = 3.80 m`) with safety-yellow tubular handrails, toe-boards, and sloped steel grating access staircase!
   - **Overhead Chilled-Water & Condenser-Water Header Gallery** with flanged butterfly/gate valves, pressure gauges, expansion loops, and vertical drops cleanly into every chiller and the Primary/Secondary Pump Bay!
   - **South Roll-Up Truck Bay Staging Zone:** Safety-yellow floor striping inside the South overhead door, hydraulic pallet jack, spare chiller impeller crate & chain hoist rack.
2. **Primary & Secondary Chilled-Water Pump Bay (East-Center North Wing, `X = +0.5..+10.2`, `Y = +4.4..+14.5`):**
   - **6 Heavy-Duty Horizontal Split-Case Centrifugal Pumps** on concrete inertia bases with electric motors, blue/green suction & discharge risers, triple-duty valves, basket strainers, chemical water-treatment dosing tanks & eye-wash/safety shower station!
3. **SCADA Plant Control Room (NW Corner, `X = -16.4..-7.2`, `Y = +10.2..+18.2`, looking out the real NW `4×3` West window & through an interior observation window directly onto the Chiller Hall!):**
   - Raised dark-gray antistatic floor tiles, suspended acoustic ceiling w/ LED troffers, curved dual-tier operator SCADA console with **6 live telemetry monitors** (`tex_nwcp_scada_wall.png` & `tex_nwcp_scada_desk.png` showing real-time 14,000-ton load, CHWS `42.0°F`, chiller status & Purdue campus loop), giant wall-mounted SCADA Plant Overview display, ergonomic office chairs, engineering binder shelves, whiteboard (`tex_nwcp_ops_board.png`), and coffee station!
4. **NW Staff Entry Vestibule & Corridor (`X = -16.4..-7.2`, `Y = +18.2..+20.8`):**
   - Directly inside the real recessed NW exterior staff door (`sv_06`, `sv_09`), featuring Purdue Utilities `NORTHWEST CHILLER PLANT — 1254 3RD STREET` lobby plaque (`tex_nwcp_plaque.png`), hard-hat & PPE safety-vest wall rack, lockout/tagout (LOTO) shadow board (`tex_nwcp_loto.png`), and glass-framed door into the Control Room & Chiller Hall!
5. **Medium-Voltage Electrical Switchgear & VFD Room (North-Center Wing, `X = -7.2..+0.5`, `Y = +10.2..+20.8`):**
   - 12.47 kV medium-voltage switchgear lineup cabinets with crisp warning placards (`tex_nwcp_hv_warning.png`), 4 giant Variable Frequency Drive (VFD) cabinets with digital readouts & louvered vents, overhead galvanized cable trays, dielectric safety rubber floor mat, and dry-type step-down transformer!
6. **Maintenance Workshop & Parts Crib (NE North Wing, `X = +0.5..+10.2`, `Y = +14.5..+20.8`):**
   - Heavy butcher-block steel workbenches with bench vise, red rolling tool chests, drill press, spare valve & gasket storage racks, and safety yellow fire-rated flammable cabinet!
7. **Staff ADA Restroom & Locker Room (West-Mid North Wing, `X = -16.4..-7.2`, `Y = +4.4..+10.2`):**
   - Full 4-wall white ceramic subway-tile wainscot with dark-slate bullnose cap, ceramic grid floor, 2-sink oak/granite vanity with chrome gooseneck faucets, soap dispensers & pure metallic mirror, stainless paper-towel dispenser & waste bin, closed walnut privacy door, wide-open ADA toilet stall exposing sculpted porcelain toilet + rear tank + chrome ADA grab bars, plus row of blue steel staff lockers & bench!

---

## 5. Primary Source Index (`audit/northwest_chiller_plant/second_pass/sources/source_index.json`)
All **18 primary sources** (Esri z19/z20 aerials + GIS overlays, authoritative Purdue GIS FID 74 JSON, 2018 Indiana 5-ft 3DEP LiDAR NDHM JSON + heatmap, 10 multi-angle Google Street View captures across 3rd St, McCormick Rd & North drive) are archived and SHA-256-indexed in `audit/northwest_chiller_plant/second_pass/sources/source_index.json`.

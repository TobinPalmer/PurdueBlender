# The Moosehead Lounge (`massing_the_moosehead_lounge_f81529e`) — Second-Pass Interior Evidence & Layout Dossier

- **Official Property Address:** 434 North Grant Street, West Lafayette, IN 47906 (`Rusk's Addition Lot 6`, Parcel `79-07-19-227-011.000-026`, `PIN 164021000187`)
- **Queue Rank / Owner / Scope:** Rank 66 · Owner: Rossen · Scope: **Exterior + Interior** (`AGENT.md` 10/10 requirement; compiled `2026-12-09`)
- **Asset / Scene / Collection:** `modular/buildings/massing_the_moosehead_lounge_f81529e.blend` · `Building_massing_the_moosehead_lounge_f81529e` · `Asset_massing_the_moosehead_lounge_f81529e` (`AssetRoot` at `(0, 0, 0)`)
- **Coordinate Frame:** Direct campus world-space coordinates (`metres`, `+X` East, `+Y` North, `+Z` Up above perimeter ground datum `Z0 = 188.342 m` NAVD88).
- **Source & Evidence Tags:** Source IDs (`S01`–`S16`) refer to `audit/massing_the_moosehead_lounge_f81529e/second_pass/reference_index.json`. Every claim is tagged **`[MEASURED]`** (3DEP LiDAR / orthophoto / GIS), **`[RECORD]`** (Assessor CAMA, 1951 Sanborn, OSM, Purdue Directory), **`[COMPARABLE]`** (adjacent Weida portfolio `<30–100 m`), **`[ESTIMATE]`** (unphotographed partition/room geometry), or **`[EXCLUDED]`** (`sp_render` below-grade rule).

---

## 1. Floor Count, Split-Level Wing Elevations & Below-Grade Constraint

### 1.1 Verified Floor Count & Split-Level Slab Schedule (`S01`, `S02`, `S07`, `S12`, `S13`, `S16`)
Tippecanoe County CAMA (`S07`, `S13`), the 1951 Sanborn Fire Insurance Map (`S12`), and 2018 3DEP QL2 LiDAR (`S02`, `S10`) establish a **two-phase, split-datum residential structure** totaling **`2,978 sq ft` (`276.7 m²`) finished above-grade floor area** plus **`1,092 sq ft` (`101.4 m²`) below-grade basement**:
1. **1925 Craftsman Main House (`FEATID 131177`, `42 × 26 ft`):** **1.5 stories above grade + full basement** (`1,092 sq ft` Level 1 + `1,092 sq ft` finished Upper 1.5F + `1,092 sq ft` Basement), containing **`Unit 1` ("The Moosehead Lounge")** and **`Unit 2`**.
2. **1980 East Rear Wing (`FEATID 131180`, `~20.0 × 39.7 ft`):** **1 story slab-on-grade** (`794 sq ft` Level 1, `0 sq ft` upper story, `0 sq ft` basement/crawl), stepped down toward the `-0.79 m` East parking lot and containing **`Unit 3`**.

| Sub-Volume & Level | Campus XY Structural Envelope (`m`) | Finished Floor `Z` (`m`) | Clear Ceiling `Z` (`m`) | Slab / Roof Plenum `Z` (`m`) | Opening Alignment & Evidence Basis |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Basement (`Level -1`) — 1925 Main House Only** | `X = 294.95..308.95`, `Y = 147.88..156.42` (`1,092 sq ft`) | **`-1.75`** *(not modelled)* | `+0.55` *(not modelled)* | `+0.55 .. +0.80` (`2×10` joists) | **`[RECORD / EXCLUDED]`** (`S07, S13`: `BsmtSqFt = 1,092`, `BsmtRecArea = 600`). Omit all geometry `< 0.000 m` (Section 1.2). |
| **North Cellar Bulkhead (`B1`) & NE Split Landing (`V10`)** | Bulkhead `X = 302.23..304.05, Y = 156.42..158.79` (`32 sq ft`); NE `X = 308.95..310.95, Y = 152.75..156.42` | **`+0.02 .. +0.05`** (capped at grade) | `+1.42 .. +1.55` (bulkhead) / `+3.80` (NE catslide) | `1.48..1.62` (`B1` shed); `3.95..4.50` (`P3` catslide) | **`[MEASURED + RECORD]`** (`S02, S07, S09`): `V03` cellar door (`L=-1`) & `V10` split-landing door (`L=-0.5`) both belong to `Unit 1`. |
| **West Covered Porch (`P00–P05`) — Outdoor Seating** | `X = 292.63..294.95`, `Y = 147.48..156.84` (`234 sq ft`) | **`+0.75`** | **`+3.05 .. +3.95`** (sloped soffit) | `+3.17 .. +4.11` (`25.30°` shed `P1`) | **`[MEASURED + RECORD]`** (`S01, S02, S07, S12`): `Way 910910471` (`operator=The Moosehead Lounge`), `5` West steps (`Y = 151.48 m`). |
| **Main House Level 1 (`1F-Main`) — `Units 1 & 2`** | `X = 294.95..308.95`, `Y = 147.88..156.42` (`1,092 sq ft` / `101.4 m²`) | **`+0.80`** (`±0.06`) | **`+3.60`** (`2.80 m` / `9'-2"` clear) | **`+3.60 .. +3.85`** (wood joist floor) | **`[CONSTRAINED]`** (`S02, S07, S13`): `0.05 m` threshold above `+0.75 m` porch; 1F doors (`0.80..2.85 m`) & windows (`1.35..2.85 m`) sit `0.75 m` below `+3.60 m` ceiling; plenum sits below `+4.11 m` porch ledger. |
| **1980 East Wing Level 1 (`1F-East`) — `Unit 3`** | `X = 308.95..321.65`, `Y = 146.08..153.05` (`794 sq ft` / `73.8 m²`) | **`+0.15`** (`±0.05`) | **`+2.50`** (`2.35 m` / `7'-8.5"` clear) | **`+2.50 .. +3.29`** (`10.76°` attic truss) | **`[MEASURED + RECORD]`** (`S01, S02, S07, S13`): slab-on-grade stepped down toward `-0.79 m` East lot (`Z ≥ 0.00 m`); 1F windows (`0.95..2.15 m`) & `V14` door (`0.15..2.20 m`) clear `+2.50 m` ceiling below `+2.60 m` eaves. |
| **Main House Upper 1.5F (`2F-Main`) — `Unit 1` Bedrooms** | `X = 296.60..307.60`, `Y = 147.88..156.42` + W Dormer (`X = 296.8..302.2, Y = 149.8..154.4`) + E Dormer (`X = 304.2..308.5, Y = 151.1..154.8`) (`1,092 sq ft`) | **`+3.85`** (`±0.08`) | **`+6.40`** collar (`2.55 m` clear across `X = 298.8..305.5`); **`+6.55`** in W/E dormers; knee-walls **`+5.25`** at `X = 296.6, 307.6` | **`+6.40 .. +8.07`** (`27.35°` rafters & top attic peak) | **`[MEASURED + TRIG PROOF]`** (`S01, S02, S16`): South 2F gable windows (`X ≈ 299.6, 304.3 m`, `0.88 m` W, `Z = 4.80..6.05 m`) have `0.95 m` sill above `+3.85 m` floor & `≥ 0.26 m` clearance below `Z = 6.31 m` rake soffit at `X = 299.16 m` (`S16`). |

### 1.2 Below grade (not modelled: sp_render ground constraint)
Per `AGENT_BRIEF.md` Section 1.5, `scripts/second_pass/sp_render.py` places `SP_Ground` at the lowest `Z` of `Asset_massing_the_moosehead_lounge_f81529e`. Any geometry below `Z = 0.000 m` lowers the ground plane and creates an artificial plinth in all exterior views. **Do NOT generate any mesh vertices below `Z = 0.000 m`** (`interior.scope_exclusions`):
- **Documented Subterranean Extent (`[RECORD: S07, S13]`):** Full `1,092 sq ft` basement (`42 × 26 ft`, slab `Z ≈ -1.75 m`, `~2.30 m` clear height) strictly under `FEATID 131177` (the 1925 Main House; `0 sq ft` under the 1980 East Wing).
- **Documented Basement Rooms (`[RECORD: S07, S13, S15]`):**
  1. **`600 sq ft` (`~55.7 m²`) Semi-Finished Basement Recreation Room (`BsmtRecArea = 600`):** Accessed exclusively by `Unit 1` ("The Moosehead Lounge") via the internal NE split-landing stair (`V10`, `level=-0.5`) and exterior North W. Lutz Ave cellar bulkhead (`V03`, `level=-1`, `FEATID 131179 = 32 sq ft`).
  2. **`492 sq ft` (`~45.7 m²`) Unfinished Utility, Mechanical & On-Site Laundry Area:** Houses the gas forced-air furnace(s) (`AirCond = 2,978 sq ft`, `AC = "Y"`), water heater(s), and shared tenant laundry (`S15` Weida portfolio standard), venting upward through the central **`0.55 × 0.55 m` brick utility chimney `C1` at `(X = 304.4, Y = 152.1 m)`**.
- **Above-Grade Representation:** Cap the building foundation and interior cellar bulkhead floor cleanly at `Z = +0.000 m`, modeling the enclosed above-grade bulkhead hood (`Z = 0.00..1.62 m`, door `V03`) and the NE split-landing vestibule (`Z = 0.05..3.95 m`, door `V10`).

---

## 2. Public Floor Plan Audit, Three-Phase History & Verified 3-Unit Program

### 2.1 Audit of Public Plan & Safety Repositories (`[RECORD — VERIFIED GAP]`)
- **Non-Purdue Private Rental:** `434 N. Grant St.` is privately owned by **`WEIDA JERRY M II & DANIELLE P`** (`notes: mayne homes`, `302 Vine St`, `S07, S13`) and is absent from `PuGeoDB.DBO.CampusBuilding`, CAMPUSDB, and Purdue's 142-building Office of Emergency Preparedness (`BEP`) evacuation-plan portal. As a residential 3-family house (`IRC / Indiana Class 2/1` residential conversion), it has no posted public fire-evacuation maps or commercial exit corridors.
- **Municipal, Archival & Rental Portal Checks (`S07, S12, S13, S14`):** Tippecanoe County `PERMIT_TOOL_OUTPUT_PUBLIC` / WFS Layer `76` hold `0` digitized interior plans; `udigs.com/listing/15955/` and `hotpads.com/.../1mn1a3a/1/pad` have `0` Wayback snapshots; and a full 54-URL audit of `weidaapartments.com/sitemap.xml` confirms `434 N. Grant St.` has no published floor plan (unlike adjacent `454 N. Grant` and `329/330 W. Lutz`, indexed as `S14`).

### 2.2 Historical Evolution & Exact Unit-by-Unit Program (`S07`, `S12`, `S13`)
1. **Phase 1 (`1925–c.1945`) — Faculty Craftsman House (`ua180` `S13`):** Built in `1925` as a `1.5`-story Craftsman bungalow (`42 × 26 ft`); Purdue Directories (`ua180/6007, 6010, 6013, 1077`) document it from the early 1930s into the 1950s as the residence of Purdue Agronomy Prof. **Jesse H. Lefforge** (`BSA '18`) with Purdue student boarders.
2. **Phase 2 (`c.1946–1951`) — Two-Family Duplex Conversion (`1951 Sanborn Sheet 64` `S12`):** A 1951 Sanborn paste-over slip labels dual Grant St. numbers **`434`** (South front entrance = today's `Unit 2`, `OSM V20`) and **`436`** (North front entrance = today's `Unit 1`, `OSM V21`) plus **`341 Haggard`** (`W. Lutz Ave`), matching CAMA `eff_year_built = 1946` and `Bldgs = "Duplex R 01"`. Crucially, Sanborn colors the entire `1 1/2 D` house **yellow (wood frame) with zero solid black internal masonry firewall**, proving all internal unit/room walls are `~0.12–0.15 m` wood-stud partitions.
3. **Phase 3 (`1980`) — 1-Story East Rear Wing & 3-Unit Configuration (`OID 3273` `S13`):** The 1951 detached rear frame garage (`1 A`) was replaced in `1980` (`YrRemodeled = 1980`) by the attached `794 sq ft` 1-story East Wing (`Unit 3`, `OSM V14`). Tippecanoe County Assessor `2020sept9GRMCamaTieSFEffAge` (`ObjectId 3273`, `S13`) locks the **exact unit mix**:
   - **`1 × 4-Bedroom Apartment`** (`of_4_Bed_Rm__apt = 1`) + **`2 × 2-Bedroom Apartments`** (`of_2_Bed_Rm_Apt = 2`) = **`3 Units, 8 Total Bedrooms, 4 Full 3-Fixture Baths, 0 Half Baths`**.
   - **Plumbing & Flue Lock (`S13`):** `TotalFixtures = 18` = `12` bath fixtures (`4 × 3`) + `3` kitchen sinks (`1/unit`) + `3` water heaters (`1/unit`, matching `S14` Panel A). **`Fireplace = null` (`0` fireplaces)** proves the central brick stack **`C1` at `(304.4, 152.1 m)`** is an enclosed **mechanical/furnace utility flue**, not an open living-room hearth.

---

## 3. Per-Floor Room-Use Zoning, Circulation, Stairs & Key Spaces (`S13`, `S14`)

Because no CAD floor plan of `434 N. Grant St.` is public, internal partition coordinates below are **explicitly labelled architectural estimates (`[ESTIMATE]`)** constrained by the 5 verified OSM doors (`S07`), verified CAMA areas/unit mix (`S13`), Weida's `~20 × 40 ft` 1980 `2BR/1BA` plan (`S14`), and exterior window bays so **zero partition ever intersects a window or door**:

### 3.1 Level 1 (`1F-Main` at `Z = +0.80 m` [`1,092 sq ft`] & `1F-East` at `Z = +0.15 m` [`794 sq ft`])
1. **`Unit 1` ("The Moosehead Lounge" — Flagship `4 BR / 2 BA` Apartment, Level 1 Social/Kitchen Core `~590 sq ft`, `Y = 151.10..156.42 m`):**
   - **Demising Party Wall (`Y = 151.10 m`, `X = 294.95..308.95 m`, `0.16 m` fire-rated drywall stud wall `[ESTIMATE]`):** Separates `Unit 1` (`V21` main door at `Y = 151.50 m`) cleanly from `Unit 2` (`V20` main door at `Y = 148.73 m`) right between the two porch doors (`S12, S13`).
   - **Key Space 1 — "The Moosehead Lounge" Main Living Room (`X = 294.95..301.20 m, Y = 151.10..156.42 m`, `6.25 × 5.32 m ≈ 33.2 m²` `[ESTIMATE]`):** Entered directly through principal front door **`V21` (`Node 8458401136`, `name=The Moosehead Lounge`)** aligned with the 5-step Grant St. porch stair. Daylit on the West (`Edge E21`) by the paired Craftsman living-room porch window (`Y ≈ 154.2 m`) and on the North (`Edge E00`) by the NW 1F window (`X ≈ 297.8 m`). Furnish with student lounge seating (sectional/sofas, coffee table, wall TV/media stand, ceiling fan with `2700K` tulip lights).
   - **Internal Craftsman Stair, Utility Chimney Chase & `Full Bath #1` (`X = 301.20..304.80 m, Y = 151.10..156.42 m` `[CONSTRAINED ESTIMATE]`):**
     - Straight/dogleg wood staircase (`~0.98 m` wide, `14` risers of `0.218 m` from `Z = +0.80 m` up to `Z = +3.85 m`, wood handrail at `Z = +0.90 m` above nosings) ascending east/north beside the **enclosed `0.65 × 0.65 m` drywall-furred chase around brick utility flue `C1` (`304.4, 152.1 m`)**.
     - **`Full Bath #1` (`~1.65 × 2.35 m`):** 3-fixture bath (`1.52 m` white tub/shower, toilet, honey-oak vanity) tucked north of the stair adjacent to the sealed interior bulkhead wall (`X = 302.2..304.1 m`).
   - **`Unit 1` Eat-In Kitchen & NE Catslide Split-Landing Vestibule (`X = 304.80..308.95 m, Y = 151.10..156.42 m` + NE `X = 308.95..310.95, Y = 152.75..156.42 m` `[CONSTRAINED ESTIMATE]`):** L-shaped honey-oak cabinets, stainless double sink, white range & refrigerator, lit by the NE 1F window (`X ≈ 306.6 m`) and stepping down `4` internal risers (`0.80 -> 0.05 m`) into the sheltered NE vestibule served by secondary door **`V10` (`Node 8458401149`, `level=-0.5`)**.
2. **`Unit 2` (South Duplex `2 BR / 1 BA` Flat, `~502 sq ft` on `1F` — or Upstairs/Downstairs Alternative Noted in §6, `X = 294.95..308.95 m, Y = 147.88..151.10 m` `[ESTIMATE]`):**
   - **SW Living / Kitchenette (`X = 294.95..299.60 m`):** Entered via **`V20` (`Node 8458401139`, `Y = 148.73 m`)**, lit by the narrow West porch window (`Y ≈ 150.1 m`) and West-South 1F window (`X ≈ 297.6 m`), with compact galley kitchen along `Y = 151.10 m`.
   - **`Full Bath #2` & Hall (`X = 299.60..303.60 m`):** 3-fixture bath + stacked closet along north wall; corridor along `Y = 150.1..151.1 m`.
   - **`Unit 2` Bedrooms 1 & 2 (`X = 299.60..304.10 m` & `X = 304.10..308.95 m`):** Two compact student bedrooms daylit by the center and east South 1F windows (`X ≈ 302.0 m` and `X ≈ 306.4 m`; adjust transverse partition to `X = 304.10 m` so zero wall touches `X = 302.0` or `306.4 m` glass!).
3. **`Unit 3` (1980 East 1-Story Wing `2 BR / 1 BA` Apartment, `794 sq ft` / `73.8 m²`, `X = 308.95..321.65 m, Y = 146.08..153.05 m, Z = +0.15 m` `[COMPARABLE-ANCHORED ESTIMATE: S14]`):**
   - Directly follows Weida's `~20 × 40 ft` (`800 sq ft`) `454 N. Grant` 2BR/1BA layout (`S14` Panel A):
   - **North/West Living Room (`X = 309.10..317.20 m, Y = 149.20..153.05 m`, `~8.1 × 3.85 m`):** Entered from W. Lutz Ave walk/steps through **`V14` (`Node 8458401151`, `X = 315.30 m`)**, flanked by 2 North 1F windows (`X ≈ 313.2, 318.8 m` — keep East bedroom wall at `X = 317.20 m` cleanly between `315.3 m` door and `318.8 m` window!) + coat closet.
   - **SW Kitchen, Breakfast Bar, Mechanical (`Fur./WH`) Closet & `Full Bath #4` (`X = 309.10..317.20 m, Y = 146.08..149.20 m`):** U/L honey-oak kitchen (`X = 309.1..313.4 m`, lit by South window `X ≈ 312.2 m`) + `5' × 7.5'` 3-fixture bath & furnace/WH closet (`X = 313.4..317.2 m`, lit/vented near `X ≈ 315.8 m`, partition at `X = 313.9 m` clear of glass).
   - **East-End Bedrooms 1 & 2 (`X = 317.20..321.65 m`, split E–W along `Y = 149.60 m`):**
     - **NE Bedroom (`Y = 149.60..153.05 m`, `4.45 × 3.45 m`):** Lit by North window (`X ≈ 318.8 m`) & East gable window (`Y ≈ 151.6 m`).
     - **SE Bedroom (`Y = 146.08..149.60 m`, `4.45 × 3.52 m`):** Lit by South window (`X ≈ 319.4 m`) & East gable window (`Y ≈ 147.8 m`).

### 3.2 Level 2 (`Upper 1.5F` at `Z = +3.85 m` [`1,092 sq ft`] — `Unit 1` 4-Bedroom Upper Suite `[CONSTRAINED ESTIMATE: S01, S02, S13, S16]`)
- **Central E–W Dormer Hall, Stair Landing & `Full Bath #3` (`Y = 150.80..153.60 m`, `X = 296.80..308.50 m`):**
  - **West Cross-Gable Dormer Alcove (`X = 296.80..299.60 m, Y = 150.80..153.60 m, Z_ceil = +6.55 m`):** Shared upstairs study/lounge nook daylit by the paired West Front Dormer window (`Y = 152.10 m, Z = 5.55..6.75 m`).
  - **Central Landing & Utility Flue Chase (`X = 299.60..304.80 m`):** Receives `Unit 1`'s internal stair and encloses brick stack `C1` (`304.4, 152.1 m`) inside a `0.65 × 0.65 m` drywall chase through the roof.
  - **East Rear Dormer `Full Bath #3` (`X = 304.80..308.50 m, Y = 151.10..154.40 m, Z_ceil = +6.55 m`):** Full standing-height 3-fixture upstairs bathroom under the `Z_ridge = 7.23 m` East Dormer, daylit by frosted/blinded East Dormer window (`Y = 152.85 m, Z = 5.25..6.35 m`).
- **Four Corner Gable Bedrooms (`Unit 1` BRs 1–4, `Z_floor = +3.85 m`, knee-walls `+5.25 m` at `X = 296.6 & 307.6 m`, collar ceiling `+6.40 m`):**
  - **Transverse N–S Partition at `X = 302.00 m` (`[CRITICAL GLAZING LOCK: S01, S16]`):** Splits the South pair (`Y = 147.88..150.80 m`) and North pair (`Y = 153.60..156.42 m`) right near the `X = 302.18 m` ridge, placing **100% solid bedroom centers behind the two verified South 2F windows (`X ≈ 299.6 m` in SW BR 3; `X ≈ 304.3 m` in SE BR 4)** and their mirrored North 2F gable windows (`NW BR 1` & `NE BR 2`). Furnish each with twin/full bed, student desk, chair, and reach-in closet.

---

## 4. Interior Materials, Colours, Trim, Rails & Lighting (`S07`, `S12`, `S14`, `S15`)

Photographic sRGB values below are **uncalibrated reference estimates** anchored to documented Weida Apartments interiors on the same W. Lutz / N. Grant block (`S14, S15`, `<30–100 m` away, explicitly labeled `[COMPARABLE]`) and 1925 Craftsman residential typology:

| Interior Element | Locations | Material & Profile Guidance | Est. sRGB Hex | Blender Linear RGB | Roughness | Basis & Source |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Interior Walls & Partitions** | All living rooms, halls, bedrooms & knee-walls | Painted **warm cream / Navajo off-white gypsum drywall** (or painted plaster in 1925 shell), `0.12–0.15 m` thick | `#ECE3CF` | `(0.84, 0.77, 0.62)` | `0.84` | `[COMPARABLE: S15]` (`318 W Lutz`, `111 Wiggins`) |
| **Ceilings (`1F`, `2F` Collar & `1S` Wing)** | `+3.60 m` (`1F`), `+6.40 m` (`2F` collar/cheeks), `+2.50 m` (`Unit 3`) | Knockdown/stippled **soft off-white painted drywall** *(zero commercial `2×2` T-bar grids)* | `#EFECE3` | `(0.87, 0.84, 0.77)` | `0.86` | `[COMPARABLE: S15]` |
| **Carpet Flooring (Living, Halls, BRs)** | `Units 1–3` living rooms, bedrooms & `2F` hall | **Medium warm taupe-brown plush cut/loop residential carpet** (`Unit 1` `1F` living room may optionally use honey-oak strip wood `#9E6B3B`, `R=0.45`) | `#9A8B7E` | `(0.32, 0.26, 0.21)` | `0.92` | `[COMPARABLE: S14, S15]` |
| **Kitchen & Bath Tile Flooring** | All `3` kitchens, `4` full baths & `NE` mudroom | **`12 × 12 in` (`0.305 m`) warm beige/sand ceramic tile or square-grid sheet vinyl** with brass carpet transition strips | `#D6C2A7` | `(0.67, 0.54, 0.39)` | `0.46` | `[COMPARABLE: S14, S15]` |
| **Interior Doors, Trim, Stairs & Cabinets** | Flush interior doors (`0.81×2.03 m`), `3.25"` baseboards, window casings, `Unit 1` stair handrail (`+0.90 m`), kitchen cabinets | **Stained honey / golden oak wood** with **polished brass** doorknobs (`M=0.85, R=0.25`) + beige laminate counters (`#DFD3BE`) + white range/fridge & stainless sink | `#935E33` | `(0.29, 0.11, 0.033)` | `0.50` | `[COMPARABLE: S15]` |
| **Bath Fixtures (`4 × 3-Fixture`)** | `Baths 1–4` (`CAMA Bath3Fixture = 4`) | White 1-piece fiberglass `1.52 × 0.76 m` tub/shower surround + white porcelain toilet + honey-oak vanity w/ white cultured-marble top | `#F0EFEA` | `(0.87, 0.86, 0.82)` | `0.26` | `[RECORD: S13; COMPARABLE: S15]` |
| **Window Mini-Blinds** | All residential exterior windows (`Units 1–3`) | **Crisp off-white `1 in` (`25 mm`) horizontal vinyl mini-blinds** mounted `0.07–0.09 m` behind outer glass | `#EAEAE4` | `(0.82, 0.82, 0.78)` | `0.68` | `[COMPARABLE: S15]` (`444 N Grant`, `318 W Lutz`) |
| **Interior Lighting (`2700K–3000K`)** | Living rooms & bedrooms (`ceiling fans`); halls/baths (`domes`); kitchens (`4 ft` strips) | • **Brass + 4/5-blade oak ceiling fan w/ 3-tulip frosted glass lights** (`2700K` `#FFE8C2`)<br>• **`1.22 m` (`4 ft`) white surface wrap strip** in kitchens (`3000K` `#FFF2DA`)<br>• Keep Cycle emission subdued (`≤ 1.2–2.0`) so exterior renders never blow out! | `#FFE8C2` | Subdued warm emission | Fan brass `M=0.85, R=0.28` | `[COMPARABLE: S15]` |

---

## 5. What Is Visible Through Exterior Glazing (`S01`, `S15`, `S16`)

To earn full marks on both the exterior `Windows and openings` / `Consistency` criteria and the interior `Through glazing` criterion (`AGENT_BRIEF.md` §1.5):
1. **Verified South 2F Main Gable Windows (`Edge E18`, `X ≈ 299.6 m` & `304.3 m`, `Z = 4.80..6.05 m`, `S01, S16`):**
   - In `S01`, both openings read **dark reflective charcoal-slate** (`sRGB ~#28313A`) inside crisp white casings. Back semi-transmissive architectural glass (`IOR = 1.52, Roughness = 0.06, Transmission ≈ 0.32–0.38`) with **white `1"` horizontal vinyl mini-blinds lowered differently in the two rooms** (e.g., `~55%` closed in `SW BR 3`, `~80%` closed in `SE BR 4`, inset `0.08 m` behind glass) in front of enclosed warm-cream bedroom walls, `+3.85 m` taupe carpet floor, and `+6.40 m` ceiling. **Zero slab, knee-wall, rake, or `X = 302.0 m` partition may touch either opening (`S16`).**
2. **West Principal Porch Facade (`Edges E19–E21`, `X = 294.63 m`):**
   - **Unit 1 (`V21`, `Y = 151.50 m`) & Unit 2 (`V20`, `Y = 148.73 m`) Entry Doors:** Craftsman half-lite / upper-lite residential wood/fiberglass doors revealing faint warm `2700K` entry light, cream walls, and no dark void behind the glass.
   - **Living Room Porch Windows (`Y ≈ 154.2 m` paired & `Y ≈ 150.1 m` single, `Z = 1.35..2.85 m`):** Shaded under the `2.0 m` deep `P1` porch roof; place partial white mini-blinds (`40%–65%` lowered) revealing faint hints of `Unit 1` ("The Moosehead Lounge") sofa/ceiling fan and `Unit 2` living space. The `+3.60..+3.85 m` `2F` floor assembly stays `0.75 m` above `2.85 m` window heads.
3. **West Front Cross-Gable Dormer (`X ≈ 296.8 m, Y = 152.10 m, Z = 5.55..6.75 m`) & East Rear Dormer (`X ≈ 308.5 m, Y = 152.85 m, Z = 5.25..6.35 m`):**
   - West Dormer paired window looks into the `+3.85..+6.55 m` upstairs study nook (`~50%` lowered white blinds); East Dormer window looks into `Full Bath #3` (`85%–95%` closed privacy blinds / frosted lower sash).
4. **North (`W. Lutz Ave`), South `1F` & `1980` East Wing (`Unit 3`) Windows (`Z = 1.35..2.80 m` Main; `Z = 0.95..2.15 m` East Wing):**
   - Every opening looks into a closed, properly floored and ceilinged room (`+0.80..+3.60 m` in Main House; `+0.15..+2.50 m` in East Wing) with varied `35%–90%` white `1"` horizontal mini-blinds (`S15`) and subtle warm `2700K` interior bounce in ~30–40% of rooms. Zero light leaks, zero black backing planes glued flush to glass, and zero furniture clipping through exterior walls.

---

## 6. Baseline Asset Interior Audit & Explicit Gap / Assumption Register

- **Baseline First-Pass Asset Audit (`SHA 3b9def9226cf...`):** `interior_status = none`. Consists of **1 hollow single-mesh shell** (`101` verts, `71` faces) with **zero floor slabs, zero ceilings, zero stairs, zero partitions, zero windows**, and gaping open triangular voids between walls and roof planes (`discrepancy_checklist.md` Rank 1). Full second-pass interior construction is required.

| Interior Feature / Parameter | Status / Tier | Supporting Sources | Remaining Uncertainty & Honest Modeling Convention |
| :--- | :---: | :--- | :--- |
| **Floor Count, Wing Areas, Unit Mix (`1×4BR + 2×2BR = 8 BR / 4 BA`), `18` Fixtures, Central A/C & `0` Fireplaces** | **`[RECORD — VERIFIED]`** | `S07`, `S12`, `S13` (`OID 3273`, `CAMA_parcel_2024`, `GRM25_1to4`) | Exact room-by-room square footages are unrecorded; total areas (`1,092 + 1,092 + 794 = 2,978 sq ft` + `1,092 sq ft` bsmt) and unit/fixture counts are exact. |
| **Floor Slab, Ceiling & Knee-Wall Elevations (`+0.80`, `+3.85`, `+0.15 m`; Ceilings `+3.60`, `+6.40`, `+2.50 m`)** | **`[MEASURED + CONSTRAINED]`** (`±0.08 m`) | `S01`, `S02`, `S10`, `S13`, `S16` | Exact joist thickness (`0.25 m` used) unmeasured from inside, but tightly bounded by porch deck (`+0.75 m`), ledger (`+4.11 m`), eaves (`+2.60` & `+4.38 m`), and South 2F windows (`+4.80..+6.05 m`). |
| **Internal Partition Coordinates & Duplex Split (`Unit 1` vs `Unit 2` inside `1925` Main House)** | **`[LABELLED ESTIMATE]`** | `S07` (`5` OSM doors), `S12` (`1951 Sanborn 434/436` wood-frame duplex), `S13` | No public interior floor plan exists. Section 3 models `Unit 1` (`4BR/2BA`) as North `1F` + Full `Upper 1.5F` and `Unit 2` (`2BR/1BA`) as South `1F` *(an equally plausible historic variant places `Unit 2` on `Upper 1.5F` via an enclosed SW stair at `V20` and `Unit 1` across `1F` + `Basement Rec`)*. Both variants preserve identical exterior glazing clearances. |
| **`Unit 3` (`1980` East Wing `794 sq ft` `2BR/1BA`) Room Layout** | **`[COMPARABLE-ANCHORED ESTIMATE]`** | `S07` (`FEATID 131180`, `V14`), `S14` (`454 N. Grant` `~20×40 ft` Weida 2BR plan) | Anchored to Weida's published `1978–80` `~20×40 ft` 2BR/1BA plan across W. Lutz Ave (`S14`); exact left/right flip inside `434` unverified. |
| **Interior Finish Palette, Cabinetry, Lighting & White `1"` Mini-Blinds** | **`[COMPARABLE-ANCHORED ESTIMATE]`** | `S14`, `S15` (`318 W. Lutz #2/#9`, `444 N. Grant #1`, `111 Wiggins #2`) | Zero interior photos taken inside `434 N. Grant St.` are public; finishes follow Weida's documented New Chauncey standard (`S15`) and must never be cited as on-site photos of `434`. |
| **Below-Grade Basement (`1,092 sq ft`, `600 sq ft` Rec Room, `Z ≈ -1.75 m`)** | **`[EXCLUDED < 0.00 m]`** | `S02`, `S07`, `S13`, `AGENT_BRIEF.md` §1.5 | Omitted below `Z = 0.000 m` per `sp_render.py` ground-datum rule (`interior.scope_exclusions`). |

# Delta Gamma Sorority — Beta Iota Chapter (`massing_house_301840872_582df9d`) — Second-Pass Interior Layout & Evidence Dossier

- **Queue / README Rank:** 76 (`Rossen`, target: **10/10 exterior + 10/10 interior** per `AGENT.md`)
- **Official Identity:** Beta Iota Chapter of Delta Gamma Sorority (`SODG`), Purdue Building `#6925`, ArcGIS `BuildingShapesZip4` Layer 0 **FID 783**, **303 Waldron Street**, West Lafayette, IN 47906
- **Compiled:** `2026-12-09` · **Exterior companion:** [`README.md`](README.md) · **Source index:** [`reference_index.json`](../../../../audit/massing_house_301840872_582df9d/second_pass/reference_index.json) (`S01`–`S24`)
- **Calibrated plans & vertical clearance section:** [`s24_calibrated_interior_zoning_and_section.jpg`](../../../../audit/massing_house_301840872_582df9d/second_pass/sources/s24_calibrated_interior_zoning_and_section.jpg) (`S24`)

Every claim carries an explicit provenance tag:
- **`[M]`** — Measured from 2018 USGS 3DEP QL2 LiDAR (`S03`), `3-inch` (`7.6 cm/px`) 2013/2023 IGIO leaf-off orthophotos (`S01, S10`), Purdue GIS `FID 783` (`S15`), or calibrated multi-view exterior/glazing photography (`S04`–`S09, S23`).
- **`[E]`** — Direct documentary or photographic interior evidence inside **303 Waldron Street**: twelve 2018 resident interior/dining/kitchen/bedroom/dormitory photographs and first-person operational accounts (`S14, S17`–`S21`), archival *Purdue Debris* interior photographs (`1960` p. 460–461, `1961` p. 454, `1966` p. 307, `1990` pp. 186–187, `2000` p. 177; `S11, S12, S22`), 2025–2026 Purdue Panhellenic chapter records (`S08, S22`), Purdue Board of Trustees Dec 2025 resolution (`S13`), and Indiana State Budget Committee April 2026 minutes (`S16`).
- **`[Est]`** — Bounded architectural estimate for closed-door internal stud-wall coordinates, restroom plumbing cores, and enclosed stair runs where site-specific CAD plans are non-public; mathematically verified (`>= 0.38 m` jamb clearance on `L1` and `>= 0.56 m` on `L2`) against every exterior window and door (`S24`).

---

## 1. Orthogonal Building-Local Coordinate Frame `(u_W, v_S)` & 3-Phase Shell

All asset geometry lives in **campus world coordinates** (`kind = "massing"`, `placement_origin_xy_m = null`, metres, `+X` east, `+Y` north, `+Z` up above `Z0 = 188.714 m` NAVD88 at the East Waldron Street sidewalk), parented to `AssetRoot` at `(0, 0, 0)` inside `Asset_massing_house_301840872_582df9d` `[M: S03, S15]`. Because the 14-vertex `FID 783` wall ring is rotated `-0.854°` CW from true East/North, interior partitions are specified in exact right-handed building-aligned metres `(u_W, v_S)` anchored at outer SW corner **`V01 = (-402.442, -0.157)`** `[M: S15, S24]`:

- **`u_W` (`0.000 .. 22.435 m`):** Distance **East** from outer West rear-alley brick face (`E01–E02`, `u_W = 0.000`) to outer East Waldron St brick wing face (`E13` & `E04–E05`, `u_W = 22.435`; recessed stucco bays `E11/E07` at `u_W = 21.798`; projecting central entrance tower `E09` at `u_W = 22.349`). Unit vector `e_u = (+0.999889, -0.014910)`.
- **`v_S` (`0.000 .. 29.492 m`):** Distance **North** from outer South W. 3rd St brick face (`E00`, `v_S = 0.000`) to outer North parking-lot brick face (`E03`, `v_S = 29.492`). Unit vector `e_v = (+0.014910, +0.999889)`.
- **World conversion:** `X_world = -402.442 + 0.999889 * u_W + 0.014910 * v_S`, `Y_world = -0.157 - 0.014910 * u_W + 0.999889 * v_S`. Exterior wall + furring thickness `T_ext = 0.30 m` yields clear interior span `u_W = 0.30 .. 22.13 m` (`21.50 m` behind `E11/E07`; `22.05 m` inside `E09`) × `v_S = 0.30 .. 29.19 m`.
- **Internal Structural Phasing Seams (`S01, S03, S11, S12, S17`):**
  1. **`u_W = 6.90 m` (`X ≈ -395.5 m`):** Original Feb 1959 rear wall line (`eave step 8.06 -> 8.80 m` & cross-gable ridge axis). Inside `102 Formal Dining Hall` (`S17A, S17B`), this structural bearing line survives visibly as **two wide white square structural pilasters (`~0.55 × 0.55 m`) supporting a dropped white cross-beam soffit** between the 1959 East dining bay and the 1989–1990 West addition dining bay `[M/E]`.
  2. **`u_W = 16.50 .. 22.35 m, v_S = 10.03 .. 19.43 m`:** c. 1994–1999 Neo-Georgian stucco courtyard infill enclosing the former open East entry court (`S11, S12`) into the Grand East Foyer (`101`) on `L1`, front study/stair hall (`215–217`) on `L2`, and barrel-dormer fanlight alcove (`302`) on `L3` `[M/E]`.
  3. **Measured Masonry Chimney Cores (`S01, S03, S22B`):** **SE Chimney** at `(u_W = 17.40 m, v_S = 3.93 m)` (`X = -385.10, Y = 3.52 m`) anchors the `103` Formal Living Room brick fireplace hearth (`S22B`); **NE Chimney** at `(u_W = 17.68 m, v_S = 23.01 m)` (`X = -385.10, Y = 22.60 m`) anchors the North wing hearth/boiler flue `[M/E]`.

---

## 2. Floor Count, Vertical Levels, GSF Reconciliation & Ground Constraint

### 2.1 Four-Level Program & `~18,000 GSF` Reconciliation (`S03, S13–S22`)
1. **Official Scale & Story Records:** Indiana State Budget Committee April 2026 minutes (`S16`, Item `B-1-26-3-11`) and Purdue BOT Dec 2025 records (`S13`) document `303 Waldron St` as **nearly `18,000 GSF`, two stories plus a basement** (superseding Purdue GIS's placeholder `NUM_LEVELS = 1`, `S15`). Resident accounts (`S14, S20, S21`) and *2000 Purdue Debris* (`S12`, p. 177) confirm a **live-in capacity of `80–90` women** (`80` beds in `2018`, `2-year` live-in requirement in `2026`, `S08`) across **three occupied above-grade levels (`L1, L2, L3` habitable attic dormitory) plus the occupied `Basement` (`S19`)** `[E]`.
2. **Area Check:** `FID 783` plan area = **`657.41 m²` (`7,076 GSF`)** `[M: S15]`. Summing `L1` (`7,076 GSF`) + `L2` (`7,076 GSF`) + partial 1959 Basement & habitable `L3` central dorm (`~3,850 GSF` assessed) = **`~18,002 GSF`**, matching `S16` directly `[M/E]`.

| Level / Vertical Plane | NAVD88 (`m`) | Asset `Z` (`m`) | Clear `H` (`m`) | Basis & Zero-Window-Intersection Proof (`S03–S09, S17–S24`) |
| :--- | ---: | ---: | ---: | :--- |
| **Exterior Wall Base & `SP_Ground`** | `188.714` | **`0.00`** | — | `[M: S03]` Strict minimum `Z` across entire `Asset_<id>` (`AGENT_BRIEF.md` §1.5). |
| **Basement Hopper Window Band** (`E04, E13, E00`) | `188.96..189.56` | **`+0.25 .. +0.85`** | `0.60` | `[M: S07, S19A]` Sits cleanly below `L1` slab soffit (`+0.90 m`); back with shallow `Z >= +0.02 m` interior shadowboxes. |
| **`L1` Structural Slab (`soffit .. FFE`)** | `189.61..189.73` | **`+0.90 .. +1.02`** | — | `[M: S03, S06, S08]` **`FFE Z = +1.02 m`**, flush with East Patio deck (`+1.02 m`) at doors `E11, E09, E07`. |
| **`L1` Window Sills -> Heads (`1990 W` / `1959 E`)** | — | **`+1.95..+3.65` / `+2.12..+3.92`** | — | `[M: S05–S09]` Sills `0.93–1.10 m` AFF clear `0.76 m` dining tables (`S17C`); `E07/E09/E11` leaded transoms top out at `+3.85 m`. |
| **`L1` Finished Ceilings (`1990 W` / `1959 E` / `Foyer`)** | — | **`+4.12` / `+4.38` / `+4.50`** | `3.10–3.48` | `[E/Est: S17, S23B]` Clears `+3.65 m` W sash by `0.47 m`, `+3.92 m` E sash by `0.46 m`, and `+3.85 m` `E09` transom by `0.65 m`. |
| **`L2` Structural Slab (`soffit .. FFE`)** | `193.36..193.56` | **`+4.65 .. +4.85`** | — | `[M/Est: S05, S06, S24]` **`FFE Z = +4.85 m`** sits inside solid `+3.92..+5.45 m` spandrel on all 14 edges (**zero window cut**). |
| **`L2` Window Sills -> Heads (`1990 W` / `1959 E` / `Pav`)** | — | **`+5.45..+6.95` / `+5.82..+7.52` / `+6.20..+7.72`** | — | `[M: S05, S06, S20A]` `0.60–1.35 m` sills AFF match `0.76 m` window-lined student desks in `S20A`. |
| **`L2` Finished Ceilings (`1990 W` / `1959 E & Pav`)** | — | **`+7.50` / `+7.85`** | `2.65 / 3.00` | `[E/Est: S20, S24]` Clears `+6.95 m`, `+7.52 m`, and `+7.72 m` window heads by `0.13–0.55 m`. |
| **`L3` `"Cold Air"` Slab (`soffit .. FFE`)** | `196.56..196.76` | **`+7.85 .. +8.05`** | — | `[M/Est: S03, S06, S21]` **`FFE Z = +8.05 m`** sits `0.33 m` below `E09` barrel dormer fanlight sill (`+8.38 m`). |
| **`L3` Flat Dormitory Ceiling & EPDM Deck** | `199.16 / 199.46` | **`+10.45` (`deck +10.75`)** | `2.40` | `[M/E: S03, S21]` `2.40 m` (`7'-10.5"`) standing headroom across `9.75 × 17.50 m` central deck; `E09` barrel crown `+9.83 m`. |

### 2.2 Below grade (not modelled: sp_render ground constraint)
- **Constraint (`AGENT_BRIEF.md` §1.5):** `scripts/second_pass/sp_render.py` places `SP_Ground` at `min(z)` of `Asset_<id>`. Modelling the Basement at `Z ≈ -1.65 m` would drop `SP_Ground` by `1.65 m` and expose an artificial subterranean plinth across all 13 exterior review renders. Therefore, **all asset geometry must maintain `Z >= 0.00 m`**, and the below-grade Basement is documented here rather than modelled below `Z = 0.00 m`.
- **Documented Real Basement Layout (`Z_FFE ≈ -1.65 m` / `187.06 m` NAVD88, Clear Height `~2.45 m` to `+0.80 m`, under 1959 U-Plan `u_W ≈ 9.60 .. 22.13 m`, `~350 m²` / `3,770 GSF`) `[E: S14, S19]`:**
  1. **`B01 "The Bum"` — Main Basement TV & Social Lounge (`u_W ≈ 9.60 .. 22.13 m, v_S ≈ 0.30 .. 10.03 m`, `~118 m²`, `S19A`):** Zero-quiet-hours chapter lounge (`"down there"`, blog `2018-02-15`). Daylighted along the perimeter wall by **two high-mounted `0.90 × 0.60 m` white 2-lite hopper windows (`Z = +0.25 .. +0.85 m`)** trimmed with blue geometric fabric box valances; centered around a **round white-painted structural steel/plaster Lally column (`Ø ~0.22 m` with square capital plate)** supporting a flush ceiling beam; flat white drywall ceiling with **two white 5-blade ceiling fans** and **warm `2700 K` recessed LED cans**; warm **olive-taupe painted walls (`#7D7259`)** displaying wooden `I ♥ D G` letters, a bronze anchor, and a wooden ship's wheel; **oatmeal textured frieze broadloom carpet (`#C8B59B`)**; furnished with a large **tufted cognac-brown leather Chesterfield L-sectional**, round coffee table, **3 cream wingback/club armchairs** around a white pedestal table, a **cream button-tufted nailhead settee** along the right wall, and a 4-seat game table in the back corner `[E: S19A]`.
  2. **`B02 "The Binder Room"` — Academic Course-Binder Archive & Study Room (`u_W ≈ 9.60 .. 16.50 m, v_S ≈ 10.03 .. 17.50 m`, `~50 m²`, `S19B`):** Directly attached to `B01` via a wide white-cased open doorway (`through which B01's oatmeal carpet, olive-taupe wall, bronze anchor, and cream armchairs are directly visible in S19B`). Features **`45°` diagonal black-and-white `12" × 12"` (`0.305 m`) checkerboard VCT tile**, white `2' × 4'` suspended ACT ceiling with prismatic troffers, a white wall-mounted **ductless mini-split AC head** above the doorway, and a **`~5.0 m` white laminate study counter** (`7` black task chairs) beneath a **full-length slate chalkboard band (`"Delta Gamma ⚓"`)** and **two continuous stained-wood shelves** holding academic class binders `[E: S19B]`.
  3. **`B03` Resident Downstairs Refrigerator/Snack Storage, Laundry (`Friday 12–2 PM bedding wash`, blog `2018-02-20`) & Mechanical/Boiler Room (`u_W ≈ 9.60 .. 22.13 m, v_S ≈ 17.50 .. 29.19 m`)** `[E/Est]`.
- **Above-Grade Hopper Window Backing (`Z = +0.25 .. +0.85 m`):** Behind exterior basement windows on `E04, E13, E00`, place a `0.55 m`-deep enclosed interior light-box clamped strictly to **`Z = +0.02 .. +0.88 m`** with olive-taupe side cheeks, blue upper valance strip, and soft warm backing so no black void or `L1` slab underside is visible `[M/E]`.

---

## 3. Public Floor Plans & Emergency Map Availability

- **Purdue GIS & BEP Verification (`S15`, checked `2026-12-09`):** `FID 783` (`SODG`, `OWNER = GREEK`, `PU_Occupie = N`) points `Floorplans` to non-public internal path `G:\GIS\web_pages\html_pages\SODG.html`. Privately built off-campus Greek chapter houses are excluded from Purdue's public Building Emergency Plan (`BEP`) evacuation-map portal, and neither Purdue BOT (`S13`), Tippecanoe County public web portals, nor Delta Gamma publishes CAD floor plans `[E]`.
- **Evidence Basis (`S24`):** Room locations are locked by `12` high-resolution 2018 interior photos (`S17`–`S21`), `5` archival *Debris* interior views (`S22`), exterior entrance roles (`E09/E11/E07` formal East front vs. `E01` West commercial kitchen service entry & ADA ramp), the `u_W = 6.90 m` structural pilaster/beam seam in `S17`, and the `SE` & `NE` LiDAR chimney coordinates (`S03`). Exact closed-room partition stationing is labeled **`[Est]`**.

---

## 4. Per-Floor Room-Use Zoning, Circulation, Stairs & Key Spaces (`S17`–`S24`)

### 4.1 Level 1 — Formal Reception, Banquet Dining & Culinary Floor (`Z_FFE = +1.02 m`, `7,076 GSF`)

| Room ID & Name | `u_W` Span (`m`) | `v_S` Span (`m`) | Area (`m²`) | Ceil `Z` (`m`) | Documented Architecture, Millwork & Key Furnishings | Tag |
| :--- | :--- | :--- | ---: | ---: | :--- | :---: |
| **`101` Grand East Entrance Foyer** | `13.45 .. 22.35` | `10.03 .. 19.43` | `78.5` | `+4.50` | c. 1994–99 courtyard infill (`E09` double doors + `E11/E07` side doors); **warm multi-candle brass/crystal chandelier (`Z ≈ 3.45..4.15 m`, visible through `E09` transom in `S23B`!)**, Georgian crown moulding, white wainscot, console tables, & **Main Open/Semi-Open Georgian Staircase** (`white balusters + dark stained handrail`) rising at west foyer edge (`u_W ≈ 13.45..16.20 m`) to `L2` | `[E/Est]` |
| **`102` Formal Banquet Dining Hall** | `0.30 .. 13.45` | `0.30 .. 9.82` | `125.2` | `+4.12` | Divided at **`u_W = 6.90 m`** by **two `0.55 m` white square pilasters + dropped beam** into 2 coffered ceiling bays, **each centered with a 2-tier 12-light brushed-nickel candelabra chandelier (`Ø ~1.05 m`)** + recessed perimeter LED cans (`S17A, S17B`); **matte charcoal-slate large-format tile floor**; **reclaimed weathered horizontal driftwood/barnwood plank walls (`Z = +1.16..+3.27 m`)** capped by white rail + sea-salt gray (`#BAC2BE`) frieze & deep white crown moulding (`S17C, S22C`); **white `16-lite` (`2×4`/leaf) French double doors + `4-lite` transom** at `u_W = 13.45 m, v_S = 4.1..5.9 m` into `103` (`S17B`); wide open serving portal at `v_S = 9.82 m, u_W = 5.2..7.8 m` (`S17B`); recessed fire-extinguisher cabinet, red fire pull, white baseboard convector (`S17D`), & **3–4 long dark-espresso banquet table rows (`~0.95 × 8.5 m`) with `64–80` espresso (& head white) vertical-slat-back chairs** | `[E]` |
| **`103` Formal Living Room / Parlor** | `13.45 .. 22.13` | `0.30 .. 10.03` | `84.5` | `+4.38` | 1959 SE Georgian brick wing (`3` shuttered `E13` bays + `2` `E00-E` bays); **brick fireplace hearth & white Georgian mantel** centered on measured **SE Chimney `(17.40, 3.93)`** (`S22B`); baby-grand/upright piano (`S22A`), upholstered formal sofas/chairs in conversation groupings, end-table lamps (`warm 2700 K glow in S23D`), plush neutral carpet | `[E/Est]` |
| **`104` Commercial Kitchen & Serving Line** | `0.30 .. 8.80` | `9.82 .. 22.35` | `106.5` | `+3.95` | Directly entered from **West Rear Service Door (`v_S = 10.2..11.8 m`) & ADA Ramp (`S01, S10`)**; dark charcoal-brown quarry tile (`S18B`), **4-well stainless-steel hot-food steam table + tray slide** near `v_S = 9.82 m` dining portal, **commercial stainless 6-burner range/oven (`S18B`)**, exhaust hood, dish return, & walk-in cooler | `[E]` |
| **`105` Resident 24/7 Kitchenette** | `8.80 .. 13.45` | `9.82 .. 15.20` | `25.0` | `+4.12` | **Honey-oak raised-panel upper & base cabinets** (`with open basket cubbies`), **glossy black laminate L-counter & peninsula**, **stainless-steel rolling counter fire shutter** (`u_W = 8.80 m`) into `104` Kitchen, white microwave, sink, & **3 stainless/black Airpot coffee dispensers** (`S18A`) | `[E]` |
| **`106` Central Hall, Guest Restrooms & Rear Stair** | `8.80 .. 13.45` | `15.20 .. 22.35` | `33.2` | `+4.12` | Connects `101` Foyer, `105` Kitchenette, `108` House Director Suite, ADA/guest restrooms, & **enclosed N/W egress stair (`L1 <-> L2 <-> L3`)** | `[Est]` |
| **`107` Dry Pantry, Mail & Chapter Office** | `0.30 .. 8.80` | `22.35 .. 29.19` | `58.1` | `+4.12` | 1990 NW service wing behind kitchen (`dry goods, house mail/phone alcove, study tables`) | `[Est]` |
| **`108` House Director (`House Mom`) Suite** | `8.80 .. 17.10` | `22.35 .. 29.19` | `56.8` | `+4.38` | Private 1F sitting room, bedroom & bath (`documented live-in House Director since 1959, S22`) | `[E/Est]` |
| **`109` NE Informal Parlor / Chapter Room** | `17.10 .. 22.13` | `19.43 .. 29.19` | `49.1` | `+4.38` | 1959 NE brick wing (`3` `E04` bays + `E03` bay), anchored by **NE Chimney `(17.68, 23.01)`** | `[Est]` |

### 4.2 Level 2 — Resident `"3-Man"` to `"5-Man"` Study/Dressing Suites (`Z_FFE = +4.85 m`, `7,076 GSF`)
- **Unique Functional Split (`S14, S20`):** Because all `80` live-in residents sleep upstairs in `301 Cold Air`, the **`~20–23` perimeter suites (`Rooms 201–223`, `12–26 m²` each, housing `3–5` women per room)** serve exclusively for studying, dressing, storage, and daytime lounging `[E]`.
- **Circulation & Central Wet/Stair Core (`S24`, `[Est]`):** A rectangular **`1.80–1.95 m`-wide interior corridor loop** (`West hall u_W = 6.85..8.80 m`, `East hall u_W = 14.80..16.60 m`, `South cross-hall v_S = 5.20..7.00 m`, `North cross-hall v_S = 22.50..24.30 m`) wraps **two large central gang bathrooms (`224` South & `225` North, `u_W = 8.80..14.80 m`, multi-stall showers, water closets, and continuous multi-sink vanity counters)** flanking the **central `L1 <-> L2 <-> L3` stair core (`v_S = 13.80..16.50 m`)** and East front stair lounge (`216`, behind `E09` 3-part window).
- **Verified Suite Furnishings & Layout (`S20A–C`, `[E]`):**
  - **Window Desk Bank:** `3–4` matching **dark-espresso wood-laminate student desks** (`1.15 × 0.60 × 0.76 m`, right-hand drawer pedestal) placed continuously side-by-side directly beneath the exterior windows (`S20A`), paired with dark-espresso wooden desk chairs.
  - **Storage & Shared Daybed:** `2–4` matching **dark-espresso 6-drawer dressers** (`0.85 × 0.50 × 1.15 m`, `S20B`) + **tall 2-door espresso wardrobes** (`0.95 × 0.60 × 1.85 m`, `S20A, S20C`), plus **exactly one shared dark-espresso wooden twin daybed (`1.05 × 2.05 × 0.85 m`)** against an interior corner (`S20B`).
  - **Envelope:** Painted **biscuit-tan (`#C4AD94`) running-bond CMU** on 1990 West exterior walls (`S20A`), smooth warm-beige drywall on partitions (`S20B`), medium tan-taupe carpet (`#9A8873`) with white accent rugs, central **white 5-blade ceiling fan/dome light**, and **crisp white 1-inch horizontal mini-blinds** with patterned fabric box valances (`0.24 m` H) on every window `[E]`.

### 4.3 Level 3 — `"Cold Air"` 80-Bed Top-Floor Bunk Dormitory (`Z_FFE = +8.05 m`, `~2,530 GSF` Habitable)
- **`301 "Cold Air"` Communal Sleeping Hall (`u_W ≈ 3.80 .. 18.80 m, v_S ≈ 3.50 .. 26.00 m`, `S21`, `[E/M]`):**
  - Occupies the habitable 3rd-floor volume beneath the **`9.75 × 17.50 m` central flat EPDM deck (`Z_ceil = +10.45 m`, `2.40 m` standing headroom)**, extending outward under the `18.4°–22.8°` hip rafters to `~1.35 m` perimeter knee-walls (leaving unoccupied attic eaves/gable-vent plenums outside `u_W = 3.80..18.80 m`, keeping SW/NW gable louvers dark-backed).
  - Kept **pitch-black and unheated/chilled 24/7** (`S21`): **glossy medium-dark reddish-cherry strip hardwood floor (`#5A2D1C`)**, flat pale off-white ceiling & knee-walls, **opaque black-and-white geometric blackout curtains** (`and interior blackout shades beneath the 4 rooftop `0.85×0.85 m` dome skylights`), and **`~36–40` tightly packed 2-tier stained-oak wooden bunk beds (`80` sleeping berths, `1.02 × 2.02 × 1.78 m` each, separated by narrow `0.65–0.75 m` body-width aisles, zoned from `Blue` coldest perimeter bunks to `Orange` warmest center-back bunks)** `[E: S21]`.
- **`302` East Barrel Dormer Alcove (`u_W = 18.80 .. 22.35 m, v_S = 13.12 .. 16.29 m`, `Z_crown = +9.65 m interior`, `[M/E]`):**
  - Houses the `1.90 × 1.14 m` semi-elliptical frosted/etched leaded fanlight (`Z = +8.38..+9.52 m`, `S23A`). Separate `302` from `301 Cold Air` with an interior light-baffle partition/door at `u_W = 18.80 m` so the dormer reads pale/frosted from outside while `301` stays dark `[E/Est]`.

---

## 5. Interior Materials, Colours, Trim, Rails & Lighting (`S17`–`S23`)

*(Photographic procedural PBR shader targets; keep emissive fixture strength restrained at `0.8–1.8` so Cycles exterior renders never blow out.)*

| Interior Element | Documented Finish & Architectural Detail (`S17`–`S23`) | Est. sRGB Hex | Blender Linear RGB | Roughness / Metal |
| :--- | :--- | :---: | :---: | :---: |
| **`102` Dining Slate Tile & `104` Quarry Tile** | Large-format matte charcoal-slate tile (`102`, `S17A`); dark brown-charcoal quarry tile (`104`, `S18B`) | `#3A3D40` / `#382E2A` | `(0.042, 0.046, 0.051)` | `R = 0.58, M = 0.00` |
| **Residential Carpeting (`101, 103, 108, L2`)** | Warm tan-oatmeal / neutral taupe commercial cut/loop broadloom (`S19A, S20A–C`) | `#B29F87` | `(0.44, 0.35, 0.24)` | `R = 0.92, M = 0.00` |
| **`301` `"Cold Air"` Strip Hardwood Floor** | Varnished medium-dark reddish-cherry / stained oak strip flooring (`S21`) | `#5A2D1C` | `(0.102, 0.026, 0.011)` | `R = 0.34, M = 0.00` |
| **`102` Reclaimed Barnwood Plank Wall** | Horizontal weathered gray-taupe & driftwood shiplap planks (`~0.14 m` courses, `S17A, S17C, S22C`) | `#91887D` | `(0.28, 0.24, 0.20)` | `R = 0.82, M = 0.00` |
| **Painted Drywall & `L2` CMU Walls** | `102` upper frieze: pale sea-salt sage-gray (`#BAC2BE`, `S17B`); `L1/Foyer`: warm cream (`#EAE4D8`); `L2` CMU/walls: biscuit-tan (`#C4AD94`, `S20A`) | `#BAC2BE` / `#C4AD94` | `(0.49, 0.54, 0.51)` / `(0.55, 0.41, 0.29)` | `R = 0.82, M = 0.00` |
| **Interior Trim, Pilasters, Crown & French Doors** | Semi-gloss crisp Colonial white wood casings, stepped crown moulding, stair balusters & `16-lite` doors (`S17B`) | `#F0EEE9` | `(0.87, 0.85, 0.81)` | `R = 0.42, M = 0.00` |
| **`102, L2` Espresso Furniture & `105` Oak Cab.** | Dark espresso-mahogany desks/dressers/dining tables (`#2B1F1B`, `S17, S20`); `105` honey-oak cabinets (`#A96E3E`, `S18A`); `301` medium-oak bunks (`#7B4B27`, `S21`) | `#2B1F1B` / `#A96E3E` | `(0.024, 0.014, 0.011)` / `(0.39, 0.16, 0.048)` | `R = 0.46, M = 0.00` |
| **Commercial Stainless Steel (`104, 105`)** | Brushed stainless steam table, range & rolling counter fire shutter (`S18A, S18B`) | `#C4C7CA` | `(0.55, 0.57, 0.59)` | `R = 0.30, M = 0.88` |
| **Window Mini-Blinds & `301` Blackout Curtains** | `1-inch` white horizontal mini-blinds (`#ECEAE4`, `S17C, S20A, S23`); `301` dark navy/charcoal blackout curtains (`#1E2229`, `S21`) | `#ECEAE4` / `#1E2229` | `(0.84, 0.82, 0.78)` / `(0.013, 0.016, 0.023)` | `R = 0.55–0.88` |
| **Chandeliers & Recessed Warm LED Cans** | `101` Foyer warm brass/crystal chandelier (`2700 K`, `S23B`); `102` twin brushed-nickel 12-arm chandeliers (`3000 K`, `S17A`) + `Ø 0.15 m` recessed cans | `#FFE5B4` (glow) | `(1.00, 0.78, 0.46)` | `Emission 1.0–1.8` |

---

## 6. What Is Visible Through Exterior Glazing (`S04`–`S09, S23`)

| Exterior Opening Group | Observed Real-World Through-Glazing Appearance (`S23`) | Required Model Glazing & Interior Backing |
| :--- | :--- | :--- |
| **`E09` Barrel Dormer Arched Fanlight** (`Z = 8.38..9.52 m`) | Pale diffused **frosted/etched decorative leaded glass** (`anchor/garland medallion`, `S23A`), zero dark attic void. | Semi-translucent frosted glass (`transmission 0.35, roughness 0.28`) + enclosed pale `302` dormer alcove (`baffled at u_W = 18.80 m` from dark `301`). |
| **`E09` Leaded Transom & Double Entry Doors** (`Z = 1.02..3.85 m`) | Clear bevelled leaded glass (`S23B`) **directly revealing the warm golden `2700 K` glow of the `101` Grand Foyer Chandelier (`Z ≈ 3.55 m`)** and cream crown moulding/walls! | Clear architectural glass (`IOR 1.50, R = 0.06, transmission 0.55`) opening into `101` Grand Foyer with chandelier positioned on `v_S = 14.70 m` axis (`u_W ≈ 19.2 m`) + Georgian stair behind. |
| **`E11` & `E07` Flanking Patio Doors & Transoms** (`Z = 1.02..3.82 m`) | `6-lite` door glass backed by **gathered white sheer door curtains** (`S23C`); transoms show shaded `101` foyer ceiling depth. | Clear exterior glass + thin white sheer curtain plane `0.04 m` inside `6-lite` door glass; unobstructed transoms into `101`. |
| **`E09, E11, E07` Stucco Pavilion `L2` Windows** (`Z = 6.20..7.72 m`) | **Crisp closed (`E09`) or half-lowered (`E11/E07`) white 1-inch horizontal mini-blinds** directly behind white muntins (`S23A`). | Clear glass + slatted/textured white blind planes `0.06 m` behind sash (`100% closed on E09`, `60–80% lowered on E11/E07`) opening into `215–217`. |
| **1959 Red-Brick Wings (`E13, E04, E00-E, E03-E`)** (`L1 & L2`) | `8-over-8` sashes backed by **white 1-inch horizontal mini-blinds** (`varied 50–100% lowered in S23E`), with **warm `2700 K` lamp glow** through select `L1` living-room windows (`S23D`). | Clear/dark-reflective glass + varied white blind planes (`some half-open revealing `103` Living Room & `L2` desks/daybeds`, subtle warm lamp emission on `L1`). |
| **1990 West Addition (`E00-W, E01–E02, E03-W`)** (`L1 & L2`) | Unshuttered `6-over-6` sashes with **white 1-inch horizontal mini-blinds** (`S17C, S20A, S23E`) + floral valances & desk tops on `L2` (`S20A`) and `102` Dining room depth on SW `L1`. | Clear glass + white horizontal mini-blinds (`partially open on SW L1 showing `102` chandeliers/plank wall, and on L2 showing `201–208` window desks`). |

---

## 7. Baseline Interior Discrepancies (`SHA 3db02b872bef`) & Explicit Remaining Gaps

### 7.1 Discrepancies vs. Current First-Pass Asset (`SHA 3db02b872bef`)
1. **`INT-01` (Wrong Slab Elevations & Window Collisions):** Current single-mesh `House_301840872` places 3 flat slabs at `Z = 0.18, 3.60, 7.20 m` (`build_detail.py` L75) — cutting straight across `L1` windows (`1.95..3.92 m`), `E09` transoms (`3.20..3.85 m`), and `L2` windows (`5.45..7.72 m`)! Move slabs to **`Z = +1.02 m` (`L1`), `+4.85 m` (`L2`), and `+8.05 m` (`L3`)** (`S24`).
2. **`INT-02` (Floating Schematic Boxes & Opaque Cyan Glazing):** Current asset has only 3 unenclosed pink-carpet blocks (`1` lounge on L1, `1` 1-bed box & `1` 4-bunk box on L2) with zero partitions, zero ceilings, zero foyer/dining/kitchen, no `L3 Cold Air` dorm, and opaque cyan boxes (`R=0.22, transmission=0`) over windows. Replace/upgrade into the full 3-level above-grade interior (`Rooms 101–109, 201–225, 301–303`) with transmissive glass + white mini-blinds (`keeping existing schematic concepts upgraded inside Asset_<id> under AssetRoot`).

### 7.2 Explicit Remaining Interior Gaps & Assumptions
1. **Non-Public As-Built Floor Plans (`G_INT1`):** Because `SODG.html` is internal-only and private sorority blueprints are unpublished, exact stud-wall coordinates (`u_W, v_S`), exact `L2` suite count (`~20–23`), and internal stair/gang-bathroom dimensions are bounded architectural estimates (`[Est]`) constrained to clear all exterior openings (`S24`).
2. **Unphotographed Closed-Door Rooms (`G_INT2`):** While `102` Dining Hall (`S17`), `104` Commercial Kitchen (`S18B`), `105` Kitchenette (`S18A`), `103` Living Room Hearth (`S22`), `101` Foyer Chandelier (`S23B`), `B01/B02` Basement (`S19`), `L2` Suites (`S20`), and `301` Cold Air (`S21`) have direct interior photographs, `108` House Director's Suite, `109` NE Parlor, and `224/225` `L2` Gang Bathrooms lack public photos and follow standard Georgian chapter-house finishes (`[Est]`).

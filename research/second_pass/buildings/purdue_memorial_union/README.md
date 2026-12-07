# Purdue Memorial Union — focused exterior research

**Queue rank:** 13  
**Official GIS feature:** FID 644 (queue match; not independently revalidated in this pass yet)  
**Modeling owner:** Rossen (preserved; research does not change assignment)  
**Pass status:** Evidence review saved; exterior asset refinement in progress under the October 30 user authorization. No master integration or independent acceptance claimed.

## Scope and method

Complete a bounded second-pass exterior evidence review. Separate inspected as-built photographs from historic views, campus maps, GIS outlines, drawings, renderings and model-derived evidence. Record confidence and gaps. Historic sources can support the building’s architectural vocabulary but cannot by themselves establish the current exterior condition or every present-day opening.

## Initial source leads

- [Purdue Archives photo challenge, “From the Archives: Photo Challenge”](https://blogs.lib.purdue.edu/news/2017/03/27/from-the-archives-photo-challenge/): a 1924 archival exterior image is already preserved in the prior audit folder. The image appears to show the south tower/entry, flanking wings, steep slate roofs and gabled dormers shortly after construction; trees are not the main occlusion, but the date makes later additions/alterations a risk. Source-page context cites groundbreaking in 1922, laying the cornerstone November 25, 1922, and opening September 9, 1924.
- [Purdue Stories centenary feature](https://stories.purdue.edu/topic/the-purdue-memorial-union-turns-100/): the prior audit folder holds a 2024 frontal south-entry image. It supports the brick tower, pale carved stone arch, multi-light vertical glazing, flanking sculptural figures and ornate portal. The image is tightly framed; it does not show complete wings or side/rear faces. The article reports major ground-floor renovation in 2022; that interior work is not evidence of an exterior change.
- Purdue Archives GIS layer `Purdue/campus/MapServer/0`, queued feature 644; historic feature IDs in the prior audit are 278 (1935–36), 472 (1929), 482 (1938–40), and 292 (1953–55 PMU Club/hotel expansion). Existing evidence describes converted historical map outlines and an approximate match only; no surveyed dimensions should be inferred from them.
- Existing cited source notes are in `audit/purdue_memorial_union_refine/build_evidence.md` and `audit/purdue_memorial_union_independent_grade/source_evidence.md`. They are leads for this review, not a substitute for rechecking the source images and their limits.

## Review checkpoint

This start checkpoint is retained as history. The October 30 supplement completes a bounded source inspection, visible-face schedule, GIS/LiDAR limits, discrepancy checklist and explicit gaps. It authorizes evidence-led exterior work on the named asset only; see the iteration log under `audit/purdue_memorial_union_refine/`.


## October 30 continuation: modeling authorized

The user authorized more research followed by the exterior build. See the [additional evidence, facade schedule and discrepancy brief](supplement_2026-10-30.md). The earlier start checkpoint is retained above; it does not describe the new evidence or certify visual acceptance.


## December 2026 second-pass exterior + interior upgrade

Upgraded `modular/buildings/purdue_memorial_union.blend` (`Asset_purdue_memorial_union`) via reproducible builder `modular/buildings/build_purdue_memorial_union_second_pass.py` to achieve full exterior and walkable multi-floor interior fidelity grounded in 38 cataloged sources (`audit/purdue_memorial_union/second_pass/sources/source_index.json`).

### Key verified corrections over the prior baseline
- **Footprint & Hotel Boundary:** Rebuilt strictly on official Purdue GIS FID 644 (`100.5 m × 109.1 m`, local `X ∈ [-40.4, +60.1]`, `Y ∈ [-46.3, +62.7]`), eliminating the prior model's oversized U-shell collision into the adjacent Union Club Hotel (`massing_union_club_hotel_0d22460`) and restoring the true open east courtyard.
- **Elevations & Heights:** Aligned floor slabs strictly to GIS FID 644 (`G = 0.00 m`, `F01 = 3.75 m`, `F02 = 8.10 m`, `R = 12.45 m`) and 2018 Indiana Statewide LiDAR (`tower roof = 18.60 m`, `stepped brick/stone parapet crown = 20.40 m`, `slate ridges = 15.1–16.3 m`), replacing the prior 50%-oversized `29.5 m` tower and `18.2 m` uniform walls.
- **South Facade Registration:** Corrected the compass misregistration of REA N01 (`East Terrace 5-bay wing` placed on the South-East face east of the South Tower with 3 lower glazed terrace doors, 5 arched F1 windows, 5 rectangular F2 windows, 4 limestone corbels, 2 triangular dormers, and projecting SE gabled bay), paired with the verified **4-bay recessed arched wing** (Juliet railings + 3 brick dormers), projecting **South-Central Gable**, **3-bay Southwest Terrace** (limestone balustrade + 3 double doors + dark steel/vine pergola + 1 triangular dormer), and **SW Corner Gable**.
- **South Entrance Tower:** Modeled exact 4-leaf portal doors, curved fanlight tracery, projecting limestone entry steps with twin 5-globe streetlamps, paired carved limestone relief sculptures flanking the 5-light Great Hall middle window, upper 5-light arched tracery window (Room 320), stepped brick corners, horizontal stone courses, and carved parapet crest (removing the unsupported clock and turrets).
- **West, North, East & Roofs:** Added GIS-anchored West Entrance Tower (`West Great Hall`), 2-story West Oriel Bay, SW Accessible Vestibule, North Ballroom double-height arched north facade with 4 roof dormers & projecting North Entrance Vestibule, 5-bay Grant Street East facade & portal, perimeter charcoal slate pitched roofs, and central pale flat membrane roofs with skylight monitor.
- **Complete Walkable Multi-Floor Interior:** Ground Floor (`Atlas Family Marketplace`, `Walk-On's` & `East Terrace Dining`, `Fireside Lounge`, `Hail Purdue Stage`, `WELCOME` slate archways, `Stained-Glass Stair Landing`), First Floor (`Double-Height Great Hall` with coffered burgundy/cream ceiling, 3 tiered chandeliers, Campus Scale Model, flags, info desk, bronze busts & Grand Double Staircase; `Vaulted Main Concourses`; `West & East Main Lounges`; `118 Lounge`; `8Eleven Bistro` & `Boiler Up Bar`; `Double-Height North & South Ballrooms` with barrel-vaulted walnut-ribbed ceilings, stages & banquet tables), Second Floor (`Great Hall Mezzanine` with bronze balustrades, `West & East Faculty Lounges`, `Anniversary Drawing Room`, `Degas Art Gallery`, `Director's Room`, `Meeting Rooms`, `PSUB`, `Veterans Center`), and Third Floor (`Tower Room 320`).

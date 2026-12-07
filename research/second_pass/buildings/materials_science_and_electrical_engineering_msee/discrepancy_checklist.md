# MSEE discrepancy checklist (second pass, Rossen next30, 2026-12-07)

Building `materials_science_and_electrical_engineering_msee`. Source ids refer to `audit/materials_science_and_electrical_engineering_msee/second_pass/reference_index.json`. Frame F'': X'' along the long axis (+ toward the SE end), Y' across (+ toward the NE face); bay k centre X'' = (k - 9.5) x 3.71 m.

Status values: **resolved** (evidence decides it), **estimate** (no direct evidence; plausible choice kept and labelled), **human review** (needs a decision outside this run).

| # | Item | Conflicting or missing evidence | What the model does | Status |
| --- | --- | --- | --- | --- |
| 1 | Bay count on the SW face | First-pass dossier: "M05 shows 16 upper openings". Second-pass recount in M01, DD19 and M05: 18 bays (3F 18 windows; 2F 14 windows + tall bays 8/11 + arch over 9/10). | 18 bays at 3.71 m, end pieces 4.11 m. | resolved |
| 2 | Orientation of the Mall face | First-pass labels call it the "south" face; GIS footprint and LiDAR give a face-normal bearing of 230.6 deg. | Mall face = SW. Official `southwest` view is the near-frontal one. | resolved |
| 3 | SE end, 2F windows near the EE skybridge | No photo of the SE wall at 2F. LiDAR bridge roof at Y' 8.4-11.6 (+-1 m). EE Street View 2025 shows the bridge but not the wall windows. | Portal Y' 8.4-11.6, z 6.31-9.10 with a stone surround; 2F windows at Y' 7.42 and 11.13 omitted (5 of 7 kept). | estimate |
| 4 | NW end, 2F window near the Physics skybridge | LiDAR bridge roof at Y' 5.62-9.22; GIS accessible entries MSEE5 / PHYS1 both at Y' ~ 6.6. | Portal Y' 5.62-9.22; 2F window at Y' 7.42 omitted (6 of 7 kept). | estimate |
| 5 | NE face opening schedule | No public photo of the NE face. r02: the 1987 design elevation EARCHIVES_PB315 (cache-only, low resolution) shows the NE face with a regular window rhythm on three floors and a centred three-part portal. | r02: NE schedule and portal composition follow PB315 (counts and rhythm), with sizes taken from the SW schedule; portal widths and projections from LIDAR_NE_PORTAL. | resolved at design stage; as-built detail estimate |
| 6 | NE entrance position | GIS accessible entry MSEE2 at X'' ~ -5.0, Y' ~ +15.9 (layer precision ~2 m); PB315 and LIDAR_NE_PORTAL put the portal on the long-axis centre (centre block half-width ~4.45 m, wings to ~7.90 m). | r02: centred portal; MSEE2 falls on the NW wing doors (X'' -6.95..-4.75), consistent. r01's single door at bay 8 was replaced. | resolved (position); door design estimate |
| 7 | End-wall doors | GIS accessible entries MSEE1 (NW wall, Y' ~ -0.4) and MSEE4 (SE wall, Y' ~ -0.2). | Centre doors on both end walls. | resolved (position); design estimate |
| 8 | GIS entries MSEE5 / MSEE6 on the skybridge lines | They may mark the bridge connections (2F) or doors beneath the bridges (1F). | Only the 2F bridge portals are modelled; no extra 1F door under either bridge. Bridges themselves are campus_site objects. | estimate |
| 9 | Downspouts | First-pass model had exposed downspouts; M01, M04 and DD19 show none on the SW face. | No downspouts (internal drainage assumed). | resolved on SW; other faces estimate |
| 10 | XY bounds vs manifest `local_bounds_m` | Manifest x[-37.217, 37.212], y[-40.191, 40.183]; r01 world bounds x[-38.27, 38.271], y[-41.247, 41.248]. | Wall footprint is the verified GIS rectangle (frame fit residual 0.0055 m); the extra ~1.05 m is the modillion eave, fascia and gutter overhang. | human review (manifest bounds update, see TODO_handoff.md) |
| 11 | z-min | Manifest z[0.02, 16.575]; r01 z[-12.0, 19.68] (basement levels modelled). | r02: basement (-4.85) and sub-basement (-11.70) are documented in `interior_layout.md` ("Below grade (not modelled: sp_render ground constraint)", brief 1.5) and removed from the asset; z-min is the 1F finish plate at about -0.02. Penthouses (19.68) from LiDAR. | human review (manifest bounds update, see TODO_handoff.md) |
| 12 | Number of levels | GIS NUM_LEVELS = 4; the 2013 Building Emergency Plan lists sub-basement, basement, 1-3 plus attic equipment. | r02 models 1F-3F and the roof; B and SB are documented only (below grade). | estimate (documentation) |
| 13 | Opening date | Sources give 1988 and 1989 (construction completion vs dedication). | No model impact. | open (documentation only) |
| 14 | Grade on the NE side | GIS Elevation 624.8 ft suggests NE grade ~0.7 m below the SW terrace; not confirmed by a photo. | Single grade line at z 0. | estimate |
| 15 | First-pass atrium skyway deck (R4) | No evidence of a deck across the atrium. | Dropped; the atrium is open two storeys with a 2F gallery landing at its NW end. | resolved |
| 16 | Scene name | Launch prompt: `Building_<id>`; file: `Scene`. | File scene kept unchanged. | resolved |
| 17 | Basement windows | None visible in M01, M04, M05; none drawn on either PB315 elevation. | Basement fully below grade, not modelled (brief 1.5). | resolved (SW; NE at design stage); end walls estimate |
| 18 | Cafe position | ECE2019_BROWN shows a glass-fronted, wood-lined cafe adjoining the lettered blue-grey atrium wall at its corridor end; r01 put the cafe across the corridor on the NE side. | r02: cafe on the SW side at X'' 8.4..13.6, opening off an alcove at the corridor end of the SE atrium wall; conference room behind it. | estimate (position), evidence (adjacency, finishes) |
| 19 | Fanlight tracery | M01 / M04 (outside) and EARCHIVES_PB1137 (inside, cache-only): springing bar, centre bar, two inner arcs, hub, 45-degree radials. | Builder `fanlight()`: inner arcs 0.43 R and 0.30 R, radials from 0.3 R, hub, centre bar. | resolved |

## Negative searches (r02, 2026-12-07)

Looking for any photo or drawing of the NE face or either end wall:

- `search_web`: "Purdue MSEE building Northwestern Avenue entrance photo", "MSEE Purdue building exterior photo skybridge Physics Electrical Engineering Northwestern Ave": no usable image page (results point to Street View, which is not an allowed source beyond the existing EE dossier screenshot).
- Purdue e-Archives (pbuildings): keyword "Materials Science and Electrical Engineering" returned nothing; "Electrical Engineering addition" returned PB315 (used) and PB311 (Duncan addition to the old EE building, not MSEE); PB1137 (fanlight from inside) found by title search.
- Wikimedia Commons (category and geosearch around the building): only the SW face (M01, DD19) and Mall views.
- Not usable: Flickr pages (HTTP 403 to scripted access), Purdue Archives building record and UA 62 folder (HTTP 403), KartaView (TLS hostname mismatch; not bypassed), ECE facilities pages (HTTP 503). Mapillary, Google Street View imagery endpoints, Bing and virtual-tour imagery are not allowed sources.

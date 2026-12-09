# Revision r01 Changelog — George A. Hawkins Hall (`massing_hawkins_hall_282335f`)

- **Rank / Building:** Rank 67 — George A. Hawkins Hall (HAWK), 430 W. Wood St., West Lafayette, IN (GIS FID 83)
- **Asset Path:** `modular/buildings/massing_hawkins_hall_282335f.blend`
- **Asset SHA-256:** `599b503fe9182819a5e9c510443a41724c32e53f5e55ef5f934682745b83f5f8`
- **Builder Script:** `modular/buildings/build_massing_hawkins_hall_282335f_second_pass.py`
- **Review Renderer:** `audit/massing_hawkins_hall_282335f/second_pass/scripts/render_hawk_review.py`
- **Export Collection / Scene:** `Asset_massing_hawkins_hall_282335f` / `Building_massing_hawkins_hall_282335f` (identity world transform)
- **World Bounds:** `min=[150.1855, -557.4219, 0.0000]`, `max=[200.9822, -461.2015, 42.7200]` (`50.797 × 96.220 × 42.720 m`)

## Reopened Geometric & Portability Hygiene (`sat_audit_r01.json`)
- **Objects:** `79` (`55` procedural PBR mesh objects + `24` native invisible Cycles area lights; `0` leaked objects, `0` cameras)
- **Geometry:** `224,570` verts / `164,130` faces
- **Lighting Hygiene:** `0` visible lights (`visible_camera=False`, `visible_glossy=False`, `visible_transmission=False` on all 24 lights)
- **Portability:** 100% procedural PBR shaders + `4` self-contained packed signage PNG textures (`HAWK_WelcomeDir_Tex`, `HAWK_MailSign_Tex`, `HAWK_PCScreen_Tex`, `HAWK_SkyLounge_Tex`), `0` unpacked external images, `0` external library links
- **Exact True-2D SAT Coplanar Audit:** **`0`** different-material coplanar overlaps
- **Glazing Obstruction Audit:** **`0 / 4,072`** blocked glazing panes

## Exterior Architecture (Verified vs. 18 Official Purdue, Street View & Aerial Sources)
- **Corrected Multi-Height Mid-Century Massing:** Fixed baseline error that extruded the 1-story curved canopy up 10 stories. Built exact stepped massing in local GIS FID 83 frame (`+0.50°` CCW):
  - **10-Story West Wing (`z=0..33.05 m`):** 8 West bays, 4 North/South end bays, 6 East bays, wide blank end piers with `HAWKINS` brushed metallic pier signage on SW pier, 9 residential window rows (F2–F10) + F1 storefront bays + attic exhaust louvers, light-gray TPO roof with rooftop vents/curb.
  - **13-Story East Wing (`z=0..42.72 m`):** 12 East bays, 11 clear West courtyard bays, 4 South/North bays, 12 residential rows (F2–F13) + F1 + hooded attic louvers on East & South facades, SE stairwell exit with concrete stairs & cantilevered canopy, dark charcoal EPDM roof with exact aerial cluster of white skylight/equipment curbs & round exhaust fan.
  - **Central Elevator Core Tower (`z=0..41.38 m`) & North Elevator Shaft Projection:** 3 South window columns (F2–F12), sealed West roof-step brick wall (`z=32.26..41.20 m`), exact watertight `0.93 m` NE return wall (`GIS v07->v08`), light-gray TPO roof with triangular galvanized steel cellular antenna mast rack.
  - **1-Story South Main Lobby Pavilion (`z=0..4.30 m`) & Iconic Y-Shaped Curved Concrete Porte-Cochere Canopy (`z=3.56..3.94 m`):** Exact 36-vertex GIS curved footprint supported by 7 sculptural flared mid-century concrete mushroom piers over recessed bronze-framed glazed main entry.
- **Material Calibration:** Deep warm Purdue running-bond red-orange brick (`HAWK_Brick_Purdue`), Indiana limestone belt courses & parapet copings, architectural precast concrete base & canopy, brushed anodized aluminum & bronze window mullions.

## Walkable 13-Story Interior Architecture (100% Native Illumination)
- **Floor 1 Ground Commons (`cutaway_f1_ground.png`):**
  - **Main Entrance Lobby & Front Desk (`int_main_lobby_desk.png`):** Terrazzo floor with Purdue medallion, walnut front desk (Room 155A Mail & Keys) with packed welcome directory sign & dual terminals, 4 central stainless elevators with parting seams, call panels & floor indicators against fluted oak wall, sage tub chair, sofa, coffee table with books, and potted plants.
  - **Recreation Lounge & Kitchenette (`int_rec_lounge_kitchen.png`):** Pool table with 6 pockets, racked balls, cue ball, cues & suspended billiard pendant; blue ping-pong table with white court lines & net; kitchenette island with 3 bar stools, recessed sink/faucet, range, microwave, stainless fridge & upper cabinets; TV lounge seating; continuous brown cove baseboards.
  - **ITaP Computer & Print Lab (`int_itap_computer_lab.png`):** 12 workstation terminals with glowing packed Purdue ITaP screen graphics, keyboards, mice, swivel chairs, framed whiteboard, and Purdue Print kiosk.
  - **Music Practice & Rehearsal Room (`int_music_room.png`):** Vertical oak acoustic wall slats (strictly clear of doorway), upright piano with white/black keys, pedals & sheet-music desk, 3 music stands with sheet music, 3 oak rehearsal chairs, and music library cabinet.
  - **Additional Ground Rooms:** Furnished West Study Commons, North Staff Offices, 8 West ground rooms, and 6 East ground rooms.
- **Showcase Residential Floor 2 (`cutaway_f2_res.png`):**
  - **West Double Rooms (`int_f2_double_room.png`, matched to `HAWK_double_desk.jpg` / `HAWK_double_bed.jpg`):** 15 furnished doubles with walnut twin XL beds, blue/white mattresses, smooth-shaded rounded pillows, wall-mounted headboard lamps, continuous perimeter walnut desk wrapping radiator/convection cabinet, laptop & notebook, dual 47" bookshelves stocked with books, oak study chairs, and brown cove baseboards.
  - **East Single Rooms (`int_f2_single_room.png`, matched to `HAWK_single.jpg` / `HAWK_single_desk.jpg`):** 21 furnished singles with L-shaped walnut desk & wardrobe, 47" stocked wall shelf, bed with rounded pillow & headboard lamp, laptop, and continuous cove baseboard.
- **13th Floor Panoramic Sky Lounge & East Wing (`int_f13_sky_lounge.png`, `cutaway_f13_sky.png`):** Solid acoustic ceiling throughout, packed Sky Lounge sign, 4 group study tables with swivel chairs, sage sofa, yellow tub chair, coffee table, 16 furnished F13 East single rooms, and continuous code-compliant stainless guardrails enclosing all open stairwell slab edges.
- **Code-Compliant Stairwells (`int_stairwell_sw1.png`):** 3 full-height multi-story switchback stairwells (`SW1` SE, `SW2` NE, `SW3` NW) with smooth sloped soffits, dark anti-slip tread nosings, continuous sloped stainless handrails, vertical balusters, and continuous upper-floor slab-edge safety guardrails.

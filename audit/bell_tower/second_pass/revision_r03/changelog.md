# Purdue Bell Tower (`bell_tower`) — Second-Pass Revision Log (`r01` -> `r03`)

- **Asset Path**: `modular/buildings/bell_tower.blend`
- **Exported Collection**: `Asset_bell_tower` (Scene: `Building_bell_tower`, Root: `AssetRoot_bell_tower`)
- **Builder Script**: `modular/buildings/build_bell_tower_second_pass.py`
- **Review Renderer**: `audit/bell_tower/second_pass/render_bell_tower_review.py`
- **Baseline Backup**: `audit/bell_tower/second_pass/baseline/bell_tower_baseline.blend` (SHA-256 `a99f1a20f53cc132cc33c3a376ed17c55762ca0928e5f12ccf0455af6c7c2c81`)
- **Current Revision (`r03`) SHA-256**: `6164e4861934f0c9306ce69efd8a014472251fc5219d017880763547ee9f57a2`
- **Verified Geometry (`r03`)**: 1,129 total objects (1,117 meshes, 0 cameras/lights in asset), local bounds `[-4.2547, -4.2547, 0.0]` to `[4.2547, 4.2547, 48.768]`, exact GIS orientation `39.360982 deg east-CCW`, footprint width `5.4863 m`, published height `48.768 m`, 100% portable procedural PBR (0 external files/libraries).

## Summary of Revisions

### `r01` (SHA-256 `8fac2eda31435b47...`) — Complete Second-Pass Exterior + Multi-Level Interior Reconstruction
- Reconstructed ground pavilion from B03, B04, B14: battered dark gray speckled granite plinths (vertical inner walls, sloped outer faces), 4 rusticated Indiana limestone pier courses with deep shadow reveals, 2-tier pier imposts with weathered gray-green frieze, deep semicircular arches with full-height tapered trapezoidal keystones, vaulted coffered limestone ceiling with 4 recessed circular downlights & central 45° diamond louvered ceiling hatch, interlocking paver floor pad, and detailed circular bronze Time Capsule plaque (40 radial blocks, Heavilon relief, full dedication text) plus 2 bronze inner wall plaques and discreet service panel.
- Corrected brick shaft from baseline's 3 tiers + protruding pilaster to **exact 4 equal brick tiers** separated by **3 intermediate projecting limestone string courses** (5 horizontal stone bands total), with **hollow 0.55 m masonry walls**, **recessed** central vertical brick bays (`2.00 m` wide, recessed `11 cm`), pale limestone lintel headers beneath each belt, and variegated Purdue red/terracotta/charcoal clinker brick shader.
- Rebuilt clock enclosure & 4 dials (B02, B06, B09, B15, B16): two-step clock-base cornice, cantilevered beveled limestone uplight hoods with linear uplight bars, deeply recessed angled dark-bronze intake louvers opening into interior plenums, proud central clock panels with carved vertical/horizontal stone reveals, chamfered 45° upper parapet shoulders, and 4 cleanly punched translucent backlit ivory clock dials with thick black metallic bezels, **60 square black minute dots**, two chapter rings, custom bold tall radial Roman numerals (**IIII**), and ornate sculpted spade-tipped clock hands set cleanly to 10:10.
- Rebuilt open arched carillon belfry (B02, B09, B12, B15) from baseline's incorrect 4 solid corner columns to the authentic **8-pier open-corner** structure with continuous cantilevered mid-height horizontal limestone tie-ring, overhanging corner arch entablature, warm brass-gold steel I-beam overhead H-frame, 4 unequal hollow cast-bronze 1895 Heavilon Hall bells (1200, 600, 300, 200 lb) at staggered elevations with raised cast shoulder bands, weathered verdigris/burnished bronze patina, dark-steel yokes, internal bronze clappers & electromagnetic strikers.
- Rebuilt steep pyramidal roof & finial (B02, B08, B09, B15): dark reddish-brown architectural metal roof with exact **6 panels (5 raised pale standing seams + hip caps)** per face, horizontal lock seam, flared concave pyramidal finial skirt, 4 turned collar rings tapering to exact `48.768 m`, AND visible warm reddish-brown interior roof decking + structural steel hip/slope rafters & compression ring through the belfry arches.
- Built complete walkable multi-level interior (`Z = 0.0` to `47.0 m`): vaulted ground pavilion, 1995 steel structural frame (4 wide-flange H-columns, perimeter girts, diagonal X-bracing), Lower Service & Carillon Amplifier Deck (`Z = 7.48 m` with floor hatch, digital carillon rack & electrical switchgear), continuous 16-flight wrap-around industrial steel switchback staircase with safety-yellow handrails climbing all 4 brick tiers (`Z = 7.48` to `31.40 m`), Clock-Mechanism Chamber (`Z = 31.40` to `35.95 m` with 4 backlit punched clock drums, drive bridges, gearboxes, perimeter LED backlighting, master horological console, 4-way conduit manifold, workbench, and NE ship's ladder), and Open Carillon Belfry Deck (`Z = 35.95 m`) with roof hatch and perimeter safety rails.

### `r02` (SHA-256 `198bafb5fdab5c05...`) — Self-QA Geometry & Material Cleanup
- Eliminated coplanar Z-fighting on base arch spandrels by separating non-overlapping solid corner spandrel blocks from arch spandrel spans.
- Eliminated coplanar Z-fighting between belfry piers and mid-height tie ring by cleanly splitting lower/upper pier shafts above and below the ring.
- Fixed `Belfry_GoldLowerTrim` orientation (`face_box`) so gold beams never protrude out of open belfry corners.
- Added solid vertical steel mounting struts from the overhead bell frame down to every electromagnetic solenoid striker (zero floating parts).
- Snapped exact 90° outer rectangle corners in `build_punched_clock_wall_panel` eliminating corner bevel artifacts.
- Refined belfry deck hatch & low-profile interior safety rails so the exterior open belfry silhouette remains clean and faithful to B09/B15.
- Deepened variegated brick & mortar richness and softened vertical control joints.

### `r03` (SHA-256 `6164e4861934f0c9...`) — Final Interior & Exterior Polish
- Stopped Clock Chamber ship's ladder handrails cleanly at `Z = 35.65 m` inside the hatch well (eliminating handrail tips poking above the closed belfry deck hatch).
- Added painted architectural CMU interior wall lining with cleanly punched circular dial openings, dark-bronze interior dial trim collars, and vertical reveal backing strips in the Clock Chamber (eliminating corner light leaks and giving crisp contrast behind the 4 glowing clock dials).
- Extended overhead gold bell H-beams cleanly to `±1.90 m` so they visibly bear on the inner stone pier ledges.
- Added dark steel interior spire apex cap plate below the exterior finial skirt base.
- Centered the ground pavilion brushed-bronze utility panel cleanly on Course 1 without crossing horizontal ashlar reveals.

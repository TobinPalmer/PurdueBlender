# Second-Pass Changelog — `revision_r01`

**Building:** Rank 145 — Campus Edge on Pierce (`134 Pierce St., West Lafayette, IN 47906`, Indiana GIS `OBJECTID 407824`, OSM Way `886359911`)
**Asset ID:** `massing_campus_edge_343e3d8`
**Asset Path:** `modular/buildings/massing_campus_edge_343e3d8.blend`
**Asset SHA-256:** `a2d4a7a9274f7a28e9be9b75812bcde47c2d89fb14ea1d7201febffcf947fdad`
**Builder Script:** `modular/buildings/build_massing_campus_edge_343e3d8_second_pass.py`
**Audit Script & Report:** `audit/massing_campus_edge_343e3d8/second_pass/scripts/audit_ce.py` -> `audit_r01.json`

---

## Reopened Technical Audit Summary (Exact Triple-Zero)
- **Manifest Contract Preserved:**
  - `Scene`: `Building_massing_campus_edge_343e3d8`
  - `Collection`: `Asset_massing_campus_edge_343e3d8`
  - `Root`: `AssetRoot_massing_campus_edge_343e3d8` at `(0.0, 0.0, 0.0)`
  - World bounds: `X = [387.9269, 434.7112] m`, `Y = [-582.5895, -485.5365] m`, `Z = [-0.22, 38.80] m` (`SW_ORIGIN = (392.0808, -579.3571)`, `THETA = +0.5828 deg` CCW)
- **Scene Counts:** `60` procedural PBR meshes (`307,766` verts, `233,170` faces), `177` strictly invisible native Cycles `AREA` lights (`bad_lights = 0`, all `visible_camera = visible_glossy = visible_transmission = False`), `70` materials, `9` packed TrueType RGBA textures (`0` unpacked, `0` external libs), `0` stray objects, `0` cameras, `0` font objects.
- **Exact 2D-Clipped Polygon SAT (`<= 6.0 mm`, `>= 0.004 m^2`, incl. intra-object pairs):**
  - `sat_6mm_diff_count`: **`0`**
  - `sat_6mm_same_count`: **`0`**
- **Exterior Glazing Obstruction Check:**
  - `blocked_glass_count`: **`0 / 5,088`**
  - Thin-sheet non-TIR `Facing`-blended architectural glazing (`CE_Glass_Ext`, `CE_Glass_Clear`, `CE_Glass_PoolEdge`).

---

## Key Architectural Highlights (1:1 to 19 Primary Sources + 18 Official Gallery Photos)

### Exterior (`renders/ext_01_sw_hero_sv01.png` .. `ext_10_aerial_sw.png`)
1. **Exact 11-Story Continuous Backwards-E (`∃`) Massing:** `40.08 m` E–W × `92.01 m` W / `75.07 m` E with diagonal North chamfer (`v(u) = 92.01 - 0.422655 * u`), 3-story podium (`L1..L3`, `Z = 0.00..9.05 m`), `1.0 m` cantilevered brick transfer beam (`9.05..10.05 m`) over ochre-gold soffits supported by SW (column on brick pedestal) and SE (full-height cylinder) charcoal concrete columns, and 8-story upper tower (`L4..L11`, `Z = 10.05..35.60 m`, parapet `36.45 m`, twin roof penthouses `38.65..38.80 m`).
2. **Photo-True Materials & Signage:** Deep flashed russet-red ironspot brick with running-bond mortar coursing and dark ironspot bricks; dark pewter/charcoal corrugated architectural metal siding (horizontal on upper towers, vertical on podium); projecting black-steel-and-glass balconies across South, East, North & courtyard facades; crisp `"CAMPUS EDGE / ON PIERCE • 134 PIERCE"` SW & NW corner fascia signs and upper SE 4-square brand badge.
3. **Roofscape & Streetscape:** Seamless white TPO roof with continuous diagonal North parapet coping, twin stair/elevator penthouses, 12 clustered rooftop RTU banks, concrete sidewalk apron, cast-in-place planters with organic 2-tone boxwood clusters, multi-branch 2-tone ornamental street trees, and SW Pierce St. bike racks.

### Elevated L4 Courtyards & Complete 11-Level Native-Lit Interior (`renders/int_01..12`, `plan_01..04`)
1. **L4 North Swimming Pool Courtyard (`int_01`, `int_02`, `plan_02`):** True recessed in-ground swimming pool (`Z = 9.24..9.98 m` inside the `10.05 m` deck) with **transparent acrylic infinity-edge window overlooking Pierce Street**, submerged porcelain entry steps, raised yellow-tiled waterfall hot tub, stainless handrails, 12 bright yellow chaise loungers, circular fire-bowl bench, Pool Rules sign, and cedar wood-slat TV privacy screen.
2. **L4 South Social Courtyard (`int_03`, `int_04`, `plan_02`):** Split concrete & cedar wood deck, industrial black-steel pergola with glowing string lights, horizontal cedar privacy screen with 3 outdoor sports TVs, linear concrete fire pit with glowing embers, royal-blue sectionals, lime outdoor chairs, BBQ grilling island with yellow/teal stools, and blue/gold ping-pong table.
3. **L4 Academic Success Center & Clubhouse (`int_05`, `plan_02`):** Sealed North/South enclosing walls with corridor portals, signature dark-teal coffered ceiling with warm exposed Edison bulbs, checkered cream/beige tile floor, fluted walnut wall with twin brass pinstripes & 4 glass-fronted furnished study pods with whiteboards, big-screen sports TV, sculpted 3-cushion brown velvet sofa with teal pillows, and twin cognac leather club chairs on walnut legs.
4. **L1 Ground-Floor Amenities (`int_06`, `int_07`, `plan_01`):** Leasing Lobby with right-way-round `"CAMPUS EDGE / ON PIERCE • WEST LAFAYETTE"` walnut branding wall, quartz reception desk, sculpted sofas on geometric rug & Amazon parcel lockers; 24-Hour Fitness Center with signature angular yellow-gold ceiling LEDs, full-height mirror wall, 7 Pierce-facing treadmills, grounded strength machines/weight benches, dumbbell rack & cedar sauna; plus fully partitioned & illuminated L1 East Spine suites, Bike Room & Leasing Office.
5. **Complete Residential Floors `L2..L11`, Corridors & Twin Stairwells (`int_08..12`, `plan_03`, `plan_04`):** Light-oak plank floors, walnut baseboards, two-tone kitchens (gloss-white uppers, light-oak lowers, quartz counters, recessed sink, stainless appliances & dining island w/ bar stools), grounded 4-legged coffee tables, sculpted charcoal sectionals, framed Purdue & geometric wall prints, platform beds, study desks w/ 5-star swivel chairs, **en-suite bathrooms with true 3D hollow pure-white porcelain vanity sinks, chrome faucets, mirrors, 2-piece toilets & subway-tiled walk-in showers w/ chrome showerheads/valves/drains**, walnut-baseboarded corridors with cased espresso doors & brass levers, and twin 4-sided enclosed switchback fire stairwells (`L1 -> L11`) with smooth sloped waist soffits and bilateral black-steel handrails.

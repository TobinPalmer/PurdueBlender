# Rank 131: Latino Cultural Center at Purdue (`LCC`, 426 Waldron Street, FID 925)

- **Stable Asset ID:** `massing_latino_cultural_center_lcc_9cc71b3`
- **Asset Path:** `modular/buildings/massing_latino_cultural_center_lcc_9cc71b3.blend`
- **Scene / Collection / Root:** `Building_massing_latino_cultural_center_lcc_9cc71b3` / `Asset_massing_latino_cultural_center_lcc_9cc71b3` / `AssetRoot_massing_latino_cultural_center_lcc_9cc71b3`
- **Purdue GIS Record:** `BuildingShapesZip4` **FID 925** (`BLDG_ABBR: LCCP`, `OTHER_ABBR: 426W`, `NUM_LEVELS: 1`, `ADDRESS: 426 Waldron Street`, `Shape__Area: 280.10 m²`)
- **Campus Coordinate Contract:** Identity world-space placement (`X ∈ [-342.732, -324.817] m` [`17.92 m` E–W], `Y ∈ [173.580, 183.506] m` [`9.93 m` N–S], plus compact front steps/ramp/sign and rear garden/steps).

## Critical Correction Over First-Pass Model
Direct cross-verification of **Purdue GIS FID 925**, **Esri World Imagery z20**, and **8 encircling Google Street View panoramas (`2023-07`)** proves that the first-pass model had the house **rotated 90° wrong** (facing South instead of West onto Waldron Street) and used a simple gable roof instead of the real Craftsman hipped roof with 4 attic dormers:
1. **True Orientation:** Waldron Street runs **North–South** immediately **WEST** of 426 Waldron St (`X < -342.73`). The iconic multicolored enclosed front sun porch faces **WEST** (`X = -342.73`, `Y ∈ [174.60, 182.49]`, width `7.89 m`, depth `2.18 m`).
2. **True Facade Palette & Fenestration (West Front Porch):**
   - **Vivid turquoise-teal painted brick** lower wall (`Z = 0.0..2.02 m`), corner piers, and door-flanking piers.
   - **Sunny marigold-yellow** upper window-surround fascia (`Z = 2.02..3.42 m`) beneath crisp white Craftsman eaves (`Z = 3.42..3.68 m`).
   - **Hot magenta-pink 6-lite main entry door** positioned slightly north-of-center (`Y ≈ 179.35..180.35`), flanked by **2 tall 8-lite (2×4) white windows** to the North and **4 tall 8-lite (2×4) white windows** to the South, plus **3 tall 8-lite windows** on BOTH the North and South porch return walls (`gsv_west_nw_oblique`, `gsv_west_sw_oblique`).
   - **Straight concrete/aluminum front stairs** rising East from the Waldron St walk to the pink entry door + **galvanized/silver aluminum switchback ADA ramp** running North along the NW front porch and turning onto a raised North access deck (`gsv_west_front_center`, `gsv_west_nw_oblique`).
   - **Iconic Purdue Latino Cultural Center black-and-gold sign** on a dark-gray round pole in front of the SW turquoise porch wall (`purdue_lcc_2021_exterior.jpg`).
3. **True Craftsman Hipped Roofscape & 4 Attic Shed Dormers:**
   - **Main House (`X ∈ [-340.55, -330.25]`, `Y ∈ [173.58, 183.51]`):** Steep Craftsman hipped roof (weathered dark-gray architectural shingles, overhanging white eaves at `Z = 3.98 m`, ridge at `Z = 7.02 m`, red-brown brick chimney rising to `Z = 7.92 m` behind the West ridge).
   - **4 Shed-Roofed Attic Dormers** (dark-gray shingled side cheeks, overhanging white shed roofs & trim): West dormer (2 square windows, right with AC unit), North dormer (1 window w/ AC unit), South dormer (2 small windows), and East rear dormer (2–3 small square windows above the rear addition).
   - **Lower Hipped East Rear Addition (`X ∈ [-330.25, -326.36]` + NE vestibule bump to `-324.82`):** Low-pitch hipped gray-shingle roof (eave `Z = 3.65 m`, ridge `Z = 4.95 m`) tucking cleanly into the main East roof slope.
4. **White Horizontal Clapboard Wings, Rear Entry & Jardín Semillas:**
   - All main house side walls (North, South) and rear addition walls (North, East, South) are **white horizontal clapboard siding** over a **dark red-brown brick foundation plinth** (`Z = 0.0..0.98 m`).
   - **North Facade (`gsv_west_nw_oblique`, `gsv_north_5th_e`):** Paired double-hung windows (West bay), paired double-hung windows (mid bay), **triple ganged double-hung windows** (East-main bay), plus **rear entry door with concrete stoop, 5 concrete steps & white metal handrails** and **2 square windows** on the rear addition.
   - **East Rear Facade (`gsv_east_alley_n`, `purdue_lcc_garden_2023.jpg`):** 2 single double-hung windows, small black-and-gold Purdue plaque, white NE downspout, **purple painted rain barrel**, and the **Jardín Semillas** community garden bed with bright orange marigolds, kale, herbs, and painted hummingbird stake!

## Verified Interior Program & Material Palette (`purdue_lcc_gathering_room.jpg` & Purdue LCC Facility Guide)
Every documented LCC room is built as a walkable, airtight, natively illuminated 1F interior (`Z_F1 = 1.02 m`, `Z_C1 = 3.72 m`, `2.70 m` ceiling height, dark rich walnut hardwood floors, crisp white Craftsman baseboards & crowned door/window casings, physical ceiling luminaires):
1. **Enclosed Front Sun Porch & Welcome Entry (`X = -342.45..-340.65`, `Y = 174.85..182.25`):** Bright turquoise-accented enclosed sun porch with panoramic 8-lite windows on W/N/S, welcome reception bench, brochure display rack, vibrant Latin American cultural tapestry/banner, & glazed interior doorway into the main house.
2. **Gathering Room (`purdue_lcc_gathering_room.jpg` exact photo match! — SW main bay):** Warm **terracotta / coral-red walls**, dark walnut hardwood floors, white baseboards & crowned window casings, **twin dark-walnut 15-lite open French doors** with glowing red `EXIT` sign above opening into the adjoining navy-blue lounge, and the iconic **round glass-topped cultural collage table** surrounded by 4 curved black-and-gray conference chairs!
3. **Maricela Alvarado Lounge (NW / Center-West main bay — `purdue_lcc_gathering_room.jpg` background):** Deep **cobalt / navy-blue accent walls**, dark walnut hardwood floors, twin wood-framed Craftsman mission/futon sofas with textured charcoal cushions, warm woven cultural area rug, oak coffee table, wall-mounted flat-screen TV & Latino heritage wall gallery!
4. **LCC Library & Nap Nook (North-Center main bay):** Warm cream/ochre walls, floor-to-ceiling walnut bookshelves stocked with colorful books (1,000+ Latin American & Latinx literature collection), cozy **Nap Nook** reading alcove with upholstered loveseat, floor lamp & throw blanket.
5. **Conference Room (South-Center main bay):** Warm terracotta-cream walls, walnut conference table seating 10 with 5-star swivel chairs, presentation podium, wall-mounted TV display, & dry-erase whiteboard.
6. **ITaP Computer Lab (NE Rear Addition):** 4 workstation desks with desktop monitors, keyboards, 5-star caster chairs, and a networked printer/scanner station.
7. **Staff & Event Kitchen (`Cocina` — SE Rear Addition):** Warm cream walls, white subway-tile backsplash, wood base & upper cabinets, stainless range w/ hood, double-door stainless refrigerator, TRUE 3D recessed stainless sink w/ gooseneck faucet, microwave, & prep counter.
8. **Family-Friendly ADA Restroom (East-Center Rear Addition):** 4-wall white ceramic subway-tile wainscot, oak vanity w/ recessed porcelain basin & mirror + vanity light bar, sculpted porcelain toilet w/ chrome flushometer & grab bars, fold-down baby changing station, paper-towel dispenser & waste bin.

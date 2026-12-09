# Second-Pass Architectural Dossier — Animal Holding Facility (AHF, R161)

- **Asset ID:** `massing_animal_holding_facility_4733f46`
- **Official Building Name:** Animal Holding Facility (`AHF` — `AHF-EVPR` & `AHF-VCS`)
- **Address:** 410 S. University Street, West Lafayette, IN 47907 (Purdue College of Veterinary Medicine precinct, south of Lynn Hall of Veterinary Medicine)
- **Construction History:** Multi-phase institutional research & veterinary facility — **Phase I (1990–1991)**, **Phase II (1994)** (South L-Wing, dark flat EPDM roof), and **Phase III (1999–2001, J.R. Kelly Co., +24,687 GSF)** (North Main Wing, light silver-gray standing-seam metal roof)
- **Placement Contract (`modular/manifest.json`):**
  - Scene: `Building_massing_animal_holding_facility_4733f46`
  - Collection: `Asset_massing_animal_holding_facility_4733f46`
  - Root: `AssetRoot_massing_animal_holding_facility_4733f46` at `(0.0, 0.0, 0.0)`
  - Coordinate Frame: **World-space identity** (`placement_transform: "identity; object coordinates retained in campus world space"`), anchored to exact Official Purdue GIS FID 266 footprint (`centroid: (-44.6711, -993.0343)`, `41.95 m × 75.00 m × 6.00 m`).

## Primary Verified Evidence Sources

1. **Official Purdue GIS Footprint (`research/campus_environment/building_footprints_mask.json`, FID 266, OSM Way `301832276`):**
   - Exact 16-vertex stepped footprint (`2,280.05 m²` / `24,542 sq ft`, rotated `-1.25°` from cardinal E-W/N-S):
     - **North Phase III Main Wing:** `37.95 m × 36.63 m` (`u ∈ [-17.85, +20.10], v ∈ [+0.55, +37.18]`) + **West Projecting Admin/Entry Vestibule** (`2.83 m × 6.43 m`, `u ∈ [-20.85, -17.85], v ∈ [+2.02, +8.45]`).
     - **South Phase I/II L-Wing:** East connector leg (`16.74 m × 15.49 m`, `u ∈ [+3.38, +20.12], v ∈ [-17.55, -2.06]`) + South main holding block (`30.71 m × 19.63 m`, `u ∈ [-10.55, +20.16], v ∈ [-37.18, -17.55]`), framing the recessed **West Service Courtyard & Loading Bay** (`u ∈ [-20.85, +3.38], v ∈ [-17.55, +0.64]`).
   - Existing Indiana 2023 ortho / LiDAR massing heights: North Phase III standing-seam roof peaking at `5.999 m` (`Z_eave ≈ 5.20 m`, ridge `5.95 m`), South Phase I/II flat roof parapet at `5.06 m` (`Z_roof ≈ 4.55 m`), West entry vestibule parapet at `4.36 m`.
2. **High-Resolution Aerial Imagery (`audit/massing_animal_holding_facility_4733f46/second_pass/sources/esri_aerial_ahf_detail.jpg`, `esri_aerial_ahf_roof_zoom.jpg`, `esri_aerial_ahf_context.jpg`, centered `40.418457°N, 86.914227°W`):**
   - Clearly confirms the two distinct roof assemblies:
     - **North Phase III Wing:** Light silver-gray N-S standing-seam metal roof (`~28–32` ribs) with a central longitudinal rooftop stainless/galvanized HVAC exhaust manifold, 3–4 cylindrical stacks, and square roof curb/hatch.
     - **South Phase I/II L-Wing:** Dark charcoal weathered EPDM/ballasted flat roof with a prominent SW rooftop AHU/mechanical penthouse casting a crisp north shadow plus cylindrical exhaust vents.
   - Clearly confirms surrounding operational context: gravel/paved service courtyard & truck parking in the recessed West L-notch, 3 fenced outdoor canine exercise paddocks along the East wall, and fenced large-animal outdoor paddocks along the South wall.
3. **Purdue Office of Emergency Preparedness Building Emergency Plans (`ahf-evpr-bep.php` & `ahf-vcs-bep.php`) & Capital Project Records:**
   - Confirms AHF (`410 S. University St.`) is a **single-floor** research & clinical veterinary holding facility housing both **AHF-EVPR (Office of Research / Laboratory Animal Program)** and **AHF-VCS (Veterinary Clinical Sciences)** units.
   - Explicitly documents **72+ research canine housing runs**, **Locker Rooms 1, 2 & 3** (Locker Rooms 2 & 3 designated as Severe Weather Shelter-in-Place rooms), **Veterinary Staff & Building Deputy Offices (`AHF 1090`)**, veterinary clinical treatment/exam spaces, cage-wash/sanitization, and service receiving.

## Second-Pass Architectural Program

- **Exterior (1990–2001 Purdue Veterinary Medicine Institutional Vernacular):**
  - Purdue russet-red running-bond brick over a limestone/concrete water-table plinth (`Z = 0.00..0.46 m`), continuous buff-limestone horizontal belt course (`Z = 3.25..3.50 m`), vertical brick pilasters, single-sheet `Backfacing`/Fresnel `Is Shadow Ray` dark-bronze storefront & clerestory windows, recessed dark-bronze HEPA intake/exhaust louver banks, and two exact Esri-matched roofs: light silver-gray 3D standing-seam metal roof w/ central rooftop HVAC manifold/stacks on the North Phase III Wing, and dark charcoal ballasted EPDM roof w/ SW rooftop AHU penthouse & parapet coping on the South Phase I/II L-Wing.
  - Detailed West Entry Vestibule w/ cantilevered steel canopy, engraved bronze Purdue AHF plaque, ADA ramp, bollards & evergreen plantings; recessed SW Service Courtyard w/ sectional steel loading dock roll-up door, dock bumpers & steel canopy; North/East/South recessed service & paddock access doors, wall-pack sconces, scuppers & downspouts.
- **Interior (Single-Floor Multi-Zone Veterinary Holding & Research Facility, `Z = 0.00..3.60 m`):**
  1. **West Entry Vestibule, Biosecurity Reception & `AHF 1090` Veterinary Staff Office Suite** (reception desk, dual-monitor workstations, ergonomic chairs, bookcases, schedule whiteboard, sunlit West windows).
  2. **Biosecurity Locker Rooms 2 & 3 (BEP Shelter-in-Place) & ADA Staff Restroom** (slate-blue locker banks, changing benches, PPE racks, step-over airlock bench, decon showers, OEP Shelter-in-Place signage, ADA floating twin-basin vanity w/ chrome P-traps & wide-open `78°` ADA toilet stall).
  3. **Central Biosecurity Clean/Containment Corridor Spine** (speckled epoxy flooring, yellow biosecurity lane striping, stainless wall bumpers, cased vision-lite doors w/ Magnehelic pressure gauges, room plaques, glowing `< EXIT >` signs, glass-front Fire Extinguisher Cabinets, transport carts).
  4. **Phase III Canine Kennel Suites A & B** (rows of stainless/mesh-front kennel runs, elevated resting benches, stainless bowls, central washdown aisles w/ slotted stainless trench drains, wall washdown hose reels, clerestory daylighting & acoustic ceiling baffles).
  5. **AHF-VCS Veterinary Clinical Exam & Procedure Suite** (twin hydraulic stainless exam tables, dual-dome ceiling surgical lights, live ECG/vital-signs anesthesia monitor carts, Shaker/laminate casework w/ double scrub sink, X-ray radiograph viewer, medical fridge, microscopes & centrifuge).
  6. **Phase I/II Large-Animal / Swine / Small-Ruminant Holding Wing** (galvanized tubular steel pens, slatted floors, stainless self-feeders, automatic waterers, hay racks filled w/ golden forage, central washdown alley w/ trench drains & hose reels).
  7. **High-Bay Cage-Wash & Pass-Through Autoclave Suite** (stainless tunnel cage washer w/ exhaust hood & gauges, bulk pass-through steam autoclave w/ radial wheel latch, rolling wire cage racks, chemical drum bay & trench drains).
  8. **Service Receiving Bay, Feed/Bedding Storage & Central HVAC/HEPA Mechanical Plant** (sectional overhead dock door, digital floor scale, pallet racking w/ feed sacks & bedding bales, pallet jack; twin galvanized AHUs, BIBO stainless HEPA filter banks, main insulated supply/exhaust ductwork, color-coded hydronic risers w/ red valve wheels & NEMA electrical panels).

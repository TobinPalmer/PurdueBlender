# Architectural Sources & Reference Dossier — Sigma Chi Fraternity (`massing_sigma_chi_fid828`)

## Primary Spatial & Baseline Sources
1. **Untouched Baseline Asset Backup:** `audit/massing_sigma_chi_fid828/second_pass/baseline/baseline.blend`
   - Verified Purdue GIS FID 828 6-vertex L-shaped footprint polygon (`SigmaChi_GIS_Footprint_Walls`, 535.21 m²).
   - Verified campus world bounds: `X = [860.896, 900.281]`, `Y = [-284.899, -249.516]`, `Z = [0.000, 16.960]`.
   - Verified principal Littleton Street WNW frontage (`v4 -> v5`, 29.759 m, bearing +63.85°), cross-gable Tudor roof silhouette, central arched gable window, gabled front entry porch, rear dormers, and twin tall brick chimneys (max Z = 16.96 m).
2. **Baseline Build Script:** `modular/buildings/build_massing_sigma_chi_fid828.py`
   - Documented GIS coordinate transform (`ORIGIN_LAT=40.4274, ORIGIN_LON=-86.9137`), L-wing decomposition (`theta=64.695°`), front bay rhythm, and historic chapter photo notes (1960–62 & 2006 gallery).

## Historical & Architectural Web Sources
1. **Delta Delta Chapter of Sigma Chi Official Site (`thesighouse.com`):**
   - Confirmed 202 Littleton Street, West Lafayette, IN 47906 address on the bluff overlooking the Wabash River.
   - Confirmed original 1912–1913 construction by alumnus architect William Mann (Delta Delta '97) as Purdue's first purpose-built fraternity chapter house; Wabash Valley Trust historic building registration.
   - Confirmed 1988 dining room addition and July 2007 $7.4M comprehensive historic restoration/expansion (~19,000 sq ft added/modernized: Great Hall, commercial kitchen, dining room, library/study rooms, two fire-rated exit stairs, renovated communal bathrooms, and 60+ resident brothers' study/sleeping quarters).
2. **Sigma Chi Fraternity & Purdue Greek Life Archives (`sigmachi.org`, `purdue.edu`):**
   - Confirmed March 1, 1875 founding as Purdue's oldest fraternity chapter and iconic Great Hall central stone hearth/fireplace tradition (immortalized by alumnus John T. McCutcheon) plus chapter colors (Blue & Old Gold) and symbols (`Σ Χ`, White Cross crest).

## Reference Quality Standard
- Studied `modular/buildings/build_massing_chi_omega_a9eb08d_second_pass.py` to match the verified 10.0/10.0 Greek chapter house standard: 100% portable procedural PBR materials + packed canvas artwork, triplanar wall-aligned box UVs, zero SAT coplanar overlaps (4mm & 6mm), zero blocked exterior glazing, zero protruding interior geometry, sealed sloped 3F plaster ceilings, and 100% native invisible Cycles `AREA` lights paired with physical ceiling luminaires.

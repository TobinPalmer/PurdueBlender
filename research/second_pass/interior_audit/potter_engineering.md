# Interior audit: Potter Engineering Center (POTR)

**Grade: B-.** Floors 1 to 3 follow the 2016 plans closely, the best upper floors this grader has seen. The whole lower level and the mezzanine are missing.

## Compared
- Model: modular/buildings/potter_engineering.blend, cut at z = 2.0, 6.2, 10.4 m.
- Plans: repo `references/POTR_Renovation_Study_2016.pdf`, existing-condition sheets (lower level, mezzanine, floors 1 to 3; PDF pages 52 to 56). Drive POTR PDFs were downloaded but not opened. Nothing from Drive committed.
- Not checked: penthouse layout against its sheet, existing renders, doors one by one, furniture against room use, toilet fixtures, heights, changes since 2016. Comparison is by eye; the repo layout note puts hand tracing at about +/-0.5 m.

## What is right
- Footprint, ring corridors and the cross corridors on floors 2 and 3.
- Floor 2 and 3 office strips and central room blocks; floor 3 west and south office rows.
- Floor 1 large open library and shop spaces.
- North-east and south-east stair towers, one inner stair, penthouse plant.

## Critical
1. **No lower level.** The sheet shows a full floor (about 30,600 sf per the study): B-series labs, mechanical and electrical rooms, toilets, a long run of small offices and study cells, and stairs. None of it is modelled.

## Major
- **No mezzanine** (M052, M054, M060, about 3,700 sf at the south-west).
- **South-west stair tower** (BS05/MS05) has its curved shell but no stair flights seen in the cut, and the object list has tower stairs for north-east and south-east only.

## Minor
- Several small rooms, closets and shafts on floors 1 to 3 are merged or omitted; floor 1 central toilet and support cluster is simplified.
- Floor 1 south-west and west partitions differ slightly from the sheet.
- The source is a 2016 existing-condition study, so later remodels are unverified.

## Fix order
1. Lower level. 2. Mezzanine. 3. South-west stair. 4. Small rooms and shafts.

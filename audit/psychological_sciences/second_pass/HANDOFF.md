# psychological_sciences (PSYC): second-pass handoff

Agent: Rossen second-pass agent, conversation `0873d7ff-89d4-4212-823e-213a9930e5b8`. Coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Mode: **exterior-only** (brief 1.6). Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (reread after any compaction).

## State (2026-12-07 ~06:58Z)

- Phase: research. No revision built yet, no reviews yet.
- Asset on disk: first-pass, SHA-256 `d7ea1a71cb285196c42962bea253f90332fd42746cf13ab22402852267030909` (317,907 bytes). Exact copy: `cache/psychological_sciences/assets/r00_baseline_d7ea1a71cb28.blend`.
- Baseline render set (13 views, sp_render, 1100 px, 24 spp): `baseline_next30/`, committed in b49ebbb.
- Baseline fresh-open check: `baseline_next30/fresh_open_check.json` (80 objects, 38 meshes, no AssetRoot, no libraries, no external images, bounds x[-39.168,39.158] y[-26.95,24.614] z[0,16.09]).
- A harness permission gate hit at ~06:56Z. See `pending_shell.md` for the uncommitted files and the commands to run once the coordinator says SHELL RESUMED.

## Key measured facts so far

- **LiDAR** (Indiana statewide 3DEP QL2 2018-04-20, tile in2018_29951885_12; `tools/lidar_fetch.py`, `tools/lidar_analysis.py`; outputs in `research/lidar_*`):
  - The ground reference is z0 = 189.80 m NAVD88 (median of class-2 bands 3-15 m outside the GIS ring).
  - First-return height peaks inside the ring: about 4.2 m, 12.7 m, 16.9 m and a small 20-21 m element.
  - Zones (from the 2 m ASCII map; plan accuracy is about ±1-2 m):
    - The west wing, x≈-40..-16, y≈-4..+22, is **one storey** (4-6 m band).
    - The main block core, x≈-14..+28, y≈+2..+22, is 16-18 m (four storeys).
    - Bands along the south face of the main block (y≈-4..+2) and along its east end (x≈+30..+37) are 12-14 m. That suggests the 4th floor is set back from the south and east faces; verify with a finer map.
    - The stem, x≈-14..-4, is 16-18 m for y≈-6..+2 and 12-14 m (three storeys) for y≈-8..-22. It abuts a building roughly 10-12 m tall to the south at y≈-23..-24, probably Peirce Hall; to be verified.
    - A raised element at x≈-9..-4, y≈-1..+8 reaches 20-22 m, probably a penthouse or stair head; identity unverified.
- **OEP** (Purdue Emergency Preparedness, rev 2026-04-06):
  - Four stories plus a basement.
  - Floor 1 has two wings; floors 2-3 are one wing; floor 4 is a locked animal facility.
  - There are east and central stairwells, and the east one has a fire chimney.
  - Fire doors to Peirce on floors 2-3.
  - This fits the LiDAR: a one-storey west wing plus a 3-storey block with a setback 4th floor.
- **First-pass asset errors** seen in the baseline:
  - It has five storeys everywhere, including the one-storey west wing.
  - The roof is a uniform 15 m with a token penthouse.
  - The punched windows are generic and uniform.
  - The entry canopy sits at the south end of the stem, which LiDAR shows abuts the neighbouring building.
- **Photo evidence is thin.** There are only the two 2014 Mickrine Commons photos (door lettering; sign plus an oblique facade showing brick fields, pale projecting vertical piers or frames, pale horizontal bands and multi-light windows). Every face still needs references.

## Next steps

1. Once the shell resumes, follow `pending_shell.md`: commit, view the 2014 photos as a contact sheet, and run finer LiDAR zone sampling.
2. Exterior research, using allowed sources only:
   - Commons, including neighbours that show PSYC: Elliott Hall across Third Street, Peirce, CL50.
   - Purdue e-Archives and Purdue news/HHS pages.
   - Flickr individual pages.
   - Esri/IndianaMap imagery.
   - Write the opening schedules per face, `reference_index.json`, `coverage_matrix.md`, `viewpoint_log.json` and `discrepancy_checklist.md`.
3. Build r01:
   - Builder `modular/buildings/second_pass/build_psychological_sciences_second_pass.py` plus `_r01.py`.
   - Start from the first-pass asset and keep the interior objects, fixing or hiding them only where they cause exterior defects.
   - Add `AssetRoot` at identity and parent everything to it.
   - Reset `render.filepath` to `//`; it currently holds the string `C:\Users\Tobin\...\audit\new_psyc\interior_cutaway.png`.
   - Rebuild the exterior massing to the LiDAR zones and the facades to the evidence.
4. Render, compare, commit, then get the primary review (brief section 10 prompt).

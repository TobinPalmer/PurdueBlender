# HANDOFF: Union Club Hotel (massing_union_club_hotel_0d22460), Rossen second pass

Mode: exterior-only (brief 1.6). Rank 32. Agent conversation f249dab7-dc22-4cc3-a416-538fe7c9338c.

## State (2026-12-07 ~01:40 EST)

- Phase: baseline/research. No revision built yet.
- Baseline asset SHA-256 716e12ab4a93c0fb20659ef54577bd3fd5d25e1d380a6a35a6e27a78b975f313 (first pass, graded 8.1); exact copy in cache/massing_union_club_hotel_0d22460/assets/r00_baseline_716e12ab4a93.blend.
- Baseline fresh-open check: audit/massing_union_club_hotel_0d22460/second_pass/baseline_next30/fresh_open_check.json (28 collection objects, 27 meshes, no linked libraries, no external images, no AssetRoot; massing asset in campus world coordinates, identity placement).
- Baseline inspection facts: Asset collection objects are all unparented; extra scene collection "Collection" holds the stock Camera/Cube/Light; no brush datablocks or libraries load in Blender 5.2.3 (the brush path string is a stale asset weak reference, to be confirmed gone after the first save).
- Interior (provisional): none. The main mesh is the GIS footprint extruded as a closed-top shell; no slabs or rooms.

## Harness permission prompts

Some tool actions hit a permission-prompt timeout (no user present) and were NOT retried, per the harness rule:
- baseline 13-view sp_render of the first-pass asset (01:31 EST)
- writing a contact-sheet helper script in the cache folder
- writing a Commons research helper script in audit/.../second_pass/tools/

## Key findings so far

- Marriott photo MARR-EXT-01 (camera south-east of the porte-cochere looking north-west along Grant Street, sunset glow on the left/west) and the Esri aerial put the 2020 porte-cochere at the SOUTH-EAST arm of the GIS footprint (the arm that reaches the Grant Street curb), with the crenellated brick tower and full-height limestone oriel bay just north of it and the long 3-storey + dormer wing receding north. The first-pass model puts the porte-cochere at the north-east end, which appears to be wrong (to be verified with more evidence).

## Next steps

1. Gather more exterior references (Commons DD 2012 set, Flickr, hotel/HKS/contractor pages, Purdue News 2020, e-Archives).
2. LiDAR roof segmentation and high-zoom aerial for the roof plan.
3. Write research files (reference_index.json, coverage_matrix.md, viewpoint_log.json, discrepancy_checklist.md), commit.
4. Build r01.

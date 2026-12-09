# revision_r03 — fixes for review_r02 findings

- R02-F01 (kitchen sink drainboard legs floating): outer legs extended to the drainboard underside with flange sockets; inner legs under the basin; lower stringers. See renders_interior/int_22_kitchen_sink_legs_macro.png.
- R02-F02 (missing/discontinuous baseboard + crown): new millwork pass (`add_missing_millwork`) emits baseboard and crown on every remaining PlasterWall/LibraryWall/ChapterWall run (bedroom exterior/end walls, 2F/3F South Lounge, Chapter Room, Great Room fireplace crown, corridors), stopping only at door/cased-opening casings, tiled baths/kitchen and the fireplace. Renders int_18, int_19, int_20, int_24, int_25.
- R02-F03 (blocky detergent jugs; sofa rear slab): jugs rebuilt as tapered bodies with shoulder, neck, ribbed cap and loop handle (int_21); sofa rear rail is a rounded roll over a lowered slab (int_23).
- Audit re-run: SAT 4 mm / 6 mm sameN = 0 in all three categories, containment 0/0/0, glazing 92/92 unblocked, contract OK (metadata.json).

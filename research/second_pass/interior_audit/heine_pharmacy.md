# Interior audit: Heine Pharmacy (RHPH)

**Grade: C-.** Footprint, orientation and the floor 1 program are recognisably right. Vertical circulation has real errors, and floors 2-5 are generic partitions that do not follow the plans.

## What was compared
- Modern plan in the repo: references/RHPH_first_floor_plan.jpg (RHPH-1.dgn, 2018). Floor 1 only.
- Drive sheets for the rest: basement, ground, floors 1, 2, 4, 5 (dated linework, 1986 to 1991 where legible). No floor 3 sheet. Upper-floor findings are therefore against old drawings and current room use is unverified.
- Model: heine_pharmacy.blend cut at z = 1.6, 5.3, 9.0, 12.8, 16.3 m and rotated to match the 2018 plan. Builder script read for stair and elevator intent.
- Distances are read by eye, about +/- 3 m.

## What is right
- Main wing, angled wing and auditorium fan on floor 1 match the plan closely.
- Stairs 1S01, 1S03 and 1S04 are near their drawn positions.
- Floor 1 has the curved auditorium 172, the central corridor ring, the entrance lobby and rows of perimeter rooms.
- Concave curved wall on floors 4 and 5 matches the sheets.

## Critical
1. **Elevator 1E02 is about 30 m from where it is drawn.** Plan: beside rooms 130/130A at the junction with the auditorium. Model: at the far end of the central block, about where stair 1S02 belongs.
2. **Stair 1S02 / xS02 is missing.** Plans show paired stairs 1S02 and 1S03 flanking the inner lobby 1H09, and 2S02/2S03 and 4S02/4S03 above. The script builds only 1S01, 1S03, 1S04.
3. **Floor 2 is missing the large south area.** The floor 2 sheet shows rooms 271-275 (272 is very large, with stairs 2S05/2S06) over the auditorium wing, out to a convex curved wall. The model stops at a concave wall there on floors 2 and 3 and treats the auditorium wing as one storey. Massing should be checked against an aerial or photos before deciding which is current.
4. **No ground floor or basement.** Sheets show a full ground floor (G010-G059, corridor GH01, stairs GS01/03/04, elevators GE01/02) and a basement. The model starts at floor 1.

## Major
5. Elevator 1E01 is about 5 m off.
6. Central block, floor 1: lab 123 should run the full length, with corridor 199Q behind it and rooms 103, 105A, 105B, 107 on the other side. The model has no 199Q corridor and splits the block with a different layout, including a restroom cluster not drawn there.
7. Curved pharmacy counter in 118 did not show in the 1.6 m cut; room 112/112A-E suite is not subdivided as drawn.
8. Rooms 156 and 156B-J (a dense suite in the angled wing), 124A-E, 104-108B: replaced by a few equal bays.
9. Floors 2, 4, 5: the central spine corridor (299Q/499Q/599Q) is absent, and perimeter room suites (204A-C, 224A-D, 406-412, 502-506D) are replaced by equal bays.
10. Floor 4 end labs 416 and 418 are much shallower in the model; floor 5 labs 503, 527, 530 and 541 are cut into generic rooms.

## Not checked
- Floor 3 (no sheet). Seat counts, finishes, furniture. Exterior.

## Fix order
Move 1E02 and 1E01; add stair S02; settle the floor 2/3 south massing; lay out the spine corridor and central block; subdivide suites; add ground floor.

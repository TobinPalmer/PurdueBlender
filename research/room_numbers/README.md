# Interior room numbers

`apply_room_numbers.py` places `RoomNo_<floor>_<number>` text objects in a building file from a JSON spec
(plan pixel coordinates plus control points that map them to model metres):

    blender -b --factory-startup --disable-autoexec <building>.blend --python apply_room_numbers.py -- <spec>.json report.json out.blend

Each `<building_id>.json` here is the data used for `modular/buildings/<building_id>.blend`.
Only numbers that could be read with confidence on a committed floor plan are included.

## Label store: never lose a number

- `labels.csv` is the master copy of every label placed so far (13 buildings): building, floor, room,
  model position (x, y, z in metres), text size, plan sheet and the commit that added it. Do not delete rows.
  Add rows when new buildings are labelled.
- `<building_id>.json` ties the same numbers to positions on the plan sheet, so they can be re-added after a remodel.

Labels pulled while the interior is remodelled (failed the plan check on 2027-01-01), still waiting (256 labels):
massing_yue_kong_pao_hall_a3cb766, massing_matthews_hall_mthw_9326885, heine_pharmacy,
native_american_educational_and_cultural_center_nacc, peirce_hall.
Re-added on 2027-01-02 after rebuilds: lawson_hall, walc, hovde_hall, potter_engineering,
wetherill_laboratory_of_chemistry. Also labelled: stanley_coulter_hall, american_railway_building, stewart_center
(Stewart was rebuilt after labelling and has not been re-checked room by room).

## Re-adding after a building is fixed and passes the plan check

    cd research/room_numbers
    blender -b --factory-startup --disable-autoexec ../../modular/buildings/<id>.blend \
      --python apply_room_numbers.py -- <id>.json /tmp/report.json /tmp/<id>.blend
    python3 compare_restore.py <id> /tmp/report.json

Then compare each labelled floor with its plan sheet before copying `/tmp/<id>.blend` over the building file.
If the remodel shifted the interior or changed floor heights, update `control` or `z` in `<id>.json` first.
Remove the building from the pulled list above once its labels are back.

To pull labels from a building (they must already be in `labels.csv`):

    blender -b --factory-startup --disable-autoexec <bld>.blend --python pull_room_numbers.py -- out.blend

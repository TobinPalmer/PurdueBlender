# Interior room numbers

`apply_room_numbers.py` places `RoomNo_<floor>_<number>` text objects in a building file from a JSON spec
(plan pixel coordinates plus control points that map them to model metres):

    blender -b --factory-startup --disable-autoexec <building>.blend --python apply_room_numbers.py -- <spec>.json report.json out.blend

Each `<building_id>.json` here is the data used for `modular/buildings/<building_id>.blend`.
Only numbers that could be read with confidence on a committed floor plan are included.

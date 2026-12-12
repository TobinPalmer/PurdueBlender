# Moosehead Lounge revision r01

Asset: `modular/buildings/massing_the_moosehead_lounge_f81529e.blend`  
SHA-256: `08ef4266b2e4855a2dc61f63e077969a793dce27f3687c3e06c6418d63b5c147`

The revision reconstructs the main gabled house, low east wing, west porch, roof dormers, estimated windows and three-unit residential program. It uses campus coordinates and retains the manifest scene and collection names. `build.py` regenerates the saved asset with Windows Blender 5.3.1. `verify.py` reopens it and checks the exported collection, minimum Z, and image dependencies. Reopen result: 294 objects, minimum Z 0, maximum Z 8.5 m. The two PNGs are generated from the saved geometry, with the upper floor and roofs hidden for the interior cutaway.

Evidence: existing `../reference_index.json` and `research/second_pass/buildings/massing_the_moosehead_lounge_f81529e/` dossier. S01/S02 support roof orientation and LiDAR-derived approximate roof heights; S12/S13 identify the historic house and three-unit program; S14/S15 are neighboring rental comparables, not photographs of this building. Windows, siding, interior plan, and furniture are estimates where sources are obscured or unavailable.

Limitations requiring independent review: the structural outline is approximated as main and wing rectangles, not the exact OSM ring; porch and stairs extend beyond that outline. The south upper windows are applied over the gable face rather than cut through it. Interior circulation and exact room locations are schematic, basement omitted, and glazing does not establish every real-world opening. The furnished rooms are not an as-built plan. The additional cardinal elevations, northeast and roof PNGs were rendered after reopening the asset with `views.py`. Navigability and source-matched comparison remain unverified. The east upper door landing and porch steps were subsequently added and all views rerendered. No independent score or acceptance is claimed.

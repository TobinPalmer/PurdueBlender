# Campus interaction index

[interactions.json](interactions.json) indexes the 240 building libraries by repository path and SHA-256. An empty list means no matching objects were found. Many buildings combine glazing, handles and doors into shared meshes. Never infer accessibility from an empty list.

## Import contract

* Only entries with an `id` are authored targets. Resolve the library path and object name against the recorded digest. Preserve the stable ID when renaming meshes. Prefix it with your instance ID if you spawn a building twice.
* `candidate` is an editor hint based on the name and dimensions. It has no action, pivot guarantee or persistent identity. Inspect it before splitting a mesh or creating a collider.
* Bounds are source-object bounding boxes transformed into the standalone Blender scene, in metres, as minimum XYZ followed by maximum XYZ. Pivots use the same space. Apply the actual campus collection instance transform and collection offset exactly once. Some libraries already use campus coordinates.
* In Blender, export glTF with custom properties enabled. Read `campus_id`, `campus_role` and `campus_action` from node extras. Keep an interactive mesh separate during batching and retain its origin. The index stores these keys without the `campus_` prefix.
* For `swing`, rotate the closed node around its own origin by the signed `campus_open_deg` about local `campus_axis` (Blender Z). Convert axes according to your importer. Keep the collider on the rotating leaf. The angle is a suggested gameplay limit. For `inspect` and `chime`, provide UI or audio in the game. No runtime, audio files, collision meshes or navigation mesh are included.

## Rebuild and test

From a checkout with LFS assets hydrated, run the following with Blender 5.3. The catalog reuses unchanged file hashes. Pass `-- --refresh` after changing classification rules. All test edits are in memory. The glTF smoke test exports only authored meshes in temporary files with Blender coordinates and without materials.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/game/catalog.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/game/check_export.py
for hall in purdue_memorial_union walc krannert_building; do
  blender -b --factory-startup --disable-autoexec modular/buildings/$hall.blend --python-exit-code 1 -P scripts/game/check_doors.py
done
```

The Union south entrance and WALC east entrance each have four hinged leaves. The Krannert north entrance has two. The test samples the base mesh against nearby static meshes and the other leaves every two degrees through 80°, then casts three threshold rays per leaf in both end states. It does not simulate a player capsule, evaluated bevels or clearance beyond the immediate doorway.

## Basketball

The CoRec has 16 `basketball_hoop` nodes. For the `score` action, the origin marks the rim center. Detect a downward crossing of the rim plane inside the opening and debounce until the ball exits. Allow for ball radius. The inner rim radius is about 0.229 m. Use segmented colliders around the ring and exclude the cord net from rigid collision. A convex hull around the entire object would close the opening. Scoring logic is up to the game.

Run this geometry check with Blender. It samples 32 directions per rim and downward paths through the center, 6 cm and 12 cm radii.

```sh
blender -b --factory-startup --disable-autoexec modular/buildings/france_a_c_rdova_recreational_sports_center_ae69df0.blend --python-exit-code 1 -P scripts/game/check_hoops.py
```

## Store checkout

The University Book Store has three register screens with the `checkout` action. Use the screen bounds for targeting and the ID to open a shop UI. Inventory, prices and checkout logic belong in the game. Each drinkware rack is one inspectable object.

## Beering Hall seats

The 130 `sit` targets follow [Purdue’s BRNG 2280 chart](https://www.purdue.edu/registrar/faculty-staff/scheduling/seating-charts/brng-2280/). Each chair origin is the center of the cushion surface. In Blender coordinates the seated character faces the chair’s local negative X axis with Z up. Read the node rotation from the exported scene. The JSON bounds alone do not encode this rotation. Apply your character’s pelvis offset and check clearance before transitioning into a seated pose.

```sh
blender -b --factory-startup --disable-autoexec modular/buildings/beering_hall.blend --python-exit-code 1 -P scripts/game/check_seats.py
```

## Lawson Hall directories

The two Kurz lobby screens have the `directory` action. Use the tagged display bounds to open a campus map. The screen graphics are placeholders for an in-game UI.

## Krannert lab

The 24 keyboards are individual `use_terminal` targets. Use each ID to launch an in-game computer UI. The chart graphics are static.

## Slayter stage

The grand piano has 88 `play_note` targets. Use the integer `campus_midi_note` in glTF extras or `midi_note` in the index. Notes range from 21 to 108. Map press and release to note-on and note-off in the game. Raycast against individual keys, since neighboring world-space bounding boxes overlap along the rotated keyboard. No sound bank is bundled.

```sh
blender -b --factory-startup --disable-autoexec modular/buildings/slayter_center_for_performing_arts_f45259b.blend --python-exit-code 1 -P scripts/game/check_piano.py
```

## Union Club Hotel

The 185 bedside shades have individual `toggle_light` IDs. Use an instance-specific emissive material or light per target. Editing a shared material globally would affect other rooms. The Carrara reception desk is a `check_in` target. The game supplies state, lighting behavior and dialogue. Identifiers are asset IDs, not actual room numbers.

```sh
blender -b --factory-startup --disable-autoexec modular/buildings/massing_union_club_hotel_0d22460.blend --python-exit-code 1 -P scripts/game/check_lamps.py
```

## Full game readiness

The main table uses the last [runtime test snapshot](readiness.json), matched to the exact Blender file. Visual grades and game readiness are independent.

* **Partial** counts authored targets and matching local surface points that passed picking, reach and action tests. Surface points are prototype data on batched meshes. Counts describe the tested workspace and do not imply that local prototype files ship with the library.
* **No targets** means the test found no authored actions or matching surface points. **Stale surfaces** means the local surface map belongs to another asset revision and was excluded.
* **Untested** means there is no snapshot. **Retest required** means the asset changed since testing.
* **Full** would require a verified playable build, including entry and exit, player collision, navigation between accessible rooms and levels, intended interactions, and performance in the campus scene. These standalone checks cannot award full readiness.

With the local interaction prototype installed, run `node scripts/game/check_runtime.mjs > runtime.tmp` from the repository root. After success, replace `game/readiness.json` with the output and run `python3 scripts/update_readme_10_of_10.py`. The test takes an optional surface directory followed by optional building file stems for targeted checks. Only a complete run should replace the whole snapshot. A negative hash test runs even on buildings without targets. The synthetic picking tests do not verify actual sightlines, mesh collisions, audio, or a playable character.

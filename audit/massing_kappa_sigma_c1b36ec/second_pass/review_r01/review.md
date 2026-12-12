# Independent review r01 — Kappa Sigma / 308 North Street

Exact asset SHA-256 before and after review: `8d098b5e252d2c18750acb3a4779b523aca11b51339f6f36b1c9a17759e3564f`. Exterior **5.8/10**, interior **2.4/10**, overall **2.4/10** (lower of the two). Neither meets the requested 7.0 target; `accepted` is reserved for 10/10 on both.

The south facade is recognizably composed of brick gables, a pair of chimney breasts, a terrace, and an eastern half-timbered wing. However, compare `hero_southwest.png`, `hero_southeast.png`, and `entrance.png` with `../sources/308north_exterior_02_south_elevated.jpg` and `../sources/308north_exterior_05_portal_terrace_closeup.jpg`: the five-light ground-floor windows are flat rectangular assemblies rather than segmental arches; the portal, masonry, dormers and sash have limited detail. The roof view shows conspicuous simplified intersection geometry; the dossier describes clipped and hipped ends not faithfully resolved here. Rear openings and alley details remain incompletely documented, so they are not treated as verified.

Compare `interior_billiards.png`, `interior_dining.png`, `interior_library.png` and `cutaway.png` against `../sources/308north_interior_01_dining_hall_north_windows.jpg`, `...07_billiards_arched_window.jpg`, `...08_knotty_pine_library.jpg`, and `...09_vaulted_theatre_south.jpg`. The rooms contain sparse block furniture, plain walls and opaque windows; the dining ceiling and wood trim, billiard-room arched window and wainscot, and library's full-height pine paneling are absent. The photographed theatre vault is absent. Upper residential partitions, baths, and complete connected stairs are not demonstrated by the saved geometry. Exact private room partitions and enclosed stair geometry remain estimates in the dossier, not established facts. The basement is intentionally omitted owing to lack of evidence.

Priority fixes: form the intersecting and hipped roof geometry; reconstruct the segmental windows, portal and facade details against photographs; model the photographed common spaces and theatre vault with their real finishes and furniture; add coherent residential partitions, bathrooms and connected stairs, marking unsupported layouts as estimated. Replace opaque glazing with credible assemblies.

Reproduce from repository root in WSL (Windows Blender 5.3; no save):

```sh
B='/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe'
D="$PWD/audit/massing_kappa_sigma_c1b36ec/second_pass/review_r01"
"$B" --background --factory-startup "$(wslpath -w "$PWD/modular/buildings/massing_kappa_sigma_c1b36ec.blend")" --python "$(wslpath -w "$D/render.py")"
python3 "$D/evaluate.py"
sha256sum modular/buildings/massing_kappa_sigma_c1b36ec.blend
```

The render script adds temporary lights for interiors and hides high geometry for the cutaway in memory only. These are inspection aids, not asset changes. The evaluator records subjective visual judgments and checks the exact asset hash; it does not automatically infer fidelity. `reopen.json` records the expected collection, 1233 objects, no linked libraries and no unpacked external images. No master or alignment inspection was performed.

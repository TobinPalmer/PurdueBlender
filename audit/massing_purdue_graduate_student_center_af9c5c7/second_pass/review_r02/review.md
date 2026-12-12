# Purdue Graduate Student Center r02 independent review

Purdue Graduate Student Center r02 scores **8.42/10 exterior** and **5.70/10 interior**. Both remain below 10/10. The latest revision defines the major above-grade rooms and some of their furnishings. Purdue’s public room photographs show substantial missing fit-out and a Basement Study Area that the saved model omits.

I independently reopened exact SHA-256 `1a600677440b18174a498e7fe7dc8e0cb49789cffd761aba67d3e6a4ce33f25a` in Blender 5.3.0. The expected scene, collection and local identity root passed. All 49 active meshes have materials and the file has no external libraries or unpacked images. All 24 exterior mesh, UV and material fingerprints and the local bounds match the independently reopened r01. Six retained wall-base reference vertices are within 0.027 m of the Purdue FID 526 source, and the street return retains the prior photo-supported adjustment. [Fresh reopen](reopen.json) · [r01 reopen](baseline_reopen.json) · [Scored evaluator](evaluate.py) · [Result](result.json)

## Exterior

| Criterion | Maximum | Awarded | Finding |
| --- | ---: | ---: | --- |
| Windows and openings | 3.00 | 2.61 | Street-facing double doors, two-by-four frame grid, slim sidelight, corner glass and second-bay narrow windows read like the sources. Close modern South openings and the exact Northwest transition remain less certain. |
| Signature architecture | 2.50 | 2.17 | The piers, continuous brick fascia, sign, benches and planters convey the frontage well. The four graphic words and intervening photos documented in the storefront disappear behind the dark glass in the exact close view. Three more shared plaza bays continue beyond the supplied model. |
| Proportions and roof | 2.00 | 1.87 | The recessed façade and low, flat form match the source family. Garage-edge surfaces, membrane and parapet junctions remain estimates. The standard exact-file top camera clips two extremities, so the comparison uses the complete r01 top render after verifying that the roof and exterior meshes match. |
| Materials and colour | 1.50 | 1.04 | The three-part masonry detailing and bronze frames are legible. The model reads brighter and redder with more conspicuous pale joints than the close source. Dark glazing makes the graphics illegible. |
| Whole-building consistency | 1.00 | 0.73 | The rendered cardinals are coherent within the assigned shell. The shared site arcade continues beyond it, and close South and garage-side evidence remains scarce. |

[Exterior comparisons](exterior_comparison.jpg) · [Purdue wide frontage](https://www.purdue.edu/academics/ogsps/wp-content/uploads/2025/09/PGSC-Main-Photo.jpg) · [Purdue close frontage](https://www.purdue.edu/academics/ogsps/wp-content/uploads/2025/08/pgsc.jpg) · [CSO site plan source](https://www.csoarchitects.com/projects/wang-hall-purdue-university)

## Interior

| Criterion | Maximum | Awarded | Finding |
| --- | ---: | ---: | --- |
| Floor levels, slabs and stairs | 3.00 | 1.80 | Nine ground-floor probes hit the slab at +0.030 m. The arcade control stays outside the slab. The published Basement Study Area and its access stair are absent. |
| Evidence-based layout | 3.00 | 1.74 | The named rooms and reception can be identified. The cutaway shows extensive unmodeled circulation area, and there is no detailed present-day floor plan for checking the modeled room positions. The sampled lobby-to-boardroom alignment hits the partition behind the lobby-side opening. |
| Signature interior | 2.00 | 1.15 | The reception desk and pendants, conference tables, lounge benches and kitchen cabinets articulate major uses. The documented lounge seating and equipment, kitchen vending and appliances, and Room 108 whiteboard/monitor are absent or substantially simplified. |
| Materials, ceilings and glazing | 2.00 | 1.01 | Many exact room renders have flat pale floors, walls and ceilings. The official photos show distinct carpets, visible troffers and ceiling grids, painted accents, framed art and wood-framed seating. |

[Interior comparisons](interior_comparison.jpg) · [Official Purdue room photos and descriptions](https://www.purdue.edu/academics/ogsps/current-graduate-student-resources/purdue-graduate-student-center-pgsc/) · [Source image index](sources/interior_source_index.json) · [Exact ground-floor cutaway](detail/interior_cutaway.jpg)

Reference coverage and unresolved discrepancy gates remain open.

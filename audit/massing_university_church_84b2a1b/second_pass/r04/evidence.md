# University Church second pass, r04

The asset `massing_university_church_84b2a1b.blend` has SHA-256 `63dd0cb91811c089fac5549087f9daa2f2c56b518c7ed0a944eb7eb0cdc3a81b`. The rebuild takes baseline SHA-256 `7e0e88769d49aa3524206ae9bf498a73ef6e45e35df9a78996ae9b101b6c8fd9`. Its origin, existing collection ID and campus placement are preserved. The builder takes baseline, output, repository and report paths. It uses the repository's `scripts/second_pass/sp_kit.py`. The render script takes an output directory followed by selected view names.

## Exterior evidence

- The exterior uses Purdue FID 797 points at centimeter precision. The source dossier's 2018 Indiana 3DEP roof/eave/steeple dimensions drive the nave, chancel, connector, east wing and steeple. The saved asset reaches 33.62 m at the Latin cross. [Purdue Campus archive](https://collections.lib.purdue.edu/campus/buildings/464), [Indiana Geographic Information Office](https://gisdata.in.gov/)
- The 1959 south portico reproduces four round columns, seven projecting risers, three transomed entrances, three gallery windows, centered lattice oculus and the raised center portal urn. The nave flank uses five tall arched windows west and three east. [2013 Bohao Zhao daylight exterior](https://commons.wikimedia.org/wiki/File:University_Church_-_panoramio.jpg), [2023 Dave Wegiel exterior](https://pinolaphoto.com/2024/01/28/university-church-west-lafayette-indiana-2/)
- The six-bay courtyard loggia and the east Palladian group now include their distinct limestone trim, recessed sash, and corresponding wing roofs. Some rear upper openings rely on the research dossier's documented estimates. [Purdue University Archives](https://collections.lib.purdue.edu/campus/buildings/464), [Purdue Emergency Preparedness floor plan](https://www.purdue.edu/operations/emergency-preparedness/uc/)

## Interior evidence

- The UC 114 first-floor seating layout includes 18 full fifteen-seat rows, three stations in Row A, five wheelchair spaces and a cross aisle. The build report records 273 fixed chairs and the technical report lists the first-floor, gallery and east-wing collections. [Purdue Registrar UC114](https://www.purdue.edu/registrar/faculty-staff/scheduling/seating-charts/uc-114/)
- The modeled sanctuary includes a barrel vault, eight two-tier chandeliers, gallery, raised chancel, organ louvers, paneled reredos and modern AV screen. The public current chart confirms seat locations. Historic photos establish the architectural form. Modern upholstery, fixtures and fit-out appearance remain source-constrained estimates. [1962 Purdue Debris](https://earchives.lib.purdue.edu/digital/collection/debris/id/38635), [Purdue Registrar UC114](https://www.purdue.edu/registrar/faculty-staff/scheduling/seating-charts/uc-114/)
- The documented first-floor narthex, northeast connector and fireside parlor, East Wing corridor, and former chapel are represented. Private east-wing F2 room arrangement and furnishings are estimated. The scope excludes below-grade geometry. [Purdue Emergency Preparedness building and maps](https://www.purdue.edu/operations/emergency-preparedness/uc/)

## Fresh-open validation

Blender 5.3 reopened the exact hash with 92 mesh objects, identity AssetRoot, zero nonmanifold edges in all five primary wall shells, zero unmanaged external images or libraries, and Z bounds from 0.00 to 33.62 m. Exact render views and `fresh_open.json` are under `final/`. The report establishes technical integrity. An independent reviewer determines visual scores.

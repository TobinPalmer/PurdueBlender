# Tarkington Hall · solo revision 6

**Provisional exterior 9.72/10 · interior 9.58/10.** The previous [solo assessment](../../../five/130.md) was 8.8 and 8.65. This is a builder assessment. Independent acceptance remains pending.

[Saved building](../../../../modular/buildings/tarkington_hall.blend) · [Sources and uncertainties](references.md) · [Score breakdown](solo.json) · [Blender checks and camera poses](probe.json) · [Circulation samples](paths.json)

Blender 5.3.1 reopened SHA-256 `22276da6d9926a374c547af5476e4dce1de110495991a556a92534c7e2b1a69a` with automatic scripts disabled. The local Asset_tarkington_hall collection has 1,635 objects and 1,320 meshes. The checks found no invalid meshes, linked libraries or unpacked file images. The root transform is identity and the minimum height is zero.

## Exterior

The previous tall core obscured the H-plan. The rebuilt low commons has a 5.69 m cornice between two stepped wings with parapets at 10.15 m. Both courts are open. Seven glazed lounge bays sit behind eight projecting fins. Six glazed stair towers, four links, the Wiley connection and a stepped receiving area now have distinct elevations. Three imagery dates informed the central screen, mechanical equipment and two longitudinal ducts. The south service doors, east end window pair and enclosed courtyard openings remain inferred.

[North lounge](03.jpg) · [Entrance](04.jpg) · [Receiving](07.jpg) · [Lettering](25.jpg) · [Roof detail](38.jpg)

![Exterior contact sheet](Exterior.jpg)

## Residence and circulation

The three complete above-grade residential floors contain 264 doubles, 18 singles and two triples, totaling 552 beds. Counts describe the model only. The partially buried fourth level is shown in section above the campus grade limit. Its missing below-grade volume and beds prevent a complete capacity match. The original illustrative dorm groups were replaced by per-bay layouts. The lounge, lobby, games and pizza furniture were repositioned and detailed.

The first clearance pass exposed a pinch point at the northern offsets. After widening the turns and removing a duplicate partition, all 594 sampled rays cleared. The test covers 66 straight segments at three heights and three lateral offsets. It checks the two main corridors, turns, stair approaches and link passages. It does not establish accessibility, stair compliance or clearance through every room.

[Double](10.jpg) · [Upper landing](14.jpg) · [North transition](42.jpg) · [Triple](44.jpg) · [Single](45.jpg)

![Residence contact sheet](Residence.jpg)

## Commons

The central area includes reception, mail, dining, laundry, kitchenette, linens, music, study and recreation. The exact internal partitions, kitchen arrangement and location of the computer lab are interpretations. The pavilion includes study and computer space. The service and staff areas are incomplete.

[Laundry](16.jpg) · [Pizza counter](17.jpg) · [Recreation](18.jpg) · [Piano](20.jpg) · [Kitchenette](28.jpg)

![Commons contact sheet](Commons.jpg)

## Reproduction

Use the original Tarkington library from commit 704f74b, with SHA-256 `45711cc614e98cdf61b9984d68838609938f7e9d85b7e7a2a5cc9b57f0270e04`. In Blender 5.3 background mode with factory settings and automatic scripts disabled, run [build.py](build.py) with the original and candidate paths after the double dash. The script uses the shared helpers at this commit. It writes the candidate and camera list side by side.

Run [paths.py](paths.py) and [review.py](review.py) in separate fresh Blender processes with the candidate path after the double dash. For this gallery the review used the optional --optix flag before the path, 12 samples and 960 × 640 pixels. Ground, cameras and review lights are temporary. Use [gallery.py](gallery.py) with the render directory and Pillow to export the JPEGs, then [assess.py](assess.py) to check hashes and total the [manual findings](criteria.json). Rebuilding may produce a different binary hash. New bytes require a new review.

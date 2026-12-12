# Yue-Kong Pao Hall r04

Rank 40. The frozen staged asset SHA-256 is `57ac9e572c0a8450ec638e731befa0e4e065e903633111ab82e124dd57fb6042`. The pinned first-pass asset is `b7b9c7be7abad3ad2c25588b299330ff721d81bcb47ced1ed2aa6c7d6e04378d`. The asset root is at identity. All geometry stays in the existing project campus coordinate frame.

## Exterior

- Built the previously staged r02 façade and roof reconstruction. It uses the measured south arc, seven tall plaza bays, recessed side fenestration, glazed stair towers, LiDAR-derived theatre and mechanical volumes, and the northern canopy and loading block. The rebuilt masonry shells have hollow interiors, and daylight openings admit light to the new occupied rooms. The SE blind niches retain their masonry backing. [Purdue Theatre facilities plans and exterior photos](https://www.cla.purdue.edu/theatre/documents/PurdueTheatreFacilities.pdf)
- The north and northeast elevations rely more heavily on plan, aerial, and LiDAR evidence than the photographed south and southwest façades. The exact roof fitting sizes, some rear enclosure details, and concealed surface finishes are estimated.

## Interior

- The three occupied floor finishes sit at 0.12, 5.49, and 10.36 m, with the first finish raised 0.12 m above the project ground datum to give the floor assembly thickness. The second-floor structure opens over the concourse, Hansen stage and auditorium, Mallett, scene shop, paired movement studios, and stair towers. The third floor remains in the main band and opens over the fly tower. The basement, orchestra pit, and trap rooms are below the modeled ground datum and are omitted. [Purdue Theatre facilities plans and sections](https://www.cla.purdue.edu/theatre/documents/PurdueTheatreFacilities.pdf)
- Built the curving south concourse, central two-stage stair, balcony guards, galleries on the documented room plan, Mennen Lobby and ticket counter, and the blue Mallett entrance with a curved soffit and white oculus. Gallery furniture and the Pao bust are stylized placeholders. [Rueff Galleries floor-plan page](https://www.cla.purdue.edu/academic/rueffschool/rueffgalleries/Requests/index.html) · [Purdue Theatre facilities photography](https://www.cla.purdue.edu/theatre/documents/PurdueTheatreFacilities.pdf)
- The Hansen room includes radial and tiered seating, side loges, an open proscenium, the glazed booth, overhead lighting galleries, fly platforms, and the tall maple stage door. The public seating diagram depicts 287 individual chair symbols in the modeled arrangement. Purdue separately gives a room capacity of 300. Mallett uses a single 120-seat thrust configuration within Purdue's published flexible range, with a perimeter technical gallery and overhead tension grid. [Purdue Theatre seating and venue descriptions](https://cla.purdue.edu/academic/rueffschool/theatre/visit/index.html) · [Purdue Theatre technical sections and photographs](https://www.cla.purdue.edu/theatre/documents/PurdueTheatreFacilities.pdf)
- The Mallett theatre and scene shop remain continuous where the modeled main and northeast shell volumes join. Academic rooms include examples of studio, classroom, production, dance, and weaving fit-out. Private room dimensions, individual fittings, theatre lighting hardware, upper equipment routing, and spaces hidden in the public drawing set remain approximate or incomplete.

## Verification

Blender 5.3 reopened the frozen asset with 176 meshes and an identity root. The five audited masonry shells each have zero non-manifold edges. Rays through both room junctions pass unobstructed at 2.10 m and 7.45 m. There are no mesh vertices below project grade, no linked libraries or external images, and no interior mesh vertices more than 75 mm outside the exterior plan envelope. See `final/fresh_open.json` and the exact-hash renders in the same directory.

The three `*_r04.py` builder files reproduce the staged revision using the SHA-pinned first-pass asset and the existing `scripts/second_pass/sp_kit.py`. The main builder takes the baseline path, output path, repository path, and report path after Blender's `--` separator.

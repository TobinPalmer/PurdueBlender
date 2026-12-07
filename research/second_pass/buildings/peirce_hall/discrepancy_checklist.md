# Peirce Hall: discrepancy checklist (first pass r00 vs evidence)

Base asset: `modular/buildings/peirce_hall.blend` sha256 2bdd1fd2981f989e0ced79d11f84dff0b450181f70076812cd6c909a2c3fd509 (first pass, 8.8).
Status column is filled per revision (r01 = first second-pass revision).

| # | first-pass state | evidence | correction | status |
|---|---|---|---|---|
| D1 | P1 bay facade (3x3 groups, blind middle panels) placed on the **north** face | P1 is the **west** face (PSYC left, CL50 right) | west face rebuilt from P1; north face rebuilt from PS-SIGN / SC-SV | r01 |
| D2 | north canopy entry with steps | no source | removed; only the PS-SIGN door with white louvre (north-west segment) kept | r01 |
| D3 | generic windows on every face including the PSYC party-wall zone | GIS/LiDAR: connector abuts x -4.67..4.67 | connector zone blank; other faces per findings | r01 |
| D4 | SW low zone built at full height inside one closed GIS envelope | LiDAR: L-shaped low zone at about 3.1 m (3.5 m south edge); P1: louvre screen | one-storey louvre enclosure; main south wall, projection, wing modelled separately | r01 |
| D5 | coping 11.55 m, max 12.215 m | LiDAR roof 10.81-10.85, coping 11.35-11.45 | roof 10.81, coping top 11.40 | r01 |
| D6 | roof units at unverified positions | LiDAR max-z cells + aerial | units at the LiDAR positions and heights | r01 |
| D7 | windows: generic 2-light units with central mullion and transom | P1: ground double-hung (3x2 upper lights), top 6-over-6, white frames | new window types per row | r01 |
| D8 | belt courses (6 objects) | P1 shows no belt course; pale base course and coping only | belt courses removed; base course and coping kept | r01 |
| D9 | materials "Peirce \|" shared with the interior | exterior needs its own brick/limestone/frames | new "Peirce2" exterior materials; interior materials untouched | r01 |
| D10 | third-floor mural panels at y -6.24..-6.12 sit inside the new notch-wall thickness | aerial shows windows on that wall | mural moved north out of the wall; blinds closed in the windows in front of it (logged) | r01 |
| D11 | interior floor plates span the whole GIS footprint (would float over the low zone) | LiDAR massing | plates reshaped to the new inner outline (logged) | r01 |
| D12 | PSYC-V2 photo filed as a PSYC view | it shows Peirce from the NW | reinterpreted in this dossier only (PSYC dossier not touched) | noted |
| D13 | `scene.render.filepath` = Tobin's absolute audit path | portability | reset to `//` | r01 |
| D14 | east areaway (LiDAR depression) not represented | LiDAR | terrain outside the asset; not modelled (noted) | open (out of scope) |

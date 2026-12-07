# Union Club Hotel: second-pass build plan (r01)

Building `massing_union_club_hotel_0d22460`, README rank 32. Mode: **exterior-only** (brief §1.6).
Builder: [build_massing_union_club_hotel_0d22460_second_pass.py](../../../modular/buildings/build_massing_union_club_hotel_0d22460_second_pass.py)
with the parts in `modular/buildings/second_pass/build_massing_union_club_hotel_0d22460_{lib,partA,partB,partC}.py`.

## Frame
- Geometry is authored in research-local metres: x east, y north, z = 0 at grade. Local (0, 0) is the SW corner of the GIS ring's bounding box.
- The builder moves every new mesh into the asset's campus frame with a translation of (235.802, -284.826, 0). This is the same frame as the first-pass asset, and AssetRoot stays at identity.
- The first-pass footprint object `Union Club Hotel` (GIS_FID 663) is kept with its name, transform and properties. Its mesh becomes a 0.25 m slab under grade, built from the GIS ring.

## Evidence key
| Tag | Meaning |
|---|---|
| **M** | Measured: GIS ring, LiDAR heights (`research/second_pass/buildings/<id>/lidar_roof_heights.json`, grade-corrected) |
| **P** | Photo-read: positions and counts read from the reference photos (MARR-EXT-01/02, CDG-EXT-01, Shiel, DD33), scaled from measured spans |
| **E** | Estimated: no direct evidence; typical of the building or repeated from a neighbouring face |

## Masses and heights
| Mass | Footprint (local) | Walls / eave | Roof | Evidence |
|---|---|---|---|---|
| S_body (3 storeys) | x 5.22-21.35, y 8.76-40.85 (+ bump to y 44.16) | 10.2 | mansard (south) top 12.4 | M (ring, LiDAR eave 9.8-10.0, top 12.2-12.5) |
| South end | x 4.71-14.5, y 0.41-8.76 | 10.2 | south mansard; party wall vertical | M |
| Canted bay | ring v39-v44 | 10.2 | flat, parapet to 10.75 | M ring, P parapet |
| Block A (PMU junction) | x 14.5-25.24, y 0.43-4.81 | 10.2 | N-S gable, ridge 14.0, coped N gable 14.35 | M ridge (LiDAR 14.0), P gable |
| C link | x 14.5-20.24, y 4.67-8.76 | brick to 5.0, limestone to 9.1 | flat, parapet 9.7 | P (MARR-EXT-02) |
| D bay | x 21.35-22.7, y 8.68-12.5 | 10.0 | E-W cross gable ridge 12.8, coped E gable 13.05 | M (LiDAR apex 12.8), P |
| F bay | x 21.33-21.65, y 34.1-37.9 | 10.2 | cross gable ridge 12.35, gable wall 12.65 | P (MARR-EXT-02), E depth |
| E_part (1 storey) | x 21.35-30.0, y 8.85-26.2 | 3.7 | N-S gable ridge 7.2 at x 26.85, membrane strip on the W | M (LiDAR 4.0 / 7.2) |
| Vestibule | x 30-33, y 11.05-17.71 | 3.3 | E-W gable ridge 6.5 into the E_part slope | M (LiDAR 6.5) |
| Porte-cochère | x 33.0-40.75, y 10.6-18.0 | eave 5.35 | E-W gable ridge 8.0, coped E/W gables 8.35 | M (LiDAR 7.8-8.1 / 5.3-5.5), P |
| Middle block | x 14.13-30.62, y 40.85-76.95 (minus tower) | 10.4 | mansard (middle) top 12.8 | M (LiDAR 10.3-10.5 / 12.6-13.0) |
| Tower | x 24.5-30.67, y 40.85-47.3 | deck 14.0 | crenellations to 15.1 | M (LiDAR 14.0 / 15.0-15.2) |
| Oriel (limestone) | base y 42.47-46.15 at x 30.6, front x 32.17 | 10.4 | cornice 10.7, cap 11.3 | M (LiDAR 11.3), P |
| Connector | ring v13-v17 | 10.3 | mansard top 12.0 | M ring, E roof |
| Stair penthouse | x 4.55-17.5, y 76.7-82.6 | 20.4 | parapet 20.9, machine room 21.6 | M (LiDAR 20.3-21.5) |
| North block (1955, 5 storeys) | ring v0-v12 | 16.3 | mansard top 18.6 | M (LiDAR 16.0-16.6 / 18.4-18.8) |
| N_cross gable bay | x 21.6-26.2, proj 0.4 | 16.3 | gable apex 19.4, louvre | P (aerial), E details |
| N_proj | x 32.4-34.94, y 106.5-116.6 | 17.4 | flat, parapet 18.0 | M (LiDAR 18.0) |

## Facade vocabulary (P unless noted)
- **Brick:** red-brown running bond. **Limestone:** plinth (0-0.45), second-floor string (6.95), a dentil course under the eave band, and an eave band (top of wall -0.35).
- **Windows:** paired lights of 0.72 m with a 0.2 m limestone mullion and one shared limestone surround (0.13 m). Each light has a transom at 0.6 h. Floor sills and heights: 1.0 / 1.9, 4.2 / 1.8, 7.3 / 1.65 (E: storey heights).
- **Dormers:** louvred gablet dormers on the mansards, each with a limestone front trim (MARR-EXT-02). Positions come from the Esri aerial, corrected for lean (-3 m).
- **Porte-cochère:**
  - Brick piers 0.85 m square with a limestone plinth and band.
  - Limestone south beam lettered UNION CLUB HOTEL, with box lanterns.
  - East gable: lintel 3.0-3.25, lettering at 3.45-3.85, bands at 4.55 and 6.6, coped gable with kneelers, and a wall lamp.
- **North block (1955):**
  - Single 1.15 x 1.6 windows with limestone sills and lintels, five storeys. Sills: 1.0 / 4.1 / 7.2 / 10.3 / 13.4.
  - The west (10 bays) and north (7 bays) spacing of 3.66 m is **E**.

## Opening schedule (per face; floors 1-3 unless noted)
| Face | Openings | Evidence |
|---|---|---|
| S_body east, above E_part | pairs at y 14.0, 17.2, 20.4, 23.6 (floors 2-3) | P |
| S_body east, courtyard | pairs at y 28.8, 32.4 | P |
| S_body west | pairs at y 11.5, 16.7, 21.9, 27.1, 32.3, 37.5 | E |
| S_body north | pairs at x 7.05 (y 41.56) and x 11.5 (y 44.16) | E |
| South end west | pair at y 6.5 | E |
| Canted bay | front pair (lw 0.62), NW facet single | P/E |
| Block A east | pair per level (mull 2x3): 0.5-2.3, 3.4-5.9 (transom 1.7), 7.4-9.6 | P |
| C link east | door (y 6.7, 1.0 x 2.2) + round-arched limestone window above (sill 6.0) | P |
| D bay | east pairs floors 2-3; south singles at x 22.0 | P |
| F bay | east pair at y 36.0 | P |
| E_part | east windows at y 19.5 / 22.0 / 24.5 (1.1 x 2.2, sill 0.7); north at x 25 / 28 (E) | P/E |
| Vestibule | south glass doors x 30.6-32.6 (h 2.7), canopy; east doors at y 14.38 + windows at y 12.4 / 16.35 | P |
| Middle block east | pairs at y 50.0, 55.2, 60.4, 65.6, 70.8; NE gable bay pair at 75.0 | P |
| Middle block west | pairs at y 47.0 ... 73.0 (5.2 m bays) | E |
| Middle block south | pair at x 23.0 | P |
| Tower | south pairs at x 27.6 (floors 1-3); round-arched pairs S and E at 11.6-13.3 | P |
| Oriel | one window per facet per floor; floor 3 round-arched | P |
| Connector | one pair on each east face, two on the north face | E |
| Stair penthouse south | windows at x 6.5 and 12.0, six levels | P (aerial/photo) |
| North block | see the builder (`partC.py`): W 10, N 7, x 15.33 face 6, N_cross 4 + gable bay pair | P counts, E spacing |
| N_proj | east 2 per floor, north/south 1 | E |

## Not modelled (deliberately)
- **Memorial Union fabric:** the Tudor window and left pair at block A, and the arched windows west of block A. PMU is a separate asset, flagged for human review.
- **Site items:** flags, railings, lamp posts, planters, trees.
- **Interior:** out of scope in exterior-only mode. The glazing is opaque dark glass.

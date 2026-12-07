# LWSN discrepancy checklist (second pass, 2026-12-07)

Each item is resolved in the model as noted. **E** marks an estimate.

| # | Discrepancy | Evidence on each side | Resolution in the model |
|---|---|---|---|
| 1 | GIS box 46–49 (u 3.13–8.84, n 0–2.87) is narrower than the photographed pavilion front (about 8.6 m). | GIS ring vs lawson-ext, Flickr, 2024 entrance photo | The pavilion front sits on the box front line n = 2.87. Its side faces continue the south and east faces from the wedge tips 51 and 44, so the pavilion protrudes beyond the GIS ring between the wedges (n 0–2.87). The GIS box is read as the drawn landing/canopy projection. This is not a footprint regression: the modelled outline contains the whole GIS ring. |
| 2 | L1 plan draws a round "VESTIBULE" bay at the SE, but the 2024 photo shows a flat storefront. | lawson_1.PDF vs the 2024 entrance photo, lawson-ext | Flat storefront (photos win). The semicircle on the L1–L3 plans is the canopy outline overhead. |
| 3 | The canopy extends beyond the GIS ring. | Photos, LiDAR canopy returns at 5.87 out to n ≈ 4.7 | Canopy modelled to its photographed and LiDAR extent; footprint ring unaffected. |
| 4 | West porch (x -18..-13.3, Y 2.5..8) and SW vestibule (x -17.1..-15.5, Y -33.5..-26) are not in the GIS ring. | Plans and LiDAR roofs at 5.3 and 4.25 | Modelled as one-storey additions outside the ring; detail E. |
| 5 | GIS north projection (x -3..0.96, y 40.6..42.27) has no full-height LiDAR returns and is drawn as a low element. | GIS vs LiDAR and plans | Low exit landing about 0.9 m with rails (E). The first-pass full-height `R7_North_GIS_Footprint_Closure` is removed. |
| 6 | North vestibule (x 4.6..7.8, to y 42.1) is not in the GIS ring. | L1 plan, LiDAR roof 4.66, building-hours page (North entrance) | One-storey glazed vestibule (E detail). |
| 7 | LiDAR is offset from the GIS ring. | Point cloud vs ring | Shift dx -2.50, dy -0.50 (IoU 0.959); heights only taken from LiDAR. |
| 8 | The first pass had no raised rooftop block; LiDAR shows a block at 18.62. | LiDAR; W23 zoom g shows its SE corner beside the tower; W23 zoom h shows that it does not rise above the south parapet line from that low viewpoint | Raised block built at the LiDAR extent and height, light precast with a projecting cap. |
| 9 | First-pass floor slabs at 3.84–4.0 and 7.04–7.2 cut across the photographed L2 and L3 window rows. | Photos (window rows) vs first-pass interior | Interior objects shifted up as whole groups (L1 +0.5, L2 +1.1, L3 +2.8; base-0 lobby assemblies +0.9) and logged as exterior-defect fixes. Interior otherwise untouched (exterior-only mode). |
| 10 | The Commons bulge has no LiDAR returns (glass roof edge or data gap). | LiDAR vs GIS curve | Curve taken from the GIS ring; height from the brick parapets either side. |
| 11 | L3 lounge east wall (x ≈ 4.9) vs wedge tip 51 (x 6.19). | L3 plan vs GIS | L3 wall at x 4.9; L1–L2 brick runs to 6.19 under the terrace; the pavilion cornice and guard close the gap. Check in the matched views. |
| 12 | West window width: plan symbols suggest 1.83 m; every photographed punched window is about 1.1 m. | Plans vs W23 b, lawson-ext, Flickr | PW type 1.08 m used on the west (E); positions from the plan marks. |
| 13 | East-face L1 module: L1 windows read at about 1.5× the upper-floor bay in two photos, but the plan shows 2.9 m offices. | lawson-ext, Flickr vs lawson_1.PDF | 8 wide L1 windows at a 4.57 m module (photos win); E. |
| 14 | No photos of the north face, the west face or the north part of the roof. | Coverage gap | Plans plus the photographed vocabulary; every element labelled E. |
| 15 | The dossier listed the Flickr photo as a west lead; it is the SE intersection view. | Flickr page metadata | Corrected in the dossier update. |
| 16 | The dossier gave `ftp.cs.purdue.edu` for the plans; the working host is `www.cs.purdue.edu`. | HTTP check (SSLError on ftp host) | Corrected. |

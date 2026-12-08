# PTF p01 south-west wall analysis scripts (r02)

Copied from the modeler's cache scratch folder so the method is on record.
They read images from the cache folder
(`cache/massing_yue_kong_pao_hall_a3cb766/refs/sheets/PTF_p01_cover_west_twilight.jpg`)
and some use paths relative to that cache folder, so they are records of the
method, not turnkey tools.

- sw_h1d.py: 1D homography test of candidate window layouts along the SW wall.
- brick_fft3.py: running-bond head-joint period (brick module scale) along the wall.
- joint_prof.py / vjoint_prof.py: luminance profiles for horizontal control joints / vertical joints.
- corner_prof.py, frame_peaks.py: window frame edge peaks along the wall.
- rail_prof.py: luminance profile through each window (sheared through the vanishing point) for rail heights.
- add_view_ptf.py: writes the m_ptf01 view (26 SW-wall points + 2 tower checks) into camera_fit/points.json.
- ptf_sx_test2.py: checks that the horizontal shift sx is unconstrained by the wall points.
- sw_windows.py: reads SW glass extents from a mesh dump (dry-run check).
- lidar_tower.py: LiDAR returns around the west stair tower.
- ptf_proj.py: projects model corners with the fitted m_ptf01 camera.

Numbers and method: modeler_measurements_2.md section 10.

West stair tower check and pixel aspect (modeler_measurements_2.md section 11). The LiDAR and plan scripts
read relative paths, so run them from `cache/<id>/scratch`:
- lidar_vprof.py / lidar_uprof_boxA.py: LiDAR height profiles across the west stair tower and box A's west edge.
- plan_vruns.py / plan_hruns.py: wall runs on the calibrated plan sheet p12.
- ptf_vp.py: vanishing point of the siding/coursing lines in a photo region (profile sharpness search).
- ptf_aspect_fit.py, ptf_aspect_fit2.py, ptf_aspect_proj.py: first fits with a horizontal pixel-aspect factor a.
- ptf_aspect_fit3.py: joint fit (SW wall points + west-face points + box A siding vanishing points), checks held out.
- ptf_aspect_record.py: writes the adopted fit to camera_fit.json (`m_ptf01_aspect`, with the Blender values for an
  un-squeezed render) and makes camera_fit/PTF_p01_unsqueezed.jpg (section 11.4). Runs from any folder.
- ptf_unsq_check.py: checks those Blender values with a plain pinhole against the photo picks (section 11.4).
- ptf_a_scan.py: refits with a held fixed at 0.70 ... 0.85 (uses ptf_aspect_fit3 from this folder); table in section 11.3.
- pdf_p1_rect.py: finds the photo rectangle on the PDF page render `refs/helper_arch/PurdueTheatreFacilities_p1.png`
  (cache folder), i.e. the aspect the PDF displays the photo at (section 11.3).
- `../flat_view.py` (one folder up) now also accepts the `m_ptf01_aspect` record and draws a mesh dump over
  camera_fit/PTF_p01_unsqueezed.jpg. That is the modeler's own check, not review evidence.

"""Reviewer r03 renders (independent cameras). Reuses the modeler's render_extra.py machinery read-only
(camera/cut/meta helpers) by exec'ing its source without its final main() call, then replaces VIEWS and CUTS
with the reviewer's own camera set. Cycles CPU; never saves any .blend. Run on the reviewer's cache copy.
args after --: --out <ABS dir> [--res N] [--samples N] [--groups ...] [--only ...] [--clean]
"""
import math
import os

_src_p = os.path.join(os.getcwd(), "audit", "lambertus_hall", "second_pass", "tools", "render_extra.py")
_src = open(_src_p, encoding="utf-8-sig").read()
assert _src.rstrip().endswith("main()")
_src = _src.rstrip()[:-len("main()")]
exec(compile(_src, _src_p, "exec"), globals())

VIEWS = {
    "closeups": {
        # exterior obliques / fronts at eye level (1.7 m)
        "rv_west_obl_sw": ((-32.0, -55.0, 1.7), (0.0, -2.0, 8.0), 24, -0.4),
        "rv_west_obl_nw": ((-30.0, 58.0, 1.7), (2.0, 0.0, 8.0), 24, -0.4),
        "rv_west_front_S": ((-26.0, -24.0, 1.7), (-4.0, -24.0, 9.5), 24, -0.4),
        "rv_west_front_M": ((-26.0, 0.0, 1.7), (-4.0, 0.0, 9.5), 24, -0.4),
        "rv_west_front_N": ((-26.0, 24.0, 1.7), (-4.0, 24.0, 9.5), 24, -0.4),
        "rv_north_front": ((8.0, 52.0, 1.7), (8.0, 34.0, 8.5), 22, -0.4),
        "rv_east_obl_ne": ((42.0, 52.0, 1.7), (15.0, 0.0, 8.0), 24, -0.4),
        "rv_east_obl_se": ((46.0, -52.0, 1.7), (15.0, 0.0, 8.0), 24, -0.4),
        "rv_east_front": ((58.0, 0.0, 1.7), (20.0, 0.0, 9.5), 28, -0.4),
        "rv_roof_obl_nw": ((-42.0, 62.0, 46.0), (9.0, 0.0, 15.0), 30, -0.4),
        "rv_roof_obl_se": ((50.0, -60.0, 44.0), (9.0, 0.0, 15.0), 30, -0.4),
        # matched to purdue_dedication_2023 / zoom_ded_west (SW plaza, upward, wide); camera south-west of the S end
        "rv_m_dedication": ((-24.0, -58.0, 1.6), hp(-24.0, -58.0, 1.6, 40, 14), 18, -0.4, {"aspect": 0.66}),
        "rv_m_zoom_ded_west": ((-22.0, -50.0, 1.6), hp(-22.0, -50.0, 1.6, 28, 16), 28, -0.4, {"aspect": 0.75}),
    },
    "glazing": {
        "rv_gl_west_N_L1": ((-10.0, 19.0, 1.6), (-3.8, 22.5, 2.6), 24, -0.4),
        "rv_gl_west_S_L2L4": ((-12.0, -26.0, 4.0), (-3.8, -21.5, 9.0), 26, -0.4),
        "rv_gl_east_notch_N": ((30.0, 8.0, 1.7), (21.0, 11.4, 5.0), 24, -0.4),
        "rv_gl_north_lobby": ((6.0, 44.0, 1.7), (6.0, 34.0, 3.5), 22, -0.4),
    },
    "interior": {
        "rv_int_highbay_from_N": ((7.0, 22.0, 1.7), (5.0, -20.0, 4.5), 16, 1.8),
        "rv_int_highbay_L2_view": ((12.0, 0.0, 6.4), (2.0, -18.0, 3.0), 16, 1.8),
        "rv_int_north_lobby_E": ((12.5, 31.0, 1.6), (1.0, 29.0, 2.6), 16, 1.8),
        "rv_int_alcove_N": ((15.6, 13.0, 1.6), (19.8, 10.6, 3.0), 16, 1.8),
        "rv_int_l4_teaching": ((6.0, -8.0, 14.0), (-3.0, -22.0, 13.3), 16, 1.8),
        "rv_int_l5_lab": ((10.0, 28.0, 18.0), (-3.0, 18.0, 17.2), 16, 1.8),
        "rv_int_l3_corridor": ((15.2, 25.0, 10.0), (15.2, -25.0, 9.7), 18, 1.8),
    },
    "matched": {
        "m_ennead_int0028": ((6.25, 31.8, 1.48), hd(6.25, 31.8, 1.48, 180, 30, 0.0), 22.5, 1.8, {"aspect": 0.6664, "shift_y": 0.086}),
        "m_bsa_n266": ((4.0, -26.0, 1.6), hd(4.0, -26.0, 1.6, 0, 30, 2.5), 16, 1.8),
        "m_bsa_n292": ((17.3, 11.2, 1.45), hd(17.3, 11.2, 1.45, 15, 30, 0.0), 16, 2.4, {"aspect": 1.4989, "shift_y": 0.14}),
        "m_ennead_dsc6339": ((7.0, -6.0, 13.9), hd(7.0, -6.0, 13.9, 248, 30, -1.0), 22, 1.8, {"aspect": 0.6414}),
        "m_ennead_ext_0007": ((-48.0, -46.5, 1.6), hd(-48.0, -46.5, 1.6, 90, 30, 0.0), 29, -0.4, {"aspect": 0.7495, "shift_y": 0.23}),
    },
}
CUTS = {
    # one cutaway per main axis plus an oblique with the west facade removed
    "rv_cut_x6_section": ((6.0, 0, 0), (1, 0, 0), (70.0, 0.0, 10.5), (0.0, 0.0, 10.5), None, 74.0, None),
    "rv_cut_y_m15_section": ((0, -15.0, 0), (0, -1, 0), (8.5, -60.0, 10.5), (8.5, 0.0, 10.5), None, 34.0, None),
    "rv_cut_y12_section": ((0, 11.4, 0), (0, -1, 0), (8.5, -60.0, 10.5), (8.5, 11.4, 10.5), None, 34.0, None),
    "rv_cut_z_L1": ((0, 0, 1.75), (0, 0, 1), (8.6, 0.6, 120.0), None, None, 74.0, math.pi / 2),
    "rv_cut_z_L2": ((0, 0, 6.15), (0, 0, 1), (8.6, 0.6, 120.0), None, None, 74.0, math.pi / 2),
    "rv_cut_z_L4": ((0, 0, 14.15), (0, 0, 1), (8.6, 0.6, 120.0), None, None, 74.0, math.pi / 2),
    "rv_cut_west_oblique": ((-2.6, 0, 0), (-1, 0, 0), (-52.0, -40.0, 22.0), (8.0, 0.0, 8.0), 28, None, None),
}
main()

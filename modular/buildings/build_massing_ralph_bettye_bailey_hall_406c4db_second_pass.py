# Ralph & Bettye Bailey Hall (BALY), massing_ralph_bettye_bailey_hall_406c4db: second-pass exterior builder.
# Run from the repo root through the coordinator's Blender wrapper (Cycles/CPU machine rules apply):
#   python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_ralph_bettye_bailey_hall_406c4db -- \
#       modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend \
#       --python modular/buildings/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass.py
# Opens modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend, replaces the first-pass shell (or an
# earlier second-pass build: the rebuild is idempotent) with the second-pass exterior (GIS FID 411 footprint, same
# collection/scene/local origin, everything under an identity AssetRoot), keeps the first-pass first-floor
# schematic room zones as BALY_Interior_FirstFloorSchematic, packs and saves the same file. A frozen revision
# copy (build_<id>_second_pass_rNN.py) execs the matching _rNN parts.
# Evidence: research/second_pass/buildings/massing_ralph_bettye_bailey_hall_406c4db/README.md (dossier),
#   audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/reference_index.json and change_log.md.
# Parts, exec'd in order into this namespace from modular/buildings/second_pass/:
#   build_<id>_second_pass_geom<suffix>.py   plan data, opening schedules, roof drainage plan (pure Python;
#                                            self-check: python <file>)
#   build_<id>_second_pass_part2<suffix>.py  materials, AssetRoot, interior carry-over, walls, trims, well deck
#   build_<id>_second_pass_part3<suffix>.py  logo panel, lettering, sculptures, canopies, paving, main()
#   build_<id>_second_pass_part4<suffix>.py  west steps/ramp/planters/rails, sloped roof membranes and drains
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'scripts', 'second_pass'))
BID = 'massing_ralph_bettye_bailey_hall_406c4db'
ASSET = os.path.join(HERE, BID + '.blend')
SUFFIX = os.path.basename(__file__)[:-3][len('build_' + BID + '_second_pass'):]
for _part in ('geom', 'part2', 'part3', 'part4'):
    _f = os.path.join(HERE, 'second_pass', 'build_%s_second_pass_%s%s.py' % (BID, _part, SUFFIX))
    exec(compile(open(_f, encoding='utf-8').read(), _f, 'exec'), globals())

if __name__ == '__main__':
    main()

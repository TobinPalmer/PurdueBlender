"""Recompute the archived CSV. Run with Python, NumPy, Shapely 2 and Blender 5.3."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile

folder = Path(__file__).resolve().parent
root = folder.parents[1]


def export_faces(path):
    import bpy

    groups = json.loads((folder / 'results.json').read_bytes())['groups']
    for key, record in groups.items():
        terrain = key == 'campus_terrain'
        if not terrain and not key.startswith('roads_'):
            continue
        bpy.ops.wm.open_mainfile(filepath=str(root / record['file']), load_ui=False, use_scripts=False)
        for obj in bpy.context.scene.objects:
            if obj.type != 'MESH':
                continue
            if terrain:
                if not obj.name.startswith(('Bridge_State', 'Bridge_Harrison')):
                    continue
            elif not any(t in obj.name for t in ('Asphalt', 'Intersection_Pads', 'Bridge_Deck',
                                                 'Gravel', 'Service_Aprons')):
                continue
            mesh = obj.data
            matrix = obj.matrix_world
            points = [tuple(round(x, 4) for x in (matrix @ v.co)[:2]) for v in mesh.vertices]
            faces = [[points[i] for i in face.vertices] for face in mesh.polygons
                     if not terrain or face.material_index == 1]
            (path / f'{key}__{obj.name}.json').write_text(json.dumps(faces))


def measure(path):
    import numpy as np
    import shapely as s

    ref = root / 'research/campus_environment'
    routes = json.loads((ref / 'road_intersections.json').read_bytes())['corridors']
    source = json.loads((ref / 'osm_campus_full.json').read_bytes())
    ways = {way['id']: way for way in source['features']['roads']}
    index = s.STRtree([s.Polygon(face) for p in path.glob('*.json')
                       for face in json.loads(p.read_bytes())])
    box = s.box(-1500, -1250, 1900, 1200)
    for key, corridor in routes.items():
        for wid in corridor['way_ids']:
            if wid not in ways:
                continue
            way = ways[wid]
            line = s.LineString(way['xy_m'])
            points = s.line_interpolate_point(line, np.arange(0, line.length, 2))
            points = points[s.intersects_xy(box, s.get_x(points), s.get_y(points))]
            if not len(points):
                continue
            _, distances = index.query_nearest(points, return_distance=True, all_matches=False)
            yield [key, str(wid), way['tags'].get('name', ''), str(len(points)),
                   str(int(sum(distances <= .15))), str(round(float(max(distances)), 2))]


if __name__ == '__main__':
    if '--export-faces' in sys.argv:
        export_faces(Path(sys.argv[-1]))
    else:
        blender = sys.argv[1] if len(sys.argv) > 1 else 'blender'
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run([blender, '-b', '--factory-startup', '--disable-autoexec',
                            '--python-exit-code', '1', '-P', str(Path(__file__).resolve()),
                            '--', '--export-faces', temp], check=True)
            with (folder / 'ways.csv').open(encoding='utf8', newline='') as stream:
                expected = list(csv.reader(stream))[1:]
            actual = list(measure(Path(temp)))
            assert actual == expected, 'Recomputed pavement coverage differs from the record'
            print(f'Confirmed all {len(actual)} road records')

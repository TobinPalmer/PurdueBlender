"""Run inside Blender from the repository root. Never saves source libraries."""
import hashlib
import json
import re
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "game/interactions.json"


def candidate(name, bounds):
    """Conservative authoring hints only. Never assign an action from a name."""
    words = re.sub(r"([a-z])([A-Z])", r"\1 \2", name).lower()
    words = re.sub(r"[^a-z0-9]+", " ", words)
    if re.search(r"\b(door|doors|doorway|doorways)\b", words):
        if re.search(r"\b(frame|frames|trim|jamb|casing|lintel|handle|sill|locker|cabinet|cupboard|closet|header|hardware|knob|surround|sign|wall|walls|garage)\b", words):
            return None
        x, y, z, X, Y, Z = bounds
        if not (1.78 <= Z-z <= 2.85 and .58 <= max(X-x, Y-y) <= 2.65):
            return None
        if re.search(r"\b(elev|elevator|lift)\b", words):
            return "elevator_door"
        return "door_assembly" if "doors" in words or max(X-x, Y-y) > 1.35 else "door"
    if re.search(r"\b(kiosk|directory|vending machine|information desk|info desk|display case)\b", words):
        return "information" if "vending" not in words else "vending"
    if re.search(r"\b(plaque|statue)\b", words) and not re.search(
            r"\b(base|frame|bracket|torso|leg|legs|head|bench|mount|text|trim|pedestal)\b", words):
        return "exhibit"
    return None


def scan(path, digest):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    if any(lib.is_missing for lib in bpy.data.libraries):
        raise RuntimeError(f"Missing dependency in {path}")
    items = []
    for obj in sorted(bpy.context.scene.objects, key=lambda ob: ob.name):
        if obj.type not in {'MESH', 'CURVE', 'FONT'} or obj.hide_render:
            continue
        corners = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
        bounds = [round(op(v[i] for v in corners), 4) for op in (min, max) for i in range(3)]
        entry = dict(object=obj.name, bounds=bounds)
        if 'campus_id' in obj:
            entry.update(id=obj['campus_id'], role=obj['campus_role'], action=obj['campus_action'],
                         pivot=[round(v, 5) for v in obj.matrix_world.translation])
            if entry['action'] == 'play_note':
                entry.update(midi_note=obj['campus_midi_note'])
            if entry['action'] == 'swing':
                entry.update(axis=obj['campus_axis'], open_deg=obj['campus_open_deg'])
        else:
            hint = candidate(obj.name, bounds)
            if not hint:
                continue
            entry['candidate'] = hint
        items.append(entry)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise RuntimeError(f"Source changed during inspection: {path}")
    return dict(sha256=digest, objects=items)


def main():
    reviews = json.loads((ROOT / 'audit/campus_photo_review/results.json').read_bytes())
    readme = (ROOT / 'README.md').read_text(encoding='utf8')
    standalone = readme.split('<!-- standalone-reviews:start -->')[1].split('<!-- standalone-reviews:end -->')[0]
    paths = set(reviews) | set(re.findall(r'\((modular/buildings/[^)]+\.blend)\)', standalone))
    previous = {}
    if OUTPUT.exists() and '--refresh' not in sys.argv:
        previous = json.loads(OUTPUT.read_bytes())['libraries']
    libraries = {}
    for rel in sorted(paths):
        path = ROOT / rel
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        record = previous.get(rel, {})
        if record.get('sha256') != digest:
            record = scan(path, digest)
        libraries[rel] = record
    ids = [o['id'] for lib in libraries.values() for o in lib['objects'] if 'id' in o]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate campus_id')
    OUTPUT.parent.mkdir(exist_ok=True)
    tmp = OUTPUT.with_suffix('.tmp')
    tmp.write_text(json.dumps(dict(version=1, libraries=libraries), indent=2, ensure_ascii=False)
                   + '\n', encoding='utf8', newline='\n')
    tmp.replace(OUTPUT)
    print('Indexed', len(libraries), 'libraries and', len(ids), 'authored interactions')


if __name__ == '__main__':
    main()

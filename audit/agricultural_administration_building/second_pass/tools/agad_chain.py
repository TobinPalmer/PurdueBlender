"""AGAD second-pass chained Blender job (main lane): frozen-builder build/save, cache copy, renders.

Brief section 4: dependent steps run in ONE job.  Usage (absolute paths):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building agricultural_administration_building \
      --no-quick --timeout 14400 --wait 36000 -- --python <abs agad_chain.py> -- <rev> <A|B|AB> [--builder-sha S | --pin F] [--dry]
Part AB (added 21:30 EST): part A, then part B in the same job if the build step succeeded.

Part A: check the frozen builder modular/buildings/build_agricultural_administration_building_second_pass_<rev>.py
        against --builder-sha, run its main(save=True) (the ONLY asset save), copy the asset to
        cache/<id>/assets/<rev>_<sha12>.blend, write second_pass/<rev>/build_record.json, then render from the
        cache copy: the four fitted reference cameras (research viewpoint_log.json, blender_camera_fit) into
        <rev>/comparisons/ and review views part A with scripts/second_pass/sp_render.py into <rev>/.
Part B: baseline eye_east/eye_west if missing (cached baseline asset, the 12:11 baseline job timed out before
        them), then, if <rev>/build_record.json exists and the cache copy hash matches, review views part B,
        the close-ups (<rev>/closeups/) and three cheap interior-status cutaways (brief 1.6) into
        second_pass/interior_status/<rev>/ (asset meshes bisected in memory, never saved).
--dry:  nothing is saved or rendered (part A builds in memory); every camera is set up; JSON only.
Progress after every step: <rev>/chain_<part>_progress.json.
"""
import hashlib
import importlib.util
import json
import math
import os
import shutil
import sys
import time
import traceback

import bpy

BID = 'agricultural_administration_building'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
SP = os.path.join(REPO, 'audit', BID, 'second_pass')
CACHE = os.path.join(os.path.dirname(REPO), 'cache', BID)
ASSET = os.path.join(REPO, 'modular', 'buildings', BID + '.blend')
COLL = 'Asset_' + BID
BASELINE = os.path.join(CACHE, 'assets', 'baseline_58aa4ae10ced.blend')
BASELINE_OUT = os.path.join(SP, 'baseline_next30')
VIEWLOG = os.path.join(REPO, 'research', 'second_pass', 'buildings', BID, 'viewpoint_log.json')
SP_RENDER = os.path.join(REPO, 'scripts', 'second_pass', 'sp_render.py')
PART_A_VIEWS = ['north', 'south', 'east', 'west', 'northeast', 'northwest', 'southeast']
PART_B_VIEWS = ['southwest', 'roof', 'eye_south', 'eye_north', 'eye_east', 'eye_west']
MATCHED = ['S03', 'S07', 'S08', 'S09']     # source ids with a blender_camera_fit in viewpoint_log.json
MATCH_MAX = 1000                           # matched renders keep the photo aspect, longest side <= 1000 px
MATCH_SAMPLES = 24
REVIEW_RES, REVIEW_SAMPLES = 1100, 24      # sp_render defaults (same as the baseline set)
CLOSE_RES, CLOSE_SAMPLES = (900, 560), 16

# Close-ups: name -> (camera xyz, target xyz, lens mm, what it shows).  Local metres; faces from the GIS ring.
CLOSEUPS = {
    'north_portal': ((0.52, 26.65, 1.6), (-1.98, 15.65, 3.9), 30,
                     'E05 portal: frame jambs, sidelights, columns, double door + transom, impost entablature, '
                     'archivolt over the ERECTED / A.D. 1908. tympanum, 7-riser stair, cheek blocks, rails'),
    'north_window': ((0.02, 27.65, 4.0), (-1.98, 14.65, 8.6), 40,
                     'E05 upper frame: bracketed sill band, 3x4-light window + arch-head panel, segmental frame '
                     'arch, keystone at the architrave'),
    'north_pediment': ((0.02, 44.65, 6.0), (-1.98, 14.65, 15.3), 60,
                       'E05 pediment: raking cornice + modillions, tympanum, acroterion, roof behind'),
    'east_portal_E2': ((42.95, 1.37, 1.7), (28.96, 4.37, 5.0), 24,
                       'E10 bay E2: limestone storefront surround, keystone, 2x7 stair window'),
    'west_entrance_W2': ((-47.87, 9.03, 1.7), (-33.87, 6.03, 4.5), 24,
                         'E00 bay W2: stair-hall door surround, transom, stair window'),
    'east_bays': ((39.49, -17.0, 2.0), (28.49, -12.5, 6.5), 20,
                  'E10 typical bays: basement windows, base panels, F1 crossette heads, F2 arched heads, pilasters'),
    'east_window_heads': ((35.49, -14.0, 7.5), (28.49, -12.0, 9.0), 24,
                          'E10 F1 crossette lintels, F2 segmental arches with springer ears + keystones, lug sills'),
    'cornice_ne': ((38.26, 23.73, 10.5), (29.26, 14.73, 13.6), 40,
                   'NE corner: modillion cornice, eave, roof edge, F2 arch band'),
    'terrace_w': ((-20.0, -30.0, 9.0), (-25.7, -11.3, 2.5), 30,
                  'West-wing one-storey terrace: ashlar walls, coping, membrane deck, rails, door + windows'),
    'porch_s': ((1.8, -22.0, 2.5), (-3.2, -4.6, 2.8), 30,
                'South courtyard porch: stone walls, double doors, low hipped roof'),
    'se_door': ((23.35, -37.49, 1.7), (25.35, -25.49, 2.5), 28,
                'E11 secondary exit door in its limestone surround'),
    'glazing_north': ((-12.0, 23.43, 1.7), (-12.0, 14.43, 5.5), 35,
                      'Straight-on glazing (what is visible through the windows: interior_status)'),
    'glazing_east': ((33.6, -13.0, 1.7), (28.6, -3.0, 5.5), 30,
                     'Oblique glazing on E10 (backing depth, blinds; interior_status)'),
}

# Interior-status cutaways (brief 1.6, one per main axis, cheap settings).  In memory only: every mesh of the asset
# collection is cut with bmesh.ops.bisect_plane(clear_outer=True), which removes the part on the +normal side, and an
# orthographic camera looks at the cut from that side.  name -> (plane point, plane normal, camera xyz, target xyz,
# ortho scale m, what it shows).  Local metres.
CUT_RES, CUT_SAMPLES = (900, 560), 8
CUTAWAYS = {
    'cutaway_x': ((-1.98, 0.0, 0.0), (1.0, 0.0, 0.0), (80.0, -4.5, 9.0), (-1.98, -4.5, 9.0), 52.0,
                  'part east of x = -1.98 (north portal axis) removed, looking west'),
    'cutaway_y': ((0.0, 6.0, 0.0), (0.0, 1.0, 0.0), (-2.45, 80.0, 9.0), (-2.45, 6.0, 9.0), 72.0,
                  'part north of y = 6.0 (inside the main bar) removed, looking south'),
    'cutaway_z': ((0.0, 0.0, 5.0), (0.0, 0.0, 1.0), (-2.45, -4.5, 80.0), (-2.45, -4.5, 0.0), 75.0,
                  'everything above z = 5.0 (mid first floor) removed, looking down'),
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def wjson(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, default=str)
    os.replace(tmp, path)


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SPR = load_module(SP_RENDER, 'agad_sp_render')


class Chain:
    def __init__(self, rev, part, dry, builder_sha):
        self.rev, self.part, self.dry, self.builder_sha = rev, part, dry, builder_sha
        # a dry run never writes into the audit folder
        self.out = os.path.join(CACHE, 'tmp', 'dry_' + rev) if dry else os.path.join(SP, rev)
        self.prog_path = os.path.join(self.out, 'chain_%s%s_progress.json' % (part, '_dry' if dry else ''))
        self.prog = {'rev': rev, 'part': part, 'dry': dry, 'started': time.strftime('%Y-%m-%dT%H:%M:%S'),
                     'blender': bpy.app.version_string, 'steps': [], 'errors': []}
        self.save_prog()

    def save_prog(self):
        self.prog['updated'] = time.strftime('%Y-%m-%dT%H:%M:%S')
        wjson(self.prog_path, self.prog)

    def step(self, name, fn, *a, **kw):
        t0 = time.time()
        rec = {'step': name, 'start': time.strftime('%H:%M:%S')}
        print('AGAD_CHAIN step', name, flush=True)
        try:
            rec['result'] = fn(*a, **kw)
            rec['ok'] = True
        except Exception:
            rec['ok'] = False
            rec['error'] = traceback.format_exc()
            self.prog['errors'].append(name)
            print(rec['error'], flush=True)
        rec['seconds'] = round(time.time() - t0, 1)
        self.prog['steps'].append(rec)
        self.save_prog()
        return rec['ok'], rec.get('result')

    # ------------------------------------------------------------------ build (part A)
    def build(self):
        frozen = os.path.join(REPO, 'modular', 'buildings', 'build_%s_second_pass_%s.py' % (BID, self.rev))
        if not os.path.exists(frozen):
            raise RuntimeError('frozen builder missing: ' + frozen)
        bsha = sha256(frozen)
        if self.builder_sha and bsha != self.builder_sha:
            raise RuntimeError('frozen builder sha %s != pinned %s' % (bsha, self.builder_sha))
        if not self.builder_sha and not self.dry:
            raise RuntimeError('--builder-sha is required for a saving build')
        t0 = time.time()
        mod = load_module(frozen, 'agad_builder_' + self.rev)
        summ = mod.main(save=not self.dry)
        if self.dry:
            return {'builder_sha256': bsha, 'object_count': summ.get('object_count'),
                    'bounds': [summ.get('bounds_min'), summ.get('bounds_max')], 'footprint': summ.get('footprint')}
        digest = sha256(ASSET)
        cache_copy = os.path.join(CACHE, 'assets', '%s_%s.blend' % (self.rev, digest[:12]))
        os.makedirs(os.path.dirname(cache_copy), exist_ok=True)
        shutil.copy2(ASSET, cache_copy)
        if sha256(cache_copy) != digest:
            raise RuntimeError('cache copy hash mismatch')
        rec = {'rev': self.rev, 'builder': os.path.relpath(frozen, REPO).replace('\\', '/'), 'builder_sha256': bsha,
               'asset': os.path.relpath(ASSET, REPO).replace('\\', '/'), 'asset_sha256': digest,
               'asset_bytes': os.path.getsize(ASSET), 'cache_copy': cache_copy, 'summary': summ,
               'build_seconds': round(time.time() - t0, 1), 'blender': bpy.app.version_string,
               'finished': time.strftime('%Y-%m-%dT%H:%M:%S')}
        wjson(os.path.join(self.out, 'build_record.json'), rec)
        self.blend = cache_copy
        return {'asset_sha256': digest, 'cache_copy': cache_copy, 'object_count': summ.get('object_count')}

    # ------------------------------------------------------------------ render helpers
    def open_scene(self, blend):
        bpy.ops.wm.open_mainfile(filepath=blend)
        sc = bpy.context.scene
        col = bpy.data.collections.get(COLL)
        mn, mx = SPR.world_bounds(list(col.all_objects))
        SPR.setup_scene(REVIEW_RES)
        SPR.add_ground(mn, mx)
        sc.render.resolution_percentage = 100
        sc.render.image_settings.file_format = 'PNG'
        return sc

    @staticmethod
    def clear_cams():
        for o in list(bpy.data.objects):
            if o.name.startswith('SP_Cam'):
                bpy.data.objects.remove(o, do_unlink=True)

    def shoot(self, sc, path, rx, ry, samples):
        sc.render.resolution_x, sc.render.resolution_y = rx, ry
        sc.render.resolution_percentage = 100
        sc.cycles.samples = samples
        sc.render.filepath = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if self.dry:
            return False
        bpy.ops.render.render(write_still=True)
        self.prog.setdefault('renders', []).append(os.path.relpath(path, REPO).replace('\\', '/'))
        self.save_prog()
        return os.path.exists(path)

    def matched(self, blend):
        fits = {}
        with open(VIEWLOG, encoding='utf-8') as fh:
            for v in json.load(fh)['viewpoints']:
                if v.get('source_id') in MATCHED and v.get('blender_camera_fit'):
                    fits[v['source_id']] = (v['view_id'], v['blender_camera_fit'])
        sc = self.open_scene(blend)
        meta = {'blend': blend, 'blend_sha256': sha256(blend), 'samples': MATCH_SAMPLES,
                'fits_from': os.path.relpath(VIEWLOG, REPO).replace('\\', '/'),
                'convention': 'sensor_fit AUTO, sensor width on max(W,H), shifts in max(W,H) units, Euler XYZ deg; '
                              'fit shifts are in the overlay convention (u = k*x/d + shift) and are negated for '
                              'the Blender camera unless fit.shift_convention == "blender"; '
                              'render = photo aspect scaled to longest side <= %d px' % MATCH_MAX,
                'cameras': {}}
        mpath = os.path.join(self.out, 'comparisons', 'matched_render_meta.json')
        for sid in MATCHED:
            if sid not in fits:
                meta['cameras'][sid] = {'error': 'no blender_camera_fit'}
                continue
            vid, f = fits[sid]
            W, H = f['image_size']
            s = min(1.0, MATCH_MAX / float(max(W, H)))
            rx, ry = int(round(W * s)), int(round(H * s))
            self.clear_cams()
            cd = bpy.data.cameras.new('SP_CamFit')
            cd.lens = f['focal_length_mm']
            cd.sensor_width = f.get('sensor_width_mm', 36.0)
            cd.sensor_fit = 'AUTO'
            # research fits use the overlay convention u = k*x/d + shift (overlay_preview.py); Blender's lens shift
            # moves the frame, i.e. u = k*x/d - shift (verified: tools/probe_shift_sign.py, express job 19:09 EST)
            sgn = 1.0 if f.get('shift_convention') == 'blender' else -1.0
            cd.shift_x, cd.shift_y = sgn * f['shift_x'], sgn * f['shift_y']
            cd.clip_start, cd.clip_end = 0.1, 5000
            cam = bpy.data.objects.new('SP_CamFit', cd)
            sc.collection.objects.link(cam)
            cam.location = f['location_xyz_m']
            cam.rotation_mode = 'XYZ'
            cam.rotation_euler = [math.radians(a) for a in f['rotation_euler_xyz_deg']]
            sc.camera = cam
            path = os.path.join(self.out, 'comparisons', 'render_%s.png' % vid.split('_')[0])
            t0 = time.time()
            ok = self.shoot(sc, path, rx, ry, MATCH_SAMPLES)
            meta['cameras'][sid] = {'view_id': vid, 'file': os.path.basename(path), 'res': [rx, ry], 'fit': f,
                                    'blender_shift_xy': [cd.shift_x, cd.shift_y],
                                    'written': ok, 'seconds': round(time.time() - t0, 1)}
            wjson(mpath, meta)
        wjson(mpath, meta)
        return {k: v.get('file', v.get('error')) for k, v in meta['cameras'].items()}

    def review(self, blend, views, dest, sub, tag):
        """sp_render.main() for `views`; with `sub` it renders into dest/sub and moves the results up."""
        out = os.path.join(dest, sub) if sub else dest
        argv = ['blender', '--', blend, out, '--views', ','.join(views), '--res', str(REVIEW_RES),
                '--samples', str(REVIEW_SAMPLES), '--collection', COLL]
        if self.dry:
            return {'argv': argv}
        old = sys.argv
        sys.argv = argv
        try:
            SPR.main()
        finally:
            sys.argv = old
        if sub:
            for fn in sorted(os.listdir(out)):
                src = os.path.join(out, fn)
                if fn.endswith('.png'):
                    os.replace(src, os.path.join(dest, fn))
                elif fn in ('render_settings.json', 'inspection.json'):
                    os.replace(src, os.path.join(dest, fn.replace('.json', '_%s.json' % tag)))
            try:
                os.rmdir(out)
            except OSError:
                pass
        else:
            rs = os.path.join(dest, 'render_settings.json')
            if os.path.exists(rs):
                os.replace(rs, os.path.join(dest, 'render_settings_%s.json' % tag))
        done = [v for v in views if os.path.exists(os.path.join(dest, v + '.png'))]
        self.prog.setdefault('renders', []).extend(
            os.path.relpath(os.path.join(dest, v + '.png'), REPO).replace('\\', '/') for v in done)
        return {'views': views, 'written': done}

    def closeups(self, blend):
        sc = self.open_scene(blend)
        meta = {'blend': blend, 'blend_sha256': sha256(blend), 'res': list(CLOSE_RES), 'samples': CLOSE_SAMPLES,
                'cameras': {}}
        mpath = os.path.join(self.out, 'closeups', 'closeups_meta.json')
        for nm, (loc, tgt, lens, what) in CLOSEUPS.items():
            self.clear_cams()
            SPR.cam_at(sc, loc, tgt, lens=lens)
            path = os.path.join(self.out, 'closeups', nm + '.png')
            t0 = time.time()
            ok = self.shoot(sc, path, CLOSE_RES[0], CLOSE_RES[1], CLOSE_SAMPLES)
            meta['cameras'][nm] = {'loc': loc, 'target': tgt, 'lens': lens, 'shows': what, 'written': ok,
                                   'seconds': round(time.time() - t0, 1)}
            wjson(mpath, meta)
        return sorted(k for k, v in meta['cameras'].items() if v['written']) or list(meta['cameras'])

    def cutaways(self, blend):
        import bmesh
        from mathutils import Vector
        odir = os.path.join(self.out, 'interior_status') if self.dry else os.path.join(SP, 'interior_status', self.rev)
        meta = {'blend': blend, 'blend_sha256': sha256(blend), 'res': list(CUT_RES), 'samples': CUT_SAMPLES,
                'method': 'in-memory bmesh.ops.bisect_plane(clear_outer=True) on every mesh of %s (file never '
                          'saved); orthographic camera on the removed side; sp_render lighting and ground' % COLL,
                'cameras': {}}
        mpath = os.path.join(odir, 'cutaways_meta.json')
        for nm, (pco, pno, loc, tgt, osc, what) in CUTAWAYS.items():
            sc = self.open_scene(blend)
            self.clear_cams()
            faces = [0, 0]
            for o in bpy.data.collections[COLL].all_objects:
                if o.type != 'MESH':
                    continue
                mw = o.matrix_world
                co = mw.inverted() @ Vector(pco)
                no = (mw.to_3x3().transposed() @ Vector(pno)).normalized()
                bm = bmesh.new()
                bm.from_mesh(o.data)
                faces[0] += len(bm.faces)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                                       plane_co=co, plane_no=no, clear_outer=True)
                faces[1] += len(bm.faces)
                bm.to_mesh(o.data)
                bm.free()
                o.data.update()
            cam = SPR.cam_at(sc, loc, tgt, ortho=osc)
            if abs(loc[0] - tgt[0]) < 1e-9 and abs(loc[1] - tgt[1]) < 1e-9:
                cam.rotation_euler = (0.0, 0.0, 0.0)      # straight down, +Y up (to_track_quat is degenerate)
            path = os.path.join(odir, nm + '.png')
            t0 = time.time()
            ok = self.shoot(sc, path, CUT_RES[0], CUT_RES[1], CUT_SAMPLES)
            meta['cameras'][nm] = {'plane_point': pco, 'plane_normal': pno, 'loc': loc, 'target': tgt,
                                   'ortho_scale': osc, 'shows': what, 'asset_faces_before_after': faces,
                                   'written': ok, 'seconds': round(time.time() - t0, 1)}
            wjson(mpath, meta)
        return {k: [v['written'], v['asset_faces_before_after']] for k, v in meta['cameras'].items()}

    def baseline_views(self, views):
        if not os.path.exists(BASELINE):
            raise RuntimeError('baseline cache copy missing: ' + BASELINE)
        d = sha256(BASELINE)
        if not d.startswith('58aa4ae10ced'):
            raise RuntimeError('baseline cache hash %s' % d)
        return self.review(BASELINE, views, BASELINE_OUT, '_eye_ew', 'eye_ew')

    def rev_blend(self):
        rp = os.path.join(SP, self.rev, 'build_record.json')
        if not os.path.exists(rp):
            return None
        with open(rp, encoding='utf-8') as fh:
            rec = json.load(fh)
        cc = rec.get('cache_copy')
        if not cc or not os.path.exists(cc) or sha256(cc) != rec.get('asset_sha256'):
            return None
        return cc

    # ------------------------------------------------------------------ parts
    def run_a(self):
        ok, _ = self.step('build', self.build)
        if not ok:
            return False
        blend = ASSET if self.dry else self.blend
        self.step('matched_cameras', self.matched, blend)
        self.step('review_views_A', self.review, blend, PART_A_VIEWS, self.out, None, 'partA')
        return True

    def run_b(self):
        need = [v for v in ('eye_east', 'eye_west') if not os.path.exists(os.path.join(BASELINE_OUT, v + '.png'))]
        if need:
            self.step('baseline_' + '_'.join(need), self.baseline_views, need)
        blend = self.rev_blend()
        if blend is None:
            self.prog['skipped_rev'] = 'no build record or cache hash mismatch for %s' % self.rev
            self.save_prog()
            if not self.dry:
                return
            blend = BASELINE          # dry run: exercise the camera set-up on the baseline file
        self.step('review_views_B', self.review, blend, PART_B_VIEWS, self.out, '_partB', 'partB')
        self.step('closeups', self.closeups, blend)
        self.step('cutaways', self.cutaways, blend)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    rev, part = argv[0], argv[1].upper()
    dry = '--dry' in argv
    bsha = argv[argv.index('--builder-sha') + 1] if '--builder-sha' in argv else None
    if '--pin' in argv:
        # pin file (sha256 of the frozen builder), read when the job STARTS: lets a deliberately re-frozen
        # builder replace the queued one before the job runs; the sha check still guards accidental edits
        with open(argv[argv.index('--pin') + 1], encoding='utf-8') as fh:
            bsha = fh.read().split()[0].strip().lower()
    ch = Chain(rev, part, dry, bsha)
    if part == 'A':
        ch.run_a()
    elif part == 'B':
        ch.run_b()
    elif part == 'AB':
        # 21:30 EST: one job for a whole revision (brief 4: dependent steps in one job). Part B only runs if
        # the build step succeeded; it then finds <rev>/build_record.json and the cache copy written by part A.
        if ch.run_a():
            ch.run_b()
    else:
        raise SystemExit('part must be A, B or AB')
    ch.prog['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    ch.save_prog()
    print('AGAD_CHAIN done part=%s dry=%s errors=%s' % (part, dry, ch.prog['errors']), flush=True)
    if ch.prog['errors']:
        raise RuntimeError('AGAD chain errors: %s' % ch.prog['errors'])


if __name__ == '__main__':
    main()

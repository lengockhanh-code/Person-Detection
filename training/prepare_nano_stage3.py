"""Read-only Label Studio sync and nested, camera-balanced training subsets."""
import argparse
import base64
import csv
import hashlib
import io
import json
import os
import random
import shutil
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import requests
from PIL import Image

import range_review_common as common

ROOT = common.ROOT
DEST = ROOT / 'dataset/nano_stage3'
VMS = 'http://192.168.1.192:8781/api/v1/datasets/01a1d43f-e814-72a6-bcb2-84cece8c95c6'
STATE = DEST / 'source_snapshot.json'
SEED = 20261127


def save(path, value):
    common.save(path, value)


def sync():
    DEST.mkdir(parents=True, exist_ok=True)
    for folder in ['full/images', 'full/labels']:
        (DEST / folder).mkdir(parents=True, exist_ok=True)
    session, project = common.connect()
    frames = {}
    offset = 0
    while True:
        response = requests.get(VMS + '/frames/items', params={'limit': 200, 'offset': offset}, timeout=60)
        response.raise_for_status()
        page = response.json()
        for frame in page['items']:
            frames[frame['object_key']] = frame
        offset += len(page['items'])
        if offset >= page['total_count']:
            break
    print('VMS_METADATA', len(frames), flush=True)
    snapshot = {'project': 34, 'project_title': project['title'], 'started_at_utc': datetime.now(timezone.utc).isoformat(),
                'tasks': [], 'excluded': [], 'read_only_remote': True}

    def fetch(task):
        tid = task['id']
        response = session.get(common.BASE + f'/api/tasks/{tid}/', timeout=60)
        if response.status_code == 404:
            return None, {'task_id': tid, 'reason': 'deleted_during_sync'}
        response.raise_for_status()
        live = response.json()
        assert live['project'] == 34
        annotations = [a for a in live['annotations'] if not a.get('was_cancelled')]
        if not annotations:
            return None, {'task_id': tid, 'reason': 'no_submitted_annotation'}
        distinct = {common.digest(a['result']) for a in annotations}
        if len(distinct) != 1:
            return None, {'task_id': tid, 'reason': 'conflicting_active_annotations'}
        ann = max(annotations, key=lambda a: (a.get('updated_at') or '', a['id']))
        value = live['data']['image']
        if value.startswith('data:'):
            raw = base64.b64decode(value.split(',', 1)[1], validate=True)
        else:
            im, _, _ = common.image_for_task(session, live)
            buf = io.BytesIO()
            im.save(buf, format='PNG')
            raw = buf.getvalue()
        sha = hashlib.sha256(raw).hexdigest()
        image = Image.open(io.BytesIO(raw))
        image.load()
        w, h = image.size
        ext = '.png' if image.format == 'PNG' else '.jpg'
        name = f'task_{tid}'
        image_path = DEST / 'full/images' / (name + ext)
        if not image_path.exists() or hashlib.sha256(image_path.read_bytes()).hexdigest() != sha:
            image_path.write_bytes(raw)
        rows = []
        boxes = []
        for region in ann['result']:
            if region.get('type') != 'rectanglelabels':
                continue
            v = region['value']
            if v.get('rectanglelabels') != ['person'] or abs(v.get('rotation', 0)) > 1e-8:
                return None, {'task_id': tid, 'reason': 'unsupported_class_or_rotated_box'}
            x1, y1 = max(0, v['x'] / 100), max(0, v['y'] / 100)
            x2, y2 = min(1, (v['x'] + v['width']) / 100), min(1, (v['y'] + v['height']) / 100)
            if not (0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1):
                return None, {'task_id': tid, 'reason': 'invalid_box_geometry'}
            box = [(x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1]
            rows.append('0 ' + ' '.join(f'{n:.8f}' for n in box))
            boxes.append(box)
        label = '\n'.join(rows) + ('\n' if rows else '')
        label_path = DEST / 'full/labels' / (name + '.txt')
        label_path.write_text(label, encoding='utf-8')
        storage_key = task.get('storage_filename') or live.get('storage_filename') or ''
        frame = frames.get(storage_key)
        if frame is None:
            matches = [f for key, f in frames.items() if f.get('sha256') == sha]
            frame = matches[0] if matches else {}
        thumb = np.asarray(image.convert('RGB').resize((160, 90)), dtype=np.float32)
        brightness = float(np.mean(thumb @ np.array([.299, .587, .114])))
        chroma = float(np.mean(np.max(thumb, axis=2) - np.min(thumb, axis=2)))
        lighting = 'night_ir' if chroma < 5 else ('dark_color' if brightness < 65 else 'day_color')
        n = len(boxes)
        density = 'background' if n == 0 else ('1_3_people' if n <= 3 else ('4_10_people' if n <= 10 else '11plus_people'))
        rec = {'task_id': tid, 'image': str(image_path.relative_to(DEST)).replace('\\', '/'),
               'label': str(label_path.relative_to(DEST)).replace('\\', '/'), 'sha256': sha,
               'width': w, 'height': h, 'camera': frame.get('camera_id') or 'unknown',
               'site': frame.get('site_id'), 'captured_at': frame.get('captured_at'), 'batch_id': frame.get('batch_id'),
               'source_object_key': storage_key, 'lighting': lighting, 'brightness': round(brightness, 3),
               'chroma': round(chroma, 3), 'density': density, 'person_boxes': n,
               'annotation_id': ann['id'], 'annotation_updated_at': ann.get('updated_at'),
               'annotation_digest': common.digest(ann['result']), 'label_sha256': hashlib.sha256(label.encode()).hexdigest(),
               'annotations': annotations}
        return rec, None

    total = None
    page_number = 1
    seen = set()
    with ThreadPoolExecutor(max_workers=4) as pool:
        while True:
            response = session.get(common.BASE + '/api/tasks/', params={'project': 34, 'page_size': 75, 'page': page_number}, timeout=90)
            response.raise_for_status()
            page = response.json()
            total = page['total'] if total is None else total
            if page['total'] != total:
                raise RuntimeError('Project task count changed during sync; rerun for a consistent snapshot.')
            tasks = page['tasks']
            for rec, excluded in pool.map(fetch, tasks):
                if rec:
                    assert rec['task_id'] not in seen
                    seen.add(rec['task_id'])
                    snapshot['tasks'].append(rec)
                else:
                    snapshot['excluded'].append(excluded)
            snapshot['listed_tasks'] = len(snapshot['tasks']) + len(snapshot['excluded'])
            if page_number % 5 == 0 or snapshot['listed_tasks'] >= total:
                save(STATE, snapshot)
                print('SYNC', snapshot['listed_tasks'], '/', total, 'submitted', len(snapshot['tasks']), 'excluded', len(snapshot['excluded']), flush=True)
            if snapshot['listed_tasks'] >= total:
                break
            assert tasks
            page_number += 1
    snapshot.update(completed_at_utc=datetime.now(timezone.utc).isoformat(), source_task_count=total, sync_complete=True)
    save(STATE, snapshot)
    print('SYNC_COMPLETE', len(snapshot['tasks']), flush=True)


def build():
    state = common.read(STATE)
    assert state.get('sync_complete')
    records = state['tasks']
    # Exact hash overlap with existing evaluation datasets stays out of training.
    test_hashes = set()
    for folder in [ROOT / 'evaluation', ROOT / 'dataset/universal_golden_test_1200']:
        for p in folder.rglob('*'):
            if p.suffix.lower() in {'.jpg', '.jpeg', '.png', '.bmp'} and 'images' in p.parts:
                test_hashes.add(hashlib.sha256(p.read_bytes()).hexdigest())
    excluded = list(state['excluded'])
    groups = defaultdict(list)
    for rec in records:
        if rec['sha256'] in test_hashes:
            excluded.append({'task_id': rec['task_id'], 'reason': 'exact_image_overlap_existing_test'})
        else:
            groups[rec['sha256']].append(rec)
    unique = []
    for sha, group in groups.items():
        best = max(group, key=lambda r: (r.get('annotation_updated_at') or '', r['task_id']))
        unique.append(best)
        for rec in group:
            if rec is not best:
                excluded.append({'task_id': rec['task_id'], 'reason': 'exact_duplicate_latest_annotation_retained', 'retained_task_id': best['task_id']})
    assert len(unique) >= 3000, f'Only {len(unique)} eligible unique images; cannot create 3000.'
    assert all(r['camera'] != 'unknown' for r in unique), 'Resolve camera metadata before balancing.'
    # Nested water-filling: equal camera counts until a camera exhausts its data;
    # then equal lighting, density and source batches within each camera.
    pools = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(list))))
    for rec in unique:
        pools[rec['camera']][rec['lighting']][rec['density']][rec.get('batch_id') or 'unknown'].append(rec)
    rng = random.Random(SEED)
    for lights in pools.values():
        for densities in lights.values():
            for batches in densities.values():
                for rows in batches.values():
                    rows.sort(key=lambda r: (r.get('captured_at') or '', r['task_id']))
                    rng.shuffle(rows)
    camera_n, light_n, density_n, batch_n = Counter(), Counter(), Counter(), Counter()
    camera_tie = {c: rng.random() for c in sorted(pools)}
    order = []
    total_background = sum(r['person_boxes'] == 0 for r in unique)
    total_positive = len(unique) - total_background
    selected_background = 0
    while pools:
        tier = next((n for n in [500, 1000, 3000] if len(order) < n), None)
        if tier is None:
            allow_background = allow_positive = True
        else:
            bg_target = min(total_background, round(tier * .25))
            if tier - bg_target > total_positive:
                bg_target = tier - total_positive
            allow_background = selected_background < bg_target
            allow_positive = len(order) - selected_background < tier - bg_target
        def allowed(density):
            return allow_background if density == 'background' else allow_positive
        candidates = {c: {light: [d for d in densities if allowed(d)]
                          for light, densities in lights.items() if any(allowed(d) for d in densities)}
                      for c, lights in pools.items()}
        candidates = {c: lights for c, lights in candidates.items() if lights}
        assert candidates, 'Insufficient samples for the nested foreground/background targets.'
        c = min(candidates, key=lambda x: (camera_n[x], camera_tie[x]))
        light = min(candidates[c], key=lambda x: (light_n[c, x], x))
        density = min(candidates[c][light], key=lambda x: (density_n[c, light, x], x))
        batch = min(pools[c][light][density], key=lambda x: (batch_n[c, light, density, x], x))
        rows = pools[c][light][density][batch]
        chosen = rows.pop()
        order.append(chosen)
        selected_background += chosen['person_boxes'] == 0
        camera_n[c] += 1
        light_n[c, light] += 1
        density_n[c, light, density] += 1
        batch_n[c, light, density, batch] += 1
        if not rows:
            del pools[c][light][density][batch]
        if not pools[c][light][density]:
            del pools[c][light][density]
        if not pools[c][light]:
            del pools[c][light]
        if not pools[c]:
            del pools[c]
    summary = {'source_project': 34, 'source_tasks': state['source_task_count'], 'submitted_tasks': len(records),
               'seed': SEED, 'nested': True, 'train_only': True, 'new_test_or_val_created': False,
               'lighting_method': 'IR/grayscale: mean RGB channel spread <5; dark color: luminance <65/255; otherwise day color. Visual proxy, not guaranteed time of day.',
               'balance_method': 'Equal camera allocation up to availability; equal lighting/density/source-batch allocation within camera; deterministic shuffle within batch.',
               'background_target_small_subsets': '25 percent submitted empty annotations, limited by source availability; remaining images contain people.',
               'full_policy': 'All eligible unique submitted images; original distribution retained, no duplication to force equal cameras.',
               'subsets': {}, 'excluded_counts': dict(Counter(r['reason'] for r in excluded)), 'excluded': excluded}
    included_images = {Path(r['image']).name for r in unique}
    included_labels = {Path(r['label']).name for r in unique}
    # Remove only files created in this fresh export which were excluded by the build.
    for sub, names in [('images', included_images), ('labels', included_labels)]:
        folder = (DEST / 'full' / sub).resolve()
        assert folder.is_relative_to(DEST.resolve())
        for p in folder.iterdir():
            if p.is_file() and p.name not in names:
                p.unlink()
    for name, size in [('500', 500), ('1000', 1000), ('3000', 3000), ('full', len(order))]:
        selected = order[:size]
        dest = DEST / name
        for sub in ['images', 'labels']:
            (dest / sub).mkdir(parents=True, exist_ok=True)
        for rec in selected:
            for kind, sub in [('image', 'images'), ('label', 'labels')]:
                src = DEST / rec[kind]
                target = dest / sub / src.name
                if target == src:
                    continue
                shutil.copy2(src, target)
        fields = ['task_id', 'camera', 'lighting', 'density', 'person_boxes', 'captured_at', 'batch_id', 'sha256', 'annotation_id', 'annotation_updated_at']
        with (dest / 'manifest.csv').open('w', encoding='utf-8-sig', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(selected)
        summary['subsets'][name] = {'images': size, 'person_boxes': sum(r['person_boxes'] for r in selected),
                                    'cameras': dict(sorted(Counter(r['camera'] for r in selected).items())),
                                    'lighting': dict(Counter(r['lighting'] for r in selected)), 'density': dict(Counter(r['density'] for r in selected))}
        assert len(list((dest / 'images').iterdir())) == size
        assert len(list((dest / 'labels').iterdir())) == size
        print('BUILT', name, size, summary['subsets'][name]['lighting'], flush=True)
    summary['completed_at_utc'] = datetime.now(timezone.utc).isoformat()
    save(DEST / 'summary.json', summary)
    print('COMPLETE', str(DEST), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('phase', choices=['sync', 'build'])
    args = parser.parse_args()
    sync() if args.phase == 'sync' else build()

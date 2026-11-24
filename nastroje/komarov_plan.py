"""Připraví dnešní kresbu vedle zachované plánované podoby Dornychu.

Po běžném renderu a dzi.py spusť python -m nastroje.komarov_plan [složka s původním build].
Přepočítá dotčené zdrojové dlaždice a do webové pyramidy zapíše rozdíly.
"""
import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
from datetime import datetime

import numpy as np
from PIL import Image

import geo
from dzi import save

VARIANTS = ('summer', 'spring', 'autumn', 'winter', 'lights')
WORK = Path('build/komarov-bez-planu')
PRESENT, PLANNED = WORK / 'present', WORK / 'planned'
SITE = Path('site')
Image.MAX_IMAGE_PIXELS = None


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def prepare(source):
    scene = read_json(source / 'scene.json')
    records = read_json(SITE / 'overlay/c0_0.json')['buildings']
    ids = {int(b['id'].split(':')[1]) for b in records if b.get('name', '').startswith('Dornych – ')}
    excluded = [b for b in scene['buildings'] if b['id'] in ids]
    if not ids or {b['id'] for b in excluded} != ids:
        raise ValueError('Ruční model Dornychu se neshoduje s vrstvou budov.')
    for directory, buildings in (
        (PLANNED, scene['buildings']),
        (PRESENT, [b for b in scene['buildings'] if b['id'] not in ids]),
    ):
        directory.mkdir(parents=True, exist_ok=True)
        (directory / 'scene.json').write_text(
            json.dumps({**scene, 'buildings': buildings}, separators=(',', ':')), encoding='utf-8')
        for name in [f'ground_{season}.png' for season in VARIANTS[:-1]] + ['lightmap.png']:
            shutil.copyfile(source / name, directory / name)

    xs, ys = zip(*(point for b in excluded for point in b['p']))
    # Rezerva pokrývá stín (slunce od severovýchodu) i výšku nástaveb.
    bounds = [geo.view(x, y, z)[:2]
              for x in (min(xs) - 120, max(xs) + 25)
              for y in (min(ys) - 25, max(ys) + 120)
              for z in (min(b['g'] for b in excluded) - 10, max(b['e'] + b['rh'] for b in excluded) + 25)]
    vx, vy = zip(*bounds)
    info = read_json(source / 'tiles_summer/info.json')
    tile, mpp = info['tile'], info['mpp']
    cols = range(max(0, int((min(vx) - info['x0']) / mpp / tile)),
                 min(info['cols'], math.ceil((max(vx) - info['x0']) / mpp / tile)))
    rows = range(max(0, int((info['y1'] - max(vy)) / mpp / tile)),
                 min(info['rows'], math.ceil((info['y1'] - min(vy)) / mpp / tile)))
    names = [f'{x}_{y}' for y in rows for x in cols]
    print('Dornych:', len(excluded), 'ručních částí, zdrojové dlaždice:', ', '.join(names), flush=True)
    return names


def render(directory, variant, names, info):
    mode = 'lights' if variant == 'lights' else 'day'
    season = 'autumn' if variant == 'lights' else variant
    subprocess.run(['node', 'render.mjs', f"mpp={info['mpp']}", f"tile={info['tile']}", 'alpha=1', 'software=1', 'shadow=small',
                    f"gx0={info['x0']}", f"gy1={info['y1']}",
                    f'dir={directory.as_posix()}', f'out={(directory / ("tiles_" + variant)).as_posix()}',
                    f'season={season}', f'mode={mode}', 'tiles=' + ';'.join(names)], check=True)


def patch_pyramid(source, variant, names, descriptor):
    info = read_json(source / f'tiles_{variant}/info.json')
    present, planned = (directory / f'tiles_{variant}' for directory in (PRESENT, PLANNED))
    if any(read_json(directory / 'info.json') != info for directory in (present, planned)):
        raise ValueError(f'Neshodné souřadnice rendereru: {variant}')
    width, height, tile = (info[key] for key in ('width', 'height', 'tile'))
    positions = [(int(x) * tile, int(y) * tile) for x, y in (name.split('_') for name in names)]
    left, top = map(min, zip(*positions))
    right = max(x for x, _ in positions) + tile
    bottom = max(y for _, y in positions) + tile
    size = right - left, bottom - top
    content = Image.new('RGBA', size)
    mask = Image.new('L', size)
    for name, (x, y) in zip(names, positions):
        old, new = (np.asarray(Image.open(directory / f'{name}.png').convert('RGBA'))
                    for directory in (planned, present))
        if variant != 'lights' and (not old[..., 3].any() or not new[..., 3].any()):
            raise ValueError(f'Prázdná kresba rendereru: {variant} {name}')
        diff = (old != new).any(axis=2) & ((old[..., 3] != 0) | (new[..., 3] != 0))
        content.paste(Image.fromarray(new), (x - left, y - top))
        mask.paste(Image.fromarray(diff.astype('uint8') * 255), (x - left, y - top))
    bounds = mask.getbbox()
    if bounds is None:
        raise ValueError(f'Chybí očekávaná změna kresby: {variant}')
    print(variant, 'změněné pixely', mask.histogram()[255], 'oblast', bounds, flush=True)

    max_level = math.ceil(math.log2(max(width, height)))
    web_tile = int(descriptor['TileSize'])
    updated = []
    for level in range(max_level + 1):
        divisor = 2 ** (max_level - level)
        w, h = math.ceil(width / divisor), math.ceil(height / divisor)
        fx, fy = width / w, height / h
        x0 = max(math.ceil(left / fx), math.floor((left + bounds[0]) / fx) - 1)
        y0 = max(math.ceil(top / fy), math.floor((top + bounds[1]) / fy) - 1)
        x1 = min(w, math.floor(right / fx), math.ceil((left + bounds[2]) / fx) + 1)
        y1 = min(h, math.floor(bottom / fy), math.ceil((top + bounds[3]) / fy) + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        for tx in range(x0 // web_tile, math.ceil(x1 / web_tile)):
            for ty in range(y0 // web_tile, math.ceil(y1 / web_tile)):
                ax, ay = tx * web_tile, ty * web_tile
                x, y = max(x0, ax), max(y0, ay)
                endx, endy = min(x1, ax + web_tile), min(y1, ay + web_tile)
                region = x * fx - left, y * fy - top, endx * fx - left, endy * fy - top
                dims = endx - x, endy - y
                delta = np.asarray(mask.resize(dims, Image.Resampling.BOX, box=region)) != 0
                if not delta.any():
                    continue
                path = f'{level}/{tx}_{ty}.webp'
                day = SITE / descriptor['Url'] / path
                alt = SITE / 'tiles/plan' / variant / path
                alt.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(day, alt)
                image = np.array(Image.open(alt).convert('RGBA'))
                segment = image[y - ay:endy - ay, x - ax:endx - ax]
                segment[delta] = np.asarray(content.resize(dims, Image.Resampling.BOX, box=region))[delta]
                save(Image.fromarray(image), str(day.with_suffix('.png')))
                updated.append(path)
    return updated


def rebuild_previews(manifest):
    base = manifest['base']
    for season in VARIANTS[:-1]:
        chunks = [(manifest[season], base['x0'], base['y1'])]
        chunks.extend((c[season], c[season]['x0'], c[season]['y1'])
                      for c in manifest['chunks'].values() if season in c)
        x0 = min(x for _, x, _ in chunks)
        y1 = max(y for _, _, y in chunks)
        # Poměr 1:8 odpovídá úrovni Deep Zoom, kterou lze složit bez velké alokace.
        factor = 8
        mpp = base['mpp'] * factor
        images = []
        for chunk, x, y in chunks:
            im = chunk['Image']
            size = tuple(int(im['Size'][key]) for key in ('Width', 'Height'))
            level = math.ceil(math.log2(max(size))) - 3
            w, h = (math.ceil(v / factor) for v in size)
            tile = int(im['TileSize'])
            layer = Image.new('RGBA', (w, h))
            for tx in range(math.ceil(w / tile)):
                for ty in range(math.ceil(h / tile)):
                    path = SITE / im['Url'] / str(level) / f'{tx}_{ty}.webp'
                    with Image.open(path) as image:
                        layer.paste(image, (tx * tile, ty * tile))
            images.append((layer, round((x - x0) / mpp), round((y1 - y) / mpp)))
        w = max(image.width + x for image, x, _ in images)
        h = max(image.height + y for image, _, y in images)
        full = Image.new('RGBA', (w, h))
        for image, x, y in images:
            full.alpha_composite(image, (x, y))
        folder = SITE / 'preview'
        folder.mkdir(exist_ok=True)
        out_w, out_h = 2400, round(h * 2400 / w)
        full.resize((out_w, out_h), Image.Resampling.BOX).save(folder / f'{season}.webp', 'WEBP', quality=82)
        meta = {'x0': x0, 'y1': y1, 'mpp': mpp * w / out_w, 'w': out_w, 'h': out_h}
        (folder / f'{season}.json').write_text(json.dumps(meta), encoding='utf-8')


def restore_planned_tiles(path, manifest):
    """Vrátí úplnou kresbu před dílčím renderem. Zálohy ponechá do přepisu."""
    for variant, names in manifest.get('plan', {}).items():
        descriptor = manifest[variant]['Image']
        for name in names:
            original = SITE / 'tiles/plan' / variant / name
            shutil.copyfile(original, SITE / descriptor['Url'] / name)
    if 'plan' in manifest:
        del manifest['plan']
        manifest.pop('planVer', None)
        temporary = path.with_suffix('.tmp')
        temporary.write_text(json.dumps(manifest, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?', type=Path, default=Path('build'))
    parser.add_argument('--prepared', action='store_true', help='použije již vyrenderované náhradní dlaždice')
    parser.add_argument('--restore', action='store_true', help='vrátí úplnou kresbu pro další dílčí render')
    args = parser.parse_args()
    path = SITE / 'tiles.json'
    if args.restore:
        if path.is_file():
            restore_planned_tiles(path, read_json(path))
        return
    manifest = read_json(path)
    if manifest.get('plan'):
        raise SystemExit('V pyramidě už je varianta Dornychu. Nejdřív obnov původní kresbu.')
    names = prepare(args.source)
    if not args.prepared:
        for variant in VARIANTS:
            info = read_json(args.source / f'tiles_{variant}/info.json')
            for directory in (PLANNED, PRESENT):
                render(directory, variant, names, info)
    manifest['plan'] = {variant: patch_pyramid(args.source, variant, names, manifest[variant]['Image'])
                        for variant in VARIANTS}
    version = datetime.now().strftime('%Y%m%d%H%M%S')
    manifest['planVer'] = version
    # Podklady před přepínačem plánované podoby obsahují Dornych přímo. Po nahrazení
    # části dlaždic musí mít tato varianta i mapové náhledy novou verzi v mezipaměti.
    for variant in VARIANTS:
        manifest[variant]['ver'] = version
    manifest['ver'] = version
    rebuild_previews(manifest)
    path.write_text(json.dumps(manifest, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


if __name__ == '__main__':
    main()

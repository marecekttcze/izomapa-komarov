"""Stáhne a ořízne datové vrstvy Komárova. Spusť python -m nastroje.komarov_vrstvy."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from shapely import make_valid
from shapely.geometry import box, shape
from shapely.ops import transform, unary_union

import geo

OUT = Path('build/komarov-vrstvy.json')
ITEMS = {
    'cadastre': '8c797c879ff544359dd7798ba10e302d',
    'q100': '9b0de9eb8d3c4775b340b2cbbe1c78ca',
    'q20': '4271b34e889346b9b4d0d742cc285a06',
    'q5': '1fe43c12555842708da1302e4eea452c',
    'active': 'c201ae39acbe40a3a0f51a7cebd7304c',
    'noise': 'a5ad8e597ff64bfb8a0d794e78c10512',
}
NOISE_COLORS = ['#f4e46c', '#ffc14e', '#ff963b', '#ef632e', '#d92f3e', '#b62162', '#802281', '#512277']


def get_json(url, **params):
    request = Request(url + '?' + urlencode(params), headers={'User-Agent': 'izomapa-komarov'})
    with urlopen(request, timeout=90) as response:
        data = json.load(response)
    if 'error' in data:
        raise ValueError(f"{url}: {data['error']['message']}")
    return data


def fetch(item):
    key, ident = item
    meta = get_json(f'https://www.arcgis.com/sharing/rest/content/items/{ident}', f='json')
    where = 'kod = 611026' if key == 'cadastre' else '1=1'
    fields = 'db_low,db_high' if key == 'noise' else 'datum_exportu'
    west, east, south, north = geo.bbox_lonlat(0)
    data = get_json(
        meta['url'].rstrip('/') + '/0/query',
        f='geojson', where=where, outFields=fields, outSR=4326, inSR=4326,
        geometry=','.join(map(str, (west, south, east, north))),
        geometryType='esriGeometryEnvelope', spatialRel='esriSpatialRelIntersects',
        returnGeometry='true', geometryPrecision=7,
    )
    features = data['features']
    if not features or data.get('exceededTransferLimit') or data.get('properties', {}).get('exceededTransferLimit'):
        raise ValueError(f'Chybějící nebo neúplná data: {key}')
    dates = sorted({f['properties']['datum_exportu'] for f in features if f['properties'].get('datum_exportu')})
    if 'CC BY' not in meta.get('licenseInfo', ''):
        raise ValueError(f'Změnily se licenční údaje: {key}')
    source = {
        'name': meta['title'].split(' / ')[0],
        'url': f'https://data.brno.cz/datasets/{ident}',
        'date': ', '.join(dates) if dates else '2022',
    }
    return key, features, source


def parts(geometry, kind):
    if geometry.is_empty:
        return
    if geometry.geom_type == kind:
        yield geometry
    elif hasattr(geometry, 'geoms'):
        for part in geometry.geoms:
            yield from parts(part, kind)


def clipped(features, coverage, lines=False):
    results = []
    for feature in features:
        geometry = make_valid(transform(geo.to_local, shape(feature['geometry'])))
        polygons = unary_union(list(parts(geometry, 'Polygon')))
        results.append((polygons.boundary if lines else polygons).intersection(coverage))
    return unary_union(results)


def coordinates(line):
    return [[round(x, 2), round(y, 2)] for x, y in line.segmentize(12).coords]


def band(geometry, label, color, style='fill'):
    geometry = geometry.simplify(0.35, preserve_topology=True)
    if style == 'fill':
        paths = [[coordinates(p.exterior), *(coordinates(r) for r in p.interiors)]
                 for p in parts(geometry, 'Polygon')]
    else:
        paths = [[coordinates(p)] for p in parts(geometry, 'LineString')]
    if not paths:
        raise ValueError(f'Vrstva je po ořezu prázdná: {label}')
    return {'label': label, 'color': color, 'style': style, 'paths': paths}


def main():
    with ThreadPoolExecutor(max_workers=len(ITEMS)) as pool:
        downloaded = list(pool.map(fetch, ITEMS.items()))
    features = {key: values for key, values, _ in downloaded}
    sources = {key: source for key, _, source in downloaded}
    coverage = unary_union([
        box(x - geo.HALF, y - geo.HALF, x + geo.HALF, y + geo.HALF)
        for x, y in map(geo.chunk_center, geo.CHUNKS)
    ])
    q100, q20, q5 = [clipped(features[key], coverage) for key in ('q100', 'q20', 'q5')]
    noise_bands = []
    for feature in sorted(features['noise'], key=lambda f: f['properties']['db_low']):
        low = feature['properties']['db_low']
        high = feature['properties']['db_high']
        if low not in range(50, 86, 5) or high != low + 4:
            raise ValueError(f'Neočekávané hlukové pásmo: {low}–{high} dB')
        geometry = clipped([feature], coverage)
        if not geometry.is_empty:
            noise_bands.append(band(geometry, f'{low}–{high} dB', NOISE_COLORS[(low - 50) // 5]))
    if not noise_bands:
        raise ValueError('Ve výřezu chybí hluková pásma.')
    groups = [
        {
            'id': 'flood', 'name': 'Záplavová území',
            'description': 'Rozsah modelovaných povodní Q5, Q20 a Q100 a vymezená aktivní zóna. Tmavší modrá označuje častější scénář. Jde o vymezená území, aktuální stav vody se zde nesleduje.',
            'credit': 'Statutární město Brno, Povodí Moravy',
            'sources': [sources[key] for key in ('q5', 'q20', 'q100', 'active')],
            'bands': [
                band(q100.difference(q20.union(q5)), 'Q100 · stoletá voda', '#8fdfff'),
                band(q20.difference(q5), 'Q20 · dvacetiletá voda', '#36b5ec'),
                band(q5, 'Q5 · pětiletá voda', '#1368db'),
                band(clipped(features['active'], coverage, lines=True), 'Aktivní zóna', '#d19cff', 'dashed'),
            ],
        },
        {
            'id': 'noise', 'name': 'Hluk 2022',
            'description': 'Pásma Lden v decibelech ze strategického hlukového mapování 2022. Lden shrnuje den, večer a noc. Barvy odpovídají intervalům v datech a ukazují dlouhodobou modelovanou zátěž.',
            'credit': 'Statutární město Brno, Ministerstvo zdravotnictví ČR',
            'sources': [sources['noise']], 'bands': noise_bands,
        },
        {
            'id': 'cadastre', 'name': 'Hranice katastru Komárova',
            'description': 'Hranice katastrálního území Komárov (kód 611026). Viditelná je část hranice uvnitř výřezu mapy.',
            'credit': 'Statutární město Brno',
            'sources': [sources['cadastre']],
            'bands': [band(clipped(features['cadastre'], coverage, lines=True), 'Hranice katastru', '#ffe183', 'line')],
        },
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix('.tmp')
    temp.write_text(json.dumps({'downloaded': date.today().isoformat(), 'groups': groups},
                               ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    temp.replace(OUT)
    for group in groups:
        print(group['name'], len(group['bands']), 'položek legendy,',
              sum(len(b['paths']) for b in group['bands']), 'geometrií')


if __name__ == '__main__':
    main()

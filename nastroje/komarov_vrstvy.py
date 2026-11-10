"""Stáhne a ořízne datové vrstvy Komárova. Spusť python -m nastroje.komarov_vrstvy."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import json
import re
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit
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


def query(service, where, fields):
    west, east, south, north = geo.bbox_lonlat(0)
    data = get_json(
        service.rstrip('/') + '/query',
        f='geojson', where=where, outFields=fields, outSR=4326, inSR=4326,
        geometry=','.join(map(str, (west, south, east, north))),
        geometryType='esriGeometryEnvelope', spatialRel='esriSpatialRelIntersects',
        returnGeometry='true', geometryPrecision=7,
    )
    features = data['features']
    if not features or data.get('exceededTransferLimit') or data.get('properties', {}).get('exceededTransferLimit'):
        raise ValueError(f'Chybějící nebo neúplná data: {service}')
    return features


def catalog(ident):
    meta = get_json(f'https://www.arcgis.com/sharing/rest/content/items/{ident}', f='json')
    if 'CC BY' not in meta.get('licenseInfo', ''):
        raise ValueError(f'Změnily se licenční údaje: {ident}')
    return meta, f'https://data.brno.cz/datasets/{ident}'


def fetch(item):
    key, ident = item
    meta, url = catalog(ident)
    where = 'kod = 611026' if key == 'cadastre' else '1=1'
    fields = 'db_low,db_high' if key == 'noise' else 'datum_exportu'
    features = query(meta['url'].rstrip('/') + '/0', where, fields)
    dates = export_dates(features, 'datum_exportu')
    source = {
        'name': meta['title'].split(' / ')[0],
        'url': url,
        'date': dates or '2022',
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


HERITAGE_MAP = 'https://gis.brno.cz/mapa/pamatkova-pece/'
HERITAGE_CATALOG = 'https://gis.brno.cz/ost/edas/public/dcf6ad10-f34c-45b4-aa48-d587256ad3a4'
ART_ITEM = '0df6fffba75c41ea919c480c975cdbf7'
PROJECT_ITEM = '87078374aef145fa8492c76dfd335201'
DORNYCH = 'https://dornych.cz/'


def export_dates(features, field):
    return ', '.join(sorted({f['properties'][field] for f in features if f['properties'].get(field)}))


def sources(*links):
    return [{'nazev': name, 'url': url} for name, url in links if url and urlsplit(url).scheme in ('https', 'http')]


def local_shape(feature, coverage):
    return make_valid(transform(geo.to_local, shape(feature['geometry']))).intersection(coverage)


def marker(point, title, rows, links, story=None):
    data = {'xy': [round(point.x, 2), round(point.y, 2)], 'title': title, 'rows': rows, 'sources': links}
    if story:
        data['story'] = story
    return data


def points_group(key, title, description, credit, references, label, color, symbol, markers):
    if not markers:
        raise ValueError(f'Po ořezu chybí body vrstvy: {title}')
    return {
        'id': key, 'name': title, 'description': description, 'credit': credit, 'sources': references,
        'bands': [{'label': label, 'color': color, 'symbol': symbol, 'style': 'point', 'paths': []}],
        'markers': markers,
    }


def heritage(coverage):
    root = 'https://gis.brno.cz/ags2/rest/services/PUBLIC/opp_pamatkova_pece/MapServer'
    features = query(root + '/1', 'chraneno = 1',
                     'nazevprvku,nazevprstavu,typochranynazev,rejstrikovecislouskp,prolink,datum_naz')
    markers = []
    for feature in features:
        point = local_shape(feature, coverage)
        if point.is_empty:
            continue
        a = feature['properties']
        title = a['nazevprvku'] or a['nazevprstavu']
        catalog_url = 'https://pamatkovykatalog.cz/' + quote(a['prolink']) if a.get('prolink') else None
        story = 'Kostel svatého Jiljí' if 'jiljí' in title.casefold() else None
        markers.append(marker(point, story or title[0].upper() + title[1:],
                              [('Ochrana', a['typochranynazev']), ('Rejstříkové číslo', a['rejstrikovecislouskp'])],
                              sources(('Památkový katalog NPÚ', catalog_url), ('Památková péče města Brna', HERITAGE_MAP)), story))
    return points_group(
        'heritage', 'Památky', 'Chráněné kulturní památky z městské mapy památkové péče. Bod označuje evidované místo.',
        'Statutární město Brno, Národní památkový ústav',
        [{'name': 'Památky · katalog města Brna', 'url': HERITAGE_CATALOG, 'date': export_dates(features, 'datum_naz')},
         {'name': 'Památková péče · mapa', 'url': HERITAGE_MAP, 'date': 'zdroj polohy a ochrany'}],
        'Kulturní památka', '#ffda86', 'P', markers)


def art(coverage):
    meta, url = catalog(ART_ITEM)
    features = query(meta['url'].rstrip('/') + '/0', '1=1',
                     'nazev,typ,druh,material,autor_dila,rok_vytvoreni,umisteni,popis_objektu,adresa_ulice,'
                     'adresa_cislo_orientacni,url_odkaz_enc,url_odkaz_katalog,datum_exportu')
    markers = []
    for feature in features:
        point = local_shape(feature, coverage)
        a = feature['properties']
        location = a.get('umisteni') or ''
        if point.is_empty or not a.get('nazev') or re.search(r'uvnitř|interiér|v chodbě', location, re.I):
            continue
        if re.search(r'(?:odstraněn[oaý]?|demontován[oaý]?|zanikl[oaý]?)', a.get('popis_objektu') or '', re.I):
            continue
        address = ' '.join(str(v) for v in (a.get('adresa_ulice'), a.get('adresa_cislo_orientacni')) if v)
        markers.append(marker(
            point, a['nazev'], [('Druh', a.get('typ') or a.get('druh')), ('Autor', a.get('autor_dila')),
                                ('Rok', a.get('rok_vytvoreni')), ('Materiál', a.get('material')), ('Adresa', address)],
            sources(('Encyklopedie dějin města Brna', a.get('url_odkaz_enc')),
                    ('Katalog objektu', a.get('url_odkaz_katalog')), ('Městská evidence objektů', url))))
    return points_group(
        'art', 'Sochy a drobná architektura',
        'Výběr z městské evidence, například sochy, pamětní desky, kašny a kříže. Položky výslovně vedené jako interiérové nebo s poznámkou o odstranění či zániku jsou vynechané.',
        'Statutární město Brno',
        [{'name': 'Objekty drobné architektury', 'url': url, 'date': export_dates(features, 'datum_exportu')}],
        'Socha nebo drobná architektura', '#ffabd9', 'S', markers)


def projects(coverage):
    meta, url = catalog(PROJECT_ITEM)
    features = query(meta['url'].rstrip('/') + '/0', "stav IN ('v_realizaci', 'planovany')",
                     'nazev_projektu,developer_investor,architekt,web_projektu,stav,typ_projektu')
    date_label = datetime.fromtimestamp(meta['modified'] / 1000, timezone.utc).strftime('%d. %m. %Y')
    catalog_source = {'name': 'Co bude Brno · stavební projekty', 'url': url, 'date': f'aktualizace katalogu {date_label}'}
    status = {'v_realizaci': 'V realizaci', 'planovany': 'Plánovaný'}
    markers = {key: [] for key in status}
    shapes = {key: [] for key in status}
    for feature in features:
        area = local_shape(feature, coverage)
        if area.is_empty:
            continue
        a = feature['properties']
        title, stage = a['nazev_projektu'], a['stav']
        if not title:
            continue
        point = area.representative_point()
        links = sources(('Web projektu', a.get('web_projektu')), ('Městská evidence projektů', url))
        shapes[stage].append(area)
        markers[stage].append(marker(
            point, 'Dornych – probíhající stavba' if title == 'Dornych' else title,
            [('Stav podle města', status[stage]), ('Druh projektu', a.get('typ_projektu')),
             ('Investor', a.get('developer_investor')), ('Architekt', a.get('architekt'))], links))
        if title == 'Dornych':
            shapes['planovany'].append(area)
            markers['planovany'].append(marker(
                point, 'Dornych – plánovaná podoba',
                [('Stav podle města', status[stage]), ('Zobrazení', 'Model budoucího areálu')],
                sources(('Projekt Dornych', DORNYCH), ('Městská evidence projektů', url)),
                'Dornych – plánovaná podoba'))
    groups = []
    for stage, key, title, description, label, color, symbol in (
        ('v_realizaci', 'projects', 'Stavby v realizaci',
         'Rozpracované projekty ve výřezu mapy podle evidence města. Obrys ukazuje evidovaný rozsah stavby.',
         'Projekt v realizaci', '#ff9b55', 'R'),
        ('planovany', 'planned', 'Plánované stavby',
         'Plánované projekty ve výřezu mapy podle evidence města. U Dornychu tato vrstva ukazuje plánovanou podobu areálu. Samotná stavba už probíhá.',
         'Plánovaný projekt nebo budoucí podoba', '#80ecf5', 'B'),
    ):
        references = [catalog_source]
        if key == 'planned':
            references.append({'name': 'Dornych · investor', 'url': DORNYCH, 'date': 'podoba projektu a informace o výstavbě'})
        group = points_group(key, title, description, 'Statutární město Brno', references,
                             label, color, symbol, markers[stage])
        outlines = unary_union([p.boundary for area in shapes[stage] for p in parts(area, 'Polygon')])
        group['bands'].append(band(outlines, 'Evidovaný rozsah projektu', color, 'dashed'))
        groups.append(group)
    return groups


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
    with ThreadPoolExecutor(max_workers=3) as pool:
        h = pool.submit(heritage, coverage)
        a = pool.submit(art, coverage)
        p = pool.submit(projects, coverage)
        groups.extend([h.result(), a.result(), *p.result()])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix('.tmp')
    temp.write_text(json.dumps({'downloaded': date.today().isoformat(), 'groups': groups},
                               ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    temp.replace(OUT)
    for group in groups:
        print(group['name'], len(group['bands']), 'položek legendy,',
              sum(len(b['paths']) for b in group['bands']), 'geometrií,', len(group.get('markers', [])), 'bodů')


if __name__ == '__main__':
    main()

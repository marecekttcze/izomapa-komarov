"""Stáhne a ořízne datové vrstvy Komárova. Spusť python -m nastroje.komarov_vrstvy."""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
import json
import re
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

from shapely import make_valid
from shapely.geometry import Polygon, box, shape
from shapely.ops import transform, unary_union
from shapely.strtree import STRtree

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


def surfaces(geometry, style, color):
    geometry = geometry.simplify(0.35, preserve_topology=True)
    paths = [[coordinates(p.exterior), *(coordinates(r) for r in p.interiors)]
             for p in parts(geometry, 'Polygon')]
    return {'style': style, 'color': color, 'paths': paths}


def building_roofs(scene_dir):
    roofs = []
    for chunk in geo.CHUNKS:
        folder = scene_dir if tuple(chunk) == (0, 0) else scene_dir / f'c{chunk[0]}_{chunk[1]}'
        scene = json.loads((folder / 'scene.json').read_text(encoding='utf-8'))
        cx, cy = scene['center']
        for building in scene['buildings']:
            geometry = make_valid(Polygon([(x + cx, y + cy) for x, y in building['p']]))
            if not geometry.is_empty and geometry.area > 12:
                roofs.append((geometry, building['e']))
    return roofs, STRtree([geometry for geometry, _ in roofs])


def heritage(coverage, scene_dir):
    root = 'https://gis.brno.cz/ags2/rest/services/PUBLIC/opp_pamatkova_pece/MapServer'
    fields = 'prstavid,nazevprvku,nazevprstavu,typochranynazev,rejstrikovecislouskp,prolink,datum_naz'
    area_fields = 'prstav_id,prstavnazev,typochranynazev,rejstrikovecislouskp,urlext,datum_naz'
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda item: query(root + item[0], 'chraneno = 1', item[1]),
                                [('/1', fields), ('/11', fields), ('/2', area_fields), ('/14', area_fields)]))
    roofs, index = building_roofs(scene_dir)
    points, areas, metadata = {}, defaultdict(list), {}
    for feature in results[0] + results[1]:
        location = local_shape(feature, coverage)
        if not location.is_empty:
            a = feature['properties']
            points[a['prstavid']] = location
            metadata[a['prstavid']] = a
    for feature in results[2] + results[3]:
        area = local_shape(feature, coverage)
        if not area.is_empty and area.area > 1:
            a = feature['properties']
            areas[a['prstav_id']].append(area)
            metadata.setdefault(a['prstav_id'], a)
    markers = []
    color = '#ffda86'
    for ident, a in metadata.items():
        area = unary_union(areas.get(ident, []))
        point = points[ident] if ident in points else area.representative_point()
        title = a.get('nazevprvku') or a.get('nazevprstavu') or a['prstavnazev']
        catalog_url = 'https://pamatkovykatalog.cz/' + quote(a['prolink']) if a.get('prolink') else a.get('urlext')
        story = 'Kostel svatého Jiljí' if 'jiljí' in title.casefold() else None
        place = marker(point, story or title[0].upper() + title[1:],
                       [('Ochrana', a['typochranynazev']), ('Rejstříkové číslo', a['rejstrikovecislouskp'])],
                       sources(('Památkový katalog NPÚ · detail a fotografie', catalog_url),
                               ('Památková péče města Brna', HERITAGE_MAP)), story)
        place['surfaces'] = []
        if not area.is_empty:
            place['surfaces'].append(surfaces(area, 'protected', color))
            # V areálu vybíráme pouze budovy, jejichž půdorys převážně leží v evidované ploše.
            paths, seen = [], set()
            for i in index.query(area):
                footprint, z = roofs[i]
                if area.intersection(footprint).area < 0.8 * footprint.area:
                    continue
                for poly in parts(footprint, 'Polygon'):
                    ring = tuple((round(x, 2), round(y, 2), z) for x, y in poly.exterior.coords)
                    if ring not in seen:
                        paths.append([ring])
                        seen.add(ring)
            if paths:
                place['surfaces'].append({'style': 'roof', 'color': color, 'paths': paths})
        markers.append(place)
    group = points_group(
        'heritage', 'Památky',
        'Zlatý obrys u okapů zvýrazňuje odpovídající budovu v izomapě. Průsvitná plocha vyznačuje evidovaný rozsah ochrany podle NPÚ. Karta obsahuje odkaz do Památkového katalogu.',
        'Statutární město Brno, Národní památkový ústav',
        [{'name': 'Mapa památkové péče · evidence města a NPÚ', 'url': HERITAGE_MAP,
          'date': export_dates(results[0] + results[2], 'datum_naz')},
         {'name': 'Kulturní památky · plošná data', 'url': root + '/2', 'date': 'územní rozsah ochrany'}],
        'Bod kulturní památky', color, 'P', markers)
    group['license'] = 'CC BY-SA 4.0'
    group['bands'].extend([
        {'label': 'Evidovaná plocha ochrany', 'style': 'protected', 'color': color, 'paths': []},
        {'label': 'Zvýrazněná budova v izomapě', 'style': 'roof', 'color': color, 'paths': []},
    ])
    return group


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


PROJECT_STYLES = {
    'construction': ('Probíhající výstavba', '#ffae63', 'R'),
    'public': ('Veřejné a městské záměry', '#83eaf4', 'V'),
    'private': ('Soukromé záměry', '#d9b8fc', 'S'),
    'other': ('Další záměry', '#b3e2c1', 'B'),
}


def projects(coverage):
    meta, url = catalog(PROJECT_ITEM)
    features = query(meta['url'].rstrip('/') + '/0', "stav IN ('v_realizaci', 'planovany')",
                     'nazev_projektu,developer_investor,architekt,web_projektu,stav,typ_projektu,typ_investice')
    date_label = datetime.fromtimestamp(meta['modified'] / 1000, timezone.utc).strftime('%d. %m. %Y')
    catalog_source = {'name': 'Co bude Brno · stavební projekty', 'url': url, 'date': f'aktualizace katalogu {date_label}'}
    status = {'v_realizaci': 'V realizaci', 'planovany': 'Plánovaný'}
    investments = {
        'soukroma': ('private', 'Soukromá'),
        'verejna': ('public', 'Veřejná'),
        'Strategicky_projekt_mesta_Brna': ('public', 'Strategický projekt města Brna'),
        'dame_na_vas': ('other', 'Participativní rozpočet Dáme na vás'),
    }
    markers = {key: [] for key in status}
    for feature in features:
        area = local_shape(feature, coverage)
        if area.is_empty or area.area < 1:
            continue
        a = feature['properties']
        title, stage = a['nazev_projektu'], a['stav']
        if not title:
            continue
        # Popisek patří do největší části, i když je projekt rozdělený na více ploch.
        point = max(parts(area, 'Polygon'), key=lambda part: part.area).representative_point()
        category, investment = investments.get(a['typ_investice'], ('other', None))
        kind = 'construction' if stage == 'v_realizaci' else category
        links = sources(('Web projektu', a.get('web_projektu')), ('Městská evidence projektů', url))
        place = marker(point, 'Dornych – probíhající stavba' if title == 'Dornych' else title,
                       [('Stav podle města', status[stage]), ('Investice', investment),
                        ('Druh projektu', (a.get('typ_projektu') or '').replace('_', ' ')),
                        ('Investor', a.get('developer_investor')), ('Architekt', a.get('architekt'))], links)
        place['category'] = kind
        place['surfaces'] = [surfaces(area, kind, PROJECT_STYLES[kind][1])]
        place['area'] = round(area.area)
        markers[stage].append(place)
        if title == 'Dornych':
            future = marker(point, 'Dornych – plánovaná podoba',
                            [('Stav podle města', status[stage]), ('Zobrazení', 'Model budoucího areálu')],
                            sources(('Projekt Dornych', DORNYCH), ('Městská evidence projektů', url)),
                            'Dornych – plánovaná podoba')
            future['category'] = 'private'
            future['surfaces'] = [surfaces(area, 'private', PROJECT_STYLES['private'][1])]
            future['area'] = round(area.area)
            markers['planovany'].append(future)
    groups = []
    for stage, key, title, description in (
        ('v_realizaci', 'projects', 'Stavby v realizaci',
         'Šrafování vyznačuje rozsah projektů v realizaci podle městské evidence. Kliknutí do plochy otevře kartu projektu.'),
        ('planovany', 'planned', 'Plánované stavby',
         'Barvy rozlišují veřejné, soukromé a další záměry. Plocha vyjadřuje rozsah záměru. U Dornychu se navíc zobrazí model budoucí podoby areálu. Samotná stavba už probíhá.'),
    ):
        references = [catalog_source]
        if key == 'planned':
            references.append({'name': 'Dornych · investor', 'url': DORNYCH, 'date': 'podoba projektu a informace o výstavbě'})
        group = points_group(key, title, description, 'Statutární město Brno', references,
                             title, '#80ecf5', 'B', markers[stage])
        group['bands'] = [
            {'label': label, 'color': color, 'symbol': symbol, 'style': category, 'paths': []}
            for category, (label, color, symbol) in PROJECT_STYLES.items()
            if any(place['category'] == category for place in markers[stage])
        ]
        groups.append(group)
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scenes', type=Path, default=Path('build'),
                        help='složka build obsahující zdrojové scény izomapy')
    options = parser.parse_args()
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
        h = pool.submit(heritage, coverage, options.scenes)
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

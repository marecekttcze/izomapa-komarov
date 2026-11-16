"""Místní podklady a veřejné aktuality pro izomapu. Obnova: python -m nastroje.komarov_mistni."""
from datetime import date, datetime, timedelta, timezone
from html import unescape
import json
from pathlib import Path
import re
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

TOWN = 'https://jih.brno.cz/'
TIC_DATA = 'https://data.brno.cz/datasets/mestobrno::akce-events'
TIC_API = 'https://services6.arcgis.com/fUWVlHWZNxUvTUh8/arcgis/rest/services/Events/FeatureServer/0/query'
FARM = 'https://biotopbrno.cz/jizansky-dvorek.php'
LOCAL = Path('assets/komarov-mistni.json')
SNAPSHOT = Path('build/komarov-aktualne.json')
NEWS_ARTICLES = re.compile(r'<article class="bno-news-list-item__wrapper">(.*?)</article>', re.S)
NEWS_LINK = re.compile(r'<h4>\s*<a href="(/w/[^"]+)">([^<]+)</a>', re.S)
NEWS_DATE = re.compile(r'<span class="bno-chip__inner">\s*(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def read_url(url):
    request = Request(url, headers={'User-Agent': 'izomapa-komarov'})
    with urlopen(request, timeout=7) as response:
        return response.read(2_000_000).decode('utf-8')


def text_label(value):
    return ' '.join(unescape(str(value or '')).split())


def links(*items):
    return [{'nazev': title, 'url': url} for title, url in items if urlsplit(url).scheme in ('https', 'http')]


def xy(at, camera):
    lat, lon = at
    return [round((lon - camera['lon0']) * camera['kx'], 2),
            round((lat - camera['lat0']) * camera['ky'], 2)]


def position_is_visible(pos, config):
    half = config['polovina']
    return any(abs(pos[0] - 2 * half * i) <= half and abs(pos[1] - 2 * half * j) <= half
               for i, j in config['ctverce'])


def as_day(epoch):
    return datetime.fromtimestamp(epoch / 1000, timezone.utc).date()


def event_window(today):
    return today - timedelta(days=30), today + timedelta(days=60)


def local_event(event, camera):
    return {
        'title': event['title'], 'xy': xy(event['at'], camera), 'start': event['date'], 'end': event.get('end', event['date']),
        'time': event.get('time'), 'town': event.get('town'), 'text': event.get('text'),
        'rows': [['Místo', event['address']]],
        'sources': links(('Oznámení městské části Brno-jih', event['url'])),
    }


def fetch_events(config, camera, today=None):
    today = today or date.today()
    first, last = event_window(today)
    half = config['polovina']
    west = camera['lon0'] + (min(i for i, _ in config['ctverce']) * 2 - 1) * half / camera['kx']
    east = camera['lon0'] + (max(i for i, _ in config['ctverce']) * 2 + 1) * half / camera['kx']
    south = camera['lat0'] + (min(j for _, j in config['ctverce']) * 2 - 1) * half / camera['ky']
    north = camera['lat0'] + (max(j for _, j in config['ctverce']) * 2 + 1) * half / camera['ky']
    args = {
        'f': 'geojson', 'outSR': 4326, 'inSR': 4326,
        'where': f"date_from >= DATE '{first}' AND date_from <= DATE '{last}' AND (date_to >= DATE '{today}' OR (date_to IS NULL AND date_from >= DATE '{today}'))",
        'geometry': ','.join(map(str, (west, south, east, north))),
        'geometryType': 'esriGeometryEnvelope', 'spatialRel': 'esriSpatialRelIntersects',
        'outFields': 'name,address,categories,date_from,date_to,url,tickets_url',
    }
    payload = json.loads(read_url(TIC_API + '?' + urlencode(args)))
    if payload.get('properties', {}).get('exceededTransferLimit') or payload.get('exceededTransferLimit'):
        raise ValueError('Neúplný výsledek TIC BRNO')
    result, seen = [], set()
    for feature in payload['features']:
        a = feature['properties']
        lon, lat = feature['geometry']['coordinates'][:2]
        pos = xy((lat, lon), camera)
        if not position_is_visible(pos, config) or not a.get('date_from'):
            continue
        start = as_day(a['date_from'])
        end = as_day(a.get('date_to') or a['date_from'])
        title = text_label(a.get('name'))
        address = text_label(a.get('address'))
        key = (title.casefold(), start, address.casefold())
        if not title or end < today or key in seen:
            continue
        seen.add(key)
        result.append({
            'title': title, 'xy': pos, 'start': start.isoformat(), 'end': end.isoformat(),
            'rows': [['Místo', address], ['Kategorie', text_label(a.get('categories'))]],
            'sources': links(('Podrobnosti na GO TO BRNO', a.get('url') or ''),
                             ('Vstupenky', a.get('tickets_url') or '')),
        })
    return result


def fetch_news():
    result = []
    for article in NEWS_ARTICLES.findall(read_url(TOWN))[:6]:
        link, day = NEWS_LINK.search(article), NEWS_DATE.search(article)
        if link and day:
            d, m, y = map(int, day.groups())
            result.append({'title': text_label(link[2]), 'date': date(y, m, d).isoformat(),
                           'url': TOWN + link[1].lstrip('/')})
    if not result:
        raise ValueError('Zdroj aktualit změnil formát')
    return result


def refresh(config, camera):
    result = {}
    for key, fetch in (('events', lambda: fetch_events(config, camera)), ('news', fetch_news)):
        try:
            result[key] = fetch()
        except (OSError, ValueError, KeyError, TypeError):
            # Při výpadku daného zdroje si prohlížeč ponechá poslední uložený přehled.
            continue
    return result


def group(key, title, description, credit, license_text, references, color, symbol, markers):
    return {
        'id': key, 'name': title, 'description': description, 'credit': credit, 'license': license_text,
        'sources': references, 'bands': [{'style': 'point', 'color': color, 'symbol': symbol,
                                         'label': title, 'paths': []}], 'markers': markers,
    }


GASTRO_STYLES = (
    ('food', 'Jídlo', '#ffad8f'),
    ('coffee', 'Káva', '#ffd797'),
    ('beer', 'Pivo a bary', '#efd37a'),
    ('wine', 'Víno', '#e6b5e0'),
)


def gastro_category(place):
    kind = place['kind'].casefold()
    if 'vinotéka' in kind or 'vinárna' in kind:
        return 'wine'
    if any(word in kind for word in ('pivnice', 'pivní', 'pivovar', 'akademický klub')):
        return 'beer'
    if any(word in kind for word in ('kavárna', 'výběrovou kávou', 'pražírna')):
        return 'coffee'
    return 'food'


def local_groups(site):
    editorial = read_json(LOCAL)
    camera = read_json(site / 'overlay.json')['cam']
    latest = read_json(SNAPSHOT) if SNAPSHOT.exists() else {}
    local_events = [local_event(event, camera) for event in editorial['events']]
    events = local_events + latest.get('events', [])
    town = dict(editorial['town'], events=local_events, news=editorial['news'], verified=editorial['verified'])
    gastro = [
        {'title': place['title'], 'xy': xy(place['at'], camera), 'text': place['text'],
         'rows': [['Adresa', place['address']], ['Druh', place['kind']]],
         'sources': links(('Nabídka nebo profil provozovny', place['url']), *place.get('links', [])),
         'category': gastro_category(place)}
        for place in editorial['gastro']
    ]
    # Posuny v metrech od středu skupiny. Každá figurka se drží ve svém výběhu.
    offsets = [(0, 0), (4, -4), (-5, 3), (7, 4), (-6, -5), (0, 8), (1, -9)]
    pig_offsets = [(0, 0), (-4, 5), (-5, 3)]
    farm = [
        {'title': species, 'xy': xy(at, camera), 'text': description, 'sprite': sprite,
         'offsets': (pig_offsets if sprite == 'pig' else offsets)[:count],
         'rows': [['Místo', 'Jižanský dvorek'], ['Figurky', 'Ilustrační počet a poloha ve výběhu']],
         'sources': links(('Jižanský dvorek · informace provozovatele', FARM))}
        for sprite, count, species, at, description in editorial['farm']
    ]
    groups = [
        group('events', 'Chystané akce',
              'Akce v mapovém výřezu na příštích 60 dní a krátkodobé probíhající události. Místní pozvánky doplňuje denně aktualizovaná evidence TIC BRNO. Pořadatelé poskytují podrobnosti a případné změny termínu.',
              'www.gotobrno.cz · TIC BRNO, MČ Brno-jih', 'CC BY 4.0 u dat TIC BRNO',
              [{'name': 'Akce / Events · TIC BRNO', 'url': TIC_DATA, 'date': 'aktualizace denně'},
               {'name': 'Kalendář akcí Brno-jih', 'url': TOWN + 'kalendar-akci', 'date': editorial['verified']}],
              '#ffd77d', 'A', events),
        group('gastro', 'Jídlo a pití',
              'Podniky v Komárově a nejbližším okolí. Karty uvádějí doložené speciality nebo odkaz na dostupný lístek. U části podniků je v nabídce jen popis typu provozu.',
              'Weby provozoven, mapová data Overture Maps a OpenStreetMap', 'Licence podle jednotlivých zdrojů',
              [{'name': name, 'url': url, 'date': editorial['verified']} for name, url in (
                  ('Podniky v Komárově · přehled', 'https://menunet.cz/cz/jihomoravsky-kraj/komarov/'),
                  ('Hrnček · pražírna a kavárna', 'https://www.liskafe.cz/'),
                  ('Hrnček · novinky a pozvánky', 'https://www.instagram.com/hrncek_brno/'),
                  ('Rebio Ponávka', 'https://rebio.cz/ponavka/'),
                  ('Bistro Od Vedle', 'https://www.bistroodvedle.cz/'),
              )], '#ffad8f', 'J', gastro),
    ]
    groups[-1]['bands'] = [{'style': kind, 'label': label, 'color': color, 'paths': []}
                           for kind, label, color in GASTRO_STYLES]
    animals = group('farm', 'Zvířata na Jižanském dvorku',
              'Devět skupin podle provozovatele zastupuje 31 figurek. Při přiblížení se pohybují ve výbězích. Jejich počet a rozmístění jsou ilustrační.',
              'Koupaliště Brno-jih, přispěvatelé OpenStreetMap', 'Poloha areálu ODbL',
              [{'name': 'Jižanský dvorek · přehled zvířat', 'url': FARM, 'date': editorial['verified']}],
              '#d3e0a2', 'Z', farm)
    viewpoints = [
        {'title': place['title'], 'xy': xy(place['at'], camera), 'text': place['text'],
         'category': 'viewpoint', 'minScale': .30,
         'rows': [['Místo', 'Pozorování zvířat zvenčí']],
         'sources': links(('Jižanský dvorek · návštěva', FARM),
                          ('Poloha v OpenStreetMap', f"https://www.openstreetmap.org/node/{place['node']}"))}
        for place in editorial.get('viewpoints', [])
    ]
    featured = {
        'id': 'featured', 'name': 'Místa přímo v mapě', 'markers': viewpoints,
        'bands': [
            {'style': 'viewpoint', 'color': '#d2edaa', 'symbol': '◉', 'label': 'Pozorování zvířat', 'paths': []},
        ],
    }
    farm_overview = {
        'title': 'Jižanský dvorek', 'xy': farm[4]['xy'], 'zoom': 1.7,
        'text': 'Městská farma u Svratky. Značky u tabulí, laviček a přístřešku ukazují, odkud se dá pozorovat do výběhů.',
        'rows': [['Místo', 'Pravý břeh Svratky']],
        'sources': links(('Jižanský dvorek · informace provozovatele', FARM)),
    }
    animals['description'] += f' Místa k pozorování: {len(viewpoints)} značek podle mapovaných laviček a tabulí u výběhů.'
    animals['sources'].append({'name': 'Jižanský dvorek a okolí · OpenStreetMap',
                               'url': 'https://www.openstreetmap.org/way/135399517',
                               'date': editorial['verified']})
    return groups, town, animals, featured, farm_overview


def main():
    site = Path('site')
    config = read_json(Path('mesto.json'))
    camera = read_json(site / 'overlay.json')['cam']
    old = read_json(SNAPSHOT) if SNAPSHOT.exists() else {}
    payload = refresh(config, camera)
    if not payload:
        raise SystemExit('Nepodařilo se načíst žádný veřejný zdroj aktualit.')
    SNAPSHOT.parent.mkdir(exist_ok=True)
    SNAPSHOT.write_text(json.dumps({**old, **payload}, ensure_ascii=False), encoding='utf-8')
    print('Aktualizováno:', ', '.join(f'{k} {len(v)}' for k, v in payload.items()))


if __name__ == '__main__':
    main()

"""Spustí lokální vydání mapy Komárova."""
import argparse
import functools
from http.client import HTTPException
import http.server
import json
import pathlib
import re
import socket
import sys
import threading
import time
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import webbrowser


def release_folder(root):
    pointer = root / 'aktualni-verze.txt'
    if not pointer.exists():
        return root
    version = pointer.read_text(encoding='utf-8-sig').strip()
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9a-f]{7,12}', version):
        raise SystemExit('Neplatné označení v aktualni-verze.txt.')
    return root / 'verze' / version


class Flights:
    def __init__(self, center):
        lon, lat = center
        self.url = f'https://api.adsb.lol/v2/point/{lat:.2f}/{lon:.2f}/35'
        self.lock = threading.Lock()
        self.expires = 0
        self.payload = b'{"ac":[]}'

    def get(self):
        with self.lock:
            if time.monotonic() >= self.expires:
                try:
                    request = Request(self.url, headers={'User-Agent': 'izomapa-komarov'})
                    with urlopen(request, timeout=3) as response:
                        data = response.read(2_000_000)
                    if isinstance(json.loads(data).get('ac'), list):
                        self.payload = data
                except (URLError, OSError, ValueError, AttributeError):
                    self.payload = b'{"ac":[]}'
                self.expires = time.monotonic() + 15
            return self.payload


class LocalUpdates:
    def __init__(self, source, site, config):
        # Archiv vydání má místní modul ve zdrojové složce.
        sys.path.insert(0, str(source))
        try:
            from nastroje.komarov_mistni import refresh
        finally:
            sys.path.pop(0)
        self.refresh = refresh
        self.config = config
        self.camera = json.loads((site / 'overlay.json').read_text(encoding='utf-8'))['cam']
        self.lock = threading.Lock()
        self.expires = 0
        self.payload = b'{}'

    def get(self):
        with self.lock:
            if time.monotonic() >= self.expires:
                data = self.refresh(self.config, self.camera)
                self.payload = json.dumps(data, ensure_ascii=False).encode('utf-8')
                self.expires = time.monotonic() + (900 if data else 120)
            return self.payload


class MapServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = not hasattr(socket, 'SO_EXCLUSIVEADDRUSE')

    def server_bind(self):
        if not self.allow_reuse_address:
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class MapHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, flights=None, updates=None, **kwargs):
        self.flights = flights
        self.updates = updates
        super().__init__(*args, **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, max-age=0')
        super().end_headers()

    def send_head(self):
        path = urlsplit(self.path).path
        service = {'/api/flights': self.flights, '/api/aktualne': self.updates}.get(path)
        if service:
            import io
            payload = service.get()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            return io.BytesIO(payload)
        for header in ('If-Modified-Since', 'If-None-Match'):
            if header in self.headers:
                del self.headers[header]
        return super().send_head()


def local_url(port, version):
    return f'http://127.0.0.1:{port}/?build={version}&run={time.time_ns()}#@49.1754,16.6230,0.80'


def serves_version(port, version):
    try:
        with urlopen(f'http://127.0.0.1:{port}/tiles.json', timeout=1) as response:
            return (response.headers.get('Cache-Control', '').startswith('no-store')
                    and json.loads(response.read(65536)).get('ver') == version)
    except (OSError, ValueError, HTTPException, AttributeError):
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--port', type=int, default=8766)
    options = parser.parse_args()
    release = release_folder(pathlib.Path(__file__).resolve().parent)
    site = release / 'site'
    tiles = site / 'tiles.json'
    if not tiles.is_file() or not (site / 'index.html').is_file():
        raise SystemExit(f'Vydání mapy není úplné. Složka: {site}')
    version = json.loads(tiles.read_text(encoding='utf-8')).get('ver', 'local')
    source = release / 'zdroj'
    if not source.is_dir():
        source = release
    config_path = source / 'mesto.json'
    config = json.loads(config_path.read_text(encoding='utf-8')) if config_path.exists() else {}
    flights = Flights(config['stred']) if config.get('letadla') else None
    updates = LocalUpdates(source, site, config) if (source / 'nastroje/komarov_mistni.py').is_file() else None
    handler = functools.partial(MapHandler, directory=str(site), flights=flights, updates=updates)
    if options.port and serves_version(options.port, version):
        url = local_url(options.port, version)
        print(f'Komarov - verze {version} uz bezi.\n{url}', flush=True)
        if not options.no_browser:
            webbrowser.open(url)
        return
    try:
        server = MapServer(('127.0.0.1', options.port), handler)
    except OSError:
        server = MapServer(('127.0.0.1', 0), handler)
    url = local_url(server.server_port, version)
    print(f'Komarov - verze {version}\nSlozka: {site}\n{url}\nToto okno ponechte otevrene. Ukonceni: Ctrl+C.', flush=True)
    if not options.no_browser:
        threading.Timer(0.3, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()

"""GTFS without shapes: join timetable stops along actual OSM route ways.

Only connected sections supported by the source geometry are exported. No
straight-line substitute is used when a route is absent or disconnected.
"""
import collections, csv, heapq, io, json, math, os, pathlib, sys, zipfile
sys.path.insert(0, '.')
import shapely
import geo


class RouteGraph:
    def __init__(self, relations):
        self.xy, self.adj, self.edges, self.lines = [], [], [], []
        ids, seen = {}, set()
        def node(p):
            key = (p['lon'], p['lat'])
            if key not in ids:
                ids[key] = len(self.xy)
                x, y = geo.to_local(*key)
                self.xy.append((float(x), float(y)))
                self.adj.append([])
            return ids[key]
        for rel in relations:
            for member in rel['members']:
                if member['type'] != 'way' or 'platform' in member.get('role', ''): continue
                pts = member.get('geometry', [])
                for a, b in zip(pts, pts[1:]):
                    if not a or not b: continue
                    u, v = node(a), node(b)
                    key = tuple(sorted((u, v)))
                    if u == v or key in seen: continue
                    seen.add(key)
                    line = shapely.LineString([self.xy[u], self.xy[v]])
                    self.edges.append((u, v, line.length))
                    self.lines.append(line)
                    self.adj[u].append((v, line.length))
                    self.adj[v].append((u, line.length))
        self.tree = shapely.STRtree(self.lines)

    def snap(self, xy):
        if not self.lines: return None
        p = shapely.Point(xy)
        i = int(self.tree.nearest(p)); line = self.lines[i]
        if line.distance(p) > 65: return None
        d = float(line.project(p)); q = line.interpolate(d)
        return i, d, (q.x, q.y)

    def path(self, start, end):
        a, b = self.snap(start), self.snap(end)
        if a is None or b is None: return None
        ai, ad, ap = a; bi, bd, bp = b
        if ai == bi: return [ap, bp]
        au, av, al = self.edges[ai]; bu, bv, bl = self.edges[bi]
        dist = {au: ad, av: al-ad}; prev = {au: None, av: None}
        queue = [(ad, au), (al-ad, av)]; heapq.heapify(queue)
        best, last = math.inf, None
        target = {bu: bd, bv: bl-bd}
        while queue:
            d, u = heapq.heappop(queue)
            if d != dist.get(u) or d >= best: continue
            if u in target and d + target[u] < best:
                best, last = d + target[u], u
            for v, cost in self.adj[u]:
                nd = d + cost
                if nd < dist.get(v, math.inf) and nd < best:
                    dist[v], prev[v] = nd, u
                    heapq.heappush(queue, (nd, v))
        if last is None: return None
        direct = math.dist(ap, bp)
        if best > max(1000, direct*3): return None
        chain = []
        while last is not None:
            chain.append(self.xy[last]); last = prev[last]
        pts = [ap] + chain[::-1] + [bp]
        return [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i-1]) > .05]


def main():
    from nastroje.gtfs_casy import cekani_na_konecne, dopln_mezicasy
    from nastroje.mhd_odstav import najdi_odstav
    source = pathlib.Path('build/mhd_osm_routes.json')
    if not source.exists():
        import runpy
        runpy.run_path('nastroje/mhd_trasy.py', run_name='__main__')
    zf = zipfile.ZipFile('build/gtfs.zip')
    def rows(name):
        return csv.DictReader(io.TextIOWrapper(zf.open(name+'.txt'), encoding='utf-8-sig', newline=''))
    def seconds(t):
        h,m,s=map(int,t.split(':')); return h*3600+m*60+s
    rels=collections.defaultdict(list)
    for rel in json.loads(source.read_text(encoding='utf-8'))['elements']:
        tags=rel.get('tags',{}); mode=0 if tags.get('route')=='tram' else 3
        if tags.get('ref'): rels[(tags['ref'],mode)].append(rel)
    routes, ri, keys=[],{},{}
    for r in rows('routes'):
        kind=int(r['route_type'])
        if kind not in (0,3,11,800) and not (700 <= kind <= 716 or 900 <= kind <= 906): continue
        key=(r['route_short_name'],0 if kind==0 or 900 <= kind <= 906 else 3)
        if key not in rels: continue
        ri[r['route_id']]=len(routes); keys[len(routes)]=key
        routes.append(list(key))
    trips={t['trip_id']:t for t in rows('trips') if t['route_id'] in ri}
    stops={s['stop_id']:s for s in rows('stops')}
    coords={k:tuple(float(v) for v in geo.to_local(float(s['stop_lon']),float(s['stop_lat']))) for k,s in stops.items()}
    times=collections.defaultdict(list)
    for s in rows('stop_times'):
        if s['trip_id'] in trips:
            arr = s['arrival_time'] or s['departure_time']
            dep = s['departure_time'] or arr
            times[s['trip_id']].append((int(s['stop_sequence']), seconds(arr) if arr else None,
                                       seconds(dep) if dep else None, 0, s['stop_id']))
    graphs, pairs={},{}
    area=shapely.box(*geo.extent(100))
    def segment(key,a,b):
        cache=(key,a,b)
        if cache not in pairs:
            if not shapely.LineString([coords[a],coords[b]]).intersects(area):
                pairs[cache]=None
            else:
                if key not in graphs: graphs[key]=RouteGraph(rels[key])
                pts=graphs[key].path(coords[a],coords[b])
                pairs[cache]=pts if pts and len(pts)>1 and shapely.LineString(pts).intersects(area) else None
        return pairs[cache]
    shapes, si, names, ni, out=[],{},[],{},[]
    rejected=set(); exported=collections.Counter()
    departures, arrivals = set(), set()
    served_stops = set()
    def name(n):
        if n not in ni: ni[n]=len(names); names.append(n)
        return ni[n]
    def export(t,seq,parts,full_seq):
        if not parts: return
        points=list(parts[0]); distances=[0.,shapely.LineString(parts[0]).length]
        for part in parts[1:]:
            # Stop projections share the same route graph, with a small
            # tolerance only for the two sides of a stop platform.
            if math.dist(points[-1],part[0])>2: return
            points.extend(part[1:]); distances.append(distances[-1]+shapely.LineString(part).length)
        if distances[-1]<15: return
        identity=(keys[ri[t['route_id']]],tuple(s[3] for s in seq))
        if identity not in si:
            si[identity]=len(shapes)
            shapes.append([[round(x,1),round(y,1)] for x,y in shapely.simplify(shapely.LineString(points),.5).coords])
        t0=seq[0][1]; timing=[]; labels=[]
        for j,(_,arr,dep,sid) in enumerate(seq):
            if arr<t0 or (timing and arr-t0<timing[-2]): return
            timing.extend([arr-t0,round(distances[j],1)])
            if dep>arr: timing.extend([dep-t0,round(distances[j],1)])
            labels.extend([name(stops[sid]['stop_name']),dep-t0])
        out.append([ri[t['route_id']],si[identity],t['service_id'],t0,timing,name(t.get('trip_headsign') or stops[seq[-1][3]]['stop_name']),labels])
        if seq[0] == full_seq[0]:
            departures.add(id(out[-1]))
        if seq[-1] == full_seq[-1]:
            arrivals.add(id(out[-1]))
        served_stops.update((s[3], routes[ri[t['route_id']]][1]) for s in seq)
        exported[routes[ri[t['route_id']]][0]]+=1
    for tid,t in trips.items():
        seq=[(q,a,d,sid) for q,a,d,_,sid in dopln_mezicasy(times[tid]) if sid in coords]
        group=[]; parts=[]; key=keys[ri[t['route_id']]]
        for a,b in zip(seq,seq[1:]):
            pts=segment(key,a[3],b[3])
            if pts:
                if not group: group=[a]
                group.append(b); parts.append(pts)
            else:
                export(t,group,parts,seq); group=[]; parts=[]
                if shapely.LineString([coords[a[3]],coords[b[3]]]).intersects(area): rejected.add((key,a[3],b[3]))
        export(t,group,parts,seq)
    services={}
    for c in rows('calendar'):
        services[c['service_id']]=[[int(c[d]) for d in ('monday','tuesday','wednesday','thursday','friday','saturday','sunday')],int(c['start_date']),int(c['end_date']),[],[]]
    for c in rows('calendar_dates'):
        s=services.setdefault(c['service_id'],[[0]*7,0,0,[],[]])
        s[3 if c['exception_type']=='1' else 4].append(int(c['date']))
    vlak_file = pathlib.Path('build/vlaky/vlaky_mhd.json')
    if geo.MESTO.get('vlak') and vlak_file.exists():
        vlak = json.loads(vlak_file.read_text(encoding='utf8'))
        route_offset, shape_offset = len(routes), len(shapes)
        routes.extend(vlak['routes'])
        shapes.extend(vlak['shapes'])
        services.update(vlak['services'])
        for route, shape, service, start, timing, head, labels in vlak['trips']:
            stop_labels = [v for i in range(0, len(labels), 2) for v in (name(labels[i]), labels[i+1])]
            out.append([route + route_offset, shape + shape_offset, service, start, timing, name(head), stop_labels])
    waiting = cekani_na_konecne(out, lambda q: routes[q[0]][1],
                               zacatek=lambda q: id(q) in departures,
                               konec=lambda q: id(q) in arrivals)
    out.sort(key=lambda t:t[3])
    visible = shapely.box(*geo.extent())
    markers = []
    for sid, kind in sorted(served_stops):
        x, y = coords[sid]
        if visible.covers(shapely.Point(x, y)):
            markers.append([name(stops[sid]['stop_name']), round(x, 1), round(y, 1), kind])
    markers = [list(m) for m in dict.fromkeys(map(tuple, markers))]
    odstav = najdi_odstav(routes, shapes, out)
    print(f'MHD: {len(markers)} zastávek, {waiting} spojů s čekáním na konečné')
    payload=dict(routes=routes,shapes=shapes,services=services,trips=out,names=names,
                 feed='IDS JMK; geometrie tras OpenStreetMap',geometry_source='OpenStreetMap route relations',
                 incomplete_segments=len(rejected), stops=markers, odstav=odstav)
    pathlib.Path('site').mkdir(exist_ok=True)
    pathlib.Path('site/mhd.json').write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    report=dict(exported=dict(exported),shapes=len(shapes),trips=len(out),unmatched_segments=len(rejected),
                skipped=[dict(route=k[0],from_stop=stops[a]['stop_name'],to_stop=stops[b]['stop_name']) for k,a,b in sorted(rejected)])
    pathlib.Path('build/mhd_kontrola.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('MHD OSM',json.dumps({k:v for k,v in report.items() if k!='skipped'},ensure_ascii=False),flush=True)
    if not out: raise SystemExit('Žádné spoje nebylo možné napárovat na ověřenou geometrii.')


if __name__=='__main__': main()

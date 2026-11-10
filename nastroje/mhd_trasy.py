import gzip,json,pathlib,urllib.request,urllib.error,xml.etree.ElementTree as ET
base=pathlib.Path(__file__).resolve().parents[1]/'build'
base.mkdir(exist_ok=True)
nodes,ways,rels={},{},{}
for i,(w,s,e,n) in enumerate([(16.602,49.145,16.647,49.171),(16.602,49.171,16.6245,49.1845),(16.6245,49.171,16.647,49.1845),(16.602,49.1845,16.6245,49.198),(16.6245,49.1845,16.647,49.198)]):
    p=base/f'mhd_osm_map_{i}.xml'
    if not p.exists():
        u=f'https://api.openstreetmap.org/api/0.6/map?bbox={w},{s},{e},{n}'
        req=urllib.request.Request(u,headers={'User-Agent':'izomapa-komarov/1.0 (local map research)','Accept-Encoding':'gzip'})
        try:
            r=urllib.request.urlopen(req,timeout=90)
        except urllib.error.HTTPError as exc:
            print(exc.read().decode(errors='replace'),flush=True)
            raise
        with r:
            b=r.read()
            if r.headers.get('Content-Encoding')=='gzip': b=gzip.decompress(b)
        p.write_bytes(b)
    root=ET.fromstring(p.read_bytes())
    nodes.update({x.attrib['id']:dict(lat=float(x.attrib['lat']),lon=float(x.attrib['lon'])) for x in root.findall('node')})
    ways.update({x.attrib['id']:[v.attrib['ref'] for v in x.findall('nd')] for x in root.findall('way')})
    rels.update({x.attrib['id']:x for x in root.findall('relation')})
    print('OSM map',i,len(nodes),len(ways),len(rels),flush=True)
out=[]
for rid,r in rels.items():
    tags={t.attrib['k']:t.attrib['v'] for t in r.findall('tag')}
    if tags.get('type')!='route' or tags.get('route') not in ('tram','bus','trolleybus'): continue
    members=[]
    for m in r.findall('member'):
        a=m.attrib
        if a['type']=='way' and a['ref'] in ways:
            geom=[nodes.get(v) for v in ways[a['ref']]]
            if all(geom): members.append(dict(type='way',ref=a['ref'],role=a['role'],geometry=geom))
    if members: out.append(dict(id=rid,tags=tags,members=members))
(base/'mhd_osm_routes.json').write_text(json.dumps(dict(elements=out)),encoding='utf-8')
print('Local route relations',len(out),[(e['id'],e['tags'].get('ref')) for e in out],flush=True)

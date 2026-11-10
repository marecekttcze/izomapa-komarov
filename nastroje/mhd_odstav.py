from geo import CHUNKS, chunk_center
import json, os


def najdi_odstav(routes, shapes, out):
    import heapq as _hq, math as _m
    _gk = lambda p: (round(p[0] / 2) * 2, round(p[1] / 2) * 2)
    _g = {}
    for _c in CHUNKS:
        _f = 'build/info_src.json' if tuple(_c) == (0, 0) else f'build/c{_c[0]}_{_c[1]}/info_src.json'
        if not os.path.exists(_f): continue
        _cx, _cy = chunk_center(_c)
        for _t in json.load(open(_f, encoding='utf-8')).get('trams') or []:
            _p = [(_q[0] + _cx, _q[1] + _cy) for _q in _t]
            for _a, _b in zip(_p, _p[1:]):
                _d = _m.dist(_a, _b)
                if _d: _g.setdefault(_gk(_a), {})[_gk(_b)] = _d; _g.setdefault(_gk(_b), {})[_gk(_a)] = _d
    odstav = {}
    for _sh in sorted({q[1] for q in out if routes[q[0]][1] == 0 and len(q) > 7 and q[7]}) if _g else []:
        _s0, _s1 = shapes[_sh][0], shapes[_sh][1]
        _st = min(_g, key=lambda k: (k[0] - _s0[0]) ** 2 + (k[1] - _s0[1]) ** 2)
        if _m.dist(_st, _s0) > 6: continue
        _dist, _prev, _h = {_st: 0.0}, {}, [(0.0, _st)]
        while _h:
            _d, _u = _hq.heappop(_h)
            if _d > _dist[_u] or _d > 160: continue
            for _v, _w in _g[_u].items():
                if _d + _w < _dist.get(_v, 1e18): _dist[_v] = _d + _w; _prev[_v] = _u; _hq.heappush(_h, (_d + _w, _v))
        _vyber = []
        for _e in sorted((k for k in _dist if len(_g[k]) == 1 and 20 <= _dist[k] <= 160), key=lambda k: -_dist[k]):
            if any(_m.dist(_e, _o[-1]) < 6 for _o in _vyber): continue
            _pts = [_e]
            while _pts[-1] != _st: _pts.append(_prev[_pts[-1]])
            _pts.reverse()
            _n = _pts[min(3, len(_pts) - 1)]
            if (_n[0] - _pts[0][0]) * (_s1[0] - _s0[0]) + (_n[1] - _pts[0][1]) * (_s1[1] - _s0[1]) < 0: _vyber.append(_pts)   # jen kolej za zastávkou, ne dopředu po trase
            if len(_vyber) == 2: break
        if _vyber: odstav[str(_sh)] = [[[round(float(_a), 1), round(float(_b), 1)] for _a, _b in _o] for _o in _vyber]
    return odstav

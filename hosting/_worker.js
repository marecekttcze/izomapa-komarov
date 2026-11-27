import {onRequest as plows} from './_komarov/pluhy.js';

const json = (data, status = 200, age = 0) => Response.json(data, {
  status, headers: {'Cache-Control': age ? `public, max-age=${age}` : 'no-store'}
});

async function readJSON(url) {
  const response = await fetch(url, {signal: AbortSignal.timeout(6500)});
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

async function cached(request, path, age, load) {
  const key = new Request(new URL(path, request.url));
  const hit = await caches.default.match(key);
  if (hit) return hit;
  const data = await load();
  if (Object.keys(data).length === 0) return json(data);
  const response = json(data, 200, age);
  await caches.default.put(key, response.clone());
  return response;
}

const newsHome = 'https://jih.brno.cz/';
const eventsService = 'https://services6.arcgis.com/fUWVlHWZNxUvTUh8/arcgis/rest/services/Events/FeatureServer/0/query';
const pragueDate = () => new Intl.DateTimeFormat('sv-SE', {timeZone:'Europe/Prague'}).format(new Date());
const isoDate = time => new Date(time).toISOString().slice(0, 10);
const cleanText = value => String(value || '').replace(/&(?:amp|nbsp|quot|apos|lt|gt|#\d+|#x[0-9a-f]+);/gi, entity => {
  const named = {'&amp;':'&', '&nbsp;':' ', '&quot;':'"', '&apos;':"'", '&lt;':'<', '&gt;':'>'};
  if (entity in named) return named[entity];
  const code = entity.startsWith('&#x') ? parseInt(entity.slice(3),16) : parseInt(entity.slice(2),10);
  return code >= 0 && code <= 0x10ffff ? String.fromCodePoint(code) : entity;
}).replace(/\s+/g, ' ').trim();

function source(nazev, url) {
  try {
    const parsed = new URL(url);
    if (['https:','http:'].includes(parsed.protocol)) return [{nazev,url:parsed.href}];
  } catch {}
  return [];
}

async function events(cam) {
  const today = pragueDate();
  const midnight = Date.parse(today);
  const first = isoDate(midnight - 30 * 864e5);
  const last = isoDate(midnight + 60 * 864e5);
  const h = 1150;
  const geometry = [cam.lon0-h/cam.kx,cam.lat0-3*h/cam.ky,cam.lon0+h/cam.kx,cam.lat0+h/cam.ky];
  const args = new URLSearchParams({
    f:'geojson', outSR:'4326', inSR:'4326',
    where:`date_from >= DATE '${first}' AND date_from <= DATE '${last}' AND (date_to >= DATE '${today}' OR (date_to IS NULL AND date_from >= DATE '${today}'))`,
    geometry:geometry.join(','), geometryType:'esriGeometryEnvelope', spatialRel:'esriSpatialRelIntersects',
    outFields:'name,address,categories,date_from,date_to,url,tickets_url'
  });
  const data = await readJSON(eventsService + '?' + args);
  if (data.exceededTransferLimit || data.properties?.exceededTransferLimit || !Array.isArray(data.features)) throw new Error('Neúplný přehled akcí');
  const seen = new Set();
  const result = [];
  for (const entry of data.features) {
    const a = entry.properties;
    if (!Array.isArray(entry.geometry?.coordinates) || !a?.date_from) continue;
    const [lon,lat] = entry.geometry.coordinates;
    const xy = [(lon-cam.lon0)*cam.kx,(lat-cam.lat0)*cam.ky].map(n=>Math.round(n*100)/100);
    if (!xy.every(Number.isFinite) || Math.abs(xy[0])>h || xy[1]>h || xy[1]<-3*h) continue;
    const start=isoDate(a.date_from), end=isoDate(a.date_to||a.date_from);
    const title=cleanText(a.name), address=cleanText(a.address);
    const key=JSON.stringify([title.toLowerCase(),start,address.toLowerCase()]);
    if (!title || end<today || seen.has(key)) continue;
    seen.add(key);
    result.push({title,xy,start,end,rows:[['Místo',address],['Kategorie',cleanText(a.categories)]],
      sources:[...source('Podrobnosti na GO TO BRNO',a.url),...source('Vstupenky',a.tickets_url)]});
  }
  return result;
}

async function news() {
  const response=await fetch(newsHome,{signal:AbortSignal.timeout(6500)});
  if (!response.ok) throw new Error('Aktuality nejsou dostupné');
  const result=[];
  for (const [,article] of (await response.text()).matchAll(/<article class="bno-news-list-item__wrapper">([\s\S]*?)<\/article>/g)) {
    const link=article.match(/<h4>\s*<a href="(\/w\/[^"]+)">([^<]+)<\/a>/);
    const date=article.match(/<span class="bno-chip__inner">\s*(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})/);
    if (!link || !date) continue;
    result.push({title:cleanText(link[2]),date:`${date[3]}-${date[2].padStart(2,'0')}-${date[1].padStart(2,'0')}`,url:new URL(link[1],newsHome).href});
    if (result.length===6) break;
  }
  if (!result.length) throw new Error('Zdroj aktualit změnil formát');
  return result;
}

async function updates(url, env) {
  const map=await env.ASSETS.fetch(new Request(new URL('/overlay.json',url)));
  const {cam}=await map.json();
  const [eventList, newsList] = await Promise.allSettled([events(cam),news()]);
  const result={};
  if (eventList.status==='fulfilled') result.events=eventList.value;
  if (newsList.status==='fulfilled') result.news=newsList.value;
  return result;
}


export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/komarov') {
      url.pathname += '/';
      return Response.redirect(url, 308);
    }
    if (url.pathname.startsWith('/komarov/')) {
      url.pathname = url.pathname.slice('/komarov'.length);
    }
    if (request.method !== 'GET' && request.method !== 'HEAD') return json({}, 405);
    if (url.pathname === '/api/pluhy') {
      const response = await plows({request});
      const headers = new Headers(response.headers);
      headers.set('Access-Control-Allow-Origin', '*');
      return new Response(request.method === 'HEAD' ? null : response.body, {status: response.status, headers});
    }
    if (url.pathname === '/api/flights') {
      try {
        return await cached(request, '/api/flights', 15, async () => {
          const data = await readJSON('https://api.adsb.lol/v2/point/49.18/16.62/35');
          if (!Array.isArray(data.ac)) throw new Error('Chybí seznam letadel');
          return {ac: data.ac, now: data.now};
        });
      } catch {
        return json({ac: []}, 502);
      }
    }
    if (url.pathname === '/api/aktualne') {
      try {
        return await cached(request, '/api/aktualne', 900, () => updates(url, env));
      } catch {
        return json({});
      }
    }
    if (url.pathname === '/data') {
      const target = new URL(request.url);
      target.pathname += '/';
      return Response.redirect(target, 308);
    }
    const response = await env.ASSETS.fetch(new Request(url, request));
    const headers = new Headers(response.headers);
    headers.delete('X-Frame-Options');
    headers.set('Content-Security-Policy', "frame-ancestors 'self' https://appflow.art https://www.appflow.art");
    if (url.pathname === '/' || url.pathname === '/tiles.json' || url.pathname === '/overlay.json') {
      headers.set('Cache-Control', 'no-cache');
    }
    return new Response(response.body, {status:response.status, headers});
  }
};

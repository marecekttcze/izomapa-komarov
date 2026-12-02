(async () => {
  // zelený rámeček fokusu jen při ovládání klávesnicí (iPhone ho jinak ukazuje na × každého otevřeného okna)
  document.documentElement.classList.add('ukazatel');
  addEventListener('pointerdown', () => document.documentElement.classList.add('ukazatel'), { capture: true, passive: true });
  addEventListener('keydown', (e) => { if (e.key === 'Tab') document.documentElement.classList.remove('ukazatel'); }, { capture: true });

  const getJson = (u) => fetch(u, {cache: 'no-store'}).then((r) => { if (!r.ok) throw new Error(`${u}: HTTP ${r.status}`); return r.json(); });
  const [TILES, OV] = await Promise.all([getJson('tiles.json'), getJson('overlay.json')]).catch((e) => {
    console.error(e);                                      // výpadek sítě nebo serveru: místo věčného „Načítám mapu…“ říct, co dělat
    const l = document.getElementById('loading'), b = document.createElement('button');
    b.className = 'px-btn'; b.type = 'button'; b.textContent = 'Zkusit znovu'; b.addEventListener('click', () => location.reload());
    const t = document.createElement('p'); t.textContent = 'Mapu se nepodařilo načíst. Zkontrolujte připojení k internetu a zkuste to znovu.';
    t.style.cssText = 'max-width: 32ch; margin: 0; text-align: center';
    l.replaceChildren(t, b); l.style.cssText = 'pointer-events: auto; align-content: center; gap: 16px; padding: 16px';
    return [];
  });
  if (!TILES) return;
  if (TILES.label) {
    const release = document.createElement('small'); release.textContent = TILES.label;
    release.style.cssText = 'display:block;margin-top:6px;color:#b8cf8b';
    document.getElementById('sub').appendChild(release);
  }
  // real wind for chimney smoke; the map camera looks from the south-west, so east is right and up, north is left and up
  let realWind = null, realWeather = null, applyRealWeather = () => {};
  // model hlásí kód srážek i při 0 mm: padat smí jen to, co opravdu padá
  function wmoWeather(code, precipitation) {
    if (code === 2) return 'partly-cloudy';
    if (code === 3) return 'overcast';
    if (code === 45 || code === 48) return 'fog';
    if (precipitation > 0) {
      if ((code >= 71 && code <= 77) || code === 85 || code === 86) return 'snow';
      if ((code >= 51 && code <= 67) || (code >= 80 && code <= 82) || code >= 95) return 'rain';
    }
    return 'clear';
  }
  let lastWeather = null, lastPrecipitation = null, weatherUnavailable = false;
  const snowDepthCm = c => Number.isFinite(c?.snow_depth) && c.snow_depth >= 0 ? c.snow_depth * 100 : null;
  const localWeatherTime = new Intl.DateTimeFormat('cs-CZ', { timeZone: 'Europe/Prague', hour: '2-digit', minute: '2-digit' });
  const weatherLabel = code => ['Jasno', 'Skoro jasno', 'Polojasno', 'Zataženo'][code]
    || (code === 45 || code === 48 ? 'Mlha' : code >= 95 ? 'Bouřky'
      : (code >= 71 && code <= 77) || code === 85 || code === 86 ? 'Sněžení'
      : code <= 57 ? 'Mrholení' : 'Déšť');
  function showWeather(unavailable = false) {
    const reading = document.getElementById('weatherReading');
    if (!lastWeather) {
      reading.textContent = 'Aktuální počasí je nedostupné';
      return;
    }
    const c = lastWeather;
    reading.textContent = Math.round(c.temperature_2m) + ' °C · ' + weatherLabel(c.weather_code);
    const time = localWeatherTime.format(c.time * 1000);
    const number = new Intl.NumberFormat('cs-CZ', {maximumFractionDigits: 1});
    const value = (n, suffix) => Number.isFinite(n) ? number.format(n) + suffix : '—';
    const direction = ['S', 'SV', 'V', 'JV', 'J', 'JZ', 'Z', 'SZ'][Math.round(c.wind_direction_10m / 45) % 8];
    $('weatherFeels').textContent = value(c.apparent_temperature, ' °C');
    $('weatherWind').textContent = value(Math.round(c.wind_speed_10m * 3.6), ' km/h') + (c.wind_speed_10m > 0 ? ' · od ' + direction : '');
    $('weatherRain').textContent = value(c.precipitation, ' mm');
    $('weatherHumidity').textContent = value(c.relative_humidity_2m, ' %');
    $('weatherSnowDepth').textContent = value(snowDepthCm(c), ' cm');
    $('weatherDetail').textContent = 'Model k ' + time + (unavailable ? ' · poslední dostupný údaj' : '');
    $('weatherValues').hidden = false;
  }
  function showPrecipitation() {
    const rows = $('weatherOutlook'), status = $('weatherOutlookStatus');
    rows.replaceChildren();
    const quarter = 15 * 60;
    const start = Math.ceil(Date.now() / 1000 / quarter) * quarter;
    const totals = [];
    for (let hour = 0; hour < 3; hour++) {
      const from = start + hour * 4 * quarter;
      // Open-Meteo uvádí srážky za 15 minut před uvedeným časem.
      const intervals = [1, 2, 3, 4].map(i => lastPrecipitation?.get(from + i * quarter));
      const amount = intervals.every(value => Number.isFinite(value) && value >= 0)
        ? intervals.reduce((sum, value) => sum + value, 0) : null;
      totals.push({from, amount});
    }
    if (totals.every(row => row.amount === null)) {
      status.textContent = 'Výhled srážek je nedostupný.';
      return;
    }
    const maximum = Math.max(1, ...totals.map(row => row.amount ?? 0));
    const format = new Intl.NumberFormat('cs-CZ', {maximumFractionDigits: 2});
    status.textContent = weatherUnavailable ? 'Poslední dostupná předpověď' : '';
    for (const {from, amount} of totals) {
      const row = document.createElement('li');
      const label = document.createElement('span');
      label.textContent = localWeatherTime.format(from * 1000) + '–' + localWeatherTime.format((from + 3600) * 1000);
      const bar = document.createElement('meter');
      bar.setAttribute('aria-hidden', 'true');
      bar.max = maximum;
      bar.value = amount ?? 0;
      bar.style.visibility = amount === null ? 'hidden' : '';
      const value = document.createElement('span');
      value.textContent = amount === null ? '—' : format.format(amount) + ' mm';
      if (amount === null) value.setAttribute('aria-label', 'Údaj nedostupný');
      row.append(label, bar, value);
      rows.append(row);
    }
  }

  // Referenční bod počasí může ležet jinde než počátek souřadnic mapových čtverců.
  const weatherPoint = {{POCASI_SOURADNICE}};
  const [weatherLat, weatherLon] = Array.isArray(weatherPoint) && weatherPoint.length === 2 && weatherPoint.every(Number.isFinite)
    ? weatherPoint : [OV.cam.lat0, OV.cam.lon0];
  const weatherUrl = new URL('https://api.open-meteo.com/v1/forecast');
  weatherUrl.search = new URLSearchParams({
    latitude: weatherLat, longitude: weatherLon, timeformat: 'unixtime', wind_speed_unit: 'ms',
    current: 'temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,wind_speed_10m,wind_direction_10m,weather_code',
  });
  if ({{POCASI}}) {
    weatherUrl.searchParams.set('current', weatherUrl.searchParams.get('current') + ',snow_depth');
    weatherUrl.searchParams.set('minutely_15', 'precipitation');
    weatherUrl.searchParams.set('forecast_minutely_15', '16');
  }
  const loadWind = () => fetch(weatherUrl, {signal: AbortSignal.timeout(10000)})
    .then(r => {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    }).then(({current: c, minutely_15: forecast}) => {
      if (!c || ![c.time, c.temperature_2m, c.weather_code, c.precipitation, c.wind_speed_10m, c.wind_direction_10m].every(Number.isFinite)) {
        throw new Error('Neúplný údaj o počasí');
      }
      if ({{POCASI}}) {
        lastWeather = c;
        weatherUnavailable = false;
        lastPrecipitation = Array.isArray(forecast?.time) && Array.isArray(forecast?.precipitation)
          ? new Map(forecast.time.map((time, i) => [time, forecast.precipitation[i]])) : null;
        showWeather();
        showPrecipitation();
        realWeather = wmoWeather(c.weather_code, c.precipitation);
        applyRealWeather();
      }
      if (!{{VITR}}) return;
      const from = c.wind_direction_10m * Math.PI / 180, e = -Math.sin(from), n = -Math.cos(from);
      realWind = { dx: 0.7071 * (e - n), dy: -0.3536 * (e + n), strength: Math.min(2.2, Math.max(0.15, c.wind_speed_10m / 3)) };
    }).catch(() => {
      if (!{{POCASI}}) return;
      weatherUnavailable = true;
      showWeather(true);
      showPrecipitation();
    });
  const W = OV.w, Hh = OV.h;
  const $ = (id) => document.getElementById(id);
  const mobileLayout = matchMedia('(max-width: 640px), (max-width: 960px) and (pointer: coarse)');
  const isMobile = () => mobileLayout.matches;
  let uiDepth = 0, uiPop = false, uiBackAt = 0, uiSelf = 0;
  const state = { season: 'summer', night: 0, weather: 'clear', sel: null, hover: null, wip: false, plan: false };
  const hashTokens = (location.hash || '').slice(1).split('@')[0].split('-');
  const SEASON_TOKEN = { jaro: 'spring', leto: 'summer', podzim: 'autumn', zima: 'winter' };
  for (const t of hashTokens) { if (SEASON_TOKEN[t]) state.season = SEASON_TOKEN[t]; if (t === 'noc') state.night = 1; if (t === 'soumrak') state.night = 0.42; if (t === 'vse') state.wip = true; }
  if (state.season === 'winter') state.weather = 'snow';
  const planControl = document.querySelector('[data-theme="planned"]');
  const planPlace = 'Dornych – plánovaná podoba';
  const isPlanned = (name) => Boolean(TILES.plan && name?.startsWith('Dornych – '));
  const showPlace = (p) => shown(p.k) && (!isPlanned(p.name) || state.plan);
  const WIP = Object.values(TILES.chunks || {}).some((c) => c.status !== 'hotovo');



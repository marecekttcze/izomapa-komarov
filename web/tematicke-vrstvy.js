'use strict';

const MAP_PIN_PATHS = {
  food: 'M8 3v6m-3-6v4a3 3 0 0 0 6 0V3M8 9v12m9 0V3c-2 2-3 5-3 8h3',
  coffee: 'M4 8h13v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5V8Zm13 1h2a2 2 0 0 1 0 4h-2M3 21h17M8 3v2m5-2v2',
  beer: 'M5 8v12h12V8m0 2h2a2 2 0 0 1 2 2v2a2 2 0 0 1-2 2h-2M9 11v6m4-6v6M5 8a2 2 0 0 1 0-4 3 3 0 0 1 5-1 3 3 0 0 1 5 1 2 2 0 0 1 2 4H5Z',
  wine: 'M7 3h10l1 6a6 6 0 0 1-12 0l1-6Zm0 5h10m-5 7v6m-4 0h8',
  heritage: 'M3 8l9-5 9 5H3Zm2 3h14M6 11v7m6-7v7m6-7v7M3 21h18',
  art: 'M9 9a3 3 0 1 1 6 0c0 2-1 3-2 4l2 3H9l2-3c-1-1-2-2-2-4ZM6 17h12v4H6Z',
  events: 'M4 5h16v15H4Zm0 5h16M8 3v4m8-4v4m-8 7h2m4 0h2m-8 3h2',
  construction: 'M3 21h10M8 21V4L2 9h20L8 4m9 5v7m-2 0h4',
  public: 'M3 9l9-5 9 5H3Zm2 3v6m7-6v6m7-6v6M3 21h18',
  private: 'M6 21V5h12v16m-8-12h1m3 0h1m-5 4h1m3 0h1m-3 4v4',
  other: 'M5 5h14v14H5Zm7 3v8m-4-4h8',
  viewpoint: 'M2 12s3-5 10-5 10 5 10 5-3 5-10 5-10-5-10-5Zm10-2a2 2 0 1 0 0 4 2 2 0 1 0 0-4Z',
  place: 'M12 21s-6-6-6-11a6 6 0 1 1 12 0c0 5-6 11-6 11Zm0-13a2 2 0 1 0 0 4 2 2 0 1 0 0-4Z',
};

function initThematicLayers(project, version, select, focus) {
  const panel = document.getElementById('thematic-controls');
  const svg = document.getElementById('thematic-map');
  const markers = document.getElementById('thematic-markers');
  const legend = document.getElementById('thematic-legend');
  const status = document.getElementById('thematic-status');
  const controls = Array.from(panel.querySelectorAll('input[data-theme]'));
  const eventBox = document.getElementById('thematic-events');
  const eventList = document.getElementById('thematic-event-list');
  const eventStatus = document.getElementById('thematic-events-status');
  const eventControl = controls.find(control => control.dataset.theme === 'events');
  const today = () => new Intl.DateTimeFormat('sv-SE', {timeZone: 'Europe/Prague'}).format(new Date());
  const upcoming = points => points.filter(point => point.end >= today()).sort((a, b) => a.start.localeCompare(b.start));
  const dayLabel = day => day.split('-').reverse().map(Number).join('. ') + '.';
  const when = point => {
    const day = dayLabel(point.start) + (point.end !== point.start ? ' – ' + dayLabel(point.end) : '');
    return day + (point.time ? ' · ' + point.time : '');
  };
  const namespace = 'http://www.w3.org/2000/svg';
  const svgElement = name => document.createElementNS(namespace, name);
  function pinIcon(name) {
    const icon = svgElement('svg');
    icon.setAttribute('viewBox', '0 0 24 24');
    icon.setAttribute('aria-hidden', 'true');
    icon.dataset.icon = name;
    const path = svgElement('path');
    path.setAttribute('d', MAP_PIN_PATHS[name] || MAP_PIN_PATHS.place);
    icon.append(path);
    return icon;
  }
  const world = svgElement('g');
  const pattern = svgElement('pattern');
  pattern.id = 'theme-works-hatch';
  pattern.setAttribute('patternUnits', 'userSpaceOnUse');
  pattern.setAttribute('width', '8');
  pattern.setAttribute('height', '8');
  const stripe = svgElement('path');
  stripe.setAttribute('d', 'M-2 2L2 -2M0 8L8 0M6 10L10 6');
  pattern.append(stripe);
  const defs = svgElement('defs');
  defs.append(pattern);
  svg.append(defs, world);

  const layers = new Map();
  let loading;
  let updatesPromise, updateDue = 0;
  let eventsLoading = false;
  const data = () => loading ??= fetch('tematicke-vrstvy.json' + version).then(response => {
    if (!response.ok) throw new Error('HTTP ' + response.status);
    return response.json();
  }).catch(error => {
    loading = undefined;
    throw error;
  });
  function getUpdates() {
    if (!updatesPromise || Date.now() > updateDue) {
      updateDue = Date.now() + 900000;
      updatesPromise = fetch('api/aktualne', {signal: AbortSignal.timeout(16000)}).then(response => {
        if (!response.ok) return {};
        return response.json();
      }).catch(() => ({}));
    }
    return updatesPromise;
  }
  let visible = false;
  let previousTransform = '';

  function makePath(band, area) {
    const path = svgElement('path');
    path.setAttribute('d', band.paths.flatMap(polygon => polygon.map(ring =>
      'M' + ring.map(coordinates => project(...coordinates).map(v => v.toFixed(1)).join(',')).join('L') + (area ? 'Z' : '')
    )).join(' '));
    path.setAttribute('class', 'thematic-' + band.style);
    path.style.setProperty('--band-color', band.color);
    if (area) path.setAttribute('fill-rule', 'evenodd');
    return path;
  }

  function createLayer(group) {
    const graphic = svgElement('g');
    const key = document.createElement('div');
    const title = document.createElement('b');
    title.textContent = group.name;
    key.append(title);
    for (const band of group.bands) {
      if (band.paths.length) {
        const area = band.style === 'fill';
        const path = makePath(band, area);
        if (!area) {
          const outline = path.cloneNode();
          outline.classList.add('thematic-outline');
          graphic.append(outline);
        }
        graphic.append(path);
      }
      const row = document.createElement('span');
      const sample = document.createElement('i');
      sample.className = 'thematic-sample thematic-sample-' + band.style;
      sample.style.setProperty('--band-color', band.color);
      sample.setAttribute('aria-hidden', 'true');
      if (band.style === 'point' || group.id === 'gastro') {
        sample.classList.add('thematic-sample-point');
        sample.append(pinIcon(band.style === 'point' ? group.id : band.style));
      }
      row.append(sample, band.label);
      key.append(row);
    }
    const hits = [];
    const areas = svgElement('g');
    const roofs = svgElement('g');
    const ordered = [...(group.markers || [])].sort((a, b) => (b.area || 0) - (a.area || 0));
    for (const point of ordered) {
      for (const surface of point.surfaces || []) {
        if (!surface.paths.length) continue;
        const path = makePath(surface, true);
        if (surface.style === 'construction' && point.title === 'Dornych – probíhající stavba') path.classList.add('thematic-dornych-construction');
        (surface.style === 'roof' ? roofs : areas).append(path);
        hits.push({path, point});
      }
    }
    graphic.append(areas, roofs);
    const points = document.createElement('div');
    const pinPoints = group.markers || [];
    const occupied = new Set();
    const pins = pinPoints.map(point => {
      const style = group.bands.find(band => band.style === (point.category || 'point'));
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'thematic-pin';
      if (group.id === 'featured') button.classList.add('featured-pin', 'featured-' + point.category);
      button.title = point.title;
      button.setAttribute('aria-label', point.title);
      button.append(pinIcon(point.category || group.id));
      button.style.setProperty('--band-color', style.color);
      button.addEventListener('click', () => select(point));
      points.append(button);
      const coordKey = point.xy.join(',');
      const duplicateEvent = group.id === 'events' && occupied.has(coordKey);
      occupied.add(coordKey);
      return {button, position: project(...point.xy), minScale: point.minScale || 0, duplicateEvent, dornych: point.title.startsWith('Dornych – ')};
    });
    return {graphic, key, points, pins, hits};
  }

  function register(group) {
    const old = layers.get(group.id);
    if (old) {
      old.graphic.remove();
      old.key.remove();
      old.points.remove();
    }
    const layer = createLayer(group);
    world.append(layer.graphic);
    legend.append(layer.key);
    markers.append(layer.points);
    layers.set(group.id, layer);
  }

  function showEventList(points, message) {
    eventStatus.textContent = message || (points.length ? '' : 'Pro tento výřez teď nejsou zveřejněné žádné akce.');
    eventList.replaceChildren();
    for (const point of points) {
      const item = document.createElement('li');
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = when(point) + ' · ' + point.title;
      button.addEventListener('click', () => focus(point));
      item.append(button);
      eventList.append(item);
    }
  }

  async function refreshEvents(group) {
    if (eventsLoading) return;
    eventsLoading = true;
    try {
      const {events} = await getUpdates();
      const points = upcoming(Array.isArray(events) ? [...group.markers.filter(point => point.town), ...events] : group.markers);
      register({...group, markers: points});
      showEventList(points, Array.isArray(events) ? '' : 'Přehled z uložených podkladů');
      update();
    } finally {
      eventsLoading = false;
    }
  }

  function update() {
    const active = new Set(controls.filter(control => control.checked).map(control => control.dataset.theme));
    for (const [id, {graphic, key, points}] of layers) {
      graphic.style.display = active.has(id) ? '' : 'none';
      key.hidden = !active.has(id);
      points.hidden = id !== 'featured' && !active.has(id);
    }
    const visibleThemes = [...active].some(id => layers.has(id));
    visible = visibleThemes || layers.has('featured');
    previousTransform = '';
    eventBox.hidden = !active.has('events');
    svg.classList.toggle('both-projects', active.has('projects') && active.has('planned'));
    legend.hidden = !visibleThemes;
    svg.style.display = visibleThemes ? '' : 'none';
  }

  async function change() {
    if (!controls.some(control => control.checked)) {
      status.textContent = '';
      update();
      return;
    }
    if (!layers.has('events')) status.textContent = 'Načítám datové vrstvy…';
    try {
      const payload = await data();
      const events = payload.groups.find(group => group.id === 'events');
      if (payload.featured && !layers.has('featured')) register(payload.featured);
      if (!layers.has('events')) {
        for (const group of payload.groups) {
          if (group === events) {
            const points = upcoming(group.markers);
            register({...group, markers: points});
            showEventList(points, 'Přehled z uložených podkladů');
          } else {
            register(group);
          }
        }
      }
      if (events && eventControl?.checked) refreshEvents(events);
      status.textContent = '';
    } catch (error) {
      loading = undefined;
      controls.forEach(control => {
        if (control.checked) { control.checked = false; control.dispatchEvent(new Event('theme-reset')); }
      });
      status.textContent = 'Vrstvy se nepodařilo načíst. Zkus je zapnout znovu.';
      console.warn('Datové vrstvy', error);
    }
    update();
  }

  for (const control of controls) control.addEventListener('change', () => {
    if (control === eventControl && control.checked) eventBox.open = true;
    change();
  });
  update();
  data().then(({featured}) => {
    if (featured && !layers.has('featured')) {
      register(featured);
      update();
    }
  }).catch(() => {});
  if (controls.some(control => control.checked)) change();

  function draw(scale, x, y, width, height) {
    if (!visible) return;
    const transform = `translate(${x} ${y}) scale(${scale})`;
    const viewport = transform + width + 'x' + height;
    if (viewport !== previousTransform) {
      world.setAttribute('transform', transform);
      pattern.setAttribute('patternTransform', 'scale(' + (1 / scale) + ')');
      previousTransform = viewport;
      const bothProjects = !layers.get('planned')?.points.hidden && !layers.get('projects')?.points.hidden;
      for (const [id, {points, pins}] of layers) {
        if (points.hidden) continue;
        for (const {button, position, minScale, duplicateEvent, dornych} of pins) {
          const offset = bothProjects && dornych ? (id === 'planned' ? 12 : -12) : 0;
          const left = x + position[0] * scale + offset;
          const top = y + position[1] * scale;
          button.hidden = duplicateEvent || scale < minScale || left < 0 || left > width || top < 0 || top > height;
          button.style.left = left + 'px';
          button.style.top = top + 'px';
        }
      }
    }
  }

  function pick(x, y) {
    if (!visible) return false;
    const position = new DOMPoint(x, y);
    for (const {points, hits} of [...layers.values()].reverse()) {
      if (points.hidden) continue;
      for (const {path, point} of [...hits].reverse()) {
        if (path.isPointInFill(position)) {
          select(point);
          return true;
        }
      }
    }
    return false;
  }

  return {draw, pick, data, getUpdates, when, upcoming};
}

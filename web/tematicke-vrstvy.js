'use strict';

function initThematicLayers(project, version, select) {
  const panel = document.getElementById('thematic-controls');
  const svg = document.getElementById('thematic-map');
  const markers = document.getElementById('thematic-markers');
  const legend = document.getElementById('thematic-legend');
  const status = document.getElementById('thematic-status');
  const controls = Array.from(panel.querySelectorAll('input[data-theme]'));
  const namespace = 'http://www.w3.org/2000/svg';
  const world = document.createElementNS(namespace, 'g');
  svg.append(world);

  const layers = new Map();
  let loading;
  let visible = false;
  let previousTransform = '';

  function createLayer(group) {
    const graphic = document.createElementNS(namespace, 'g');
    const key = document.createElement('div');
    const title = document.createElement('b');
    title.textContent = group.name;
    key.append(title);
    for (const band of group.bands) {
      if (band.paths.length) {
        const area = band.style === 'fill';
        const path = document.createElementNS(namespace, 'path');
        path.setAttribute('d', band.paths.flatMap(polygon => polygon.map(ring =>
          'M' + ring.map(([x, y]) => project(x, y).map(v => v.toFixed(1)).join(',')).join('L') + (area ? 'Z' : '')
        )).join(' '));
        path.setAttribute('class', 'thematic-' + band.style);
        path.style.setProperty('--band-color', band.color);
        if (area) {
          path.setAttribute('fill-rule', 'evenodd');
        } else {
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
      if (band.symbol) sample.textContent = band.symbol;
      row.append(sample, band.label);
      key.append(row);
    }
    const points = document.createElement('div');
    const style = group.bands.find(band => band.style === 'point');
    const pins = (group.markers || []).map(point => {
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'thematic-pin';
      button.title = point.title;
      button.setAttribute('aria-label', point.title);
      button.textContent = style.symbol;
      button.style.setProperty('--band-color', style.color);
      button.addEventListener('click', () => select(point));
      points.append(button);
      return {button, position: project(...point.xy), dornych: point.title.startsWith('Dornych – ')};
    });
    return {graphic, key, points, pins};
  }

  function update() {
    const active = new Set(controls.filter(control => control.checked).map(control => control.dataset.theme));
    for (const [id, {graphic, key, points}] of layers) {
      graphic.style.display = active.has(id) ? '' : 'none';
      key.hidden = points.hidden = !active.has(id);
    }
    visible = active.size > 0 && layers.size > 0;
    previousTransform = '';
    legend.hidden = !visible;
    svg.style.display = visible ? '' : 'none';
  }

  async function change() {
    if (!controls.some(control => control.checked)) {
      status.textContent = '';
      update();
      return;
    }
    if (layers.size) {
      update();
      return;
    }
    status.textContent = 'Načítám datové vrstvy…';
    try {
      loading ??= fetch('tematicke-vrstvy.json' + version).then(response => {
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
      });
      const data = await loading;
      if (!layers.size) {
        for (const group of data.groups) {
          const layer = createLayer(group);
          world.append(layer.graphic);
          legend.append(layer.key);
          markers.append(layer.points);
          layers.set(group.id, layer);
        }
      }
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

  for (const control of controls) control.addEventListener('change', change);
  update();
  if (controls.some(control => control.checked)) change();

  return (scale, x, y, width, height) => {
    if (!visible) return;
    const transform = `translate(${x} ${y}) scale(${scale})`;
    const viewport = transform + width + 'x' + height;
    if (viewport !== previousTransform) {
      world.setAttribute('transform', transform);
      previousTransform = viewport;
      const bothProjects = !layers.get('planned')?.points.hidden && !layers.get('projects')?.points.hidden;
      for (const [id, {points, pins}] of layers) {
        if (points.hidden) continue;
        for (const {button, position, dornych} of pins) {
          const offset = bothProjects && dornych ? (id === 'planned' ? 12 : -12) : 0;
          const left = x + position[0] * scale + offset;
          const top = y + position[1] * scale;
          button.hidden = left < 0 || left > width || top < 0 || top > height;
          button.style.left = left + 'px';
          button.style.top = top + 'px';
        }
      }
    }
  };
}

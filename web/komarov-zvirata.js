'use strict';

// Vlastní pixelové kresby pro Jižanský dvorek. Tečky v mřížce jsou průhledné.
const FARM_SPRITES = {
  bird: [2.9, ['#342b26', '#fff0d2', '#c9c6b5', '#e79947'], [
    '.......011.',
    '......01103',
    '......012..',
    '.....011...',
    '.0000110...',
    '01111120...',
    '.022220....',
    '...3.3.....',
  ]],
  pig: [3.4, ['#4c2e34', '#edab9b', '#bf766a', '#ffcab4'], [
    '..........01...',
    '.0.......0110..',
    '..000000011103.',
    '.01111111111110',
    '.01111111112220',
    '..02222222200..',
    '...02...02.....',
    '...00...00.....',
  ]],
  goat: [3.6, ['#302921', '#e6d0a8', '#a88d73', '#fff1ca'], [
    '.........0.0..',
    '.........021..',
    '........03310.',
    '..0.....011101',
    '...000001110..',
    '..0111111120..',
    '..022222002...',
    '...02...02....',
    '...00...00....',
  ]],
  sheep: [3.5, ['#302921', '#fff2d8', '#cbb99b', '#786452'], [
    '...00.00......',
    '..0110110.03..',
    '.011111110310.',
    '01111111110330',
    '0111111111230.',
    '.02222222200..',
    '...03...03....',
    '...00...00....',
  ]],
  pony: [4.3, ['#2d2422', '#af7045', '#7d4a32', '#d39a63'], [
    '.........00.0..',
    '.........0210..',
    '........023110.',
    '........0231110',
    '...00000233100.',
    '..0133311110...',
    '.02111111120...',
    '.02022222020...',
    '.0.01...01.....',
    '...02...02.....',
    '...00...00.....',
  ]],
  cow: [4.8, ['#332720', '#b86e3e', '#884529', '#efdbb4'], [
    '........03...30...',
    '.........03030....',
    '.........011110...',
    '.0.000000111101...',
    '..01111111111110..',
    '..01111111211120..',
    '..0222222220000...',
    '...021.021........',
    '...002.002........',
  ]],
  deer: [4.1, ['#38271e', '#b88553', '#e9c6a1', '#9c6540'], [
    '...........0.0..',
    '........0..0.0..',
    '.........0000...',
    '..........00....',
    '.........0120...',
    '........013100..',
    '..0000001330....',
    '.01212111130....',
    '.0121211120.....',
    '..033333000.....',
    '...03....03.....',
    '...00....00.....',
  ]],
  kangaroo: [4.0, ['#392b22', '#bd895e', '#e2ba8c', '#885f45'], [
    '.........0.0...',
    '.........013...',
    '.........013...',
    '........01110..',
    '.......0111120.',
    '......011100...',
    '......01120....',
    '.....011120....',
    '0...01112230...',
    '.0001111120....',
    '...0221110.....',
    '......03110....',
    '.......00000...',
  ]],
  donkey: [4.0, ['#2c2b28', '#a9a19a', '#716a68', '#e0d3c0'], [
    '.........0.0...',
    '.........121...',
    '........01210..',
    '........011310.',
    '...00000111300.',
    '.00111111120...',
    '..0222222220...',
    '..0.01...01....',
    '....02...02....',
    '....00...00....',
  ]],
};

function farmSprite(kind) {
  const [size, colors, rows] = FARM_SPRITES[kind];
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns, 'svg');
  svg.setAttribute('viewBox', '0 0 ' + Math.max(...rows.map(row => row.length)) + ' ' + rows.length);
  svg.setAttribute('shape-rendering', 'crispEdges');
  svg.setAttribute('aria-hidden', 'true');
  rows.forEach((row, y) => {
    [...row].forEach((pixel, x) => {
      if (pixel === '.') return;
      const rect = document.createElementNS(ns, 'rect');
      rect.setAttribute('x', x);
      rect.setAttribute('y', y);
      rect.setAttribute('width', 1);
      rect.setAttribute('height', 1);
      rect.setAttribute('fill', colors[Number(pixel)]);
      svg.append(rect);
    });
  });
  return {svg, size};
}

function initFarmAnimals(project, version, select) {
  const container = document.getElementById('farm-animals');
  if (!container) return null;

  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  let animals = [];
  let lastCamera, lastStep = 0, lastLight;
  let nextLoad = 0;

  function createAnimals(groups) {
    return groups.flatMap(point => point.offsets.map(([dx, dy], index) => {
      const button = document.createElement('button');
      const sprite = farmSprite(point.sprite);
      button.className = 'farm-animal';
      button.type = 'button';
      button.title = point.title;
      button.setAttribute('aria-label', point.title);
      button.hidden = true;
      button.append(sprite.svg);
      button.addEventListener('click', () => select(point));
      container.append(button);
      return {
        button, sprite, center: [point.xy[0] + dx, point.xy[1] + dy],
        phase: (point.xy[0] + point.xy[1]) * .13 + index * 2.4,
        pace: .28 + (index % 3) * .06,
        position: null,
      };
    }));
  }

  function load(now) {
    nextLoad = Infinity;
    fetch('zvirata-dvorek.json' + version)
      .then(response => {
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
      })
      .then(groups => { animals = createAnimals(groups); })
      .catch(error => {
        nextLoad = now + 15000;
        console.warn('Jižanský dvorek', error);
      });
  }

  function draw(now, scale, x, y, width, height, night) {
    if (!animals.length && now >= nextLoad) load(now);
    if (!animals.length) return;
    const camera = [scale, x, y, width, height].join(',');
    const newView = camera !== lastCamera;
    const step = now - lastStep >= 45;
    const light = Math.round((1 - night * .44) * 20) / 20;
    if (light !== lastLight) {
      container.style.filter = 'brightness(' + light + ')';
      lastLight = light;
    }
    if (!newView && !step) return;
    lastCamera = camera;
    if (step) lastStep = now;

    for (const animal of animals) {
      const {button, center, sprite} = animal;
      const [ix, iy] = animal.anchor ??= project(...center);
      const margin = 36 + scale * 12;
      const anchorX = x + ix * scale, anchorY = y + iy * scale;
      const visible = scale >= .38 && anchorX >= -margin && anchorX <= width + margin
        && anchorY >= -margin && anchorY <= height + margin;
      if (button.hidden === visible) button.hidden = !visible;
      if (!visible) continue;
      if (newView) button.style.width = Math.min(66, Math.max(15, sprite.size * scale / .2)) + 'px';

      if (!animal.position || (step && !button.matches(':hover, :focus'))) {
        const t = now / 1000 * animal.pace + animal.phase;
        const east = reducedMotion.matches ? 0 : Math.sin(t) * 2.3;
        const north = reducedMotion.matches ? 0 : Math.sin(t * .83 + animal.phase) * 1.8;
        animal.position = project(center[0] + east, center[1] + north);
        sprite.svg.style.transform = east < 0 ? 'scaleX(-1)' : '';
      }
      const left = x + animal.position[0] * scale;
      const top = y + animal.position[1] * scale;
      button.style.transform = 'translate(' + left.toFixed(1) + 'px,' + top.toFixed(1) + 'px) translate(-50%, -90%)';
      button.style.zIndex = Math.max(0, Math.round(top));
    }
  }
  return {draw};
}

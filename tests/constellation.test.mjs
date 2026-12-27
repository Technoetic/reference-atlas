import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { AtlasScreen, mapMarkup } from '../src/screens/atlas.mjs';
import { Constellation, hubPosition, orbitSlots } from '../src/visuals/constellation.mjs';

const plugins = ['agentic-vault', 'semantic-crosscheck', 'node-pg-defense', 'decision-router', 'epcis', 'bqa'];
const sources = Array.from({ length: 420 }, (_, i) => ({
  id: `id${i}`, title: `Source ${i}`, tags: i === 419 ? ['A & B'] : ['SQL'],
  uses: (i === 419 ? plugins.slice(0, 2) : [plugins[i % plugins.length]]).map(plugin => ({ plugin })),
}));

function hubs(width, height) {
  return plugins.map((plugin, i) => {
    const [x, y] = hubPosition(i, plugins.length);
    return { plugin, x: width * x / 100, y: height * y / 100, radius: width > 450 ? 54 : 44 };
  });
}

function control() {
  const node = new EventTarget();
  node.hidden = false;
  node.style = {
    setProperty(name, value) { this[name] = value; },
    removeProperty(name) { delete this[name]; },
  };
  node.getAttribute = name => node[name] ?? null;
  node.setAttribute = (name, value) => { node[name] = String(value); };
  node.toggleAttribute = (name, value) => { node[name] = value; };
  node.send = (type, data = {}) => node.dispatchEvent(Object.assign(new Event(type, { cancelable: true }), data));
  return node;
}

function setup(t, { canvas = true, reduced = false } = {}) {
  const pending = new Map();
  const document = Object.assign(control(), { hidden: false, visibilityState: 'visible' });
  const preference = Object.assign(control(), { matches: reduced, media: '(prefers-reduced-motion: reduce)' });
  const matchMedia = query => /prefers-reduced-motion/.test(query) ? preference : Object.assign(control(), { matches: false });
  let sequence = 0, observer, now = performance.now();
  const globals = {
    document, window: Object.assign(control(), { matchMedia }), matchMedia,
    requestAnimationFrame(fn) { pending.set(++sequence, fn); return sequence; },
    cancelAnimationFrame(id) { pending.delete(id); },
    IntersectionObserver: class {
      constructor(fn) { observer = fn; }
      observe() {}
      disconnect() {}
    },
  };
  const restore = [];
  let graph;
  t.after(() => {
    try { graph?.destroy(); }
    finally { restore.forEach(reset => reset()); }
  });
  for (const [key, value] of Object.entries(globals)) {
    const original = Object.getOwnPropertyDescriptor(globalThis, key);
    globalThis[key] = value;
    restore.push(() => original ? Object.defineProperty(globalThis, key, original) : delete globalThis[key]);
  }
  const drawing = [];
  const context = new Proxy({}, {
    get(target, key) {
      if (key in target) return target[key];
      if (String(key).endsWith('Gradient')) return () => ({ addColorStop() {} });
      return (...args) => drawing.push([key, ...args.filter(arg => typeof arg === 'number')]);
    },
    set(target, key, value) {
      if (typeof value === 'number' || typeof value === 'string') drawing.push([key, value]);
      target[key] = value;
      return true;
    },
  });
  const fields = {};
  const labels = hubs(720, 480).map(h => Object.assign(control(), {
    dataset: { plugin: h.plugin }, offsetLeft: h.x, offsetTop: h.y, offsetWidth: h.radius * 2,
  }));
  const element = {
    querySelector(name) {
      if (/map-(toolbar|summary|reader|zoom|topic|count|list|title|connections|legend|note)|data-map/.test(name)) return null;
      return fields[name] ||= control();
    },
    querySelectorAll(name) { return name === '.map-hub' ? labels : []; },
  };
  const stage = Object.assign(element.querySelector('.map-stage'), {
    clientWidth: 720, clientHeight: 480, getBoundingClientRect: () => ({ left: 20, top: 10, width: 720, height: 480 }),
  });
  const surface = element.querySelector('canvas');
  surface.getContext = () => canvas ? context : null;
  surface.getBoundingClientRect = stage.getBoundingClientRect;
  document.createElement = name => name === 'canvas' ? Object.assign(control(), { getContext: surface.getContext }) : control();
  element.querySelector('.map-fallback').hidden = true;
  const opened = [];
  graph = new Constellation(element, sources, source => opened.push(source.id));
  function frame() {
    drawing.length = 0;
    now += 250;
    for (const [id, draw] of [...pending]) { pending.delete(id); draw(now); }
    return drawing.slice();
  }
  function reduce(matches) {
    preference.matches = matches;
    preference.send('change', { matches });
  }
  function hidden(value) {
    document.hidden = value;
    document.visibilityState = value ? 'hidden' : 'visible';
    document.send('visibilitychange');
  }
  return { graph, fields, stage, pending, frame, labels, opened, reduce, hidden,
    visible: yes => observer([{ isIntersecting: yes, intersectionRatio: yes ? 1 : 0 }]) };
}

test('the map has seven labeled hubs, keyboard guidance and a library fallback without the old control panels', () => {
  const markup = mapMarkup(sources);
  assert.doesNotMatch(markup, /\bmap-(toolbar|summary|reader|topic|zoom)\b|\bdata-map\b|<select\b/);
  assert.doesNotMatch(markup, /<button\b|\brole=["']button["']|\borbit-motion\b/i);
  assert.match(markup, /<canvas\b/);
  assert.doesNotMatch(markup, /\bmap-(legend|note)\b/);
  assert.equal((markup.match(/\bclass="map-hub\b/g) || []).length, 7);
  for (const plugin of plugins) assert.ok(markup.includes(`data-plugin="${plugin}"`));
  const stage = markup.match(/<[^>]*class="map-stage"[^>]*>/)?.[0] ?? '';
  for (const attr of ['role="slider"', 'tabindex="0"', 'aria-describedby="map-help"']) assert.ok(stage.includes(attr), attr);
  assert.match(markup, /id="map-help"/);
  const fallback = markup.match(/<(\w+)\b[^>]*class="map-fallback"[^>]*>([\s\S]*?)<\/\1>/)?.[2] ?? '';
  assert.match(fallback, /<a\b(?=[^>]*href="\?view=sources")(?=[^>]*data-nav)[^>]*>/);
});

test('phone and desktop slots exclude hub labels, edges and nearby nodes', () => {
  for (const [width, height] of [[280, 340], [720, 480]]) {
    const labels = hubs(width, height);
    const slots = orbitSlots(width, height, labels);
    assert.ok(slots.length > 30);
    for (const [i, point] of slots.entries()) {
      assert.ok(point.x >= 13 && point.x <= width - 13 && point.y >= 13 && point.y <= height - 13);
      const distance = other => Math.hypot(point.x - other.x, point.y - other.y);
      assert.ok(labels.every(h => distance(h) > h.radius + 15));
      assert.ok(slots.slice(0, i).every(other => distance(other) > 10));
    }
  }
});

test('shared topic URLs filter before sampling and history restores the unfiltered map', t => {
  const { graph, stage, labels, frame, opened } = setup(t);
  const screen = Object.assign(new AtlasScreen({ catalog: { sources, tagAliases: { SQL_OLD: 'SQL' } } }), { graph });
  assert.equal(graph.visibleList.length, 300);
  screen.update({ tag: 'A & B' });
  assert.deepEqual(graph.visibleList.map(source => source.id), ['id419']);
  stage.send('keydown', { key: 'ArrowRight' });
  frame();
  assert.equal(stage['aria-valuenow'], '1');
  assert.match(stage['aria-valuetext'], /Source 419/);
  assert.deepEqual(labels.map(label => Boolean(label['data-connected'])), [true, true, false, false, false, false]);
  stage.send('keydown', { key: 'Enter' });
  assert.deepEqual(opened, ['id419']);
  screen.update({ tag: 'SQL_OLD' });
  assert.equal(graph.topic, 'SQL', 'an old topic name still works');
  screen.update({ tag: '' });
  assert.equal(graph.selected, -1);
  assert.equal(graph.visibleList.length, 300);
  graph.setTopic('retired');
  stage.send('keydown', { key: 'ArrowRight' });
  stage.send('keydown', { key: 'Enter' });
  assert.equal(graph.visibleList.length, 0);
  assert.deepEqual(opened, ['id419']);
});

test('keyboard selection, boundaries, activation and dismissal remain operable', t => {
  const { graph, stage, opened } = setup(t);
  const press = key => stage.send('keydown', { key });
  press('End');
  assert.equal(graph.selected, graph.visibleList.length - 1);
  press('Home');
  assert.equal(graph.selected, 0);
  press('ArrowRight');
  assert.equal(graph.selected, 1);
  press('ArrowLeft');
  assert.equal(graph.selected, 0);
  press('Enter');
  assert.deepEqual(opened, [graph.visibleList[0].id]);
  press('Escape');
  assert.equal(graph.selected, -1);
});

test('keyboard zoom, shift-pan and drag move the viewport without opening a source, zero resets it', t => {
  const { graph, stage, opened, frame } = setup(t, { reduced: true });
  frame();
  const before = structuredClone(graph.points);
  stage.send('keydown', { key: '+' });
  frame();
  assert.notDeepEqual(graph.points, before);
  stage.send('keydown', { key: '-' });
  frame();
  assert.deepEqual(graph.points, before);
  stage.send('keydown', { key: '+' });
  stage.send('keydown', { key: 'ArrowRight', shiftKey: true });
  assert.ok(graph.dx < 0);
  const pointer = { pointerId: 1, pointerType: 'touch', clientX: 20, clientY: 100, button: 0 };
  stage.send('pointerdown', pointer);
  stage.send('pointermove', { ...pointer, clientX: 600 });
  stage.send('pointerup', { ...pointer, clientX: 600 });
  assert.ok(graph.dx > 0);
  assert.equal(graph.selected, -1);
  assert.deepEqual(opened, []);
  stage.send('keydown', { key: '0' });
  frame();
  assert.deepEqual(graph.points, before);
});

const pointerAt = ({ x, y }, pointerType) => ({ pointerId: 11, pointerType, clientX: x + 20, clientY: y + 10, button: 0 });

test('a mouse previews on hover and opens the source once on release', t => {
  const { graph, stage, opened, frame } = setup(t);
  frame();
  const pointer = pointerAt(graph.points[2], 'mouse');
  stage.send('pointermove', pointer);
  assert.equal(graph.hovered, 2);
  assert.equal(graph.selected, -1);
  stage.send('pointerleave');
  assert.equal(graph.hovered, -1);
  stage.send('pointerdown', pointer);
  assert.deepEqual(opened, []);
  stage.send('pointerup', pointer);
  stage.send('pointerleave');
  stage.send('click', pointer);
  assert.deepEqual(opened, [graph.visibleList[2].id]);
});

test('a first touch names the source, a second touch on it opens it', t => {
  const { graph, stage, opened, frame, fields } = setup(t);
  frame();
  const tap = index => {
    const pointer = pointerAt(graph.points[index], 'touch');
    stage.send('pointerdown', pointer);
    stage.send('pointerup', pointer);
  };
  tap(2);
  assert.deepEqual(opened, []);
  assert.equal(graph.selected, 2);
  assert.equal(fields['.map-tooltip'].hidden, false);
  assert.ok(fields['.map-tooltip'].textContent.startsWith(graph.visibleList[2].title));
  tap(40);
  assert.equal(graph.selected, 40);
  assert.deepEqual(opened, []);
  tap(40);
  assert.deepEqual(opened, [graph.visibleList[40].id]);
});

test('the slider range follows the visible points when the topic changes', t => {
  const { graph, stage } = setup(t);
  assert.equal(stage['aria-valuemax'], '300');
  graph.setTopic('A & B');
  assert.equal(stage['aria-valuemax'], '1');
  graph.setTopic('retired');
  assert.equal(stage['aria-valuemax'], '0');
});

test('a sampled map keeps a source from every repository', () => {
  const common = Array.from({ length: 301 }, (_, i) => ({ id: `shared-${i}`, uses: [{ plugin: 'semantic-crosscheck' }, { plugin: 'agentic-vault' }] }));
  const rare = plugins.slice(2).map(plugin => ({ id: plugin, uses: [{ plugin }] }));
  const selected = Constellation.prototype.selectSources([...common, ...rare]);
  assert.equal(selected.length, 300);
  for (const source of rare) assert.ok(selected.includes(source));
});

test('hubs never overlap, whatever the number of repositories', () => {
  for (let count = 1; count <= 9; count++) {
    const spots = Array.from({ length: count }, (_, i) => hubPosition(i, count)).map(([x, y]) => [x * 7.2, y * 4.8]);
    for (const [i, a] of spots.entries()) {
      for (const b of spots.slice(0, i)) assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) > 92, `${count} hubs`);
    }
  }
});

test('visible animation changes canvas drawing over time with just one scheduled frame', t => {
  const { frame, pending } = setup(t);
  frame();
  const first = frame();
  assert.ok(first.some(([op]) => ['arc', 'stroke', 'fill', 'drawImage'].includes(op)));
  assert.equal(pending.size, 1);
  const next = frame();
  assert.ok(next.length > 0);
  assert.notDeepEqual(next, first);
  assert.equal(pending.size, 1);
});

test('reduced motion renders on demand and preference changes toggle the animation loop', t => {
  const { frame, pending, reduce, stage } = setup(t, { reduced: true });
  assert.ok(frame().length > 0);
  assert.equal(pending.size, 0);
  stage.send('keydown', { key: 'End' });
  assert.ok(frame().length > 0);
  assert.equal(pending.size, 0);
  reduce(false);
  frame();
  assert.equal(pending.size, 1);
  reduce(true);
  frame();
  assert.equal(pending.size, 0);
});

test('offscreen and hidden tabs pause independently, destroying prevents restarts', t => {
  const { graph, stage, pending, frame, visible, hidden, reduce } = setup(t);
  frame();
  assert.equal(pending.size, 1);
  visible(false);
  stage.send('keydown', { key: 'End' });
  assert.equal(pending.size, 0);
  hidden(true);
  visible(true);
  assert.equal(pending.size, 0);
  hidden(false);
  assert.equal(pending.size, 1);
  hidden(true);
  assert.equal(pending.size, 0);
  hidden(false);
  assert.equal(pending.size, 1);
  graph.destroy();
  stage.send('keydown', { key: '0' });
  reduce(true);
  hidden(false);
  assert.equal(pending.size, 0);
});

test('missing canvas hides the interactive stage and exposes the fallback without scheduling animation', t => {
  const { fields, stage, pending } = setup(t, { canvas: false });
  assert.equal(stage.hidden, true);
  assert.equal(fields['.map-fallback'].hidden, false);
  assert.equal(pending.size, 0);
});

test('borderless stage keeps unzoomed glows/curves inside canvas, preserves zoomed hub glows, and feathers edges in CSS', async t => {
  const { graph, stage, frame } = setup(t);
  const ops = frame();
  const { width, height, edges } = graph.scene;
  assert.ok(edges.length > 0);
  for (const edge of edges) {
    assert.ok(edge.cx >= 14 && edge.cx <= width - 14, `curve control x out of bounds: ${edge.cx}`);
    assert.ok(edge.cy >= 14 && edge.cy <= height - 14, `curve control y out of bounds: ${edge.cy}`);
  }
  const fills = ops.filter(([op]) => op === 'fillRect');
  assert.ok(fills.length > 0);
  for (const [, x, y, w, h] of fills) {
    assert.ok(x >= 0 && y >= 0 && x + w <= width + 1e-6 && y + h <= height + 1e-6,
      `unzoomed halo fillRect clipped at canvas edge: [${x}, ${y}, ${w}, ${h}] vs ${width}x${height}`);
  }

  // Zoomed views disable hard canvas-edge halo clamping so hub glows stay visible past their 54px discs
  // while the CSS 4-edge feather mask dissolves the stage perimeter smoothly.
  stage.send('keydown', { key: '+' });
  assert.equal(graph.zoom, 1.5);
  assert.equal(graph.scene.clampHalos, false);
  const zoomedOps = frame();
  const zoomedHubHalos = zoomedOps.filter(([op, , , w, h]) => op === 'fillRect' && w > 180 && h > 180);
  assert.ok(zoomedHubHalos.length >= 6, `expected >= 6 unoccluded zoomed hub halos (>180px), got ${zoomedHubHalos.length}`);

  const css = await readFile(new URL('../styles/constellation.css', import.meta.url), 'utf8');
  const stageBlock = css.match(/\.map-stage\s*\{([^}]*)\}/)?.[1] ?? '';
  assert.ok(stageBlock.length > 0, '.map-stage rule must exist');
  assert.doesNotMatch(stageBlock, /border-radius\s*:/, '.map-stage must not clip into a rounded box');
  const canvasBlock = css.match(/\.map-stage canvas\s*\{([^}]*)\}/)?.[1] ?? '';
  assert.ok(canvasBlock.length > 0, '.map-stage canvas rule must exist');
  assert.match(canvasBlock, /linear-gradient\(to right,/, 'canvas mask must feather horizontally');
  assert.match(canvasBlock, /linear-gradient\(to bottom,/, 'canvas mask must feather vertically');
  assert.match(canvasBlock, /-webkit-mask-composite:\s*source-in\s*;/, 'prefixed fallback mask-composite required');
  assert.match(canvasBlock, /(?:^|[\s;])mask-composite:\s*intersect\s*;/, 'standard mask-composite: intersect required');
  assert.ok(
    canvasBlock.indexOf('-webkit-mask-composite') < canvasBlock.search(/(?:^|[\s;])mask-composite:/),
    'prefixed -webkit-mask-composite must precede standard mask-composite',
  );
  assert.ok(
    canvasBlock.indexOf('-webkit-mask-image') < canvasBlock.search(/(?:^|[\s;])mask-image:/),
    'prefixed -webkit-mask-image must precede standard mask-image',
  );
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { AtlasScreen, mapMarkup } from '../src/screens/atlas.mjs';
import { Constellation, orbitSlots } from '../src/visuals/constellation.mjs';

const plugins = ['agentic-vault', 'semantic-crosscheck', 'node-pg-defense', 'agentic-vault-decision-router'];
const sources = Array.from({ length: 420 }, (_, i) => ({
  id: `id${i}`, title: `Source ${i}`, tags: i === 419 ? ['A & B'] : ['SQL'],
  uses: (i === 419 ? plugins.slice(0, 2) : [plugins[i % 4]]).map(plugin => ({ plugin })),
}));

function hubs(width, height) {
  return plugins.map((plugin, i) => ({
    plugin, x: width * (i % 2 ? .68 : .32), y: height * (i > 1 ? .69 : .31), radius: width > 450 ? 54 : 44,
  }));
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
      if (/map-(toolbar|summary|reader|zoom|topic|count|list|title|connections)|data-map/.test(name)) return null;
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
  element.querySelector('.orbit-motion').hidden = true;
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

test('the map has four labeled hubs, keyboard guidance and a library fallback without the old control panels', () => {
  const markup = mapMarkup(sources);
  assert.doesNotMatch(markup, /\bmap-(toolbar|summary|reader|topic|zoom)\b|\bdata-map\b|<select\b/);
  const buttons = markup.match(/<button\b[^>]*>/g) ?? [];
  assert.equal(buttons.length, 1);
  assert.match(buttons[0], /class="orbit-motion"/);
  assert.match(buttons[0], /aria-label="[^"]+"/);
  assert.match(markup, /<canvas\b/);
  assert.match(markup, /class="map-legend"/);
  assert.equal((markup.match(/\bclass="map-hub\b/g) || []).length, 4);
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
  assert.equal(graph.visibleList.length, 300);
  AtlasScreen.prototype.update.call({ graph }, { tag: 'A & B' });
  assert.deepEqual(graph.visibleList.map(source => source.id), ['id419']);
  stage.send('keydown', { key: 'ArrowRight' });
  frame();
  assert.equal(stage['aria-valuenow'], '1');
  assert.match(stage['aria-valuetext'], /Source 419/);
  assert.deepEqual(labels.map(label => Boolean(label['data-connected'])), [true, true, false, false]);
  stage.send('keydown', { key: 'Enter' });
  assert.deepEqual(opened, ['id419']);
  AtlasScreen.prototype.update.call({ graph }, { tag: '' });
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

for (const pointerType of ['mouse', 'touch']) {
  test(pointerType + ' opens the hit source once on release without a second control', t => {
    const { graph, stage, opened, frame } = setup(t);
    frame();
    const { x, y } = graph.points[2];
    const pointer = { pointerId: 11, pointerType, clientX: x + 20, clientY: y + 10, button: 0 };
    if (pointerType === 'mouse') {
      stage.send('pointermove', pointer);
      assert.equal(graph.hovered, 2);
      assert.equal(graph.selected, -1);
      stage.send('pointerleave');
      assert.equal(graph.hovered, -1);
    }
    stage.send('pointerdown', pointer);
    assert.deepEqual(opened, []);
    stage.send('pointerup', pointer);
    assert.deepEqual(opened, [graph.visibleList[2].id]);
    stage.send('pointerleave');
    stage.send('click', pointer);
    assert.equal(opened.length, 1);
  });
}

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

test('the standalone motion control pauses drawing and resumes one animation loop', t => {
  const { fields, frame, pending } = setup(t);
  const motion = fields['.orbit-motion'];
  frame();
  assert.equal(motion.hidden, false);
  assert.equal(pending.size, 1);
  motion.send('click');
  frame();
  assert.equal(pending.size, 0);
  motion.send('click');
  frame();
  assert.equal(pending.size, 1);
});

test('reduced motion renders on demand and preference changes toggle the animation loop', t => {
  const { fields, frame, pending, reduce, stage } = setup(t, { reduced: true });
  assert.ok(frame().length > 0);
  assert.equal(fields['.orbit-motion'].hidden, true);
  assert.equal(pending.size, 0);
  stage.send('keydown', { key: 'End' });
  assert.ok(frame().length > 0);
  assert.equal(pending.size, 0);
  reduce(false);
  frame();
  assert.equal(pending.size, 1);
  assert.equal(fields['.orbit-motion'].hidden, false);
  reduce(true);
  frame();
  assert.equal(fields['.orbit-motion'].hidden, true);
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

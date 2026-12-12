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
  node.style = { setProperty(name, value) { this[name] = value; } };
  node.setAttribute = (name, value) => { node[name] = String(value); };
  node.toggleAttribute = (name, value) => { node[name] = value; };
  node.send = (type, data = {}) => node.dispatchEvent(Object.assign(new Event(type, { cancelable: true }), data));
  return node;
}

function setup(t, canvas = true) {
  const pending = new Map();
  const document = control();
  let sequence = 0, observer;
  const globals = {
    document, window: control(),
    requestAnimationFrame(fn) { pending.set(++sequence, fn); return sequence; },
    cancelAnimationFrame(id) { pending.delete(id); },
    IntersectionObserver: class {
      constructor(fn) { observer = fn; }
      observe() {}
      disconnect() {}
    },
  };
  const restore = [];
  for (const [key, value] of Object.entries(globals)) {
    const original = Object.getOwnPropertyDescriptor(globalThis, key);
    globalThis[key] = value;
    restore.push(() => original ? Object.defineProperty(globalThis, key, original) : delete globalThis[key]);
  }
  const ctx = { createRadialGradient: () => ({ addColorStop() {} }) };
  for (const name of ['setTransform', 'clearRect', 'ellipse', 'stroke', 'beginPath', 'moveTo', 'quadraticCurveTo', 'fillRect', 'arc', 'fill']) ctx[name] = () => {};
  const fields = {};
  const labels = hubs(720, 480).map(h => Object.assign(control(), {
    dataset: { plugin: h.plugin }, offsetLeft: h.x, offsetTop: h.y, offsetWidth: h.radius * 2,
  }));
  const buttons = ['in', 'out', 'reset', 'prev', 'next', 'open'].map(map => Object.assign(control(), { dataset: { map } }));
  const element = {
    querySelector(name) { return fields[name] ||= control(); },
    querySelectorAll(name) { return name === '.map-hub' ? labels : buttons; },
  };
  const stage = Object.assign(element.querySelector('.map-stage'), {
    clientWidth: 720, clientHeight: 480, getBoundingClientRect: () => ({ left: 20, top: 10 }),
  });
  element.querySelector('canvas').getContext = () => canvas ? ctx : null;
  const opened = [], topics = [];
  const graph = new Constellation(element, sources, source => opened.push(source.id), { onTopic: tag => topics.push(tag) });
  t.after(() => { graph.destroy(); restore.forEach(reset => reset()); });
  function frame() {
    for (const [id, draw] of [...pending]) { pending.delete(id); draw(); }
  }
  return { graph, fields, stage, pending, frame, labels, opened, topics, visible: yes => observer([{ isIntersecting: yes }]) };
}

test('topic markup is escaped and the full library remains accessible without the canvas', () => {
  const markup = mapMarkup([{ tags: ['<test>', '<test>'] }]);
  assert.equal(markup.match(/value="&lt;test&gt;"/g).length, 1);
  assert.doesNotMatch(markup, /<test>/);
  assert.match(markup, /href="\?view=sources" data-nav/);
  assert.match(markup, /aria-describedby="map-help"/);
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

test('filter before sampling, share exact topic and restore prior route without emitting another change', t => {
  const { graph, topics, stage, labels, frame, opened } = setup(t);
  assert.equal(graph.visibleList.length, 300);
  assert.match(graph.count.textContent, /300 .*420/);
  graph.filter.value = 'A & B';
  graph.filter.send('change');
  assert.deepEqual(topics, ['A & B']);
  assert.equal(graph.list.href, '?view=sources&tag=A%20%26%20B');
  assert.equal(graph.visibleList.length, 1);
  assert.match(graph.count.textContent, /표시 1 .*주제 1 .*전체 420/);
  stage.send('keydown', { key: 'ArrowRight' });
  frame();
  assert.equal(stage['aria-valuenow'], '1');
  assert.match(stage['aria-valuetext'], /Source 419 .*Agentic Vault .*Semantic Crosscheck/);
  assert.deepEqual(labels.map(label => label['data-connected']), [true, true, false, false]);
  stage.send('keydown', { key: 'Enter' });
  assert.deepEqual(opened, ['id419']);
  AtlasScreen.prototype.update.call({ graph }, { tag: '' });
  assert.equal(graph.selected, -1);
  assert.equal(graph.list.href, '?view=sources');
  assert.deepEqual(topics, ['A & B']);
});

test('zoom and pan change rendered positions and clipping count, reset restores exact layout', t => {
  const { graph, stage, labels, frame } = setup(t);
  const before = graph.points;
  graph.buttons.in.send('click');
  frame();
  assert.equal(graph.buttons.reset.textContent, '150%');
  assert.notEqual(labels[0].style['--dx'], '0px');
  assert.notDeepEqual(graph.points, before);
  assert.doesNotMatch(graph.count.textContent, /표시 300 /);
  stage.send('keydown', { key: 'ArrowRight', shiftKey: true });
  assert.ok(graph.dx < 0);
  const pointer = { pointerId: 1, pointerType: 'touch', clientX: 20, clientY: 100, button: 0 };
  stage.send('pointerdown', pointer);
  stage.send('pointermove', { ...pointer, clientX: 600 });
  stage.send('pointerup', { ...pointer, clientX: 600 });
  assert.equal(graph.dx, 180);
  assert.equal(graph.selected, -1);
  stage.send('keydown', { key: 'Home' });
  assert.ok(graph.points[0].x <= graph.width - 13);
  graph.buttons.reset.send('click');
  assert.deepEqual(graph.points, before);
});

test('hover previews, touch persists after leaving and opens the selected record', t => {
  const { graph, stage, opened } = setup(t);
  const { x, y } = graph.points[2];
  const pointer = { pointerId: 11, clientX: x + 20, clientY: y + 10, button: 0 };
  stage.send('pointermove', pointer);
  assert.equal(graph.hovered, 2);
  assert.equal(graph.selected, -1);
  stage.send('pointerleave');
  for (const type of ['pointerdown', 'pointerup', 'pointerleave']) stage.send(type, { ...pointer, pointerType: 'touch' });
  assert.equal(graph.selected, 2);
  assert.ok(graph.title.textContent.includes(graph.visibleList[2].title));
  graph.buttons.open.send('click');
  assert.deepEqual(opened, [graph.visibleList[2].id]);
});

test('no idle redraw loop, offscreen and hidden tabs pause, destroying detaches events', t => {
  const { graph, stage, pending, frame, visible } = setup(t);
  frame();
  assert.equal(pending.size, 0);
  visible(false);
  stage.send('keydown', { key: 'End' });
  assert.equal(pending.size, 0);
  visible(true);
  assert.equal(pending.size, 1);
  document.hidden = true;
  document.send('visibilitychange');
  assert.equal(pending.size, 0);
  document.hidden = false;
  document.send('visibilitychange');
  assert.equal(pending.size, 1);
  graph.destroy();
  stage.send('keydown', { key: '0' });
  assert.equal(pending.size, 0);
});

test('missing canvas retains topic filtering and an operable text reader including empty results', t => {
  const { graph, fields, opened } = setup(t, false);
  assert.equal(fields['.map-fallback'].hidden, false);
  assert.equal(fields['.map-zoom'].hidden, true);
  graph.setTopic('A & B');
  graph.buttons.next.send('click');
  graph.buttons.open.send('click');
  assert.deepEqual(opened, ['id419']);
  graph.setTopic('retired');
  assert.ok(graph.buttons.open.disabled);
  assert.equal(graph.visibleList.length, 0);
});

import { PLUGINS } from '../core/plugins.mjs';
import { OrbitScene, arrangeNodes, TONES } from './orbits.mjs';

const pluginLabel = plugin => PLUGINS[plugin]?.label || plugin;
const TAU = 2 * Math.PI;
const clamp = (value, min, max) => Math.max(min, Math.min(value, max));
const pluginsFor = source => [...new Set((source.uses || []).map(use => use.plugin))];

// Six hubs form a hexagon that leaves the centre free for shared sources.
// Any other number is spread around an ellipse. Values are percentages.
const HEXAGON = [[29, 18], [71, 18], [81, 48], [19, 48], [29, 78], [71, 78]];
export function hubPosition(index, count) {
  if (count === HEXAGON.length) return HEXAGON[index];
  const angle = TAU * (index / count - .25);
  return [50 + 33 * Math.cos(angle), 48 + 31 * Math.sin(angle)];
}

// Sample along concentric orbits, keeping hit targets away from labels and one another.
export function orbitSlots(width, height, hubs) {
  const cx = width / 2, cy = height / 2, slots = [];
  for (let inset = 14; inset < Math.min(cx, cy) * .78; inset += 14) {
    const rx = cx - inset, ry = cy - inset;
    const count = Math.floor(TAU * Math.min(rx, ry) / 13);
    for (let i = 0; i < count; ++i) {
      const angle = (i + (inset / 14 % 2) * .5) * TAU / count;
      const x = cx + rx * Math.cos(angle), y = cy + ry * Math.sin(angle);
      if (hubs.every(hub => Math.hypot(hub.x - x, hub.y - y) > hub.radius + 16)) {
        slots.push({ x, y, angle });
      }
    }
  }
  // A short golden-angle spiral fills the centre for cross-project citations.
  for (let i = 0; i < 15; i++) {
    const angle = (i * Math.PI * (3 - Math.sqrt(5))) % TAU;
    const radius = 14 * Math.sqrt(i);
    const x = cx + radius * Math.cos(angle), y = cy + radius * Math.sin(angle);
    if (x < 14 || y < 14 || x > width - 14 || y > height - 14) continue;
    if (hubs.some(hub => Math.hypot(hub.x - x, hub.y - y) <= hub.radius + 16)) continue;
    if (slots.every(p => Math.hypot(p.x - x, p.y - y) > 13)) slots.push({ x, y, angle });
  }
  return slots.sort((a, b) => a.angle - b.angle);
}

export class Constellation {
  constructor(element, sources, onSelect, { topic = '' } = {}) {
    this.sources = sources;
    this.onSelect = onSelect;
    this.abort = new AbortController();
    const find = selector => element.querySelector(selector);
    this.canvas = find('canvas');
    this.stage = find('.map-stage');
    this.tip = find('.map-tooltip');
    this.elapsed = 0;
    this.lastTime = null;
    this.selected = this.hovered = -1;
    this.zoom = 1;
    this.dx = this.dy = 0;
    this.hubs = [];
    this.visible = true;
    this.frame = null;
    if (!this.stage?.addEventListener) return;
    const options = { signal: this.abort.signal };
    try { this.context = this.canvas?.getContext('2d'); } catch { this.context = null; }
    if (!this.context) {
      this.stage.hidden = find('.map-legend').hidden = true;
      find('.map-fallback').hidden = false;
      return;
    }
    this.preference = globalThis.matchMedia?.('(prefers-reduced-motion: reduce)');
    this.preference?.addEventListener('change', () => {
      this.lastTime = null;
      this.schedule();
    }, options);
    this.labels = [...element.querySelectorAll('.map-hub')];
    this.labels.forEach((label, i) => {
      const [x, y] = hubPosition(i, this.labels.length);
      label.style.setProperty('--hub-x', `${x}%`);
      label.style.setProperty('--hub-y', `${y}%`);
    });
    this.note = find('.map-note');
    this.stage.addEventListener('keydown', event => this.keydown(event), options);
    this.listenPointer(options);
    this.setTopic(topic);
    if (globalThis.ResizeObserver) {
      this.resize = new ResizeObserver(() => this.measure());
      this.resize.observe(this.stage);
    } else {
      window.addEventListener('resize', () => this.measure(), options);
    }
    if (globalThis.IntersectionObserver) {
      this.viewport = new IntersectionObserver(([entry]) => {
        this.visible = entry.isIntersecting;
        this.schedule();
      });
      this.viewport.observe(this.stage);
    }
    document.addEventListener('visibilitychange', () => this.schedule(), options);
  }

  setTopic(topic = '') {
    if (!this.context) return;
    if (topic === 'all') topic = '';
    if (topic === this.topic) return;
    this.topic = topic;
    this.matches = topic ? this.sources.filter(source => source.tags?.includes(topic)) : this.sources;
    this.selected = this.hovered = -1;
    this.zoom = 1;
    this.dx = this.dy = 0;
    this.measure(true);
  }

  hash(text) {
    let value = 2166136261;
    for (const char of text) value = Math.imul(value ^ char.charCodeAt(0), 16777619);
    return (value >>> 0) / 4294967295;
  }

  selectSources(sources, cap = 300) {
    if (sources.length <= cap) return sources;
    const ranked = sources.map(source => ({ source, shared: pluginsFor(source).length > 1, seed: this.hash(source.id) }))
      .sort((a, b) => b.shared - a.shared || a.seed - b.seed).map(item => item.source);
    // Reserve a point of each colour before filling with shared (white) points.
    // Some filtered topics have only shared citations for a repository.
    const selected = new Set();
    for (const plugin of Object.keys(TONES)) {
      if (selected.size >= cap) break;
      const representative = ranked.find(source => source.uses.length === 1 && source.uses[0].plugin === plugin)
        ?? ranked.find(source => source.uses.some(use => use.plugin === plugin));
      if (representative) selected.add(representative);
    }
    // Keep shared references, then fill in rounds so the largest project
    // cannot crowd out an entire colour on a narrow screen.
    const groups = new Map();
    for (const source of ranked) {
      if (selected.size >= cap) break;
      const owners = pluginsFor(source);
      if (owners.length > 1) selected.add(source);
      else {
        if (!groups.has(owners[0])) groups.set(owners[0], []);
        groups.get(owners[0]).push(source);
      }
    }
    for (let i = 0; selected.size < cap && groups.size; i++) {
      for (const [key, group] of groups) {
        if (i === group.length) groups.delete(key);
        else selected.add(group[i]);
        if (selected.size === cap) break;
      }
    }
    return ranked.filter(source => selected.has(source));
  }

  measure(force = false) {
    const width = this.stage.clientWidth, height = this.stage.clientHeight;
    const ratio = Math.min(globalThis.devicePixelRatio || 1, 2);
    if (!force && width === this.width && height === this.height && ratio === this.ratio) return;
    const previous = this.visibleList?.[this.selected];
    this.width = width;
    this.height = height;
    this.ratio = ratio;
    this.canvas.width = Math.round(this.width * ratio);
    this.canvas.height = Math.round(this.height * ratio);
    this.context.setTransform(ratio, 0, 0, ratio, 0, 0);
    this.hubs = this.labels.map(label => ({
      plugin: label.dataset.plugin, label, x: label.offsetLeft, y: label.offsetTop,
      radius: label.offsetWidth / 2, color: TONES[label.dataset.plugin],
    }));
    const slots = orbitSlots(this.width, this.height, this.hubs);
    this.visibleList = this.selectSources(this.matches, Math.min(300, slots.length));
    this.nodes = arrangeNodes(this.visibleList.map(source => ({
      plugins: pluginsFor(source), seed: this.hash(source.id),
    })), slots, this.hubs);
    this.selected = this.visibleList.indexOf(previous);
    this.stage.setAttribute('aria-valuemax', this.visibleList.length);
    this.note.textContent = this.describe();
    this.move(this.dx, this.dy);
    // Resizing clears the canvas. Paint in this layout pass even when the
    // browser throttles the next frame (for example in a background window).
    if (width && height && this.visible && !document.hidden) this.paint();
  }

  describe() {
    const total = this.matches.length, drawn = this.visibleList.length;
    const topic = this.topic ? `‘${this.topic}’ 자료 ` : '자료 ';
    return total === drawn ? `${topic}${total}건을 모두 그렸습니다.` : `${topic}${total}건 가운데 ${drawn}건을 그렸습니다.`;
  }

  project(point) {
    return {
      x: (point.x - this.width / 2) * this.zoom + this.width / 2 + this.dx,
      y: (point.y - this.height / 2) * this.zoom + this.height / 2 + this.dy,
    };
  }

  setZoom(value) {
    const zoom = clamp(value, 1, 4);
    const anchor = this.nodes[this.selected];
    const change = this.zoom - zoom;
    this.zoom = zoom;
    this.move(this.dx + (anchor ? anchor.x - this.width / 2 : 0) * change,
      this.dy + (anchor ? anchor.y - this.height / 2 : 0) * change);
  }

  move(x, y) {
    const limitX = this.width * (this.zoom - 1) / 2, limitY = this.height * (this.zoom - 1) / 2;
    this.dx = clamp(x, -limitX, limitX);
    this.dy = clamp(y, -limitY, limitY);
    this.stage.toggleAttribute('data-zoomed', this.zoom > 1);
    this.stage.toggleAttribute('data-hit', false);
    this.hovered = -1;
    this.points = this.nodes.map(node => this.project(node));
    const hubs = this.hubs.map(hub => {
      const point = this.project(hub);
      hub.label.style.setProperty('--dx', `${point.x - hub.x}px`);
      hub.label.style.setProperty('--dy', `${point.y - hub.y}px`);
      return { ...hub, ...point };
    });
    this.scene = new OrbitScene(this.nodes, this.points, hubs, this.width, this.height);
    this.updateFocus();
    this.schedule();
  }

  step(delta) {
    const size = this.visibleList.length;
    if (!size) return;
    const start = this.selected < 0 && delta < 0 ? 0 : this.selected;
    this.choose((start + delta + size) % size);
  }

  choose(index) {
    this.selected = index;
    this.hovered = -1;
    this.stage.toggleAttribute('data-hit', false);
    this.updateFocus();
    const point = this.points?.[index];
    if (point && (point.x < 14 || point.x > this.width - 14 || point.y < 14 || point.y > this.height - 14)) {
      this.move(this.dx + this.width / 2 - point.x, this.dy + this.height / 2 - point.y);
    } else {
      this.schedule();
    }
  }

  preview(index) {
    if (this.hovered === index) return;
    this.hovered = index;
    this.stage.toggleAttribute('data-hit', index >= 0);
    this.updateFocus();
    this.schedule();
  }

  updateFocus() {
    const active = this.hovered >= 0 ? this.hovered : this.selected;
    const source = this.visibleList[active];
    for (const { plugin, label } of this.hubs) {
      const connected = Boolean(this.nodes[active]?.plugins.includes(plugin));
      label.toggleAttribute('data-connected', connected);
      label.toggleAttribute('data-muted', active >= 0 && !connected);
    }
    this.tip.hidden = !source;
    if (source) {
      const { x, y } = this.points[active];
      const margin = Math.min(this.width * .38, 127) + 2;
      this.tip.textContent = `${source.title} ↗`;
      this.tip.style.setProperty('--tip-x', `${clamp(x, margin, this.width - margin)}px`);
      this.tip.style.setProperty('--tip-y', `${y < 55 ? y + 50 : y - 14}px`);
    }
    if (this.hovered >= 0) return;
    this.stage.setAttribute('aria-valuenow', this.selected + 1);
    this.stage.setAttribute('aria-valuetext', source
      ? `${source.title} · ${this.nodes[active].plugins.map(pluginLabel).join(' · ')}`
      : this.visibleList.length ? '선택 전' : '일치하는 출처 없음');
  }

  open() {
    const source = this.visibleList[this.selected];
    if (source) this.onSelect(source);
  }

  keydown(event) {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    const arrows = { ArrowLeft: [-1, 0], ArrowDown: [0, -1], ArrowRight: [1, 0], ArrowUp: [0, 1] };
    const key = event.key;
    if (Object.hasOwn(arrows, key)) {
      const [x, y] = arrows[key];
      if (event.shiftKey) this.move(this.dx - x * 48, this.dy + y * 48);
      else this.step(x + y);
    } else if (key === 'Home' && this.visibleList.length) this.choose(0);
    else if (key === 'End') this.choose(this.visibleList.length - 1);
    else if (key === '+' || key === '=') this.setZoom(this.zoom + .5);
    else if (key === '-') this.setZoom(this.zoom - .5);
    else if (key === '0') this.setZoom(1);
    else if (key === 'Escape') this.choose(-1);
    else if (key === 'Enter' || key === ' ') this.selected < 0 ? this.step(1) : this.open();
    else return;
    event.preventDefault();
  }

  hit(event) {
    const bounds = this.stage.getBoundingClientRect();
    const x = event.clientX - bounds.left, y = event.clientY - bounds.top;
    let nearest = -1, limit = event.pointerType === 'touch' ? 22 : 13;
    this.points.forEach((point, index) => {
      if (point.x < 0 || point.y < 0 || point.x > this.width || point.y > this.height) return;
      const distance = Math.hypot(point.x - x, point.y - y);
      if (distance < limit) { nearest = index; limit = distance; }
    });
    return nearest;
  }

  listenPointer(options) {
    let drag;
    this.stage.addEventListener('pointerdown', event => {
      if (event.button !== 0 || event.isPrimary === false) return;
      drag = { id: event.pointerId, x: event.clientX, y: event.clientY, dx: this.dx, dy: this.dy };
      this.stage.setPointerCapture?.(event.pointerId);
    }, options);
    this.stage.addEventListener('pointermove', event => {
      if (!drag) {
        if (event.pointerType !== 'touch') this.preview(this.hit(event));
        return;
      }
      if (event.pointerId !== drag.id) return;
      const x = event.clientX - drag.x, y = event.clientY - drag.y;
      if (!drag.moved && Math.hypot(x, y) < 6) return;
      drag.moved = true;
      if (this.zoom > 1) {
        this.stage.toggleAttribute('data-dragging', true);
        this.move(drag.dx + x, drag.dy + y);
      }
    }, options);
    const release = event => {
      if (!drag || event.pointerId !== drag.id) return;
      const clicked = event.type === 'pointerup' && !drag.moved;
      drag = null;
      this.stage.toggleAttribute('data-dragging', false);
      if (!clicked) return;
      const index = this.hit(event);
      // A finger cannot hover, so its first tap only shows the name.
      const named = event.pointerType !== 'touch' || index === this.selected;
      this.choose(index);
      if (named) this.open();
    };
    for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) this.stage.addEventListener(type, release, options);
    this.stage.addEventListener('pointerleave', () => this.preview(-1), options);
  }

  schedule() {
    if (this.abort.signal.aborted) return;
    if (document.hidden || !this.visible || !this.width || !this.height) {
      if (this.frame != null) cancelAnimationFrame(this.frame);
      this.frame = this.lastTime = null;
    } else if (this.frame == null) {
      this.frame = requestAnimationFrame(time => this.draw(time));
    }
  }

  draw(time) {
    this.frame = null;
    const animate = !this.preference?.matches && this.nodes.length > 0;
    if (animate && this.lastTime != null) this.elapsed += Math.min(64, time - this.lastTime) / 1000;
    this.lastTime = time;
    this.paint();
    if (animate) this.schedule();
  }

  paint() {
    this.scene.draw(this.context, this.elapsed, this.hovered >= 0 ? this.hovered : this.selected);
  }

  destroy() {
    this.abort.abort();
    this.resize?.disconnect();
    this.viewport?.disconnect();
    this.scene = null;
    if (this.frame != null) cancelAnimationFrame(this.frame);
    this.frame = null;
  }
}

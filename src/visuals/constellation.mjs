import { PLUGINS } from '../core/plugins.mjs';

const pluginLabel = plugin => PLUGINS[plugin]?.label || plugin;
const HUB_STYLES = {
  'agentic-vault': { color: '#d3fc70', edge: 'rgba(211,252,112,.12)', glow: 'rgba(211,252,112,.17)' },
  'semantic-crosscheck': { color: '#c3b0f6', edge: 'rgba(195,176,246,.13)', glow: 'rgba(195,176,246,.17)' },
  'node-pg-defense': { color: '#ffbf83', edge: 'rgba(255,191,131,.2)', glow: 'rgba(255,191,131,.18)' },
  'agentic-vault-decision-router': { color: '#79d8e5', edge: 'rgba(121,216,229,.21)', glow: 'rgba(121,216,229,.18)' },
};

const TAU = 2 * Math.PI;
const clamp = (value, min, max) => Math.max(min, Math.min(value, max));
const pluginsFor = source => [...new Set((source.uses || []).map(use => use.plugin))];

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
  return slots.sort((a, b) => a.angle - b.angle);
}

export class Constellation {
  constructor(element, sources, onSelect, { topic = '', onTopic } = {}) {
    this.sources = sources;
    this.onSelect = onSelect;
    this.abort = new AbortController();
    const find = selector => element.querySelector(selector);
    this.canvas = find('canvas');
    this.stage = find('.map-stage');
    this.filter = find('.map-topic');
    this.count = find('.map-count');
    this.list = find('.map-list');
    this.title = find('.map-title');
    this.connections = find('.map-connections');
    this.announcement = find('.map-announcement');
    this.selected = this.hovered = -1;
    this.zoom = 1;
    this.dx = this.dy = 0;
    this.hubs = [];
    this.visible = true;
    this.frame = null;
    if (!this.stage?.addEventListener) return;
    this.buttons = Object.fromEntries(Array.from(element.querySelectorAll('[data-map]'), button => [button.dataset.map, button]));
    const options = { signal: this.abort.signal };
    this.filter.addEventListener('change', () => {
      this.setTopic(this.filter.value);
      onTopic?.(this.topic);
    }, options);
    const actions = {
      prev: () => this.step(-1), next: () => this.step(1),
      open: () => this.selected < 0 ? this.step(1) : this.open(),
      in: () => this.setZoom(this.zoom + .5), out: () => this.setZoom(this.zoom - .5),
      reset: () => this.setZoom(1),
    };
    for (const [name, handler] of Object.entries(actions)) this.buttons[name].addEventListener('click', handler, options);

    try { this.context = this.canvas?.getContext('2d'); } catch { this.context = null; }
    if (!this.context) {
      this.stage.hidden = find('.map-zoom').hidden = find('.map-legend').hidden = true;
      find('.map-fallback').hidden = false;
      this.setTopic(topic);
      return;
    }
    this.labels = [...element.querySelectorAll('.map-hub')];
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
    if (topic === 'all') topic = '';
    if (topic === this.topic) return;
    this.topic = topic;
    this.filter.value = topic;
    if (this.filter.value !== topic) {
      // A retired topic in a shared URL should show zero results and keep a way back.
      this.filter.add(new Option(topic, topic, false, true));
    }
    this.list.href = topic ? `?view=sources&tag=${encodeURIComponent(topic)}` : '?view=sources';
    this.list.textContent = topic ? '주제 출처 보기 ↗' : '전체 출처 보기 ↗';
    this.matches = topic ? this.sources.filter(source => source.tags?.includes(topic)) : this.sources;
    this.selected = this.hovered = -1;
    this.zoom = 1;
    this.dx = this.dy = 0;
    this.measure();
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
    // A small plugin should still have an actual citation edge on a sampled map.
    const selected = new Set();
    for (const plugin of Object.keys(HUB_STYLES)) {
      if (selected.size >= cap) break;
      const representative = ranked.find(source => source.uses.some(use => use.plugin === plugin));
      if (representative) selected.add(representative);
    }
    for (const source of ranked) {
      if (selected.size >= cap) break;
      selected.add(source);
    }
    return ranked.filter(source => selected.has(source));
  }

  measure() {
    const previous = this.visibleList?.[this.selected];
    this.hovered = -1;
    this.stage.toggleAttribute('data-hit', false);
    if (this.context) {
      this.width = this.stage.clientWidth;
      this.height = this.stage.clientHeight;
      const ratio = Math.min(globalThis.devicePixelRatio || 1, 1.5);
      this.canvas.width = Math.round(this.width * ratio);
      this.canvas.height = Math.round(this.height * ratio);
      this.context.setTransform(ratio, 0, 0, ratio, 0, 0);
      this.hubs = this.labels.map(label => ({
        plugin: label.dataset.plugin, label, x: label.offsetLeft, y: label.offsetTop,
        radius: label.offsetWidth / 2, ...HUB_STYLES[label.dataset.plugin],
      }));
      const slots = orbitSlots(this.width, this.height, this.hubs);
      this.visibleList = this.selectSources(this.matches, Math.min(300, slots.length));
      this.nodes = this.visibleList.map((source, index) => ({
        ...slots[Math.floor(index * slots.length / this.visibleList.length)],
        plugins: pluginsFor(source), seed: this.hash(source.id),
      }));
    } else {
      this.visibleList = this.matches;
    }
    this.selected = this.visibleList.indexOf(previous);
    this.stage.setAttribute('aria-valuemax', this.visibleList.length);
    this.buttons.prev.disabled = this.buttons.next.disabled = this.buttons.open.disabled = !this.visibleList.length;
    this.updateReader();
    this.move(this.dx, this.dy);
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
    let shown = this.visibleList.length;
    if (this.context) {
      const limitX = this.width * (this.zoom - 1) / 2, limitY = this.height * (this.zoom - 1) / 2;
      this.dx = clamp(x, -limitX, limitX);
      this.dy = clamp(y, -limitY, limitY);
      this.buttons.reset.textContent = `${Math.round(this.zoom * 100)}%`;
      this.buttons.out.disabled = this.zoom === 1;
      this.buttons.in.disabled = this.zoom === 4;
      this.stage.toggleAttribute('data-zoomed', this.zoom > 1);
      this.points = this.nodes.map(node => this.project(node));
      shown = this.points.filter(p => p.x >= 0 && p.y >= 0 && p.x <= this.width && p.y <= this.height).length;
      this.preview(-1);
      this.schedule();
    }
    const scope = this.topic ? `주제 ${this.matches.length} · ` : '';
    const text = `표시 ${shown} / ${scope}전체 ${this.sources.length}`;
    if (text !== this.count.textContent) this.count.textContent = text;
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
    this.updateReader();
    const point = this.points?.[index];
    if (point && (point.x < 14 || point.x > this.width - 14 || point.y < 14 || point.y > this.height - 14)) {
      this.move(this.dx + this.width / 2 - point.x, this.dy + this.height / 2 - point.y);
    } else if (this.context) {
      this.schedule();
    }
  }

  preview(index) {
    if (this.hovered === index) return;
    this.hovered = index;
    this.stage.toggleAttribute('data-hit', index >= 0);
    this.updateReader();
    this.schedule();
  }

  updateReader() {
    const hovering = this.hovered >= 0;
    const source = this.visibleList[hovering ? this.hovered : this.selected];
    const empty = !this.visibleList.length;
    this.title.textContent = source ? `${source.title} ↗` : empty ? '이 주제의 출처가 없습니다' : '출처 탐색하기';
    this.connections.textContent = source ? pluginsFor(source).map(pluginLabel).join(' · ')
      : empty ? '다른 주제를 선택하세요' : this.context ? '점 선택 또는 방향키 탐색 · 확대 후 드래그' : '화살표로 이동';
    this.buttons.open.title = source?.title || '';
    if (hovering) return;
    const description = source ? `${source.title} · ${this.connections.textContent}` : this.title.textContent;
    this.stage.setAttribute('aria-valuenow', this.selected + 1);
    this.stage.setAttribute('aria-valuetext', description);
    this.announcement.textContent = source && document.activeElement !== this.stage ? description : '';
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
      if (event.type === 'pointerup' && !drag.moved) this.choose(this.hit(event));
      drag = null;
      this.stage.toggleAttribute('data-dragging', false);
    };
    for (const type of ['pointerup', 'pointercancel', 'lostpointercapture']) this.stage.addEventListener(type, release, options);
    this.stage.addEventListener('pointerleave', () => this.preview(-1), options);
  }

  // Static geometry. Only the decorative CSS pulse animates between interactions.
  schedule() {
    if (this.abort.signal.aborted) return;
    const paused = document.hidden || !this.visible;
    this.stage.toggleAttribute('data-paused', paused);
    if (paused) {
      if (this.frame != null) cancelAnimationFrame(this.frame);
      this.frame = null;
    } else if (this.frame == null) {
      this.frame = requestAnimationFrame(() => { this.frame = null; this.draw(); });
    }
  }

  draw() {
    const ctx = this.context, w = this.width, h = this.height;
    if (!w || !h) return;
    ctx.clearRect(0, 0, w, h);
    const active = this.hovered >= 0 ? this.hovered : this.selected;
    const hubs = this.hubs.map(hub => ({ ...hub, ...this.project(hub) }));
    ctx.strokeStyle = 'rgba(212,225,205,.085)';
    ctx.lineWidth = 1;
    for (const scale of [.57, .82, .96]) {
      ctx.beginPath();
      ctx.ellipse(w / 2 + this.dx, h / 2 + this.dy, w * this.zoom * .5 * scale, h * this.zoom * .5 * scale, -.12, 0, TAU);
      ctx.stroke();
    }
    const paint = index => {
      const node = this.nodes[index], point = this.points[index], highlight = index === active;
      for (const hub of hubs) {
        if (!node.plugins.includes(hub.plugin)) continue;
        ctx.beginPath();
        ctx.moveTo(hub.x, hub.y);
        ctx.quadraticCurveTo((hub.x + point.x) / 2, (hub.y + point.y) / 2 - (node.seed - .5) * 75, point.x, point.y);
        ctx.strokeStyle = highlight ? hub.color : hub.edge;
        ctx.lineWidth = highlight ? 2 : .7;
        ctx.stroke();
      }
      const shared = node.plugins.length > 1;
      ctx.fillStyle = shared ? '#f5f6ee' : HUB_STYLES[node.plugins[0]]?.color || '#d3fc70';
      ctx.beginPath();
      ctx.arc(point.x, point.y, highlight ? 6 : shared ? 4.2 : 2.8, 0, TAU);
      ctx.fill();
      if (highlight) {
        ctx.strokeStyle = '#f5f6ee';
        ctx.lineWidth = 1.3;
        ctx.beginPath(); ctx.arc(point.x, point.y, 11, 0, TAU); ctx.stroke();
      }
    };
    ctx.globalAlpha = active < 0 ? 1 : .4;
    this.nodes.forEach((node, index) => { if (index !== active) paint(index); });
    ctx.globalAlpha = 1;
    if (active >= 0) paint(active);
    hubs.forEach(({ x, y, label, radius, plugin, glow, color }, i) => {
      const connected = Boolean(this.nodes[active]?.plugins.includes(plugin));
      label.style.setProperty('--dx', `${x - this.hubs[i].x}px`);
      label.style.setProperty('--dy', `${y - this.hubs[i].y}px`);
      label.toggleAttribute('data-connected', connected);
      label.toggleAttribute('data-muted', active >= 0 && !connected);
      const extent = radius * 1.9;
      const gradient = ctx.createRadialGradient(x, y, 4, x, y, extent);
      gradient.addColorStop(0, glow); gradient.addColorStop(1, 'transparent');
      ctx.fillStyle = gradient;
      ctx.fillRect(x - extent, y - extent, extent * 2, extent * 2);
      ctx.beginPath(); ctx.arc(x, y, radius, 0, TAU);
      ctx.fillStyle = '#141911'; ctx.fill();
      ctx.strokeStyle = color; ctx.lineWidth = connected ? 3 : 1.2; ctx.stroke();
    });
  }

  destroy() {
    this.abort.abort();
    this.resize?.disconnect();
    this.viewport?.disconnect();
    if (this.frame != null) cancelAnimationFrame(this.frame);
    this.frame = null;
  }
}

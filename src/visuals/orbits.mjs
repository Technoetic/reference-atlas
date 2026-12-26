import { PLUGINS } from '../core/plugins.mjs';

// Deterministic source positions keep pointer and keyboard targets fixed as light travels.
// The canvas needs plain hex values; styles/tokens.css lists the same eight as --tone-1 to --tone-8.
const PALETTE = ['#d3fc70', '#c3b0f6', '#ffbf83', '#79d8e5', '#ff9eb2', '#f5df93', '#9fe3b4', '#a9c1ff'];
export const TONES = Object.fromEntries(Object.keys(PLUGINS).map((id, i) => [id, PALETTE[i % PALETTE.length]]));
const WHITE = '#f5f8ee';
const TAU = Math.PI * 2;

export function arrangeNodes(nodes, slots, hubs) {
  if (!nodes.length) return [];
  // Spread the sample around the full ellipse, then group citations near their
  // projects. Shared sources get first choice along the space between their hubs.
  const available = nodes.map((_, i) => slots[Math.floor((i + .5) * slots.length / nodes.length)]);
  const groups = hubs.map(hub => ({ hub, queue: [] }));
  for (const node of nodes) {
    const owners = groups.filter(({ hub }) => node.plugins.includes(hub.plugin));
    if (owners.length === 1) {
      owners[0].queue.push(node);
      continue;
    }
    let best = 0, score = Infinity;
    for (let i = 0; i < available.length; ++i) {
      const { x, y } = available[i];
      let cost = 0;
      for (const { hub } of owners) cost += (hub.x - x) ** 2 + (hub.y - y) ** 2;
      if (cost < score) { best = i; score = cost; }
    }
    Object.assign(node, available.splice(best, 1)[0]);
  }
  // Assign the perimeter first. This keeps the longest paths local, even
  // when the projects have very different numbers of references.
  const cx = hubs.reduce((sum, h) => sum + h.x, 0) / hubs.length;
  const cy = hubs.reduce((sum, h) => sum + h.y, 0) / hubs.length;
  const distance = p => (p.x - cx) ** 2 + (p.y - cy) ** 2;
  available.sort((a, b) => distance(b) - distance(a));
  for (const slot of available) {
    let nearest, score = Infinity;
    for (const { queue, hub } of groups) {
      if (!queue.length) continue;
      const cost = (hub.x - slot.x) ** 2 + (hub.y - slot.y) ** 2;
      if (cost < score) { nearest = queue; score = cost; }
    }
    Object.assign(nearest.pop(), slot);
  }
  return nodes;
}

function disc(ctx, x, y, radius, color, alpha) {
  ctx.globalAlpha = alpha;
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, TAU);
  ctx.fill();
}

function halo(ctx, x, y, radius, color, alpha, width = Infinity, height = Infinity) {
  let r = radius;
  if (Number.isFinite(width) && Number.isFinite(height)) {
    const edge = Math.min(x, y, width - x, height - y);
    r = Math.min(r, Math.max(0, edge - 2));
  }
  if (!(r > 1) || alpha <= 0) return;
  const gradient = ctx.createRadialGradient(x, y, 0, x, y, r);
  gradient.addColorStop(0, color);
  gradient.addColorStop(.36, color + '55');
  gradient.addColorStop(1, color + '00');
  ctx.globalAlpha = alpha;
  ctx.fillStyle = gradient;
  ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
}

function arc(ctx, x, y, radius, color, width, alpha, start = 0, length = TAU) {
  ctx.globalAlpha = alpha;
  ctx.strokeStyle = color;
  ctx.lineWidth = width;
  ctx.beginPath();
  ctx.arc(x, y, radius, start, start + length);
  ctx.stroke();
}

// A bent light path per real (reference, plugin) pair. Its head and fading
// tail use the same coefficients as the underlying quadratic Bézier.
// Clamping the control point inside the stage bounds (when endpoints are inside)
// guarantees by the Bézier convex-hull property that curves never clip at edges.
function link(point, hub, seed, index, width, height) {
  const dx = hub.x - point.x, dy = hub.y - point.y;
  const bend = (.42 + .32 * seed) * Math.min(1, 187 / Math.hypot(dx, dy));
  const rawCx = point.x + dx * .32 - dy * bend;
  const rawCy = point.y + dy * .32 + dx * bend;
  const pad = 14;
  const minX = Math.min(pad, point.x, hub.x), maxX = Math.max(width - pad, point.x, hub.x);
  const minY = Math.min(pad, point.y, hub.y), maxY = Math.max(height - pad, point.y, hub.y);
  const cx = Math.max(minX, Math.min(maxX, rawCx));
  const cy = Math.max(minY, Math.min(maxY, rawCy));
  const bx = 2 * (cx - point.x), by = 2 * (cy - point.y);
  // Most lights form a rotating wave. Outliers travel independently so
  // the four arms never move in mechanical lockstep.
  const free = seed * 53 % 1 < .32;
  const angle = Math.atan2(dy, dx) / TAU;
  return {
    point, hub, cx, cy, bx, by, ax: dx - bx, ay: dy - by, index,
    offset: free ? seed * 731.13 % 1 : 1 + angle + seed * .055 + hub.phase,
    period: free ? 4.5 + 2.7 * seed : 6.4,
    end: Math.max(.24, 1 - hub.radius / Math.hypot(dx - bx / 2, dy - by / 2) / 1.56),
  };
}

function trace(ctx, edge, width, alpha) {
  const { point, hub, cx, cy } = edge;
  ctx.globalAlpha = alpha;
  ctx.lineWidth = width;
  ctx.strokeStyle = hub.color;
  ctx.beginPath();
  ctx.moveTo(point.x, point.y);
  ctx.quadraticCurveTo(cx, cy, hub.x, hub.y);
  ctx.stroke();
}

function comet(ctx, edge, time, focused, width, height) {
  const phase = focused ? time / 1.85 % 1 : (time / edge.period + edge.offset) % 1 * 4.8;
  if (phase > 1) return;
  const { point, hub, ax, ay, bx, by, end } = edge;
  const t = end * phase;
  const x = point.x + t * (bx + t * ax), y = point.y + t * (by + t * ay);
  const length = Math.min(t, .38 * end);
  const intensity = Math.min(1, phase * 10, (1 - phase) * 8);
  // Subdivide only the lit part. A layered stroke gives the streak a taper.
  ctx.strokeStyle = hub.color;
  ctx.beginPath();
  ctx.moveTo(x, y);
  for (let k = 1; k <= 7; k++) {
    const u = t - length * k / 7;
    ctx.lineTo(point.x + u * (bx + u * ax), point.y + u * (by + u * ay));
    ctx.lineWidth = (focused ? 2.8 : 1.65) * (1 - k / 10);
    ctx.globalAlpha = intensity * .38 * (1 - k / 8);
    ctx.stroke();
  }
  halo(ctx, x, y, focused ? 23 : 14, hub.color, .73 * intensity, width, height);
  disc(ctx, x, y, focused ? 3.1 : 1.65, WHITE, intensity);
}

function nucleus(ctx, hub, time, connected, index, width, height) {
  const { x, y, radius: r, color } = hub;
  const phase = time * .63 + index * 2.4;
  const pulse = .5 + .5 * Math.sin(phase * 2);
  const track = r + 7;
  halo(ctx, x, y, r * 1.85, color, connected ? .7 : .23 + pulse * .07, width, height);
  disc(ctx, x, y, r, '#0d120f', 1);
  const lens = ctx.createRadialGradient(x, y, r * .36, x, y, r);
  lens.addColorStop(0, color + '04');
  lens.addColorStop(.82, color + '14');
  lens.addColorStop(1, color + (connected ? '80' : '35'));
  disc(ctx, x, y, r, lens, 1);
  arc(ctx, x, y, r, color, connected ? 2.4 : 1.2, 1);
  arc(ctx, x, y, track, color, .75, .36);
  arc(ctx, x, y, r + 12, color, .75, .5, -phase, 1.8);
  arc(ctx, x, y, r + 12, color, .75, .36, Math.PI - phase, .6);
  for (let i = 0; i < 8; i++) {
    arc(ctx, x, y, track, color, 1.8 - i * .17, 1 - i * .12, phase - (i + 1) * .16, .165);
  }
  const sx = x + Math.cos(phase) * track, sy = y + Math.sin(phase) * track;
  halo(ctx, sx, sy, 16, color, .9, width, height);
  disc(ctx, sx, sy, 2.6, WHITE, 1);
}

export class OrbitScene {
  constructor(nodes, points, hubs, width, height, clampHalos = true) {
    this.width = width;
    this.height = height;
    this.clampHalos = clampHalos;
    this.hubs = hubs.map((hub, i) => ({ ...hub, phase: i * .235 }));
    this.edges = [];
    this.stars = nodes.map(({ plugins, seed }, i) => {
      const owners = this.hubs.filter(hub => plugins.includes(hub.plugin));
      for (const hub of owners) this.edges.push(link(points[i], hub, seed, i, width, height));
      const shared = plugins.length > 1;
      return {
        ...points[i], color: shared ? WHITE : owners[0]?.color || WHITE,
        radius: (shared ? 2.5 : 1.3) + 1.6 * ((seed * 127.1) % 1),
        phase: seed * 371, speed: 1.1 + (seed * 237.2) % 1,
      };
    });
  }

  // Cache the light field and the hundreds of citation curves once per layout.
  backdrop(ctx) {
    const bw = this.clampHalos ? this.width : Infinity;
    const bh = this.clampHalos ? this.height : Infinity;
    // Keep all six ambient hub halos uniform when clamped on the unzoomed stage.
    const uniformAura = this.clampHalos && this.hubs.length
      ? Math.max(0, Math.min(...this.hubs.map(hub => Math.min(hub.x, hub.y, this.width - hub.x, this.height - hub.y))) - 2)
      : Infinity;
    for (const hub of this.hubs) halo(ctx, hub.x, hub.y, Math.min(hub.radius * 3.5, uniformAura), hub.color, .16, bw, bh);
    ctx.globalCompositeOperation = 'lighter';
    for (const edge of this.edges) {
      trace(ctx, edge, 2.8, .024);
      trace(ctx, edge, .75, .25);
    }
    for (const star of this.stars) halo(ctx, star.x, star.y, star.radius * 4.5, star.color, .26, bw, bh);
    ctx.globalCompositeOperation = 'source-over';
    ctx.globalAlpha = 1;
  }

  background(ctx, active) {
    const { width: w, height: h } = this;
    if (!this.layer && ctx.canvas?.ownerDocument) {
      this.layer = ctx.canvas.ownerDocument.createElement('canvas');
      this.layer.width = ctx.canvas.width;
      this.layer.height = ctx.canvas.height;
      const surface = this.layer.getContext('2d');
      if (!surface) { this.layer = null; return this.backdrop(ctx); }
      surface.scale(this.layer.width / w, this.layer.height / h);
      this.backdrop(surface);
    }
    if (!this.layer) return this.backdrop(ctx);
    ctx.globalAlpha = active < 0 ? 1 : .38;
    ctx.drawImage(this.layer, 0, 0, w, h);
  }

  draw(ctx, time, active) {
    const { width: w, height: h } = this;
    const bw = this.clampHalos ? w : Infinity;
    const bh = this.clampHalos ? h : Infinity;
    ctx.clearRect(0, 0, w, h);
    this.background(ctx, active);
    ctx.globalCompositeOperation = 'lighter';
    for (const edge of this.edges) {
      if (active >= 0 && active !== edge.index) continue;
      if (active >= 0) trace(ctx, edge, 1.8, .94);
      comet(ctx, edge, time, active >= 0, bw, bh);
    }
    for (let i = 0; i < this.stars.length; i++) {
      const { x, y, radius, color, speed, phase } = this.stars[i];
      const pulse = .5 + .5 * Math.sin(phase + time * speed);
      if (i === active) {
        halo(ctx, x, y, 21, color, .82, bw, bh);
        disc(ctx, x, y, 5, WHITE, 1);
        arc(ctx, x, y, 10 + pulse * 2, WHITE, 1.4, 1);
      } else {
        const opacity = active < 0 ? .62 + .36 * pulse : .35;
        disc(ctx, x, y, radius * (.85 + .15 * pulse), color, opacity);
      }
    }
    ctx.globalCompositeOperation = 'source-over';
    this.hubs.forEach((hub, i) => {
      if (hub.x < -2 * hub.radius || hub.y < -2 * hub.radius ||
          hub.x > w + 2 * hub.radius || hub.y > h + 2 * hub.radius) return;
      const connected = active >= 0 && this.edges.some(e => e.index === active && e.hub === hub);
      nucleus(ctx, hub, time, connected, i, bw, bh);
    });
    ctx.globalAlpha = 1;
  }
}

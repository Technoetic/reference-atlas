"""Card scenes #892 to #914: clockwork, gears, cams and levers, one mechanism per source."""
from math import atan2, cos, pi, sin

import numpy as np
from scipy.spatial import ConvexHull

from covers import TAU, X, Y, Z, edition, orbit, unit

FRONT = -Y  # the axis of a flat part whose face looks at the viewer


# --- Workshop: parts cut from flat stock, turned or bent -----------------------------------

def frame(axis, up=None):
    """Right, up and outward directions of a flat part whose face looks along axis."""
    w = unit(np.asarray(axis, float))
    v = np.asarray((Y if abs(w[2]) > .9 else Z) if up is None else up, float)
    v = unit(v - w * v.dot(w))
    return np.cross(v, w), v, w


def polar(r, a):
    return np.stack([r * np.cos(a), r * np.sin(a)], -1)


def ccw(a):
    b = np.roll(a, -1, 0)
    return (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() > 0


def walls(s, place, plane, w, outline, h, mat, bevel):
    """Side of a flat part with softened lips; returns the outline left for its two faces.

    Gentle turns are shaded round, sharp corners stay crisp."""
    n = len(outline)
    side = np.roll(outline, -1, 0) - outline
    out = unit(np.stack([side[:, 1], -side[:, 0]], 1))
    before, after = np.roll(out, 1, 0), np.roll(out, -1, 0)
    mitre = out + before
    mitre /= (mitre * out).sum(1, keepdims=True).clip(.5)
    face = outline - bevel * mitre
    ends = [np.where((out * other).sum(1, keepdims=True) > .85, unit(out + other), out) for other in (before, after)]
    pick = np.stack([np.arange(n), (np.arange(n) + 1) % n], 1).ravel()
    lean = np.stack(ends, 1).reshape(-1, 2) @ plane
    lid = np.broadcast_to(w, lean.shape)
    s.surface(np.stack([place(face[pick], h / 2), place(outline[pick], h / 2 - bevel),
                        place(outline[pick], bevel - h / 2), place(face[pick], -h / 2)]),
              np.stack([lid, lean, lean, -lid]), mat)
    return face


def cut(s, p, outline, h, mat, axis=FRONT, up=None, bore=0, core=(0, 0), bevel=.025):
    """Flat part with a closed outline of (right, up) pairs around core; bore is a radius or an outline.

    A number as outline is a round rim that follows the points of the bore outline."""
    u, v, w = frame(axis, up)
    plane, core = np.stack([u, v]), np.asarray(core, float)

    def place(ab, z):
        return p + ab @ plane + z * w

    a = np.asarray(outline, float)
    if a.ndim == 0:
        a = core + a * unit(np.asarray(bore, float) - core)
    a = a if ccw(a) else a[::-1]
    inner = np.asarray(bore, float) if np.ndim(bore) else core + bore * unit(a - core)
    face = walls(s, place, plane, w, a, h, mat, min(bevel, h * .3))
    ring = np.r_[np.arange(len(a)), 0]
    for z in (h / 2, -h / 2):
        s.surface(np.stack([place(inner[ring], z), place(face[ring], z)]),
                  np.broadcast_to(w * np.sign(z), (2, len(ring), 3)), mat)
    if np.ndim(bore) or bore > 0:
        side = np.roll(inner, -1, 0) - inner
        lean = unit(np.stack([-side[:, 1], side[:, 0]], 1)).repeat(2, 0) @ plane
        pick = np.stack([ring[:-1], ring[1:]], 1).ravel()
        s.surface(np.stack([place(inner[pick], h / 2), place(inner[pick], -h / 2)]), np.stack([lean, lean]), mat)


def strip(s, p, left, right, h, mat, axis=FRONT, up=None, bevel=.025):
    """Flat part between two curves of equal length, for hooks, jaws and arcs."""
    u, v, w = frame(axis, up)
    plane = np.stack([u, v])

    def place(ab, z):
        return p + ab @ plane + z * w

    left, right = np.asarray(left, float), np.asarray(right, float)
    if not ccw(np.concatenate([right, left[::-1]])):
        left, right = right, left
    face = walls(s, place, plane, w, np.concatenate([right, left[::-1]]), h, mat, min(bevel, h * .3))
    n = len(right)
    for z in (h / 2, -h / 2):
        s.surface(np.stack([place(face[:n], z), place(face[n:][::-1], z)]),
                  np.broadcast_to(w * np.sign(z), (2, n, 3)), mat)


def teeth(r, n, phase=0., depth=None):
    """Outline of a toothed wheel with pitch radius r; a negative depth points the teeth inwards."""
    d = depth or 4.4 * r / n
    a = phase + TAU / n * (np.arange(n)[:, None] + np.array([-.29, -.21, -.11, .11, .21, .29]))
    return polar(r + d * np.array([-.52, 0, .46, .46, 0, -.52]), a).reshape(-1, 2)


def saw(r, n, depth, phase=0.):
    """Outline of a ratchet wheel: every tooth is a steep face and a long ramp."""
    a = phase + TAU / n * (np.arange(n)[:, None] + np.array([0, .02, .34, .67, .985]))
    return polar(r - depth * np.array([1, 0, .3, .64, 1]), a).reshape(-1, 2)


def mesh(theta, n, phase, m):
    """Phase of an m-tooth wheel that sits at angle theta from an n-tooth wheel."""
    return theta + pi - n / m * (phase - theta) + pi / m


def egg(r, nose, reach, angle, n=26):
    """Outline of a cam or lever: a round heel at the origin and a smaller nose at reach towards angle."""
    b = np.arccos((r - nose) / reach)
    return np.concatenate([polar(nose, angle + np.linspace(-b, b, n)) + polar(reach, np.array(angle)),
                           polar(r, angle + np.linspace(b, TAU - b, n))])


def wheel(s, p, r, n, h, mat, axis=FRONT, phase=0., bore=.1, spokes=0, rim=.74, hub=.27, depth=None):
    """Toothed wheel, solid or with spokes."""
    if not spokes:
        return cut(s, p, teeth(r, n, phase, depth), h, mat, axis, bore=bore)
    cut(s, p, teeth(r, n, phase, depth), h, mat, axis, bore=r * rim)
    s.disc(p, r * hub, h * 1.25, mat, axis, hole=bore)
    for a in phase + TAU / spokes * np.arange(spokes):
        e, f = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)])
        cut(s, p, [r * hub * .9 * e + .085 * r * f, r * hub * .9 * e - .085 * r * f,
                   r * rim * 1.03 * e - .06 * r * f, r * rim * 1.03 * e + .06 * r * f],
            h * .7, mat, axis, core=r * (hub + rim) / 2 * e)


def arm(s, p, q, ra, rb, h, mat, axis=FRONT):
    """Flat lever with round ends about p and q."""
    u, v, _ = frame(axis)
    d = np.array([(q - p).dot(u), (q - p).dot(v)])
    big, small, start, d = (ra, rb, p, d) if ra >= rb else (rb, ra, q, -d)
    cut(s, start, egg(big, small, np.hypot(*d), atan2(d[1], d[0])), h, mat, axis, core=d / 2)


def horn(s, p, path, wide, h, mat, axis=FRONT, n=44):
    """Curved flat claw along path(t) of (right, up) pairs; wide(t) is its half width."""
    t = np.linspace(0, 1, n)
    c = np.array([path(x) for x in t])
    d = unit(np.gradient(c, axis=0))
    side = np.stack([-d[:, 1], d[:, 0]], 1) * np.array([wide(x) for x in t])[:, None]
    strip(s, p, c + side, c - side, h, mat, axis)


def turned(s, p, profile, mat, axis=Z, segments=56):
    """Lathe part from (radius, height) pairs listed upwards; shallow corners are rounded, steep ones stay crisp."""
    u, v, w = frame(axis)
    r, z = np.asarray(profile, float).T
    n = unit(np.stack([np.diff(z), -np.diff(r)], 1))
    soft = np.r_[False, (n[1:] * n[:-1]).sum(1) > .8, False]
    mean = unit(np.r_[n[:1], n[1:] + n[:-1], n[-1:]])
    a = np.linspace(0, TAU, segments + 1)[:, None]
    ray = u * np.cos(a) + v * np.sin(a)
    for i in range(len(n)):
        ends = [mean[j] if soft[j] else n[i] for j in (i, i + 1)]
        s.surface(np.stack([p + r[j] * ray + z[j] * w for j in (i, i + 1)]),
                  np.stack([e[0] * ray + e[1] * w for e in ends]), mat)


def bend(a, b, c, d):
    """Bezier path for s.curve."""
    return lambda t: (1-t)**3*a + 3*t*(1-t)**2*b + 3*t*t*(1-t)*c + t**3*d


def ribbon(s, path, across, mat):
    """Thin band along path; across is half its width, as one vector or one per point."""
    path = np.asarray(path, float)
    across = np.broadcast_to(across, path.shape)
    n = unit(np.cross(np.gradient(path, axis=0), across))
    n = np.where(n[:, 1:2] > 0, -n, n)
    s.surface(np.stack([path - across, path + across]), np.stack([n, n]), mat)


def rough(s, p, size, mat, seed, points=30):
    """Uncut lump with flat facets."""
    q = unit(np.random.default_rng(seed).normal(size=(points, 3))) * size
    for tri in ConvexHull(q).simplices:
        a, b, c = q[tri]
        n = unit(np.cross(b - a, c - a))
        s.surface(p + np.array([[a, b], [c, c]]), np.broadcast_to(n * np.sign(n.dot(a + b + c)), (2, 2, 3)), mat)

# --- Scenes --------------------------------------------------------------------------------


@edition(892, "url:https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-deletefilew", "PAGE SHREDDER",
         "A cream page with a folded corner is cranked down between two rows of toothed silver cutters "
         "and hangs below them as loose curling strips: one existing file, gone for good.",
         27, 18, "coral")
def page_shredder(s):
    lean = unit(np.array([0, .3, 1.]))
    front = np.cross(lean, X)
    foot = .16*Z
    cut(s, foot, [(-.98, 0), (.98, 0), (.98, 1.42), (.56, 1.84), (-.98, 1.84)], .05, 'cream', -front, lean, core=(0, .8))
    cut(s, foot + 1.42*lean + .56*X - .035*front, [(0, 0), (.42, 0), (0, .42)], .05, 'bone', -front, lean, core=(.1, .1))
    for i, w in enumerate((.8, 1.4, .95, 1.4)):
        s.box(foot + (1.5 - i*.27)*lean + (w/2 - .74)*X - .04*front, (w, .04, .085), 'ink')
    for i in range(9):
        for y, o in ((-.29, 0), (.29, .125)):
            wheel(s, (-1.06 + .25*i + o)*X + y*Y, .32, 12, .11, 'silver', X, phase=i*.21 + y)
    for y in (-.29, .29):
        s.bar(-1.4*X + y*Y, 1.7*X + y*Y, .1, 'carbon')
    for x in (-1.3, 1.36):
        s.box(x*X - .52*Z, (.14, 1.0, 1.8), 'ink')
        s.box(x*X - 1.5*Z, (.3, 1.5, .14), 'ink')
    wheel(s, 1.62*X - .29*Y, .29, 12, .18, 'gold', X)
    wheel(s, 1.62*X + .29*Y, .29, 12, .18, 'gold', X, phase=mesh(0, 12, 0, 12))
    hub = 1.82*X - .29*Y
    hand = hub - .62*Z - .3*Y
    arm(s, hub, hand, .14, .11, .1, 'silver', X)
    s.bar(hand, hand + .5*X, .1, 'coral')
    t = np.linspace(0, 1, 50)[:, None]
    for i in range(9):
        x, k = (i - 4)*.22, 1.12 + .2*sin(i*2.1)
        path = (x + .04*np.sin(i + 5*t))*X - (.15 + k*t)*Z + (.3*t*t*np.sin(4.2*t + i*1.7) - .12*t)*Y
        ribbon(s, path, .092*X, 'cream')


@edition(893, "url:https://docs.openclaw.ai/releases/2026.8.1/skills", "GEARED CLAW",
         "Two brass jaws, coupled by a pair of meshing gears, lift a freshly cut jade cog from a workshop bench "
         "where two plain cream blanks still wait for their teeth.",
         -20, 15, "jade")
def geared_claw(s):
    s.box(-1.72*Z, (3.7, 1.5, .18), 'ink')
    s.curve(bend(-1.55*X + .3*Y - 1.65*Z, -1.9*X + .3*Y + 1.2*Z, -1.3*X + .1*Y + 2.3*Z, .05*X + 1.75*Z), .13, 'silver')
    s.box(1.42*Z + .16*Y, (1.35, .3, .5), 'ink')
    s.disc(1.72*Z, .24, .14, 'silver')
    for k in (-1, 1):
        c = np.array([k*.47, 1.0])
        wheel(s, c[0]*X + c[1]*Z, .47, 14, .24, 'brass', phase=0 if k < 0 else mesh(0, 14, 0, 14), bore=.12)
        s.bar(c[0]*X + c[1]*Z + .2*Y, c[0]*X + c[1]*Z - .2*Y, .12, 'silver')
        horn(s, -.02*Y, bend(c, np.array([k*1.35, .75]), np.array([k*1.15, -.65]), np.array([k*.26, -1.06])),
             lambda t: .19 - .15*t*t, .2, 'brass')
    wheel(s, -.4*Z, .52, 10, .3, 'jade', depth=.17, bore=.17)
    s.ring(-.4*Z - .15*Y, .27, .03, 'gold', Y)
    for x in (-.55, .6):
        s.disc(x*X - 1.5*Z - .15*Y, .42, .24, 'cream', hole=.12)


@edition(894, "url:https://www.w3.org/TR/prov-constraints", "FORWARD PAWL",
         "A coral pawl drops behind one steep tooth of a big gold ratchet wheel, so the event beads "
         "growing around its face can only follow each other forwards, never back into a cycle.",
         18, 17, "gold")
def forward_pawl(s):
    s.box(-1.62*Z + .12*X + .1*Y, (3.5, 1.1, .2), 'ink')
    s.box(-.8*Z + .42*Y, (.42, .16, 1.6), 'ink')
    s.bar(.5*Y, -.28*Y, .13, 'silver')
    cut(s, 0*X, saw(1.32, 15, .24, .43), .28, 'gold')
    for r in (.42, 1.02):
        s.ring(-.14*Y, r, .025, 'bronze', Y)
    s.disc(-.2*Y, .24, .16, 'silver', Y)
    for i in range(8):
        a = 3.6 - i*.62
        s.ball(.72*(cos(a)*X + sin(a)*Z) - .2*Y, .06 + .018*i, 'mint' if i == 7 else 'lapis')
    pivot = 1.47*X + 1.36*Z
    s.box(1.47*X + .16*Z + .22*Y, (.26, .16, 3.4), 'silver')
    arm(s, pivot, .42*X + 1.13*Z, .21, .05, .22, 'coral')
    s.bar(pivot + .2*Y, pivot - .2*Y, .09, 'silver')
    s.bar(1.47*X + 1.74*Z + .2*Y, 1.47*X + 1.74*Z - .1*Y, .07, 'silver')
    s.curve(bend(1.47*X + 1.74*Z, 1.2*X + 2.0*Z, .85*X + 1.75*Z, .82*X + 1.32*Z), .04, 'silver')


@edition(895, "github:obsidianmd/obsidian-help", "JAMMED ZIPPER",
         "A gold slider stops halfway along a zipper, because the jade side and the violet side each bring a coral tooth for the same "
         "place: two devices changed one note, and both versions are kept.",
         -18, 44, "violet")
def jammed_zipper(s):
    def edge(x):
        """Distance of a tape from the middle line: closed on the left, parting on the right."""
        return .05 + .95*np.clip(x/2, 0, None)**1.4

    def slope(x):
        return np.degrees(np.arctan(.665*np.clip(x/2, 0, None)**.4))
    x = np.linspace(-2.1, 2.1, 60)
    for side, mat in ((1, 'jade'), (-1, 'violet')):
        strip(s, 0*Z, np.stack([x, side*edge(x)], 1), np.stack([x, side*(edge(x) + .95)], 1), .14, mat, Z, Y)
        for q in np.arange(-2.0, 2.1, .2):
            s.box(q*X + side*(edge(q) + .82)*Y + .07*Z, (.11, .035, .02), 'cream', (0, 0, side*slope(q)), .008)
        for i in range(11):
            q = -1.9 + .38*i + (.19 if side < 0 and i < 7 else 0)
            if i == 7:  # the two teeth that meet head on
                s.box(q*X + side*.275*Y + .06*Z, (.22, .53, .42), 'coral')
            else:
                s.box(q*X + side*(edge(q) + .11)*Y + .06*Z, (.22, .53, .3), 'silver', (0, 0, side*slope(q)))
    half = np.array([(-.66, .36), (-.1, .42), (.3, .62), (.46, .6), (.5, .44)])
    cut(s, -.02*X + .28*Z, np.concatenate([half, half[::-1]*[1, -1]]), .2, 'brass', Z, Y, bevel=.06)
    s.curve(lambda t: (-.06 - .42*cos(pi*t))*X + (.36 + .3*sin(pi*t))*Z, .07, 'gold')
    pull = unit(-.3*X - Y)
    tab = [(-.11, 0), (.11, 0), (.22, 1.0), (.18, 1.2), (0, 1.28), (-.18, 1.2), (-.22, 1.0)]
    cut(s, -.06*X + .55*Z, tab, .08, 'gold', Z, pull, core=(0, .6), bevel=.03)
    s.disc(-.06*X + .55*Z + .98*pull, .1, .11, 'ink')


@edition(896, "url:https://www.cognex.com/en/tools-and-resources/whitepapers/powergrid-white-paper", "SPARE TIMING RACK",
         "A blue plate of pale raised cells has lost one corner, so two brass toothed racks lie along its edges "
         "and small gold gears roll over them to win back the spacing of the grid.",
         -31, 46, "ice")
def spare_timing_rack(s):
    q, n = .22, 10
    half = q*n/2
    tear = [(-half, -half + 1.0), (-half + .3, -half + .86), (-half + .36, -half + .56), (-half + .72, -half + .46),
            (-half + .8, -half + .1), (-half + .98, -half)]
    cut(s, -.08*Z, [(half, -half), (half, half), (-half, half)] + tear, .2, 'lapis', Z)
    drop = -.5*X - .36*Y - .08*Z
    cut(s, drop, tear + [(-half, -half)], .2, 'coral', Z, core=(-half + .3, -half + .3))
    rng = np.random.default_rng(21)
    for i in range(n):
        for j in range(n):
            x, y = (i + .5)*q - half, (j + .5)*q - half
            lost = i + j < 4
            if (lost or i + j > 5) and rng.random() < .56:
                s.box(x*X + y*Y + .07*Z + (drop + .08*Z if lost else 0), (q*.93, q*.93, .13), 'bone', edge=.03)
    for out, along, shift, turn in ((Y, X, -.42, 1), (X, Y, .5, -1)):
        base, rim = half + .15, []
        for i in range(n):
            c = (i + .5)*q - half
            rim += [(c - .3*q, base), (c - .14*q, base + .17), (c + .14*q, base + .17), (c + .3*q, base)]
        strip(s, .02*Z, [(turn*a, half + .01) for a, _ in rim], [(turn*a, b) for a, b in rim], .24, 'brass', Z, out)
        r = q*12/TAU
        wheel(s, (base + .1 + r)*out + (shift + q/2)*along + .02*Z, r, 12, .26, 'gold', Z, bore=.13, phase=0)


@edition(897, "url:https://www.mvtec.com/fileadmin/Redaktion/mvtec.com/products/halcon/documentation/solution_guide/solution_guide_ii_c_2d_data_codes.pdf", "CELL PANTOGRAPH",
         "A brass pantograph spans a jade drafting board: one pin follows a small scratched plate of square cells "
         "while the glowing pen tip at the far joint lays the same pattern down large and clean.",
         -20, 22, "jade")
def cell_pantograph(s):
    lean = np.radians(52)
    v, w = cos(lean)*Y + sin(lean)*Z, -sin(lean)*Y + cos(lean)*Z

    def at(q, z=0.):
        return q[0]*X + q[1]*v + z*w

    def slab(q, wide, high, z, h, mat, turn=0., bevel=.02):
        corners = np.array([(-wide, -high), (wide, -high), (wide, high), (-wide, high)])/2
        c, d = cos(turn), sin(turn)
        cut(s, at(q, z), corners @ np.array([[c, d], [-d, c]]), h, mat, w, v, bevel=bevel)

    slab((0, -.14), 4.3, 2.44, -.12, .18, 'jade', bevel=.05)
    slab((0, -1.4), 4.3, .12, .02, .46, 'brass', bevel=.04)
    for x in (-1.7, 1.7):
        s.bar(at((x, .8), -.24), x*X + 1.45*Y - 1.2*Z, .07, 'bronze')
    s.bar(-1.7*X + 1.42*Y - 1.17*Z, 1.7*X + 1.42*Y - 1.17*Z, .06, 'bronze')
    # every point of the copy is the matching point of the original, scaled by 1/k about the clamp
    k, n, cell = .45, 7, .266
    clamp, copy = np.array([-1.87, -.88]), np.array([1.04, -.27])
    small = clamp + k*(copy - clamp)
    slab(copy, n*cell + .16, n*cell + .16, .02, .1, 'cream')
    slab(small, k*(n*cell + .16), k*(n*cell + .16), .02, .1, 'cream')
    rng = np.random.default_rng(636)
    dark = rng.random((n, n)) < .52
    row, col = 1, 4
    dark[row, col] = True
    for j in range(n):
        for i in range(n):
            if dark[j, i]:
                q = np.array([(i - (n - 1)/2)*cell, ((n - 1)/2 - j)*cell])
                slab(small + k*q + rng.normal(size=2)*.007, k*cell*.96, k*cell*.96, .09, .05, 'ink', rng.normal()*.09, .008)
                if j > row or j == row and i <= col:
                    slab(copy + q, cell*.95, cell*.95, .1, .09, 'ink')
    a, b = small + k*np.array([-.9, -.02]), small + k*np.array([.88, -.72])
    s.bar(at(a, .13), at(b, .13), .03, 'coral')
    pen = copy + np.array([(col - (n - 1)/2)*cell, ((n - 1)/2 - row)*cell])
    pin = clamp + k*(pen - clamp)
    half, reach = (pen - clamp)/2, 2.36
    knee = clamp + half + np.array([-half[1], half[0]])/np.hypot(*half)*np.sqrt(reach**2 - half @ half)
    near, far = clamp + k*(knee - clamp), knee + k*(pen - knee)
    for p, q, z in ((clamp, knee, .42), (pin, far, .42), (knee, pen, .53), (near, pin, .53)):
        arm(s, at(p, z), at(q, z), .1, .1, .09, 'brass', w)
        for t in np.linspace(.12, .88, 8 if z < .5 else 9):
            s.disc(at(p + t*(q - p), z + .045), .03, .02, 'carbon', w)
    for q in (clamp, knee, near, far, pin, pen):
        s.disc(at(q, .5), .1, .34, 'silver', w)
    s.disc(at(clamp, .16), .26, .34, 'violet', w)
    s.bar(at(pin, .1), at(pin, .4), .04, 'silver')
    s.bar(at(pen, .22), at(pen, .98), .085, 'violet')
    s.ball(at(pen, .17), .085, 'mint')


@edition(898, "url:https://www.rea-jet.co.uk/iso-iec-15415-15416-updates-for-greater-precision-and-stability", "FINE GRADE SCREW",
         "A jade micrometer closes its silver screw on a cream block of dark bars, and the many fine marks around "
         "its gold thimble replace the few coarse steps along the sleeve.",
         18, 22, "gold")
def fine_grade_screw(s):
    a = np.linspace(pi - .12, TAU + .12, 60)
    strip(s, -.12*Z, polar(.86, a), polar(np.interp(a, [pi, 1.5*pi, TAU], [1.2, 1.32, 1.2]), a), .34, 'jade')
    s.bar(-1.12*X, -.48*X, .13, 'silver')
    s.bar(.48*X, 1.3*X, .13, 'silver')
    s.box(.1*Z, (.94, .5, 1.1), 'cream')
    for x, w in ((-.36, .07), (-.24, .05), (-.1, .12), (.07, .05), (.17, .05), (.32, .11)):
        s.box(x*X + .1*Z - .25*Y, (w, .05, .9), 'ink', edge=.01)
    s.disc(1.5*X, .24, .9, 'silver', X)
    for i in range(5):
        s.ring((1.18 + .13*i)*X, .245, .014, 'ink', X)
    s.disc(2.25*X, .36, .8, 'gold', X)
    for i, d in enumerate(orbit(30, 1, X)):
        s.bar((1.86)*X + .36*d, (2.12 if i % 5 == 0 else 2.0)*X + .36*d, .014, 'ink')
    wheel(s, 2.78*X, .24, 18, .3, 'gold', X, bore=0)
    s.box(-1.75*Z, (1.7, 1.1, .16), 'ink')
    s.box(-1.55*Z, (.4, .5, .4), 'ink')


@edition(899, "url:https://www.iso.org/standard/78819.html", "TWIN TEST LEVERS",
         "Two brass levers meet at one upright cream card: the left one rolls dark bars onto it with a coral drum, "
         "the right one holds a lens over them, and one dial below judges both.",
         14, 19, "coral")
def twin_test_levers(s):
    s.box(-1.2*Z + .1*Y, (4.2, 1.7, .18), 'ink')
    s.box(.5*Z + .3*Y, (2.2, .1, 1.3), 'cream')
    for x in (-.85, .85):
        s.bar(x*X + .32*Y - 1.15*Z, x*X + .32*Y, .07, 'silver')
    for x, w in ((-.4, .08), (-.22, .14), (0, .06), (.14, .09), (.34, .17), (.56, .06), (.72, .1), (.92, .06)):
        s.box(x*X + .5*Z + .24*Y, (w, .04, 1.02), 'ink', edge=.01)
    lp, lh = -1.85*X - .3*Y - .95*Z, -.8*X - .04*Y + 1.38*Z
    s.bar(-.8*X - .04*Y - .14*Z, -.8*X - .04*Y + 1.12*Z, .25, 'coral')
    arm(s, lp, lh, .22, .13, .14, 'brass')
    s.bar(lh - .1*Z, lh - .4*Z, .07, 'silver')
    rp, rh = 1.85*X - .3*Y - .95*Z, 1.0*X - .3*Y + .5*Z
    arm(s, rp, rh, .22, .13, .14, 'brass')
    eye = .5*X - .35*Y + .52*Z
    s.ring(eye, .47, .075, 'gold', Y)
    s.disc(eye + .02*Y, .45, .03, 'ice', Y)
    for x, w, h in ((-.24, .16, .58), (.0, .09, .72), (.22, .2, .6)):
        s.box(eye + x*X - .02*Y, (w, .04, h), 'ink', edge=.01)
    for p in (lp, rp):
        s.bar(p + .3*Y, p - .15*Y, .12, 'silver')
        s.box(p + .3*Y - .1*Z, (.4, .2, .5), 'ink')
    dial = -.62*Z - .45*Y
    s.disc(dial, .52, .14, 'gold', Y)
    s.disc(dial - .06*Y, .45, .06, 'bone', Y)
    for a in np.linspace(-.6, pi + .6, 9):
        d = cos(a)*X + sin(a)*Z
        s.bar(dial - .1*Y + .3*d, dial - .1*Y + .39*d, .022, 'ink')
    s.bar(dial - .12*Y, dial - .12*Y + .35*unit(.35*X + Z), .035, 'coral')
    s.disc(dial - .12*Y, .07, .06, 'ink', Y)


@edition(900, "url:https://www.di.ens.fr/umut.simsekli/resources/icassp2015_simsekli_birdal.pdf", "ONE BENT TOOTH",
         "A cream drum turns its pattern of dark pins against a silver comb; one coral tooth is "
         "bent out of place, yet the other teeth still pick out the whole tune.",
         24, 33, "violet")
def one_bent_tooth(s):
    c, rng = .5*Y + .3*Z, np.random.default_rng(4)
    s.box(-.52*Z - .1*Y, (3.6, 2.7, .18), 'ink')
    s.disc(c, .66, 2.6, 'cream', X)
    s.bar(c - 1.7*X, c + 1.75*X, .11, 'silver')
    for x in (-1.45, 1.45):
        s.box(x*X + .5*Y - .06*Z, (.14, .5, .9), 'violet')
    for i in range(13):
        x = (i - 6)*.19
        for k in range(12):
            if rng.random() < .4:
                a = -.35 + k*.27
                d = -cos(a)*Y + sin(a)*Z
                s.bar(c + x*X + .64*d, c + x*X + .78*d, .05, 'carbon')
        root = -1.12 + .3*i/12
        if i == 8:
            horn(s, x*X, bend(np.array([root, .3]), np.array([root + .3, .3]), np.array([-.62, .5]), np.array([-.55, .86])),
                 lambda t: .035, .14, 'coral', X)
        else:
            s.box(x*X + (root - .24)/2*Y + .3*Z, (.13, -.24 - root, .06), 'silver', edge=.02)
    cut(s, .3*Z, [(-1.25, -1.42), (1.25, -1.42), (1.25, -.78), (-1.25, -1.08)], .1, 'silver', Z, core=(0, -1.2))
    s.box(-1.25*Y - .1*Z, (2.5, .3, .72), 'violet')
    wheel(s, c + 1.66*X, .74, 24, .16, 'violet', X, spokes=5)
    s.bar(c + 1.7*X - .42*Y + .28*Z, c + 2.25*X - .42*Y + .28*Z, .1, 'cream')


@edition(901, "arxiv:2610.34788", "SMEAR LEVER",
         "A geared lever swings a cream tile of dark cells and leaves a trail of fading frames behind it; reading the "
         "swing on the brass scale brings the smeared picture back to one sharp tile.",
         12, 14, "ice")
def smear_lever(s):
    pivot, reach, size = -1.35*Z, 1.75, 1.2
    s.box(-1.93*Z + .1*Y, (3.0, 1.2, .18), 'ink')
    s.box(-1.6*Z + .3*Y, (.5, .3, .6), 'ink')

    def spot(deg, a, b, y=0.):
        t = np.radians(deg)
        e, f = cos(t)*X + sin(t)*Z, sin(t)*X - cos(t)*Z
        return pivot + (reach + b)*e + a*f + y*Y

    for k, mat in enumerate(('ice', 'ice', 'lapis', 'lapis', 'ink')):
        deg, h, y = 58 + 15*(k + 1), size/2, .1*(k + 1)
        ring = [spot(deg, a*h, b*h, y) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
        s.chain(ring, .034 - .003*k, mat)
        for p in ring[:4]:
            s.ball(p, .034 - .003*k, mat)
    deg = 58
    t = np.radians(deg)
    face = unit(cos(t)*X + sin(t)*Z)
    cut(s, spot(deg, 0, 0), size/2*np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]), .12, 'cream', up=face)
    rng = np.random.default_rng(8)
    for i in range(6):
        for j in range(6):
            if rng.random() < .5:
                cut(s, spot(deg, (i - 2.5)*.17, (j - 2.5)*.17, -.07), .083*np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]),
                    .05, 'ink', up=face, bevel=.01)
    arm(s, pivot - .02*Y, spot(deg, 0, -size/2 + .05), .16, .11, .14, 'brass')
    wheel(s, pivot + .02*Y, .42, 18, .14, 'gold')
    s.bar(pivot + .4*Y, pivot - .2*Y, .1, 'silver')
    a = np.linspace(np.radians(50), np.radians(140), 40)
    strip(s, pivot + .2*Y, polar(.72, a), polar(.84, a), .06, 'brass')
    for v in (a[2], a[-3]):
        s.bar(pivot + .24*Y, pivot + .24*Y + .78*(cos(v)*X + sin(v)*Z), .03, 'brass')
    for v in np.radians(np.arange(50, 141, 7.5)):
        d = cos(v)*X + sin(v)*Z
        s.bar(pivot + .16*Y + .84*d, pivot + .16*Y + .95*d, .016, 'brass')


@edition(902, "doi:10.1109/oncon68412.2025.11384492", "PISTON MARK FINDER",
         "A silver piston lies in a dark cradle with its bronze rod to one side, and four glowing brackets close in "
         "on a small square of dots peened into its curved, glaring metal.",
         20, 24, "lapis")
def piston_mark_finder(s):
    r = 1.0
    profile = [(0, -.95), (r - .12, -.95), (r, -.88)]
    for z in (.36, .56, .76):
        profile += [(r, z), (r - .08, z), (r - .08, z + .09), (r, z + .09)]
    turned(s, 0*X, profile + [(r, 1.02), (r - .08, 1.1), (.62, 1.1), (.52, 1.0), (0, 1.0)], 'silver', X)

    def on(x, a, lift=0.):
        return x*X + (r + lift)*(-cos(a)*Y + sin(a)*Z)

    mid, low, rng = -.36, .3, np.random.default_rng(6)
    for i in range(8):
        for j in range(8):
            if i == 0 or j == 0 or rng.random() < .55:
                s.ball(on(mid + (i - 3.5)*.105, low + (j - 3.5)*.105), .041, 'ink')
    for sx in (-1, 1):
        for sa in (-1, 1):
            x, a = mid + sx*.52, low + sa*.52
            s.bar(on(x, a, .05), on(x - sx*.26, a, .05), .036, 'mint')
            s.tube([on(x, a - sa*k, .05) for k in np.linspace(0, .26, 12)], .036, 'mint')
            s.ball(on(x, a, .05), .036, 'mint')
    end = -2.45*X
    horn(s, 0*X, lambda t: np.array([-.9 - 1.2*t, 0]), lambda t: .3 - .1*t, .2, 'bronze')
    horn(s, 0*X, lambda t: np.array([-.9 - 1.2*t, 0]), lambda t: .13 - .05*t, .26, 'rust')
    s.disc(end, .56, .4, 'bronze', Y, hole=.36)
    s.disc(end, .37, .46, 'gold', Y, hole=.27)
    for z in (-.55, .55):
        s.bar(end + z*Z - .22*X, end + z*Z + .22*X, .1, 'silver')
    for x in (-.55, .6):
        s.box(x*X - 1.12*Z, (.34, 1.9, .3), 'ink')
        for k, a, b in ((-1, -.21, 0), (1, 0, .21)):
            cut(s, x*X + .74*k*Y - .98*Z, [(-.21, 0), (.21, 0), (b, .42), (a, .42)], .34, 'ink', X, core=(0, .18))
    s.box(-.2*X - 1.32*Z, (3.0, 2.1, .16), 'ink')


@edition(903, "github:shinyorg/controls", "ZOOM FAN",
         "A stepped zoom lens with a toothed gold ring and a small drive gear throws a fan of fifteen thin lines "
         "across a long rail onto one distant card of bars.",
         -27, 20, "bronze")
def zoom_fan(s):
    s.box(.35*X - 1.05*Z, (5.0, .5, .14), 'ink')
    s.box(-1.75*X, (.6, 1.1, 1.1), 'ink')
    s.disc(-1.2*X, .6, .5, 'lapis', X)
    wheel(s, -.78*X, .66, 30, .36, 'gold', X, bore=.4)
    s.disc(-.35*X, .52, .5, 'silver', X)
    s.disc(.1*X, .42, .5, 'lapis', X)
    s.ring(.35*X, .4, .04, 'gold', X)
    s.disc(.34*X, .37, .04, 'ice', X)
    wheel(s, -.78*X + .88*Z, .22, 10, .3, 'brass', X, phase=mesh(pi/2, 30, 0, 10))
    s.bar(-1.5*X + .88*Z, -.5*X + .88*Z, .06, 'silver')
    s.disc(-1.55*X + .88*Z, .17, .3, 'coral', X)
    s.box(-1.2*X - .75*Z, (.5, .4, .6), 'ink')
    far = 2.55*X
    s.box(far, (.08, 1.0, 1.0), 'cream')
    for y, w in ((-.36, .08), (-.2, .13), (0, .06), (.12, .1), (.33, .15)):
        s.box(far + y*Y - .05*X, (.04, w, .8), 'ink', edge=.01)
    s.bar(far - .5*Z, far - 1.0*Z, .06, 'silver')
    for z in np.linspace(-.44, .44, 15):
        s.bar(.4*X, far - .08*X + z*Z, .014, 'star')


@edition(904, "github:bashrc2/datamatrix", "GENEVA STATIONS",
         "A silver driver steps a slotted violet Geneva wheel from place to place while its cream tile goes from "
         "blank to filled with dark cells to framed in gold: made, read and checked.",
         -8, 48, "violet")
def geneva_stations(s):
    n, R, half, deep, lock = 6, 1.6, .11, .62, .5
    gap = R/cos(pi/n)
    crank, hub = gap*sin(pi/n), -.95*X
    nip = np.arccos((R**2 + gap**2 - lock**2)/(2*R*gap))
    bite = np.arccos((gap**2 + lock**2 - R**2)/(2*gap*lock))
    for k in range(n):
        lo, mid, hi = ((k + d)*TAU/n for d in (-.5, 0, .5))
        a = deep*polar(1, np.array(lo)) + half*polar(1, np.array(lo + pi/2))
        b = deep*polar(1, np.array(hi)) - half*polar(1, np.array(hi + pi/2))
        arc = gap*polar(1, np.array(mid)) + polar(lock, mid + pi + np.linspace(bite, -bite, 50))
        edge = half/R
        outer = np.concatenate([[a], polar(R, np.linspace(lo + edge, mid - nip, 12)), arc[1:-1],
                                polar(R, np.linspace(mid + nip, hi - edge, 12)), [b]])
        m = len(outer)
        inner = (a + (b - a)*np.r_[0, 0, np.linspace(0, 1, m - 4), 1, 1][:, None])*.97
        strip(s, hub, inner, outer, .26, 'violet', Z)
    s.disc(hub, deep + .03, .32, 'violet')
    s.disc(hub + .17*Z, .26, .16, 'gold')
    drive, aim = hub + gap*X, 2*pi/3
    psi = np.linspace(-pi, pi, 160, endpoint=False)
    clear = (R + .04)**2 - (gap*np.sin(psi))**2
    moon = np.where((clear > 0) & (np.cos(psi) > 0), gap*np.cos(psi) - np.sqrt(clear.clip(0)), lock)
    s.disc(drive - .26*Z, 1.06, .12, 'ink')
    cut(s, drive - .02*Z, polar(np.minimum(lock - .02, moon), psi + aim), .3, 'silver', Z)
    pin = drive + crank*(cos(aim)*X + sin(aim)*Y)
    arm(s, drive - .16*Z, pin - .16*Z, .22, .15, .08, 'silver', Z)
    s.bar(pin - .15*Z, pin + .34*Z, .095, 'coral')
    s.disc(drive + .16*Z, .13, .14, 'gold')
    rng = np.random.default_rng(5)
    for step, k in enumerate((4, 3, 2)):
        a = k*TAU/n
        c = hub + .98*(cos(a)*X + sin(a)*Y)
        s.box(c + .18*Z, (.66, .66, .12), 'cream')
        if step:
            for i in range(5):
                for j in range(5):
                    if rng.random() < .55:
                        s.box(c + (i - 2)*.112*X + (j - 2)*.112*Y + .26*Z, (.105, .105, .07), 'ink', edge=.01)
        if step == 2:
            for d, e in ((X, Y), (Y, X)):
                for q in (-1, 1):
                    s.bar(c + .35*q*d - .37*e + .25*Z, c + .35*q*d + .37*e + .25*Z, .055, 'gold')


@edition(905, "arxiv:2611.16741", "CANDIDATE DISH",
         "A silver radio dish tips on a toothed gold half wheel with one glowing molecule held at its focus; three more "
         "ball and rod candidates wait on descending pegs for their turn to be searched for.",
         27, 21, "ice")
def candidate_dish(s):
    hub, tilt, r, n = .62*X - .12*Z, pi/4, .95, 36
    d = cos(tilt)*X + sin(tilt)*Z
    across = -sin(tilt)*X + cos(tilt)*Z
    # the dish: a thin paraboloid with its receiver point at 1/(4 bow)
    wide, bow = 1.32, .3
    v = hub + .36*d
    q = np.linspace(0, wide, 15)
    turned(s, v, np.r_[np.c_[q, bow*q*q - .05], np.c_[q, bow*q*q][::-1]], 'silver', d, 72)
    for rim, tube, mat in ((wide, .045, 'ice'), (.86, .016, 'ink'), (.44, .016, 'ink')):
        s.ring(v + (bow*rim*rim + .004)*d, rim, tube, mat, d)
    for e in orbit(12, 1, d):
        s.tube([v + x*e + (bow*x*x + .004)*d for x in np.linspace(.44, wide, 9)], .012, 'ink')
    focus = v + .92*d
    for e in orbit(3, 1, d, .5):
        s.bar(v + wide*e + bow*wide*wide*d, focus, .026, 'gold')
    # toothed half wheel under it, driven by a pinion
    a = tilt + pi/2 + pi/n
    rack = teeth(r, n, a)[:n*3]
    strip(s, hub, rack, .7*unit(rack), .18, 'gold')
    for t in np.linspace(pi/2, 3*pi/2, 5):
        arm(s, hub, hub + .74*(cos(tilt + t)*X + sin(tilt + t)*Z), .1, .07, .13, 'gold')
    s.bar(hub - .9*across, hub + .9*across, .075, 'violet')
    for k in (-1, 1):
        s.bar(hub + .86*k*across, v + .8*k*across + bow*.64*d - .05*d, .05, 'violet')
    m, t = 9, np.radians(208)
    s.bar(hub - .2*Y, hub + .5*Y, .14, 'silver')
    pinion = hub + r*(1 + m/n)*(cos(t)*X + sin(t)*Z)
    wheel(s, pinion, r*m/n, m, .2, 'bronze', phase=mesh(t, n, a, m), bore=.05)
    s.bar(pinion - .16*Y, pinion + .42*Y, .06, 'silver')
    arm(s, pinion + .4*Y, hub + .4*Y - .55*Z, .12, .16, .1, 'violet')
    arm(s, hub + .4*Y, hub + .4*Y - 1.2*Z, .2, .34, .16, 'violet')
    s.disc(hub + .3*Y - 1.24*Z, .72, .16, 'silver')
    s.box(-1.52*Z, (4.5, 1.7, .16), 'ink')
    shapes = [  # small molecules as bonded points and colours; the first one is at the focus
        ([(-.2, -.07), (0, .09), (.2, -.07)], 'ember ember ember'),
        ([(-.24, 0), (0, 0), (.24, 0)], 'coral cream coral'),
        ([(-.13, -.1), (.13, -.1), (0, .13), (-.13, -.1)], 'jade jade jade jade'),
        ([(-.14, -.13), (.14, -.13), (.14, .14), (-.14, .14), (-.14, -.13)], 'violet ice violet ice violet'),
    ]
    for k, (pts, mats) in enumerate(shapes):
        foot = (-.2 - .66*k)*X - .3*Y - 1.45*Z
        c = focus if k == 0 else foot + (2.0 - .5*k)*Z
        if k:
            s.bar(c, foot, .05, 'silver')
            s.disc(foot + .04*Z, .19, .09, 'gold')
        p = [c + 1.25*(x*X + z*Z) for x, z in pts]
        s.chain(p, .05, 'silver')
        for b, mat in zip(p, mats.split()):
            s.ball(b, .175, mat)


@edition(906, "url:https://knexjs.org/guide/raw.html", "RAW BLANK",
         "Between neatly cut brass and olive gears sits one uncut rust lump, passed into the train exactly as "
         "it was found, with only two mint pins to bind its loose values.",
         -19, 16, "olive")
def raw_blank(s):
    s.box(-1.25*Z, (4.3, 1.0, .16), 'ink')
    for x, z in ((-1.42, .05), (.02, -.02), (1.36, .1)):
        s.box(x*X + .36*Y + (z - 1.2)/2*Z, (.22, .14, z + 1.2), 'ink')
        s.bar(x*X + z*Z + .4*Y, x*X + z*Z - .2*Y, .1, 'silver')
    wheel(s, -1.42*X + .05*Z, .72, 18, .24, 'brass', spokes=5)
    rough(s, .02*X + .02*Z, np.array([.82, .56, .84]), 'rust', 11, 70)
    wheel(s, 1.36*X + .1*Z, .6, 15, .24, 'olive', spokes=4)
    th = 1.15
    top = 1.36*X + .1*Z + 1.0*(cos(th)*X + sin(th)*Z)
    wheel(s, top, .4, 10, .24, 'brass', phase=mesh(th, 15, 0, 10))
    arm(s, 1.36*X + .1*Z + .3*Y, top + .3*Y, .2, .16, .12, 'ink')
    s.bar(top + .3*Y, top - .2*Y, .09, 'silver')
    for x, z in ((-.2, .22), (.24, -.1)):
        s.bar(x*X + z*Z - .3*Y, x*X + z*Z - .72*Y, .12, 'silver')
        s.bar(x*X + z*Z - .7*Y, x*X + z*Z - 1.0*Y, .07, 'mint')


@edition(907, "url:https://www.postgresql.org/docs/17/sql-createrole.html", "TURNED ROLE",
         "On a geared bronze turntable a cutting tool shapes a cream pawn out of a square block, and four small "
         "levers beside it, three up and one down, set what the new role may do.",
         -24, 20, "bronze")
def turned_role(s):
    s.box(-1.62*Z - .1*X, (3.9, 2.3, .2), 'ink')
    wheel(s, -1.38*Z, .98, 32, .22, 'bronze', Z, bore=.2)
    s.disc(-1.24*Z, .8, .1, 'gold')
    s.box(-.86*Z, (.98, .98, .66), 'cream', angles=(0, 0, 18), edge=.03)
    t = np.linspace(0, 1, 16)
    body = [(.2 + .3*(1 - x)**2.2, -.38 + .98*x) for x in t]
    turned(s, 0*X, [(.58, -.56), (.58, -.44), (.5, -.38)] + body + [(.36, .62), (.4, .68), (.36, .75), (.2, .77),
                    (.17, .82)], 'cream')
    s.ball(1.12*Z, .38, 'cream')
    post = 1.5*X + .25*Y
    s.bar(post - 1.55*Z, post + 1.0*Z, .11, 'silver')
    s.disc(post + .22*Z, .2, .34, 'gold')
    s.bar(post + .22*Z + .45*X, .62*X + .1*Y + .22*Z, .085, 'silver')
    cut(s, .5*X + .07*Y + .22*Z, [(-.26, 0), (.14, -.1), (.14, .1)], .12, 'coral', core=(0, 0))
    s.ball(post + .22*Z + .5*X, .14, 'coral')
    s.curve(lambda k: (.62 + .2*k)*X - .3*Y + (.1 - 1.3*k)*Z + .1*(cos(TAU*4*k)*X + sin(TAU*4*k)*Y), .028, 'cream', 120)
    for i in range(4):
        base = -1.65*X + (-.8 + .5*i)*Y - 1.5*Z
        d = unit(np.array([-.25, 0, 1.0]) if i != 1 else np.array([-1, 0, .3]))
        s.disc(base, .16, .12, 'silver')
        s.bar(base, base + .48*d, .055, 'silver')
        s.ball(base + .52*d, .13, 'jade' if i != 1 else 'coral')


@edition(908, "url:https://www.postgresql.org/docs/current/runtime-config-connection.html", "SIGNAL BOX LEVERS",
         "Six tall levers stand in a frame like settings in a signal box; the coral one, pulled forward, tugs a "
         "gold wire that lifts the arm on the mast and lets the next connection pass.",
         -27, 17, "lapis")
def signal_box_levers(s):
    s.box(.1*X - 1.32*Z - .1*Y, (4.7, 1.9, .16), 'ink')
    pitch, pivot = .42, -1.14*Z
    first = -1.95
    quadrant = np.r_[polar(.68, np.linspace(0, pi, 40)), [(-.68, -.1), (.68, -.1)]]
    a = np.linspace(.12, pi - .12, 40)
    for i in range(7):
        c = (first + (i - .5)*pitch)*X + pivot
        cut(s, c, quadrant, .24, 'lapis', X, core=(0, .2))
        strip(s, c, polar(.79, a), polar(.66, a), .16, 'gold', X)
    for i in range(6):
        pulled = i == 5
        lean = np.radians(-29 if pulled else 11)
        d = sin(lean)*Y + cos(lean)*Z
        front = -cos(lean)*Y + sin(lean)*Z
        c = (first + i*pitch)*X + pivot
        arm(s, c, c + 1.74*d, .15, .085, .11, 'coral' if pulled else 'cream', X)
        s.bar(c + 1.68*d, c + 2.2*d, .075, 'silver')
        s.bar(c + 1.62*d + .06*front, c + 1.72*d + .2*front, .03, 'silver')
        s.bar(c + 1.72*d + .2*front, c + 2.08*d + .2*front, .036, 'silver')
    # mast, arm and the wire from the pulled lever
    foot = 1.42*X - .5*Y
    s.disc(foot - 1.16*Z, .27, .18, 'gold')
    s.bar(foot - 1.2*Z, foot + 1.62*Z, .1, 'silver')
    s.disc(foot + 1.62*Z, .17, .07, 'gold')
    s.ball(foot + 1.76*Z, .12, 'gold')
    hinge, up = foot - .16*Y + 1.18*Z, np.radians(38)
    u, t = cos(up)*X + sin(up)*Z, -sin(up)*X + cos(up)*Z
    cut(s, hinge + .62*u, [(-.62, -.15), (.66, -.19), (.56, 0), (.66, .19), (-.62, .15)], .08, 'coral', up=t)
    cut(s, hinge + .86*u - .02*Y, [(-.07, -.17), (.07, -.175), (.07, .175), (-.07, .17)], .08, 'cream', up=t, bevel=.01)
    s.bar(hinge + .2*Y, hinge - .1*Y, .09, 'gold')
    tail = hinge - .34*u
    arm(s, hinge, tail, .13, .19, .08, 'carbon')
    s.ball(tail - .05*Y, .14, 'mint')
    x = first + 5*pitch
    low = -1.1*Z - .9*Y
    wheel_at = foot - .4*Y - 1.02*Z - .3*X
    s.bar(x*X + pivot, x*X + low, .05, 'gold')
    s.bar(x*X + low, wheel_at - .12*Z, .032, 'gold')
    s.disc(wheel_at, .13, .1, 'gold', Y)
    s.bar(wheel_at, foot - 1.02*Z, .05, 'silver')
    s.bar(wheel_at + .12*X, tail - .06*Y, .032, 'gold')


@edition(909, "url:https://pqcmp.kr", "NEW SHELL FIRST",
         "A coral hermit crab still wears its small cracked shell while one claw already feels the mouth of a larger jade one ribbed with "
         "gold: test the stronger home first, then move.",
         -8, 12, "coral")
def new_shell_first(s):
    def shell(mouth, heading, spire, size, mat, rib):
        """A coiled shell, wound from its tip to its mouth; returns the points on its outside at (turn, side)."""
        spire = unit(spire)
        v = unit(heading - spire*spire.dot(heading))
        u = np.cross(v, spire)
        tip = mouth - size*(.48*u - 1.2*spire)

        def centre(t):
            return tip + size*np.exp(.11*t)*(.48*(cos(t)*u + sin(t)*v) - 1.2*spire)

        def outside(t, side):
            return centre(t) + .505*size*np.exp(.11*t)*(cos(side)*(cos(t)*u + sin(t)*v) + sin(side)*spire)
        turns = np.linspace(-4*TAU, 0, 320)
        wide = .5*size*np.exp(.11*turns)
        path = np.array([centre(t) for t in turns])
        s.tube(path, wide[:, None, None], mat, 32, spire)
        for k in range(105, 312, 17):
            s.ring(path[k], wide[k], .028*size, rib, path[k+1] - path[k-1])
        s.ring(mouth, .49*size, .07*size, rib, v)
        s.disc(mouth - .01*v, .48*size, .03, 'ink', v)
        return outside

    def limb(points, radii):
        """A bent, tapering part through three or four points."""
        n = len(points)
        k = np.vander(np.linspace(0, n - 1, 36), n)
        path, wide = (k @ np.polyfit(range(n), np.array(q), n - 1) for q in (points, radii))
        s.tube(path, wide.clip(.01)[:, None, None], 'coral', 18)

    def claw(wrist, d, up, k):
        def part(*steps):
            return [wrist + k*(a*d + b*up) for a, b in steps]
        limb(part((0, 0), (.25, 0), (.5, 0), (.7, 0)), (.12*k, .25*k, .26*k, .02*k))
        limb(part((.45, -.1), (.85, -.25), (1.25, -.02)), (.17*k, .12*k, .01))
        limb(part((.4, .12), (.72, .42), (1.16, .3)), (.15*k, .12*k, .01))
    shell(1.5*X - .65*Y + .66*Z, -X - .3*Y + .1*Z, .4*X + .1*Y + Z, 1.2, 'jade', 'gold')
    old = shell(-X - .1*Y + .95*Z, .8*X - .35*Y - .5*Z, -.55*X + .2*Y + .85*Z, .85, 'cream', 'rust')
    s.chain([old(*q) for q in ((-5.85, .95), (-6, .6), (-5.9, .35), (-6.05, .05), (-5.9, -.2), (-6, -.5), (-5.9, -.9))], .02, 'ink')
    s.chain([old(*q) for q in ((-6.05, .05), (-6.2, 0), (-6.3, .25))], .015, 'ink')
    body = -.62*X - .22*Y + .7*Z
    s.ball(body - .4*X + .1*Z, .36, 'coral')
    limb([body - .4*X + .1*Z, body - .05*X, body + .3*X + .06*Z, body + .5*X + .1*Z], (.36, .37, .29, .08))
    for y in (-.13, .13):
        eye = body + .42*X + 1.5*y*Y + .68*Z
        s.bar(body + .25*X + y*Y + .1*Z, eye, .05, 'coral')
        s.ball(eye, .13, 'bone')
        s.ball(eye + .06*X - .08*Y + .01*Z, .075, 'ink')
    for knee, foot in ((-1.12*X - .85*Y + .8*Z, -1.35*X - 1.1*Y), (-.68*X - 1.05*Y + .75*Z, -.75*X - 1.4*Y),
                       (-.2*X - .95*Y + .6*Z, .1*X - 1.25*Y), (-.15*X + .6*Y + .7*Z, .15*X + .9*Y)):
        limb([body, .5*(body + knee) + .1*Z, knee, foot], (.12, .1, .085, .015))
    near, far = .12*X - .62*Y + .85*Z, .12*X + .4*Y + 1.35*Z
    limb([body + .2*X - .2*Y, -.12*X - .72*Y + .98*Z, near], (.12, .11, .12))
    claw(near, unit(X + .1*Z), Z, 1)
    limb([body + .2*X + .2*Y, .05*X + .5*Y + .95*Z, far], (.1, .09, .09))
    claw(far, unit(.25*X + Z), X, .7)


@edition(910, "url:https://www.rfc-editor.org/info/rfc9629", "KEY CAPSULE MACHINE",
         "The geared crank of a red capsule machine drops sealed two-tone balls from its caged globe, one at a time; "
         "the ball already opened in front gives up a small glowing key.",
         -25, 20, "bronze")
def key_capsule_machine(s):
    s.box(.22*X - 1.42*Z - .3*Y, (3.3, 2.3, .14), 'ink')
    cut(s, -.86*Z, [(-.92, -.5), (.92, -.5), (.72, .5), (-.72, .5)], 1.5, 'red', bevel=.08)
    s.disc(-.3*Z, .84, .16, 'gold')
    globe, big, r = .56*Z, .92, .235
    s.disc(globe + .93*Z, .44, .16, 'red')
    turned(s, globe + 1.0*Z, [(.44, 0), (.4, .1), (.28, .18), (.12, .22), (0, .23)], 'red')
    s.ball(globe + 1.28*Z, .1, 'gold')
    for b in np.linspace(.3, pi + .3, 5, endpoint=False):
        s.ring(globe, big, .024, 'gold', cos(b)*X + sin(b)*Y)
    s.ring(globe, big, .03, 'gold', Z)
    q = np.linspace(0, pi/2, 9)

    def ball(p, axis):
        for k, mat in ((1, 'lapis'), (-1, 'cream')):
            turned(s, p, r*np.c_[np.cos(q), np.sin(q)], mat, k*axis, 32)
        s.ring(p, r, .016, 'gold', axis)

    rng = np.random.default_rng(8)
    for i in range(-4, 5):  # close packing, cut off at the level of the filling
        for j in range(-4, 5):
            for k in range(-3, 4):
                p = r*np.array([2*i + (j + k) % 2, 3**.5*(j + (k % 2)/3), 2*6**.5/3*k])
                if np.linalg.norm(p) < big - r + .03 and p[2] < .62:
                    ball(globe + p, unit(rng.normal(size=3)))
    # crank, gears and chute on the front
    face = .24*X - .76*Y - .8*Z
    s.disc(face, .3, .08, 'silver', Y)
    wheel(s, face - .1*Y, .34, 14, .12, 'gold')
    t = 2.75
    wheel(s, face - .1*Y + .51*cos(t)*X + .51*sin(t)*Z, .17, 7, .12, 'silver', phase=mesh(t, 14, 0, 7), bore=.04)
    s.bar(face + .51*cos(t)*X + .51*sin(t)*Z, face - .2*Y + .51*cos(t)*X + .51*sin(t)*Z, .05, 'gold')
    s.bar(face - .05*Y, face - .3*Y, .08, 'silver')
    h = cos(.7)*X + sin(.7)*Z
    arm(s, face - .28*Y, face - .28*Y + .46*h, .12, .08, .08, 'silver')
    s.bar(face - .28*Y + .46*h, face - .66*Y + .46*h, .075, 'cream')
    s.box(-.46*X - .76*Y - 1.15*Z, (.6, .1, .4), 'carbon')
    s.box(-.46*X - 1.0*Y - 1.31*Z, (.66, .56, .07), 'silver', angles=(8, 0, 0))
    ball(-.46*X - 1.06*Y - 1.05*Z, unit(.7*X + Z - .3*Y))
    # the opened one
    p = 1.2*X - .95*Y - 1.35*Z
    half = np.linspace(-pi/2, 0, 9)
    cup = np.r_[np.c_[np.cos(half), np.sin(half)]*.3, (np.c_[np.cos(half), np.sin(half)]*.265)[::-1]]
    turned(s, p + .3*Z, cup, 'cream', unit(Z - .25*Y))
    turned(s, p + .42*X + .72*Y + .29*Z, cup, 'lapis', unit(-.9*X - .8*Y + .3*Z))
    c = p + .42*Z
    e = unit(X + .3*Y + .55*Z)
    s.bar(c - .3*e, c + .26*e, .045, 'mint')
    s.ring(c + .38*e, .12, .042, 'mint', -Y)
    for t in (-.28, -.14):
        s.bar(c + t*e, c + t*e + .15*unit(np.cross(e, Y)), .04, 'mint')


@edition(911, "github:dev-sec/postgres-baseline", "CAMSHAFT BASELINE",
         "Six cams on one turning shaft lift six rods towards a straight gold bar; five caps reach that "
         "baseline and the coral one falls short, because its cam has lost its lobe.",
         32, 21, "brass")
def camshaft_baseline(s):
    s.bar(-2.05*X, 2.15*X, .1, 'silver')
    for x in (-1.98, 1.72):
        s.box(x*X - .45*Z, (.16, .5, 1.25), 'ink')
        s.box(x*X + .3*Y + .3*Z, (.12, .1, 2.8), 'ink')
    s.box(-1.08*Z - .13*X, (4.1, 1.05, .16), 'ink')
    wheel(s, 2.12*X, .56, 18, .16, 'brass', X, spokes=5)
    for i in range(6):
        x = (i - 2.62)*.61
        bad = i == 4
        lobe = polar(.33, np.linspace(0, TAU, 48, endpoint=False)) if bad else egg(.33, .16, .59, pi/2)
        cut(s, x*X, lobe, .26, 'coral' if bad else 'jade', X, bore=.1)
        top = .33 if bad else .75
        s.bar(x*X + (top + .02)*Z, x*X + (top + .82)*Z, .05, 'coral' if bad else 'silver')
        s.disc(x*X + (top + .84)*Z, .17, .1, 'coral' if bad else 'cream')
    s.box(1.72*Z - .13*X + .08*Y, (4.0, .5, .12), 'gold')


@edition(912, "url:https://www.w3.org/TR/shacl12-profiling", "TIGHTER BAG SIZER",
         "A coral suitcase goes through the wide silver frame without trouble but jams on the narrower jade bin inside it: a profile "
         "keeps the rules of its base and only draws them tighter.",
         25, 18, "jade")
def tighter_bag_sizer(s):
    size = np.array([3.0, 1.6, 2.55])
    for i in range(8):
        corner = (np.array([i & 1, i >> 1 & 1, i >> 2]) - [.5, .5, 0])*size
        s.ball(corner, .1, 'silver', 16)
        for k, axis in enumerate((X, Y, Z)):
            if not i >> k & 1:
                s.bar(corner, corner + size[k]*axis, .055, 'silver')
    s.box(.06*Z, (1.28, 1.0, .1), 'jade', edge=.03)
    for e in (-1, 1):
        s.box(e*.6*X + .5*Z, (.12, 1.04, .96), 'jade', edge=.03)
        s.box(e*.46*Y + .5*Z, (1.3, .12, .96), 'jade', edge=.03)
    lean = pi/18
    u, v = cos(lean)*X - sin(lean)*Z, sin(lean)*X + cos(lean)*Z
    case = .08*X + .91*Z + 1.1*v

    def fix(x, y, z, sizes, mat, edge):
        """A box on the leaning case."""
        s.box(case + x*u + y*Y + z*v, sizes, mat, (0, 10, 0), edge)
    fix(0, 0, 0, (1.9, .84, 1.86), 'coral', .18)
    for x in (-.72, -.48, -.24, 0, .24, .48, .72):
        fix(x, -.42, 0, (.09, .07, 1.36), 'coral', .03)
    for x in (-.5, .5):
        fix(x, 0, 0, (.16, .92, 1.9), 'ink', .04)
        fix(x, -.47, .3, (.26, .06, .2), 'gold', .025)
        for y in (-.27, .27):
            s.disc(case + 1.5*x*u + y*Y - 1.02*v, .14, .12, 'ink', X)
        s.bar(case + .6*x*u + .9*v, case + .6*x*u + 1.4*v, .04, 'silver')
    s.bar(case - .4*u + 1.4*v, case + .4*u + 1.4*v, .085, 'gold')


@edition(913, "arxiv:2607.08044", "DISGUISE TRAP",
         "Two plain jade balls lie safely beside an open toothed trap; between its jaws a third has lost half its smooth "
         "shell and shows the spiked glowing star that was hiding inside.",
         -18, 33, "ice")
def disguise_trap(s):
    s.disc(-.12*Z, 1.6, .12, 'ink')
    r = 1.28
    for side, tip in ((-1, 14), (1, 48)):
        t = np.radians(tip)
        d = side*cos(t)*Y + sin(t)*Z
        close = -side*sin(t)*Y + cos(t)*Z
        a = np.linspace(0, pi, 60)
        strip(s, 0*X, polar(r - .1, a), polar(r + .1, a), .13, 'bronze', np.cross(X, d), d)
        for v in np.linspace(.3, pi - .3, 9):
            turned(s, r*(cos(v)*X + sin(v)*d) + .05*close, [(.085, 0), (.012, .28), (0, .28)], 'silver', close, 16)
    for k in (-1, 1):
        s.bar(k*1.28*X - .22*Y, k*1.28*X + .22*Y, .11, 'silver')
        s.box(k*1.55*X - .02*Z, (.6, .34, .1), 'bronze')
    s.disc(0*Z, .4, .12, 'gold')
    core, out = .66*Z + .05*Y, unit(np.array([-.62, -.62, .5]))
    s.ball(core, .33, 'ember')
    for k in range(34):
        z, g = 1 - (2*k + 1)/34, pi*(3 - 5**.5)*k
        v = np.array([cos(g)*(1 - z*z)**.5, sin(g)*(1 - z*z)**.5, z])
        if v.dot(out) > .1:
            turned(s, core + .27*v, [(.085, 0), (.01, .42), (0, .42)], 'coral', v, 14)
    t = np.linspace(.02, pi/2, 20)
    turned(s, core, [(.52*sin(x), -.52*cos(x)) for x in t] + [(.45*sin(x), -.45*cos(x)) for x in t[::-1]], 'jade', out)
    for x, y in ((-1.5, -1.62), (-2.35, -.55)):
        s.ball(x*X + y*Y + .28*Z, .46, 'jade')


@edition(914, "github:apache/ossie-converters", "PLANET CONVERTER",
         "Three differently coloured planet wheels, each carrying its own cream solid, turn between one gold sun "
         "wheel and a toothed ring, so every format moves through the same shared centre.",
         14, 47, "gold")
def planet_converter(s):
    m, a, b, c = .033, 18, 15, 48  # half module, teeth of the sun, planets and ring
    first = mesh(pi/2, a, 0, b)
    cut(s, 0*X, 1.95, .34, 'ink', Z, bore=teeth(m*c, c, pi/2 + b/c*(first - pi/2) + pi/c, -4.4*m))
    s.ring(.17*Z, 1.9, .035, 'gold')
    wheel(s, .03*Z, m*a, a, .3, 'gold', Z)
    s.ball(.3*Z, .15, 'mint')
    for k, mat in enumerate(('jade', 'coral', 'violet')):
        t = pi/2 + k*TAU/3
        p = m*(a + b)*(cos(t)*X + sin(t)*Y) + .03*Z
        wheel(s, p, m*b, b, .3, mat, Z, phase=mesh(t, a, 0, b))
        if k == 0:
            s.box(p + .34*Z, (.4, .4, .4), 'cream', angles=(0, 0, 25))
        elif k == 1:
            turned(s, p + .14*Z, [(.27, 0), (.27, .03), (.02, .5), (0, .5)], 'cream')
        else:
            s.ball(p + .36*Z, .24, 'cream')

"""Card scenes #821 to #844: turntables, dials and radial forms."""
from math import cos, exp, pi, radians, sin

import numpy as np

from covers import O, TAU, X, Y, Z, basis, edition, orbit, unit

FRONT = -Y  # plates with this axis face the viewer: local x is right, local y is up


# ---- shared joinery -------------------------------------------------------

def edges(p, closed=True, crease=35):
    """Segments of a counter-clockwise outline with outward normals; sharp corners stay sharp."""
    a, b = (p, np.roll(p, -1, 0)) if closed else (p[:-1], p[1:])
    d = unit(b - a)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    before, after = np.roll(n, 1, 0), np.roll(n, -1, 0)
    if not closed:
        before[0], after[-1] = n[0], n[-1]

    def blend(other):
        return unit(np.where((n*other).sum(1, keepdims=True) > cos(radians(crease)), n + other, n))
    return a, b, blend(before), blend(after)


def ears(p):
    """Triangles of a simple counter-clockwise polygon (ear clipping)."""
    index, found = list(range(len(p))), []

    def side(a, b, q):
        return (b[0]-a[0])*(q[..., 1]-a[1]) - (b[1]-a[1])*(q[..., 0]-a[0])
    while len(index) > 3:
        for k in range(len(index)):
            i, j, m = index[k-1], index[k], index[(k+1) % len(index)]
            a, b, c = p[i], p[j], p[m]
            turn = side(a, b, c)
            if turn < -1e-9:
                continue
            if turn > 1e-9:
                rest = p[[q for q in index if q not in (i, j, m)]]
                if np.any((side(a, b, rest) >= 0) & (side(b, c, rest) >= 0) & (side(c, a, rest) >= 0)):
                    continue
                found.append((i, j, m))
            index.pop(k)
            break
        else:
            raise ValueError('outline crosses itself')
    return found + [tuple(index)]


def plate(s, outline, h, mat, at=O, axis=Z, turn=0, lip=.03, hole=None, cap='ears'):
    """Extrude a closed 2-D outline along axis with softened rims.

    cap says how the two faces are filled: 'ears' for any simple polygon, 'star' for an outline that is
    visible from the origin, 'fold' for a band listed there and back. A hole has as many points as the outline.
    """
    f = np.asarray(basis(axis))
    c, d = cos(radians(turn)), sin(radians(turn))
    spin = np.array([[c, d], [-d, c]])
    lip = min(lip, h*.4)

    def place(q, z):
        q = q @ spin
        return at + q[..., :1]*f[0] + q[..., 1:]*f[1] + z*f[2]

    def rim(q, sign):
        q = np.asarray(q, float)
        area = (q[:, 0]*np.roll(q[:, 1], -1) - q[:, 1]*np.roll(q[:, 0], -1)).sum()
        if area*sign < 0:
            q = q[::-1]
        a, b, n0, n1 = edges(q)
        flat = unit(b - a)
        flat = np.stack([flat[:, 1], -flat[:, 0]], 1)
        last = np.roll(flat, 1, 0)
        inset = q - lip*(flat + last)/(1 + (flat*last).sum(1, keepdims=True)).clip(min=.35)
        pair = np.stack([a, b], 1).reshape(-1, 2)
        soft = np.stack([inset, np.roll(inset, -1, 0)], 1).reshape(-1, 2)
        side = np.stack([n0, n1], 1).reshape(-1, 2) @ spin
        side = side[:, :1]*f[0] + side[:, 1:]*f[1]
        up = np.broadcast_to(f[2], side.shape)
        s.surface(np.stack([place(soft, h/2), place(pair, h/2-lip), place(pair, lip-h/2), place(soft, -h/2)]),
                  np.stack([up, side, side, -up]), mat)
        return q, inset
    full, top = rim(outline, 1)
    loop = np.vstack([top, top[:1]])
    if hole is not None:
        inner = rim(hole, -1)[1][::-1]
        strips = [(np.vstack([inner, inner[:1]]), loop)]
    elif cap == 'star':
        strips = [(np.zeros((len(loop), 2)), loop)]
    elif cap == 'fold':
        half = len(top)//2
        strips = [(top[:half], top[:half-1:-1])]
    else:
        strips = [(top[[i, m]], top[[j, m]]) for i, j, m in ears(full)]
    for near, far in strips:
        for sign in (1, -1):
            grid = np.stack([place(near, sign*h/2), place(far, sign*h/2)])
            s.surface(grid, np.broadcast_to(sign*f[2], grid.shape), mat)


def polar(radius, count=240):
    """Closed outline r(angle) around the origin; the angle is given in radians."""
    t = np.linspace(0, TAU, count, endpoint=False)
    r = np.array([radius(a) for a in t]) if callable(radius) else np.full(count, float(radius))
    return np.stack([r*np.cos(t), r*np.sin(t)], 1)


def sector(r0, r1, a0, a1, count=24, gap=0):
    """Ring segment between two radii and two angles; gap trims a parallel seam from both sides."""
    def arc(r):
        trim = np.degrees(gap/r)
        t = np.radians(np.linspace(a0+trim, a1-trim, count))
        return np.stack([r*np.cos(t), r*np.sin(t)], 1)
    return np.vstack([arc(r1), arc(r0)[::-1]])


def soften(outline, r, count=5):
    """Round every corner of a polygon."""
    p = np.asarray(outline, float)
    done = []
    for a, b, c in zip(np.roll(p, 1, 0), p, np.roll(p, -1, 0)):
        u, v = a - b, c - b
        reach = min(r, .45*np.linalg.norm(u), .45*np.linalg.norm(v))
        u, v = b + unit(u)*reach, b + unit(v)*reach
        done += [(1-t)**2*u + 2*t*(1-t)*b + t*t*v for t in np.linspace(0, 1, count)]
    return np.array(done)


def lathe(s, profile, mat, at=O, axis=Z, segments=96, arc=(0, 360)):
    """Turn a (radius, height) profile, listed upward along the outside, around the axis."""
    f = np.asarray(basis(axis))
    a, b, n0, n1 = edges(np.asarray(profile, float), closed=False)
    p, n = np.stack([a, b], 1).reshape(-1, 2), np.stack([n0, n1], 1).reshape(-1, 2)
    t = np.radians(np.linspace(*arc, segments+1))[None, :, None]
    spoke = f[0]*np.cos(t) + f[1]*np.sin(t)
    s.surface(at + p[:, :1, None]*spoke + p[:, 1:, None]*f[2], n[:, :1, None]*spoke + n[:, 1:, None]*f[2], mat)


def flow(points, samples=90):
    """Smooth path through points (Catmull-Rom)."""
    p = np.asarray(points, float)
    p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]])
    legs = len(p) - 3
    path = []
    for x in np.linspace(0, legs, samples):
        i = min(int(x), legs-1)
        t = x - i
        a, b, c, d = p[i:i+4]
        path.append(.5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3))
    return np.array(path)


def cord(s, path, r, mat, fray=0, yarns=6):
    """A laid strand: thin yarns wound around a path; over the last length called fray they open like a brush."""
    p = np.asarray(path)
    t = unit(np.gradient(p, axis=0))
    run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = [basis(t[0])[0]]
    for k in t[1:]:
        n.append(unit(n[-1] - k*(n[-1] @ k)))
    n = np.array(n)
    b = np.cross(t, n)
    solid = run[-1] - fray
    loose = np.clip((run - solid)/fray, 0, 1) if fray else np.zeros(len(p))
    wound = np.where(run > solid, solid + .2*(run - solid), run)*TAU/(7*r)
    for i in range(yarns):
        a = (wound + TAU*i/yarns)[:, None]
        wide = (.56*r*(1 + (1.6 + .9*(i % 3))*loose**1.5))[:, None]
        q = p + wide*(n*np.cos(a) + b*np.sin(a))
        cut = len(p) - (7*(5*i % 4) if fray else 0)
        s.tube(q[:cut], (r*(.44 - .16*loose))[:cut, None, None], mat)
        if fray:
            s.ball(q[cut-1], r*.29, mat)


def ray(degrees):
    """Unit vector on the floor."""
    return cos(radians(degrees))*X + sin(radians(degrees))*Y


# ---- scenes ---------------------------------------------------------------

@edition(821, "url:https://code.claude.com/docs/en/plugins/loading", "ROUNDHOUSE TRACK",
         "A turntable bridge with gold rails lines up with one of six arched bays and carries out its jade cartridge, "
         "while a coral newcomer waits in a bay the bridge has not turned to.",
         -14, 42, "jade")
def roundhouse_track(s):
    def rails(d, a, b, z, mat):
        for e in (-.15, .15):
            s.bar(a*d + e*np.cross(Z, d) + z*Z, b*d + e*np.cross(Z, d) + z*Z, .03, mat)

    def cartridge(p, d, mat):
        s.box(p, (.64, .46, .44), mat, (0, 0, np.degrees(np.arctan2(d[1], d[0]))))
        for e in (-.11, .11):
            s.bar(p - .3*d + e*np.cross(Z, d), p - .47*d + e*np.cross(Z, d), .04, 'gold')
    s.disc(-.1*Z, 1.12, .2, 'ink')
    s.ring(.01*Z, 1.1, .035, 'silver')
    for a in (170, 134, 98, 62, 26, -10):
        d, open_bay = ray(a), a == 62
        plate(s, sector(1.2, 2.5, a-17, a+17), .16, 'ink', -.12*Z, cap='fold')
        rails(d, 1.2, 2.35, -.01, 'gold' if open_bay else 'silver')
        across, foot = np.cross(Z, d), 1.36*d - .04*Z
        bow = [foot + .42*Z + .34*(-across*cos(t) + Z*sin(t)) for t in np.linspace(0, pi, 24)]
        s.tube(np.array([foot - .34*across] + bow + [foot + .34*across]), .06, 'gold' if open_bay else 'bronze', normal=d)
        if not open_bay:
            cartridge(1.97*d + .25*Z, d, 'coral' if a == -10 else 'cream')
    d = ray(62)
    plate(s, sector(1.2, 1.8, -135, -101), .16, 'ink', -.12*Z, cap='fold')
    rails(-d, 1.2, 1.72, -.01, 'gold')
    s.box(.05*Z, (2.1, .62, .07), 'bronze', (0, 0, 62))
    rails(d, -1.12, 1.12, .11, 'gold')
    cartridge(-.12*d + .38*Z, d, 'jade')


@edition(822, "url:https://learn.chatgpt.com/docs/agent-configuration/agents-md", "ORDER TELEGRAPH",
         "A tall brass order telegraph has its lever pushed to the jade sector, and a cable passes the "
         "same order to a smaller repeater whose needle already agrees.",
         17, 15, "gold")
def order_telegraph(s):
    n = unit(FRONT + .2*Z)
    u, v, _ = basis(n)
    d = u*cos(radians(108)) + v*sin(radians(108))

    def station(foot, r, height):
        lathe(s, [(0, 0), (.66*r, 0), (.7*r, .05*r), (.66*r, .13*r), (.36*r, .2*r), (.18*r, .5*r),
                  (.13*r, height-.9*r), (.2*r, height-.75*r), (.2*r, height-.4*r)], 'brass', foot)
        c = foot + height*Z
        s.disc(c, r, .5*r, 'brass', n)
        s.ring(c + .25*r*n, .95*r, .055*r, 'gold', n)
        s.disc(c + .25*r*n, .9*r, .03, 'ink', n)
        for i in range(6):
            plate(s, sector(.38*r, .84*r, -15+35*i, 20+35*i, gap=.018*r), .05*r, 'jade' if i == 3 else 'cream',
                  c + .29*r*n, n, cap='fold')
        for a in np.radians(np.arange(210, 331, 20)):
            s.disc(c + .27*r*n + .66*r*(u*cos(a) + v*sin(a)), .055*r, .05*r, 'gold', n)
        s.disc(c + .36*r*n, .17*r, .18*r, 'gold', n)
        return c, c + .47*r*n
    big, hub = station(-.8*X - 1.5*Z, 1., 2.05)
    s.bar(hub - .1*d, hub + 1.32*d, .05, 'silver')
    s.bar(hub + 1.32*d + .2*n, hub + 1.32*d - .72*n, .1, 'coral')
    small, hub = station(1.38*X - 1.5*Z, .62, 1.22)
    s.bar(hub - .06*d, hub + .46*d, .035, 'coral')
    s.tube(flow([big + .85*X - .4*Z, big + 1.14*X - .8*Z + .1*Y, small - .84*X - .2*Z, small - .55*X - .06*Z]),
           .045, 'silver')


@edition(823, "url:https://pip.pypa.io/en/stable/topics/secure-installs", "NOTCH GAUGE",
         "A jade plug with an irregular ring of teeth drops into the brass gauge cut to exactly that outline, "
         "while a coral plug with one glowing tooth too many stays outside.",
         20, 40, "brass")
def notch_gauge(s):
    cut = (.16, 0, .16, .16, 0, .08, 0, .16, 0, .16, .08, .16, 0, 0, 0, .08)

    def outline(teeth, grow=0):
        def r(a):
            x = a/TAU*len(teeth)
            i, t = int(x), min(1, x % 1/.12)
            return .78 + grow + teeth[i-1]*(1-t) + teeth[i % len(teeth)]*t
        return polar(r, 384)

    def plug(teeth, p, mat):
        plate(s, outline(teeth), .42, mat, p, Z, 2, cap='star')
        s.disc(p + .23*Z, .42, .06, 'gold')
        s.bar(p + .2*Z, p + .68*Z, .1, 'silver')
        s.ball(p + .8*Z, .2, 'gold')
    left, right = -.85*X + .3*Y, 1.35*X - .55*Y
    plate(s, polar(1.32, 384), .42, 'brass', left, Z, 2, hole=outline(cut, .025))
    s.ring(left + .21*Z, 1.26, .03, 'gold')
    plug(cut, left + .22*Z, 'jade')
    plug(cut, right, 'coral')
    plate(s, sector(.7, .94, 296.5, 316.5, 8), .42, 'rose', right, cap='fold')


@edition(824, "url:https://www.rfc-editor.org/info/rfc9162", "NAUTILUS LOG",
         "A spiral shell grows from a gold seed, each sealed cream chamber a little larger than the one before, "
         "and a new jade block with a glowing seal slides in at the open mouth.",
         -24, 47, "ice")
def nautilus_log(s):
    grow = np.log(2.7)/TAU
    end = TAU*2.72
    size = 1.8/exp(grow*end)
    spin = radians(205)

    def r(a):
        return size*exp(grow*a)

    def tall(a):
        return .1 + .32*r(a)

    def chamber(a0, a1, mat, shift=O):
        t = np.linspace(a0, a1, 14)
        trim = .02*r(a1)
        outer = np.array([(r(a) - trim)*np.array([cos(a), sin(a)]) for a in t])
        inner = np.array([(r(a - TAU)*1.04 + trim)*np.array([cos(a), sin(a)]) for a in t])
        plate(s, np.vstack([outer, inner[::-1]]), tall(a1), mat, shift + tall(a1)/2*Z, Z, 205, cap='fold')
    step = TAU/15.5
    for k in range(1, 26):
        chamber(end - (k+1)*step + .02, end - k*step - .02, 'cream' if k % 2 else 'bone')
    slide = .24*ray(np.degrees(spin + end - step/2) + 90)
    chamber(end - step + .02, end - .02, 'jade', slide)
    a = end - step/2
    s.disc(slide + .69*r(a)*ray(np.degrees(spin + a)) + (tall(end) + .02)*Z, .15, .08, 'mint')
    t = np.linspace(end - TAU*2.1, end - step*.35, 420)
    d = np.stack([np.cos(t + spin), np.sin(t + spin), 0*t], 1)
    q = np.array([r(a) for a in t])[:, None]
    low, high = 0*Z, np.array([tall(a) + .04 for a in t])[:, None]*Z
    lines = [d*q + low, d*q + high, d*q*1.045 + high, d*q*1.045 + low, d*q + low]
    for p0, p1, n in zip(lines, lines[1:], (-d, 0*d + Z, d, 0*d - Z)):
        s.surface(np.stack([p0, p1]), np.stack([n, n]), 'gold')
    s.surface(np.stack([lines[0][-1:], lines[1][-1:], lines[3][-1:], lines[2][-1:]]).reshape(2, 2, 3),
              np.broadcast_to(np.cross(Z, d[-1]), (2, 2, 3)), 'gold')
    s.ball(.12*Z, .13, 'gold')


@edition(825, "url:https://axicon.com/release-notes-2d", "NEWEST SLIDE",
         "On a round tray that is two thirds full, the newest slide, a tile of dark squares, is lifted above the lit "
         "lens of a jade projector while the older slides wait in their slots.",
         26, 28, "ice")
def newest_slide(s):
    plate(s, soften([(-1.5, -1.35), (1.5, -1.35), (1.5, 1.35), (-1.5, 1.35)], .4, 9), .6, 'jade', -.95*Z, lip=.08)
    s.disc(-.58*Z, 1.34, .16, 'ink')
    s.ring(-.5*Z, 1.3, .035, 'gold')
    s.disc(-.4*Z, .42, .3, 'gold')
    s.disc(-.2*Z, .2, .14, 'silver')
    for a in range(10, 361, 10):
        d = ray(a)
        if a <= 240:
            s.box(.9*d - .22*Z, (.62, .05, .56), 'cream' if a % 20 else 'bone', (0, 0, a), edge=.02)
        else:
            s.bar(.62*d - .49*Z, 1.18*d - .49*Z, .014, 'silver')
    lean = radians(20)
    up, out = sin(lean)*Y + cos(lean)*Z, sin(lean)*Z - cos(lean)*Y
    c = .94*X - .22*Z + .62*up
    s.bar(.94*X - .5*Z, c, .05, 'silver')
    s.box(c, (1.16, .1, 1.16), 'cream', (-20, 0, 0), edge=.04)
    for i, row in enumerate(('10101', '11010', '10011', '11100', '11111')):
        for j, bit in enumerate(row):
            if bit == '1':
                s.box(c + (j-2)*.195*X + (2-i)*.195*up + .05*out, (.18, .06, .18), 'ink', (-20, 0, 0), edge=.02)
    eye = .94*X - 1.35*Y - .95*Z
    s.disc(eye - .16*Y, .36, .5, 'silver', FRONT)
    s.ring(eye - .4*Y, .32, .05, 'gold', FRONT)
    s.disc(eye - .4*Y, .28, .05, 'ink', FRONT)
    s.disc(eye - .42*Y, .19, .05, 'star', FRONT)


@edition(826, "url:https://www.gs1kr.org/front/service/File/%EC%9D%91%EC%9A%A9%EC%8B%9D%EB%B3%84%EC%9E%90(AI)%20%ED%99%9C%EC%9A%A9%20%EA%B0%80%EC%9D%B4%EB%93%9C.pdf",
         "LOOKUP WHEEL",
         "A gold frame on a rotating code wheel picks out one coral sector, and the strip beyond the rim "
         "repeats that coral block ahead of three cream blocks of data.",
         10, 45, "lapis")
def lookup_wheel(s):
    s.disc(-.1*Z, 1.5, .2, 'cream')
    for i in range(12):
        mat = 'coral' if i == 11 else ('lapis', 'bone', 'jade')[i % 3]
        plate(s, sector(.86, 1.38, 30*i-15, 30*i+15, gap=.025), .12, mat, .05*Z, cap='fold')
    s.disc(.08*Z, .78, .14, 'ink')
    s.ring(.15*Z, .74, .025, 'gold')
    a = -30
    d = ray(a)
    plate(s, sector(.8, 1.62, a-16, a+16), .1, 'gold', .19*Z, hole=sector(.92, 1.46, a-12, a+12))
    s.box(.45*d + .2*Z, (.75, .22, .08), 'gold', (0, 0, a))
    s.disc(.24*Z, .2, .14, 'gold')
    s.box(2.32*d, (1.58, .56, .1), 'ink', (0, 0, a))
    for i in range(4):
        s.box((1.79+.36*i)*d + .16*Z, (.31, .4, .24), 'coral' if i == 0 else 'cream', (0, 0, a))


@edition(827, "url:https://www.keyence.com/resources/barcode-2d-code-verification-guide_689418001.jsp", "SCAN SKYLINE",
         "A glowing scan line crosses dark bars on a cream tile, and the jade wall behind them dips once for every bar, "
         "except where a flaw pushes up a coral peak.",
         -20, 27, "ember")
def scan_skyline(s):
    runs = (2, 2, 1, 2, 3, 2, 1, 2, 4, 2, 2, 3, 1, 2, 3)
    m = 4.1/(sum(runs) + 4)
    x = -2.05 + 2*m
    bars = []
    s.box(-.66*Y - .02*Z, (4.3, 1.6, .16), 'cream')
    for i, w in enumerate(runs):
        if i % 2 == 0:
            s.box((x + w*m/2)*X - .66*Y + .09*Z, (w*m, 1.3, .08), 'ink', edge=.02)
            bars.append((x, x + w*m))
        x += w*m
    flaw = sum(bars[4])/2
    s.disc(flaw*X - .66*Y + .125*Z, .13, .05, 'cream')
    t = np.linspace(-2.05, 2.05, 820)
    level = np.ones(820)
    for a, b in bars:
        level[(t >= a) & (t <= b)] = 0
    level[abs(t - flaw) < .11] = 1.25
    k = np.exp(-.5*(np.arange(-40, 41)/9.)**2)
    level = np.convolve(np.pad(level, 40, 'edge'), k/k.sum(), 'valid')
    top = np.stack([t, .3 + 1.2*level], 1)[::4]
    foot = np.stack([top[:, 0], np.full(len(top), -.1)], 1)
    plate(s, np.vstack([foot, top[::-1]]), .3, 'jade', .42*Y, FRONT, cap='fold')
    crest = np.array([a*X + .42*Y + (b+.02)*Z for a, b in top])
    s.tube(crest, .04, 'gold', normal=Y)
    peak = abs(top[:, 0] - flaw) < .2
    s.tube(crest[peak] + .005*Z, .075, 'coral', normal=Y)
    s.bar(-2.32*X - .66*Y + .19*Z, 2.32*X - .66*Y + .19*Z, .028, 'ember')


@edition(828, "url:https://www.zebra.com/ap/en/software/scanner-software/przm-intelligent-imaging-platform.html", "GATHERING PRISM",
         "On a two-rod optical rail, six coloured rays leave the dark stripes of a cream tile, meet inside a tall "
         "ice prism and go on as one bright beam into a gold lens.",
         -27, 20, "ice")
def gathering_prism(s):
    for y in (-.5, .5):
        s.bar(-2.5*X + y*Y - 1.05*Z, 2.4*X + y*Y - 1.05*Z, .08, 'silver')
    for x, wide in ((-2.05, .5), (0, 2.1), (2.05, .5)):
        s.box(x*X - 1.03*Z, (wide, 1.36, .18), 'ink', edge=.05)
    plate(s, soften([(-.92, -.94), (.92, -.94), (0, .92)], .1), 1.15, 'ice', O, FRONT, lip=.06, cap='star')
    s.box(2.05*X - .02*Z, (.16, 1.4, 1.84), 'cream')
    stripes = ((.74, .1), (.5, .2), (.17, .1), (-.08, .26), (-.42, .12), (-.7, .2))
    for i, ((z, w), mat) in enumerate(zip(stripes, ('violet', 'lapis', 'ice', 'jade', 'gold', 'coral'))):
        s.box(1.95*X + z*Z, (.1, 1.16, w), 'ink', edge=.03)
        s.bar(1.9*X + z*Z, .3*X + (.12 - .035*i)*Z, .042, mat)
    s.bar(-.3*X, -1.95*X - .12*Z, .065, 'star')
    s.disc(-2.05*X - .12*Z, .42, .3, 'gold', X, .25)
    s.disc(-2.1*X - .12*Z, .27, .12, 'carbon', X)
    s.bar(-2.05*X - .5*Z, -2.05*X - .96*Z, .09, 'brass')


@edition(829, "url:https://www.rfc-editor.org/info/rfc8259", "NESTED BRACES",
         "Two tall curved gold braces hold three silver rods between them; each rod pairs a round bead with a value, "
         "a jade cube, a long coral bar or a small bracketed row.",
         24, 13, "coral")
def nested_braces(s):
    brace = [(.52, 1.32), (.2, 1.24), (.02, .98), (0, .46), (-.08, .14), (-.36, 0),
             (-.08, -.14), (0, -.46), (.02, -.98), (.2, -1.24), (.52, -1.32)]
    for e in (-1, 1):
        s.tube(flow([e*(1.72 - x)*X + z*Z for x, z in brace], 140), .13, 'gold', segments=20, normal=Y)
        for x, z in (brace[0], brace[-1]):
            s.ball(e*(1.72 - x)*X + z*Z, .13, 'gold')
    for z, reach in ((.68, 1.7), (0, 2.02), (-.68, 1.7)):
        s.bar(z*Z - reach*X, z*Z + reach*X, .045, 'silver')
        s.ball(-1.02*X + z*Z, .24, 'silver')
    s.box(-.12*X + .68*Z, (.52, .52, .52), 'jade')
    s.box(.45*X, (1.7, .42, .42), 'coral')
    c = .45*X - .68*Z
    for e in (-1, 1):
        frame = [c + e*(.68 - .2*abs(q[0]))*X + q[1]*Z for q in ((1, .27), (0, .27), (0, -.27), (1, -.27))]
        s.chain(frame, .06, 'gold')
        for q in frame:
            s.ball(q, .06, 'gold')
    for x in (-.36, 0, .36):
        s.ball(c + x*X, .15, 'cream')


@edition(830, "doi:10.3390/app12052291", "LIFTED NEIGHBOURS",
         "Nine cells rise on gold pins out of a dot pattern marked on a bolted steel flange, "
         "so that one glowing cell can be read against the eight around it.",
         24, 37, "coral")
def lifted_neighbours(s):
    s.disc(-.2*Z, 1.85, .34, 'silver')
    s.ring(-.03*Z, 1.8, .035, 'silver')
    for p in orbit(8, 1.54, offset=.2):
        s.disc(p - .01*Z, .17, .06, 'ink')
        s.disc(p + .06*Z, .12, .14, 'brass', segments=6)
    s.box(O, (2.05, 2.05, .1), 'carbon')
    marks = ('1101011', '1010010', '1100000', '1001000', '1110000', '1010101', '1111111')
    g = .27
    for i, row in enumerate(marks):
        for j, bit in enumerate(row):
            if bit == '1' and not (3 <= j <= 5 and 2 <= i <= 4):
                s.ball((j-3)*g*X + (3-i)*g*Y + .05*Z, .1, 'silver')
    c = g*X
    s.box(c + .03*Z, (.82, .82, .07), 'ink', edge=.02)
    for a in (-1, 1):
        for b in (-1, 1):
            s.bar(c + a*.41*X + b*.41*Y, c + a*.41*X + b*.41*Y + 1.25*Z, .022, 'gold')
    s.box(c + 1.25*Z, (.95, .95, .1), 'gold')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            mat = 'ember' if a == b == 0 else 'ink' if (a + 2*b) % 3 == 0 else 'silver'
            s.box(c + a*g*X + b*g*Y + 1.37*Z, (.24, .24, .22), mat, edge=.04)


@edition(831, "url:https://www.mdpi.com/1424-8220/22/19/7230", "SPOKE LIMIT",
         "Cream spokes on a dark test target, hung in a bronze yoke, narrow toward the middle until a gold ring "
         "marks the radius where they dissolve into a few coarse grey squares.",
         26, 14, "olive")
def spoke_limit(s):
    n = unit(FRONT + .42*Z)
    u, v, _ = basis(n)
    s.disc(O, 1.62, .2, 'ink', n)
    s.ring(.09*n, 1.6, .055, 'silver', n)
    for i in range(18):
        plate(s, sector(.58, 1.5, 20*i, 20*i+10, 8), .1, 'cream', .13*n, n, cap='fold')
    s.disc(.11*n, .54, .07, 'silver', n)
    greys = ('silver', 'bone', 'carbon', 'silver', 'carbon', 'bone', 'carbon', 'silver', 'silver')
    for k in range(9):
        p = ((k % 3 - 1)*.245)*u + ((k//3 - 1)*.245)*v
        plate(s, [(-.115, -.115), (.115, -.115), (.115, .115), (-.115, .115)], .12, greys[k], p + .18*n, n)
    s.ring(.16*n, .56, .055, 'gold', n)
    s.tube([1.86*(cos(a)*X + sin(a)*Z) for a in np.linspace(pi, TAU, 60)], .075, 'bronze', normal=Y)
    for e in (-1, 1):
        s.bar(e*1.5*X, e*1.98*X, .07, 'silver')
        s.disc(e*1.88*X, .17, .2, 'brass', X)
    lathe(s, [(0, -2.3), (.9, -2.3), (.95, -2.24), (.9, -2.16), (.3, -2.08), (.16, -1.98), (.16, -1.8)], 'bronze')


@edition(832, "github:bwipp/postscriptbarcode", "STRIPE WRITER",
         "A large fountain pen stands on its gold nib and draws one dark bar after another, thick and thin, "
         "across a cream sheet that curls up at the far end.",
         -30, 30, "brass")
def stripe_writer(s):
    flat = [(x, 0) for x in np.linspace(1.75, -1.2, 12)]
    curl = [(-1.2 + (.62-.1*q)*cos(a), .62 + (.62-.1*q)*sin(a)) for q, a in
            ((q, radians(270 - 310*q)) for q in np.linspace(.03, 1, 40))]
    path = np.array(flat + curl)
    d = unit(np.gradient(path, axis=0))
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    plate(s, np.vstack([path + .035*n, (path - .035*n)[::-1]]), 1.9, 'cream', O, FRONT, lip=.01, cap='fold')
    x = .56
    for w, g in ((.1, .12), (.26, .1), (.1, .2), (.32, .1), (.12, .12), (.1, .22)):
        s.box((x - w/2)*X + .06*Z, (w, 1.6, .05), 'ink', edge=.02)
        x -= w + g
    tip = .95*X - .35*Y + .08*Z
    s.box(.95*X + .22*Y + .06*Z, (.22, 1.16, .05), 'ink', edge=.02)
    d = unit(.42*X - .42*Y + .8*Z)
    top = unit(np.cross(d, np.cross(-.8*X - .5*Y + .4*Z, d)))
    side, bend = np.cross(d, top), .23
    foot = tip - bend*top
    t = np.linspace(0, 1, 30)[:, None]
    wide = np.where(t < .72, .02 + .3*np.sin(np.minimum(t/.72, 1)*pi/2)**1.4, .32 - .5*(t - .72))
    a = np.linspace(-1, 1, 25)*wide/bend
    out = np.cos(a)[..., None]*top + np.sin(a)[..., None]*side
    s.surface(foot + .95*t[..., None]*d + bend*out, out, 'gold')
    s.bar(tip + .06*d + .004*top, tip + .55*d + .004*top, .01, 'ink')
    s.disc(tip + .56*d, .045, .02, 'ink', top)
    lathe(s, [(0, .3), (.05, .32), (.17, .8), (.17, 1.)], 'ink', foot, d)
    lathe(s, [(0, .84), (.2, .85), (.21, .9), (.21, 1.2), (.26, 1.3)], 'ink', foot, d)
    lathe(s, [(.26, 1.3), (.285, 1.31), (.285, 1.39), (.26, 1.4)], 'gold', foot, d)
    lathe(s, [(.26, 1.4), (.3, 1.7), (.3, 2.3), (.24, 2.75)], 'violet', foot, d)
    lathe(s, [(.24, 2.75), (.26, 2.76), (.26, 2.82), (.2, 2.9), (0, 2.93)], 'gold', foot, d)


@edition(833, "github:zint/zint", "PATTERN PARASOL",
         "An open parasol rests on its rim and its hooked handle, and each of its eight panels is printed with "
         "a different pattern: bars, dots, hexagons, a target, stacked rows or squares.",
         10, 20, "rose")
def pattern_parasol(s):
    n = unit(-.62*X - .55*Y + .56*Z)  # from the handle to the tip
    u, v, _ = basis(n)
    size, reach, wedge = 1.9, 2.25, pi/8

    def rib(a, q):
        return size*(np.sin(q/size)*(u*cos(a) + v*sin(a)) + np.cos(q/size)*n)

    def room(q):
        """Half the printable width of a panel at distance q from the tip."""
        return size*sin(q/size)*sin(wedge) - .1

    def cloth(k, w, q, mat, lift=0):
        """Surface over sideways offsets w and distances q from the tip, both arrays, on panel k."""
        a, q = k*TAU/8, np.asarray(q)[..., None]
        d, side = u*cos(a) + v*sin(a), v*cos(a) - u*sin(a)
        face = unit(np.sin(q/size)*d + cos(wedge)*np.cos(q/size)*n)
        s.surface(size*(np.sin(q/size)*cos(wedge)*d + np.cos(q/size)*n) + np.asarray(w)[..., None]*side + lift*face,
                  face, mat)

    def paint(k, outline, hollow=0):
        """Print a flat shape on panel k, dark on cream and cream on coral."""
        p = np.asarray(outline, float)
        p = np.concatenate([np.linspace(a, b, 8, endpoint=False) for a, b in zip(p, np.roll(p, -1, 0))])
        c = p.mean(0)
        grid = c + np.linspace(hollow, 1, 6)[:, None, None]*(np.vstack([p, p[:1]]) - c)
        cloth(k, grid[..., 0], grid[..., 1], 'ink' if k % 2 == 0 else 'cream', .012)

    def block(k, w0, w1, q0, q1, hollow=0):
        paint(k, [(w0, q0), (w1, q0), (w1, q1), (w0, q1)], hollow)

    def spot(k, w, q, r, sides=16, hollow=0, turn=0):
        paint(k, [(w + r*cos(a + turn), q + r*sin(a + turn)) for a in np.linspace(0, TAU, sides, endpoint=False)], hollow)
    for k in range(8):
        edge = np.linspace(-1, 1, 15)
        q = np.linspace(0, 1, 24)[:, None]*(reach - .16*(1 - edge**2))
        cloth(k, edge*size*np.sin(q/size)*sin(wedge), q, 'cream' if k % 2 == 0 else 'coral')
        a = k*TAU/8 + wedge
        s.tube(np.array([rib(a, x) for x in np.linspace(0, reach, 30)]) + .01*n, .026, 'gold')
        s.ball(rib(a, reach), .05, 'gold')
    rng = np.random.default_rng(833)
    for w0, w1 in ((-.44, -.36), (-.3, -.14), (-.08, -.03), (.04, .22), (.28, .33), (.38, .45)):
        block(0, w0, w1, 1.15, 1.98)
    for i, (q0, q1) in enumerate(((1.2, 1.9), (1.4, 1.9), (1.2, 1.7), (1.4, 1.7), (1.2, 1.9), (1.2, 1.7), (1.4, 1.9))):
        block(1, .125*(i-3) - .035, .125*(i-3) + .035, q0, q1)
    for q in np.arange(1., 2., .18):
        x = -room(q)
        while x < room(q) - .05:
            w = min(rng.choice((.06, .12, .2)), room(q) - x)
            block(2, x, x + w, q - .055, q + .055)
            x += w + rng.choice((.05, .09))
    for i in range(6):
        q = 1. + .17*i
        for j in range(-3, 4):
            if (i + j) % 2 == 0 and abs(.17*j) < room(q) - .03:
                block(3, .17*j - .08, .17*j + .08, q - .08, q + .08)
            w = .21*(j + .5*(i % 2))
            if abs(w) < room(q) - .03:
                spot(4, w, q + .02, .1, 6, turn=pi/6)
            if abs(.17*j) < room(q) and rng.random() < .75:
                spot(5, .17*j, q, .065)
    for w, q in ((-.3, 1.82), (.3, 1.82), (0, 1.22)):
        block(7, w - .18, w + .18, q - .18, q + .18, .62)
        block(7, w - .065, w + .065, q - .065, q + .065)
    for r, hollow in ((.12, 0), (.29, .7), (.47, .8)):
        spot(6, 0, 1.6, r, 40, hollow)
    s.bar((size - .05)*n, (size + .35)*n, .05, 'gold')
    s.ball((size + .35)*n, .07, 'gold')
    s.disc((size + .02)*n, .16, .06, 'gold', n)
    up = unit(Z - n*n[2])
    s.bar(size*n, -1.62*n, .05, 'silver')
    hook = [-1.62*n + .27*up - .27*(up*cos(a) + n*sin(a)) for a in np.linspace(0, pi*1.05, 30)]
    s.tube(np.array([-1.0*n, -1.3*n] + hook), .1, 'bronze', normal=np.cross(n, up))
    s.ball(hook[-1], .1, 'bronze')


@edition(834, "github:sec-ant/zxing-wasm", "FOUR WAY WRENCH",
         "A cross shaped wrench leans on a round dark stand; the four rings around its gold hub differ in outline, "
         "and each one grips the coloured nut that matches it.",
         24, 20, "violet")
def four_way_wrench(s):
    n = unit(FRONT + .45*Z)
    u, v, _ = basis(n)

    def polygon(sides, r):
        w = TAU/sides
        return polar(lambda a: r*cos(w/2)/cos((a + pi/2) % w - w/2), 144)
    for a, mat, sides, size in ((32, 'jade', 6, .36), (148, 'lapis', 4, .42), (212, 'coral', 3, .5), (322.6, 'violet', 48, .34)):
        d = u*cos(radians(a)) + v*sin(radians(a))
        q = 2.05*d
        s.tube(np.array([.2*d, .7*d, 1.2*d, 1.62*d]), np.array([.18, .13, .13, .17])[:, None, None], 'silver', normal=n)
        plate(s, polygon(sides, size + .17), .34, 'silver', q, n, a - 90, lip=.05, hole=polygon(sides, size))
        plate(s, polygon(sides, size - .02), .46, mat, q + .06*n, n, a - 90, lip=.05, cap='star')
        s.disc(q + .28*n, .13, .06, 'ink', n)
    s.disc(O, .44, .5, 'gold', n, segments=8)
    s.disc(.26*n, .28, .06, 'ink', n)
    s.disc(.3*n, .1, .08, 'ember', n)
    foot = np.array([0, .95, -1.756*v[2] - .08])
    s.bar(-.2*n, foot, .1, 'bronze')
    s.disc(foot, 1.15, .18, 'ink')
    s.ring(foot + .09*Z, 1.08, .03, 'bronze')


@edition(835, "url:https://aws.amazon.com/about-aws/whats-new/2026/10/kms-ml-kem-post-quantum", "CAPSULE VAULT",
         "A round vault door stands open on its hinge, its gold wheel and eight radial bolts drawn back, "
         "and a glowing banded capsule waits sealed inside the wall.",
         30, 15, "lapis")
def capsule_vault(s):
    plate(s, polar(lambda a: 1.62/(abs(cos(a))**8 + abs(sin(a))**8)**.125), .7, 'ink', .35*Y, FRONT, lip=.08,
          hole=polar(1.12))
    s.ring(-.02*Y, 1.14, .07, 'silver', FRONT)
    s.disc(.72*Y, 1.3, .06, 'carbon', FRONT)
    s.ring(.2*Y, 1.1, .03, 'gold', FRONT)
    c = .28*Y - .02*Z
    s.disc(c - .66*Z, .5, .1, 'silver')
    s.bar(c - .7*Z, c - 1.09*Z, .14, 'silver')
    s.disc(c - .02*Z, .27, .62, 'lapis')
    s.disc(c, .3, .15, 'mint')
    for e in (-1, 1):
        s.ball(c + e*.3*Z, .27, 'lapis')
    swing = radians(118)
    hinge = -1.42*X - .12*Y
    arm = cos(swing)*X - sin(swing)*Y
    inner = np.cross(Z, arm)
    d = hinge + 1.3*arm
    for z in (-.5, .5):
        s.disc(hinge + z*Z, .13, .42, 'brass')
        s.bar(hinge + z*Z, hinge + .5*arm + z*Z, .09, 'brass')
    s.disc(d, 1.1, .3, 'silver', inner)
    s.disc(d + .14*inner, .95, .12, 'ink', inner)
    s.ring(d + .16*inner, 1.0, .03, 'gold', inner)
    for p in orbit(8, 1, inner, pi/8):
        s.bar(d + .3*inner + .32*p, d + .3*inner + .98*p, .055, 'silver')
        s.disc(d + .3*inner + .72*p, .1, .14, 'brass', p)
    s.disc(d + .3*inner, .36, .2, 'gold', inner)
    s.disc(d + .42*inner, .16, .16, 'silver', inner)


@edition(836, "url:https://openssl-corporation.org/blog/fips-provider-3-5-9-validated-post-quantum-included.html", "VALIDATED ROSETTE",
         "A pleated violet rosette with two notched ribbon tails holds a gold medal, "
         "and three newly set stones in jade, ice and coral share its centre.",
         18, 50, "violet")
def validated_rosette(s):
    n = unit(Z - .12*Y)
    u, v, _ = basis(n)
    m = 34
    for k in range(2*m):
        a, b = TAU*k/(2*m), TAU*(k+1)/(2*m)
        h0, h1 = (.16, -.05) if k % 2 else (-.05, .16)
        d0, d1 = u*cos(a) + v*sin(a), u*cos(b) + v*sin(b)
        grid = np.array([[.8*d0 + .05*n, .8*d1 + .05*n], [1.5*d0 + h0*n, 1.5*d1 + h1*n]])
        w = unit(np.cross(grid[1, 0] - grid[0, 0], grid[1, 1] - grid[1, 0]))
        s.surface(grid, np.broadcast_to(w*np.sign(w @ n), grid.shape), 'violet')
    for e in (-1, 1):
        tail = [(-.32, 0), (.32, 0), (.46, -1.9), (0, -1.55), (-.46, -1.9)]
        plate(s, tail, .06, 'violet', -.14*n - .5*v + e*.35*u, n, e*32)
    s.disc(.12*n, .98, .2, 'gold', n)
    s.disc(.2*n, .84, .1, 'ink', n)
    s.ring(.22*n, .9, .055, 'gold', n)
    for i, mat in enumerate(('jade', 'ice', 'coral')):
        a = radians(90 + 120*i)
        p = .42*(u*cos(a) + v*sin(a)) + .26*n
        s.disc(p, .31, .08, 'gold', n)
        s.ball(p - .04*n, .27, mat)


@edition(837, "url:https://www.postgresql.org/docs/18/libpq-pgpass.html", "HOUSE STRONGBOX",
         "A small blue house is built like a strongbox: a cream card with five coloured fields slides into its roof, "
         "the gold lock takes a silver key, and a coral key is left outside.",
         29, 22, "lapis")
def house_strongbox(s):
    wall = [(-1.05, -1.1), (1.05, -1.1), (1.05, .15), (0, 1.0), (-1.05, .15)]
    plate(s, soften(wall, .06, 4), 1.7, 'lapis', O, FRONT, lip=.05)
    s.box(.62*X - 1.17*Z, (3.95, 2.3, .16), 'ink')
    slope = np.degrees(np.arctan2(.85, 1.05))
    for e in (-1, 1):
        s.box(e*.66*X + .575*Z, (1.62, 1.95, .13), 'brass', (0, e*slope, 0))
    s.box(1.34*Z, (1.35, .1, 1.1), 'cream', edge=.04)
    for i, mat in enumerate(('jade', 'ink', 'coral', 'ink', 'gold')):
        s.box((i-2)*.24*X - .07*Y + 1.5*Z, (.19, .08, .5), mat, edge=.03)
    f = -.86*Y - .38*Z
    s.disc(f, .5, .1, 'gold', FRONT)
    s.ring(f - .05*Y, .44, .025, 'brass', FRONT)
    s.disc(f - .06*Y + .07*Z, .13, .04, 'ink', FRONT)
    s.box(f - .06*Y - .13*Z, (.11, .04, .32), 'ink', edge=.02)
    k = f + .07*Z
    s.bar(k, k - .95*Y, .065, 'silver')
    s.ring(k - 1.26*Y, .3, .065, 'silver', X)
    k = 1.95*X + .55*Y - 1.0*Z
    s.ring(k, .3, .075, 'coral')
    s.bar(k - .3*Y, k - 1.35*Y, .075, 'coral')
    for y in (.95, 1.2):
        s.box(k - y*Y - .17*X, (.24, .13, .12), 'coral', edge=.03)


@edition(838, "url:https://node-postgres.com/features/native", "CLAW COUPLING",
         "A light jade hub with a small hand crank is about to lock its four claws between the bronze claws "
         "of a heavy finned motor, so that one easy turn drives the big machine.",
         -22, 28, "jade")
def claw_coupling(s):
    s.disc(-1.02*X, 1., .36, 'jade', X)
    s.disc(-1.25*X, .5, .2, 'jade', X)
    s.disc(.66*X, 1., .3, 'bronze', X)
    for i in range(4):
        plate(s, sector(.45, .97, 90*i+4, 90*i+41), .72, 'jade', -.52*X, X, cap='fold')
        plate(s, sector(.45, .97, 90*i+49, 90*i+86), .72, 'bronze', .18*X, X, cap='fold')
    fins = [(0, .8)]
    for k in range(9):
        x = .8 + .175*k
        fins += [(1.08, x), (1.08, x + .075), (.9, x + .075), (.9, x + .175)]
    lathe(s, fins + [(1.08, 2.375), (1.08, 2.45), (0, 2.45)], 'silver', O, X)
    s.disc(2.52*X, .82, .2, 'ink', X)
    s.box(1.6*X - 1.1*Z, (1.5, 1.8, .2), 'ink')
    s.box(1.6*X + 1.16*Z, (.8, .62, .34), 'ink')
    s.box(1.6*X + 1.36*Z, (.86, .68, .08), 'gold', edge=.03)
    s.box(-1.02*X - 1.06*Z, (.44, 1.1, .28), 'ink')
    s.bar(-1.9*X, -1.3*X, .15, 'silver')
    s.disc(-1.85*X, .22, .22, 'gold', X)
    grip = -1.87*X + .72*Z - .38*Y
    s.bar(-1.87*X, grip, .07, 'gold')
    s.ball(grip, .1, 'gold')
    s.bar(grip, grip - .62*X, .11, 'cream')


@edition(839, "url:https://www.rfc-editor.org/info/rfc5929", "LASHED CHANNEL",
         "A long gold key is tied to a steel pipe with three lashings of coloured cord, so the key "
         "belongs to this pipe and cannot be used on another.",
         -26, 27, "coral")
def lashed_channel(s):
    r1, r2, thick = .56, .13, .05
    s.disc(O, r1, 3.7, 'silver', X, hole=.42)
    for e in (-1, 1):
        s.disc(e*1.8*X, .7, .16, 'ink', X, hole=.47)
    w = unit(-.42*Y + .9*Z)
    side = np.cross(X, w)
    d = r1 + r2
    s.bar(d*w - 2.2*X, d*w + 1.9*X, r2, 'gold')
    s.ring(d*w - 2.62*X, .42, .12, 'gold', side)
    s.disc(d*w - 2.12*X, .2, .12, 'gold', X)
    for x, h in ((1.35, .42), (1.6, .3), (1.8, .46)):
        s.box(d*w + x*X + (h/2)*w, (.14, .16, h), 'gold', (np.degrees(np.arctan2(.42, .9)), 0, 0), edge=.03)
    split = np.degrees(np.arccos((r1 - r2)/d))
    for c, mat in ((-1.15, 'coral'), (-.15, 'jade'), (.8, 'lapis')):
        for i in range(5):
            x = c + (i-2)*2*thick
            loop = [x*X + (r1+thick)*(side*sin(a) + w*cos(a)) for a in np.radians(np.linspace(split, 360-split, 60))]
            loop += [x*X + d*w + (r2+thick)*(side*sin(a) + w*cos(a)) for a in np.radians(np.linspace(-split, split, 24))]
            s.tube(np.array(loop + loop[:1]), thick, mat, normal=X)


@edition(840, "url:https://www.rfc-editor.org/info/rfc9954", "ONE STRAND HOLDS",
         "A thick ring is laid from two twisted strands; the blue one has snapped and its ends are fraying, "
         "yet the gold strand still runs unbroken all the way round.",
         0, 42, "lapis")
def one_strand_holds(s):
    big, small, twists = 1.45, .2, 9

    def strand(a, phase):
        d = ray(np.degrees(a))
        q = twists*a + phase
        return big*d + small*(cos(q)*d + sin(q)*Z)
    half_gap, front = radians(19), radians(-80)
    cord(s, [strand(a, 0) for a in np.linspace(0, TAU, 700)], .2, 'gold')
    whole = np.array([strand(a, pi) for a in np.linspace(front + half_gap, front + TAU - half_gap, 640)])
    for part, out, lift in ((whole[320:], (.06, .24, .5), .16), (whole[320::-1], (.1, .36, .66), .02)):
        e, t = part[-1], unit(part[-1] - part[-5])
        tail = flow([e, e + .16*t - out[0]*Y + .4*lift*Z, e + .3*t - out[1]*Y + 1.6*lift*Z,
                     e + .38*t - out[2]*Y + 2.2*lift*Z], 60)
        cord(s, np.vstack([part[:-1], tail]), .2, 'lapis', fray=.5)


@edition(841, "url:https://dev.meta.ai/docs/muse-glimmer", "OPEN WEIGHTS",
         "Nothing holds the plates on this end of a heavy barbell: violet, ice and coral slide off one after another along the "
         "gold sleeve, free to be carried home and loaded on a bar of your own.",
         38, 17, "violet")
def open_weights(s):
    def weight(x, r, thick, mat):
        s.disc(x*X, r, thick, mat, X)
        for face in (x - thick/2, x + thick/2):
            s.disc(face*X, .34, .1, 'silver', X)
            s.ring(face*X, r - .08, .06, mat, X)
            for i in range(3):
                plate(s, sector(.5*r, .74*r, 120*i + 48, 120*i + 132), .03, 'ink', face*X, X, cap='fold')
    sizes = ((1.06, .24, 'violet'), (.84, .2, 'ice'), (.6, .16, 'coral'))
    for clamped, loose, size in zip((-1.3, -1.54, -1.74), (1.3, 1.82, 2.34), sizes):
        weight(clamped, *size)
        weight(loose, *size)
    s.disc(-1.94*X, .27, .18, 'ink', X)
    s.bar(-1.1*X, 1.1*X, .08, 'silver')
    for e in (-1, 1):
        s.disc(e*1.1*X, .2, .12, 'gold', X)
        s.bar(e*1.1*X, e*2.72*X, .13, 'gold')
        s.disc(e*2.72*X, .1, .06, 'silver', X)


@edition(842, "arxiv:2609.00095", "RINGDOWN BASIN",
         "A silver basin is cut in half to show ripples that shrink outward from two merging bright drops, until "
         "a gold fence marks the radius where they sink into a field of random dark pins.",
         18, 30, "ice")
def ringdown_basin(s):
    rng = np.random.default_rng(842)

    def wave(r):
        return .95*np.exp(-np.hypot(r, .12)/.6)*np.cos(TAU*r/.5)
    r, x = np.linspace(0, 2, 320), np.linspace(-2, 2, 640)
    lathe(s, np.vstack([[[2, -.75]], np.stack([r, wave(r)], 1)[::-1]]), 'silver', arc=(0, 180))
    cut = np.stack([x, wave(abs(x))], 1)
    plate(s, np.vstack([np.stack([x, 0*x - .75], 1), cut[::-1]]), .06, 'ink', -.02*Y, FRONT, cap='fold')
    s.tube(cut[:, :1]*X + cut[:, 1:]*Z - .04*Y, .03, 'coral', normal=Y)
    s.ring(.06*Z, 1.2, .05, 'gold', arc=(-3, 183))
    for e in (-1, 1):
        s.bar(e*1.2*X - .06*Y + .06*Z, e*1.2*X - .06*Y - .75*Z, .05, 'gold')
        s.ball(e*1.2*X - .06*Y + .06*Z, .056, 'gold')
    placed = 0
    while placed < 170:
        d, h = rng.uniform(1.3, 1.93), rng.uniform(.04, .34)
        q = d*ray(rng.uniform(2, 178))
        s.bar(q - .1*Z, q + h*Z, .028, 'ink')
        placed += 1
    for e in (-1, 1):
        s.ball((wave(0) + .08)*Z + e*.1*X, .13, 'star')


@edition(843, "arxiv:2611.28516", "JOINED VESSELS",
         "A round flask and a winding glass coil are joined at the foot, so the coral liquid has to stand equally high in both; the gold "
         "rings show it at a glance: two very different queries, one result.",
         -16, 14, "gold")
def joined_vessels(s):
    level, flask, coil = 1.72, -1.15*X, 1.3*X
    lathe(s, flow([(.2, .1), (.2, .45), (.3, .52), (.72, .8), (.95, 1.15), (1.0, 1.45), (.93, level)], 60), 'coral', flask)
    lathe(s, flow([(.93, level), (.74, 2.0), (.42, 2.24), (.3, 2.4), (.28, 2.85), (.36, 2.95)], 60), 'ice', flask)
    t = np.linspace(0, 1, 420)
    wide = .47*np.minimum(1, 14*np.minimum(t, 1 - t))  # both ends of the coil turn in to its axis
    path = coil + np.stack([wide*np.cos(9*pi*t), wide*np.sin(9*pi*t), .45 + 2.1*t], 1)
    full = np.searchsorted(path[:, 2], level)
    s.tube(path[:full + 1], .15, 'coral', 20, Z)
    s.tube(path[full:], .15, 'ice', 20, Z)
    s.bar(coil + .1*Z, coil + .47*Z, .15, 'coral')
    s.bar(coil + 2.53*Z, coil + 2.9*Z, .15, 'ice')
    for foot, mouth, height, belt in ((flask, .32, 2.94, .97), (coil, .15, 2.91, .68)):
        s.ring(foot + height*Z, mouth + .02, .04, 'silver')
        s.disc(foot + height*Z, mouth, .02, 'ink')
        s.ring(foot + level*Z, belt, .055, 'gold')
        s.ball(foot + .02*Z, .27, 'gold')
        s.bar(foot - .24*Z, foot, .12, 'gold')
        s.disc(foot - .24*Z, .5, .1, 'ink')
    s.bar(flask + .02*Z, coil + .02*Z, .17, 'silver')
    s.bar(flask + .97*X + level*Z, coil - .68*X + level*Z, .055, 'gold')


@edition(844, "github:z3prover/z3", "LAST FREE SQUARE",
         "Four jade queens hold the lines of a small chessboard so that a single square is still safe; it glows, and the gold queen "
         "has just been set down there, the only place that satisfies every rule.",
         -30, 36, "jade")
def last_free_square(s):
    cell, free = .84, (0, 0)
    shape = 1.12*np.array([(0, 0), (.31, 0), (.33, .05), (.31, .13), (.23, .17), (.21, .25), (.13, .36), (.09, .62), (.1, .84),
                           (.18, .9), (.18, .95), (.1, .98), (.12, 1.06), (.24, 1.3), (.19, 1.3), (0, 1.2)])

    def at(row, column, z=0.):
        return (column - 2)*cell*X + (row - 2)*cell*Y + z*Z

    def queen(p, mat, trim):
        lathe(s, shape, mat, p)
        for d in orbit(8, .24):
            s.ball(p + d + 1.48*Z, .05, trim)
        s.ball(p + 1.49*Z, .1, trim)
    s.box(-.15*Z, (5*cell + .4, 5*cell + .4, .26), 'bronze', edge=.08)
    for row in range(5):
        for column in range(5):
            mat = 'mint' if (row, column) == free else 'bone' if (row + column) % 2 else 'ink'
            s.box(at(row, column), (cell - .02, cell - .02, .1), mat, edge=.02)
    for row, column in ((1, 2), (2, 4), (3, 1), (4, 3)):
        queen(at(row, column, .05), 'jade', 'silver')
    queen(at(*free, .05), 'gold', 'gold')

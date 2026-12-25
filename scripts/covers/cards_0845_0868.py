"""Card scenes #845 to #868: bridges, rails and slides."""
from math import cos, pi, sin, sqrt

import numpy as np

from art_studio import MATERIALS, basis
from covers import O, TAU, X, Y, Z, edition, orbit, unit


# Shapes that the studio does not have: cut plates, swept profiles and turned bodies.

def ears(polygon):
    """Index triples that fill a simple counter-clockwise polygon (ear clipping)."""
    p, left, out = np.asarray(polygon, float), list(range(len(polygon))), []

    def turn(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    while len(left) > 3:
        for k in range(len(left)):
            a, b, c = left[k-1], left[k], left[(k+1) % len(left)]
            bend = turn(p[a], p[b], p[c])
            if abs(bend) < 1e-10:
                break
            if bend > 0 and not any(min(turn(p[a], p[b], p[d]), turn(p[b], p[c], p[d]), turn(p[c], p[a], p[d])) >= 0
                                    for d in left if d not in (a, b, c)):
                out.append((a, b, c))
                break
        left.pop(k)
    return np.array(out + [left])


def edges(outline):
    """The outline turned counter-clockwise, with an outward normal for both ends of each edge."""
    q = np.asarray(outline, float)
    x, y = q.T
    if (x*np.roll(y, -1) - y*np.roll(x, -1)).sum() < 0:
        q = q[::-1]
    d = unit(np.roll(q, -1, 0) - q)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    ends = [np.where((n*m).sum(1, keepdims=True) > .85, unit(n+m), n) for m in (np.roll(n, 1, 0), np.roll(n, -1, 0))]
    return q, n, ends


def facets(s, triangles, normal, mat):
    t = np.asarray(triangles, float)
    s.mesh.append((np.concatenate([t, np.broadcast_to(normal, t.shape)], -1), list(MATERIALS).index(mat)))


def plate(s, outline, depth, mat, at=O, u=X, v=Z, bevel=.025):
    """A flat outline in the plane (u, v), given thickness and a small bevel."""
    q, n, (start, end) = edges(outline)
    m = np.roll(n, 1, 0)
    inner = q - bevel*(n+m)/(1+(n*m).sum(1, keepdims=True)).clip(min=.3)
    u, v = unit(np.asarray(u, float)), unit(np.asarray(v, float))
    w, h = np.cross(u, v), depth/2

    def lift(points, height):
        return at + points[:, :1]*u + points[:, 1:]*v + height*w
    rings = [lift(inner, -h), lift(q, bevel-h), lift(q, h-bevel), lift(inner, h)]
    for low, high, tilt in zip(rings, rings[1:], (-1, 0, 1)):
        a, b = (unit(e[:, :1]*u + e[:, 1:]*v + tilt*w) for e in (start, end))
        for i in range(len(q)):
            j = (i+1) % len(q)
            s.surface(np.array([[low[i], low[j]], [high[i], high[j]]]), np.array([[a[i], b[i]], [a[i], b[i]]]), mat)
    fill = ears(inner)
    facets(s, rings[0][fill], -w, mat)
    facets(s, rings[3][fill], w, mat)


def sweep(s, path, profile, mat, up=Z):
    """A profile in (side, up) drawn along a path; `up` may change from point to point."""
    p = np.asarray(path, float)
    q, _, (start, end) = edges(profile)
    t = np.gradient(p, axis=0)
    closed = np.allclose(p[0], p[-1])
    if closed:
        t[0] = t[-1] = p[1] - p[-2]
    t = unit(t)
    a = unit(np.cross(t, np.broadcast_to(up, p.shape)))
    b = np.cross(a, t)
    for i in range(len(q)):
        pair = ((q[i], start[i]), (q[(i+1) % len(q)], end[i]))
        s.surface(np.stack([p + c[0]*a + c[1]*b for c, _ in pair], 1), np.stack([n[0]*a + n[1]*b for _, n in pair], 1), mat)
    fill = ears(q)
    for k, sign in () if closed else ((0, -1), (-1, 1)):
        facets(s, (p[k] + q[:, :1]*a[k] + q[:, 1:]*b[k])[fill], sign*t[k], mat)


def bar_profile(width, height, r=.03):
    """Rectangle with cut corners."""
    x, y = width/2, height/2
    return [(r-x, -y), (x-r, -y), (x, r-y), (x, y-r), (x-r, y), (r-x, y), (-x, y-r), (-x, r-y)]


def gutter_profile(radius, wall=.05, n=16):
    """Half pipe, open at the top."""
    a = np.linspace(pi, TAU, n)
    return [(radius*cos(t), radius*sin(t)) for t in a] + [((radius-wall)*cos(t), (radius-wall)*sin(t)) for t in a[::-1]]


def smooth(points, n=12):
    """Curve through the points (Catmull-Rom)."""
    p = np.asarray(points, float)
    q = np.concatenate([[2*p[0]-p[1]], p, [2*p[-1]-p[-2]]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    parts = [.5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t**2 + (3*b-a-3*c+d)*t**3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.concatenate(parts + [p[-1:]])


def lathe(s, p, profile, mat, axis=Z, n=40):
    """Turned body from (radius, height) pairs."""
    u, v, w = basis(axis)
    r, h = smooth(profile, 6).T
    dr, dh = np.gradient(r)[:, None, None], np.gradient(h)[:, None, None]
    a = np.linspace(0, TAU, n+1)[None, :, None]
    radial = u*np.cos(a) + v*np.sin(a)
    s.surface(p + r[:, None, None]*radial + h[:, None, None]*w, unit(dh*radial - dr*w), mat)


@edition(845, "url:https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference", "SAME EVERY RUN",
         "Five copper strands leave one brass ball and wander along different paths, but behind a jade plate they become "
         "straight silver rails that carry five identical beads in one level row.",
         -30, 35, "ice")
def same_every_run(s):
    level = .5*Z
    s.box(1.13*X - .06*Z, (2.75, 2.75, .12), 'ink')
    s.box(level, (.2, 2.6, 1.05), 'jade')
    s.box(2.35*X + .28*Z, (.2, 2.6, .6), 'ink')
    s.ball(-2.85*X + level, .4, 'brass')
    for i in range(5):
        y = (i-2)*.48
        turns, phase, size = ((1.3, 2.1, .95), (2.2, 5.0, .7), (1.7, .6, .95), (2.4, 3.6, .7), (1.5, 4.4, 1.0))[i]

        def strand(t):
            loose = 6.75*t*(1-t)**2*size
            a = TAU*turns*t + phase
            return (-2.85 + 2.85*t + .3*loose*sin(a*1.3))*X + (y*t*t*(3-2*t) + loose*sin(a))*Y + (.5 + .72*loose*cos(a))*Z
        s.curve(strand, .06, 'bronze', 140)
        s.bar(y*Y + level, y*Y + level + 2.3*X, .055, 'silver')
        s.ring(.12*X + y*Y + level, .1, .035, 'gold', X)
        s.ball(1.5*X + y*Y + level, .16, 'mint')


@edition(846, "url:https://learn.chatgpt.com/docs/build-skills", "FOLD OUT SKILLS",
         "A blue pocket tool has a blade, a saw, a driver, a corkscrew and a small lens folded out at different angles: one "
         "handle that gains an ability with every part that opens.",
         24, 13, "lapis")
def fold_out_skills(s):
    a = np.linspace(-pi/2, pi/2, 17)
    ends = 1.05
    shape = [(ends + .42*cos(t), .42*sin(t)) for t in a] + [(-ends - .42*cos(t), -.42*sin(t)) for t in a]
    for y in (-.25, .25):
        plate(s, shape, .16, 'lapis', y*Y, bevel=.05)
        plate(s, [(x*1.02, z*1.04) for x, z in shape], .04, 'silver', .62*y*Y, bevel=.01)
    for x in (-ends, 0, ends):
        s.disc(x*X, .1, .72, 'gold', Y)

    def part(outline, pivot, degrees, y, mat='silver', depth=.08):
        t = np.radians(degrees)
        u = cos(t)*X + sin(t)*Z
        plate(s, outline, depth, mat, pivot*X + y*Y, u, np.cross(u, Y), .035)
        return pivot*X + y*Y, u
    edge = [tuple(p) for p in smooth([(.3, -.2), (1.0, -.21), (1.55, -.12), (1.95, .13)], 10)]
    p, u = part([(-.13, -.12), (.18, -.13)] + edge + [(1.6, .19), (.3, .19), (-.13, .13)], ends, 55, -.05)
    s.bar(p + .55*u + .08*np.cross(u, Y) - .04*Y, p + 1.5*u + .08*np.cross(u, Y) - .04*Y, .02, 'carbon')
    teeth = [q for i in range(10) for q in ((.42 + .125*i, -.17), (.5 + .125*i, -.05))]
    part([(-.13, -.1), (.36, -.1)] + teeth + [(1.72, -.1), (1.72, .15), (-.13, .13)], -ends, 118, -.05)
    part([(-.13, -.11), (.75, -.11), (.95, -.2), (1.25, -.2), (1.25, .2), (.95, .2), (.75, .11), (-.13, .11)], ends, 6, .05)
    p, u = part([(-.13, -.08), (.75, -.08), (.75, .08), (-.13, .08)], -ends, 174, .05)
    s.ring(p + 1.1*u, .36, .06, 'gold', Y)
    s.disc(p + 1.1*u, .34, .04, 'ice', Y)
    s.bar(-.42*Z, -.7*Z, .06, 'silver')
    s.curve(lambda t: .17*sin(5*TAU*t)*(1 - .5*t**6)*X + .17*cos(5*TAU*t)*(1 - .5*t**6)*Y - (.68 + 1.05*t)*Z, .045, 'silver', 160)


@edition(847, "url:https://docs.zizmor.sh/audits", "LOADING GAUGE",
         "A small train rolls through a gold gauge arch: the jade wagon has cleared it, but the next one carries a coral load "
         "too wide for the opening and stops below a glowing lamp.",
         38, 27, "ember")
def loading_gauge(s):
    for y in (-.32, .32):
        sweep(s, [-2.3*X + y*Y, 2.4*X + y*Y], bar_profile(.07, .1, .015), 'silver')
    for i in range(16):
        s.box((-2.2 + .3*i)*X - .09*Z, (.14, 1.1, .08), 'carbon', edge=.02)

    def wagon(x):
        s.box(x*X + .3*Z, (1.15, .78, .1), 'ink', edge=.03)
        for dx in (-.35, .35):
            for y in (-.32, .32):
                s.disc((x+dx)*X + y*Y + .18*Z, .14, .09, 'brass', Y)
    loaf = [(-.34, 0), (.34, 0)] + [(.34*cos(t), .5 + .28*sin(t)) for t in np.linspace(0, pi, 20)]
    for x, mat in ((1.65, 'jade'), (-1.55, 'cream')):
        wagon(x)
        plate(s, loaf, 1.0, mat, x*X + .36*Z, Y, Z, .04)
    wagon(.08)
    s.box(.08*X + .84*Z, (.92, 1.24, .92), 'coral', (0, 0, 9))
    gate = .85
    for y in (-.6, .6):
        s.bar(gate*X + y*Y - .12*Z, gate*X + y*Y + .82*Z, .06, 'gold')
        s.box(gate*X + y*Y - .1*Z, (.3, .24, .16), 'ink')
    s.ring(gate*X + .82*Z, .6, .06, 'gold', X, (90, 270))
    s.bar(gate*X + 1.42*Z, gate*X + 1.6*Z, .05, 'gold')
    s.ball(gate*X + 1.7*Z, .14, 'ember')


@edition(849, "url:https://boofcv.org/index.php?title=Performance:QrCode", "FINDER DERBY",
         "Four sleds shaped like the square corner marks of a code race down a dark ramp, and the coloured trail behind each "
         "one shows how far it has come toward the checkered finish line.",
         24, 32, "ice")
def finder_derby(s):
    foot, head = -1.7*Y + .06*Z, 1.4*Y + 2.0*Z
    down = unit(foot - head)
    out = np.cross(X, -down)
    tilt = (np.degrees(np.arctan2(1.94, 3.1)), 0, 0)
    plate(s, [(-1.7, -.12), (1.62, -.12), (1.62, 2.0), (1.4, 2.0), (-1.7, .06)], 3.7, 'ink', O, Y, Z, .03)

    def at(run, x, lift):
        return head + run*(foot-head) + x*X + lift*out
    for i, (run, mat) in enumerate(((.47, 'brass'), (.74, 'jade'), (.58, 'coral'), (.3, 'violet'))):
        x = (i-1.5)*.88
        s.box(at(run/2 + .02, x, .02), (.2, 3.65*(run-.04), .05), mat, tilt, .02)
        s.box(at(run, x, .08), (.76, .76, .14), mat, tilt, .04)
        s.box(at(run, x, .16), (.67, .67, .06), 'bone', tilt, .02)
        for k in (-.24, .24):
            s.box(at(run, x+k, .2), (.1, .58, .06), 'carbon', tilt, .015)
            s.box(at(run, x, .2) + k*down, (.58, .1, .06), 'carbon', tilt, .015)
        s.box(at(run, x, .2), (.26, .26, .06), 'carbon', tilt, .015)
    for i in range(5):
        s.bar(at(.02, (i-2)*.88, .01), at(.88, (i-2)*.88, .01), .03, 'silver')
    for i in range(24):
        for j in range(2):
            s.box(at(.915 + .04*j, (i-11.5)*.147, .01), (.147, .146, .04), 'bone' if (i+j) % 2 else 'carbon', tilt, .008)


@edition(850, "url:https://support.gs1.org/support/solutions/articles/43000734429-does-datamatrix-require-the-use-of-the-function-1-character-fnc1-",
         "LEADING DISC",
         "A winding row of dominoes starts with a tall gold disc, and another gold disc stands wherever one group ends and "
         "the next begins, however many tiles the group before it had.",
         -14, 38, "gold")
def leading_disc(s):
    path = smooth([(-2.5, -.75, 0), (-1.7, -1.0, 0), (-.9, -.2, 0), (0, .75, 0), (.95, .55, 0), (1.5, -.35, 0), (2.4, -.6, 0)], 40)
    sweep(s, path, bar_profile(1.05, .1), 'ink')
    steps = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    order = ['gold'] + ['jade']*3 + ['gold'] + ['cream']*7 + ['gold'] + ['lapis']*4
    spots = np.linspace(.28, steps[-1]-.25, len(order))
    for i, (d, mat) in enumerate(zip(spots, order)):
        p = np.array([np.interp(d, steps, path[:, k]) for k in range(3)])
        q = np.array([np.interp(d+.02, steps, path[:, k]) for k in range(3)])
        way = unit(q-p)
        if mat == 'gold':
            r = .62 if i == 0 else .5
            s.disc(p + (r+.04)*Z, r, .15, 'gold', way, hole=.36*r)
        else:
            s.box(p + .4*Z, (.13, .58, .7), mat, (0, 0, np.degrees(np.arctan2(way[1], way[0]))), .03)


@edition(851, "url:https://www.tdcommons.org/cgi/viewcontent.cgi?article=15401&context=dpubs_series", "LAMP ARCH",
         "Six lamps and one lens hang on a dark arch above a tilted label; three lamps burn and send thin rays to its bars "
         "while the others stay dark, because each one is set on its own.",
         -22, 23, "brass")
def lamp_arch(s):
    centre = .1*Z
    s.box(-.12*Z, (4.5, 1.15, .16), 'ink')
    out = np.array([cos(t)*X + sin(t)*Z for t in np.radians(np.linspace(-3, 183, 64))])
    sweep(s, centre + 1.95*out, bar_profile(.5, .1), 'ink', out)
    for y in (-.25, .25):
        s.tube(centre + 2.0*out + y*Y, .035, 'gold', normal=Y)
    lit = {1: .15, 2: .19, 5: .13}
    label = centre + .33*Z
    lean = np.radians(38)
    v = cos(lean)*Y + sin(lean)*Z
    out = np.cross(X, v)
    s.box(label - .16*Z + .1*Y, (.5, .3, .3), 'carbon')
    s.box(label, (1.5, 1.0, .08), 'bone', (38, 0, 0))
    for x, w in ((-.55, .12), (-.38, .05), (-.24, .09), (-.05, .16), (.12, .05), (.27, .12), (.44, .05), (.56, .08)):
        s.box(label + x*X + .05*v + .045*out, (w, .7, .03), 'carbon', (38, 0, 0), .01)
    for i, t in enumerate(np.radians(np.linspace(18, 162, 7))):
        d = cos(t)*X + sin(t)*Z
        if i == 3:
            s.disc(centre + 1.72*d, .3, .3, 'silver', d)
            s.disc(centre + 1.5*d, .24, .24, 'carbon', d, hole=.15)
            s.ball(centre + 1.5*d, .16, 'ice')
            continue
        s.disc(centre + 1.8*d, .2, .24, 'brass', d)
        s.ball(centre + 1.66*d, lit.get(i, .15), 'ember' if i in lit else 'carbon')
        if i in lit:
            for k in (-.38, -.05, .27):
                s.bar(centre + 1.62*d, label + k*X + .05*out, .009, 'ember')


@edition(852, "url:https://docs.zebra.com/us/en/printers/software/zpl-pg/c-zpl-zpl-commands/r-zpl-gf.html", "PIXEL SLIDE",
         "Loose dark cubes drop into the brass hopper of a jade printer, and a pale label slides out in front with the same "
         "kind of cubes set in rows as the picture of an umbrella.",
         40, 33, "jade")
def pixel_slide(s):
    crown = [(.45 + .3*cos(t), .95 + .3*sin(t)) for t in np.linspace(0, pi/2, 10)]
    plate(s, [(-.6, 0), (.75, 0)] + crown + [(-.25, 1.25), (-.6, .82)], 2.5, 'jade', O, Y, Z, .05)
    s.box(-.62*Y + .56*Z, (1.95, .12, .2), 'carbon')
    s.bar(-.95*X - .72*Y + .72*Z, .95*X - .72*Y + .72*Z, .09, 'silver')
    path = smooth([(0, -.5, .52), (0, -.95, .5), (0, -1.45, .24), (0, -1.95, -.1), (0, -2.5, -.3), (0, -3.25, -.34)], 24)
    sweep(s, path, bar_profile(1.85, .05, .01), 'bone')
    steps = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    umbrella = ("....#....", "..#####..", ".#######.", "#########", "#..#.#..#", "....#....", "....#....", "....#.#..", "....###..")
    cell = .19
    for row, line in enumerate(umbrella):
        d = steps[-1] - .28 - (len(umbrella)-1-row)*cell
        p, q = (np.array([np.interp(e, steps, path[:, k]) for k in range(3)]) for e in (d, d+.02))
        way = unit(q-p)
        lean = np.degrees(np.arctan2(-way[2], -way[1]))
        for col, mark in enumerate(line):
            if mark == '#':
                s.box(p + (col-4)*cell*X - .06*np.cross(X, way), (.17, .17, .08), 'carbon', (lean, 0, 0), .02)

    def square(half, z):
        return [np.array([x*half, .15 + .62*y*half, z]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top, low = square(.9, 1.9), square(.42, 1.2)
    for i in range(4):
        j = (i+1) % 4
        wall = np.array([[low[i], low[j]], [top[i], top[j]]])
        n = unit(np.cross(low[j]-low[i], top[i]-low[i]))
        s.surface(wall, np.tile(n, (2, 2, 1)), 'brass')
        s.surface(wall - .05*n, np.tile(-n, (2, 2, 1)), 'brass')
        s.bar(top[i], top[j], .04, 'gold')
    rng = np.random.default_rng(7)
    for spot in ((-.4, .1, 1.76), (.05, 0, 1.8), (.45, .15, 1.76), (-.12, .3, 1.8), (.25, .36, 1.82), (-.5, .36, 1.78),
                 (.1, .15, 2.0), (-.22, .15, 1.98), (.45, .3, 1.95), (-.05, .2, 2.38), (.22, .2, 2.62)):
        s.box(np.array(spot), (.21, .21, .21), 'carbon', tuple(rng.uniform(-40, 40, 3)), .025)


@edition(853, "url:https://pmc.ncbi.nlm.nih.gov/articles/PMC2859730", "BARCODE BRIDGE",
         "A suspension bridge has a deck of unequal dark and pale planks, and a thin hanger drops from its smooth gold "
         "cables to every edge between two planks, tying a blurred curve to exact bars.",
         -31, 34, "gold")
def barcode_bridge(s):
    widths = np.array([3, 1, 1, 2, 1, 3, 2, 1, 1, 1, 4, 1, 2, 1, 1, 3, 1, 2, 2, 1, 1, 2, 3], float)
    cuts = np.concatenate([[0], np.cumsum(widths)])/widths.sum()*4.8 - 2.4
    tower = 1.4

    def cable(x):
        if abs(x) < tower:
            return .3 + 1.1*(x/tower)**2
        k = (abs(x)-tower)/(2.4-tower)
        return 1.4 - 1.28*k - .18*sin(pi*k)
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        s.box((a+b)/2*X, (b-a-.012, 1.32, .16), 'bone' if i % 2 else 'ink', edge=.025)
    for y in (-.76, .76):
        s.tube([x*X + y*Y + cable(x)*Z for x in np.linspace(-2.4, 2.4, 161)], .045, 'gold')
        s.bar(-2.4*X + y*Y, 2.4*X + y*Y, .05, 'brass')
        for x in cuts[1:-1]:
            s.bar(x*X + y*Y, x*X + y*Y + cable(x)*Z, .014, 'silver')
        for x in (-tower, tower):
            s.box(x*X + y*Y + .4*Z, (.17, .17, 2.1), 'jade')
            s.box(x*X + y*Y - .7*Z, (.42, .42, .2), 'ink')
            s.ball(x*X + y*Y + 1.5*Z, .1, 'gold')
    for x in (-tower, tower):
        s.box(x*X + 1.27*Z, (.13, 1.5, .13), 'jade')
        s.box(x*X - .28*Z, (.13, 1.5, .13), 'jade')


@edition(854, "url:https://essay.utwente.nl/fileshare/file/88947/Svarnovics_MA_EEMCS.pdf", "FACADE GONDOLA",
         "A jade gondola hangs by two cables before a pale building: above it the dark square panels are whole again and the "
         "newest one still glows, below it they are rusty, crooked and partly fallen to the pavement.",
         36, 14, "rust")
def facade_gondola(s):
    foot, lean, cell = -1.4*Z, np.radians(15), .27
    v = sin(lean)*Y + cos(lean)*Z
    out = np.cross(X, v)
    rows, columns, tall = 10, 13, 2.75
    s.box(foot - .1*Z + .02*Y, (3.95, 2.62, .2), 'ink')
    plate(s, [(0, 0), (1.25, 0), (1.25, tall*cos(lean)), (tall*sin(lean), tall*cos(lean))], 3.62, 'bone', foot, Y, Z, .03)
    s.box(foot + 1.0*Y + (tall*cos(lean) + .06)*Z, (3.74, .74, .12), 'silver', edge=.03)
    rng = np.random.default_rng(11)
    marks = rng.random((rows, columns)) < .5
    marks[:, 0] = marks[-1] = True
    marks[4, 7] = True
    marks[0], marks[:-1, -1] = [c % 2 == 0 for c in range(columns)], [r % 2 == 1 for r in range(rows-1)]
    for r in range(rows):
        for c in range(columns):
            p = foot + (c - (columns-1)/2)*cell*X + (tall - .05 - (r+.5)*cell)*v
            if marks[r, c] and r < 7:
                s.box(p, (.255, .255, .12), 'mint' if (r, c) == (4, 7) else 'carbon', (75, 0, 0), .015)
            elif marks[r, c] and rng.random() < .75:
                a, b = rng.uniform(.13, .24, 2)
                s.box(p + rng.uniform(-.03, .03)*X, (a, b, .1), 'rust' if rng.random() < .75 else 'carbon', (75, rng.uniform(-28, 28), 0), .02)
    for x, z, w in ((-1.05, .74, .5), (.5, .8, -.42), (1.5, .7, .3)):
        s.chain([foot + (x + k*w*.2 + (.07 if k % 2 else -.05))*X + (z - .15*k)*v + .01*out for k in range(6)], .018, 'carbon')
    for x, y, size, turn, mat in ((-1.5, -.65, .24, 20, 'rust'), (-1.12, -1.0, .2, 55, 'carbon'), (-.45, -.62, .22, 35, 'rust'),
                                  (.35, -1.0, .24, 10, 'rust'), (1.0, -.65, .2, 62, 'carbon'), (1.55, -1.0, .22, 28, 'rust')):
        s.box(foot + x*X + y*Y + .07*Z, (size, size, .13), mat, (0, 8, turn), .02)
    floor, half = foot - .3*Y + .86*Z, 1.0
    s.box(floor, (2*half, .5, .08), 'gold')
    for y in (-.24, .24):
        s.box(floor + y*Y + .15*Z, (2*half, .06, .3), 'jade', edge=.02)
        s.bar(floor + y*Y + .46*Z - half*X, floor + y*Y + .46*Z + half*X, .03, 'gold')
    for x in (-half, half):
        s.box(floor + x*X + .15*Z, (.06, .5, .3), 'jade', edge=.02)
        s.bar(floor + x*X + .46*Z - .24*Y, floor + x*X + .46*Z + .24*Y, .03, 'gold')
        for y in (-.24, .24):
            s.bar(floor + x*X + y*Y, floor + x*X + y*Y + .46*Z, .03, 'gold')
        roof = foot + x*X + tall*cos(lean)*Z
        head = foot + x*X - .3*Y + 3.05*Z
        s.bar(roof + .95*Y, roof + .95*Y + (head - roof)[2]*Z, .06, 'brass')
        s.bar(head + 1.55*Y, head, .06, 'brass')
        s.disc(head, .14, .08, 'gold', X)
        s.bar(head, floor + x*X + .46*Z, .02, 'silver')
    for x, z, turn in ((-.7, .2, 12), (-.4, .2, 40), (-.55, .42, 70), (.2, .2, 25)):
        s.box(floor + x*X + z*Z, (.25, .25, .25), 'carbon', (0, 0, turn), .02)


@edition(855, "url:https://pmc.ncbi.nlm.nih.gov/articles/PMC12192636", "SHARPENING FRAME",
         "A slanted board of large soft blocks hides a pattern, and a gold frame sliding along two rails turns the part inside "
         "it into small crisp cells that show a clear square mark.",
         25, 27, "ice")
def sharpening_frame(s):
    size, fine = .62, .62/3
    lean = 52
    v = cos(np.radians(lean))*Y + sin(np.radians(lean))*Z
    out = np.cross(X, v)
    tilt = (lean, 0, 0)
    tones = ((2, 1, 2, 0, 0, 0, 1), (0, 2, 1, 0, 0, 0, 2), (1, 0, 2, 0, 0, 0, 1), (2, 1, 0, 1, 2, 0, 2))
    s.box(-.3*out, (4.7, 2.75, .12), 'carbon', tilt)
    for r, line in enumerate(tones):
        for c, tone in enumerate(line):
            if r == 3 or not 3 <= c < 6:
                s.box((c-3)*size*X + (1.5-r)*size*v, (.6, .6, .5), ('ink', 'silver', 'bone')[tone], tilt, .17)
    middle = size*X + .5*size*v + .3*out
    for i in range(9):
        for j in range(9):
            a, b = abs(i-4), abs(j-4)
            dark = max(a, b) == 3 or max(a, b) <= 1
            s.box(middle + (i-4)*fine*X + (j-4)*fine*v, (.2, .2, .2), 'carbon' if dark else 'bone', tilt, .015)
    for k in (-.99, .99):
        s.box(middle + k*X + .06*out, (.1, 2.08, .3), 'gold', tilt, .03)
        s.box(middle + k*v + .06*out, (2.08, .1, .3), 'gold', tilt, .03)
    lift = .36*out
    for k in (-1.52, 1.52):
        s.bar(-2.3*X + k*v + lift, 2.3*X + k*v + lift, .05, 'silver')
        for x in (-2.22, 2.22):
            s.bar(x*X + .87*k*v - .2*out, x*X + k*v + lift, .05, 'bronze')
    for k in (-.6, .6):
        s.bar(middle + k*X + 1.02*v + .06*out, middle[0]*X + k*X + 1.52*v + lift, .045, 'gold')
        s.bar(middle + k*X - 1.02*v + .06*out, middle[0]*X + k*X - 1.52*v + lift, .045, 'gold')
        for z in (-1.52, 1.52):
            s.disc(middle[0]*X + k*X + z*v + lift, .1, .22, 'gold', X)


@edition(856, "github:lindell/jsbarcode", "TOASTED BARS",
         "A pale blue toaster throws up two slices at once, and both come out browned with the same crisp row of thick and thin bars: "
         "one small library that serves the browser and the server alike.",
         28, 19, "ice")
def toasted_bars(s):
    turn = np.linspace(0, pi/2, 14)
    shell = [(-1.5, 0), (1.5, 0)] + [(.95 + .55*cos(t), .95 + .55*sin(t)) for t in turn]
    shell += [(-.95 - .55*sin(t), .95 + .55*cos(t)) for t in turn]
    plate(s, shell, 1.5, 'ice', bevel=.12)
    s.box(.06*Z, (3.1, 1.6, .16), 'silver')
    for x in (-1.2, 1.2):
        for y in (-.55, .55):
            s.disc(x*X + y*Y - .08*Z, .14, .14, 'ink')
    half = [tuple(p) for p in smooth([(.7, 0), (.7, .5), (.72, .86), (.84, 1.1), (.76, 1.36), (.46, 1.47), (0, 1.46)], 8)]
    loaf = half + [(-x, z) for x, z in half[-2::-1]]
    bars = ((-.52, .06), (-.38, .14), (-.22, .06), (-.08, .06), (.09, .18), (.27, .06), (.42, .14), (.55, .06))
    for y, lift, lean in ((-.34, .62, .07), (.34, 1.42, -.16)):
        u, v = cos(lean)*X + sin(lean)*Z, -sin(lean)*X + cos(lean)*Z
        foot = y*Y + lift*Z - .63*lean*X
        s.box(y*Y + 1.5*Z, (1.86, .4, .05), 'carbon', edge=.02)
        plate(s, loaf, .24, 'rust', foot, u, v, .04)
        plate(s, [(.88*x, .1 + .87*z) for x, z in loaf], .28, 'cream', foot, u, v, .02)
        for x, w in bars:
            plate(s, [(x - w/2, .32), (x + w/2, .32), (x + w/2, 1.16), (x - w/2, 1.16)], .32, 'carbon', foot, u, v, .01)
    s.box(1.51*X + .8*Z, (.03, .12, .95), 'ink', edge=.01)
    s.box(1.7*X + 1.08*Z, (.36, .56, .18), 'coral')
    s.disc(1.05*X - .76*Y + .42*Z, .17, .12, 'gold', Y)


@edition(857, "github:arisk/aidc", "FUNICULAR",
         "Two stepped cars share one cable over a gold wheel at the top of a steep twin track: the jade car marked with bars "
         "climbs while the brass car marked with round dots comes down.",
         -22, 22, "gold")
def funicular(s):
    low, high = -2.2*X, 1.75*X + 2.15*Z
    way = unit(high-low)
    up = np.cross(Y, way)
    up = up if up[2] > 0 else -up
    lean = -np.degrees(np.arctan2(way[2], way[0]))
    for lane in (-.55, .55):
        for y in (-.24, .24):
            s.bar(low + (lane+y)*Y, high + (lane+y)*Y, .045, 'silver')
    for d in np.arange(.1, np.linalg.norm(high-low), .28):
        s.box(low + d*way - .07*up, (.1, 1.95, .07), 'carbon', (0, lean, 0), .02)
    for x in (-1.1, -.1, .9, 1.7):
        for y in (-.8, .8):
            s.bar(x*X + y*Y - .3*Z, x*X + y*Y + ((x+2.2)/3.95*2.15 - .12)*Z, .055, 'bronze')
    s.box(-.2*X - .36*Z, (4.6, 2.1, .14), 'ink')
    hub = high + .5*way + .2*up
    s.disc(hub, .6, .13, 'gold', up, hole=.42)
    s.disc(hub, .13, .34, 'brass', up)
    for d in orbit(5, .45, up):
        s.bar(hub, hub + d, .04, 'gold')
    for d, lane, mat in ((3.05, .55, 'jade'), (1.25, -.55, 'brass')):
        p = low + d*way + lane*Y
        s.bar(p + .6*way + .2*up, hub + lane/.55*.56*Y, .02, 'cream')
        s.box(p + .21*up, (1.62, .56, .14), 'ink', (0, lean, 0), .04)
        for along in (-.55, .55):
            for y in (-.24, .24):
                s.disc(p + along*way + y*Y + .13*up, .1, .07, 'silver', Y)
        for i in (-1, 0, 1):
            q = p + .47*i*way + .6*Z
            s.box(q, (.41, .62, .62), mat, edge=.05)
            s.box(q + .34*Z, (.47, .72, .07), 'bone', edge=.03)
            if mat == 'jade':
                for x, w in ((-.1, .06), (0, .03), (.09, .08)):
                    s.box(q + x*X - .31*Y + .02*Z, (w, .04, .36), 'bone', edge=.01)
            else:
                for x, z in ((-.09, .1), (.09, .1), (-.09, -.08), (.09, -.08)):
                    s.disc(q + x*X - .31*Y + z*Z, .06, .05, 'bone', Y)


@edition(858, "doi:10.18653/v1/d19-1131", "GUTTER BALL",
         "Ten white pins wait in a triangle at the end of a polished lane while a coral ball rolls past all of them in "
         "the side gutter, like a request that belongs to none of the known intents.",
         -38, 30, "coral")
def gutter_ball(s):
    s.box(.2*X - .08*Z, (3.8, 1.5, .16), 'brass')
    for y in (-.98, .98):
        sweep(s, [-1.7*X + y*Y + .02*Z, 2.1*X + y*Y + .02*Z], gutter_profile(.24, .05), 'ink')
    pin = [(0, 0), (.08, .004), (.097, .054), (.135, .17), (.173, .335), (.153, .5), (.103, .65), (.071, .77),
           (.073, .86), (.092, .96), (.086, 1.04), (.049, 1.09), (0, 1.11)]
    for row in range(4):
        for k in range(row+1):
            p = (.88 + .34*row)*X + (k-row/2)*.37*Y
            lathe(s, p, pin, 'bone')
            for z in (.73, .82):
                s.ring(p + z*Z, .078, .015, 'red', Z)
    for i in range(5):
        p = (-.75 + .2*(2-abs(i-2)))*X + (i-2)*.27*Y
        plate(s, [(-.11, -.055), (.12, 0), (-.11, .055)], .02, 'ink', p + .005*Z, X, Y, .004)
    s.ball(1.3*X - .98*Y + .03*Z, .2, 'coral')


@edition(859, "url:https://aws.amazon.com/about-aws/whats-new/2026/09/postgresql-post-quantum-tls-key-exchange", "LATTICE TRUSS",
         "A bridge deck held up by a jade lattice truss runs from a pale gatehouse to a blue database drum, and one small cart "
         "carries two parcels across it together, a plain brass cube and a glowing mint ball.",
         30, 25, "jade")
def lattice_truss(s):
    s.box(-2.2*X - .3*Z, (.8, 1.2, 1.9), 'cream', edge=.08)
    door = [(-.36, 0), (.36, 0)] + [(.36*cos(t), .3 + .3*sin(t)) for t in np.linspace(0, pi, 14)]
    plate(s, door, .06, 'carbon', -1.8*X + .02*Z, Y, Z, .01)
    for i in range(4):
        s.disc(2.3*X + (-1 + .42*i)*Z, .72, .37, 'lapis')
        if i < 3:
            s.disc(2.3*X + (-.79 + .42*i)*Z, .64, .06, 'silver')
    xs = np.linspace(-1.8, 1.62, 8)
    low, high = -.76, -.04
    s.box(-.09*X + .04*Z, (3.6, .9, .1), 'ink')
    for y in (-.4, .4):
        for z in (low, high):
            s.bar(xs[0]*X + y*Y + z*Z, xs[-1]*X + y*Y + z*Z, .05, 'gold')
        for a, b in zip(xs, xs[1:]):
            s.bar(a*X + y*Y + low*Z, b*X + y*Y + high*Z, .035, 'jade')
            s.bar(a*X + y*Y + high*Z, b*X + y*Y + low*Z, .035, 'jade')
        s.bar(-1.75*X + .55*y*Y + .12*Z, 1.62*X + .55*y*Y + .12*Z, .03, 'silver')
    for x in xs:
        s.bar(x*X - .4*Y + low*Z, x*X + .4*Y + low*Z, .03, 'gold')
    cart = -.1*X
    s.box(cart + .33*Z, (1.1, .56, .08), 'bronze', edge=.03)
    for x in (-.36, .36):
        for y in (-.24, .24):
            s.disc(cart + x*X + y*Y + .24*Z, .11, .07, 'silver', Y)
    s.box(cart - .27*X + .57*Z, (.4, .4, .4), 'brass')
    s.ball(cart + .27*X + .59*Z, .22, 'mint')


@edition(860, "url:https://www.postgresql.org/docs/17/libpq-ssl.html", "CLOSING SLEEVES",
         "A gold cable runs over a small coral cradle, then through covers that reach further and further around it, until "
         "the last jade sleeve closes completely: the same line with rising protection.",
         -24, 29, "lapis")
def closing_sleeves(s):
    s.box(.05*X - .98*Z, (4.5, .95, .14), 'ink')
    s.bar(-2.3*X, 2.4*X, .11, 'gold')
    for i, (wrap, mat) in enumerate(((66, 'coral'), (130, 'coral'), (200, 'bronze'), (280, 'brass'), (360, 'jade'))):
        x = -1.5 + .84*i
        out = np.array([Y*cos(t) + Z*sin(t) for t in np.radians(np.linspace(-90-wrap/2, -90+wrap/2, 72))])
        sweep(s, x*X + .58*out, bar_profile(.68, .11), mat, out)
        s.bar(x*X - .95*Z, x*X - .6*Z, .08, 'silver')
    s.bar(-2.1*X - .95*Z, -2.1*X, .05, 'silver')


@edition(861, "url:https://www.postgresql.org/docs/18/libpq-pgservice.html", "ONE MAST BRIDGE",
         "Six separate deck blocks have no pillars: each hangs by its own pair of cables from the head of one leaning coral "
         "mast, as a single service name holds all the settings of a connection.",
         -28, 24, "coral")
def one_mast_bridge(s):
    head = -2.25*X + 1.95*Z
    s.box(-2.0*X - .87*Z, (1.6, 1.6, .54), 'ink')
    s.box(2.75*X - .87*Z, (.6, 1.6, .54), 'ink')
    sweep(s, [-1.45*X - .65*Z, head], bar_profile(.34, .4, .06), 'coral', X)
    s.disc(head, .18, .66, 'gold', Y)
    s.ball(head + .28*Z, .16, 'mint')
    for i, mat in enumerate(('jade', 'bone', 'lapis')*2):
        p = (-.85 + .61*i)*X - .72*Z
        s.box(p, (.55, 1.3, .2), mat, edge=.04)
        s.box(p + .1*Z, (.34, .07, .04), 'gold', edge=.015)
        for y in (-.56, .56):
            s.bar(head + .45*y*Y, p + y*Y + .1*Z, .022, 'silver')
            s.ball(p + y*Y + .11*Z, .05, 'gold')
    for y in (-.5, .5):
        s.bar(head + .45*y*Y, -2.65*X + y*Y - .61*Z, .035, 'gold')


@edition(862, "url:https://vitaly-t.github.io/pg-promise/formatting.html", "DROP IN LENSES",
         "An optician's trial frame offers two marked places: the jade lens already sits in its own, and the coral one slides down into "
         "the other. The frame never changes, only the values fitted into it do.",
         22, 16, "ice")
def drop_in_lenses(s):
    r = .84
    tab = [(-.13, .66), (.13, .66), (.13, 1.02), (.2, 1.1), (.2, 1.34), (.1, 1.44), (-.1, 1.44), (-.2, 1.34), (-.2, 1.1), (-.13, 1.02)]

    def lens(c, mat, lean):
        u, v = cos(lean)*X + sin(lean)*Z, -sin(lean)*X + cos(lean)*Z
        lathe(s, c, [(.68, 0), (.5, .13), (.26, .22), (0, .25)], 'ice', -Y)
        s.ring(c, .68, .065, mat, Y)
        plate(s, tab, .08, mat, c, u, v, .02)
        s.disc(c + 1.25*v, .07, .1, 'ink', Y)
    for e in (-1, 1):
        c = e*1.08*X + r*Z
        s.disc(c, r + .12, .16, 'gold', Y, hole=r - .1)
        for i in range(25):
            d = cos(pi + pi*i/24)*X + sin(pi + pi*i/24)*Z
            s.bar(c - .085*Y + (r - .06)*d, c - .085*Y + (r + .07*(i % 4 == 0))*d, .014, 'ink')
            if i in (3, 12, 21):
                s.ball(c - .1*Y + (r - .06)*d, .085, 'silver')
        hinge = c + e*(r + .1)*X + .2*Z
        s.disc(hinge - .02*Y, .13, .3, 'silver', X)
        temple = ((.1, 0, 0), (.16, .3, 0), (.14, 1.6, 0), (.1, 2.1, -.15), (.06, 2.4, -.6))
        s.tube(smooth([hinge + e*x*X + y*Y + z*Z for x, y, z in temple], 10), .07, 'gold')
    s.tube(smooth([x*X + z*Z for x, z in ((-.2, 1.05), (-.12, 1.32), (0, 1.4), (.12, 1.32), (.2, 1.05))], 8), .075, 'gold')
    lens(-1.08*X + r*Z - .17*Y, 'jade', 0)
    lens(1.2*X + (r + .72)*Z - .17*Y, 'coral', -.17)


@edition(863, "url:https://www.rfc-editor.org/info/rfc7748", "CURVED LADDER",
         "A gold rail and a jade rail joined by silver rungs bend into a closed oval and an open branch, while a straight "
         "coral chord cuts across them and is pinned at three glowing points.",
         -27, 20, "violet")
def curved_ladder(s):
    def bend(x):
        return .75*sqrt(max(0, x**3 - 3*x + 1))
    roots = (-1.8794, .3473, 1.5321)
    a = np.linspace(0, TAU, 91)
    xs = (roots[0]+roots[1])/2 - (roots[1]-roots[0])/2*np.cos(a)
    oval = [x*X + (bend(x) if t < pi else -bend(x))*Z for x, t in zip(xs, a)]
    k = np.linspace(-1, 1, 61)
    branch = [(roots[2] + .62*t*t)*X + (1 if t > 0 else -1)*bend(roots[2] + .62*t*t)*Z for t in k]
    for y, mat in ((-.27, 'gold'), (.27, 'jade')):
        s.tube([p + y*Y for p in oval], .07, mat, normal=Y)
        s.tube([p + y*Y for p in branch], .07, mat, normal=Y)
    for p in oval[:-1:6] + branch[::5]:
        s.bar(p - .27*Y, p + .27*Y, .035, 'silver')
    hits = [x*X - .36*Y + z*.75*Z for x, z in ((-1.8, -.7537), (.3, .356), (1.779, 1.137))]
    way = unit(hits[2] - hits[0])
    s.bar(hits[0] - .5*way, hits[2] + .5*way, .05, 'coral')
    for p in hits:
        s.ball(p, .13, 'star')
    s.box(.1*X - 1.5*Z, (4.6, 1.1, .14), 'ink')


@edition(864, "url:https://www.rfc-editor.org/info/rfc9964", "SIGNATURE TUNE",
         "One short tune is written down twice: as jade notes on five silver wires and as punched holes in a cream piano roll below; "
         "the same glowing step in both shows one signature in two notations.",
         17, 25, "jade")
def signature_tune(s):
    tune = ((-1.6, 1), (-1.0, 3), (-.35, 2), (.25, 4), (.95, 0), (1.55, 2))  # place along the wires, wire from below
    gap, low, staff, roll = .29, .72, .4*Y, -1.1*Y + .28*Z
    for i in range(5):
        s.bar(staff - 2.25*X + (low + gap*i)*Z, staff + 2.25*X + (low + gap*i)*Z, .03, 'silver')
    for x in (-2.25, 2.25):
        s.box(staff + x*X + .95*Z, (.2, .3, 2.0), 'ink')
        s.box(staff + x*X, (.6, .9, .16), 'ink')
        s.ball(staff + x*X + 2.08*Z, .16, 'gold')
    tops = []
    for i, (x, step) in enumerate(tune):
        head = staff + x*X + (low + gap*step)*Z
        tops.append(head + .15*X + (.95 if i % 2 else .85)*Z)
        s.ball(head, .185, 'mint' if i == 3 else 'jade')
        s.bar(head + .15*X, tops[-1], .04, 'mint' if i == 3 else 'jade')
        s.box(roll + x*X + (.25*step - .5)*Y + .03*Z, (.44, .19, .04), 'mint' if i == 3 else 'ink', edge=.015)
    for a, b in zip(tops[::2], tops[1::2]):
        s.bar(a, b, .085, 'jade')
    s.box(roll, (4.2, 1.5, .05), 'cream', edge=.02)
    for x in (-2.2, 2.2):
        s.disc(roll + x*X - .06*Z, .22, 1.5, 'cream', Y)
        for y in (-.8, .8):
            s.disc(roll + x*X + y*Y - .06*Z, .3, .1, 'gold', Y)


@edition(865, "url:https://www.w3.org/TR/owl2-profiles", "THREE PROFILES",
         "One thick cream billet is pushed into a dark die plate and leaves it as three slimmer rails, an arch, a toothed rod "
         "and a hexagon, each of its own length: one large language cut into three smaller profiles.",
         35, 24, "gold")
def three_profiles(s):
    s.box(.35*Y, (3.9, .5, 1.6), 'ink')
    s.disc(1.25*Y, .72, 1.4, 'cream', Y)
    bow = np.linspace(0, pi, 19)
    arch = [(.46*cos(t), .02 + .46*sin(t)) for t in bow] + [(-.46, -.42), (-.25, -.42)]
    arch += [(.25*cos(t), .02 + .25*sin(t)) for t in bow[::-1]] + [(.25, -.42), (.46, -.42)]
    teeth = [(r*cos(t), r*sin(t)) for i in range(8) for r, t in
             ((.32, (i-.3)*pi/4), (.48, (i-.2)*pi/4), (.48, (i+.2)*pi/4), (.32, (i+.3)*pi/4))]
    hexagon = [(.46*cos(t), .46*sin(t)) for t in np.arange(6)*pi/3]
    for x, outline, size, mat in ((-1.25, arch, 1.5, 'silver'), (0, teeth, 2.5, 'jade'), (1.25, hexagon, 1.0, 'brass')):
        plate(s, outline, size, mat, x*X + (.1-size/2)*Y, X, Z, .02)
        plate(s, outline, .06, 'cream', x*X + (.08-size)*Y, X, Z, .02)


@edition(866, "arxiv:2612.04426", "SAME RING TWICE",
         "On one optical bench light from a star reaches the same glowing ring by two paths, bent once by a small heavy gold "
         "lens and once by a wide jade sheet, so the ring alone cannot tell which is there.",
         -36, 20, "violet")
def same_ring_twice(s):
    floor = -1.35
    for y in (-.2, .2):
        s.bar(-2.6*X + y*Y + floor*Z, 2.6*X + y*Y + floor*Z, .06, 'silver')
    for x in (-2.4, 2.4):
        s.box(x*X + (floor-.12)*Z, (.35, .8, .14), 'ink')
    star, small, sheet = -2.3*X, -.75*X, .75*X
    s.ball(star, .2, 'star')
    s.bar(star - .2*Z, star + floor*Z, .05, 'silver')
    s.disc(2.2*X, 1.05, .1, 'ink', X)
    s.ring(2.14*X, .62, .05, 'mint', X)
    s.bar(2.2*X - 1.0*Z, 2.2*X + floor*Z, .07, 'silver')
    s.ball(small, .29, 'gold')
    s.ring(small, .52, .045, 'gold', X)
    for d in orbit(3, .52, X):
        s.bar(small, small + d, .03, 'gold')
    s.bar(small - .52*Z, small + floor*Z, .05, 'silver')
    s.disc(sheet, 1.0, .06, 'jade', X)
    s.ring(sheet, 1.02, .05, 'jade', X)
    s.bar(sheet - 1.0*Z, sheet + floor*Z, .05, 'silver')
    for d in orbit(4, 1, X, pi/4):
        s.chain([star, small + .52*d, 2.1*X + .62*d], .016, 'gold')
        s.chain([star, sheet + 1.06*d, 2.1*X + .62*d], .016, 'jade')


@edition(867, "doi:10.24963/kr.2026/19", "WHY NOT BRIDGE",
         "Two spans lead over blue water to a quay with a glowing beacon: the near one lies complete, but the far one is held up "
         "by a hanging coral weight, which shows why nothing arrives that way.",
         -24, 26, "lapis")
def why_not_bridge(s):
    s.box(-.95*Z, (4.8, 2.7, .14), 'lapis')
    for i, y in enumerate((-1.1, -.6, .1, .6, 1.05)):
        s.curve(lambda t: (-1.0 + 2.0*t)*X + (y + .06*sin(TAU*(2*t + .3*i)))*Y - .87*Z, .02, 'ice')
    for x in (-1.8, 1.8):
        s.box(x*X - .45*Z, (1.1, 2.4, .95), 'ink')
    n = 9
    for i in range(n):
        s.box((-1.15 + 2.3*i/(n-1))*X - .62*Y + .02*Z, (.25, .9, .1), 'cream', edge=.03)
    for y in (-1.04, -.2):
        s.bar(-1.3*X + y*Y - .06*Z, 1.3*X + y*Y - .06*Z, .045, 'brass')
    hinge = -1.25*X + .6*Y + .06*Z
    t = np.radians(48)
    way = cos(t)*X + sin(t)*Z
    for i in range(n):
        s.box(hinge + (.15 + 2.3*i/(n-1))*way, (.25, .9, .1), 'silver', (0, -48, 0), .03)
    for y in (-.42, .42):
        s.bar(hinge + y*Y, hinge + y*Y + 2.6*way, .045, 'brass')
        s.box(-1.45*X + (.6+1.35*y)*Y + 1.0*Z, (.13, .13, 2.0), 'jade')
    s.box(-1.45*X + .6*Y + 1.98*Z, (.16, 1.4, .16), 'jade')
    s.disc(-1.45*X + .6*Y + 2.12*Z, .16, .1, 'gold', Y)
    s.bar(-1.45*X + .6*Y + 2.28*Z, hinge + 2.2*way, .022, 'gold')
    s.bar(-1.61*X + .6*Y + 2.12*Z, -1.98*X + .6*Y + 1.3*Z, .022, 'gold')
    s.box(-1.98*X + .6*Y + .98*Z, (.5, .5, .62), 'coral')
    s.disc(1.8*X - .62*Y + .1*Z, .42, .16, 'gold')
    s.ball(1.8*X - .62*Y + .42*Z, .24, 'ember')


@edition(868, "github:eyereasoner/eyeleng", "RULE LOOP",
         "A twin-rail track makes one tall loop: three linked beads roll in on the left, and on the right the same three leave "
         "with a second group whose middle bead glows, a new fact made by the pass.",
         -22, 21, "violet")
def rule_loop(s):
    radius, shift, centre = 1.25, .42, -.7
    path, ups = [], []
    for x in np.linspace(-2.9, centre-.05, 40):
        path.append(x*X + shift*Y)
        ups.append(Z)
    for a in np.linspace(0, TAU, 90):
        path.append((centre + radius*sin(a))*X + shift*(1 - a/pi)*Y + radius*(1-cos(a))*Z)
        ups.append(-sin(a)*X + cos(a)*Z)
    for x in np.linspace(centre+.05, 2.45, 50):
        path.append(x*X - shift*Y)
        ups.append(Z)
    path, ups = np.array(path), np.array(ups)
    side = unit(np.cross(np.gradient(path, axis=0), ups))
    for k in (-.2, .2):
        s.tube(path + k*side, .048, 'silver', normal=Y)
    s.tube(path - .18*ups, .085, 'lapis', normal=Y)
    steps = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    for d in np.arange(.1, steps[-1], .25):
        k = np.abs(steps-d).argmin()
        s.chain([path[k] - .2*side[k], path[k] - .18*ups[k], path[k] + .2*side[k]], .032, 'bronze')
    for x, y, mats in ((-2.72, shift, ('jade', 'gold', 'coral')), (.12, -shift, ('jade', 'mint', 'coral')),
                       (1.42, -shift, ('jade', 'gold', 'coral'))):
        spots = [(x + .42*i)*X + y*Y + .21*Z for i in range(3)]
        s.chain(spots, .05, 'cream')
        for p, mat in zip(spots, mats):
            s.ball(p, .195, mat)
    s.box(-.22*X - .43*Z, (5.6, 1.6, .14), 'ink')
    for x, y in ((-2.6, shift), (-1.6, shift), (.3, -shift), (1.3, -shift), (2.25, -shift)):
        s.bar(x*X + y*Y - .4*Z, x*X + y*Y - .2*Z, .07, 'silver')

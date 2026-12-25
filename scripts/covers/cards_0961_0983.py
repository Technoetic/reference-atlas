"""Card scenes #961 to #983: small landscapes of ridges, channels, terraces and islands.

The studio parts are joined by a few land forms built on Studio.surface. The scenes are
conceptual illustrations of the named subjects, not maps, code symbols or measured plots.
"""
from math import cos, pi, sin

import numpy as np

from art_studio import rotation
from covers import TAU, X, Y, Z, edition, orbit, unit


# ---------------------------------------------------------------- land forms

def shore(x, y, rx, ry, capes=(), turn=0., power=2., n=144):
    """Closed outline of an island: an oval with (count, size, phase) capes; more power squares it."""
    a = np.linspace(0, TAU, n + 1)
    r = (abs(np.cos(a)) ** power + abs(np.sin(a)) ** power) ** (-1 / power)
    r = r * (1 + sum(size * np.cos(count * a + phase) for count, size, phase in capes))
    u, v = rx * r * np.cos(a), ry * r * np.sin(a)
    return np.stack((x + u * cos(turn) - v * sin(turn), y + u * sin(turn) + v * cos(turn)), -1)


def mesa(s, rim, low, high, mat, lip=.05, flare=0.):
    """A flat-topped slab of land inside a closed outline; flare widens its foot."""
    step = np.roll(rim[:-1], -1, 0) - np.roll(rim[:-1], 1, 0)
    out = unit(np.stack((step[:, 1], -step[:, 0]), -1))
    out, one = np.concatenate((out, out[:1])), np.ones(len(rim))
    lip = min(lip, (high - low) * .45)
    rows = [(None, high, 0, 1)]
    rows += [(-lip * (1 - sin(a)), high - lip * (1 - cos(a)), sin(a), cos(a)) for a in np.linspace(0, pi / 2, 6)]
    rows += [(flare, low, 1, flare / (high - low))]
    xyz, normal = [], []
    for shift, z, side, up in rows:
        plan = np.broadcast_to(rim[:-1].mean(0), rim.shape) if shift is None else rim + out * shift
        xyz.append(np.column_stack((plan, z * one)))
        normal.append(np.column_stack((out * side, up * one)))
    s.surface(np.stack(xyz), unit(np.stack(normal)), mat)


def ground(s, x, y, height, mat):
    """The surface z = height(x, y) over a grid of plan points."""
    e = .003
    gx = (height(x + e, y) - height(x - e, y)) / (2 * e)
    gy = (height(x, y + e) - height(x, y - e)) / (2 * e)
    s.surface(np.stack((x, y, height(x, y)), -1), unit(np.stack((-gx, -gy, np.ones_like(x)), -1)), mat)


def cliff(s, x, y, top, low, mat):
    """A wall under the edge of the ground, walked counterclockwise, straight down to low."""
    t = np.gradient(np.stack((x, y), -1), axis=0)
    n = unit(np.stack((t[:, 1], -t[:, 0], 0 * x), -1))
    foot = np.stack((x, y, np.full(len(x), float(low))), -1)
    s.surface(np.stack((np.stack((x, y, top), -1), foot)), np.stack((n, n)), mat)


def patch(s, x, y, height, low, mat, side=None):
    """Ground over any four-sided grid, closed by four walls."""
    ground(s, x, y, height, mat)
    every, back = slice(None), slice(None, None, -1)
    for edge in ((0, every), (every, -1), (-1, back), (back, 0)):
        cliff(s, x[edge], y[edge], height(x[edge], y[edge]), low, side or mat)


def relief(s, height, wide, deep, low, mat, side=None, fine=(170, 110)):
    """A straight cut block of land."""
    patch(s, *np.meshgrid(np.linspace(*wide, fine[0]), np.linspace(*deep, fine[1])), height, low, mat, side)


def stream(s, path, width, height, low, mat, fine=40):
    """Ground that follows a line in plan with the same width all along."""
    path = np.asarray(path, float)
    t = unit(np.gradient(path, axis=0))
    off = np.linspace(-width / 2, width / 2, fine)[:, None]
    patch(s, path[:, 0] - off * t[:, 1], path[:, 1] + off * t[:, 0], height, low, mat)


def isle(s, rim, height, low, mat, side=None, rings=60):
    """Ground inside a closed outline, with a cliff all round."""
    mid, f = rim[:-1].mean(0), np.linspace(0, 1, rings)[:, None]
    ground(s, *(mid[k] + f * (rim[:, k] - mid[k]) for k in (0, 1)), height, mat)
    cliff(s, rim[:, 0], rim[:, 1], height(rim[:, 0], rim[:, 1]), low, side or mat)


def waves(level, size=.016, k=6.5):
    """Water with long bent crests."""
    return lambda x, y: (level + size * np.sin(k * (y + .3 * x) + 1.4 * np.sin(1.3 * x + .5))
                         + .6 * size * np.sin(1.8 * k * (y - .2 * x) + 1.8 * np.sin(1.7 * x)))


def away(x, y, path):
    """Distance in plan from every point to a line of points."""
    near = np.full(np.shape(x), 99.)
    for (ax, ay), (bx, by) in zip(path[:-1], path[1:]):
        ux, uy = bx - ax, by - ay
        t = np.clip(((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy + 1e-12), 0, 1)
        near = np.minimum(near, np.hypot(x - ax - t * ux, y - ay - t * uy))
    return near


def smooth(t):
    """Ease from 0 to 1 while t runs from 0 to 1."""
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def frame(path, side):
    """Points of a line with their directions ahead, to the side and up."""
    path = np.asarray(path, float)
    ahead = unit(np.gradient(path, axis=0))
    side = unit(np.cross(ahead, Z)) if side is None else np.broadcast_to(unit(np.asarray(side, float)), path.shape)
    return path, ahead, side, unit(np.cross(side, ahead))


def band(s, path, width, height, mat, side=None, lip=.035):
    """A rounded strip swept along the points in the middle of its section, with closed ends."""
    path, ahead, side, up = frame(path, side)
    lip = min(lip, width * .45, height * .45)
    a = np.concatenate([np.linspace(k, k + 1, 5) * pi / 2 for k in range(4)] + [[0]])[:, None, None]
    i = np.array([1] * 5 + [-1] * 10 + [1] * 6)[:, None, None]
    j = np.array([1] * 10 + [-1] * 10 + [1])[:, None, None]
    normal = np.cos(a) * side + np.sin(a) * up
    xyz = path + i * (width / 2 - lip) * side + j * (height / 2 - lip) * up + lip * normal
    s.surface(xyz, normal, mat)
    for end, sign in ((0, -1), (-1, 1)):
        cap = np.stack((np.broadcast_to(path[end], xyz[:, end].shape), xyz[:, end]))
        s.surface(cap, np.broadcast_to(sign * np.cross(up[end], side[end]), cap.shape), mat)


def gutter(s, path, r, mat, wall=.05, side=None):
    """An open half-round channel along the points of its centre line."""
    path, _, side, up = frame(path, side)
    a = np.linspace(0, -pi, 17)
    ang = np.concatenate((a, a[::-1], [0]))[:, None, None]
    sign = np.array([1] * 17 + [-1] * 17 + [1])[:, None, None]
    ray = np.cos(ang) * side + np.sin(ang) * up
    s.surface(path + np.where(sign > 0, r + wall, r) * ray, sign * ray, mat)


def mountains(s, x, h, near, far, low, mat, lip=.05):
    """A mountain range: the skyline h over x, as thick as near to far."""
    top = unit(np.stack((-np.gradient(h, x), 0 * x, np.ones_like(x)), -1))
    arc_ = np.linspace(0, pi / 2, 5)
    rows = [(near, low - h, -Y)] + [(near + lip * (1 - cos(a)), lip * (sin(a) - 1), sin(a) * top - cos(a) * Y) for a in arc_]
    rows += [(far - lip * (1 - cos(a)), lip * (sin(a) - 1), sin(a) * top + cos(a) * Y) for a in arc_[::-1]]
    xyz = np.stack([np.stack((x, np.full(len(x), y), h + dz), -1) for y, dz, _ in rows])
    s.surface(xyz, unit(np.stack([np.broadcast_to(n, xyz[0].shape) for *_, n in rows])), mat)
    for k, sign in ((0, -1), (-1, 1)):
        cap = np.array([[[x[k], y, z] for y in (near, far)] for z in (low, h[k])])
        s.surface(cap, np.broadcast_to(sign * X, cap.shape), mat)


def boulder(s, p, size, mat, angles=(0, 0, 0), taper=.3, lumps=.05, phase=0.):
    """A worn stone: a soft block that narrows towards its upper end."""
    a, b = np.meshgrid(np.linspace(0, TAU, 73), np.linspace(-pi / 2, pi / 2, 41))
    soft = lambda v, e: np.sign(v) * abs(v) ** e
    shape = np.stack((soft(np.cos(b), .4) * soft(np.cos(a), .6), soft(np.cos(b), .4) * soft(np.sin(a), .6), soft(np.sin(b), .5)), -1)
    shape[..., :2] *= 1 - taper * (shape[..., 2:] + 1) / 2
    shape *= 1 + lumps * (np.sin(3 * a + 2 * b + phase) * np.cos(b) + .6 * np.sin(2 * a - 3 * b + 2 * phase) * np.cos(b))[..., None]
    xyz = shape * np.asarray(size) / 2
    across = np.roll(xyz[:, :-1], -1, 1) - np.roll(xyz[:, :-1], 1, 1)
    normal = np.cross(np.concatenate((across, across[:, :1]), 1), np.gradient(xyz, axis=0))
    normal[0], normal[-1] = -Z, Z
    turn = rotation(*angles)
    s.surface(p + xyz @ turn.T, unit(normal) @ turn.T, mat)


def hull(s, p, turn, mat, size=1.):
    """An open boat that points along its turn, afloat with its middle at p."""
    u, v = np.meshgrid(np.linspace(-1, 1, 70), np.linspace(-pi, 0, 26))
    beam, rim = .37 * (1 - abs(u) ** 2.4) ** .75, .1 * u * u + .42 * abs(u) ** 7
    xyz = np.stack((1.25 * u, beam * np.cos(v), rim + (.36 - .1 * u * u) * np.sin(v) + .16), -1)
    normal = np.cross(np.gradient(xyz, axis=1), np.gradient(xyz, axis=0))
    around = rotation(0, 0, turn).T * size
    s.surface(p + xyz @ around, unit(normal @ around), mat)
    s.surface(p + (xyz * (.98, .9, 0) + (rim + .09)[..., None] * Z) @ around, np.broadcast_to(Z, xyz.shape), 'carbon')
    for side in (0, -1):
        s.tube(p + xyz[side] @ around, .035 * size, mat, normal=Y)


def balloon(s, p, r, mats, gores=12):
    """A balloon with its widest part at p, sewn from bulging gores that narrow to a neck below."""
    t, u = np.meshgrid(np.linspace(0, pi, 60), np.linspace(0, 1, 9), indexing='ij')
    low = t > pi / 2
    rho = r * np.where(low, .17 + .83 * np.sin(t) ** 1.25, np.sin(t)) * (1 + .05 * np.sin(pi * u))
    z = r * np.where(low, 1.3, .96) * np.cos(t)
    for k in range(gores):
        a = TAU * (k + u) / gores
        xyz = np.stack((rho * np.cos(a), rho * np.sin(a), z), -1)
        normal = np.cross(np.gradient(xyz, axis=0), np.gradient(xyz, axis=1))
        normal[0], normal[-1] = Z, normal[-2]
        s.surface(p + xyz, unit(normal), mats[k % len(mats)])


def wire(s, points, r=.04, mat='gold'):
    """Straight links with a round joint at every bend."""
    s.chain(points, r, mat)
    for p in points[1:-1]:
        s.ball(p, r, mat, 12)


def arc(cx, cy, r, start, stop, z=0., n=48):
    """Points on a level circle between two angles in degrees."""
    a = np.radians(np.linspace(start, stop, n))
    return np.stack((cx + r * np.cos(a), cy + r * np.sin(a), np.full(n, float(z))), -1)


def span(p, q, rise, part=(0, 1), n=40):
    """Points of a bowed bridge from p to q, or of one part of it."""
    return np.array([p + (q - p) * t + rise * sin(pi * t) * Z for t in np.linspace(*part, n)])


# ---------------------------------------------------------------- the cards

@edition(961, "url:https://www.itl.nist.gov/div898/handbook", "HALF STEPPED HILL",
         "A bell-shaped hill is smooth jade on one side and cut into brass terraces on the other, while one coral stone lies far out on the dark plain.",
         20, 25, "jade")
def half_stepped_hill(s):
    high, wide, count = 2.05, 1.25, 8

    def bell(x, y):
        return high * np.exp(-(x * x + 1.25 * y * y) / wide)
    mesa(s, shore(.12, -.1, 2.62, 1.95, ((3, .03, 1.),)), -.16, 0, 'ink')
    r, a = np.meshgrid(np.linspace(0, 2.2, 60), np.radians(np.linspace(90, 270, 90)), indexing='ij')
    ground(s, r * np.cos(a), r * np.sin(a) / 1.12, bell, 'jade')
    y = np.linspace(-1.9, 1.9, 90)
    cliff(s, 0 * y, y, bell(0 * y, y), 0, 'cream')
    a = np.linspace(-pi / 2, pi / 2, 72)
    for i in range(count):
        r = (-wide * np.log((i + .5) / count)) ** .5
        rim = np.stack((r * np.cos(a), r * np.sin(a) / 1.12), -1)
        mesa(s, np.concatenate((rim, rim[:1])), i * high / count, (i + 1) * high / count, 'brass', .035)
    s.ball(2.25 * X - 1.02 * Y + .15 * Z, .16, 'coral')


@edition(962, "url:https://json-schema.org/understanding-json-schema/reference/regular_expressions", "PATTERN CANAL",
         "Gold beads float along a narrow canal cut into pale stone, which forks round an almond-shaped island, swings through one loop and leaves only through a brass gate.",
         -14, 47, "lapis")
def pattern_canal(s):
    t = np.linspace(0, 1, 40)
    fork = [np.stack((-1.95 + 1.75 * t, k * .62 * np.sin(pi * t)), -1) for k in (-1, 1)]
    a = np.radians(np.linspace(-58, 238, 44))
    loop = np.stack((.82 + .56 * np.cos(a), .84 + .56 * np.sin(a)), -1)
    loop = np.concatenate(([(1.0, 0)], loop, [(.64, 0)]))
    paths = [np.array([(-2.5, 0), (-1.95, 0)]), *fork, np.array([(-.2, 0), (2.5, 0)]), loop]

    def land(x, y):
        d = np.min([away(x, y, p) for p in paths], axis=0)
        return .52 - .4 * (1 - smooth((d - .1) / .13))
    relief(s, land, (-2.4, 2.4), (-1.1, 1.72), 0, 'bone', fine=(320, 190))
    s.box(.31 * Y + .235 * Z, (4.79, 2.78, .23), 'lapis', edge=.01)
    for x, y in ((-2.2, 0), (-1.55, .42), (-.95, .61), (.06, 0), (.3, 1.04), (.82, 1.4), (1.34, 1.04), (1.42, 0)):
        s.ball(x * X + y * Y + .44 * Z, .13, 'gold')
    s.ring(1.94 * X + .47 * Z, .44, .08, 'brass', X)
    s.ball(2.2 * X + .46 * Z, .15, 'mint')


@edition(963, "url:https://www.rfc-editor.org/info/rfc1122", "LAYERED ISLANDS",
         "Two islands are built from the same four coloured layers, and a glowing line steps down one, crosses on the shared lowest layer and climbs the other.",
         -14, 27, "violet")
def layered_islands(s):
    tones, size, routes = ('bronze', 'lapis', 'jade', 'cream'), (1.14, .87, .6, .33), []
    for side, x, scale, capes in ((1, -1.38, 1., ((3, .06, .4), (5, .03, 2))), (-1, 1.42, .92, ((2, .07, 1.), (5, .04, 0)))):
        for i, (r, mat) in enumerate(zip(size, tones)):
            mesa(s, shore(x, .15, r * scale, r * .86 * scale, capes, side * .3), i * .37, (i + 1) * .37, mat, .045)
        path, out = [x * X + .15 * Y + (4 * .37 + .05) * Z], unit(np.array((side, -.62, 0)))
        for level in (3, 2, 1):
            edge = path[0] * (1, 1, 0) + out * (size[level] * scale * (1.03 if side > 0 else 1.) + .05)
            path += [edge + ((level + 1) * .37 + .05) * Z, edge + (level * .37 + .05) * Z]
        routes.append(path)
        s.ball(path[0] + .1 * Z, .15, 'star')
    band(s, np.linspace((-.62, -.3, .175), (.75, -.26, .175), 12), .44, .35, 'bronze', lip=.045)
    wire(s, routes[0] + routes[1][::-1], .045, 'star')


@edition(964, "github:openai/tiktoken", "MERGING TERRACES",
         "Twelve small cream blocks sit on the top step of an open amphitheatre, and on each lower step neighbours fuse until three gold blocks remain.",
         -10, 41, "brass")
def merging_terraces(s):
    rows = ([1] * 12, [2, 1, 2, 1, 2, 2, 2], [3, 2, 3, 4], [5, 3, 4])
    start, each = 170, 160 / 12
    for i, row in enumerate(rows):
        r, z, a = 2.42 - .53 * i, 1.3 - .34 * i, start
        band(s, arc(0, -1, r, 6, 174, z / 2 + .04), .5, z - .08, 'ink')
        for n in row:
            b = a - n * each
            band(s, arc(0, -1, r, a - 1.4 - .5 * i, b + 1.4 + .5 * i, z + .14), .3, .28, 'cream' if n == 1 else 'gold', lip=.05)
            a = b


@edition(965, "url:https://ref.gs1.org/guidelines/barcode-verification/2D", "SURVEY BALLOON",
         "A striped balloon on four equal ropes hangs straight above a field of pale and dark squares, and the gold ring let down below it frames the one coral square.",
         -18, 31, "ice")
def survey_balloon(s):
    mesa(s, shore(0, 0, 2.5, 1.62, ((3, .025, 1.),), power=2.7), -.2, 0, 'olive', .06)
    for j, row in enumerate(('110100101', '001000110', '101020011', '010000101', '110110011')):
        for i, kind in enumerate(row):
            h, mat = {'0': (.06, 'ink'), '1': (.24, 'bone'), '2': (.3, 'coral')}[kind]
            s.box((i - 4) * .42 * X + (2 - j) * .42 * Y + h / 2 * Z, (.4, .4, h), mat, edge=.04)
    balloon(s, 2.5 * Z, .86, ('jade', 'cream'))
    for x in (-2.02, 2.02):
        for y in (-1.12, 1.12):
            s.disc(x * X + y * Y + .07 * Z, .08, .16, 'brass')
            s.bar(x * X + y * Y + .1 * Z, 1.42 * Z, .02, 'brass')
    s.disc(1.06 * Z, .17, .22, 'brass')
    s.ring(.2 * Z, .39, .045, 'gold')
    for q in orbit(4, 1., offset=.5):
        s.bar(.15 * q + 1.1 * Z, .15 * q + 1.44 * Z, .016, 'brass')
        s.bar(.39 * q + .2 * Z, .1 * q + 1.0 * Z, .014, 'gold')


@edition(966, "url:https://www.keyence.co.kr/products/barcode/barcode-readers/sr-x", "LIGHTHOUSE READER",
         "A small lighthouse sends thin beams to four islets that carry the same block pattern, each more worn than the last, and still reaches every one.",
         12, 32, "lapis")
def lighthouse_reader(s):
    isle(s, shore(.06, -.12, 2.62, 1.66, ((3, .03, 0),)), waves(0), -.2, 'lapis', rings=110)
    base = -1.55 * X + .6 * Y
    isle(s, shore(*base[:2], .62, .5, ((3, .12, 1), (5, .06, 0))),
         lambda x, y: .34 - .5 * ((x + 1.55) ** 2 + (y - .6) ** 2), -.1, 'bronze')
    for i, mat in enumerate(('bone', 'red', 'bone', 'red')):
        s.disc(base + (.42 + .32 * i) * Z, .28 - .03 * i, .32, mat)
    lamp = base + 1.92 * Z
    s.disc(lamp - .32 * Z, .24, .07, 'gold')
    s.bar(lamp - .32 * Z, lamp, .09, 'gold')
    s.ball(lamp, .17, 'star')
    s.disc(lamp + .2 * Z, .22, .07, 'gold')
    s.ball(lamp + .28 * Z, .09, 'gold')
    cells = ((-1, 1), (1, 1), (-1, 0), (0, 0), (-1, -1), (0, -1), (1, -1))
    worn = (.36, ()), (.24, (3,)), (.14, (3, 5)), (.06, (0, 3, 5))
    for i, (x, y) in enumerate(((-1.05, -1.02), (.2, -1.0), (1.32, -.52), (1.7, .55))):
        mesa(s, shore(x, y, .6, .48, ((4, .05, i),)), -.1, .16, 'olive')
        h, gone = worn[i]
        for k, (u, v) in enumerate(cells):
            if k not in gone:
                s.box((x + .24 * u) * X + (y + .21 * v) * Y + (.16 + h / 2) * Z, (.22, .19, h), 'cream', edge=.03)
        s.bar(lamp, x * X + y * Y + .2 * Z, .022, 'star')


@edition(967, "url:https://business.toshiba.com/downloads/KB/f1Ulds/12666/B-FV4_IF_Spec_2nd.pdf", "LABEL CASCADE",
         "A cream strip leaves its spool, passes a violet ridge with a glowing edge and runs down three dark terraces, each holding one finished striped label.",
         27, 30, "violet")
def label_cascade(s):
    s.disc(-1.95 * X + 1.36 * Z, .64, 1.3, 'cream', Y, .2)
    s.bar(-1.95 * X - .98 * Y + 1.36 * Z, -1.95 * X + .98 * Y + 1.36 * Z, .13, 'brass')
    for y in (-.82, .82):
        s.box(-1.95 * X + y * Y + .62 * Z, (.26, .14, 1.5), 'violet')
        s.box(-.52 * X + y * Y + .72 * Z, (.4, .14, 1.7), 'violet')
    tops, edge = (1.02, .62, .22), (-.42, .56, 1.52, 2.52)
    for i, top in enumerate(tops):
        s.box((edge[i] + edge[i + 1]) / 2 * X + (top / 2 - .06) * Z, (edge[i + 1] - edge[i], 1.5, top + .12), 'ink')
    x = np.linspace(-1.95, 2.46, 160)
    z = 1.05 - .4 * smooth((x - .5) / .2) - .4 * smooth((x - 1.46) / .2) + .95 * smooth((-.8 - x) / 1.15)
    band(s, np.stack((x, 0 * x, z + .02), -1), 1.24, .05, 'cream', side=-Y, lip=.02)
    s.box(-.52 * X + 1.46 * Z, (.4, 1.7, .5), 'violet')
    s.bar(-.3 * X - .68 * Y + 1.2 * Z, -.3 * X + .68 * Y + 1.2 * Z, .05, 'ember')
    for i, top in enumerate(tops):
        c = (edge[i] + edge[i + 1]) / 2 + .1
        s.box(c * X + (top + .09) * Z, (.68, .94, .05), 'bone', edge=.02)
        for w, d in ((.07, 0), (.03, .11), (.1, .22), (.05, .35), (.03, .44), (.08, .55)):
            s.box((c - .27 + d) * X + .08 * Y + (top + .125) * Z, (w, .62, .03), 'ink', edge=.01)


@edition(968, "url:https://www.rfc-editor.org/info/rfc6902", "STEPPING STONE EDITS",
         "Five stepping stones follow a winding stream in order: one plain, one hollowed to a coral ring, one swapped for a gold hexagon, one doubled and one topped with a mint peg.",
         -8, 36, "jade")
def stepping_stone_edits(s):
    bend = lambda x: .8 * np.sin(1.45 * x)
    x = np.linspace(-2.45, 2.45, 200)
    stream(s, np.stack((x, bend(x)), -1), 1.12, waves(0, .014, 9), -.24, 'lapis', 60)
    p = [k * X + bend(k) * Y for k in (-1.98, -1.02, 0, 1.02, 1.98)]
    for q in (p[0], p[3], p[4]):
        s.disc(q + .2 * Z, .41, .5, 'silver')
    s.disc(p[1] + .2 * Z, .41, .5, 'coral', hole=.27)
    s.disc(p[2] + .36 * Z, .46, .82, 'gold', segments=6)
    s.disc(p[3] + .74 * Z, .41, .5, 'silver')
    s.bar(p[4] + .4 * Z, p[4] + 1.0 * Z, .08, 'brass')
    s.ball(p[4] + 1.12 * Z, .19, 'mint')


@edition(969, "doi:10.21203/rs.3.rs-9784665/v1", "THRESHOLD TIDE",
         "Water stands higher in each of three locks and slowly drowns the corrugated ground, until only the same small group of square cream blocks still shows.",
         -20, 38, "rust")
def threshold_tide(s):
    def ripples(x, y):
        return .3 + .15 * np.sin(11 * x + 7 * y)
    relief(s, ripples, (-2.4, 2.4), (-1.05, 1.05), 0, 'rust', fine=(280, 120))
    cells = ((-1, 1), (0, 1), (-1, 0), (1, 0), (0, -1), (1, -1))
    for i, level in enumerate((.05, .27, .53)):
        c = (i - 1) * 1.6
        relief(s, waves(level, .005, 9), (c - .77, c + .77), (-1.07, 1.07), 0, 'ice', fine=(60, 80))
        for u, v in cells:
            s.box((c + .42 * u) * X + .5 * v * Y + .4 * Z, (.36, .42, .7), 'cream', edge=.05)
    for x in (-.8, .8):
        s.box(x * X + .38 * Z, (.09, 2.2, .82), 'brass')


@edition(970, "url:https://www.researchgate.net/publication/45629690_Patient_Misidentifications_Caused_by_Errors_in_Standard_Bar_Code_Technology", "BREACHED RIDGE",
         "Pale ridges of unequal width keep three lanes apart, but one ridge is broken, so the glowing stream slips through the coral gap and ends inside the wrong wristband.",
         20, 43, "red")
def breached_ridge(s):
    s.box(.02 * X - .02 * Y - .09 * Z, (4.66, 2.84, .18), 'ink')
    for y, w in ((1.14, .3), (.46, .13), (-1.18, .2)):
        s.box(-.7 * X + y * Y + .13 * Z, (3.1, w, .26), 'bone')
    for a, b, end in ((-2.25, -.75, -.75), (-.16, .85, -.16)):
        s.box((a + b) / 2 * X - .34 * Y + .13 * Z, (b - a, .34, .26), 'bone')
        s.box(end * X - .34 * Y + .15 * Z, (.12, .4, .32), 'coral', edge=.03)
    label = np.array((sin(np.radians(55)), -cos(np.radians(55)), 0))
    for y in (.88, .05, -.78):
        c = 1.66 * X + y * Y + .15 * Z
        s.disc(c, .35, .3, 'jade', hole=.29)
        s.box(c + .36 * label, (.4, .08, .3), 'cream', (0, 0, 55), edge=.03)
    x = np.linspace(-2.3, 1.66, 90)
    s.tube(np.stack((x, .06 - .84 * smooth((x + .82) / .76), .1 + 0 * x), -1), .1, 'ember', normal=Z)
    s.ball(1.66 * X - .78 * Y + .27 * Z, .24, 'ember')


@edition(971, "url:https://gist.github.com/coad1024-cmd/d2c65b043dac6692ce2935d1d2d9b191", "TWIN NIBBLE CHANNELS",
         "Eight parallel channels split four and four round a jade island, run through two dark blocks with sixteen studs each and join again beneath one silver arch.",
         -16, 42, "jade")
def twin_nibble_channels(s):
    mesa(s, shore(0, 0, 2.5, 1.32, power=3.4), -.16, 0, 'ink')
    mesa(s, shore(0, 0, .98, .3), 0, .3, 'jade')
    x = np.linspace(-2.32, 2.32, 90)
    for i in range(8):
        side = 1 if i > 3 else -1
        y = (i - 3.5) * .16 + side * .42 * smooth((1.75 - abs(x)) / 1.1)
        s.tube(np.stack((x, y, .09 + 0 * x), -1), .064, 'gold' if side > 0 else 'ice', normal=Z)
    for side, lit in ((1, 6), (-1, 9)):
        c = side * .74 * Y + .17 * Z
        s.box(c, (.84, .84, .34), 'carbon')
        for k in range(16):
            q = c + ((k % 4) - 1.5) * .185 * X + ((k // 4) - 1.5) * .185 * Y
            s.disc(q + .21 * Z, .06, .1, 'mint' if k == lit else 'silver')
    s.tube([1.95 * X + .82 * cos(a) * Y + .72 * sin(a) * Z for a in np.linspace(0, pi, 50)], .08, 'silver', normal=X)


@edition(972, "github:zxing-cpp/zxing-cpp", "STRIPED SAIL",
         "A slim silver boat puts out to sea under a striped sail, while an older bronze hull of the same shape stays on the shore with a bare mast.",
         13, 25, "brass")
def striped_sail(s):
    isle(s, shore(-.1, .05, 2.5, 1.35, ((3, .04, 2.1),)), waves(0, .024), -.2, 'lapis', rings=110)
    isle(s, shore(1.45, .72, .98, .54, ((3, .08, 0), (5, .04, 2))),
         lambda x, y: .2 - .16 * ((x - 1.45) ** 2 + 3 * (y - .72) ** 2), -.1, 'olive')
    old = 1.45 * X + .72 * Y + .3 * Z
    hull(s, old, -24, 'bronze', .68)
    s.bar(old, old + 1.12 * Z, .05, 'bronze')
    p = -.6 * X - .25 * Y
    hull(s, p + .04 * Z, 14, 'silver')
    s.bar(p + .1 * Z, p + 2.5 * Z, .055, 'brass')
    yard = unit(np.array((.92, -.22, 0)))
    wind = np.cross(yard, Z)

    def sail(a, b, off, high, thick, mat):
        k = np.linspace(a, b, 30)[:, None]
        band(s, p + .95 * k * yard + (.1 + off + .3 * (1 - k * k)) * wind + 1.5 * Z, high, thick, mat, side=Z, lip=.015)
    sail(-1, 1, 0, 1.42, .05, 'bone')
    for a, b in ((-.86, -.74), (-.62, -.38), (-.27, -.19), (-.04, .14), (.26, .32), (.46, .7), (.79, .87)):
        sail(a, b, .035, 1.24, .03, 'ink')
    s.bar(p - 1.02 * yard + .1 * wind + 2.24 * Z, p + 1.02 * yard + .1 * wind + 2.24 * Z, .05, 'brass')


@edition(973, "github:dmtx/libdmtx", "BREAKWATER CORNER",
         "A fine gold line crosses the water, meets a pale breakwater and follows it round its corner, while bronze rafts and spaced posts fill the rest of the green harbour.",
         -36, 40, "ice")
def breakwater_corner(s):
    relief(s, waves(0), (-1.7, 1.7), (-1.7, 1.7), -.22, 'jade', fine=(130, 130))
    s.box(1.48 * X + .24 * Z, (.42, 3.38, .7), 'bone')
    s.box(1.48 * Y + .24 * Z, (3.38, .42, .7), 'bone')
    for i in range(4):
        s.box((-1.46 + .78 * i) * X - 1.46 * Y + .1 * Z, (.4, .4, .4), 'bone')
        s.box((-1.46 + .78 * i) * Y - 1.46 * X + .1 * Z, (.4, .4, .4), 'bone')
    for x, y in ((-.72, -1.0), (.1, -.92), (.9, -1.0), (-.86, .62), (-.2, .28), (.5, .74)):
        s.box(x * X + y * Y + .06 * Z, (.46, .46, .26), 'bronze')
    p = [np.array(k) for k in ((-2.4, -.53, .4), (1.2, -.53, .4), (1.2, 1.2, .4), (-1.25, 1.2, .4))]
    wire(s, p, .05, 'gold')
    s.ball(p[-1], .17, 'mint')


@edition(974, "github:ralphtro/epcis-event-hash-generator", "FINGERPRINT ISLAND",
         "A jagged silver path and a wavy blue path arrive from opposite sides at one violet island, whose raised brass ridges curl like a single fingerprint.",
         -8, 50, "violet")
def fingerprint_island(s):
    rx, ry = 1.36, 1.86
    mesa(s, shore(0, 0, rx, ry, power=2.2), -.24, .1, 'violet', .09)

    def foot(x, k):
        return -.78 - .19 * k + (.3 - .05 * k) * np.exp(-(x / .42) ** 2) - .13 * x * x

    def ridge(x, y, floor=-9.):
        inside = ((abs(x) / rx) ** 2.2 + (abs(y) / ry) ** 2.2 < .83) & (y > floor)
        for run in np.split(np.arange(len(x)), np.flatnonzero(np.diff(inside.astype(int))) + 1):
            if inside[run[0]] and len(run) > 24:
                path = np.stack((x, y, .13 + 0 * x), -1)[run]
                s.tube(path, .055, 'brass', normal=Z)
                for end in path[[0, -1]]:
                    s.ball(end, .055, 'brass', 16)
    a = np.linspace(0, TAU, 90)
    for k in range(4):
        cut = a[8:] if k == 2 else a
        ridge((.1 + .16 * k) * np.cos(cut + 1.9 * k), .34 + (.17 + .19 * k) * np.sin(cut + 1.9 * k))
    t = np.linspace(-1, 1, 180)
    for k in range(4, 8):
        x = (.1 + .16 * k) * np.sin(pi / 2 * t) * (1 + .2 * abs(t) ** 6)
        ridge(x, .34 + (.17 + .19 * k) * np.cos(pi / 2 * t) - 1.35 * smooth(abs(t) * 3 - 2), foot(x, 0) + .17)
    x = np.linspace(-1.3, 1.3, 140)
    for k in range(4):
        ridge(x, foot(x, k))
    left = [(-2.75, .5), (-2.42, .02), (-2.12, .66), (-1.8, .02), (-1.52, .5), (-1.28, .2)]
    wire(s, [np.array((x, y, .04)) for x, y in left], .075, 'silver')
    x = np.linspace(1.28, 2.75, 80)
    path = np.stack((x, .2 - .27 * np.sin(8.6 * (x - 1.28)), .04 + 0 * x), -1)
    s.tube(path, .075, 'ice', normal=Z)
    s.ball(path[-1], .075, 'ice', 16)


@edition(975, "url:https://docs.openssl.org/3.0/man1/openssl-ciphers", "RANKED STANDING STONES",
         "Six pale standing stones line a green ridge from tallest to shortest, while three rejected coral stones lie toppled on the slope in front of them.",
         -14, 22, "olive")
def ranked_standing_stones(s):
    def hill(x, y):
        return .62 * np.exp(-((y - .1 * np.sin(1.4 * x)) / .55) ** 2) * (1 - (x / 3.) ** 4) + .02 * np.sin(5 * x + 3 * y)
    isle(s, shore(0, 0, 2.4, 1.05, ((3, .04, 0), (5, .03, 1))), hill, -.16, 'olive')
    for i, (h, w, lean) in enumerate(((1.95, .62, 3), (1.6, .54, -4), (1.3, .56, 2), (1.02, .46, -3), (.78, .46, 5), (.56, .38, -4))):
        x = -1.78 + .7 * i
        boulder(s, x * X + .1 * sin(1.4 * x) * Y + (.42 + h / 2) * Z, (w, .34, h + .3), 'bone', (0, lean, 24 - 13 * i), .38, .05, i)
    for x, turn, size in ((-1.0, 16, 1.0), (.3, -14, .86), (1.42, 28, .74)):
        boulder(s, x * X - .58 * Y + (.13 + hill(x, -.58)) * Z, (.36, .3, size), 'coral', (28, 90, turn), .38, .05, x)


@edition(976, "url:https://www.postgresql.org/docs/18/runtime-config-logging.html", "LOG BOOM",
         "Loose timber logs drift down a blue river until a curved golden boom gathers them into tidy rows, with one glowing log held among the rest.",
         22, 40, "rust")
def log_boom(s):
    x = np.linspace(-2.4, 2.4, 130)
    relief(s, waves(0, .014), (-2.36, 2.36), (-1.25, 1.25), -.16, 'lapis', fine=(180, 100))
    for sign in (-1, 1):
        band(s, np.stack((x, sign * (1.24 + .09 * np.sin(2.1 * x + sign)), .02 + 0 * x), -1), .46, .46, 'olive', side=-Y, lip=.1)

    def log(px, py, turn, size, mat='bronze'):
        d = cos(np.radians(turn)) * X + sin(np.radians(turn)) * Y
        p = px * X + py * Y + .08 * Z
        s.bar(p - d * size / 2, p + d * size / 2, .12, mat)
        for k in (-1, 1):
            s.disc(p + k * d * (size / 2 + .006), .092, .02, 'cream', d)
    for i in range(4):
        for j, (y, size) in enumerate(((.42, .84), (-.44, .8))):
            log(1.13 - .27 * i - .1 * abs(y) * (1 + i % 2), y + .04 * (-1) ** i, 90 + (-6, 5)[j] - 3 * i, size, 'ember' if (i, j) == (1, 1) else 'bronze')
    for px, py, turn, size in ((-.35, .5, 62, .8), (-.5, -.35, 118, .85), (-1.15, .15, 35, .8), (-1.35, -.6, 160, .75), (-1.9, .5, 10, .75)):
        log(px, py, turn, size)
    y = np.linspace(-1.02, 1.02, 13)
    curve = np.stack((1.64 - .42 * (y / 1.02) ** 2, y, .07 + 0 * y), -1)
    s.tube(curve, .03, 'gold', normal=Z)
    for p in curve[1:-1]:
        s.ball(p, .09, 'gold')
    for p in (curve[0], curve[-1]):
        s.bar(p * (1, 1, 0) + .1 * Z, p * (1, 1, 0) + .66 * Z, .085, 'gold')


@edition(977, "url:https://sequelize.org/docs/v6/core-concepts/raw-queries", "STRAIGHT CHUTE",
         "A cream path zigzags patiently down six terraces of red rock, while beside it a straight silver chute drops one mint ball directly to the bottom.",
         -22, 28, "rust")
def straight_chute(s):
    x = np.linspace(-2.2, 2.0, 90)
    rise, tread, path = .33, .46, []
    for k in range(6):
        top, front = (6 - k) * rise, 1. - k * tread
        y = front + .35 + .05 * np.sin(2.2 * x + k)
        band(s, np.stack((x, y, 0 * x + top / 2), -1), .74, top, 'bronze', side=-Y, lip=.05)
        ends = (-1.9, .55) if k % 2 == 0 else (.55, -1.9)
        path += [np.array((e, front + .16, top + .05)) for e in ends]
        if k < 5:
            path += [np.array((ends[1], front - .08, top + .05 - d)) for d in (0, rise)]
    wire(s, path, .065, 'cream')
    line = np.linspace((1.3, 1.45, 2.74), (1.3, -2.05, .23), 40)
    gutter(s, line, .25, 'silver')
    s.ball(line[25] - .02 * Z, .23, 'mint')


@edition(978, "url:https://www.rfc-editor.org/info/rfc5280", "REVOKED ISLAND",
         "Golden bridges lead from one tall crowned rock to two middle ones and on to smaller stacks, but the bridge to a single coral stack has been cut.",
         14, 33, "lapis")
def revoked_island(s):
    spots = dict(root=(-1.75, .35, .66, 1.45), a=(-.3, .85, .44, .95), b=(-.25, -.75, .44, .95),
                 a1=(1.25, 1.25, .34, .5), a2=(1.65, .4, .34, .5), b1=(1.38, -.5, .34, .5), b2=(.75, -1.55, .34, .5))
    top = {}
    for i, (name, (x, y, r, h)) in enumerate(spots.items()):
        capes, cut = ((3, .07, i), (5, .04, 2 * i)), name == 'b1'
        mesa(s, shore(x, y, r, r * .9, capes), 0, h, 'coral' if cut else 'lapis', .05, .16)
        mesa(s, shore(x, y, r * .98, r * .88, capes), h - .02, h + .12, 'red' if cut else 'jade', .06)
        top[name] = x * X + y * Y + (h + .12) * Z
    for p, q in (('root', 'a'), ('root', 'b'), ('a', 'a1'), ('a', 'a2'), ('b', 'b2'), ('b', 'b1')):
        for part in ((0, .4), (.76, 1)) if q == 'b1' else ((0, 1),):
            s.tube(span(top[p], top[q], .34, part), .055, 'gold', normal=np.cross(Z, top[q] - top[p]))
    s.disc(top['root'] + .16 * Z, .3, .32, 'gold')
    s.ball(top['root'] + .42 * Z, .17, 'star')


@edition(979, "url:https://www.rfc-editor.org/info/rfc9879", "WINDING KEY ROAD",
         "A golden road starts beside a small key and winds many times round a violet hill before it reaches the locked chest at the summit.",
         18, 31, "violet")
def winding_key_road(s):
    t = np.linspace(0, 1, 420)
    a = np.radians(-106) + TAU * 4.12 * t
    r, z, wide, lip = 1.84 - 1.36 * t, .22 + 1.5 * t, .5, .05
    out = np.stack((np.cos(a), np.sin(a), 0 * a), -1)
    path = r[:, None] * out + z[:, None] * Z
    rows = [(path * (1, 1, 0) + out * wide / 2, out)]
    for b in np.linspace(0, pi / 2, 5):
        rows.append((path + out * (wide / 2 - lip * (1 - cos(b))) - Z * lip * (1 - sin(b)), out * cos(b) + Z * sin(b)))
    rows.append((path - out * wide / 2, np.broadcast_to(Z, path.shape)))
    s.surface(np.stack([p for p, _ in rows]), np.stack([n for _, n in rows]), 'violet')
    band(s, path + .02 * Z + .03 * out, .21, .05, 'gold', side=out, lip=.02)
    crown, along = 1.72, cos(np.radians(-14)) * X + sin(np.radians(-14)) * Y
    s.disc(crown / 2 * Z, .52, crown, 'violet')
    s.box((crown + .18) * Z, (.6, .42, .34), 'silver', (0, 0, -14))
    s.disc((crown + .35) * Z, .21, .6, 'silver', along)
    s.ball((crown + .24) * Z - .24 * Y - .06 * X, .095, 'ember')
    key, d = np.array((-1.95, -1.62, .08)), unit(np.array((1., -.42, 0)))
    s.ring(key, .24, .075, 'cream')
    s.bar(key + .24 * d, key + 1.06 * d, .065, 'cream')
    for k in (.76, .98):
        s.bar(key + k * d, key + k * d + .24 * np.cross(d, Z), .06, 'cream')


@edition(980, "github:pgrls/pgrls", "RAKED ROWS",
         "A silver-toothed rake combs rough green ground into straight even rows, and one coral stone that does not belong is caught against its teeth.",
         28, 31, "olive")
def raked_rows(s):
    def field(x, y):
        rows = .1 * np.cos(y * TAU / .4)
        rough = .06 * np.sin(6.1 * x + 3 * y) + .05 * np.sin(8.3 * y - 4.2 * x + 1) + .04 * np.sin(11 * x + 9 * y)
        f = smooth((x - .1) / .35)
        return .16 + rows * (1 - f) + rough * f
    relief(s, field, (-2.2, 1.75), (-1.2, 1.2), -.15, 'olive', fine=(220, 150))
    s.box(.2 * X + 1.3 * Z, (.26, 2.7, .24), 'brass')
    for i in range(6):
        y = (i - 2.5) * .4
        s.bar(.2 * X + y * Y + 1.2 * Z, .2 * X + y * Y + .1 * Z, .07, 'silver')
    s.bar(.2 * X + 1.32 * Z, 2.05 * X + .95 * Y + 2.4 * Z, .1, 'cream')
    boulder(s, .56 * X - .6 * Y + .42 * Z, (.5, .62, .5), 'coral', (0, 0, 20), .2, .05)


@edition(981, "arxiv:2607.07272", "FAINT RIDGES COMBINED",
         "Four blue ridges each show a faint bump in the same place, and behind them one golden ridge adds them up into a peak that clears the threshold wire.",
         -18, 25, "lapis")
def faint_ridges_combined(s):
    x = np.linspace(-2.2, 2.2, 260)
    bump = lambda w: np.exp(-((x - .55) / w) ** 2)
    for i in range(4):
        noise = .045 * np.sin(5.1 * x + 2.1 * i) + .04 * np.sin(8.7 * x - 1.3 * i * i + 1) + .025 * np.sin(15 * x + 4 * i)
        y = -1.15 + .42 * i
        mountains(s, x, .3 + .05 * i + noise + .24 * bump(.17), y, y + .27, 0, 'ice' if i % 2 else 'lapis')
    mountains(s, x, .52 + .03 * np.sin(6 * x + 1) + .02 * np.sin(13 * x) + 1.3 * bump(.24), .62, .98, 0, 'gold', .07)
    for k in (-2.32, 2.32):
        s.bar(k * X + .5 * Y, k * X + .5 * Y + 1.2 * Z, .055, 'silver')
    s.bar(-2.32 * X + .5 * Y + 1.16 * Z, 2.32 * X + .5 * Y + 1.16 * Z, .032, 'silver')
    s.ball(.55 * X + .8 * Y + 1.94 * Z, .15, 'star')


@edition(982, "arxiv:2610.22442", "TWIN WATERFALLS",
         "One spring feeds two matching flights of bowls, but while the left stream reaches its last bowl, the right one spills out in front and leaves a coral bowl dry.",
         -14, 32, "ice")
def twin_waterfalls(s):
    s.box(.94 * Z, (.98, 1.0, 1.88), 'bone')
    s.disc(1.98 * Z, .47, .2, 'brass', hole=.37)
    s.disc(1.97 * Z, .4, .12, 'ice')
    s.ball(2.1 * Z, .15, 'star')

    def fall(p, q):
        s.tube([p + (q - p) * np.array((t, t, t ** 2.3)) + .12 * sin(pi * t) * Z for t in np.linspace(0, 1, 30)],
               .08, 'ice', normal=np.cross(Z, q - p))
    for side in (-1, 1):
        last = side * .3 * X + 2.03 * Z
        for i, (x, h) in enumerate(((.92, 1.3), (1.72, .74), (2.52, .18))):
            p, dry = side * x * X, side > 0 and i == 2
            s.box(p + h / 2 * Z, (.8, 1.0, h), 'bone')
            bowl = p + (h + .1) * Z
            s.disc(bowl, .37, .2, 'coral' if dry else 'brass', hole=.28)
            if dry:
                s.disc(bowl - .07 * Z, .3, .04, 'red')
                pool = p * (1, 0, 0) - .62 * X - .98 * Y + .03 * Z
                fall(last - .22 * X - .2 * Y, pool)
                s.disc(pool, .34, .06, 'ice')
            else:
                s.disc(bowl - .01 * Z, .3, .12, 'ice')
                fall(last, bowl - side * .1 * X + .04 * Z)
            last = bowl + side * .22 * X + .06 * Z


@edition(983, "github:haoran-ding/sqlution", "EQUAL WATERLINE",
         "A cut block of land shows two lakes of very different shape joined by a buried tunnel, and one golden line proves that their water stands level.",
         -12, 29, "ice")
def equal_waterline(s):
    front, level = -.7, 1.12
    lakes = ((-1.3, .5, .62, .95), (.95, 1.02, .8, .55))

    def land(x, y):
        z = 1.36 + .07 * np.sin(2.6 * x + 1) + .05 * np.sin(3.3 * y + 1.5 * x)
        for cx, rx, ry, deep in lakes:
            d = np.hypot((x - cx) / rx, (y - front) / (ry * 1.5))
            z = z - (deep + .1) * (1 - smooth((d - .5) / .62))
        return z
    relief(s, land, (-2.25, 2.25), (front, .95), -.42, 'cream', 'rust', (240, 110))
    for cx, rx, ry, _ in lakes:
        relief(s, waves(level, .005, 9), (cx - rx * 1.12, cx + rx * 1.12), (front + .003, front + ry * 1.7), .1, 'ice', fine=(60, 60))
    a = np.linspace(0, pi, 90)
    x = -.175 - 1.125 * np.sign(np.cos(a)) * abs(np.cos(a)) ** .5
    pipe = np.stack((x, 0 * a + front + .05, -.14 + (1 - np.sin(a) ** .5) * (.46 + .4 * a / pi)), -1)
    s.tube(pipe, .11, 'ice', normal=Y)
    for end in pipe[[0, -1]]:
        s.ball(end, .11, 'ice')
    s.bar(-2.42 * X + (front - .06) * Y + level * Z, 2.42 * X + (front - .06) * Y + level * Z, .04, 'gold')
    for x in (-1.3, .95):
        s.ball(x * X - .38 * Y + (level + .07) * Z, .14, 'mint')

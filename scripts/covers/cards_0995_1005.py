"""Card scenes #995 to #1005: instruments that measure, count or trace, each seen from close by."""
from itertools import cycle
from math import asin, cos, degrees, pi, radians, sin

import numpy as np
from scipy.ndimage import gaussian_filter

from covers import TAU, X, Y, Z, basis, edition, unit

FRONT = -Y  # flat parts with this axis face the viewer: right is +X, up is +Z


# ---- workshop: parts cut flat, turned or drawn along a path ----------------

def edges(line, closed):
    """Both ends of every piece of a counter-clockwise line with outward normals; only real corners stay sharp."""
    a, b = (line, np.roll(line, -1, 0)) if closed else (line[:-1], line[1:])
    d = unit(b - a)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    back, ahead = np.roll(n, 1, 0), np.roll(n, -1, 0)
    if not closed:
        back[0], ahead[-1] = n[0], n[-1]
    ends = [np.where((n*m).sum(1, keepdims=True) > .87, unit(n + m), n) for m in (back, ahead)]
    return np.stack([a, b], 1).reshape(-1, 2), np.stack(ends, 1).reshape(-1, 2), n, back


def slab(s, p, near, far, h, mat, axis=FRONT, bevel=.02):
    """Flat part between two edge lines with the same number of (right, up) points; p is the middle of its thickness."""
    f = basis(axis)
    near, far = np.asarray(near, float), np.asarray(far, float)
    rim = np.concatenate([near, far[::-1]])
    ahead = np.roll(rim, -1, 0)
    if (rim[:, 0]*ahead[:, 1] - rim[:, 1]*ahead[:, 0]).sum() < 0:
        rim = np.concatenate([far, near[::-1]])
    pairs, lean, n, back = edges(rim, True)
    inset = rim - bevel*(n + back)/(1 + (n*back).sum(1, keepdims=True)).clip(.4)
    soft = np.stack([inset, np.roll(inset, -1, 0)], 1).reshape(-1, 2)

    def place(q, z):
        return p + q @ f[:2] + z*f[2]
    side, lid = lean @ f[:2], np.broadcast_to(f[2], (len(pairs), 3))
    s.surface(np.stack([place(soft, h/2), place(pairs, h/2 - bevel), place(pairs, bevel - h/2), place(soft, -h/2)]),
              np.stack([lid, side, side, -lid]), mat)
    half = len(near)
    for sign in (1, -1):
        face = np.stack([place(inset[:half], sign*h/2), place(inset[half:][::-1], sign*h/2)])
        s.surface(face, np.broadcast_to(sign*f[2], face.shape), mat)


def turned(s, p, profile, mat, axis=Z):
    """Lathe part from (radius, height) pairs listed upwards along the outside."""
    u, v, w = basis(axis)
    pairs, lean, *_ = edges(np.asarray(profile, float), False)
    a = np.linspace(0, TAU, 65)[None, :, None]
    spoke = u*np.cos(a) + v*np.sin(a)
    s.surface(p + pairs[:, :1, None]*spoke + pairs[:, 1:, None]*w, lean[:, :1, None]*spoke + lean[:, 1:, None]*w, mat)


def band(s, path, side, width, height, mat, lip=.02):
    """Rounded strip drawn along a path; side is the direction of its width and stays the same all along."""
    path, side = np.asarray(path, float), np.asarray(side, float)
    ahead = unit(np.gradient(path, axis=0))
    up = unit(np.cross(ahead, side))
    lip = min(lip, width*.45, height*.45)
    a = np.radians(np.r_[np.concatenate([np.linspace(k, k + 90, 5) for k in (0, 90, 180, 270)]), 360])
    corner = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)]).repeat(5, 0)
    turn, corner = np.stack([np.cos(a), np.sin(a)], 1), np.concatenate([corner, corner[:1]])
    q = corner*(width/2 - lip, height/2 - lip) + lip*turn
    ring = path + q[:, :1, None]*side + q[:, 1:, None]*up
    s.surface(ring, turn[:, :1, None]*side + turn[:, 1:, None]*up, mat)
    for end, sign in ((0, -1), (-1, 1)):
        cap = np.stack([np.broadcast_to(path[end], ring[:, end].shape), ring[:, end]])
        s.surface(cap, np.broadcast_to(sign*ahead[end], cap.shape), mat)


def mark(s, path, a, b, x, wide, mat, lift=.03):
    """A flat mark from a to b (0 to 1 along the path of a sheet) that follows the bend of the sheet; x is its middle."""
    at = np.linspace(a, b, max(4, int((b - a)*120)))
    part = np.stack([np.interp(at, np.linspace(0, 1, len(path)), axis) for axis in path.T], 1)
    band(s, part + x*X + lift*unit(np.cross(np.gradient(part, axis=0), X)), X, wide, .03, mat, .01)


def skin(s, grid, mat):
    """Soft surface from a grid of points whose rows run down and whose columns run right, as the viewer sees it."""
    s.surface(grid, unit(np.cross(np.gradient(grid, axis=1), -np.gradient(grid, axis=0))), mat)


def dashes(s, path, count, thick, mat):
    """Strokes along a path that grow in length and thickness, to show which way something went."""
    ends = np.cumsum(np.r_[0, np.linspace(.4, 1, count)])
    ends *= len(path)/ends[-1]
    for k, (a, b) in enumerate(zip(ends, ends[1:]), 1):
        stroke, r = path[int(a):int(a + .62*(b - a))], thick*(k/count)**.8
        s.tube(stroke, r, mat, normal=Y)
        for end in (0, -1):
            s.ball(stroke[end], r, mat)


def flow(points, n=90):
    """Smooth path through points (Catmull-Rom)."""
    p = np.asarray(points, float)
    p = np.vstack([2*p[0] - p[1], p, 2*p[-1] - p[-2]])
    path = []
    for t in np.linspace(0, len(p) - 3, n):
        i = min(int(t), len(p) - 4)
        t -= i
        a, b, c, d = p[i:i+4]
        path.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.array(path)


def even(path):
    """The same path in equal steps, and its length."""
    along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    at = np.linspace(0, along[-1], len(path))
    return np.stack([np.interp(at, along, axis) for axis in path.T], 1), along[-1]


def arc(r, a, b, n=48):
    """Points (right, up) on a circle about the origin from a to b degrees."""
    t = np.radians(np.linspace(a, b, n))
    return np.stack([r*np.cos(t), r*np.sin(t)], 1)


def ray(angle, up=Z):
    """Unit vector that starts at +X and turns towards up."""
    return cos(radians(angle))*X + sin(radians(angle))*up


# ---- the cards -------------------------------------------------------------

@edition(995, "doi:10.17487/rfc9943", "STOCK AND FOIL",
         "Notched tally sticks lie strung on a coral cord as a log, and the newest has been split lengthwise so "
         "that its front half, cut with the very same notches, can be handed out.",
         20, 32, "brass")
def stock_and_foil(s):
    high, thick = .56, .44

    def stick(p, cuts, start, wood, fresh, turn=0):
        """One half of a tally; its pale split side looks at the viewer when fresh is 1, away when it is -1."""
        top = [(start, high)]
        for x, wide, deep in cuts:
            t = np.linspace(-1, 1, 15 if wide > .2 else 3)
            top += list(np.stack([x + wide*t, high - deep*np.cos(pi/2*t)], 1))
        top = np.array(top + [(2.05, high)])
        axis = sin(radians(turn))*X - cos(radians(turn))*Y
        slab(s, p, top*(1, 0), top, thick, wood, axis)
        pale = np.minimum(top + (0, .006), (9, high - .03)).clip((start + .03, 0), (2.02, 9))
        slab(s, p + .025*fresh*axis, pale*(1, 0), pale, thick, 'cream', axis, .006)
    log = (((-.75, .13, .24), (-.2, .13, .24), (.75, .36, .32), (1.55, .07, .15)),
           ((-.45, .36, .32), (.4, .07, .15), (.65, .07, .15), (1.35, .13, .24)),
           ((-.8, .07, .15), (-.5, .07, .15), (.1, .13, .24), (.6, .13, .24), (1.4, .36, .32)))
    newest = (-.62, .36, .32), (.2, .13, .24), (.66, .13, .24), (1.22, .07, .15), (1.47, .07, .15), (1.72, .07, .15)
    for i, cuts in enumerate(log):
        stick((2.0 - .78*i)*Y, cuts, -2.1, 'bronze', 1)
    stick(-.36*Y, newest, -2.1, 'brass', 1)
    stick(.2*X - 1.95*Y, newest, -1.42, 'brass', -1, -6)
    cord = flow([(-1.5, 3.0, .07), (-1.62, 2.6, .2), (-1.66, 1.6, .28), (-1.66, .1, .28), (-1.66, -.62, .28),
                 (-1.74, -.95, .12), (-2.0, -1.3, .07), (-2.3, -1.45, .07)])
    s.tube(cord, .065, 'coral')
    for p, r in ((cord[0], .065), (-1.66*X - .66*Y + .28*Z, .13), (cord[-1], .065)):
        s.ball(p, r, 'coral')
    s.disc(.2*X - 1.95*Y - 1.2*ray(-6, Y) + .57*Z, .13, .05, 'mint')


@edition(996, "doi:10.17487/rfc9942", "INCREMENT BORER",
         "A silver borer has drawn a slim core out of a wedge of tree trunk; laid in its tray, the core repeats "
         "the growth rings band for band, down to the one mint year.",
         22, 29, "olive")
def increment_borer(s):
    pith, tall, late = -2.1*X, 1.15, .07
    years = np.array((.02, .24, .55, .78, 1.13, 1.4, 1.6, 1.95, 2.17, 2.44, 2.64))

    def ring(r, bark=0):
        a = np.linspace(0, radians(106), 90)
        r = r*(1 + .03*np.sin(2.7*a + 1)) + bark*abs(np.sin(8.5*a + .4))**.7
        return np.stack([r*np.cos(a), r*np.sin(a)], 1)
    stretch = ring(1.)[0, 0]
    tray = -.9*Y + .2*Z
    slab(s, tray - .45*X, arc(.2, -90, 90), arc(.27, -90, 90), 3.7, 'silver', X, .015)
    bands = []
    for i, (a, b) in enumerate(zip(years, years[1:])):
        bands += [(a, b - late, 'cream'), (b - late, b, 'mint' if i == 6 else 'rust')]
    for a, b, mat in bands + [(years[-1], 2.86, 'bronze')]:
        slab(s, pith + tall/2*Z, ring(a), ring(b, .07 if mat == 'bronze' else 0), tall, mat, Z, .012)
        s.disc(pith + tray + .5*(a + b)*stretch*X, .16, (b - a)*stretch, mat, X)
    out = ray(13, Y)
    axle, grip = pith + .62*Z, pith + .62*Z + 3.95*out
    s.bar(axle + 2.6*out, grip, .1, 'silver')
    t = np.linspace(0, 1, 160)[:, None]
    u, v, _ = basis(out)
    s.tube(axle + (2.9 + .5*t)*out + .1*(u*np.cos(7*TAU*t) + v*np.sin(7*TAU*t)), .022, 'silver')
    across = unit(.35*np.cross(Z, out) + Z)
    s.disc(grip, .2, .24, 'gold', out)
    s.bar(grip - .85*across, grip + .85*across, .11, 'lapis')
    for e in (-.85, .85):
        s.ball(grip + e*across, .14, 'gold')


@edition(997, "arxiv:1509.07267", "PLUMB LINE QUADRANT",
         "A plumb line on a blue quadrant aimed at one star crosses three scales with different divisions at the "
         "same angle, while a withdrawn coral scale dangles from a single screw.",
         20, 13, "lapis")
def plumb_line_quadrant(s):
    apex, tilt = .5*X + 1.35*Z, 30
    first, last = 180 + tilt, 270 + tilt
    sight = ray(tilt)
    slab(s, apex, arc(.08, first, last), arc(2.6, first, last), .2, 'lapis', bevel=.03)
    slab(s, apex - .1*Y, arc(2.3, first + 1.5, last - 1.5), arc(2.52, first + 1.5, last - 1.5), .02, 'ink', bevel=.004)
    for r, count, mat in ((1.93, 20, 'cream'), (1.56, 12, 'gold'), (1.19, 6, 'ice')):
        slab(s, apex - .11*Y, arc(r, first + 1.5, last - 1.5), arc(r + .3, first + 1.5, last - 1.5), .06, mat, bevel=.012)
        for a in np.linspace(first + 4, last - 4, count + 1):
            s.bar(apex - .145*Y + (r + .05)*ray(a), apex - .145*Y + (r + .25)*ray(a), .02, 'ink')
    s.disc(apex - .12*Y, .16, .24, 'gold', Y)
    drop = apex - .26*Y - 2.72*Z
    s.bar(apex - .26*Y, drop, .022, 'star')
    turned(s, drop - .38*Z, [(0, 0), (.14, .2), (.16, .28), (.12, .36), (.05, .39), (.05, .46), (0, .46)], 'gold')
    # The loose scale keeps the radius of its empty slot and hangs with its ends below each other.
    r, long = 2.41, 1.5
    half = degrees(asin(long/2/r))
    screw = apex - .15*Y + r*ray(first + 4)
    slab(s, screw + r*cos(radians(half))*X - long/2*Z, arc(r - .11, 180 - half - 2, 180 + half), arc(r + .11, 180 - half - 2, 180 + half),
         .06, 'coral', bevel=.012)
    s.disc(screw - .05*Y, .06, .06, 'gold', Y)
    s.disc(apex - .12*Y + r*ray(last - 4), .06, .06, 'gold', Y)
    above = .2*np.cross(sight, Y)
    for d in (.5, 2.4):
        s.disc(apex - d*sight + above, .17, .06, 'gold', sight, hole=.07)
    s.ball(apex + .95*sight + above, .16, 'star')
    s.bar(apex - 2.65*sight + above, apex + .9*sight + above, .014, 'silver')


@edition(998, "github:ucum-org/ucum", "TWIST OR LIFT",
         "Two equal coral weights hang from the two equal arms of one ruler: on the level arm the weight twists the "
         "gold bolt, on the upright arm it has only been lifted, and one cannot replace the other.",
         20, 15, "coral")
def twist_or_lift(s):
    bolt, reach, wide = -.7*X - .3*Z, 1.95, .44

    def weight(foot):
        turned(s, foot, [(0, 0), (.37, 0), (.41, .05), (.32, .42), (.27, .47), (.1, .49), (.08, .56), (0, .56)], 'coral')
        s.ring(foot + .65*Z, .11, .035, 'silver', Y)
    s.box(bolt + reach/2*X, (reach + wide, .14, wide), 'silver', edge=.03)
    s.box(bolt + reach/2*Z, (wide, .14, reach + wide), 'silver', edge=.03)
    for i in range(3, 10):
        d, size = i*reach/10, .26 if i % 5 == 0 else .16
        s.box(bolt + d*X - .075*Y + (wide - .06 - size)/2*Z, (.04, .03, size), 'ink', edge=.008)
        s.box(bolt + d*Z - .075*Y + (wide - .06 - size)/2*X, (size, .03, .04), 'ink', edge=.008)
    hexagon = arc(.33, 0, 300, 6)
    slab(s, bolt - .24*Y, hexagon[:3], hexagon[3:][::-1], .36, 'gold', bevel=.03)
    s.disc(bolt - .1*Y, .43, .08, 'bronze', Y)
    dashes(s, np.array([bolt - .2*Y + .62*ray(a) for a in np.linspace(-12, -238, 400)]), 6, .075, 'ember')
    s.box(bolt + .3*Y - .65*Z, (.38, .3, 1.7), 'ink')
    s.box(-.2*X - 1.62*Z, (4.0, 1.5, .16), 'ink')
    end, top = bolt + reach*X - .22*Y, bolt + reach*Z - .22*Y
    s.bar(end + .3*Y, end - .08*Y, .06, 'gold')
    weight(end - .72*Z)
    s.bar(top + .1*Y, top + .1*Y - 1.02*X, .06, 'gold')
    side = top + .1*Y - .92*X
    weight(side - .7*Z)
    dashes(s, np.linspace((1, 1, 0)*side - 1.5*Z, side - .74*Z, 400), 6, .075, 'ember')


@edition(999, "arxiv:2312.08817", "FOUR SPEED KYMOGRAPH",
         "Four pens with counterweights from light to heavy write the same pulses round a black drum, from jittery to "
         "slow, and at the moment of the burst all four lines jump and turn amber.",
         18, 17, "violet")
def four_speed_kymograph(s):
    drum, r = -.85*X, 1.1
    s.disc(drum, r, 2.7, 'ink')
    for z in (-1.4, 1.4):
        s.disc(drum + z*Z, r + .09, .12, 'brass')
    s.disc(drum + 1.53*Z, .26, .16, 'gold')
    s.box(.35*X - 1.58*Z, (4.5, 2.3, .16), 'ink')
    turn, onset = np.radians(np.linspace(-112, 58, 150)), 100
    since = np.arange(150) - onset
    counts = np.random.default_rng(7).poisson(np.where(since < 0, 2., 2 + 9*np.exp(-since/45)))
    stand = 1.35*X - .66*Y
    s.bar(stand - 1.5*Z, stand + 1.42*Z, .06, 'silver')
    s.disc(stand - 1.46*Z, .24, .12, 'silver')
    for k, (slow, gain) in enumerate(((.7, .036), (3, .046), (7, .056), (14, .066))):
        level, line = 2., []
        for count in counts:
            level += (count - level)*(1 - np.exp(-1/slow))
            line.append((level - 2)*gain)
        z = .74 - .6*k + np.array(line)
        path = drum + (r + .012)*(np.sin(turn)[:, None]*X - np.cos(turn)[:, None]*Y) + z[:, None]*Z
        s.tube(path[:onset], .024, 'bone', 10)
        s.tube(path[onset - 1:], .03, 'ember', 10)
        tip, joint = path[-1], stand + (.86 - .6*k)*Z
        tail = joint + (.42 + .07*k)*unit(joint - tip)
        s.bar(tip, tail, .032, 'gold')
        s.box(joint, (.2, .2, .16), 'silver', edge=.03)
        s.disc(tail, .1 + .065*k, .2, 'violet', Y)


@edition(1000, "arxiv:2110.08205", "PRUNING SHEARS",
         "A fan of arching wires springs from one pale vase: the three that each rise above the rest at some point stay "
         "gold, while shears close on a coral one that never does.",
         14, 20, "jade")
def pruning_shears(s):
    root = -2.0*X - .72*Z

    def wire(slope, bend, turn, end, mat, r=.055):
        t = np.linspace(0, end, 90)[:, None]
        s.tube(root + t*ray(turn, Y) + (slope*t - bend*t*t)*Z, r, mat)
    wire(3.3, 2.1, 12, 1.73, 'gold')
    wire(2.5, .97, 3, 2.8, 'gold')
    wire(1.8, .46, -3, 4.2, 'gold')
    wire(1.4, .62, -29, 2.35, 'coral')
    s.ball(root + 1.95*ray(-3, Y) + 1.88*Z, .13, 'mint')
    belly = [(.25 + .27*sin(a), .33 - .33*cos(a)) for a in np.linspace(0, radians(150), 24)]
    turned(s, root - .7*Z, [(0, 0), *belly, (.24, .74), (.31, .86), (.26, .86), (.19, .76), (0, .76)], 'cream')
    s.box(.15*X - 1.42*Z, (5.1, 2.4, .14), 'ink')
    pivot, heading = .2*X - .9*Y - .36*Z, radians(172)
    lay = np.array([[cos(heading), sin(heading)], [sin(heading), -cos(heading)]])

    def pose(q, opened):
        """Points along and above the shears, turned about the pivot, as (right, up) pairs."""
        c, d = cos(radians(opened)), sin(radians(opened))
        return np.asarray(q, float) @ np.array([[c, d], [-d, c]]) @ lay

    def handle(q, opened, mat, size):
        path = pose(flow(q, 50), opened)
        band(s, pivot + path[:, :1]*X + path[:, 1:]*Z, Y, size, size*.85, mat, size*.35)
    t = np.linspace(0, .97, 30)
    swell = np.sin(pi*t)
    edge = np.stack([1.2*t - .1, -.17 + .27*t - .14*swell], 1)
    spine = np.stack([1.2*t - .1, .2 - .1*t + .07*swell], 1)
    slab(s, pivot - .06*Y, pose(edge, 13), pose(spine, 13), .1, 'silver', bevel=.01)
    hollow = np.stack([1.05*t - .08, .15 - .13*t - .2*swell], 1)
    beak = np.stack([1.05*t - .08, -.2 + .22*t*t - .18*swell], 1)
    slab(s, pivot + .06*Y, pose(hollow, -7), pose(beak, -7), .1, 'silver', bevel=.01)
    for side, opened in ((-1, 13), (1, -7)):
        handle([(0, 0), (-.3, .1*side), (-.55, .2*side)], opened, 'silver', .15)
        handle([(-.42, .15*side), (-.8, .3*side), (-1.25, .36*side), (-1.75, .26*side)], opened, 'jade', .25)
    low, top = (pose([(-.62, .22*side)], opened)[0] for side, opened in ((-1, 13), (1, -7)))
    t = np.linspace(0, 1, 140)
    coil = low + t[:, None]*(top - low) + .1*np.cos(6*TAU*t)[:, None]*lay[0]
    s.tube(pivot + coil[:, :1]*X + coil[:, 1:]*Z + .1*np.sin(6*TAU*t)[:, None]*Y, .024, 'silver')
    s.disc(pivot, .17, .32, 'gold', Y)


@edition(1001, "arxiv:1304.6616", "GAP WEIGHTS",
         "On a measuring tape pulled out of its case, five crowded coral weights are tiny while two lone brass "
         "weights are huge, because each one is only as wide as the space it has to itself.",
         33, 31, "gold")
def gap_weights(s):
    case = -1.95*X + .66*Z
    shell = np.concatenate([arc(.32, a, a + 90, 9) + (.4*x, .34*y) for a, x, y in ((0, 1, 1), (90, -1, 1), (180, -1, -1), (270, 1, -1))])
    slab(s, case, shell[:18], shell[18:][::-1], 1.2, 'lapis', bevel=.06)
    s.disc(case - .6*Y, .42, .08, 'gold', Y)
    s.disc(case - .64*Y, .3, .08, 'ink', Y)
    s.box(case + .72*X - .5*Z, (.14, 1.08, .22), 'ink')
    band(s, [(x, 0, .1) for x in np.linspace(-1.3, 2.95, 40)], Y, 1.02, .035, 'cream')
    s.box(2.97*X + .03*Z, (.05, .8, .26), 'silver')
    left = -1.02
    for cell, high, mat in ((.2, .8, 'coral'),)*5 + ((1.2, 1.15, 'brass'), (1.5, 1.35, 'brass')):
        r = .43*cell
        turned(s, (left + cell/2)*X + .1*Y + .12*Z,
               r*np.array([(0, 0), (.95, 0), (1, .05), (1, high), (.95, high + .08), (.34, high + .12), (.28, high + .26),
                           (.42, high + .38), (.45, high + .5), (.36, high + .6), (0, high + .64)]), mat)
        s.box(left*X - .02*Y + .12*Z, (.03, .92, .014), 'ink', edge=.004)
        for k in range(1, round(cell/.1)):
            s.box((left + .1*k)*X - .42*Y + .12*Z, (.018, .12, .014), 'ink', edge=.004)
        left += cell
    s.box(left*X - .02*Y + .12*Z, (.03, .92, .014), 'ink', edge=.004)


@edition(1002, "doi:10.17487/rfc6962", "EVERY LEAF COUNTS",
         "Eight jade leaves hang from gold pipes that join two by two and end in one large gauge; one leaf is hidden "
         "under a dark bell, yet its coral line still runs all the way up to the needle.",
         16, 13, "ice")
def every_leaf_counts(s):
    hidden, xs, floor = 5, np.linspace(-2.1, 2.1, 8), -1.1
    t, across = np.meshgrid(np.linspace(.01, .99, 34), np.linspace(-1, 1, 33), indexing='ij')
    down = unit(-Z - .55*Y)
    for i, x in enumerate(xs):
        stem, wide = x*X - 1.12*Z, np.sin(pi*t**.62)*(1 - .25*t)*(.5 if i == hidden else 1)
        fold = .13*abs(across)**.8*wide - .035*(1 - np.cos(4*pi*t))*abs(across)
        skin(s, stem + (.82*t)[..., None]*down + (.27*across*wide)[..., None]*X + fold[..., None]*np.cross(down, X), 'jade')
        s.bar(stem, stem + .76*down, .022, 'gold')
        s.disc(stem + .02*Z, .09, .08, 'gold')
    bell = [(.28*cos(a)**.8, .32 + .3*sin(a)) for a in np.linspace(0, pi/2, 12)]
    turned(s, xs[hidden]*X - 1.74*Z, [(.31, 0), (.37, 0), (.37, .05), (.31, .14), *bell], 'carbon')
    for level, high in enumerate((-.66, -.14, .4)):
        for i, x in enumerate(xs):
            to = xs[i - i % 2:][:2].mean()
            bend = arc(.18, 180, 90, 12) + (.18, 0)
            path = np.concatenate([[(x, floor)], bend*(np.sign(to - x), 1) + (x, high - .18), [(to, high)]])
            s.tube(path[:, :1]*X + path[:, 1:]*Z, .06 + .018*level, 'coral' if i == hidden >> level else 'gold', normal=Y)
        xs, floor = xs.reshape(-1, 2).mean(1), high
        for x in xs:
            s.box(x*X + high*Z, (.22 + .03*level,)*3, 'brass', edge=.03)
    s.bar(.4*Z, 1.*Z, .1, 'coral')
    face = unit(.3*Z - Y)
    dial, up = 1.3*Z - .05*Y, np.cross(face, X)
    s.disc(dial, .86, .34, 'brass', face)
    s.disc(dial + .17*face, .76, .04, 'bone', face)
    s.ring(dial + .18*face, .78, .05, 'gold', face)
    for a in np.linspace(-45, 225, 19):
        s.bar(dial + .2*face + .54*ray(a, up), dial + .2*face + .67*ray(a, up), .02, 'ink')
    s.bar(dial + .24*face - .16*ray(28, up), dial + .24*face + .58*ray(28, up), .038, 'coral')
    s.disc(dial + .23*face, .11, .12, 'gold', face)


@edition(1003, "url:https://www.cognex.com/resources/interactive-tools/free-barcode-generator", "STITCH SAMPLER",
         "Three needles of one sewing machine stitch three kinds of mark side by side down a cream cloth, coral bars, "
         "jade dots and blue nested squares, each in the thread of its own spool.",
         24, 22, "rose")
def stitch_sampler(s):
    middle, back = -1.1*X, .2*Y
    s.box(-.05*X - .1*Z, (4.2, 1.6, .2), 'ink')
    inner = flow([(.74, 0), (.7, .5), (.5, .98), (.1, 1.12), (-.45, 1.14), (-.68, 1.02), (-.74, .74)], 60)
    outer = flow([(1.56, 0), (1.44, .6), (1.42, 1.2), (1.15, 1.62), (0, 1.58), (-1.15, 1.66), (-1.5, 1.42), (-1.46, .74)], 60)
    slab(s, back, inner, outer, .5, 'violet', bevel=.09)
    trim = (.5*(inner + outer))[12:46]
    s.tube(back - .25*Y + trim[:, :1]*X + trim[:, 1:]*Z, .02, 'gold', normal=Y)
    s.disc(-.68*X + back + .88*Z, .08, .12, 'gold', X)
    s.ball(-.58*X + back + .88*Z, .09, 'star')
    s.box(1.12*X + back + .05*Z, (1.1, .72, .1), 'gold')
    wheel = 1.62*X + back + 1.22*Z
    s.bar(wheel - .3*X, wheel + .08*X, .09, 'silver')
    s.ring(wheel, .44, .07, 'gold', X)
    for a in range(0, 180, 60):
        spoke = .42*(cos(radians(a))*Y + sin(radians(a))*Z)
        s.bar(wheel - spoke, wheel + spoke, .035, 'gold')
    dial = 1.06*X + back - .27*Y + .62*Z
    s.disc(dial, .25, .06, 'gold', Y)
    s.bar(dial - .05*Y, dial - .05*Y + .2*ray(125), .025, 'ink')
    s.bar(middle + back + .8*Z, middle + back + .42*Z, .08, 'silver')
    s.box(middle + back + .42*Z, (1.12, .17, .13), 'gold', edge=.03)

    cloth, length = even(flow([(0, .9, .04), (0, .4, .04), (0, -.3, .04), (0, -.7, .03), (0, -.93, -.12), (0, -.98, -.45),
                               (0, -.99, -.8), (0, -1.1, -1.12), (0, -1.32, -1.3)], 300) + middle)
    band(s, cloth, X, 1.44, .03, 'cream')

    def sew(at, long, x, wide, mat):
        """A mark of the given size whose middle lies this far from the back edge of the cloth."""
        mark(s, cloth, (at - long/2)/length, (at + long/2)/length, x, wide, mat)
    first, last = .72, length - .1
    at = first
    for long in cycle((.03, .06, .03, .09, .05, .03, .07, .04)):
        if at + long > last:
            break
        sew(at + long/2, long, -.44, .34, 'coral')
        at += long + .045
    for i, at in enumerate(np.arange(first, last, .115)):
        k = round(at/length*(len(cloth) - 1))
        up = unit(np.cross(cloth[k + 1] - cloth[k - 1], X))
        for j in range(3):
            if (3*i + 2*j + i*j) % 4:
                s.disc(cloth[k] + .115*(j - 1)*X + .03*up, .043, .03, 'jade', up)
    for at in np.arange(first + .17, last - .1, .45):
        for d in (-.14, .14):
            sew(at + d, .055, .44, .335, 'lapis')
            sew(at, .335, .44 + d, .055, 'lapis')
        sew(at, .12, .44, .12, 'lapis')
    for k, mat in enumerate(('coral', 'jade', 'lapis')):
        spool = (-.5 + .5*k)*X + back + 1.58*Z
        s.bar(spool, spool + .5*Z, .03, 'silver')
        s.disc(spool + .24*Z, .13, .3, mat)
        for z in (.07, .41):
            s.disc(spool + z*Z, .17, .04, 'gold')
        needle, guide = middle + .44*(k - 1)*X + back, middle + .15*(k - 1)*X
        s.bar(needle + .4*Z, needle + .06*Z, .022, 'silver')
        s.chain([spool - .135*Y + .24*Z, guide - .06*Y + 1.69*Z, guide - .075*Y + .82*Z, needle - .1*Y + .47*Z], .016, mat)


@edition(1004, "github:evotecit/codeglyphx", "READ IT BACK",
         "A brass arm with a red tip, like the arm of a record player, swings over the same block pattern three "
         "times: full size, half size and once with every edge melted soft.",
         -10, 36, "ice")
def read_it_back(s):
    marks = np.array([[int(c) for c in row] for row in ('1110101', '1011010', '1110011', '0100100', '1011011', '0110110', '1101001')])
    reach = 2.05
    slab(s, .05*Z, arc(.02, -193, 13, 90), arc(3.12, -193, 13, 90), .1, 'ink', Z)
    s.tube([reach*ray(a, Y) + .1*Z for a in np.linspace(-180, 0, 90)], .025, 'mint', normal=Z)

    def tile(turn, size, soft):
        out = ray(turn, Y)
        right, p, cell = np.cross(Z, out), reach*out + .1*Z, size/7
        s.box(p + .08*Z, (size*1.14, size*1.14, .16), 'bone', (0, 0, turn + 90))
        if soft:
            fine = gaussian_filter(np.kron(np.pad(marks, 1), np.ones((14, 14))), 5.5)[11:-11, 11:-11]
            g = ((np.arange(len(fine)) + 11.5)/14 - 4.5)*cell
            high = np.where(fine > .4, .16 + .24*(fine - .4), .15)
            skin(s, p + g[None, :, None]*right + g[:, None, None]*out + high[..., None]*Z, 'ink')
        else:
            for i, j in np.argwhere(marks):
                s.box(p + (j - 3)*cell*right + (i - 3)*cell*out + .19*Z, (cell*.97, cell*.97, .1), 'ink', (0, 0, turn + 90), .012)
        return p
    tile(-152, 1.5, False)
    tile(-98, .75, False)
    last = tile(-38, 1.5, True)
    s.disc(.2*Z, .42, .24, 'silver')
    s.disc(.55*Z, .2, .6, 'brass')
    d = ray(-38, Y)
    head = .95*Z
    s.tube(flow([head - .75*d, head, head + .9*d + .05*Z, head + 1.5*d, last + .75*Z, last + .42*Z]), .065, 'brass')
    s.disc(head - .72*d, .24, .4, 'bronze', d)
    s.ball(head, .22, 'gold')
    s.bar(last + .62*Z, last + .44*Z, .09, 'silver')
    s.ball(last + .33*Z, .13, 'red')


@edition(1005, "url:https://www.videojet.com/us/homepage/resources/white-papers.html", "ONE DEAD DOT",
         "One dark dot in the glowing print head leaves a coral line down the whole strip: it only nicks the bars "
         "that lie across, but it swallows a whole bar that runs along.",
         20, 34, "ember")
def one_dead_dot(s):
    path = flow([(0, 1.1, .1), (0, .62, .5), (0, .2, .44), (0, -.55, .06), (0, -1.3, -.3), (0, -1.95, -.42), (0, -2.4, -.3)], 160)
    dots = np.linspace(-1.75, 1.75, 26)
    dead = dots[17]
    band(s, path, X, 3.5, .04, 'cream')
    s.disc(.6*Y + .16*Z, .32, 3.7, 'carbon', X)
    for a, long in ((.32, .012), (.35, .02), (.385, .012), (.41, .03), (.455, .012), (.48, .02), (.515, .03), (.56, .012), (.585, .02)):
        mark(s, path, a, a + long, 0, 2.9, 'ink')
    for x, wide in ((-1.4, .12), (-1.12, .24), (-.83, .1), (-.55, .24), (-.25, .1), (-.02, .18), (.26, .22), (1.0, .1), (1.3, .26)):
        mark(s, path, .66, .93, x, wide, 'ink')
    mark(s, path, .2, .975, dead, .05, 'coral', .055)
    s.box(.55*Y + .98*Z, (4., .62, .5), 'ink')
    for k in range(4):
        s.box((.36 + .16*k)*Y + 1.34*Z, (3.9, .05, .34), 'silver', edge=.015)
    s.box(.22*Y + .84*Z, (3.8, .06, .22), 'bone', edge=.02)
    for x in dots:
        s.ball(x*X + .18*Y + .84*Z, .055, 'ink' if x == dead else 'ember')

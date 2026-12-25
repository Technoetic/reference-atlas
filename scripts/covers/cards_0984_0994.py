"""Card scenes #984 to #994: vessels, presses and seals."""
from itertools import product
from math import cos, pi, radians, sin

import numpy as np

from covers import O, TAU, X, Y, Z, basis, edition, orbit, unit

FRONT = -Y  # plates along this axis face the viewer: local x is right, local y is up
PAIRS = tuple(product((-1, 1), repeat=2))


# ---- shared joinery -------------------------------------------------------

def heading(degrees):
    """Unit vector on the ground, turning from the right (0) towards the back (90)."""
    return cos(radians(degrees))*X + sin(radians(degrees))*Y


def lathe(s, at, profile, mat, axis=Z, arc=(0, 360), side=1):
    """Turn (radius, height) points, listed upward, around an axis; side=-1 lights the inner face."""
    u, v, w = basis(axis)
    p = np.asarray(profile, float)
    d = unit(np.diff(p, axis=0))
    flat = side*np.stack([d[:, 1], -d[:, 0]], 1)
    t = np.radians(np.linspace(*arc, 97))[None, :, None]
    spoke = u*np.cos(t) + v*np.sin(t)
    for i, n in enumerate(flat):
        # neighbours that bend only a little share a normal, so curves stay smooth and corners stay sharp
        ends = [unit(n + flat[j]) if 0 <= j < len(flat) and n @ flat[j] > .8 else n for j in (i-1, i+1)]
        r, h = p[i:i+2].T[:, :, None, None]
        nr, nh = np.array(ends).T[:, :, None, None]
        s.surface(at + r*spoke + h*w, nr*spoke + nh*w, mat)


def shell(s, at, profile, thick, mat, arc, axis=Z):
    """Cut-open vessel: the outer and inner face plus the two cut edges."""
    p = np.asarray(profile, float)
    t = unit(np.gradient(p, axis=0))
    inner = p - thick*np.stack([t[:, 1], -t[:, 0]], 1)
    lathe(s, at, p, mat, axis, arc)
    lathe(s, at, inner, mat, axis, arc, -1)
    u, v, w = basis(axis)
    for a, sign in zip(np.radians(arc), (-1, 1)):
        edge = np.stack([at + q[:, :1]*(u*cos(a) + v*sin(a)) + q[:, 1:]*w for q in (p, inner)])
        s.surface(edge, np.broadcast_to(sign*(v*cos(a) - u*sin(a)), edge.shape), mat)


def flow(points, samples=90):
    """Smooth path through points (Catmull-Rom)."""
    p = np.asarray(points, float)
    p = np.vstack([2*p[0] - p[1], p, 2*p[-1] - p[-2]])
    path = []
    for x in np.linspace(0, len(p) - 3, samples):
        i = min(int(x), len(p) - 4)
        t = x - i
        a, b, c, d = p[i:i+4]
        path.append(.5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t + (3*b-a-3*c+d)*t**3))
    return np.array(path)


def soften(outline, r, count=6):
    """Round every corner of a closed outline."""
    p = np.asarray(outline, float)
    done = []
    for a, b, c in zip(np.roll(p, 1, 0), p, np.roll(p, -1, 0)):
        u, v = (b + unit(q - b)*min(r, .48*np.linalg.norm(q - b)) for q in (a, c))
        done += [(1-t)**2*u + 2*t*(1-t)*b + t*t*v for t in np.linspace(0, 1, count)]
    return np.array(done)


def ears(p):
    """Triangles of a simple counter-clockwise outline, found by clipping ears."""
    left, found = list(range(len(p))), []

    def turn(a, b, q):
        return (b[0] - a[0])*(q[..., 1] - a[1]) - (b[1] - a[1])*(q[..., 0] - a[0])
    while len(left) > 2:
        for k in range(len(left)):
            i, j, m = left[k-1], left[k], left[(k+1) % len(left)]
            a, b, c = p[i], p[j], p[m]
            rest = p[[q for q in left if q not in (i, j, m)]]
            inside = (turn(a, b, rest) > 0) & (turn(b, c, rest) > 0) & (turn(c, a, rest) > 0)
            if turn(a, b, c) >= 0 and not inside.any():
                found.append((i, j, m))
                left.pop(k)
                break
        else:
            raise ValueError('outline crosses itself')
    return found


def plate(s, outline, depth, mat, at=O, axis=FRONT, turn=0, lip=.035):
    """Extrude a closed (x, y) outline along an axis, with softened rims."""
    u, v, w = basis(axis)
    c, d = cos(radians(turn)), sin(radians(turn))
    p = np.asarray(outline, float) @ np.array([[c, d], [-d, c]])
    if (p[:, 0]*np.roll(p[:, 1], -1) - p[:, 1]*np.roll(p[:, 0], -1)).sum() < 0:
        p = p[::-1]
    way = unit(np.roll(p, -1, 0) - p)
    out = np.stack([way[:, 1], -way[:, 0]], 1)
    last, after = np.roll(out, 1, 0), np.roll(out, -1, 0)
    lip = min(lip, depth*.4)
    inset = p - lip*(out + last)/(1 + (out*last).sum(1, keepdims=True)).clip(min=.4)

    def place(q, h):
        return at + q[..., :1]*u + q[..., 1:]*v + h*w

    def pairs(a, b):
        return np.stack([a, b], 1).reshape(-1, 2)

    def shared(other):
        return unit(np.where((out*other).sum(1, keepdims=True) > .8, out + other, out))
    rim, soft = pairs(p, np.roll(p, -1, 0)), pairs(inset, np.roll(inset, -1, 0))
    n = pairs(shared(last), shared(after))
    n = n[:, :1]*u + n[:, 1:]*v
    up = np.broadcast_to(w, n.shape)
    s.surface(np.stack([place(soft, depth/2), place(rim, depth/2 - lip), place(rim, lip - depth/2), place(soft, -depth/2)]),
              np.stack([up, n, n, -up]), mat)
    for i, j, m in ears(p):
        for h in (depth/2, -depth/2):
            face = place(inset[[[i, m], [j, m]]], h)
            s.surface(face, np.broadcast_to(np.sign(h)*w, face.shape), mat)


# ---- #984 -----------------------------------------------------------------

BULB = flow([(.075, 0), (.11, .08), (.34, .28), (.58, .56), (.62, .8), (.5, 1.04), (.38, 1.13)], 36)
GLASS = np.vstack([BULB[::-1]*[1, -1], BULB[1:]])  # (radius, height) of an hourglass with its neck at height 0


def glass_radius(h, gap):
    return np.interp(np.abs(h), BULB[:, 1], BULB[:, 0]) + gap


def hourglass(s, c, front, rest, fallen):
    """Cut open towards `front`; the sand above the neck reaches up to `rest`, the sand below it to `fallen`."""
    shell(s, c, GLASS, .035, 'ice', (front + 76, front + 284))
    for h, tip in ((np.linspace(-1.12, fallen, 14), (0, fallen + .34)), (np.linspace(.02, rest, 16), (.03, rest - .2))):
        lathe(s, c, [*zip(glass_radius(h, -.05), h), tip], 'cream')
    s.bar(c + .05*Z, c + (fallen + .3)*Z, .024, 'cream')


def strapping(s, c, front):
    """Hoops and lengthwise bars around an hourglass."""
    for z in (-.95, -.62, -.3, .3, .62, .95):
        s.ring(c + z*Z, glass_radius(z, .045), .036, 'gold')
    for angle in front + 22.5 + 45*np.arange(8):
        d = heading(angle)
        s.tube(np.array([c + (r + .045)*d + z*Z for r, z in GLASS]), .025, 'gold', normal=np.cross(d, Z))


@edition(984, "doi:10.14778/3734839.3734861", "TWIN HOURGLASSES",
         "One frame turns two hourglasses over at the same moment; the plain glass and its twin, strapped with gold hoops "
         "and bars, should run alike, yet the sand in the strapped one has fallen behind.",
         -14, 16, "ice")
def twin_hourglasses(s):
    front = 270 - 14  # where the camera stands
    hourglass(s, -.86*X, front, .3, -.56)
    hourglass(s, .86*X, front, .8, -.94)
    strapping(s, .86*X, front)
    board = soften([(-1.86, -.82), (1.86, -.82), (1.86, .82), (-1.86, .82)], .5, 12)
    for z in (-1.21, 1.21):
        plate(s, board, .16, 'bronze', z*Z, Z, lip=.05)
    for x, y in ((-1.6, -.62), (-1.6, .62), (0, .62), (1.6, -.62), (1.6, .62)):
        p = x*X + y*Y
        s.bar(p - 1.15*Z, p + 1.15*Z, .055, 'silver')
        for z in (-1.09, 1.09):
            s.disc(p + z*Z, .11, .1, 'gold')


# ---- #985 -----------------------------------------------------------------

def leaf(s, root, way, face):
    """A folded leaf on a short stalk that grows along `way` and turns its upper side to `face`."""
    t, k = np.meshgrid(np.linspace(0, 1, 30), np.linspace(-1, 1, 9))
    half, t, k = (.23*np.sin(pi*t**.75))[..., None], t[..., None], k[..., None]
    skin = root + (.1 + .8*t)*way + k*half*unit(np.cross(face, way)) + .45*abs(k)*half*face - .32*t*t*Z
    n = np.cross(np.gradient(skin, axis=1), np.gradient(skin, axis=0))
    s.surface(skin, unit(n)*np.sign(n @ face)[..., None], 'jade')
    s.bar(root, root + .16*way, .035, 'olive')


def pressed_orange(s, c):
    """An orange squeezed flatter than it is wide, with fine pores in its peel."""
    size = np.array([.86, .86, .64])
    a, b = np.meshgrid(np.linspace(0, TAU, 561), np.linspace(radians(-65), pi/2, 150))
    skin = np.stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)], -1)
    rng = np.random.default_rng(985)
    waves = 74*unit(rng.normal(size=(18, 3)))
    pores = sum(np.cos(skin @ k + p)[..., None]*k for k, p in zip(waves, rng.uniform(0, TAU, 18)))
    s.surface(c + skin*size, unit(unit(skin/size) + .0002*pores), 'coral')
    leaf(s, c + [.48, -.22, .5], unit(.95*X - .2*Y + .42*Z), unit(-.8*Y + .7*Z))


def pressing_ram(s, c):
    """The cup that presses, its rod in the guide, and the screwed collar that stops it."""
    a = np.linspace(radians(60), pi/2, 20)
    cup = np.stack([.9*np.cos(a), 1.64 + .68*np.sin(a)], 1)
    lathe(s, c, cup, 'silver')
    s.ring(c + cup[0, 1]*Z, cup[0, 0], .045, 'silver')
    s.bar(c + 2.2*Z, c + 3.3*Z, .07, 'silver')
    s.disc(c + 2.56*Z, .19, .26, 'olive')
    collar = c + 2.78*Z
    s.disc(collar, .24, .17, 'gold')
    s.bar(collar, collar - .5*Y, .05, 'gold')
    s.ball(collar - .52*Y, .09, 'gold')


def long_lever(s, pivot, end):
    d = unit(end - pivot)
    s.bar(pivot - .16*d, end, .075, 'silver')
    s.disc(pivot, .17, .2, 'gold', FRONT)
    grip = [(.08, 0), (.12, .06), (.125, .35), (.15, .65), (.12, .82), (0, .89)]
    lathe(s, end - .75*d, flow(grip, 40), 'red', d)


def juice_glass(s, c):
    lathe(s, c, [(.25, 0), (.28, .05)], 'ice')
    lathe(s, c, [(.28, .05), (.33, .45), (0, .46)], 'ember')
    lathe(s, c, [(.33, .45), (.345, .57)], 'ice')
    s.ring(c + .57*Z, .345, .02, 'ice')
    s.bar(c + .68*Z, c + .45*Z, .03, 'ember')


def orange_half(s, c, n):
    """Half an orange with its nine segments turned to `n`."""
    a = np.linspace(-pi/2, 0, 16)
    lathe(s, c, np.stack([.52*np.cos(a), .52*np.sin(a)], 1), 'coral', n)
    s.disc(c, .5, .03, 'cream', n)
    s.ring(c, .5, .03, 'coral', n)
    for i in range(9):
        t = np.radians(np.linspace(40*i + 5, 40*i + 35, 7))
        wedge = [(.09*cos(t[3]), .09*sin(t[3])), *zip(.42*np.cos(t), .42*np.sin(t))]
        plate(s, soften(wedge, .04, 3), .04, 'coral', c + .03*n, n, lip=.012)


@edition(985, "url:https://claude.dev/blog/getting-the-most-out-of-opus-5-6", "LAST DROP LEVER",
         "A long lever squeezes an oversized coral orange until its juice fills the glass below, while a gold collar "
         "on the rod fixes how far the lever may go before enough is enough.",
         17, 15, "olive")
def last_drop_lever(s):
    c = .25*X
    plate(s, soften([(-1.6, -.85), (2., -.85), (2., .75), (-1.6, .75)], .4), .18, 'olive', -.09*Z, Z, lip=.05)
    frame = [(-1.5, 0), (-.66, 0), (-.82, .8), (-.36, 1.02), (-.36, 1.2), (-.84, 1.26), (-.88, 2.36), (.12, 2.46),
             (.12, 2.66), (-.84, 2.74), (-.84, 3.26), (-1.24, 3.26), (-1.3, 2.2), (-1.32, .8)]
    plate(s, soften(frame, .14), .34, 'olive', lip=.05)
    lathe(s, c, [(.1, .66), (.13, .82), (.38, .94), (.62, 1.14), (.66, 1.23), (.58, 1.23)], 'silver')
    s.ring(c + 1.08*Z, .57, .065, 'olive')
    pressed_orange(s, c + 1.64*Z)
    pressing_ram(s, c)
    long_lever(s, -1.04*X - .27*Y + 3.04*Z, 2.6*X - .27*Y + 3.59*Z)
    s.bar(c + 3.24*Z, c + 3.24*Z - .4*Y, .07, 'gold')
    juice_glass(s, c)
    orange_half(s, 1.45*X - .3*Y + .5*Z, unit(-Y + .3*X + .35*Z))


# ---- #986 -----------------------------------------------------------------

def sleeve(s, at, long, wide, tall):
    """The outer part of a matchbox: striking strips on its sides and a label on top."""
    for e in (-1, 1):
        s.box(at + e*(tall/2 - .03)*Z, (long, wide, .06), 'lapis', edge=.02)
        s.box(at + e*(wide/2 - .03)*Y, (long, .06, tall), 'lapis', edge=.02)
        s.box(at + e*(wide/2 + .005)*Y, (long - .2, .03, tall - .16), 'rust', edge=.01)
    top = at + (tall/2 + .03)*Z
    s.box(top - .02*Z, (long - .2, wide - .2, .03), 'cream', edge=.01)
    s.disc(top - .56*X, .27, .03, 'gold')
    for y, w in ((.25, .8), (.02, 1.), (-.21, .56)):
        s.box(top + (-.16 + w/2)*X + y*Y, (w, .12, .03), 'ink', edge=.01)


def tray(s, at, long, wide, tall):
    s.box(at - (tall/2 - .02)*Z, (long, wide, .04), 'bone', edge=.015)
    for e in (-1, 1):
        s.box(at + e*(wide/2 - .02)*Y, (long, .04, tall), 'bone', edge=.015)
        s.box(at + e*(long/2 - .02)*X, (.04, wide, tall), 'bone', edge=.015)


@edition(986, "github:mapping-commons/sssom", "MATCHING MATCHBOXES",
         "Two matchboxes carry the same label and are strapped together as equals, but the opened trays show "
         "coral-tipped matches in one and jade beads in the other.",
         -22, 38, "lapis")
def matching_matchboxes(s):
    left, right = .66*Y - .12*X, -.66*Y + .12*X
    for at, slide in ((left, -1.2), (right, 1.2)):
        sleeve(s, at, 1.9, 1.24, .5)
        tray(s, at + slide*X, 1.86, 1.08, .34)
    rng = np.random.default_rng(986)
    for i in range(16):
        row, col = divmod(i, 8)
        p = left + (rng.uniform(-.05, .02) - 1.2)*X + (.123*col + .05*row - .43)*Y + (.11*row - .07)*Z
        s.bar(p - .72*X, p + .8*X, .042, 'cream')
        s.ball(p - .75*X, .075, 'coral')
    for i, j in product(range(6), range(4)):
        s.ball(right + (1.95 - .27*i - .1*(j % 2))*X + (.253*j - .38)*Y + .03*(rng.random() - 1)*Z, .13, 'jade')
    band = soften([(-1.32, -.29), (1.32, -.29), (1.32, .31), (-1.32, .31)], .07, 5)
    loop = np.array([y*Y + z*Z for y, z in np.vstack([band, band[:2]])])
    for x in (.63, .72, .81):
        s.tube(loop + x*X, .05, 'gold', normal=X)


# ---- #987 -----------------------------------------------------------------

def cube_frame(s, c, a):
    """Rods along the edges of a cube with half side `a`, and a ball on every corner."""
    for p, q in ((X, Y), (Y, Z), (Z, X)):
        for i, j in PAIRS:
            corner, r = c + a*(i*p + j*q), np.cross(p, q)
            s.bar(corner - a*r, corner + a*r, .06, 'gold')
    for corner in product((-a, a), repeat=3):
        s.ball(c + corner, .11, 'gold')


def upturned_bottle(s, p, r, h):
    s.disc(p + .06*Z, r*.62, .16, 'gold')
    body = [(.4*r, .1), (.45*r, .19), (.84*r, .28), (r, .42), (r, h - .24), (.93*r, h - .1), (.62*r, h), (0, h + .03)]
    lathe(s, p, flow(body, 50), 'lapis')
    for z in np.arange(.46, h - .2, .2):
        s.ring(p + z*Z, r, .025, 'silver')


def porthole(s, p):
    """A round window with the drink standing halfway up in it."""
    s.disc(p, .33, .1, 'gold', FRONT, .25)
    s.disc(p, .26, .06, 'ink', FRONT)
    half = np.radians(np.linspace(186, 354, 24))
    plate(s, np.stack([.25*np.cos(half), .25*np.sin(half)], 1), .08, 'mint', p, lip=.01)


def pouring_tap(s, p):
    nose, stem = p - .5*Y, p - .32*Y
    s.disc(p - .04*Y, .17, .1, 'gold', FRONT)
    s.bar(p, nose, .08, 'silver')
    s.bar(nose + .08*Z, nose - .2*Z, .08, 'silver')
    s.bar(nose - .2*Z, nose - .64*Z, .032, 'mint')
    s.bar(stem, stem + .24*Z, .04, 'silver')
    s.bar(stem + .24*Z - .17*X, stem + .24*Z + .17*X, .06, 'coral')


def three_glasses(s, p):
    """A tumbler, a mug and a goblet, all with the same drink."""
    lathe(s, p - .62*X, [(.19, 0), (.24, .6)], 'ice')
    lathe(s, p, [(.14, 0), (.27, .1), (.3, .42)], 'cream')
    s.ring(p + .33*X + .22*Z, .12, .04, 'cream', Y)
    lathe(s, p + .62*X, [(.2, 0), (.05, .06), (.05, .24), (.22, .32), (.28, .5)], 'gold')
    for x, r, level in ((-.62, .225, .52), (0, .275, .36), (.62, .255, .45)):
        s.disc(p + x*X + level*Z, r, .05, 'mint')


@edition(987, "github:cube-js/cube", "THREE TAP CUBE",
         "Three blue bottles of different sizes drain into one cube, and every tap on its face serves the same glowing "
         "drink whatever glass is held below it; two gold patches are freshly bolted to its side.",
         24, 17, "gold")
def three_tap_cube(s):
    a = .95
    c = (a + .1)*Z
    s.box(c, (2*a, 2*a, 2*a), 'bronze', edge=.08)
    cube_frame(s, c, a)
    for x, y, r, h in ((-.42, .3, .46, 1.2), (.5, .42, .4, .9), (.28, -.5, .33, .64)):
        upturned_bottle(s, c + a*Z + x*X + y*Y, r, h)
    porthole(s, c - a*Y + .5*Z)
    grate = -(a + .56)*Y
    s.box(grate - .05*Z, (2.3, .96, .1), 'silver')
    for x in np.linspace(-.95, .95, 12):
        s.box(grate + x*X + .003*Z, (.07, .72, .02), 'ink', edge=.01)
    for x in (-.62, 0, .62):
        pouring_tap(s, x*X - a*Y + 1.02*Z)
    three_glasses(s, -(a + .5)*Y)
    for y, z, turn in ((-.34, .4, 8), (.32, -.3, -12)):
        patch = c + (a + .02)*X + y*Y + z*Z
        s.box(patch, (.06, .66, .54), 'gold', (turn, 0, 0), edge=.02)
        for i, j in PAIRS:
            s.ball(patch + i*.24*Y + j*.18*Z + .03*X, .045, 'silver')


# ---- #988 -----------------------------------------------------------------

def gravel_tray(s):
    s.box(-.3*Z, (4.6, 1.7, .12), 'silver', edge=.04)
    for e in (-1, 1):
        s.box(e*.82*Y - .12*Z, (4.6, .09, .3), 'silver', edge=.03)
        s.box(e*2.26*X - .12*Z, (.09, 1.7, .3), 'silver', edge=.03)
    s.box(-.17*Z, (4.4, 1.56, .2), 'carbon', edge=.05)
    rng = np.random.default_rng(988)
    for _ in range(520):
        size = rng.uniform(.1, .24)
        p = rng.uniform(-2.1, 2.1)*X + rng.uniform(-.68, .68)*Y + rng.uniform(-.09, .0)*Z
        sizes = size*rng.uniform(.7, 1.2, 3)
        mat = 'violet' if rng.random() < .08 else ('carbon', 'ink')[rng.integers(2)]
        s.box(p, sizes, mat, rng.uniform(0, 90, 3), edge=.03)


def syringe(s, tip, d):
    """A cut-open syringe along `d` with a coil of the wave still inside."""
    s.bar(tip, tip + .62*d, .03, 'silver')
    lathe(s, tip, [(.05, .5), (.09, .62), (.2, .7), (.34, .8)], 'gold', d)
    shell(s, tip, [(.36, .8), (.36, 2.1)], .045, 'ice', (330, 530), d)
    s.disc(tip + 2.1*d, .46, .09, 'silver', d, .1)
    s.disc(tip + 1.7*d, .3, .16, 'ink', d)
    s.bar(tip + 1.7*d, tip + 2.75*d, .075, 'silver')
    s.disc(tip + 2.79*d, .34, .1, 'silver', d)
    u, v, _ = basis(d)
    t = np.linspace(0, 1, 160)[:, None]
    s.tube(tip + (.86 + .7*t)*d + .18*(u*np.cos(TAU*4*t) + v*np.sin(TAU*4*t)), .04, 'rose')


def chirp(x):
    """Height of the wave: louder and faster towards the merger at x = .95, then gone."""
    q = (x + 1.6)/3.
    loud = np.where(x < .95, .26 + .62*((x + 1.6)/2.55).clip(0)**1.5, .88*np.exp(-(x - .95)/.09))
    return loud*np.sin(TAU*(1.9*q + 2.1*q*q))


@edition(988, "arxiv:2506.19990", "INJECTED WAVE",
         "A syringe injects one known glowing wave into a tray of dark gravel, and three gold hoops go looking for it: "
         "two have closed around a crest, while the third stands empty.",
         14, 29, "violet")
def injected_wave(s):
    gravel_tray(s)
    syringe(s, -1.6*X, unit(-.4*X + .12*Y + .9*Z))
    x = np.linspace(-1.6, 1.2, 360)
    z = chirp(x)
    s.tube(np.stack([x, 0*x, z.clip(-.18) - .02], 1), .05, 'rose', normal=Y)
    crests = [(x[i], z[i] - .08) for i in range(1, len(x) - 1) if z[i] > max(z[i-1], z[i+1], .3)]
    for at, h in (crests[-3], crests[-1], (1.85, .5)):
        s.ring(at*X + h*Z, .3, .05, 'gold', unit(.5*X - .85*Y))
        s.bar(at*X - .1*Z, at*X + (h - .3)*Z, .045, 'gold')


# ---- #989 -----------------------------------------------------------------

def ribbed_sheet(s, corner, run, rise, out, length, height, mat):
    """Thin trapezoid sheet metal; its ribs follow `rise` and stand out towards `out`."""
    ribs = round(length/.2)
    rib = np.array([(0, 0), (.05, 0), (.08, .06), (.15, .06), (.18, 0)])
    path = np.vstack([*(rib + [.2*i, 0] for i in range(ribs)), (.2*ribs, 0)])*[length/ribs/.2, 1]
    for (a, b), (c, d) in zip(path, path[1:]):
        foot = np.array([corner + a*run + b*out, corner + c*run + d*out])
        grid = np.stack([foot, foot + height*rise])
        s.surface(grid, np.broadcast_to(unit((c - a)*out - (d - b)*run), grid.shape), mat)


def flattened_container(s, c, turn, long, wide):
    """What is left of a used container: one ribbed sheet and the plates of its corners."""
    run, side = heading(turn), heading(turn + 90)
    s.box(c, (long + .1, wide + .1, .04), 'rust', (0, 0, turn), edge=.02)
    ribbed_sheet(s, c - long/2*run - wide/2*side + .02*Z, run, side, Z, long, wide, 'rust')
    for i, j in PAIRS:
        s.box(c + i*long/2*run + j*wide/2*side + .03*Z, (.22, .22, .07), 'silver', (0, 0, turn), edge=.02)


def container(s, c, turn, long, wide, tall):
    """Ribbed walls and roof in a frame of beams with cast corners; the end towards `turn` is open."""
    along, across = long/2*heading(turn), wide/2*heading(turn + 90)
    up = tall/2*Z

    def beam(p, sizes, mat='coral'):
        s.box(c + p, sizes, mat, (0, 0, turn), edge=.02)
    ribbed_sheet(s, c - along - across - up, unit(along), Z, -unit(across), long, tall, 'coral')
    ribbed_sheet(s, c - along - across + up, unit(along), unit(across), Z, long, wide, 'coral')
    beam(across*(1 - .06/wide), (long, .05, tall))
    beam(-along*(1 - .06/long), (.05, wide, tall))
    beam(.03*Z - up, (long, wide, .06), 'bronze')
    beam(up - .03*Z, (long, wide, .04))
    for i, j in PAIRS:
        beam(i*across + j*up, (long, .12, .12))
        beam(i*along + j*across, (.12, .12, tall))
        for k in (-1, 1):
            beam(i*along + j*across + k*up, (.19, .19, .19), 'silver')
    for k in (-1, 1):
        beam(along + k*up, (.12, wide, .12))


def open_door(s, hinge, turn, tall):
    """A door leaf with two locking rods on the side towards the viewer; returns the middle of the outer rod."""
    way = heading(turn)
    s.box(hinge + .34*way, (.62, .07, tall), 'coral', (0, 0, turn), edge=.02)
    for q in (.2, .5):
        rod = hinge + q*way + .06*heading(-45)
        s.bar(rod - .56*Z, rod + .56*Z, .03, 'silver')
    return rod


def wired_drum(s, drum, turn):
    """The database drum and the small tester that is plugged into it."""
    along, across = heading(turn), heading(turn + 90)
    for i in (-1, 0, 1):
        s.disc(drum + .36*i*Z, .45, .31, 'lapis')
        s.disc(drum + .36*i*Z, .4, .36, 'silver')
    plug, test = drum + .44*unit(along - .5*across), drum + 1.5*along - .62*across - 1.04*Z
    s.box(test, (.52, .44, .36), 'ink', (0, 0, turn), edge=.02)
    s.disc(test + .19*Z, .17, .06, 'gold')
    s.ball(test + .27*Z, .14, 'mint')
    s.disc(plug, .11, .12, 'gold', along)
    s.tube(flow([plug, plug + .3*along - .1*Z, plug + .46*along - .55*Z,
                 test + .5*across + .1*Z, test + .2*across - .05*Z]), .04, 'gold')


@edition(989, "github:docker-library/postgres", "THROWAWAY CONTAINER",
         "A shipping container stands open on the flattened remains of those used before it; the blue database drum inside "
         "is wired to a small tester whose lamp glows for this one connection.",
         34, 23, "rust")
def throwaway_container(s):
    long, wide, tall, turn = 2.5, 1.3, 1.36, -16
    along, across, c = heading(turn), heading(turn + 90), tall/2*Z
    for i, (x, y, spin) in enumerate(((.16, -.1, 9), (-.12, .05, -7), (.1, -.06, 4), (-.02, 0, -2))):
        flattened_container(s, x*X + y*Y + (.125*i - .51)*Z, turn + spin, long, wide)
    container(s, c, turn, long, wide, tall)
    end = c + long/2*along
    open_door(s, end + (wide/2 + .02)*across, turn + 14, tall - .08)
    rod = open_door(s, end - (wide/2 + .02)*across, turn - 132, tall - .08)
    out = heading(-45)  # the seal that closed the doors still hangs on its rod
    s.ring(rod - .02*Z + .03*out, .1, .02, 'gold', out)
    s.disc(rod - .26*Z + .05*out, .17, .06, 'gold', out)
    wired_drum(s, end - .5*along, turn)


# ---- #990 -----------------------------------------------------------------

BOWL = flow([(.6, .06), (1.1, .16), (1.44, .44), (1.57, .86), (1.62, 1.36)], 60)  # (radius, height) of the outer face


def on_bowl(angle, height, lift=0.):
    """Points on the bowl at angles in degrees and heights from 0 (foot) to 1 (rim), and the way they face."""
    a, q = np.radians(angle), np.asarray(height)*(len(BOWL) - 1)
    out = np.stack([np.cos(a), np.sin(a), 0*a], -1)
    r, z = (np.interp(q, np.arange(len(BOWL)), column)[..., None] for column in BOWL.T)
    return (r + lift)*out + z*Z, out


def drift(rng, count, span=7):
    """Noise smoothed over `span` samples."""
    return np.convolve(rng.normal(size=count + span - 1), np.ones(span)/span, 'valid')


def gold_seam(s, rng, knots, r, lift=0.):
    """A crooked seam along (angle, height) knots."""
    knots = np.asarray(knots, float)
    t = np.linspace(0, len(knots) - 1, 12*(len(knots) - 1) + 1)
    a, h = (np.interp(t, np.arange(len(knots)), k) for k in knots.T)
    a[1:-1] += .45*drift(rng, len(t) - 2, 3)
    path, out = on_bowl(a, h, lift)
    s.tube(path, r*(1 + .4*drift(rng, len(t)))[:, None, None], 'gold', normal=out)


def gold_seams(s):
    rng = np.random.default_rng(990)
    a = [(229, 1), (237, .8), (230, .6), (241, .42), (238, .24), (246, .08)]
    b = [(266, 1), (260, .82), (269, .62), (259, .46), (265, .28), (260, .08)]
    c = [(303, 1), (293, .82), (300, .66), (288, .5), (292, .3), (283, .1)]
    for knots in (a, b, c):
        gold_seam(s, rng, knots, .05)
    for knots in ([a[2], (249, .66), (257, .54), b[2]], [b[3], (275, .42), c[3]], [a[1], (222, .7), (210, .78), (203, 1)],
                  [c[2], (314, .58), (324, .76), (331, 1)], [a[3], (251, .34), b[4]]):
        gold_seam(s, rng, knots, .034)
    for knots in ([(62, 1), (70, .92), (64, .8)], [(112, 1), (104, .92), (110, .8)], [(160, 1), (152, .9), (156, .8)]):
        gold_seam(s, rng, knots, .04, -.09)


def gold_chip(s):
    """A piece of the rim that was lost altogether and is filled with gold."""
    angles = np.linspace(203.5, 236, 30)
    edge = np.interp(angles, [203, 210, 222, 237], [1, .78, .7, .8])
    right = np.interp(edge, [.8, 1], [236, 229])
    rows = [on_bowl(np.minimum(angles, right), edge + (1 - edge)*k, .012) for k in np.linspace(0, 1, 6)]
    s.surface(np.stack([p for p, _ in rows]), np.stack([n for _, n in rows]), 'gold')


def gooseneck(s, d):
    """A pipe that rises beside the bowl and pours over its rim."""
    path = [1.8*d, 1.8*d + 1.3*Z, 1.78*d + 1.94*Z, 1.5*d + 2.26*Z, 1.2*d + 2.12*Z, 1.12*d + 1.86*Z]
    s.tube(flow(path), .06, 'silver', normal=np.cross(d, Z))
    s.disc(1.8*d + .05*Z, .13, .1, 'silver')
    s.disc(1.12*d + 1.84*Z, .085, .1, 'silver')
    s.bar(1.12*d + 1.84*Z, 1.12*d + 1.08*Z, .03, 'ice')
    s.ring(1.12*d + 1.1*Z, .13, .014, 'star')


@edition(990, "url:https://www.pgbouncer.org/2026/12/pgbouncer-1-26-2", "GOLD MENDED POOL",
         "A wide blue bowl that had cracked in several places is whole again, every crack closed with a seam of gold, "
         "so six thin streams can pour into this one shared pool without a leak.",
         -10, 21, "gold")
def gold_mended_pool(s):
    s.disc(-.05*Z, 1.98, .12, 'ink')
    s.disc(.03*Z, .66, .08, 'lapis')
    lathe(s, O, BOWL, 'lapis')
    lathe(s, O, BOWL - [.09, 0], 'lapis', side=-1)
    lathe(s, O, [(1.62, 1.36), (1.575, 1.385), (1.53, 1.36)], 'lapis')
    s.disc(1.08*Z, 1.48, .03, 'ice')
    gold_seams(s)
    gold_chip(s)
    for angle in range(25, 156, 26):
        gooseneck(s, heading(angle))


# ---- #991 -----------------------------------------------------------------

def printed_clay(s, first):
    """A ring of clay with ribs pressed into it, clockwise from the angle `first`, each wider and shallower than the last."""
    lines = np.radians([3, 9, 20, 25, 37, 48, 54, 68, 82, 91, 108, 127, 140, 163, 190, 214, 244])
    width = .017*np.exp(.5*lines**1.3)
    a = np.linspace(0, TAU, 2401)
    r = np.linspace(.5, 1.84, 12)[:, None]
    off = (a[:, None] - lines + pi) % TAU - pi
    dent = sum(.17*(.017/w)**.62*np.exp(-.5*(d*r/w)**2) for d, w in zip(off.T, width))
    clay = np.stack([r*np.cos(radians(first) - a), r*np.sin(radians(first) - a), -dent], -1)
    n = unit(np.cross(np.gradient(clay, axis=1), np.gradient(clay, axis=0)))
    s.surface(clay, n*np.sign(n[..., 2:]), 'cream')


def roller_seal(s, c, d):
    """A ribbed cylinder between two caps, with its axle along `d`."""
    s.disc(c, .5, 1., 'lapis', d)
    u, v, _ = basis(d)
    for a in np.radians((0, 27, 42, 80, 96, 136, 176, 190, 235, 275, 292, 334)):
        rib = c + .5*(u*cos(a) + v*sin(a))
        s.bar(rib - .48*d, rib + .48*d, .045, 'gold')
    for e in (-1, 1):
        s.disc(c + e*.54*d, .55, .09, 'silver', d)
    s.disc(c + .64*d, .14, .14, 'gold', d)


@edition(991, "arxiv:2605.16491", "LINES SPUN SMOOTH",
         "A blue roller seal circles a gold post in a dish of clay: the lines it pressed while it was slow are narrow and deep, "
         "but as it runs faster they widen, grow shallow and vanish into one smooth blur.",
         20, 36, "bronze")
def lines_spun_smooth(s):
    now = 350  # where the seal has come to after almost one round, clockwise seen from above
    printed_clay(s, now - 16)
    lathe(s, O, [(1.5, -.42), (1.8, -.34), (1.93, -.16), (1.98, .1)], 'silver')
    lathe(s, O, [(1.84, -.2), (1.88, .1)], 'silver', side=-1)
    s.ring(.1*Z, 1.93, .06, 'silver')
    s.disc(O, .5, .16, 'gold')
    s.bar(O, 1.12*Z, .13, 'gold')
    s.ball(1.2*Z, .22, 'gold')
    d, axle = heading(now), .56*Z
    s.disc(axle, .24, .3, 'gold')
    s.bar(axle, axle + 2.02*d, .075, 'silver')
    roller_seal(s, axle + 1.2*d, d)
    for r, near, far in ((1.02, 48, 74), (1.32, 44, 88), (1.62, 40, 102)):
        s.ring(.3*Z, r, .026, 'star', Z, (now + near, now + far))


# ---- #992 -----------------------------------------------------------------

ORDER = ('jade', 'cream', 'coral', 'lapis')  # of the layers in every bar, from the bottom up


def layered_bar(s, p):
    for i, mat in enumerate(ORDER):
        s.box(p + (.06 + .12*i)*Z, (.92, .6, .118), mat, edge=.025)


def jumbled_dish(s, p, places):
    """A dish with one piece of each colour at the given (x, y, turn)."""
    lathe(s, p, [(.3, 0), (.5, .1), (.56, .2)], 'silver')
    lathe(s, p, [(.05, .05), (.46, .12), (.52, .2)], 'silver', side=-1)
    s.ring(p + .2*Z, .54, .03, 'silver')
    for mat, (x, y, turn) in zip(ORDER, places):
        s.box(p + x*X + y*Y + .26*Z, (.27, .27, .27), mat, (turn/3, 12, turn), edge=.04)


def press_screw(s, c):
    """The ram and its screw, turned by a crossbar with two heavy balls."""
    s.box(c + .92*Z, (1.04, .7, .13), 'silver', edge=.03)
    s.disc(c + 1.2*Z, .24, .46, 'silver')
    s.bar(c + 1.2*Z, c + 2.86*Z, .11, 'silver')
    for z in np.arange(2.46, 2.76, .07):
        s.ring(c + z*Z, .115, .022, 'silver')
    s.disc(c + 2.38*Z, .27, .16, 'gold')
    top, d = c + 2.86*Z, heading(-20)
    s.disc(top, .2, .2, 'gold')
    s.bar(top - 1.4*d, top + 1.4*d, .075, 'silver')
    for e in (-1, 1):
        s.ball(top + e*1.4*d, .32, 'gold', 48)
    s.bar(top + 1.4*d, top + 1.4*d - .85*Z, .07, 'bronze')


@edition(992, "doi:10.17487/rfc8785", "FIXED ORDER PRESS",
         "Two dishes hold the same four coloured pieces in a different jumble, and a red screw press turns each of them into "
         "exactly the same layered bar: one lies under the ram, its twin stands in front.",
         17, 21, "red")
def fixed_order_press(s):
    s.box(-.09*Z - .1*Y, (4.5, 2.7, .18), 'ink', edge=.08)
    frame = [(-1.2, 0), (.95, 0), (.95, .36), (-.3, .46), (-.46, .85), (-.46, 1.3), (-.25, 1.62), (.72, 1.68), (.82, 1.85),
             (.8, 2.2), (.6, 2.34), (-.55, 2.3), (-1., 1.92), (-1.12, 1.2), (-1.08, .45), (-1.2, .3)]
    plate(s, soften(frame, .16), .66, 'red', .35*Y, lip=.06)
    press_screw(s, .4*X + .35*Y)
    layered_bar(s, .4*X + .35*Y + .37*Z)
    layered_bar(s, 1.55*X - .85*Y)
    jumbled_dish(s, -1.62*X - .1*Y, ((-.2, .12, 20), (.2, .16, 60), (-.16, -.2, 0), (.2, -.17, 35)))
    jumbled_dish(s, -1.0*X - 1.0*Y, ((.19, -.19, 50), (-.2, .15, 0), (.2, .18, 10), (-.18, -.18, 70)))


# ---- #993 -----------------------------------------------------------------

BOTTLE = flow([(.6, -1.86), (.72, -1.8), (.76, -1.66), (.76, -.7), (.76, .25), (.7, .55), (.5, .83), (.3, 1.03),
               (.24, 1.25), (.235, 1.75)], 80)  # (radius, x) of the glass, which lies along X


def dipped_wax(s):
    """Wax over the neck, whose lower edge ran down in uneven drips, and the lump that closes the mouth."""
    u, v, _ = basis(X)
    a = np.radians(np.arange(0, 361, 3))
    edge = np.full(len(a), 1.34)
    for middle, reach in ((196, .3), (236, .42), (272, .2), (306, .34), (345, .2), (40, .3), (90, .35), (145, .22)):
        edge -= reach*np.exp(-((np.degrees(a) - middle)/13)**4)
    k = np.linspace(0, 1, 40)[:, None]
    x = 1.72 + (edge - 1.72)*k
    r = np.interp(x, BOTTLE[:, 1], BOTTLE[:, 0]) + .06*(1 - k**6)**.5
    spoke = u*np.cos(a)[:, None] + v*np.sin(a)[:, None]
    skin = r[..., None]*spoke + x[..., None]*X
    n = unit(np.cross(np.gradient(skin, axis=0), np.gradient(skin, axis=1)))
    s.surface(skin, n*np.sign((n*spoke).sum(-1, keepdims=True)), 'red')
    lump = [(.29, 1.7), (.35, 1.77), (.35, 1.88), (.28, 1.95), (.27, 2.1), (.2, 2.18), (0, 2.2)]
    lathe(s, O, flow(lump, 40), 'red', X)


def unrolled_letter(s):
    """A sheet sagging between its two rolls, with four lines on it."""
    top, low = .02*Y + .4*Z, -.24*Y - .36*Z
    n = unit(np.cross(X, top - low))

    def sheet(q, dip):
        return low + (top - low)*q - dip*(1 - 4*(q - .5)**2)*n
    for p in (top, low):
        s.disc(p - .55*X, .12, 1.96, 'cream', X)
    page = np.array([[x*X + sheet(q, .1) + .02*n for q in np.linspace(0, 1, 14)] for x in (-1.5, .4)])
    s.surface(page, np.broadcast_to(n, page.shape), 'bone')
    tilt = np.degrees(np.arctan2(.26, .76))
    for q, a, b in ((.76, -1.36, .24), (.62, -1.36, .05), (.48, -1.36, .28), (.34, -1.36, -.5)):
        s.box((a + b)/2*X + sheet(q, .06), (b - a, .04, .055), 'ink', (-tilt, 0, 0), edge=.01)


def bottle_rest(s):
    s.box(-.6*X - 1.14*Z, (2.4, 1.8, .15), 'bronze')
    hollow = [(.8*cos(a), .8*sin(a)) for a in np.radians(np.linspace(-42, 42, 24))]
    for x in (-1.3, .1):
        plate(s, [(1.08, -.72), (.5, -.72), *hollow, (.5, .72), (1.08, .72)], .2, 'bronze', x*X, X)


def hanging_seal(s, neck):
    """A stamped lump of wax on a gold cord around the neck."""
    seal, face = neck + .07*X - .46*Y - .74*Z, unit(FRONT + .1*X + .3*Z)
    s.ring(neck, .32, .035, 'gold', X)
    for e in (-1, 1):
        s.tube(flow([neck - .32*Y - .05*Z, neck + (.03 + .06*e)*X - .42*Y - .28*Z, seal + .05*e*X + .2*Z]), .028, 'gold')
    a = np.linspace(0, TAU, 60, endpoint=False)
    blob = .38*(1 + .05*np.sin(3*a + 1) + .035*np.sin(5*a))
    plate(s, np.stack([blob*np.cos(a), blob*np.sin(a)], 1), .12, 'red', seal, face, lip=.045)
    s.ring(seal + .05*face, .26, .03, 'red', face)
    s.ball(seal + .05*face, .06, 'red')
    for ray in orbit(10, 1, face):
        s.bar(seal + .07*face + .08*ray, seal + .07*face + .19*ray, .018, 'red')


@edition(993, "url:https://w3.org/tr/vc-data-integrity", "BOTTLED LETTER",
         "A letter lies unrolled inside a green bottle whose neck is dipped in red wax and tied with a stamped seal: "
         "anyone can read it, but nobody can change it without breaking the wax.",
         15, 19, "jade")
def bottled_letter(s):
    shell(s, O, BOTTLE, .045, 'jade', (312, 548), X)
    s.disc(-1.8*X, .7, .08, 'jade', X)
    unrolled_letter(s)
    dipped_wax(s)
    hanging_seal(s, 1.55*X)
    bottle_rest(s)


# ---- #994 -----------------------------------------------------------------

def edwards_mark(r):
    """Outline of an Edwards curve x2 + y2 = 1 - 60 x2 y2, the family behind Ed25519."""
    a = np.linspace(0, TAU, 96, endpoint=False) + TAU/192
    k = 60*(np.cos(a)*np.sin(a))**2
    q = np.sqrt((np.sqrt(1 + 4*k) - 1)/(2*k))
    return r*np.stack([q*np.cos(a), q*np.sin(a)], 1)


def open_die(s, e, mark, thick, lift):
    """One half of the tongs, on the left (e=-1) or right (e=1) of the hinge, with its mark raised by `lift`."""
    n, way = unit(Z - e*.24*X), unit(e*X + .24*Z)
    c = .86*way + .02*Z
    s.disc(c, .78, .22, 'silver', n)
    s.ring(c + .11*n, .72, .045, 'gold', n)
    plate(s, edwards_mark(.62), thick, mark, c + lift*n, n, lip=.03)
    s.bar(c + .74*way, c + 1.16*way, .1, 'silver')
    grip = [(.1, 0), (.14, .06), (.12, .2), (.155, .5), (.145, .8), (.1, .95), (0, .99)]
    lathe(s, c + 1.1*way, flow(grip, 40), 'violet', way)


def sealed_page(s, page, turn):
    """A written page with the struck seal and its two ribbons in the corner."""
    along, across = heading(turn), heading(turn + 90)
    s.box(page, (3., 1.44, .05), 'cream', (0, 0, turn), edge=.02)
    for y, a, b in ((.44, -1.24, .2), (.2, -1.24, .34), (-.04, -1.24, .1), (-.28, -1.24, .28), (-.5, -1.24, -.5)):
        s.box(page + (a + b)/2*along + y*across + .03*Z, (b - a, .08, .03), 'ink', (0, 0, turn), edge=.01)
    seal = page + .92*along + .08*across + .08*Z
    for spin in (-14, 16):
        ribbon = [(-.13, 0), (.13, 0), (.15, -.98), (0, -.84), (-.15, -.98)]
        plate(s, ribbon, .03, 'violet', seal - .04*Z, Z, turn + spin, lip=.01)
    s.disc(seal, .5, .12, 'gold')
    s.disc(seal + .05*Z, .41, .05, 'bronze')
    plate(s, edwards_mark(.37), .06, 'gold', seal + .09*Z, Z, turn, lip=.02)


@edition(994, "url:https://w3.org/tr/vc-di-eddsa", "OPEN SEAL TONGS",
         "Sealing tongs lie open to show their two round dies, one with a raised four-pointed mark and one with the same mark "
         "hollowed out; the gold seal struck between them now sits on a cream page.",
         -10, 44, "ice")
def open_seal_tongs(s):
    open_die(s, -1, 'gold', .14, .15)
    open_die(s, 1, 'ink', .03, .115)
    for y in (-.3, 0, .3):
        s.disc(y*Y + .02*Z, .12, .27, 'gold' if y else 'silver', Y)
    sealed_page(s, .1*X - 1.78*Y - .1*Z, 5)

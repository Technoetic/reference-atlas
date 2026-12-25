"""Card scenes #869 to #891: towers, stacks and staircases, one per public source."""
from math import cos, pi, sin

import numpy as np

from art_studio import basis, rotation
from covers import TAU, X, Y, Z, edition, orbit, unit


def lathe(s, p, profile, mat, axis=Z, smooth=False):
    """Turned surface through (radius, height) points; the visible side is on the right of travel."""
    u, v, w = basis(axis)
    a = np.linspace(0, TAU, 73)[None, :, None]
    radial = u*np.cos(a) + v*np.sin(a)
    r, h = np.asarray(profile, float).T
    bands = [(r, h, np.gradient(h), -np.gradient(r))] if smooth else [
        (r[i:i+2], h[i:i+2], np.full(2, h[i+1]-h[i]), np.full(2, r[i]-r[i+1])) for i in range(len(r)-1)]
    for band in bands:
        rr, hh, nr, nh = (q[:, None, None] for q in band)
        s.surface(p + rr*radial + hh*w, unit(nr*radial + nh*w), mat)


def sheet(s, grid, thick, mat):
    """Bent plate: grid is an (m, n, 3) array of its middle surface."""
    grid = np.asarray(grid, float)
    n = unit(np.cross(np.gradient(grid, axis=1), np.gradient(grid, axis=0)))
    a, b = grid + n*thick/2, grid - n*thick/2
    s.surface(a, n, mat)
    s.surface(b, -n, mat)
    for i, j in ((0, 1), (-1, -2)):
        for top, low, out in ((a[i], b[i], grid[i]-grid[j]), (a[:, i], b[:, i], grid[:, i]-grid[:, j])):
            s.surface(np.stack([top, low]), np.stack([unit(out)]*2), mat)


def prism(s, p, outline, height, mat, axis=Z, bevel=.035):
    """Flat-sided block over a star-shaped outline of (x, y) pairs, listed counter-clockwise."""
    u, v, w = basis(axis)
    flat = np.asarray(outline, float)
    flat = np.vstack([flat, flat[:1]])
    rim = flat[:, :1]*u + flat[:, 1:]*v
    cap = rim*(1 - bevel/np.linalg.norm(flat, axis=1).mean())
    d = np.diff(flat, axis=0)
    side = unit(d[:, 1:]*u - d[:, :1]*v)
    for sign in (-1, 1):
        top, low = p + sign*height/2*w, p + sign*(height/2 - bevel)*w
        s.surface(np.stack([np.broadcast_to(top, cap.shape), top + cap]), np.broadcast_to(sign*w, (2, *cap.shape)), mat)
        for i, n in enumerate(side):
            s.surface(np.stack([low + rim[i:i+2], top + cap[i:i+2]]), np.broadcast_to(unit(n + sign*w), (2, 2, 3)), mat)
    for i, n in enumerate(side):
        ends = [p + rim[i:i+2] + sign*(height/2 - bevel)*w for sign in (-1, 1)]
        s.surface(np.stack(ends), np.broadcast_to(n, (2, 2, 3)), mat)


def ngon(sides, radius, turn=0.):
    """Corners of a regular polygon as (x, y) pairs."""
    return [(radius*cos(turn + TAU*i/sides), radius*sin(turn + TAU*i/sides)) for i in range(sides)]


def rounded(points, reach=.2, step=.03):
    """Evenly sampled path through corner points, every corner eased by a short curve."""
    p = [np.asarray(q, float) for q in points]
    path = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        start = b + unit(a-b)*min(reach, np.linalg.norm(a-b)*.48)
        stop = b + unit(c-b)*min(reach, np.linalg.norm(c-b)*.48)
        path += [start*(1-t)**2 + 2*b*t*(1-t) + stop*t*t for t in np.linspace(0, 1, 12)]
    path = np.array(path + [p[-1]])
    way = np.r_[0, np.linalg.norm(np.diff(path, axis=0), axis=1).cumsum()]
    even = np.linspace(0, way[-1], max(8, int(way[-1]/step)))
    return np.stack([np.interp(even, way, path[:, k]) for k in range(3)], 1)


@edition(869, "url:https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/immutable-releases",
         "STACK UNDER WAX",
         "Thick red wax has been poured over a finished stack of cream slabs and pressed down with a gold stamp, "
         "so that from now on no slab can be pulled out, swapped or slipped in.",
         -28, 24, "gold")
def stack_under_wax(s):
    a, b, h, count = 1.05, .8, .32, 7
    for i in range(count):
        s.box(h*(i + .5)*Z + .012*(-1)**i*X, (2*a, 2*b, h - .015), 'cream', edge=.045)
    top = h*count*Z
    edge = rounded([-b*Y, a*X - b*Y, a*X + b*Y, -a*X + b*Y, -a*X - b*Y, -b*Y], .14, .007) * np.array([1.025, 1.03, 1])
    out = unit(np.cross(np.gradient(edge, axis=0), Z))
    way = np.linspace(0, 4*(a + b), len(edge))
    run, fat = .2 + .04*np.sin(way*2.1), np.zeros(len(edge))
    # each run of wax: where it leaves the rim, how far down it reaches, half its width
    for x, y, length, w in ((-.8, -b, 1.2, .13), (-.44, -b, .55, .1), (-.06, -b, 1.75, .15), (.36, -b, .75, .11), (.77, -b, 1.35, .14),
                            (-a, -.5, .7, .11), (-a, -.1, 1.55, .15), (-a, .3, .8, .1), (-a, .62, 1.2, .11),
                            (a, -.4, 1.1, .14), (a, .3, .8, .13), (.5, b, 1.2, .14), (-.4, b, .9, .14)):
        gap = np.abs(way - way[np.argmin(np.linalg.norm(edge - x*X - y*Y, axis=1))])
        gap = np.minimum(gap, way[-1] - gap)
        run += (length - .32)*np.exp(-(gap/w)**8) + .12*np.exp(-(gap/w/1.7)**2)
        fat += np.sqrt(np.clip(1 - (gap/w/1.12)**2, 0, 1))
    run, fat = run[:, None], fat[:, None]
    side = .045 + .085*fat
    turn = np.linspace(0, pi/2, 9)
    rows = [edge*k + top + .15*(1 - .3*k**4)*Z for k in np.linspace(.02, 1, 12)[:-1]]
    rows += [edge + top + side*sin(k)*out + .105*cos(k)*Z for k in turn]
    rows += [edge + top + side*(1 + .45*fat*k**4)*out - k*run*Z for k in np.linspace(0, 1, 30)[1:]]
    rows += [edge + top + side*(1 + .45*fat)*cos(k)*out - (run + .1*sin(k))*Z for k in turn[1:]]
    wax = np.array(rows)
    s.surface(wax, unit(np.cross(np.gradient(wax, axis=0), np.gradient(wax, axis=1))), 'red')
    seat = top + .13*Z
    s.ring(seat, .53, .07, 'red')
    s.disc(seat + .06*Z, .47, .16, 'gold')
    lathe(s, seat, [(.34, .13), (.23, .17), (.165, .26), (.145, .38), (.16, .52), (.2, .64)], 'gold', smooth=True)
    s.ball(seat + .86*Z, .3, 'gold', 48)


@edition(870, "url:https://developers.openai.com/plugins/build/plugins", "TIFFIN CARRIER",
         "Three round jade tins are clamped under one arched handle like a lunch carrier, while the open tin in front "
         "is still being packed with a scroll, a cube and a two-pin plug.",
         -20, 30, "brass")
def tiffin_carrier(s):
    p = -.5*X + .5*Y
    s.disc(p - .04*Z, 1.08, .1, 'gold')
    for i in range(3):
        z = .3 + .56*i
        s.disc(p + z*Z, .9, .5, 'jade')
        s.ring(p + (z + .25)*Z, .9, .045, 'silver')
    dome = [(.95*cos(a), .08 + .34*sin(a)) for a in np.linspace(0, pi/2, 24)]
    lathe(s, p + 1.68*Z, [(.95, 0), (.95, .08)], 'silver')
    lathe(s, p + 1.68*Z, dome, 'silver', smooth=True)
    s.ball(p + 2.13*Z, .1, 'gold')
    for x in (-1, 1):
        s.box(p + 1.02*x*X + .98*Z, (.07, .26, 2.0), 'gold', edge=.03)
        s.disc(p + 1.09*x*X + 1.55*Z, .13, .1, 'silver', X)
    bow = rounded([p + x*X + z*Z for x, z in ((-1.02, 1.9), (-1.02, 2.72), (1.02, 2.72), (1.02, 1.9))], .6)
    s.tube(bow, .07, 'gold', 16, Y)
    s.disc(p + 2.72*Z, .13, .8, 'bronze', X)
    q = 1.32*X - .86*Y
    lathe(s, q, [(0, 0), (.9, 0), (.9, .46), (.82, .46), (.82, .07), (0, .07)], 'jade')
    s.ring(q + .46*Z, .87, .045, 'silver')
    a, b = q - .62*X + .12*Y + .2*Z, q - .02*X + .52*Y + .92*Z
    s.bar(a, b, .17, 'cream')
    s.bar(b, b + .16*unit(b-a), .07, 'bronze')
    s.box(q + .42*X + .2*Y + .36*Z, (.48, .48, .56), 'lapis', (0, 0, 25))
    s.disc(q - .05*X - .42*Y + .32*Z, .24, .46, 'coral')
    for x in (-.1, .1):
        s.bar(q + (x - .05)*X - .42*Y + .5*Z, q + (x - .05)*X - .42*Y + .82*Z, .04, 'gold')


@edition(871, "url:https://spec.commonmark.org/0.31.2", "SIX HEADING STEPS",
         "Six jade steps go down one level at a time and carry one to six gold bars; "
         "the coral block with seven bars has slipped off the foot of the stair, because a seventh level does not exist.",
         30, 33, "jade")
def six_heading_steps(s):
    def step(p, h, count, mat, angles=(0, 0, 0)):
        turn = rotation(*angles)
        s.box(p, (.68, 1.9, h), mat, angles, .05)
        for k in range(count):
            q = p + turn @ (np.array([0, (k - (count-1)/2)*.25, h/2 + .03]))
            s.bar(q - turn @ (.24*X), q + turn @ (.24*X), .055, 'gold')
    for i in range(1, 7):
        h = 2.38 - .35*i
        step((i - 4)*.7*X + h/2*Z, h, i, 'jade')
    step(2.42*X - .42*Y + .27*Z, .28, 7, 'coral', (0, 13, -21))


@edition(872, "github:anthropics/claude-code", "FANFOLD CHANGELOG",
         "A dark terminal with one mint cursor feeds out a cream strip that folds back and forth into a tall pile, "
         "so the newest entries always land on top of the older ones.",
         -22, 24, "ice")
def fanfold_changelog(s):
    c = -1.35*X
    s.box(c + .62*Z, (1.1, .95, 1.24), 'ink')
    s.box(c + 1.95*Z, (1.6, 1.15, 1.42), 'ink', edge=.12)
    s.box(c - .57*Y + 1.97*Z, (1.38, .06, 1.14), 'silver', edge=.03)
    s.box(c - .6*Y + 1.97*Z, (1.28, .06, 1.04), 'carbon', edge=.03)
    for i, w in enumerate((.86, .6, .74, .3)):
        s.box(c + (-.52 + w/2)*X - .64*Y + (2.33 - .22*i)*Z, (w, .03, .07), 'jade', edge=.01)
    s.box(c - .1*X - .65*Y + 1.67*Z, (.13, .04, .16), 'mint', edge=.01)
    flight = [(-.6, 2.22), (.2, 2.42), (1.2, 2.3)]
    zigzag = [(1.86, 1.78), (.12, 1.36), (1.84, 1.02)] + [(1.78 if i % 2 else .06, .86 - .072*i) for i in range(13)]
    path = rounded([x*X + z*Z for x, z in flight + zigzag], .3)
    sheet(s, np.stack([path + .5*Y, path - .5*Y], 1), .03, 'cream')
    for k, w in ((24, .5), (30, .74), (36, .6), (42, .74), (48, .42)):
        s.bar(path[k] - .4*Y + .025*Z, path[k] + (w - .4)*Y + .025*Z, .018, 'bronze')


@edition(873, "url:https://docs.cognex.com/is_651/web/EN/ise/Content/Reference/iso-iec-15416.htm", "SHORTEST STAVE",
         "Seven staves of unequal height form one round tub, and the pale water stands no higher than the short coral stave where it drips over, "
         "just as the weakest measured value decides the grade of a bar code.",
         -24, 27, "ice")
def shortest_stave(s):
    front = -120
    belly = lambda z: 1.18 + .17*np.sin(np.asarray(z)/2.6*pi)
    s.disc(-.09*Z, 1.75, .16, 'silver')
    for i, h in enumerate((1.3, 2.15, 2.6, 1.85, 2.85, 2.25, 1.75)):
        z = np.linspace(0, h, 14)
        a = np.radians(front + 360/7*i + np.linspace(-24.9, 24.9, 15))[None, :, None]
        sheet(s, belly(z)[:, None, None]*(X*np.cos(a) + Y*np.sin(a)) + z[:, None, None]*Z, .14, 'brass' if i else 'coral')
    for z in (.2, .56):
        r = belly(z) + .07
        lathe(s, z*Z, [(r, -.06), (r+.05, -.06), (r+.05, .06), (r, .06)], 'ink')
    s.disc(1.23*Z, 1.27, .1, 'ice')
    out = X*cos(np.radians(front)) + Y*sin(np.radians(front))
    side = X*sin(np.radians(front)) - Y*cos(np.radians(front))
    for r, z, w, size in ((1.35, 1.3, .22, .11), (1.44, 1.12, .22, .095), (1.46, .84, .22, .08), (1.38, 1.29, -.14, .09), (1.46, 1.0, -.14, .075), (1.52, .36, -.14, .07)):
        s.ball(r*out + z*Z + w*side, size, 'ice')
    s.disc(1.52*out + .04*side, .19, .05, 'ice')


@edition(874, "url:https://support.gs1.org/support/solutions/articles/43000734152-how-can-i-measure-the-quality-of-my-printed-barcode-",
         "LINEN TESTER",
         "A folding silver loupe stands on a strip of printed bars, and in its round lens three of them come back enlarged, "
         "so that a ragged edge can be measured against the gold marks on the frame.",
         -28, 32, "lapis")
def linen_tester(s):
    s.box(-.06*Z, (4.3, 1.5, .08), 'bone')
    x = -1.95
    for w, gap in ((.09, .1), (.2, .12), (.09, .1), (.09, .2), (.28, .12), (.09, .1), (.2, .1), (.09, .12), (.28, .1),
                   (.09, .1), (.2, .1), (.09, .1), (.2, .1), (.09, .1), (.09, .1)):
        if not .8 < x + w < 1.05:
            s.box((x + w/2)*X, (w, 1.1, .05), 'ink', edge=.01)
        x += w + gap
    for y in (-.85, .85):
        s.box(y*Y + .06*Z, (1.92, .22, .13), 'silver', edge=.04)
    for u in (-.85, .85):
        s.box(u*X + .06*Z, (.22, 1.92, .13), 'silver', edge=.04)
    for i in range(13):
        s.box((-.72 + .12*i)*X - .82*Y + .13*Z, (.035, .17 if i % 3 == 0 else .1, .03), 'gold', edge=.005)
    s.box(.93*X + 1.05*Z, (.12, 1.75, 2.0), 'silver', edge=.05)
    top = 2.1*Z
    s.box(top, (1.98, 1.92, .13), 'silver', edge=.05)
    s.disc(top + .1*Z, .84, .16, 'brass', hole=.7)
    s.disc(top + .06*Z, .72, .08, 'ice')
    for u, w in ((-.4, .16), (0, .34), (.42, .2)):
        reach = (.69**2 - (abs(u) + w/2)**2)**.5
        s.box(top + u*X + .11*Z, (w, 2*reach, .05), 'ink', edge=.015)
    for i, d in enumerate((.055, .075, .05, .08, .06)):
        s.disc(top + .17*X + (i*.24 - .48)*Y + .11*Z, d, .048, 'ink')


@edition(875, "url:https://comcomponent.com/en/blog/qr-decoded-value-validation", "WRONG PIECE FITS",
         "A coral piece closes the last gap of a jade jigsaw so well that no edge is left open, yet the gold ring breaks on it: a repaired "
         "code can read without an error and still say something else.",
         -24, 44, "coral")
def wrong_piece_fits(s):
    a, h, r = 1.12, .36, 1.5

    def arc(c, start, stop):
        s.ring(c, r, .08, 'gold', Z, (start, stop))
        for t in (start, stop):
            s.ball(c + r*(cos(t*pi/180)*X + sin(t*pi/180)*Y), .08, 'gold')
    for i in range(3):
        for j in range(3):
            c, mat = (i-1)*a*X + (j-1)*a*Y, 'coral' if (i, j) == (2, 0) else 'jade'
            knobs = (i + j) % 2 == 0
            # Pieces without knobs are a hair lower, so that the knobs of their neighbours lie on top.
            s.box(c, (a - .03, a - .03, h if knobs else h - .006), mat, edge=.05)
            for d, inside in ((X, i < 2), (-X, i > 0), (Y, j < 2), (-Y, j > 0)):
                if knobs and inside:
                    s.disc(c + .69*a*d, .24, h - .003, 'ink')
                    s.disc(c + .69*a*d, .205, h, mat)
                    s.box(c + .5*a*d, (.21, .21, h), mat, edge=.001)
    top = (h/2 + .03)*Z
    arc(top, -21.9, 291.9)
    arc(top + 2*a*(X - Y), 112, 158)


@edition(876, "url:https://www.gs1.org/docs/barcodes/GSCN-23-112-MagFactor.pdf", "WHOLE DOTS ONLY",
         "A staircase is built from equal blue glass dots, and every gold tread ends exactly where a dot ends; "
         "only the coral tread is half a dot too long and breaks the even step from one whole width to the next.",
         -25, 18, "ice")
def whole_dots_only(s):
    d, right, z = .46, 1.95, .1
    s.box((right - 2.1)*X, (4.2, 1.14, .2), 'ink')
    for n in range(8, 2, -1):
        for i in range(n):
            for y in (-.5, .5):
                s.ball((right - (i + .5)*d)*X + y*d*Y + (z + d/2)*Z, d/2, 'ice', 26)
        z += d
        wide = d*(5.5 if n == 5 else n)
        s.box((right - wide/2)*X + (z + .05)*Z, (wide, 1.0, .1), 'coral' if n == 5 else 'gold', edge=.03)
        z += .1
    s.box((right + .1)*X + (z/2 + .02)*Z, (.18, 1.14, z + .16), 'ink')


@edition(877, "doi:10.21203/rs.3.rs-7398424/v1", "MOSAIC MANGLE",
         "A rippled sheet of dark tiles is cranked between two red rollers and leaves them as a flat, regular mosaic; "
         "mint points on the wave crests mark the places the correction holds on to.",
         -24, 34, "jade")
def mosaic_mangle(s):
    def warp(u, v):
        k = np.clip((.1 - u)/1.1, 0, 1)
        k = k*k*(3 - 2*k)
        return np.stack([u + .1*k*np.sin(3*v), v + .16*k*np.sin(2.6*u + .4), .36*k*np.sin(4.1*u + 1.2*v + 1.7)], -1)
    def patch(u0, u1, v0, v1, lift, thick, mat, m=5, n=5):
        u, v = np.meshgrid(np.linspace(u0, u1, m), np.linspace(v0, v1, n))
        g = warp(u, v)
        up = unit(np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0)))
        sheet(s, g + lift*up, thick, mat)
    patch(-2.4, 2.4, -.9, .9, 0, .05, 'bone', 120, 24)
    dark = np.random.default_rng(11).random((25, 9)) < .5
    for i in range(24):
        for j in range(8):
            if dark[i, j]:
                patch(-2.3 + .192*i, -2.3 + .192*i + .17, -.77 + .193*j, -.77 + .193*j + .17, .04, .03, 'ink')
    for z in (-.43, .43):
        s.disc(.35*X + z*Z, .37, 2.0, 'red', Y)
        s.bar(.35*X + z*Z - 1.35*Y, .35*X + z*Z + 1.3*Y, .09, 'silver')
    for y in (-1.15, 1.15):
        s.box(.35*X + y*Y, (.4, .16, 1.7), 'gold', edge=.06)
    s.box(.35*X - 1.42*Y + .66*Z, (.14, .08, .62), 'silver', edge=.03)
    s.bar(.35*X - 1.42*Y + .92*Z, .35*X - 1.86*Y + .92*Z, .07, 'ink')
    u = np.linspace(-2.36, -.2, 300)
    for v in (-.66, .02, .7):
        crest = warp(u, np.full(300, v))
        for a, b, c in zip(crest, crest[1:], crest[2:]):
            if a[2] < b[2] > c[2]:
                s.ball(b + .08*Z, .085, 'mint')


@edition(878, "doi:10.3390/electronics14122395", "TWO KNOB FOCUS",
         "A jade microscope leans over a tile of dark cells with a solid gold corner; its big gold knob first brings the tile into reach "
         "and the small coral one on top then settles every single cell.",
         -20, 22, "jade")
def two_knob_focus(s):
    tilt = (0, -20, 0)
    lean = rotation(*tilt)

    def at(x, y, z):
        return .95*X + .95*Z + lean @ np.array([x, y, z])
    s.box(.1*Z, (3.0, 1.8, .2), 'ink', edge=.09)
    s.box(.21*Z, (2.7, 1.5, .06), 'silver', edge=.03)
    s.box(.95*X + .6*Z, (.44, .5, .9), 'jade', edge=.08)
    s.disc(.95*X + .95*Z, .3, .62, 'gold', Y)
    s.tube(rounded([at(0, 0, -.1), at(.5, 0, .25), at(.5, 0, 1.0), at(.35, 0, 1.85), at(-1.1, 0, 1.9)], .6), .2, 'jade', 24, Y)
    s.box(at(-1.15, 0, .1), (1.95, 1.8, .12), 'ink', tilt, .04)
    s.box(at(-1.15, 0, .2), (1.6, 1.6, .08), 'cream', tilt, .03)
    for i, j in np.argwhere(np.random.default_rng(6).random((7, 7)) < .52):
        s.box(at(-1.7 + .19*i, -.53 + .19*j, .25), (.18, .18, .04), 'ink', tilt, .01)
    s.box(at(-1.87, 0, .26), (.12, 1.52, .05), 'gold', tilt, .02)
    s.box(at(-1.15, -.7, .26), (1.52, .12, .05), 'gold', tilt, .02)
    foot, up = at(-1.1, 0, 0), lean @ Z
    lathe(s, foot, [(0, .8), (.1, .8), (.12, 1.05), (.2, 1.1), (.2, 1.3), (.3, 1.4), (.3, 1.56), (.24, 1.62), (.24, 2.6), (.19, 2.64),
                    (.19, 2.9), (.3, 2.96), (.3, 3.16), (.2, 3.22), (0, 3.22)], 'silver', up)
    for z, r, thick, mat in ((1.48, .33, .18, 'gold'), (2.12, .27, .14, 'gold'), (3.06, .32, .16, 'ink')):
        s.disc(foot + z*up, r, thick, mat, up)
    hub = at(.45, -.2, .85)
    s.disc(hub - .14*Y, .44, .26, 'gold', Y)
    for d in orbit(28, .44, Y):
        s.bar(hub + d - .02*Y, hub + d - .26*Y, .03, 'gold')
    s.disc(hub - .37*Y, .21, .26, 'coral', Y)


@edition(879, "url:https://pubs.sciepub.com/jbms/6/3/1/index.html", "ONE IN MILLIONS",
         "A square pyramid of one hundred and forty balls is silver all over except for a single coral one, "
         "and the ball whose place it took has rolled off to the side.",
         28, 22, "red")
def one_in_millions(s):
    n, r = 7, .27
    for level in range(n):
        m = n - level
        for i in range(m):
            for j in range(m):
                if i and j < m - 1 and i < m - 1 and j:
                    continue
                p = (2*i - m + 1)*r*X + (2*j - m + 1)*r*Y + (r + level*r*2**.5)*Z
                s.ball(p, r, 'coral' if (level, i, j) == (2, 1, 0) else 'silver', 28)
    for d in (-1, 1):
        s.box(d*(n*r + .1)*X + .05*Z, (.16, 2*n*r + .36, .26), 'brass')
        s.box(d*(n*r + .1)*Y + .05*Z, (2*n*r + .36, .16, .26), 'brass')
    s.ball(2.75*X - 1.5*Y + (r - .08)*Z, r, 'silver')


@edition(880, "github:opencv/opencv", "SEEING LIBRARY",
         "A large eye with a gold lens ring sits on a stack of four thick books and looks straight out "
         "with a small checkerboard caught in its pupil: a library that has learned to see.",
         -16, 17, "jade")
def seeing_library(s):
    def book(z, size, mat, angle):
        w, d, h = size
        turn = rotation(0, 0, angle)
        for q in (z + .04, z + h - .04):
            s.box(q*Z, (w, d, .08), mat, (0, 0, angle), .03)
        s.box((z + h/2)*Z + turn @ (.05*Y), (w - .2, d - .16, h - .14), 'cream', (0, 0, angle), .02)
        s.box((z + h/2)*Z - turn @ ((d/2 - .04)*Y), (w, .1, h), mat, (0, 0, angle), .04)
        for x in (-.34, .34):
            s.box((z + h/2)*Z + turn @ (x*w*X - (d/2 + .01)*Y), (.09, .04, h - .06), 'gold', (0, 0, angle), .01)
    book(0, (3.3, 2.1, .52), 'lapis', 3)
    book(.53, (2.9, 1.9, .42), 'red', 186)
    book(.96, (3.0, 1.95, .5), 'jade', -5)
    book(1.47, (2.5, 1.7, .36), 'lapis', 8)
    c, R, d = 2.66*Z, .9, unit(-.2*X - Y + .12*Z)
    s.disc(1.9*Z, .58, .16, 'gold', hole=.36)
    s.ball(c, R, 'bone', 64)
    def cap(radius, outer, inner, mat):
        lathe(s, c, [(radius*sin(a), radius*cos(a)) for a in np.linspace(outer, inner, 14)], mat, d, smooth=True)
    cap(R + .012, .64, 0, 'ice')
    cap(R + .024, .43, 0, 'ink')
    s.ring(c + R*cos(.64)*d, R*sin(.64) + .02, .075, 'gold', d)
    u = unit(np.cross(d, Z))
    v = np.cross(u, d)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                sheet(s, [[c + (R + .035)*d + .118*(j - 2 + a)*u + .118*(2 - i - b)*v for a in (.02, .98)] for b in (.02, .98)], .02, 'star')


@edition(881, "github:trulyfinal/barcode-grader", "LABEL DETECTOR",
         "A metal detector sweeps across a printed page and its coil lights up above a bar label; the labels found before already wear a "
         "pin, jade for a clean one and coral for a poor one.",
         26, 30, "mint")
def label_detector(s):
    s.box(-.06*Z, (4.1, 2.9, .12), 'cream', edge=.04)
    for x, y, w in ((-.9, 1.1, 1.9), (-1.1, .87, 1.5), (.95, -.95, 1.7), (.8, -1.18, 1.4)):
        s.box(x*X + y*Y, (w, .08, .05), 'silver', edge=.02)
    for p, pin in ((-1.2*X - .25*Y, None), (1.25*X + .85*Y, 'jade'), (1.3*X - .3*Y, 'coral')):
        s.box(p + .01*Z, (1.1, .72, .06), 'bone', edge=.02)
        for x, w in ((-.4, .05), (-.29, .1), (-.16, .05), (-.05, .05), (.09, .14), (.24, .05), (.36, .1)):
            s.box(p + x*X + .04*Z, (w, .5, .04), 'ink', edge=.01)
        if pin:
            s.bar(p - .45*X + .3*Y, p - .45*X + .3*Y + .6*Z, .03, 'silver')
            s.ball(p - .45*X + .3*Y + .66*Z, .14, pin)
    coil, shaft = -1.05*X - .55*Y + .3*Z, unit(1.25*X + .25*Y + 1.1*Z)
    s.ring(coil, .85, .12, 'jade')
    s.ring(coil - .03*Z, .72, .045, 'mint')
    yoke = coil + .42*X + .74*Y
    s.box(yoke + .1*Z, (.3, .24, .3), 'gold', (0, 0, 20), .06)
    elbow = yoke + 2.35*shaft
    grip = elbow + .12*X + .5*Z
    rest = grip + .95*X + .19*Y + .27*Z
    s.bar(yoke + .1*shaft, elbow, .075, 'silver')
    s.chain((elbow, grip, rest), .085, 'ink')
    for joint in (elbow, grip):
        s.ball(joint, .1, 'gold')
    s.box(elbow - .3*shaft + .12*Z, (.42, .36, .3), 'coral', (0, -41, 11), .06)
    s.ring(rest + .24*Z, .28, .075, 'gold', X, (90, 270))
    side = np.cross(shaft, Y)
    s.curve(lambda t: yoke + (.2 + 1.5*t)*shaft + .12*(cos(8*TAU*t)*side + sin(8*TAU*t)*Y), .026, 'coral', 200)


@edition(882, "url:https://proceedings.mlr.press/v267/patil25a.html", "SPANNER STAIR",
         "Nine silver spanners climb a dark post as the treads of a spiral staircase, each turned a little further than the last, "
         "and only the highest one has closed its jaw on a glowing hexagonal nut.",
         0, 30, "lapis")
def spanner_stair(s):
    s.disc(.02*Z, 1.0, .16, 'ink')
    s.disc(1.62*Z, .16, 3.2, 'ink')
    s.disc(3.24*Z, .3, .14, 'gold')
    half, R = .17, .42
    b = np.linspace(np.arcsin(half/R), TAU - np.arcsin(half/R), 61)
    reach = np.minimum(half/np.abs(np.sin(b)).clip(1e-6), np.where(np.cos(b) < 0, .15/np.abs(np.cos(b)).clip(1e-6), 9))
    for i in range(9):
        a = -pi/2 + np.radians(33*i)
        d, side = X*cos(a) + Y*sin(a), Y*cos(a) - X*sin(a)
        z = (.32 + .33*i)*Z
        s.disc(z, .31, .2, 'silver')
        s.box(z + .72*d, (1.05, .27, .13), 'silver', (0, 0, np.degrees(a)), .045)
        rim = lambda r: [z + 1.45*d + q*(d*cos(k) + side*sin(k)) for q, k in zip(np.broadcast_to(r, b.shape), b)]
        sheet(s, [rim(reach), rim((reach + R)/2), rim(R)], .2, 'silver')
        if i == 8:
            prism(s, z + 1.45*d, ngon(6, half/cos(pi/6) - .004, a), .3, 'ember')


@edition(883, "url:https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/use-artifact-attestations",
         "MOULD AND CASTING",
         "A turned gold tower stands before the opened two-part mould that still shows its hollow outline, "
         "and a cord with a coral seal ties the finished piece to the place where it was made.",
         0, 21, "gold")
def mould_and_casting(s):
    height = np.array([0, .2, .28, .5, .8, 1.0, 1.14, 1.3, 1.5, 1.75, 1.95, 2.03, 2.1])
    radius = np.array([.62, .62, .5, .33, .3, .44, .44, .26, .27, .47, .47, .3, .02])
    z = np.linspace(0, 2.1, 90)
    r = np.interp(z, height, radius)
    r = np.convolve(np.pad(r, 2, 'edge'), np.ones(5)/5, 'valid')
    front = -.75*Y
    lathe(s, front, np.stack([r, z], 1), 'gold', smooth=True)
    s.disc(front + .05*Z, .64, .1, 'gold')
    slope = np.gradient(r, z)
    b = np.linspace(0, pi, 40)
    for side in (-1, 1):
        n = unit(-side*.62*X - .78*Y)
        t = np.cross(Z, n)
        c, w, lo, hi, depth = side*1.35*X + .42*Y, .95, -.22, 2.32, .85
        at = lambda a, k, h: c + a*t + k*n + h*Z
        flat = lambda pts, normal: s.surface(np.array(pts), np.broadcast_to(normal, np.shape(pts)), 'bone')
        flat([[at(-w, 0, lo), at(w, 0, lo)], [at(-w, 0, 0), at(w, 0, 0)]], n)
        flat([[at(-w, 0, 2.1), at(w, 0, 2.1)], [at(-w, 0, hi), at(w, 0, hi)]], n)
        for e in (-1, 1):
            flat([[at(e*q, 0, h), at(e*w, 0, h)] for q, h in zip(r, z)], n)
            flat([[at(e*w, 0, lo), at(e*w, -depth, lo)], [at(e*w, 0, hi), at(e*w, -depth, hi)]], e*t)
        flat([[at(-w, 0, hi), at(w, 0, hi)], [at(-w, -depth, hi), at(w, -depth, hi)]], Z)
        flat([[at(0, 0, 0) for k in b], [at(r[0]*cos(k), -r[0]*sin(k), 0) for k in b]], Z)
        hollow = np.array([[at(q*cos(k), -q*sin(k), h) for k in b] for q, h in zip(r, z)])
        inward = np.array([[-cos(k)*t + sin(k)*n + m*Z for k in b] for m in slope])
        s.surface(hollow, unit(inward), 'bone')
        for e, h in ((-1, 2.2), (1, 2.2), (-1, .05), (1, .05)):
            s.disc(at(e*.78, 0, h), .06, .1, 'bronze', n)
    a, b = front + .27*X - .02*Y + 1.38*Z, 1.35*X + .42*Y + .95*(X*.78 - Y*.62) + 1.55*Z
    cord = lambda q: a + (b - a)*q - Z*1.9*q*(1 - q) - .5*Y*q*(1 - q)
    s.ring(front + 1.38*Z, .28, .035, 'red')
    s.curve(cord, .03, 'red')
    p = cord(.42)
    s.disc(p - .2*Z - .05*Y, .24, .09, 'coral', -Y)
    s.ring(p - .2*Z - .1*Y, .15, .025, 'coral', -Y)


@edition(884, "url:https://www.postgresql.org/docs/17/sql-alterdefaultprivileges.html", "BANDS FOR NEWCOMERS",
         "A drum drops through a gold hoop onto a tower, and every drum that has passed the hoop wears a gold band; "
         "the three dark ones at the foot were there before the hoop and stay bare.",
         -20, 21, "violet")
def bands_for_newcomers(s):
    s.box(-.1*Z, (3.2, 2.0, .16), 'ink')
    for i in range(6):
        p = (.2 + .4*i)*Z
        s.disc(p, .8, .37, 'carbon' if i < 3 else 'violet')
        if i > 2:
            lathe(s, p, [(.8, -.09), (.87, -.09), (.87, .09), (.8, .09)], 'gold')
    s.ring(2.95*Z, .98, .11, 'gold')
    for x in (-1, 1):
        s.bar(1.3*x*X, 1.3*x*X + 2.95*Z, .08, 'silver')
        s.bar(1.3*x*X + 2.95*Z, 1.05*x*X + 2.95*Z, .08, 'silver')
        s.ball(1.3*x*X + 2.95*Z, .13, 'silver')
    s.disc(3.08*Z, .8, .37, 'violet', unit(.12*X - .06*Y + Z))


@edition(885, "url:https://zeroday.cloud/blog/postgresql-cve-2026-2005-deep-dive", "OVERLONG BLOCK",
         "One coral bar, far longer than its slot, has been rammed through a tower of equal pale blocks; "
         "a neighbour has fallen out at the foot and every storey above the bar starts to tilt.",
         -26, 20, "red")
def overlong_block(s):
    pivot = np.array([.6, 0, 1.24])
    for level in range(10):
        lean = max(0, level - 4)
        for k in (-1, 0, 1):
            if (level, k) in ((4, 0), (3, -1)):
                continue
            p = np.array([0., 0., .13 + .25*level])
            p[level % 2] = .41*k
            size = (.4, 1.22, .24) if level % 2 == 0 else (1.22, .4, .24)
            if level == 4:
                size, p = (1.22, .4, .24), np.array([0., .41*k, p[2]])
            angle = 0
            if lean:
                angle = 4.5 + .9*lean
                p = pivot + rotation(0, angle, 0) @ (p - pivot) + .035*lean*X
            s.box(p, size, 'ice', (0, angle, 3*((level*7 + k*5) % 3 - 1)), .035)
    s.box(.35*X + 1.13*Z, (3.1, .4, .24), 'coral', edge=.035)
    s.box(-1.35*X - .5*Y + .13*Z, (1.22, .4, .24), 'ice', (0, 0, -38), .035)


@edition(886, "url:https://typescript-eslint.io/packages/typescript-estree", "TYPED BONSAI",
         "Lines of coloured blocks run indented along a dark trough, and a small bronze tree grows out of them "
         "whose silver forks carry each of those blocks again as a leaf in its proper place.",
         -12, 19, "olive")
def typed_bonsai(s):
    s.box(.42*Z, (3.0, 1.0, .84), 'ink', edge=.08)
    s.box(.86*Z, (3.16, 1.14, .1), 'silver', edge=.03)
    for x in (-1.1, 1.1):
        s.box(x*X - .06*Z, (.4, .8, .14), 'silver', edge=.03)
    lines = [(-1.25, ('jade', 'gold', 'cream')), (-.95, ('coral', 'jade')), (-.95, ('gold', 'cream', 'jade')), (-1.25, ('coral',))]
    for i, (x, tokens) in enumerate(lines):
        for m in tokens:
            w = {'jade': .5, 'gold': .28, 'cream': .7, 'coral': .4}[m]
            s.box((x + w/2)*X - .51*Y + (.68 - .17*i)*Z, (w, .06, .1), m, edge=.015)
            x += w + .08
    root = .15*X + 1.62*Z
    s.tube(rounded([.85*Z, -.12*X + 1.2*Z, root], .4), .15, 'bronze', 14, Y)
    forks = [(-1.15, 2.1, ((-1.95, 2.45, 'jade'), (-1.35, 2.85, 'gold'), (-.8, 2.65, 'cream'))),
             (.1, 2.45, ((-.2, 3.1, 'coral'), (.45, 3.05, 'jade'))),
             (1.3, 2.15, ((.95, 2.8, 'gold'), (1.5, 2.95, 'cream'), (1.95, 2.45, 'jade'))),
             (.95, 1.55, ((1.6, 1.6, 'coral'),))]
    for x, z, leaves in forks:
        p = x*X + z*Z
        s.tube(rounded([root, .5*(root + p) + .08*Z, p], .4), .09, 'bronze', 14, Y)
        for u, v, m in leaves:
            q = u*X + v*Z
            s.bar(p, q, .045, 'bronze')
            if m == 'gold':
                s.ball(q, .2, m)
            elif m == 'jade':
                s.box(q, (.36, .36, .36), m, (0, 0, 20), .05)
            elif m == 'cream':
                s.disc(q, .23, .24, m, unit(-Y + .4*Z))
            else:
                prism(s, q, ngon(3, .3, pi/2), .24, m, -Y)
        s.ball(p, .13, 'silver')
    s.ball(root, .17, 'silver')


@edition(887, "url:https://www.rfc-editor.org/info/rfc8018", "SALT MILL KEY",
         "White salt grains lie in the brass bowl of a red hand mill, and after many turns of the crank its open drawer offers a gold key: "
         "a weak secret ground over and over until it can lock something.",
         -24, 31, "violet")
def salt_mill_key(s):
    s.box(.06*Z, (2.1, 2.1, .16), 'gold', edge=.05)
    for x in (-.8, .8):
        s.box(x*X + .83*Z, (.14, 1.7, 1.4), 'red', edge=.03)
    s.box(.78*Y + .83*Z, (1.6, .14, 1.4), 'red', edge=.03)
    s.box(-.78*Y + 1.14*Z, (1.5, .14, .78), 'red', edge=.03)
    s.box(1.58*Z, (2.0, 2.0, .16), 'gold', edge=.05)
    bowl = [(.34, 0), (.45, .06), (.7, .24), (.86, .5), (.9, .62)]
    lathe(s, 1.66*Z, bowl, 'brass', smooth=True)
    lathe(s, 1.66*Z, [(r - .05, h) for r, h in bowl[::-1]], 'brass', smooth=True)
    s.ring(2.28*Z, .885, .05, 'gold')
    rng = np.random.default_rng(4)
    s.disc(2.06*Z, .74, .1, 'bone')
    for i in range(90):
        r, a = .74*rng.random()**.5, rng.uniform(0, TAU)
        s.box(r*cos(a)*X + r*sin(a)*Y + (2.13 + .1*(1 - r))*Z, (.11, .11, .11), 'bone', rng.uniform(0, 90, 3), .015)
    s.disc(2.4*Z, .09, .9, 'silver')
    s.ball(2.84*Z, .15, 'silver')
    arm = 1.28*X - .42*Y
    s.bar(2.84*Z, 2.92*Z + arm, .06, 'silver')
    s.disc(3.16*Z + arm, .15, .46, 'ink')
    s.ball(3.4*Z + arm, .16, 'ink')
    d = -1.62*Y + .26*Z
    s.box(d, (1.26, 1.56, .07), 'ink', edge=.02)
    for x in (-.62, .62):
        s.box(d + x*X + .17*Z, (.09, 1.56, .38), 'red', edge=.02)
    s.box(d - .78*Y + .13*Z, (1.46, .1, .42), 'red', edge=.03)
    s.ball(d - .9*Y + .13*Z, .1, 'gold')
    k, a = d + .43*Z - .12*Y, np.radians(27)
    u, v = X*cos(a) + Y*sin(a), Y*cos(a) - X*sin(a)
    s.ring(k - .72*u, .27, .075, 'gold')
    s.bar(k - .46*u, k + .92*u, .07, 'gold')
    s.disc(k - .4*u, .11, .1, 'gold', u)
    for q, l in ((.6, .24), (.82, .34)):
        s.box(k + q*u - (.04 + l/2)*v, (.13, l, .12), 'gold', (0, 0, 27), .02)


@edition(888, "github:moby/buildkit", "LAYER CRANE",
         "A brass tower crane lowers two coral slabs at the same moment onto two separate stacks; "
         "the jade layers below are already in place and are not built again.",
         -20, 17, "lapis")
def layer_crane(s):
    s.box(-.09*Z, (4.6, 1.7, .16), 'ink')
    m, top = .17, 3.0
    corners = [np.array([x*m, y*m, 0]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for p in corners:
        s.bar(p, p + top*Z, .04, 'brass')
    for i in range(8):
        for p, q in zip(corners, corners[1:] + corners[:1]):
            s.bar(p + i*top/8*Z, q + (i + 1)*top/8*Z, .02, 'brass')
    s.box(top*Z, (.5, .5, .16), 'brass', edge=.04)
    peak = 3.66*Z
    for p in corners:
        s.bar(p + top*Z, peak, .035, 'brass')
    for sign, length in ((-1, 1.75), (1, 2.25)):
        for y in (-.15, .15):
            s.bar(y*Y + (top + .06)*Z, sign*length*X + y*Y + (top + .06)*Z, .035, 'brass')
        s.bar((top + .34)*Z, sign*length*X + (top + .1)*Z, .035, 'brass')
        count = int(length/.3)
        for i in range(count):
            h = .28*(1 - i/count) + .06
            x0, x1 = sign*length*i/count, sign*length*(i + 1)/count
            for y in (-.15, .15):
                s.bar(x0*X + (top + h)*Z, x1*X + y*Y + (top + .06)*Z, .018, 'brass')
        s.bar(peak, sign*length*.92*X + (top + .12)*Z, .02, 'silver')
    for x, count, z in ((-1.22, 6, 2.0), (1.45, 3, 1.35)):
        for i in range(count):
            s.box(x*X + (.12 + .23*i)*Z, (1.3, 1.05, .2), 'jade', edge=.05)
        s.box(x*X + (top - .04)*Z, (.3, .44, .14), 'silver', edge=.03)
        s.bar(x*X + (top - .05)*Z, x*X + (z + .5)*Z, .022, 'silver')
        s.ball(x*X + (z + .5)*Z, .07, 'silver')
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            s.bar(x*X + (z + .5)*Z, x*X + .5*u*X + .4*v*Y + (z + .1)*Z, .016, 'silver')
        s.box(x*X + z*Z, (1.3, 1.05, .2), 'coral', edge=.05)


@edition(889, "url:https://www.rfc-editor.org/info/rfc6901", "NESTED POINTER",
         "A long gold arrow slants through one gap in each of three nested walls and stops at a single mint cube; "
         "the plain cubes beside it stay untouched, for one path names one value.",
         28, 40, "violet")
def nested_pointer(s):
    s.box(-.1*X - .08*Z, (3.7, 3.1, .16), 'ink')
    for a, b, h, m in ((1.72, 1.45, .84, 'violet'), (1.2, 1.0, .62, 'silver'), (.7, .57, .42, 'lapis')):
        s.box((-.1 - a)*X + h/2*Z, (.13, 2*b, h), m, edge=.03)
        for y in (-1, 1):
            s.box(-.1*X + y*b*Y + h/2*Z, (2*a + .13, .13, h), m, edge=.03)
            s.box((a - .1)*X + y*(b + .27)/2*Y + h/2*Z, (.13, b - .27, h), m, edge=.03)
    for x, y in ((-.24, .33), (-.56, .3), (-.56, -.02), (-.54, -.34), (-.2, -.36), (.55, .79), (-.3, .79), (-1.06, .35), (-1.06, -.4),
                 (-.4, -.79), (.6, -.79), (.3, 1.23), (-1.0, 1.23), (-1.57, .5), (-1.57, -.7)):
        s.box(x*X + y*Y + .13*Z, (.25, .25, .26), 'bone', edge=.03)
    s.box(-.1*X + .19*Z, (.37, .37, .38), 'mint', edge=.03)
    tip, tail = .09*X + .22*Z, 3.0*X + 1.0*Z
    n = unit(tail - tip)
    lathe(s, tip, [(0, 0), (.23, .5), (.1, .5)], 'gold', n)
    s.bar(tip + .48*n, tail, .095, 'gold')
    for a in (0, TAU/3, 2*TAU/3):
        e = basis(n)[0]*cos(a) + basis(n)[1]*sin(a)
        sheet(s, [[tail - .7*n + .08*e, tail - .06*n + .08*e], [tail - .55*n + .4*e, tail + .16*n + .4*e]], .045, 'coral')


@edition(890, "arxiv:2609.06301", "UNWOUND RECURSION",
         "A gold thread that ran round and round a spool is drawn off and laid out in five straight rows along the same dark table, "
         "with a cream bead at every column, the way a looping rule becomes plain rows.",
         -20, 33, "rust")
def unwound_recursion(s):
    c = -1.75*X + 1.13*Z
    s.box(.12*X + .06*Z, (5.1, 2.3, .14), 'ink')
    for y in (-.72, .72):
        s.ring(c + y*Y, .95, .085, 'bronze', Y)
        s.disc(c + y*Y, .22, .16, 'bronze', Y)
        for p in orbit(6, .92, Y, .3):
            s.bar(c + y*Y, c + y*Y + p, .045, 'bronze')
        s.box(c + 1.28*y*Y - .5*Z, (.24, .12, 1.24), 'ink', edge=.03)
    s.disc(c, .4, 1.3, 'bronze', Y)
    s.bar(c - 1.08*Y, c + 1.08*Y, .09, 'silver')
    turns = 9
    phi = np.linspace(-TAU*turns, 0, 560)
    coil = [c + .5*(X*sin(f) + Z*cos(f)) + (.56 + 1.12*f/(TAU*turns))*Y for f in phi]
    lay = [c + .5*Z + .56*Y + .1*X, -.95*X + .8*Y + 1.2*Z, -.5*X + .84*Y + .24*Z]
    for i in range(5):
        ends = (-.35, 2.35) if i % 2 == 0 else (2.35, -.35)
        lay += [x*X + (.84 - .42*i)*Y + .2*Z for x in ends]
    s.tube(np.vstack([coil, rounded(lay, .19)]), .06, 'gold', 14)
    for i in range(5):
        for j in range(4):
            s.ball((-.05 + .7*j)*X + (.84 - .42*i)*Y + .22*Z, .13, 'cream', 24)


@edition(891, "github:apache/ossie", "COMMON COUPLINGS",
         "A round, a six-sided and a square block share one tower because the same square gold coupling joins every pair, "
         "and the coral wedge waiting beside them shows the matching square socket in its face.",
         20, 18, "ice")
def common_couplings(s):
    s.box(.3*X - .09*Z, (4.2, 2.3, .16), 'ink')
    p, z = -.75*X, 0.
    for shape in ('round', 'six', 'square'):
        q = p + (z + .31)*Z
        if shape == 'round':
            s.disc(q, 1.0, .62, 'jade')
        elif shape == 'six':
            prism(s, q, ngon(6, .98, .28), .62, 'lapis', bevel=.06)
        else:
            s.box(q, (1.4, 1.4, .62), 'cream', (0, 0, 14), .07)
        s.box(p + (z + .77)*Z, (.72, .72, .34), 'gold', (0, 0, 42), .04)
        z += .92
    n = unit(.28*X - .96*Y)
    u, v, _ = basis(n)
    q = 1.4*X - .1*Y + .56*Z
    prism(s, q, ngon(3, 1.12, pi/2), .7, 'coral', n, .06)
    f = q + .35*n
    s.box(f, (.74, .74, .03), 'carbon', (90, 0, np.degrees(np.arctan2(u[1], u[0]))), .01)
    for e in (-1, 1):
        s.bar(f + e*.36*u - .4*v, f + e*.36*u + .4*v, .045, 'gold')
        s.bar(f + e*.36*v - .4*u, f + e*.36*v + .4*u, .045, 'gold')

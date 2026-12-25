"""Card scenes #1006 to #1009: a hive, a bicycle, a tool board and a firework for four pages of software manuals."""
from math import asin, atan2, cos, degrees, pi, radians, sin, sqrt

import numpy as np

from art_studio import rotation
from covers import TAU, X, Y, Z, basis, edition, unit
from covers.shapes import flow, lathe, plate, shell, soften


# ---- shared parts ----------------------------------------------------------

def egg(s, p, axes, mat):
    """A ball stretched to three half axes."""
    axes = np.asarray(axes, float)
    a, b = np.meshgrid(np.linspace(0, TAU, 33), np.linspace(-pi/2, pi/2, 17))
    n = np.stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)], -1)
    s.surface(p + n @ axes, unit(n @ np.linalg.inv(axes).T), mat)


def loop(s, p, r, thick, mat, axis=Z):
    """A closed ring whose ends overlap a little, so that no seam shows."""
    s.ring(p, r, thick, mat, axis, (90, 454))


# ---- #1006 -----------------------------------------------------------------

def limbs(s, at, ahead, left, size, spread, standing):
    """Eyes, feelers, two pairs of wings and six legs of an insect; at gives points of its body."""
    top = np.cross(ahead, left)
    knee, foot = ((.3, -.04), (.36, -.24)) if standing else ((.2, -.18), (.16, -.36))
    for side in (-1, 1):
        s.ball(at(.36, side*.1, .02), .065*size, 'ink', 16)
        s.chain([at(.38, side*.04, .1), at(.5, side*.09, .2), at(.62, side*.13, .15)], .016*size, 'ink')
        for turn, long, wide in ((spread, .42, .15), (spread - 27, .3, .11)):
            out = unit(-cos(radians(turn))*ahead + side*sin(radians(turn))*left + .45*top)
            across = unit(np.cross(out, .75*side*left + top))
            egg(s, at(0, side*.08, .14) + long*size*out, size*np.array([long*out, wide*across, .012*np.cross(out, across)]), 'ice')
        for x, reach in ((.16, .14), (.05, .02), (-.05, -.14)):
            s.chain([at(x, side*.1, -.08), at(x + reach/2, side*knee[0], knee[1]), at(x + reach, side*foot[0], foot[1])],
                    .018*size, 'ink')


def insect(s, p, way, size, coat, fur, spread=70, standing=False):
    """A striped bee or hornet that looks along way; spread turns its wings out from the back, in degrees."""
    ahead = unit(np.asarray(way, float))
    left = unit(np.cross(Z, ahead))
    top = np.cross(ahead, left)

    def at(x, y=0., z=0.):
        return p + size*(x*ahead + y*left + z*top)
    t = np.linspace(0, 1, 43)
    belly = size*np.stack([.225*np.sin(pi*t**.75)**.7, .82*t], 1)
    for i in range(6):
        lathe(s, at(-.1), belly[7*i:7*i + 8], 'ink' if i % 2 else coat, unit(-ahead - .22*top))
    egg(s, at(.06, 0, .02), size*np.array([.2*ahead, .18*left, .18*top]), fur)
    egg(s, at(.31, 0, -.01), size*np.array([.11*ahead, .15*left, .14*top]), coat)
    limbs(s, at, ahead, left, size, spread, standing)


def stitch(s, c, r, h, a, slope):
    """One slanting stitch across a straw coil of radius r at height h; slope is the angle at which the dome faces up."""
    step = np.linspace(-1, 1, 7)
    turn, lift = a + .05*step/r, slope + 1.2*step
    out = np.cos(turn)[:, None]*X + np.sin(turn)[:, None]*Y
    s.tube(c + (r + .12*np.cos(lift))[:, None]*out + (h + .12*np.sin(lift))[:, None]*Z, .02, 'rust', 6)


def grille(s, c, dome, wide, high):
    """A steel arch and three upright bars that follow the outside of the dome in front of its doorway."""
    def before(x, z):
        return c + x*X - sqrt((np.interp(z, dome[:, 1], dome[:, 0]) + .12)**2 - x*x)*Y + z*Z
    s.tube([before(wide*cos(a), high*sin(a)) for a in np.linspace(0, pi, 40)], .055, 'silver', normal=Y)
    for x in (-.32, 0, .32):
        s.bar(before(x, 0), before(x, high*sqrt(1 - (x/wide)**2)), .038, 'silver')


def straw_hive(s, c, wide, high):
    """A dome of stitched straw coils; the arched doorway, high in the middle and wide to each side of it, faces the viewer."""
    t, front = np.linspace(0, pi/2, 400), 1.5*pi
    dome = np.stack([1.3*np.cos(t)**.7, 2.25*np.sin(t)**.95], 1)  # radius, height
    along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(dome, axis=0), axis=1))]
    coils = np.stack([np.interp(np.arange(.1, along[-1], .205), along, axis) for axis in dome.T], 1)
    for k, ((r, h), (dr, dh)) in enumerate(zip(coils, np.gradient(coils, axis=0))):
        half = asin(wide*sqrt(1 - (h/high)**2)/r) if h < high else 0
        s.ring(c + h*Z, r, .115, 'gold', Z, (270 + degrees(half), 630 - degrees(half)) if half else (90, 454))
        for a in np.arange(k % 2*.11, TAU, .22/r):
            if sin(a) < .5 and not (half and abs(a - front) < half + .06):  # not at the back, not in the doorway
                stitch(s, c, r, h, a, atan2(-dr, dh))
        for a in (front - half, front + half) if half else ():
            s.ball(c + r*(cos(a)*X + sin(a)*Y) + h*Z, .115, 'gold', 20)
    s.disc(c + .6*Z, .85, 1.2, 'carbon')
    loop(s, c + 2.37*Z, .17, .05, 'rust', X)
    grille(s, c, dome, wide, high)


@edition(1006, "url:https://code.claude.com/docs/en/permissions", "HORNET KEPT OUT",
         "A steel grille stands in the doorway of a straw beehive: its own small bees slip in between the bars, while a "
         "big coral hornet hovers in front and is too wide to get through.",
         14, 17, "gold")
def hornet_kept_out(s):
    hive = .35*X
    plate(s, soften([(-2.0, -2.5), (2.2, -2.5), (2.2, 1.4), (-2.0, 1.4)], .3), .16, 'olive', -.09*Z, Z, lip=.05)
    straw_hive(s, hive, .64, 1.)
    insect(s, hive + .16*X - 1.48*Y + .3*Z, Y, .66, 'gold', 'rust', 38)
    insect(s, hive + 1.2*X - 1.8*Y + .17*Z, -.9*X + .35*Y, .66, 'gold', 'rust', 40, standing=True)
    insect(s, hive + 1.95*X - 1.3*Y + 2.0*Z, -X - .1*Y - .25*Z, .66, 'gold', 'rust')
    insect(s, hive - .86*X - 1.9*Y + .62*Z, .85*X + .5*Y - .02*Z, 1.45, 'coral', 'ink')


# ---- #1007 -----------------------------------------------------------------

BACK, AHEAD, CRANK = -1.12, 1.18, (-.12, 0, .62)  # where the wheels stand along the bicycle, and its crank


def side_wheel(s, p, axis, turn=0):
    """A small training wheel in front of its slotted arm; axis points at the viewer of its face, turn swings the arm."""
    axis = unit(np.asarray(axis, float))
    loop(s, p, .2, .08, 'gold', axis)
    s.disc(p, .17, .1, 'cream', axis)
    s.disc(p + .02*axis, .06, .16, 'silver', axis)
    plate(s, soften([(-.08, -.08), (.08, -.08), (.08, .8), (-.08, .8)], .07, 5), .05, 'silver', p - .13*axis, axis, turn, .012)
    plate(s, soften([(-.03, .42), (.03, .42), (.03, .72), (-.03, .72)], .03, 4), .01, 'ink', p - .1*axis, axis, turn, .003)


def road_wheel(s, at, x, r, guard):
    """A tyre, a rim, spokes, a hub and a mudguard over part of the wheel, in the leaning plane of the bicycle."""
    hub, axle = at(x, 0, r), at(0, 1, 0)
    loop(s, hub, r - .08, .08, 'ink', axle)
    loop(s, hub, r - .18, .03, 'silver', axle)
    for a in np.arange(16)*TAU/16:
        s.bar(hub, at(x + (r - .18)*cos(a), 0, r + (r - .18)*sin(a)), .012, 'silver')
    s.disc(hub, .08, .28, 'gold', axle)
    s.ring(hub, r + .07, .035, 'cream', axle, guard)
    for a in np.radians(guard):  # the stays that hold the mudguard
        for y in (-.12, .12):
            s.bar(at(x, y, r), at(x - (r + .07)*cos(a), 0, r + (r + .07)*sin(a)), .014, 'silver')


def handlebar(s, at, pipe):
    """Raised bars with cream grips, a bell and a few bright streamers at each end."""
    s.bar(at(.72, 0, 1.6), at(.63, 0, 1.95), .045, 'silver')
    pipe([(.34, -.5, 1.98), (.52, -.47, 2.08), (.62, -.25, 2.02), (.63, 0, 1.95), (.62, .25, 2.02), (.52, .47, 2.08),
          (.34, .5, 1.98)], .042, 'silver')
    s.ball(at(.6, -.2, 2.1), .085, 'gold')
    for side in (-1, 1):
        pipe([(.38, .5*side, 2.0), (.24, .52*side, 1.94), (.1, .53*side, 1.88)], .07, 'cream')
        for k, mat in enumerate(('mint', 'rose', 'ember', 'mint')):
            pipe([(.1, .53*side, 1.88), (-.04, (.5 + .03*k)*side, 1.8 + .02*k), (-.1 - .05*k, (.5 + .05*k)*side, 1.5 + .03*k)], .014, mat)


def red_frame(s, at, pipe, r):
    """The tubes between the wheels, the fork and the saddle."""
    seat = (-.46, 0, 1.3)
    for a, b, thick in (((.72, 0, 1.68), (.88, 0, 1.36), .085), ((.86, 0, 1.4), CRANK, .075), ((.76, 0, 1.58), seat, .06),
                        (CRANK, (-.6, 0, 1.72), .055)):
        s.bar(at(*a), at(*b), thick, 'red')
    for y in (-.13, .13):
        s.bar(at(*CRANK), at(BACK, y, r), .04, 'red')
        s.bar(at(*seat), at(BACK, y, r), .035, 'red')
        pipe([(.88, y*.8, 1.36), (1.0, y, 1.1), (AHEAD, y, r)], .045, 'red')
    egg(s, at(-.68, 0, 1.78), [at(.2, 0, .03), at(0, .18), at(0, 0, .08)], 'cream')
    egg(s, at(-.42, 0, 1.77), [at(.26, 0, -.02), at(0, .07), at(0, 0, .055)], 'cream')


def pedals(s, at, r):
    """The chain guard, the crank and both pedals."""
    x, _, z = CRANK
    guard = [(x + .21*cos(a), z + .21*sin(a)) for a in np.linspace(-1.7, 1.35, 16)]
    guard += [(BACK + .11*cos(a), r + .11*sin(a)) for a in np.linspace(1.35, 4.58, 12)]
    plate(s, guard, .05, 'cream', at(0, -.18), -at(0, 1), lip=.015)
    s.disc(at(x, -.23, z), .1, .08, 'gold', at(0, 1))
    for y, right, up in ((-.27, .14, .34), (.27, -.38, .9)):
        s.bar(at(x, y, z), at(right, y, up), .035, 'silver')
        s.box(at(right, y*1.4, up), (.26, .18, .07), 'ink', (11, 0, 0), .025)


@edition(1007, "url:https://code.claude.com/docs/en/permission-modes", "LAST TRAINING WHEEL",
         "A small red bicycle leans on the one training wheel it still has, while the other lies unbolted on the road "
         "in front of it: how much help stays on is for the owner to choose.",
         31, 17, "ice")
def last_training_wheel(s):
    tilt, r = rotation(11), .8

    def at(x, y=0., z=0.):
        return tilt @ np.array([x, y, z])

    def pipe(points, thick, mat):
        s.tube([at(*q) for q in flow(points, 40)], thick, mat, 14)
    plate(s, soften([(-2.05, -1.95), (2.1, -1.95), (2.1, .7), (-2.05, .7)], .3), .14, 'carbon', -.07*Z, Z, lip=.04)
    for x in (-1.5, -.5, .5, 1.5):
        s.box(x*X - .95*Y + .005*Z, (.62, .1, .02), 'cream', edge=.008)
    road_wheel(s, at, BACK, r, (12, 118))
    road_wheel(s, at, AHEAD, r, (55, 158))
    red_frame(s, at, pipe, r)
    handlebar(s, at, pipe)
    pedals(s, at, r)
    s.bar(at(BACK, 0, r), at(BACK, -.46, r), .04, 'silver')
    s.disc(at(BACK, -.47, r), .075, .06, 'gold', -at(0, 1), segments=6)
    side_wheel(s, at(BACK, -.55, .39), -at(0, 1))
    side_wheel(s, .1*X - 1.5*Y + .18*Z, Z - .5*Y, -84)
    s.disc(1.4*X - 1.6*Y + .05*Z, .1, .1, 'gold', segments=6)


# ---- #1008 -----------------------------------------------------------------

def grow(outline, by):
    """The same outline a little larger all round, like paint around a tool."""
    p = np.asarray(outline, float)
    if (p[:, 0]*np.roll(p[:, 1], -1) - p[:, 1]*np.roll(p[:, 0], -1)).sum() < 0:
        p = p[::-1]
    way = unit(np.roll(p, -1, 0) - p)
    out = np.stack([way[:, 1], -way[:, 0]], 1)
    last = np.roll(out, 1, 0)
    return p + by*(out + last)/(1 + (out*last).sum(1, keepdims=True)).clip(.7)


def ribbon(points, wide):
    """Outline of a bent handle that follows points."""
    p = flow(points, 22)
    d = unit(np.gradient(p, axis=0))
    side = np.stack([-d[:, 1], d[:, 0]], 1)*wide/2
    return soften(np.concatenate([p + side, (p - side)[::-1]]), wide*.4, 3)


def circle(x, y, r, n=40):
    """Outline of a round part."""
    a = np.arange(n)*TAU/n
    return np.stack([x + r*np.cos(a), y + r*np.sin(a)], 1)


def mirror(outline):
    """The same outline with left and right exchanged."""
    return np.asarray(outline, float)*(-1, 1)


def tool_parts():
    """Every tool as flat parts (outline, thickness, material); its middle is at the origin."""
    a = np.radians(np.linspace(114, 426, 32))
    jaw = np.concatenate([np.stack([.27*np.cos(a), .48 + .27*np.sin(a)], 1), [(.11, .47), (-.11, .47)]])
    x = np.linspace(-.92, .42, 33)
    teeth = np.stack([x, -.03 - .1*(x + .92) - np.where(np.arange(33) % 2, .075, .0)], 1)
    grip, tooth = [(0, .12), (-.17, -.1), (-.21, -.4), (-.15, -.74)], [(-.13, .06), (0, .06), (-.015, .7), (-.06, .72), (-.16, .34)]
    return {
        'hammer': [(ribbon([(0, .5), (0, .1), (.01, -.3), (0, -.74)], .17), .12, 'bronze'),
                   (soften([(-.42, .32), (-.42, .66), (-.27, .66), (-.2, .59), (.1, .62), (.32, .56), (.5, .36), (.54, .22), (.36, .36),
                            (.16, .41), (-.2, .39), (-.27, .32)], .04, 4), .2, 'silver')],
        'saw': [(np.concatenate([teeth, [(.42, .26), (-.92, .12)]]), .05, 'silver'),
                (soften([(.34, -.24), (.6, -.36), (.88, -.26), (.95, .06), (.86, .36), (.6, .36), (.36, .32)], .12), .14, 'bronze'),
                (soften([(.5, -.2), (.79, -.22), (.82, .22), (.53, .26)], .12), .16, 'ink')],
        'pliers': [(ribbon(grip, .13), .13, 'coral'), (mirror(ribbon(grip, .13)), .13, 'coral'),
                   (soften(tooth, .03, 3), .1, 'silver'), (mirror(soften(tooth, .03, 3)), .1, 'silver'),
                   (circle(0, .13, .1), .18, 'gold')],
        'screwdriver': [(soften([(-.12, .02), (.12, .02), (.15, .2), (.13, .56), (.07, .7), (-.07, .7), (-.13, .56), (-.15, .2)], .07), .25, 'coral'),
                        (soften([(-.035, -.55), (-.075, -.62), (-.06, -.74), (.06, -.74), (.075, -.62), (.035, -.55), (.035, .1), (-.035, .1)],
                                .02, 3), .07, 'silver')],
        'spanner': [(jaw, .1, 'silver'), (ribbon([(0, .3), (0, 0), (0, -.3), (0, -.56)], .16), .08, 'silver'),
                    (circle(0, -.6, .19), .1, 'silver'), (circle(0, -.6, .14), .12, 'ink')],
        'lens': [(ribbon([(0, 0), (0, -.25), (0, -.5), (0, -.74)], .15), .15, 'ink'), (circle(0, .32, .37), .1, 'gold'),
                 (circle(0, .32, .28), .13, 'ice')],
        'brush': [(ribbon([(0, .1), (0, -.2), (0, -.5), (0, -.74)], .11), .1, 'lapis'),
                  (soften([(-.13, .06), (.13, .06), (.15, .3), (-.15, .3)], .03, 3), .13, 'gold'),
                  (soften([(-.14, .28), (.14, .28), (.17, .5), (.02, .76), (-.1, .66), (-.17, .5)], .06), .11, 'ink')],
    }


PLACES = {  # where each tool hangs, whether one must ask for it, and the two pegs that hold it
    'saw': (-1.45, .82, True, (-.5, .24), (.2, .32)),
    'hammer': (.55, .82, True, (-.14, .28), (.14, .28)),
    'pliers': (1.9, .82, False, (-.04, -.06), (.04, -.06)),
    'screwdriver': (-2.05, -.82, False, (-.09, -.05), (.09, -.05)),
    'spanner': (-.8, -.82, False, (-.14, .17), (.14, .17)),
    'lens': (.55, -.82, False, (-.13, -.1), (.13, -.1)),
    'brush': (1.9, -.82, False, (-.1, 0), (.1, 0)),
}


@edition(1008, "url:https://code.claude.com/docs/en/tools-reference", "SHADOW BOARD",
         "Seven tools have their places on a green workshop board, each with its shape painted behind it and a small lamp "
         "that glows amber where you must ask first; the hammer has just been taken down and its shape is bare.",
         -12, 20, "jade")
def shadow_board(s):
    wide, high, size = 5.3, 3.4, .93
    out = unit(.45*Z - Y)  # the board leans back and faces this way
    rise, lean = np.cross(out, X), (-degrees(asin(out[2])), 0, 0)

    def on(x, z, lift=0.):
        return x*X + z*rise + lift*out
    s.box(on(0, 0, -.06), (wide, .12, high), 'jade', lean, .03)
    for side in (-1, 1):
        s.box(on(side*wide/2, 0), (.16, .26, high + .16), 'bronze', lean, .04)
        s.box(on(0, side*high/2), (wide + .16, .26, .16), 'bronze', lean, .04)
    bench = on(0, -high/2) - .65*Y - .17*Z
    s.box(bench, (wide + .8, 1.95, .24), 'ink', edge=.06)
    tools = tool_parts()
    for name, (x, z, ask, *pegs) in PLACES.items():
        for outline, thick, mat in tools[name]:
            outline = size*np.asarray(outline)
            plate(s, grow(outline, .065), .03, 'bone', on(x, z, .005), out, lip=.008)
            if name != 'hammer':
                plate(s, outline, thick, mat, on(x, z, .06 + thick/2), out, lip=.07)
        for px, pz in pegs:
            s.bar(on(x + size*px, z + size*pz), on(x + size*px, z + size*pz, .24), .03, 'gold')
        right, up = (-.15, -.56) if name == 'saw' else (.36, -.6)
        s.disc(on(x + right, z + up, .01), .1, .05, 'ink', out)
        s.ball(on(x + right, z + up, .05), .065, 'ember' if ask else 'mint', 20)
    for outline, thick, mat in tools['hammer']:
        plate(s, size*np.asarray(outline), thick, mat, bench + .5*X - .42*Y + .22*Z, Z, 62, .06)


# ---- #1009 -----------------------------------------------------------------

def casing(s, start, r, long, arc, axis):
    """Part of the striped paper tube, eight bands long."""
    for k in range(8):
        shell(s, start, [(r, long*k/8), (r, long*(k + 1)/8)], .05, 'cream' if k % 2 else 'red', arc, axis)


def facing(axis, way):
    """The angle around axis, in degrees, at which a point lies towards way."""
    u, v, _ = basis(axis)
    return degrees(atan2(way @ v, way @ u))


def filling(s, at, d, front):
    """What the tube holds, from the tail up: a nozzle, black powder and three layers of coloured stars."""
    u, v, _ = basis(d)
    lathe(s, at(0), [(.12, -.2), (.3, -.14), (.44, .02), (.44, .1)], 'silver', d)
    s.disc(at(.32), .45, .42, 'carbon', d)
    for k, mat in enumerate(('ember', 'mint', 'rose')):
        low = .56 + .5*k
        s.disc(at(low), .47, .05, 'cream', d)
        for h, shift in ((.16, 0), (.37, 30)):
            s.ball(at(low + h), .125, mat, 20)
            for a in np.radians(front + shift + 60*np.arange(6)):
                s.ball(at(low + h) + .31*(cos(a)*u + sin(a)*v), .125, mat, 20)


def fuse(s, start, way):
    """A stiff cord that leaves the nozzle in widening curls."""
    t = np.linspace(0, 1, 130)[:, None]
    side = unit(np.cross(way, Y))
    curl = np.cos(5*pi*t)*side + np.sin(5*pi*t)*np.cross(way, side)
    s.tube(start + 1.1*t*way + .17*t**.7*curl, .035, 'jade')


@edition(1009, "url:https://learn.microsoft.com/dotnet/api/system.management.automation.language.parser.parseinput",
         "UNLIT ROCKET",
         "A firework rocket has been cut open so that its powder and three layers of coloured stars show in their order, and "
         "the match below was never struck: one can read what is inside without setting it off.",
         10, 14, "violet")
def unlit_rocket(s):
    d, r, long = unit(.88*X + .43*Z), .54, 2.08
    over = np.cross(d, Y)  # square to the rocket, on its upper side

    def at(h, up=0.):
        return -.55*X + .25*Z + h*d + up*over
    front = facing(d, s.camera[:, 2] + .7*over)  # the side that is cut away
    casing(s, at(0), r, long, (front + 64, front + 296), d)
    for h in (.02, long - .02):
        loop(s, at(h), r - .02, .045, 'gold', d)
    filling(s, at, d, front)
    s.bar(at(long - .1), at(long + .4), .05, 'silver')
    lathe(s, at(long + .3), [(0, 0), (.64, 0), (.66, .05), (.33, .52), (.04, .96), (0, 1.)], 'lapis', d)
    fuse(s, at(-.17), unit(-.9*X - .25*Y - .12*Z))
    # the stick stands in a bronze foot; the piece of casing and the match lie on the same board
    foot = at(-1.4, -r - .06)
    floor = foot[2] - .3
    s.bar(at(1.5, -r - .06), foot, .055, 'cream')
    s.disc(foot*(1, 1, 0) + (floor + .2)*Z, .3, .4, 'bronze')
    s.disc(foot + .24*d, .11, .1, 'gold', d)
    plate(s, soften([(-2.1, -1.45), (2.3, -1.45), (2.3, .6), (-2.1, .6)], .3), .16, 'violet', (floor - .08)*Z, Z, lip=.05)
    aside = unit(X + .12*Y)
    top = facing(aside, Z)
    casing(s, -.12*Y + (floor - .2)*Z, r, long, (top - 62, top + 62), aside)
    match = .1*X - 1.05*Y + (floor + .06)*Z
    s.box(match + .7*X, (1.6, .1, .1), 'cream', (0, 0, 9), .015)
    egg(s, match - .13*X - .13*Y, [.17*X, .1*Y, .1*Z], 'coral')

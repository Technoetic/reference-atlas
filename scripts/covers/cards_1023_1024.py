"""Card scenes #1023 and #1024: two secrets made one, and a look below the surface."""
from math import cos, pi, radians, sin

import numpy as np

from art_studio import rotation
from covers import TAU, X, Y, Z, basis, edition, unit
from covers.shapes import FRONT, arc, flow, lathe, plate, skin


# ---- #1023 ----------------------------------------------------------------

def wafer(s, tip, high, wide):
    """An ice cream cone with crossing grooves."""
    lathe(s, tip, [(.03, 0), (wide, high), (wide + .07, high), (wide + .07, high + .16), (wide - .02, high + .16)], 'rust')
    t = np.linspace(.06, 1, 30)
    for way in (-1, 1):
        for start in np.arange(0, TAU, TAU/9):
            a, r = start + way*1.5*t, .03 + (wide - .03)*t
            s.tube(tip + np.stack([r*np.cos(a), r*np.sin(a), high*t], 1), .018, 'brass', 6, Z)


def twisted_swirl(s, foot, high, wide, mats):
    """A coil that narrows towards the top, laid from strands that wind round each other."""
    t = np.linspace(0, 1, 420)[:, None]
    a = TAU*3.6*t - pi/2
    out = np.cos(a)*X + np.sin(a)*Y
    path = foot + wide*(1 - t)**.8*np.minimum(1, 6*t + .5)*out + high*t*Z
    thick = .27*(1 - .55*t)*np.minimum(1, 14*t + .05)**.5
    for k, mat in enumerate(mats):
        turn = TAU*(7*t + k/len(mats))
        s.tube(path + .62*thick*(np.cos(turn)*out + np.sin(turn)*Z), .85*thick[:, :, None], mat, 16, Z)


def tap(s, at, flavours, pulled):
    """A gold star nozzle under the machine's head, its lever, and a badge that names the flavours by colour."""
    star = np.concatenate([arc((.2, .14)[k % 2], 22.5*k, 22.5*k + 14, 4) for k in range(16)])
    plate(s, star, .3, 'gold', at - .12*Z, Z, lip=.03)
    s.disc(at + .08*Z, .27, .14, 'silver')
    front = at - .3*Y + .58*Z
    s.disc(front, .13, .2, 'silver', Y)
    tip = front + (-.62*Y - .34*Z if pulled else -.42*Y + .5*Z)
    s.bar(front, tip, .045, 'silver')
    s.ball(tip, .13, 'red')
    badge = front + .5*Z
    s.disc(badge, .23, .08, 'gold', Y)
    for k, mat in enumerate(flavours):
        half = arc(.18, 90 + 180*k, 270 + 180*k, 30) if len(flavours) == 2 else arc(.18, 0, 354, 40)
        plate(s, half, .08, mat, badge - .04*Y, FRONT, lip=.02)


@edition(1023, "url:https://datatracker.ietf.org/doc/draft-connolly-cfrg-xwing-kem", "TWO FLAVOURS ONE TWIST",
         "The middle lever of an ice cream machine is pulled, and two flavours leave through one gold star nozzle as a single "
         "twist that nobody can part again, the way two secrets become one shared key.",
         -17, 13, "violet")
def two_flavours_one_twist(s):
    s.box(.35*Y + 1.68*Z, (4.5, 1.5, 1.3), 'jade', edge=.16)
    s.box(.8*Y - .3*Z, (4.1, .5, 2.9), 'ink', edge=.08)
    s.box(.1*Y - 1.72*Z, (4.5, 1.9, .24), 'jade', edge=.08)
    s.box(-.18*Y - 1.6*Z, (4., 1.1, .06), 'silver', edge=.02)
    for x, flavours in ((-1.45, ('violet',)), (0, ('violet', 'cream')), (1.45, ('cream',))):
        tap(s, x*X - .2*Y + .98*Z, flavours, len(flavours) == 2)
    cone = -.2*Y - 1.5*Z
    wafer(s, cone, .95, .5)
    twisted_swirl(s, cone + 1.16*Z, 1., .5, ('violet', 'cream'))
    s.ring(cone + .5*Z, .32, .05, 'gold')
    for a in (30, 150, 270):
        d = cos(radians(a))*X + sin(radians(a))*Y
        s.bar(cone + .32*d + .5*Z, cone + .48*d - .06*Z, .035, 'gold')
    for k in range(4):
        wafer(s, 1.5*X - .1*Y + (.24*k - 1.56)*Z, .95, .4)


# ---- #1024 ----------------------------------------------------------------

def pebble(s, c, sizes, mat, turn=np.eye(3), shape=None):
    """An ellipsoid, bent by `shape` when that is given."""
    a, b = np.meshgrid(np.linspace(0, TAU, 49), np.linspace(pi/2, -pi/2, 25))
    p = np.stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)], -1)*sizes
    skin(s, c + (shape(p) if shape else p) @ turn.T, mat)


def raised_tail(p):
    """Lift and narrow the back end of a duck's body."""
    back = (-p[..., :1] - .1).clip(0)
    return p*(1, 0, 1) + p*(0, 1, 0)*(1 - .75*back) + .75*back**1.6*Z


def paddling_leg(s, hip, swing):
    """A leg that swings from the hip, with a spread webbed foot."""
    shin = sin(radians(swing))*X - cos(radians(swing))*Z
    ankle = hip + .62*shin
    s.tube(flow([hip, hip + .3*shin + .05*X, ankle]), .05, 'coral')
    s.ball(ankle, .065, 'coral')
    toe = unit(.8*shin + .75*cos(radians(swing))*X + .3*sin(radians(swing))*Z)
    web = [(0, -.05), (.4, -.27), (.36, -.12), (.47, 0), (.36, .12), (.4, .27), (0, .05)]
    side = unit(.8*Y + .55*np.cross(toe, Y))
    face = np.cross(toe, side)
    u, v, _ = basis(face)
    plate(s, [(x*toe + y*side) @ np.array([u, v]).T for x, y in web], .05, 'coral', ankle, face, lip=.015)


def duck(s, at, coat, wing, swings):
    """A duck that floats at `at` and looks right, with its two legs below the water."""
    pebble(s, at + .12*Z, (.72, .4, .36), coat, shape=raised_tail)
    for e in (-1, 1):
        pebble(s, at - .1*X + .36*e*Y + .22*Z, (.42, .1, .2), wing, rotation(0, 14, 0))
        paddling_leg(s, at + (.08 - .1*e)*X + .18*e*Y - .16*Z, swings[e > 0])
    neck = flow([(.42, 0, .2), (.6, 0, .45), (.56, 0, .72), (.6, 0, .92)])
    s.tube(at + neck, np.linspace(.27, .19, len(neck))[:, None, None], coat, 20, Y)
    head = at + .62*X + .98*Z
    pebble(s, head, (.29, .24, .25), coat)
    pebble(s, head + .34*X - .05*Z, (.2, .14, .055), 'coral', rotation(0, 8, 0))
    for e in (-1, 1):
        s.ball(head + .13*X + .2*e*Y + .07*Z, .045, 'ink')


@edition(1024, "url:https://nodejs.org/en/blog/release/v24.8.0", "PADDLING IN PLAIN SIGHT",
         "The front of a pond is cut away, and below three ducks that glide along calmly every stroke of their orange feet is "
         "in view: a new window on the requests that share one connection.",
         14, 11, "lapis")
def paddling_in_plain_sight(s):
    wide, deep, low = 5.2, 2., -1.55
    s.box(deep/2*Y + low/2*Z, (wide, .08, -low), 'lapis', edge=.02)
    s.box((low - .06)*Z, (wide + .16, deep + .16, .16), 'ink', edge=.04)
    for e in (-1, 1):
        s.box(e*wide/2*X + low/2*Z, (.08, deep, -low), 'lapis', edge=.02)
        s.bar(e*wide/2*X - deep/2*Y + low*Z, e*wide/2*X - deep/2*Y + .08*Z, .05, 'silver')
    x, y = np.meshgrid(np.linspace(-wide/2, wide/2, 160), np.linspace(deep/2, -deep/2, 40))
    ripple = .02*np.sin(5*x + 1.6*np.sin(2*y)) + .012*np.sin(9*y - 2*x)
    skin(s, np.stack([x, y, ripple], -1), 'ice')
    s.tube(np.stack([x[-1], y[-1], ripple[-1]], 1), .04, 'ice', normal=Y)
    rng = np.random.default_rng(1024)
    for _ in range(60):
        size = rng.uniform(.07, .17)
        at = rng.uniform(-wide/2 + .2, wide/2 - .2)*X + rng.uniform(-.85, .8)*Y + (low + .4*size)*Z
        pebble(s, at, (1.5*size, 1.2*size, .7*size), ('cream', 'bone', 'brass')[rng.integers(3)])
    for x, high, lean in ((-2.38, 1.5, -.1), (-2.2, 1.15, .1)):
        root = x*X + .72*Y + low*Z
        s.tube(flow([root, root + (.6*high - low/2)*Z, root + lean*X + (high - low)*Z]), .035, 'olive')
        pebble(s, root + lean*X + (high - low - .1)*Z, (.09, .09, .27), 'bronze')
    duck(s, -1.62*X + .02*Y, 'cream', 'bone', (-34, 26))
    duck(s, .02*X - .12*Y, 'brass', 'gold', (48, -46))
    duck(s, 1.6*X + .02*Y, 'jade', 'olive', (-24, 2))

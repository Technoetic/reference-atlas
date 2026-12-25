"""Card scenes #1016 to #1022: lists of the sky matched, tested and traced, told with everyday things."""
from itertools import product
from math import cos, pi, radians, sin

import numpy as np

from art_studio import rotation
from covers import TAU, X, Y, Z, basis, edition, orbit, unit
from covers.shapes import FRONT, arc, dashes, flow, heading, lathe, plate, shell, skin, soften


def spread(count):
    """Unit vectors spread evenly over a sphere."""
    h, a = 1 - (2*np.arange(count) + 1)/count, np.radians(137.5*np.arange(count))
    return np.stack([(1 - h*h)**.5*np.cos(a), (1 - h*h)**.5*np.sin(a), h], 1)


# ---- #1016 ----------------------------------------------------------------

CELL, COLS, ROWS = .46, 8, 5
WIDE, DEEP = CELL*COLS, CELL*ROWS
SHARED = {(1, 1), (4, 0), (6, 1)}  # cells with a hole in both sheets
LOWER = SHARED | {(0, 0), (2, 0), (5, 2), (7, 0), (3, 1), (0, 3), (4, 4), (6, 4), (2, 3)}
UPPER = SHARED | {(0, 4), (2, 2), (4, 3), (7, 4), (6, 3), (2, 4)}


def punched_sheet(s, z, holes, mat, trim):
    """A level sheet of square cells inside a thin frame; the cells in `holes` have a round hole."""
    a = np.radians(np.linspace(0, 360, 33))[:, None]
    spoke = np.cos(a)*X + np.sin(a)*Y
    square = CELL/2*spoke/np.maximum(abs(np.cos(a)), abs(np.sin(a)))
    for i, j in product(range(COLS), range(ROWS)):
        p = cell_middle(i, j, z)
        rim = p + (.13 if (i, j) in holes else 0)*spoke
        s.surface(np.stack([rim, p + square]), np.broadcast_to(Z, (2, 33, 3)), mat)
        if (i, j) in holes:
            s.surface(np.stack([rim, rim - .07*Z]), np.broadcast_to(-spoke, (2, 33, 3)), mat)
            s.ring(p, .135, .018, trim)
    for e in (-1, 1):
        s.box(e*DEEP/2*Y + (z - .03)*Z, (WIDE + .12, .08, .12), trim, edge=.025)
        s.box(e*WIDE/2*X + (z - .03)*Z, (.08, DEEP + .12, .12), trim, edge=.025)


def cell_middle(i, j, z):
    return (CELL*(i + .5) - WIDE/2)*X + (CELL*(j + .5) - DEEP/2)*Y + z*Z


@edition(1016, "arxiv:1703.02300", "PINS THROUGH BOTH",
         "Pins are dropped into two punched sheets, and only the three glowing ones fall all the way, because just there "
         "both sheets have a hole: the entries that two long lists share.",
         22, 29, "ember")
def pins_through_both(s):
    low, high, long = .3, 1.02, 1.62
    punched_sheet(s, low, LOWER, 'silver', 'silver')
    punched_sheet(s, high, UPPER, 'ink', 'gold')
    for i, j in product((-1, 1), repeat=2):
        post = i*(WIDE/2 + .02)*X + j*(DEEP/2 + .02)*Y
        s.bar(post - .66*Z, post + (high + .1)*Z, .05, 'gold')
        s.ball(post + (high + .13)*Z, .075, 'gold')
        s.disc(post - .68*Z, .17, .1, 'bronze')
    for i, j in UPPER:
        fallen = (i, j) in SHARED
        tip = cell_middle(i, j, high + .12 - long if fallen else low)
        s.bar(tip, tip + long*Z, .055, 'ember' if fallen else 'silver')
        s.ball(tip + long*Z, .15, 'ember' if fallen else 'ice')


# ---- #1017 ----------------------------------------------------------------

def star_projector(s, c, d):
    """Two star balls full of lenses, joined by a cage and carried by a fork; returns the middles of the balls."""
    u = basis(d)[0]
    balls = c + .82*d, c - .82*d
    for ball in balls:
        s.ball(ball, .5, 'ink', 48)
        s.ring(ball, .5, .03, 'silver', d)
        for q in spread(22):
            s.disc(ball + .5*q, .1, .16, 'silver', q)
            s.disc(ball + .57*q, .066, .05, 'star', q)
    for q in orbit(8, .3, d):
        s.bar(c + q - .5*d, c + q + .5*d, .03, 'silver')
    for h, r in ((-.3, .33), (0, .4), (.3, .33)):
        s.ring(c + h*d, r, .05, 'gold', d)
    for e in (-1, 1):
        s.disc(c + .46*e*u, .12, .14, 'gold', u)
        s.tube(flow([c + .5*e*u, c + .62*e*u - .4*Z, c + .32*e*u - .95*Z, c - 1.15*Z]), .07, 'silver')
    s.disc(c - 1.25*Z, .3, .4, 'silver')
    return balls


@edition(1017, "arxiv:1709.09665", "IMITATION SKY",
         "A planetarium projector throws its artificial stars onto a blue dome where gold rings mark the real ones; "
         "all but one land inside their rings, and the amber one misses.",
         -14, 14, "lapis")
def imitation_sky(s):
    c, r = .1*Z, 2.75
    t = np.radians(np.linspace(-31, 89.5, 50))
    shell(s, c, np.stack([r*np.cos(t), r*np.sin(t)], 1), .07, 'lapis', (6, 158))
    s.ring(c + r*sin(t[0])*Z, r*cos(t[0]), .055, 'silver', Z, (6, 158))
    plate(s, arc(2.6, -40, 200, 90), .14, 'ink', c - 1.5*Z, Z, lip=.04)
    balls = star_projector(s, c - .5*Y, unit(.62*X + .1*Y + .8*Z))

    def aim(turn, high):
        return cos(radians(high))*heading(turn) + sin(radians(high))*Z
    for turn, high, miss in ((30, 16, 0), (50, 38, 0), (80, 56, 0), (98, 8, 20), (116, 50, 0), (138, 14, 0)):
        light = c + (r - .12)*aim(turn + .2*miss, high + miss)
        s.ring(c + (r - .12)*aim(turn, high), .24, .035, 'gold', aim(turn, high))
        mat = 'ember' if miss else 'star'
        s.ball(light, .11, mat)
        ball = min(balls, key=lambda b: np.linalg.norm(b - light))
        s.bar(ball + .6*unit(light - ball), light, .016, mat)


# ---- #1018 ----------------------------------------------------------------

def bunch(s, top, long, wide, mat, rng):
    """Grapes packed round a hanging stalk, wide at the shoulder and ending in a single one."""
    s.bar(top, top - .3*Z, .035, 'olive')
    levels = round(long/.23)
    for k in range(levels):
        t = k/(levels - 1)
        r = wide*min(1, .55 + 2.4*t)*(1 - t**1.6)
        count = max(1, round(TAU*r/.33))
        for q in orbit(count, r if count > 1 else 0, offset=rng.uniform(0, 1)):
            s.ball(top - (.3 + t*long)*Z + q + rng.uniform(-.03, .03, 3), rng.uniform(.17, .195), mat, 20)


def vine_leaf(s, root, face, turn, size):
    """A lobed leaf with veins; its stalk end is at the root and its tip points along `turn` degrees."""
    a = np.radians(np.arange(-178, 180, 4))
    r = np.interp(np.degrees(abs(a)), (0, 30, 60, 92, 122, 158, 180), (1.06, .74, 1., .7, .84, .6, .2))
    r *= size*(1 + .05*np.cos(24*a))
    u, v, face = basis(face)
    tip = cos(radians(turn))*u + sin(radians(turn))*v
    middle = root + .8*size*tip
    plate(s, np.stack([r*np.cos(a), r*np.sin(a)], 1), .05, 'jade', middle, face, turn, .015)
    for lobe, long in ((-122, .6), (-60, .78), (0, .84), (60, .78), (122, .6)):
        b = radians(turn + lobe)
        s.bar(middle + .02*face, middle + long*size*(cos(b)*u + sin(b)*v) + .03*face, .016, 'olive')


def harvest_tag(s, stalk, at, turn):
    """A written paper tag on a thread."""
    card = soften([(-.2, -.4), (.2, -.4), (.2, .12), (.09, .24), (-.09, .24), (-.2, .12)], .04, 4)
    u, v, face = basis(FRONT - .2*X + .42*Z)
    plate(s, card, .05, 'cream', at, face, turn, .015)
    s.tube(flow([stalk, stalk + .5*(at - stalk) - .2*Y + .16*Z, at + .15*v + .05*face]), .02, 'gold')
    for y, long in ((-.06, .22), (-.17, .26), (-.28, .16)):
        p = at + (long/2 - .13)*u + (y + .02)*v + .03*face
        s.bar(p - long/2*u, p + long/2*u, .02, 'ink')


@edition(1018, "arxiv:2509.06805", "TAGGED BUNCHES",
         "Three bunches of grapes hang from one old vine; two wear the paper tag of an earlier harvest list, while the "
         "newly found pink one has only an empty string and still has to be confirmed.",
         -22, 14, "violet")
def tagged_bunches(s):
    rng = np.random.default_rng(1018)
    arm = flow([(-2.1, 0, -1.2), (-1.92, .05, -.5), (-2.15, 0, .2), (-1.7, 0, 1), (-.6, 0, 1.5), (.7, 0, 1.4), (1.95, 0, .9)], 140)
    t = np.linspace(0, 1, 140)[:, None]
    for k in range(3):
        twist = TAU*(2.6*t + k/3)
        s.tube(arm + .11*(1.1 - t)*(np.cos(twist)*X + np.sin(twist)*Y), .13*(1.12 - t)[:, :, None], 'bronze')
    lathe(s, -2.1*X - 1.8*Z, [(.42, 0), (.6, .58), (.68, .58), (.68, .76), (.58, .76), (.55, .68), (0, .68)], 'rust')
    loose = [(0, 0, -.1), (-.2, -.6, -.25), (-.24, -.76, -.65), (-.08, -.8, -1.0), (-.32, -.8, -1.06), (-.26, -.77, -.7)]
    for x, z, long, wide, mat in ((-.86, 1.36, 2., .54, 'violet'), (.5, 1.4, 2.3, .6, 'violet'), (1.9, .94, 1.85, .52, 'rose')):
        top = x*X + z*Z
        bunch(s, top, long, wide, mat, rng)
        if mat == 'violet':
            harvest_tag(s, top - .12*Z, top - .14*X - .9*Y - .9*Z, 12)
        else:
            s.tube(top + flow(loose), .024, 'gold')
    for x, z, turn, size in ((-1.85, .9, 150, .5), (-1.2, 1.36, 95, .54), (-.1, 1.52, 70, .58), (.4, 1.44, 130, .46),
                             (1.15, 1.3, 60, .54), (1.95, .94, 15, .46), (-2.1, .1, 200, .44)):
        vine_leaf(s, x*X - .2*Y + z*Z, FRONT + .5*Z + rng.uniform(-.3, .3)*X, turn, size)


# ---- #1019 ----------------------------------------------------------------

SOCK = flow([(-.27, 0), (-.27, -.8), (-.25, -1.45), (-.34, -1.82), (-.22, -2.08), (.1, -2.12), (.55, -2.14), (.82, -2.04),
             (.86, -1.84), (.66, -1.66), (.36, -1.5), (.27, -1.2), (.27, -.6), (.27, 0)], 120)


def sock(s, at, turn, wool, trim, stars, thread):
    """A knee sock that hangs from `at`, with trimmed cuff, heel and toe and a pattern of linked dots."""
    u, v, w = basis(FRONT)
    c, d = cos(radians(turn)), sin(radians(turn))

    def place(x, y):
        return at + (x*c - y*d)*u + (x*d + y*c)*v
    plate(s, SOCK, .28, wool, at, FRONT, turn, .11)
    for way, limit in (((.94, -.34), 1.22), ((-.8, -.6), 1.18)):
        plate(s, SOCK[SOCK @ way > limit], .31, trim, at, FRONT, turn, .11)
    plate(s, soften([(-.32, -.3), (.32, -.3), (.32, .04), (-.32, .04)], .06), .34, trim, at, FRONT, turn, .11)
    for x in np.linspace(-.24, .24, 6):
        s.bar(place(x, -.25) + .16*w, place(x, 0) + .16*w, .035, trim)
    dots = [place(x, y) + .15*w for x, y in stars]
    s.chain(dots, .014, thread)
    for p in dots:
        s.ball(p, .062, thread)


def peg(s, at):
    """A clothes peg that grips the line and whatever hangs on it."""
    for e in (-1, 1):
        s.box(at + .21*e*Y + .02*Z, (.12, .07, .52), 'brass', (4*e, 0, 0), .025)
    s.disc(at + .1*Z, .06, .5, 'silver', Y)


@edition(1019, "arxiv:1808.09151", "ONE ODD SOCK",
         "Knee socks are pegged to a line in pairs because they show the same pattern of linked dots, the way a star is "
         "recognised in two sky lists, and one green sock is still waiting for its twin.",
         17, 9, "ice")
def one_odd_sock(s):
    cord = flow([(-2.4, 0, .3), (-1.2, 0, .12), (0, 0, .06), (1.2, 0, .1), (2.52, 0, .32)])
    s.tube(cord, .035, 'cream')
    for x, z in ((-2.4, .3), (2.52, .32)):
        s.bar(x*X - 2.4*Z, x*X + .5*Z, .08, 'bronze')
        s.ball(x*X + .55*Z, .13, 'gold')
        s.ring(x*X + z*Z, .085, .035, 'cream')
        s.disc(x*X - 2.42*Z, .3, .12, 'bronze')
    wave = [(-.1, -.5), (.1, -.72), (-.1, -.95), (.1, -1.18), (-.06, -1.42), (.2, -1.72)]
    ladle = [(.12, -.48), (.02, -.7), (-.02, -.94), (-.1, -1.18), (-.06, -1.52), (.24, -1.62), (.14, -1.22), (-.1, -1.18)]
    cross = [(-.02, -.5), (0, -.95), (-.17, -.84), (0, -.95), (.17, -1.06), (0, -.95), (.02, -1.4), (.26, -1.8)]
    for x, wool, trim, stars, thread in ((-1.75, 'lapis', 'cream', wave, 'gold'), (-.2, 'coral', 'bone', ladle, 'ink')):
        sock(s, (x + .36)*X + .17*Y, 4, wool, trim, stars, thread)
        sock(s, x*X - .17*Y, -3, wool, trim, stars, thread)
        peg(s, (x + .18)*X + .1*Z - .02*Y)
    sock(s, 1.43*X + .05*Z, 7, 'jade', 'gold', cross, 'cream')
    for x, z in ((1.43, .12), (2.1, .23)):
        peg(s, x*X + z*Z)


# ---- #1020 ----------------------------------------------------------------

def page_height(x):
    """Height of the open pages at a distance from the spine."""
    q = np.abs(x)/1.4
    return .1 + .2*np.sin(pi*q**.6)*(1 - .35*q)


def printed(s, points, mat, r=.022):
    """A closed line of ink that follows the page."""
    p = np.vstack([points, points[:1]])
    s.tube(np.column_stack([p, page_height(p[:, 0]) + .012]), r, mat, 8, Z)


def booklet(s):
    s.box(.03*Z, (3.0, 2.14, .06), 'red', edge=.025)
    for side in (-1, 1):
        for k in range(5):
            x = side*np.linspace(0, 1.4 - .012*k, 30)[::side]
            grid = np.stack([np.stack([x, 0*x + q, page_height(x)*(1 - .16*k)], 1) for q in np.linspace(1, -1, 5)])
            skin(s, grid, 'cream' if k % 2 == 0 else 'rust')
    s.bar(-1.03*Y + .1*Z, 1.03*Y + .1*Z, .022, 'gold')


def telescope_portrait(s, c):
    """The picture on the first page: a mirror dish on its mount."""
    at = c[0]*X + c[1]*Y + (page_height(c[0]) + .02)*Z
    s.box(at, (.92, .98, .05), 'ink', edge=.02)
    dish = np.concatenate([arc(.4, 150, 285, 24), arc(.288, 285, 150, 24)]) + (.1, .1)
    plate(s, dish, .07, 'ice', at + .04*Z, Z, lip=.015)
    focus = at + .24*X + .24*Y + .08*Z
    for a in (155, 218, 280):
        s.bar(at + (.1 + .33*cos(radians(a)))*X + (.1 + .33*sin(radians(a)))*Y + .07*Z, focus, .014, 'silver')
    s.ball(focus, .06, 'mint')
    plate(s, [(-.3, -.4), (.14, -.4), (-.05, -.14), (-.12, -.14)], .06, 'gold', at + .04*Z, Z, lip=.01)


def hand_stamp(s, foot, d):
    """A turned wooden handle on a round metal foot with a rubber face."""
    s.disc(foot + .04*d, .36, .08, 'ember', d)
    s.disc(foot + .15*d, .39, .14, 'silver', d)
    knob = [(.2, .2), (.16, .34), (.11, .52), (.13, .7), (.25, .86), (.31, 1.04), (.27, 1.22), (.13, 1.33), (0, 1.35)]
    lathe(s, foot, flow(knob, 50), 'bronze', d)
    s.ring(foot + .5*d, .12, .025, 'gold', d)


@edition(1020, "arxiv:1601.02491", "EVERY STOP STAMPED",
         "An open red travel pass shows a mirror telescope where the portrait would be and one mark for every stop its "
         "data has made; the hand stamp has just lifted from the newest, still glowing one.",
         -16, 44, "red")
def every_stop_stamped(s):
    booklet(s)
    telescope_portrait(s, (-.72, .3))
    for y, long in ((-.42, .92), (-.6, .7), (-.78, .84)):
        x = np.linspace(-1.18, long - 1.18, 24)
        s.tube(np.stack([x, 0*x + y, page_height(x)], 1), .032, 'ink', normal=Z)
    printed(s, arc(.25, 0, 354, 60) + (.4, .6), 'jade', .026)
    printed(s, arc(.16, 0, 354, 40) + (.4, .6), 'jade')
    printed(s, soften(arc(.26, 30, 330, 6) + (.94, .62), .05), 'lapis', .026)
    printed(s, soften(arc(.14, 90, 330, 3) + (.94, .6), .03), 'lapis')
    printed(s, soften(np.array([(-.2, -.28), (.2, -.28), (.2, .28), (-.2, .28)]) + (.36, -.16), .06), 'violet', .026)
    cog = np.concatenate([arc((.225, .315)[k % 2], 18*k + 2, 18*k + 16, 6) for k in range(20)])
    printed(s, cog + (1, -.5), 'ember', .028)
    printed(s, arc(.13, 0, 350, 40) + (1, -.5), 'ember')
    hand_stamp(s, 1.36*X - .42*Y + .72*Z, unit(.42*X + .1*Y + .9*Z))


# ---- #1021 ----------------------------------------------------------------

def toy_top(s, tip, d):
    """A spinning top in painted rings, standing on its tip along `d`."""
    rings = (('gold', [(0, 0), (.05, .08), (.12, .2)]), ('red', [(.12, .2), (.46, .5)]), ('cream', [(.46, .5), (.68, .72)]),
             ('red', [(.68, .72), (.78, .86), (.76, 1.)]), ('gold', [(.76, 1.), (.6, 1.1)]), ('red', [(.6, 1.1), (.3, 1.2)]),
             ('gold', [(.3, 1.2), (.12, 1.26), (.08, 1.34), (.075, 1.78), (.12, 1.84), (.1, 1.92), (0, 1.94)]))
    for mat, profile in rings:
        lathe(s, tip, profile, mat, d)
    for r, h, turn in ((.98, .84, 200), (1.1, .98, 20), (.9, 1.12, 110)):
        s.ring(tip + h*d, r, .018, 'star', d, (turn, turn + 95))


@edition(1021, "arxiv:astro-ph/0505431", "KNOCKED OFF COURSE",
         "A spinning top draws a tidy spiral through gold studs on a framed slate until a coral pebble strikes it, and from "
         "that moment its line runs a step away from the studs it should have met.",
         14, 36, "jade")
def knocked_off_course(s):
    first, hit, end = 228 - 1080, 228, 332  # degrees along the spiral

    def course(turn):
        return .3 + 1.15*(turn - first)/1080

    def draw(turn, r, mat):
        a = np.radians(turn)
        s.tube(np.stack([r*np.cos(a), r*np.sin(a), 0*a + .03], 1), .03, mat, normal=Z)
    s.box(-.28*Y - .1*Z, (4.8, 4.3, .2), 'carbon')
    for e in (-1, 1):
        s.box(e*2.4*X - .28*Y - .06*Z, (.3, 4.6, .32), 'brass', edge=.05)
        s.box((e*2.15 - .28)*Y - .06*Z, (5.1, .3, .32), 'brass', edge=.05)
    turn, since = np.linspace(first, hit, 700), np.linspace(0, end - hit, 260)
    draw(turn, course(turn), 'mint')
    r = 1.45 + .42*(1 - np.exp(-since/3)) + .16*np.exp(-since/16)*np.sin(since/2.2)
    draw(hit + since, r, 'ember')
    stud = first
    while stud < end:
        s.ball(course(stud)*heading(stud) + .04*Z, .06, 'gold')
        stud += np.degrees(.5/course(stud))
    toy_top(s, r[-1]*heading(end) + .03*Z, unit(.2*X + .12*Y + Z))
    way = heading(hit - 14)  # where the pebble came from
    stone = course(hit)*heading(hit) + .5*way + .14*Z
    s.box(stone, (.34, .28, .26), 'coral', (25, 30, 40), .1)
    dashes(s, np.linspace(stone + 1.1*way + .5*Z, stone + .22*way + .1*Z, 300), 4, .04, 'coral')


# ---- #1022 ----------------------------------------------------------------

def on_egg(d, lumps=()):
    """Move unit vectors out to the skin of an egg that bulges towards the lumps."""
    x, y, z = np.moveaxis(d, -1, 0)
    r = ((x*x + y*y)/(.57*(1 - .17*z))**2 + z*z/.75**2)**-.5
    return (r*(1 + sum(.24*np.exp(11*(d @ q - 1)) - .01 for q in lumps)))[..., None]*d


def eggshell(s, c, top, bottom, tilt=np.eye(3), lumps=()):
    """Shell between two height angles, which may change with the turn, with its inner face."""
    turn = np.linspace(0, TAU, 145)
    high = top + (bottom - top)*np.linspace(0, 1, 50)[:, None]*np.ones(145)
    p = on_egg(np.stack([np.cos(turn)*np.cos(high), np.sin(turn)*np.cos(high), np.sin(high)], -1), lumps) @ tilt.T
    skin(s, c + p, 'cream')
    skin(s, c + .94*p[:, ::-1], 'bone')


def ugly_egg(s, c):
    """A lumpy egg with blotches that follow its skin."""
    rng = np.random.default_rng(5)
    lumps = unit(rng.normal(size=(7, 3)))
    eggshell(s, c, pi/2, -pi/2, lumps=lumps)
    grow, spin = np.meshgrid(np.linspace(.01, 1, 8), np.linspace(0, TAU, 40), indexing='ij')
    for k, d in enumerate(spread(34)):
        u, v, _ = basis(d)
        ragged = sum(.16*np.sin(n*spin + rng.uniform(0, TAU)) for n in (2, 3, 5))
        size = (grow*rng.uniform(.05, .2)*(1 + ragged))[..., None]
        blotch = unit(d + size*(np.cos(spin)[..., None]*u + np.sin(spin)[..., None]*v))
        skin(s, c + 1.008*on_egg(blotch, lumps), 'olive' if k % 3 else 'rust')


@edition(1022, "arxiv:1409.6543", "THREE EGG VERDICTS",
         "Three eggs stand in a green rack, one smooth, one cracked and one lumpy and blotched, and the three small lamps "
         "below each show three verdicts, which agree on the first two but not on the last.",
         16, 17, "olive")
def three_egg_verdicts(s):
    s.box(-.55*Z, (4.5, 1.5, .8), 'jade', edge=.1)
    s.box(-1.*Z, (4.8, 1.8, .14), 'bronze')
    for x, lamps in ((-1.45, ('mint',)*3), (0, ('ember',)*3), (1.45, ('mint', 'ember', 'mint'))):
        s.disc(x*X - .13*Z, .5, .1, 'gold', hole=.4)
        s.box(x*X - .75*Y - .55*Z, (1.16, .08, .42), 'ink', edge=.03)
        for k, mat in enumerate(lamps):
            p = (x + .34*(k - 1))*X - .8*Y - .55*Z
            s.ring(p, .12, .025, 'gold', Y)
            s.ball(p, .1, mat)
    egg = .45*Z
    eggshell(s, egg - 1.45*X, pi/2, -pi/2)
    zigzag = .03 + .34*np.abs(np.linspace(.5, 18.5, 145) % 2 - 1)
    eggshell(s, egg, zigzag, -pi/2)
    s.disc(egg + .02*Z, .5, .04, 'ink')
    eggshell(s, egg + .17*X + .2*Z, pi/2, zigzag, rotation(0, 24, 0))
    ugly_egg(s, egg + 1.45*X)

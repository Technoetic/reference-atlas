"""Card scenes #1010 to #1015: six standards for bar codes, each shown as an everyday thing."""
from math import pi

import numpy as np

from covers import TAU, X, Y, Z, edition, unit
from covers.shapes import arc, flow, ray, skin, slab, turned

KEY_LIGHT = np.array([-.54, .74, .4])  # its direction as the viewer sees it: from the upper left


# ---- shared parts ----------------------------------------------------------

def pebble(s, p, r, high, mat, taper=0., lit=0., n=32):
    """An egg or a flat stone with this radius and half height; taper makes the upper end the narrow one.

    The studio light turns pale round things grey; lit leans their normals towards the key light, which keeps them pale."""
    a, b = np.meshgrid(np.linspace(0, TAU, n + 1), np.linspace(-pi/2, pi/2, n//2 + 1))
    reach, rise = r*np.cos(b)*(1 - taper*np.sin(b)), high*np.sin(b)
    out, up = high*np.cos(b), r*(np.sin(b)*(1 - taper*np.sin(b)) + taper*np.cos(b)**2)
    normal = unit(np.stack([out*np.cos(a), out*np.sin(a), up], -1)) + lit*(s.camera @ KEY_LIGHT)
    s.surface(p + np.stack([reach*np.cos(a), reach*np.sin(a), rise], -1), unit(normal), mat)


def enlarge(s, factor):
    """Scale the finished scene. Parts shade each other within a fixed distance, so crowded ones stay bright when all is larger."""
    for faces, _ in s.mesh:
        faces[..., :3] *= factor


def filled(rows):
    """(row, column) of every 1 in rows of 0 and 1; the first row lies at the back."""
    return np.argwhere(np.array([[int(c) for c in row] for row in rows]))


# ---- the cards -------------------------------------------------------------

@edition(1010, "iso:15415", "EGG BY EGG",
         "A lamp bends over a violet tray whose eggs are set out like a square code, and one egg lights up with a crack "
         "in its shell, because every single cell is checked before the whole gets its grade.",
         24, 38, "violet")
def egg_by_egg(s):
    pitch, count, r, high, taper = .62, 6, .25, .33, .13
    half = count*pitch/2
    fine = np.linspace(-half - .1, half + .1, 13*count + 1)
    x, y = np.meshgrid(fine, -fine)
    inside = ((half - np.maximum(abs(x), abs(y)))/.08).clip(0, 1)
    cups = .12*(np.cos(TAU*x/pitch) + np.cos(TAU*y/pitch)).clip(-2, 1.2)
    skin(s, np.stack([x, y, .1 + (cups - .1)*inside], -1), 'violet')
    for e in (-1, 1):
        s.box(e*(half + .1)*X - .06*Z, (.07, 2*half + .27, .36), 'violet', edge=.03)
        s.box(e*(half + .1)*Y - .06*Z, (2*half + .27, .07, .36), 'violet', edge=.03)

    def place(i, j):
        return ((j + .5)*pitch - half)*X + (half - (i + .5)*pitch)*Y + .14*Z
    cracked = 3, 3
    for i, j in filled(('101010', '110011', '101010', '110101', '101010', '111111')):
        mat = 'ember' if (i, j) == cracked else 'cream' if (i + 2*j) % 3 else 'bone'
        pebble(s, place(i, j), r, high, mat, taper, 1.2)
    egg = place(*cracked)
    for line in (((290, 84), (264, 64), (292, 50), (274, 34), (304, 22), (290, 6), (312, -8)),
                 ((292, 50), (318, 47), (326, 32)), ((274, 34), (252, 26), (246, 10))):
        a, b = np.radians(np.array(line)).T
        out = (r + .006)*np.cos(b)*(1 - taper*np.sin(b))
        s.chain(egg + np.stack([out*np.cos(a), out*np.sin(a), (high + .006)*np.sin(b)], 1), .011, 'ink')
    d = unit(.38*X + 1.1*Y + .72*Z)
    lamp, clamp = egg + 1.1*d, (half + .1)*X + .8*Y + .16*Z
    turned(s, lamp, [(.42, -.02), (.44, .02), (.17, .4), (.13, .44), (.13, .62), (.09, .68), (0, .68)], 'gold', d)
    s.disc(lamp + .03*d, .4, .04, 'star', d)
    s.box(clamp - .04*Z, (.24, .34, .3), 'silver', edge=.05)
    neck = [clamp, clamp + .6*Z, clamp + 1.2*Z + .04*Y, clamp + 1.5*Z - .3*X + .2*Y, lamp + 1.02*d + .12*Z, lamp + .64*d]
    s.tube(flow(neck), .045, 'silver')
    enlarge(s, 4)


@edition(1011, "iso:15416", "ONE FLAT KEY",
         "A humming tuning fork stands on a row of dark and pale piano keys, and a single coral key has sunk below the "
         "rest: bar after bar is tried against one fixed standard.",
         -20, 33, "red")
def one_flat_key(s):
    wide, long, count = .43, 2.2, 10
    at = (np.arange(count) - (count - 1)/2)*wide
    for i, x in enumerate(at):
        flat = i == 6
        s.box(x*X - (.1 if flat else 0)*Z, (wide - .025, long, .28), 'coral' if flat else 'bone', (5 if flat else 0, 0, 0), edge=.035)
    for i in (0, 1, 3, 4, 5, 7, 8):
        s.box((at[i] + wide/2)*X + .42*Y + .26*Z, (.24, 1.36, .28), 'ink', edge=.05)
    side = count*wide/2 + .16
    for e in (-1, 1):
        s.box(e*side*X + .1*Y + .04*Z, (.3, 2.6, .66), 'red', edge=.07)
    s.box(1.26*Y + .24*Z, (2*side + .3, .24, 1.06), 'red', edge=.07)
    s.box(.1*Y - .32*Z, (2*side + .3, 2.6, .2), 'red', edge=.06)
    s.box(1.13*Y + .55*Z, (2*side - .3, .03, .05), 'gold', edge=.01)
    foot = at[2]*X - .55*Y + .16*Z
    crook, gap = foot + .84*Z, .25
    tine = np.linspace(.02, 1.9, 20)
    path = np.concatenate([[(-gap, z) for z in tine[::-1]], arc(gap, 180, 360, 24), [(gap, z) for z in tine]])
    s.tube(crook + path[:, :1]*X + path[:, 1:]*Z, .1, 'gold', 20, Y)
    for e in (-1, 1):
        s.disc(crook + e*gap*X + 1.9*Z, .1, .04, 'gold')
    s.bar(crook - gap*Z, foot + .06*Z, .07, 'gold')
    s.ball(foot + .1*Z, .13, 'gold')
    for e, middle in ((-1, 0), (1, 180)):
        for k in (1, 2, 3):
            s.ring(crook + e*(gap - .05)*X + 1.5*Z, .2 + .16*k, .022, 'star', Y, (middle - 30, middle + 30))


@edition(1012, "iso:15417", "SWAP THE SLEEVE",
         "A paint roller rolls blue bars of unequal width across a cream board, and two more sleeves with other rings "
         "stand ready behind it, just as this code switches between three sets of signs to stay short.",
         28, 38, "ice")
def swap_the_sleeve(s):
    cell, r, start = .087, .37, -2.1
    patterns = (2, 1, 1, 2, 3, 2, 1, 1, 2, 3, 2), (1, 3, 2, 1, 1, 1, 3, 2, 1, 3, 2), (3, 1, 1, 2, 1, 3, 1, 1, 2, 1, 4)

    def sleeve(p, axis, rings, mat):
        """Bare core with raised rings; returns the middle and the width of every ring."""
        ends = (np.cumsum((0, *rings)) - sum(rings)/2)*cell
        s.disc(p, r - .08, sum(rings)*cell + .14, 'bone', axis, .1)
        bars = [((a + b)/2, b - a) for a, b in zip(ends[::2], ends[1::2])]
        for m, w in bars:
            s.disc(p + m*axis, r, w, mat, axis)
        return bars
    s.box(-.45*X + .5*Y - .07*Z, (3.6, 3.3, .14), 'cream', edge=.03)
    axle = 1.0*X + r*Z
    for m, w in sleeve(axle, Y, patterns[0], 'lapis'):
        s.box((start + axle[0])/2*X + m*Y + .005*Z, (axle[0] - start, w, .03), 'lapis', edge=.01)
    for p, rings, mat in ((-.15*X + 1.66*Y, patterns[1], 'jade'), (.85*X + 1.6*Y, patterns[2], 'coral')):
        sleeve(p + (sum(rings)*cell/2 + .07)*Z, Z, rings, mat)
    grip = unit(.9*X + .42*Z)
    s.tube(flow([axle + along*grip - side*Y for along, side in
                 ((0, .9), (0, 1.12), (.12, 1.24), (.5, 1.2), (.74, .96), (.78, .36), (.88, .06), (1.1, 0))]), .05, 'silver')
    shape = flow([(.07, -.08), (.12, 0), (.17, .12), (.16, .45), (.13, .75), (.17, 1.2), (.17, 1.5), (.08, 1.62), (0, 1.63)], 60)
    turned(s, axle + 1.05*grip, shape, 'brass', grip)


@edition(1013, "iso:16022", "TINY LABEL",
         "Steel tweezers lower a black chip onto its gold pads on a green circuit board, and the small square of pale cells "
         "on top, with two solid edges, is all the label that such a part has room for.",
         -24, 42, "jade")
def tiny_label(s):
    s.box(-.3*X - .09*Z, (4.4, 3.3, .18), 'jade', edge=.04)
    chip, half = .72*Z, .92
    for e in (-1, 1):
        for i, y in enumerate(np.linspace(-.72, .72, 7)):
            out = 1.42 + .1*abs(i - 3)
            s.box(e*1.14*X + y*Y + .015*Z, (.36, .14, .03), 'gold', edge=.01)
            s.box(e*(1.3 + out)/2*X + y*Y + .008*Z, (out - 1.3, .045, .02), 'gold', edge=.005)
            s.disc(e*out*X + y*Y + .01*Z, .065, .03, 'gold')
            for x, z, sizes in ((.96, 0, (.16, .11, .05)), (1.03, -.12, (.05, .11, .28)), (1.12, -.25, (.2, .11, .05))):
                s.box(chip + e*x*X + y*Y + z*Z, sizes, 'silver', edge=.02)
    for x, y in ((-2.1, -1.25), (-2.1, 1.25), (1.5, -1.25), (1.5, 1.25)):
        s.disc(x*X + y*Y + .01*Z, .2, .04, 'gold', hole=.1)
    for x, y, mat in ((-1.3, -1.3, 'rust'), (-.75, -1.3, 'cream'), (-.2, -1.3, 'rust'), (-1.3, 1.3, 'cream'), (-.75, 1.3, 'rust')):
        s.box(x*X + y*Y + .1*Z, (.2, .2, .2), mat, edge=.02)
        for e in (-1, 1):
            s.box((x + .13*e)*X + y*Y + .1*Z, (.09, .21, .21), 'silver', edge=.02)
    s.box(chip, (2*half, 2*half, .3), 'ink', edge=.05)
    cell = .14
    for i, j in filled(('1010101010', '1011001101', '1100101100', '1101110011', '1010011010', '1110100101', '1001101100', '1101011011',
                        '1011100100', '1111111111')):
        s.box(chip + (j - 4.5)*cell*X + (4.5 - i)*cell*Y + .155*Z, (cell*.98, cell*.98, .03), 'bone', edge=.008)
    rise = unit(.89*X + .46*Z)
    arm = flow([(-.12, half), (.5, half + .1), (1.3, half + .02), (2.3, .56), (3.2, .2), (3.8, .03), (4.5, .02)], 70)
    thick = np.interp(arm[:, 0], (-.12, .6, 1.6, 3.4, 4.5), (.05, .1, .2, .16, .15))
    for e in (-1, 1):
        slab(s, chip, arm*(1, e), (arm + np.stack([0*thick, thick], 1))*(1, e), .3, 'silver', np.cross(rise, Y), .025)
    s.disc(chip + 4.1*rise, .1, .36, 'gold', np.cross(rise, Y))


@edition(1014, "iso:16388", "THREE OF NINE",
         "A slice lifted out of a round cake shows nine layers, dark and pale in turn, and exactly three of them are thick, "
         "just as this code builds every sign from nine stripes of which three are wide.",
         -6, 21, "coral")
def three_of_nine(s):
    r, wedge = 1.6, 42
    layers = [.3 if i in (0, 3, 6) else .115 for i in range(9)]
    top = sum(layers)

    def cake(p, a, b):
        z = 0
        for i, high in enumerate(layers):
            slab(s, p + (z + high/2)*Z, arc(.03, a, b, 80), arc(r - .02*(i % 2), a, b, 80), high, 'cream' if i % 2 else 'bronze', Z, .02)
            z += high

    def cherry(p, turn):
        q = p + 1.18*ray(turn, Y) + top*Z
        for k, wide in enumerate((.16, .1)):
            s.ring(q + (.05 + .09*k)*Z, wide, .085, 'cream')
        s.ball(q + .24*Z, .15, 'red')
        s.tube(flow([q + .36*Z, q + .52*Z + .03*X, q + .64*Z + .12*X], 20), .014, 'olive')
    gap = -58
    cake(0*Z, gap + wedge, gap + 360)
    for turn in np.arange(1, 9)*(360 - wedge)/8 + gap + wedge - 20:
        cherry(0*Z, turn)
    stand = [(0, 0), (.8, 0), (.84, .05), (.3, .14), (.22, .3), (.3, .48), (1.86, .52), (1.92, .56), (1.9, .61), (0, .61)]
    turned(s, -.62*Z, stand, 'ice')
    tip, first = 1.32*X - 1.5*Y + .36*Z, -30
    out = ray(first + wedge/2, Y)
    cake(tip, first, first + wedge)
    cherry(tip, first + wedge/2)
    slab(s, tip - .05*Z, arc(.12, first - 4, first + wedge + 4, 30), arc(1.72, first - 4, first + wedge + 4, 30), .05, 'silver', Z, .01)
    root = tip + 1.66*out - .05*Z
    s.tube(flow([root, root + .2*out, root + .34*out + .2*Z, root + .6*out + .3*Z]), .065, 'silver')
    handle = flow([(.07, 0), (.12, .06), (.13, .35), (.16, .7), (.12, .88), (0, .92)], 40)
    turned(s, root + .5*out + .26*Z, handle, 'lapis', unit(out + .25*Z))
    enlarge(s, 1.8)


@edition(1015, "iso:18004", "CORNER STONES",
         "Dark and pale stones on a wooden board form a square code: framed blocks fill three of its corners while the fourth "
         "stays open, so a reader always knows which way up it lies, and one last glowing stone drops into place.",
         45, 48, "gold")
def corner_stones(s):
    count, pitch = 21, .165
    half = (count - 1)/2*pitch
    # One spare row and column all round lets the pale border of each corner block run off the board.
    # The seed was picked because it leaves few clumps of one colour, just as the mask of a real code does.
    dark = np.random.default_rng(1662).random((count + 2, count + 2)) < .5
    dark[7] = dark[:, 7] = np.arange(count + 2) % 2
    square = np.maximum(*abs(np.mgrid[-4:5, -4:5]))
    for i, j in ((0, 0), (0, count - 7), (count - 7, 0)):
        dark[i:i + 9, j:j + 9] = np.isin(square, (0, 1, 3))
    dark = dark[1:-1, 1:-1]
    s.box(-.2*Z, (2*half + .5, 2*half + .5, .4), 'brass', edge=.05)
    for k in range(count):
        at = k*pitch - half
        s.box(at*X + .002*Z, (.012, 2*half, .012), 'ink', edge=.003)
        s.box(at*Y + .002*Z, (2*half, .012, .012), 'ink', edge=.003)
    gap = 17, 17
    for i, j in np.ndindex(count, count):
        p = (j*pitch - half)*X + (half - i*pitch)*Y
        if (i, j) == gap:
            pebble(s, p + .5*Z, .11, .06, 'mint')
            s.ring(p + .03*Z, .07, .012, 'mint')
        else:
            pebble(s, p + .045*Z, .08, .045, *(('ink', 0, 0) if dark[i, j] else ('bone', 0, 1.)), 16)
    for p, mat in ((.15*X - 2.6*Y, 'ink'), (2.6*X - .15*Y, 'bone')):
        belly = flow([(.3, .01), (.48, .12), (.56, .3), (.54, .44), (.47, .54)], 30)
        turned(s, p - .4*Z, [(0, 0), (.28, 0), *belly, (.42, .54), (.4, .46), (0, .46)], 'bronze')
        for k, q in enumerate(((0, 0), (.2, .1), (-.2, .08), (.04, -.21), (-.12, -.13), (.17, -.12), (-.04, .22))):
            pebble(s, p + q[0]*X + q[1]*Y + (.12 + .03*(k == 0))*Z, .1, .06, mat, 0, 1.*(mat == 'bone'), 16)
    enlarge(s, 2.2)

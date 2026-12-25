"""Card scenes #938 to #960. Pendulums, balances and hanging mobiles, with a few that stand on the floor."""
from math import asin, cos, degrees, pi, radians, sin

import numpy as np

from art_studio import rotation
from covers import O, TAU, X, Y, Z, basis, edition, orbit, unit


def swing(angle, length=1.):
    """Vector from a pivot down a pendulum arm that is turned `angle` degrees towards +X."""
    a = radians(angle)
    return length*(sin(a)*X - cos(a)*Z)


def bend(a, control, b, count=60):
    """Points of a quadratic curve from a to b."""
    t = np.linspace(0, 1, count)[:, None]
    return (1-t)**2*np.asarray(a) + 2*t*(1-t)*np.asarray(control) + t*t*np.asarray(b)


def smooth(points, steps=14):
    """Points of a soft curve that passes through every given point."""
    p = np.asarray(points, float)
    p = np.concatenate((2*p[:1] - p[1:2], p, 2*p[-1:] - p[-2:-1]))
    t = np.linspace(0, 1, steps, endpoint=False)[:, None]
    spans = [b + .5*t*(c - a + t*(2*a - 5*b + 4*c - d + t*(3*(b - c) + d - a))) for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    return np.concatenate([*spans, p[-2:-1]])


def turned(s, p, profile, mat, axis=Z, side=1):
    """Turned shell from (radius, height) pairs. side=-1 lights the inner face."""
    u, v, w = basis(axis)
    a = np.linspace(0, TAU, 65)[None, :, None]
    radial = u*np.cos(a) + v*np.sin(a)
    for (r0, h0), (r1, h1) in zip(profile, profile[1:]):
        n = side*unit(np.array([h1 - h0, r0 - r1], float))
        rho, h = np.array([r0, r1])[:, None, None], np.array([h0, h1])[:, None, None]
        s.surface(p + rho*radial + h*w, np.broadcast_to(n[0]*radial + n[1]*w, (2, 65, 3)), mat)


def cap(s, p, r, mat, pole=Z, spread=90, side=1):
    """Part of a sphere around a pole. side=-1 lights the inner face."""
    u, v, w = basis(pole)
    a, b = np.meshgrid(np.linspace(0, TAU, 65), np.linspace(0, radians(spread), 20))
    a, b = a[..., None], b[..., None]
    n = (u*np.cos(a) + v*np.sin(a))*np.sin(b) + w*np.cos(b)
    s.surface(p + r*n, side*n, mat)


def bowl(s, rim, r, depth, mat, lip='gold'):
    """Shallow round bowl; `rim` is the centre of its open edge."""
    ball = (r*r + depth*depth)/(2*depth)
    centre, spread = rim + (ball - depth)*Z, degrees(asin(min(1., r/ball)))
    cap(s, centre, ball, mat, -Z, spread)
    cap(s, centre, ball - .025, mat, -Z, spread, -1)
    s.ring(rim, r, .032, lip)


def plate(s, p, outline, depth, mat):
    """Flat plate facing the viewer with a fully rounded edge; `outline` lists (x, z) corners."""
    rim = p + np.array([[x, 0, z] for x, z in [*outline, outline[0]]], float)
    for side in (-1, 1):
        face = rim + side*depth/2*Y
        s.surface(np.stack((np.broadcast_to(face[:-1].mean(axis=0), face.shape), face)),
                  np.broadcast_to(side*Y, (2, *face.shape)), mat)
    if len(outline) > 12:
        s.tube(np.concatenate((rim, rim[1:4])), depth/2, mat, 18, Y)
        return
    for a, b in zip(rim, rim[1:]):
        s.bar(a, b, depth/2, mat)
        s.ball(a, depth/2, mat)


def sheet(s, p, size, rows, wave, mats):
    """Thin square sheet of coloured cells lying on the floor and lifted by wave(x, y)."""
    n, step, e = len(rows), size/len(rows), 1e-3
    for j, row in enumerate(rows):
        for i, cell in enumerate(row):
            x, y = np.meshgrid(np.linspace(i + .04, i + .96, 9)*step - size/2, size/2 - np.linspace(j + .04, j + .96, 9)*step)
            z = wave(x, y)
            up = unit(np.stack(((z - wave(x + e, y))/e, (z - wave(x, y + e))/e, np.ones_like(x)), axis=-1))
            for side in (1, -1):
                s.surface(p + np.stack((x, y, z), axis=-1) + side*.03*up, side*up, mats[int(cell)])


def links(s, path, count, wire, width, metals):
    """Chain of `count` stadium links laid evenly along a path; neighbours turn a quarter."""
    path = np.asarray(path, float)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    joints = np.stack([np.interp(np.linspace(0, far[-1], count + 1), far, axis) for axis in path.T], axis=1)
    t = np.linspace(0, pi, 17)
    t, shift = np.r_[t, t + pi, 0][:, None], np.r_[np.ones(17), -np.ones(17), 1][:, None]
    for i, (a, b) in enumerate(zip(joints, joints[1:])):
        along, middle = unit(b - a), (a + b)/2
        half = np.linalg.norm(b - a)/2 + wire
        across = np.cross(along, Y) if i % 2 else Y
        loop = middle + across*width*np.cos(t) + along*(shift*(half - width) + (width + wire)*np.sin(t))
        s.tube(loop, wire, metals[i*len(metals)//count], 10, np.cross(along, across))


def frustum(s, p, base, top, height, mat):
    """Four sided block that narrows upwards; base and top are half sizes along X and Y."""
    low, high = ([p + a*w*X + b*d*Y + h*Z for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                 for (w, d), h in ((base, 0), (top, height)))
    for i in range(4):
        j = (i + 1) % 4
        n = unit(np.cross(low[j] - low[i], high[i] - low[i]))
        s.surface(np.array([[low[i], low[j]], [high[i], high[j]]]), np.broadcast_to(n, (2, 2, 3)), mat)
    s.surface(np.array([[high[0], high[1]], [high[3], high[2]]]), np.broadcast_to(Z, (2, 2, 3)), mat)


@edition(938, "url:https://learn.microsoft.com/en-us/windows/win32/winsock/graceful-shutdown-linger-options-and-socket-closure-2",
         "LAST BEADS OUT",
         "A round coral flap, held open by a brass counterweight, waits at the mouth of a blue pipe while one last "
         "glowing bead rolls out to join the cream beads in a silver bowl.",
         36, 19, "ice")
def last_beads_out(s):
    axis, hinge = .3*Z, .72*X + 1.2*Z
    s.disc(-.72*X + axis, .8, 2.75, 'lapis', X, hole=.66)
    s.ring(.62*X + axis, .73, .09, 'silver', X)
    s.disc(-2.1*X + axis, 1.02, .16, 'silver', X)
    for x in (-1.6, -.1):
        s.box(x*X - .82*Z, (.34, 1.25, .8), 'ink')
    s.box(-1.27*Z + .1*X, (4.6, 1.75, .14), 'ink')
    s.disc(hinge + swing(60, .8), .76, .1, 'coral', cos(radians(60))*X + sin(radians(60))*Z)
    s.disc(hinge, .09, .7, 'silver', Y)
    s.bar(hinge, hinge - swing(60, .98), .05, 'brass')
    s.ball(hinge - swing(60, .98), .27, 'brass')
    for x, z, mat in ((.44, -.18, 'mint'), (.93, -.24, 'cream'), (1.2, -.62, 'cream')):
        s.ball(x*X + z*Z, .17, mat)
    bowl(s, 1.45*X - .78*Z, .72, .4, 'silver')
    for x, y, z in ((1.25, -.2, -.92), (1.62, -.12, -.93), (1.45, .22, -.9), (1.47, -.1, -.7)):
        s.ball(x*X + y*Y + z*Z, .17, 'cream')


@edition(939, "url:https://reproducible-builds.org/docs/archives",
         "CLAMPED CLOCKS",
         "Four hanging clocks of different sizes show the same time because one coral bar clamps all their "
         "pendulums at the same angle, the way an archive gets one fixed timestamp for every file.",
         17, 14, "jade")
def clamped_clocks(s):
    s.box(1.62*Z, (4.4, .34, .2), 'ink')
    s.bar(-.12*X + .42*Y + 1.6*Z, -.12*X + .42*Y - 1.4*Z, .09, 'ink')
    s.disc(-.12*X + .42*Y - 1.42*Z, .72, .12, 'ink')
    lean, bar = 21, -.32
    for x, r, length in ((-1.72, .54, 2.0), (-.64, .4, 1.72), (.42, .5, 2.2), (1.44, .36, 1.8)):
        p = x*X + (1.4 - r)*Z
        s.bar(p + r*Z, x*X + 1.55*Z, .05, 'brass')
        s.disc(p, r, .2, 'jade', Y)
        s.disc(p - .1*Y, r*.84, .04, 'cream', Y)
        for d in orbit(12, r*.7, Y):
            s.ball(p + d - .12*Y, .022, 'ink')
        for turn, reach, thick in ((-55, .42, .034), (62, .62, .026)):
            s.bar(p - .15*Y, p - .15*Y - swing(-turn, r*reach), thick, 'ink')
        s.ball(p - .15*Y, .05, 'coral')
        end = p + .06*Y + swing(lean, length)
        s.bar(p + .06*Y, end, .036, 'brass')
        s.disc(end, r*.5, .12, 'gold', Y)
        cross = p + .06*Y + swing(lean, (p[2] - bar)/cos(radians(lean)))
        s.box(cross - .06*Y, (.2, .3, .24), 'silver', (0, -lean, 0))
    s.bar(-1.85*X + bar*Z - .1*Y, 2.25*X + bar*Z - .1*Y, .075, 'coral')
    s.ball(2.32*X + bar*Z - .1*Y, .17, 'coral')


@edition(940, "url:https://www.w3.org/TR/prov-dm",
         "PROVENANCE MOBILE",
         "A gold oval, a blue block and an orange five-sided plate hang from curved brass arms, joined by a slack "
         "silver chain: the thing, the activity and the person behind a record.",
         16, 12, "violet")
def provenance_mobile(s):
    top = -.3*X + 1.12*Z
    s.ring(top + .62*Z, .12, .035, 'silver', Y)
    s.bar(top + .5*Z, top, .02, 'silver')
    s.tube(bend(-1.75*X + .55*Z, -.3*X + 1.72*Z, 1.3*X + .75*Z), .055, 'brass', normal=Y)
    s.ball(top + .02*Z, .1, 'gold')
    s.bar(-1.75*X + .55*Z, -1.75*X + .2*Z, .02, 'silver')
    plate(s, -1.75*X - .38*Z, [(.72*sin(TAU*i/64), .47*cos(TAU*i/64)) for i in range(64)], .24, 'gold')
    s.bar(1.3*X + .75*Z, 1.3*X + .32*Z, .02, 'silver')
    arm = unit(X - .45*Y)
    a, b = 1.3*X - .85*arm - .12*Z, 1.3*X + .95*arm - .02*Z
    s.tube(bend(a, 1.3*X + .72*Z, b), .045, 'brass', normal=np.cross(arm, Z))
    s.bar(a, a - .3*Z, .02, 'silver')
    s.box(a - .72*Z, (.92, .26, .84), 'lapis')
    s.bar(b, b - .22*Z, .02, 'silver')
    plate(s, b - .8*Z, [(.5*sin(TAU*i/5), .5*cos(TAU*i/5)) for i in range(5)], .24, 'coral')
    links(s, bend(-1.08*X - .5*Z, -.45*X - 1.75*Z, a - .5*X - .82*Z, 200), 13, .024, .062, ('silver',))
    links(s, bend(a + .5*X - .82*Z, 1.35*X - .1*Y - 1.45*Z, b - .5*X - .86*Z, 200), 9, .024, .062, ('silver',))


@edition(941, "github:actions/attest",
         "SEAL ON IMPACT",
         "A brass mallet on a long pendulum arm has just swung back from a strapped jade crate, leaving a glowing "
         "round seal on its side as signed proof of where it was made.",
         -38, 19, "rust")
def seal_on_impact(s):
    pivot, lean = -.25*X + 1.75*Z, -50
    s.box(-1.15*Z + .15*X + .1*Y, (3.9, 1.9, .16), 'ink')
    for x in (-.75, .25):
        s.bar(x*X + .8*Y - 1.1*Z, pivot + .5*Y, .075, 'silver')
    s.bar(pivot + .62*Y, pivot - .16*Y, .1, 'brass')
    head = pivot + swing(lean, 2.1)
    along = cos(radians(lean))*X + sin(radians(lean))*Z
    s.bar(pivot, head, .055, 'silver')
    s.disc(head, .36, .8, 'brass', along)
    for side, mat in ((-1, 'gold'), (1, 'coral')):
        s.disc(head + side*.46*along, .42, .16, mat, along)
    crate = .95*X - .32*Z
    s.box(crate, (1.5, 1.45, 1.5), 'jade', edge=.09)
    for y in (-.5, .5):
        s.box(crate + y*Y, (1.56, .14, 1.56), 'brass')
    seal = crate - .765*X
    s.ring(seal, .37, .045, 'ember', X)
    s.disc(seal, .25, .05, 'ember', X, segments=5)


@edition(942, "url:https://ref.gs1.org/guidelines/barcode-verification/1D",
         "TEN WIRE TEST",
         "Ten fine wires in a hinged silver frame, like an egg slicer, are coming down across a pale label of "
         "thick and thin bars, so that every bar is checked at ten different heights.",
         -27, 27, "lapis")
def ten_wire_test(s):
    s.box(-.5*Z, (3.9, 2.4, .3), 'jade', edge=.1)
    s.box(-.2*Z, (3.1, 2., .34), 'bone', edge=.06)
    x = -1.36
    for width, gap in ((.1, .13), (.22, .12), (.1, .2), (.34, .12), (.12, .13), (.1, .2), (.24, .13), (.12, .12), (.1, .2), (.2, 0)):
        s.box((x + width/2)*X - .01*Z, (width, 1.66, .08), 'ink', edge=.02)
        x += width + gap
    hinge, along = -1.72*X + .06*Z, cos(radians(33))*X + sin(radians(33))*Z
    far = hinge + 3.3*along
    s.bar(hinge - 1.05*Y, hinge + 1.05*Y, .08, 'silver')
    s.bar(far - 1.05*Y, far + 1.05*Y, .08, 'silver')
    for y in (-1.05, 1.05):
        s.bar(hinge + y*Y, far + y*Y, .065, 'silver')
        s.disc(hinge + y*Y, .16, .18, 'brass', Y)
        s.box(hinge + y*Y - .2*Z, (.26, .16, .3), 'jade')
    for i in range(10):
        y = (i - 4.5)*.185
        s.bar(hinge + y*Y, far + y*Y, .024 if i == 3 else .014, 'rose' if i == 3 else 'gold')
    s.box(far + .26*along, (.5, .7, .12), 'brass', (0, -33, 0))


@edition(943, "url:https://www.keyence.com/resources/barcode-2d-code-verification-guide_689418002.jsp",
         "LIFTED LIGHT DOME",
         "A brass dome hangs from a curved arm like a lifted dish cover, and the ring of small lamps inside it "
         "lights a toothed steel part with a square of dots punched straight into the metal.",
         -24, 24, "ice")
def lifted_light_dome(s):
    s.box(-1.3*Z + .3*X, (4.3, 2.4, .14), 'ink')
    part = -.4*X - .3*Y - .98*Z
    s.disc(part, 1., .4, 'silver')
    for i, d in enumerate(orbit(18, 1.06)):
        s.box(part + d, (.26, .17, .36), 'silver', (0, 0, i*20), .03)
    for row, line in enumerate(('1010101', '1101100', '1011011', '1110010', '1001101', '1100110', '1111111')):
        for column, cell in enumerate(line):
            if cell == '1':
                s.disc(part + (column - 3)*.17*X + (3 - row)*.17*Y + .2*Z, .068, .02, 'ink')
    r, pole, centre = 1.22, unit(.42*X + .5*Y + .8*Z), -.15*X + .2*Y + .62*Z
    cap(s, centre, r, 'brass', pole)
    cap(s, centre, r - .04, 'bone', pole, side=-1)
    s.ring(centre, r - .01, .05, 'gold', pole)
    for d in orbit(12, 1.04, pole):
        s.ball(centre + d + .12*pole, .075, 'star')
    top = centre + r*pole
    s.disc(top + .06*pole, .2, .16, 'gold', pole)
    s.tube(smooth([top + .1*pole, top + .42*pole + .1*X, 1.45*X + .95*Y + 1.75*Z, 1.95*X + .85*Y + 1.2*Z, 2.*X + .8*Y - .2*Z, 2.*X + .8*Y - 1.25*Z]),
           .075, 'silver', normal=Y)
    s.disc(2.*X + .8*Y - 1.2*Z, .26, .16, 'brass')


@edition(944, "url:https://www.scandit.com/products/sparkscan",
         "SPARK CRADLE",
         "In a swinging-ball cradle a silver ball has just tapped a row of hanging parcels marked with dark bars, "
         "and an ember ball flies out at the far end with gold streaks behind it, like an instant scan.",
         24, 17, "brass")
def spark_cradle(s):
    s.box(-1.25*Z - .08*X, (4., 1.75, .14), 'ink')
    for y in (-.62, .62):
        s.bar(-1.85*X + y*Y + 1.35*Z, 1.68*X + y*Y + 1.35*Z, .055, 'silver')
        for x in (-1.85, 1.68):
            s.bar(x*X + y*Y + 1.35*Z, x*X + y*Y - 1.2*Z, .055, 'silver')
            s.ball(x*X + y*Y + 1.35*Z, .085, 'brass')
    for i in range(5):
        pivot, lean = (i*.66 - 1.3)*X + 1.35*Z, 54 if i == 4 else 0
        p = pivot + swing(lean, 1.62)
        for y in (-.62, .62):
            s.bar(pivot + y*Y, p, .014, 'cream')
        if i == 0:
            s.ball(p, .32, 'silver')
        elif i == 4:
            s.ball(p, .3, 'ember')
            for r, a, b in ((1.44, 20, 35), (1.62, 11, 36), (1.8, 23, 37)):
                s.tube([pivot - .02*Y + swing(turn, r) for turn in np.linspace(a, b, 20)], .024, 'gold', normal=Y)
        else:
            s.box(p, (.62, .62, .64), 'cream')
            for x, width in ((-.2, .05), (-.09, .1), (.05, .04), (.18, .12)):
                s.box(p + x*X - .31*Y, (width, .03, .44), 'ink', edge=.01)


@edition(945, "url:https://www.iso.org/committee/45332/x/catalogue",
         "STANDARDS CAROUSEL",
         "Patterned plates hang from a turning brass wheel and swing outwards, one with raised bars, one with "
         "squares and two with dots, like the many standards gathered in one catalogue.",
         -8, 24, "jade")
def standards_carousel(s):
    s.disc(-.72*Z, .74, .16, 'ink')
    s.bar(-.7*Z, 1.42*Z, .1, 'silver')
    s.ring(1.2*Z, 1.1, .07, 'brass')
    s.ball(1.45*Z, .2, 'brass')
    marks = {0: [(x, 0, w, .74) for x, w in ((-.28, .07), (-.13, .13), (.03, .05), (.15, .06), (.29, .11))],
             1: [(x*.2, z*.2, .11, .11) for x in (-1.5, -.5, .5, 1.5) for z in (-1.5, -.5, .5, 1.5) if x*z != .75],
             2: [(0, z, .66, .08) for z in (-.3, .3)] + [(x, 0, .08, .66) for x in (-.3, .3)] + [(0, 0, .24, .24)],
             3: [(0, z, .62, .08) for z in (-.32, -.16, 0, .16, .32)]}
    for i in range(7):
        angle = TAU*i/7 - pi/2 + .12
        d, turn = cos(angle)*X + sin(angle)*Y, (-26, 0, degrees(angle) + 90)
        local, top = rotation(*turn), 1.1*d + 1.2*Z
        s.bar(1.2*Z, top, .035, 'brass')
        for x in (-.34, .34):
            s.bar(top, top + local @ np.array([x, 0, -.34]), .018, 'silver')
        p = top + local @ np.array([0, 0, -.86])
        s.box(p, (.98, .08, 1.08), ('cream', 'lapis', 'cream', 'jade')[i % 4], turn)
        for x, z, w, h in marks[i % 4]:
            s.box(p + local @ np.array([x, -.05, z]), (w, .05, h), ('ink', 'gold', 'coral', 'bone')[i % 4], turn, .015)


@edition(946, "doi:10.5281/zenodo.24270285",
         "CLOUD KEPT WAITING",
         "Three brass bowls hang at rising heights under a pale cloud, and a mint bead has already settled in the "
         "lowest and nearest one, so the lookup never has to climb to the cloud.",
         -12, 21, "ice")
def cloud_kept_waiting(s):
    for x, y, z, r in ((-1.55, 0, 1.12, .42), (-.85, .1, 1.36, .62), (.1, .1, 1.52, .78), (1.02, .05, 1.36, .62),
                       (1.66, 0, 1.12, .44), (-.3, -.25, 1.1, .5), (.6, -.25, 1.08, .52)):
        s.ball(x*X + y*Y + z*Z, r, 'bone')
    for x, z, r in ((-1.5, -1.15, .62), (.15, -.5, .52), (1.6, .08, .42)):
        rim, knot = x*X + z*Z, x*X + (z + .55)*Z
        bowl(s, rim, r, .3, 'brass')
        for d in orbit(3, r, Z, pi/2):
            s.bar(rim + d, knot, .014, 'silver')
        s.bar(knot, x*X + .95*Z, .018, 'silver')
        s.ball(knot, .05, 'gold')
    s.ball(-1.5*X - 1.17*Z, .24, 'mint')


@edition(947, "url:https://computeroptics.ru/KO/PDF/KO49-6/490635.pdf",
         "LINES THAT AGREE",
         "A square of pale cells hangs on its corner between two glowing knots; the thin cords from each solid "
         "edge all meet at one knot, the way many small votes agree on one line.",
         14, 14, "violet")
def lines_that_agree(s):
    tilt, centre = 41, -.5*Z
    local = rotation(0, tilt, 0)
    s.box(centre, (2.1, .16, 2.1), 'ink', (0, tilt, 0))
    cells = ('11111111', '10110100', '11001011', '10101100', '11011010', '10010111', '11100100', '10101010')
    for row, line in enumerate(cells):
        for column, cell in enumerate(line):
            if cell == '1':
                p = centre + local @ np.array([(column - 3.5)*.235, -.1, (3.5 - row)*.235])
                s.box(p, (.21, .1, .21), 'cream', (0, tilt, 0), .02)
    for knot, studs in ((-2.15*X + 1.5*Z, [(-1.1, (i - 3)*.29) for i in range(7)]),
                        (2.05*X + 1.62*Z, [((i - 3)*.29, 1.1) for i in range(7)])):
        for x, z in studs:
            stud = centre + local @ np.array([x, 0, z])
            s.ball(stud, .07, 'gold')
            s.bar(stud, knot, .02, 'silver')
        s.ball(knot, .16, 'star')


@edition(948, "doi:10.4218/etrij.2023-0540",
         "CODE STETHOSCOPE",
         "A round brass head wears a stethoscope whose U shaped yoke splits one blue tube towards two ears, while "
         "the silver chest piece listens to a rippled tile of light and dark cells.",
         14, 24, "olive")
def code_stethoscope(s):
    s.box(-1.45*Z, (4.8, 2.5, .14), 'ink')
    sheet(s, -1.25*X - 1.16*Z, 2.1, ('1111111', '1000101', '1011001', '1010111', '1101001', '1011101', '1010011'),
          lambda x, y: .13*np.sin(3.4*x + 1.3*y) + .05*np.sin(4*y), ('ink', 'cream'))
    head = 1.25*X + .25*Y + .66*Z
    s.bar(head, 1.25*X + .25*Y - 1.4*Z, .13, 'silver')
    s.disc(1.25*X + .25*Y - 1.34*Z, .5, .12, 'silver')
    s.ball(head, .7, 'brass')
    half = [(.78, 0, .04), (.97, -.06, -.16), (1., -.2, -.52), (.78, -.38, -.94), (.36, -.5, -1.2), (0, -.52, -1.26)]
    s.tube(smooth([head + (-x, y, z) for x, y, z in half] + [head + (x, y, z) for x, y, z in half[-2::-1]]), .055, 'silver', normal=Y)
    s.ball(head - .78*X, .15, 'coral')
    s.ball(head + .78*X, .15, 'jade')
    fork, chest = head - .52*Y - 1.26*Z, -1.2*X - .1*Y - .86*Z
    s.disc(fork, .12, .2, 'gold', X)
    side = unit(X - .5*Y)
    s.tube(smooth([fork, fork - .2*X - .16*Y - .36*Z, .55*X - .72*Y - 1.24*Z, .08*X - .86*Y - 1.22*Z, -.32*X - .74*Y - .98*Z,
                   chest + .62*side + .12*Z, chest + .2*side + .06*Z]), .075, 'lapis', normal=Y)
    s.disc(chest - .06*Z, .46, .16, 'silver')
    s.disc(chest + .06*Z, .27, .18, 'silver')
    s.ring(chest - .12*Z, .46, .05, 'gold')


@edition(949, "github:zxing/zxing",
         "ZEBRA CROSSING",
         "A small jade pawn crosses a dark road on pale stripes of uneven width, between two striped poles with "
         "glowing amber globes, as if reading a barcode by walking over it.",
         -26, 27, "brass")
def zebra_crossing(s):
    s.box(-.98*Z, (4.9, 2.5, .16), 'carbon')
    for x in (-2.3, 2.3):
        s.box(x*X - .84*Z, (.5, 2.5, .3), 'silver')
    x = -1.86
    for width, gap in ((.3, .2), (.15, .2), (.4, .24), (.2, .16), (.15, .24), (.46, .2), (.2, .2), (.32, 0)):
        s.box((x + width/2)*X - .89*Z, (width, 2.05, .08), 'bone', edge=.03)
        x += width + gap
    for x, y in ((-2.3, -.85), (2.3, .85)):
        for i in range(7):
            s.disc(x*X + y*Y + (.26*i - .56)*Z, .1, .25, 'ink' if i % 2 else 'bone')
        s.ball(x*X + y*Y + 1.38*Z, .34, 'ember')
        s.ring(x*X + y*Y + 1.1*Z, .14, .04, 'brass')
    foot = .15*X - .1*Y - .84*Z
    turned(s, foot, ((.3, 0), (.3, .1), (.22, .16), (.13, .34), (.1, .6), (.19, .66), (.19, .71), (.08, .76)), 'jade')
    s.ball(foot + .9*Z, .2, 'jade')


@edition(950, "github:libscanner/datamatrix-benchmark",
         "FOUR SPRING SCALES",
         "Four silver springs hang from one beam, each stretched to a different length by the stack of square "
         "tiles it managed to catch, so that four readers can be compared at a glance.",
         -20, 15, "coral")
def four_spring_scales(s):
    s.box(1.5*Z + .1*X, (4.6, .4, .24), 'ink')
    s.box(-2.12*X - .1*Z, (.3, .4, 3.1), 'ink')
    s.box(-1.7*X - 1.62*Z, (1.5, 1.4, .14), 'ink')
    for i in range(13):
        s.bar(-1.97*X - .2*Y + (1.1 - .2*i)*Z, (-1.72 if i % 4 == 0 else -1.84)*X - .2*Y + (1.1 - .2*i)*Z, .02, 'gold')
    for x, count, length in ((-1.15, 3, .62), (-.15, 6, 1.12), (.85, 4, .8), (1.85, 8, 1.42)):
        t = np.linspace(0, 1, 260)[:, None]
        turns = TAU*8*t
        coil = x*X + 1.3*Z - length*t*Z + .19*(np.cos(turns)*X + np.sin(turns)*Y)
        s.tube(coil, .034, 'silver', normal=Z)
        s.bar(x*X + 1.4*Z, x*X + 1.3*Z, .05, 'brass')
        foot = 1.3 - length - .2 - count*.125
        s.bar(x*X + (1.3 - length)*Z, x*X + foot*Z, .035, 'brass')
        for k in range(count):
            s.box(x*X + (foot + .07 + .125*k)*Z, (.66, .66, .1), 'jade' if k % 2 else 'cream', edge=.03)
        s.bar(x*X + foot*Z, x*X + (foot - .16)*Z, .06, 'brass')
        s.ball(x*X + (foot - .2)*Z, .13, 'brass')


@edition(951, "url:https://untp.unece.org/docs/design-patterns/ChainOfCustody",
         "CHAIN AND BUCKETS",
         "One chain made of three metals, one for each keeper, runs over two pulleys and carries a bucket at each "
         "end; both buckets hold the same mix of jade and cream beads and hang level.",
         -20, 20, "olive")
def chain_and_buckets(s):
    r, high, drop = .46, 1.15, 1.1
    s.box(-1.72*Z, (2.3, 1.3, .14), 'ink')
    for side in (-1, 1):
        hub = side*X + high*Z
        for y in (-.2, .2):
            s.bar(hub + y*Y, side*.42*X + 1.6*y*Y - 1.7*Z, .055, 'silver')
        s.disc(hub, .13, .56, 'silver', Y)
        s.disc(hub, r - .04, .2, 'brass', Y)
        for y in (-.12, .12):
            s.ring(hub + y*Y, r, .045, 'brass', Y)
    out = 1 + r
    path = [-out*X + z*Z for z in np.linspace(high - drop, high, 60)]
    path += [-X + high*Z + r*(-cos(a)*X + sin(a)*Z) for a in np.linspace(0, pi/2, 40)[1:]]
    path += [x*X + (high + r)*Z for x in np.linspace(-1, 1, 90)[1:]]
    path += [X + high*Z + r*(sin(a)*X + cos(a)*Z) for a in np.linspace(0, pi/2, 40)[1:]]
    path += [out*X + z*Z for z in np.linspace(high, high - drop, 60)[1:]]
    links(s, path, 30, .034, .085, ('silver', 'bronze', 'gold'))
    for side in (-1, 1):
        rim = side*out*X + (high - drop - .42)*Z
        turned(s, rim, ((.36, -.72), (.52, 0)), 'olive')
        turned(s, rim, ((0, -.68), (.34, -.68), (.5, 0)), 'olive', side=-1)
        s.disc(rim - .72*Z, .37, .05, 'olive')
        s.ring(rim, .52, .04, 'gold')
        s.ring(rim, .5, .024, 'silver', Y, (0, 180))
        for d, mat in zip(orbit(6, .28, Z, .3), ('jade', 'cream')*3):
            s.ball(rim + d - .06*Z, .16, mat)
        s.ball(rim + .1*Z, .16, 'jade')


DOLL = smooth([(0, 0), (.26, 0), (.335, .06), (.37, .2), (.36, .34), (.316, .48), (.275, .58), (.262, .66),
               (.266, .75), (.24, .87), (.15, .965), (0, 1)], 9)


def doll_skin(p, height, turn, h, lift=0.):
    """Point on a doll's surface at an angle from the viewer (degrees) and a fraction of its height."""
    r = np.interp(h, DOLL[:, 1], DOLL[:, 0])*height + lift
    return p + (r*np.sin(np.radians(turn)))[..., None]*X - (r*np.cos(np.radians(turn)))[..., None]*Y + (h*height)[..., None]*Z


def doll(s, p, height, mat, low=0., high=1., face=0.):
    """Nesting doll shell between two fractions of its height, with a blank oval face if the head is included."""
    part = [(r*height, h*height) for r, h in DOLL if low <= h <= high]
    turned(s, p, part, mat)
    turned(s, p, [(r*.94, h) for r, h in part], mat, side=-1)
    if high == 1.:
        rho, psi = np.meshgrid(np.linspace(0, 1, 12), np.linspace(0, TAU, 41))
        skin = doll_skin(p, height, face + 41*rho*np.cos(psi), .755 + .115*rho*np.sin(psi), .012)
        s.surface(skin, unit(skin - p - .74*height*Z), 'cream')


@edition(952, "url:https://nodejs.org/en/blog/vulnerability/december-2026-json-parse-vulnerability",
         "MENDED NESTING DOLLS",
         "The largest of three nesting dolls stands open with its upper half hung above it, and the next one, made "
         "to hold a smaller doll in turn, has a dark crack closed by gold staples.",
         -10, 16, "red")
def mended_nesting_dolls(s):
    s.box(-1.42*Z + .05*X, (4.6, 1.9, .14), 'ink')
    big, middle, small = -1.4*X + .1*Y - 1.35*Z, .32*X - .15*Y - 1.35*Z, 1.6*X - .25*Y - 1.35*Z
    lifted, waist = big + .34*Z, .46*2.35*Z
    doll(s, big, 2.35, 'lapis', high=.46)
    doll(s, lifted, 2.35, 'lapis', low=.46, face=-10)
    for at in (big, lifted):
        s.ring(at + waist, .322*2.35, .045, 'gold')
    s.bar(lifted + 2.35*Z, lifted + 2.68*Z, .025, 'silver')
    s.ring(lifted + 2.78*Z, .11, .035, 'brass', Y)
    doll(s, middle, 1.95, 'coral', face=-10)
    doll(s, small, 1.12, 'jade', face=-10)
    turns, highs = np.array([-32., -14, -26, 0, -12, 14]), np.array([.58, .48, .4, .3, .21, .11])
    crack = doll_skin(middle, 1.95, turns, highs, .008)
    s.chain(crack, .03, 'ink')
    for i in (0, 2, 4):
        t, h = (turns[i] + turns[i + 1])/2, (highs[i] + highs[i + 1])/2
        for low, high in (((-13, -.028, 0.), (-13, -.028, .06)), ((-13, -.028, .06), (13, .028, .06)), ((13, .028, .06), (13, .028, 0.))):
            ends = [doll_skin(middle, 1.95, np.array(t + a), np.array(h + b), c) for a, b, c in (low, high)]
            s.bar(*ends, .035, 'gold')


def key(s, bow, along, bit, length, r, thick, mat):
    """Key from the centre of its ring; `along` is the shaft direction, `bit` where the teeth point."""
    s.ring(bow, r, thick, mat, np.cross(along, bit))
    s.bar(bow + (r + thick*.4)*along, bow + length*along, thick*.92, mat)
    s.disc(bow + (r + thick*2.2)*along, thick*1.7, thick*1.3, mat, along)
    for back, depth in ((.1, 1.), (.1 + 3.1*thick, .72)):
        p = bow + (length - back)*along + (.5*depth*r + thick*.5)*bit
        size = np.abs(along)*thick*2.1 + np.abs(bit)*depth*r + np.abs(np.cross(along, bit))*thick*1.5
        s.box(p, size, mat, edge=.02)


@edition(953, "url:https://www.postgresql.org/docs/17/sql-grant.html",
         "KEYS CARRY KEYS",
         "A large gold key hangs level like the arm of a mobile and carries a silver key and a jade key, and the "
         "jade one in turn carries two more: access passed on by whoever holds it.",
         15, 13, "lapis")
def keys_carry_keys(s):
    s.ring(1.95*Z - .4*X, .13, .04, 'silver', Y)
    s.bar(1.83*Z - .4*X, 1.1*Z - .4*X, .025, 'silver')
    key(s, -1.75*X + 1.02*Z, X, -Z, 3.7, .46, .1, 'gold')
    for x, high, low in ((-1.75, .52, .3), (1.05, .94, .32)):
        s.bar(x*X + high*Z, x*X + low*Z, .022, 'silver')
    key(s, -1.75*X + .06*Z, -Z, X, 1.5, .24, .06, 'silver')
    key(s, .25*X + .22*Z, X, -Z, 1.95, .29, .068, 'jade')
    for x, high, low, mat in ((.25, -.1, -.3, 'silver'), (1.45, .16, -.3, 'silver')):
        s.bar(x*X + high*Z, x*X + low*Z, .02, 'silver')
        key(s, x*X + (low - .2)*Z, -Z, X, 1.05, .19, .05, mat)


@edition(954, "url:https://www.postgresql.org/about/news/postgresql-jdbc-42712-security-release-3340",
         "CHAIN LEFT OFF",
         "On a closed blue door the small latch is shut, yet the heavy gold safety chain hangs loose from the "
         "frame beside its empty slot, so the door is less safe than it looks.",
         20, 14, "rust")
def chain_left_off(s):
    s.box(-.85*X, (2.9, .2, 3.1), 'lapis')
    s.box(1.05*X, (.84, .42, 3.5), 'cream')
    s.box(-.44*X + 1.76*Z, (3.82, .42, .42), 'cream')
    s.box(-.3*X - .35*Y - 1.66*Z, (4.1, 1.5, .16), 'cream')
    for z, high in ((.8, 1.02), (-.68, 1.3)):
        s.box(-1.35*X - .12*Y + z*Z, (1.35, .12, high), 'lapis', edge=.05)
        s.box(-1.35*X - .16*Y + z*Z, (1.05, .1, high - .3), 'lapis', edge=.05)
    s.box(.26*X - .14*Y - .62*Z, (.4, .08, 1.06), 'brass')
    s.bar(.26*X - .1*Y - .44*Z, .26*X - .5*Y - .44*Z, .07, 'brass')
    s.ball(.26*X - .55*Y - .44*Z, .21, 'gold')
    s.disc(.26*X - .2*Y - .88*Z, .07, .04, 'ink', Y)
    s.box(.62*X - .16*Y - .62*Z, (.34, .14, .18), 'silver')
    s.box(.02*X - .16*Y + .72*Z, (1.02, .1, .34), 'brass')
    s.box(-.02*X - .22*Y + .72*Z, (.7, .03, .09), 'ink', edge=.01)
    s.disc(.33*X - .22*Y + .72*Z, .1, .03, 'ink', Y)
    s.box(1.05*X - .26*Y + 1.02*Z, (.46, .12, .46), 'brass')
    links(s, [1.05*X - .42*Y + 1.02*Z, 1.05*X - .42*Y - Z], 8, .055, .13, ('gold',))
    s.ball(1.05*X - .42*Y - 1.15*Z, .14, 'gold')


@edition(955, "url:https://www.rfc-editor.org/info/rfc3986",
         "FIVE PART ADDRESS",
         "Under a silver tripod hangs a plumb line built from five unlike pieces in a fixed order, and its blue "
         "tip points at exactly one glowing stud on a floor of identical pale studs.",
         -18, 19, "ice")
def five_part_address(s):
    apex, floor = 1.95*Z, -1.42*Z
    for foot in orbit(3, 2.25, Z, .96):
        s.bar(apex + .06*foot, foot + floor, .055, 'silver')
        s.ball(foot + floor, .1, 'brass')
    s.disc(apex, .24, .16, 'brass')
    s.disc(floor - .06*Z, 1.35, .1, 'ink')
    for i in range(-3, 4):
        for j in range(-3, 4):
            if 0 < i*i + j*j < 12:
                s.ball(floor + .34*(i*X + j*Y), .06, 'bone')
    s.ball(floor + .02*Z, .13, 'rose')
    s.bar(apex, -.6*Z, .03, 'silver')
    s.ball(.86*Z, .22, 'gold')
    s.disc(.36*Z, .4, .5, 'jade')
    for z in (-.02, -.17, -.32):
        s.disc(z*Z, .29, .1, 'bone')
    s.disc(-.56*Z, .37, .2, 'coral', segments=6)
    turned(s, -.7*Z, ((0, 0), (.23, 0), (.23, -.08), (0, -.56)), 'lapis')


@edition(956, "url:https://www.rfc-editor.org/info/rfc9794",
         "SOLID MEETS LATTICE",
         "One large pendulum bob is made of two unlike halves, solid bronze and open violet lattice, joined by a "
         "gold seam; beside it hang three dotted tags, one for each half and one for the pair.",
         16, 13, "violet")
def solid_meets_lattice(s):
    r, pivot, down = 1.15, -.75*X + 1.72*Z, swing(11)
    side = np.cross(Y, down)
    side = side if side[0] > 0 else -side
    c = pivot + 1.95*down
    s.bar(-1.2*X + 1.72*Z, 1.98*X + 1.72*Z, .07, 'silver')
    s.disc(pivot, .15, .24, 'brass', X)
    s.bar(pivot, c - r*down, .06, 'brass')
    cap(s, c, r, 'bronze', -side)
    s.disc(c, r - .02, .05, 'bronze', side)
    s.ring(c, r, .075, 'gold', side)
    s.ball(c + .3*side, .24, 'mint')
    u, v, w = basis(side)

    def node(polar, turn):
        return c + r*(w*cos(radians(polar)) + sin(radians(polar))*(u*cos(turn) + v*sin(turn)))

    pole = node(0, 0)
    one = [node(32, TAU*i/6) for i in range(6)]
    two = [node(62, TAU*i/12) for i in range(12)]
    rim = [node(90, TAU*(i + .5)/12) for i in range(12)]
    s.ball(pole, .08, 'violet')
    for i in range(6):
        s.chain([pole, one[i], one[(i + 1) % 6]], .034, 'violet')
        for k in (-1, 0, 1):
            s.bar(one[i], two[(2*i + k) % 12], .034, 'violet')
        s.ball(one[i], .08, 'violet')
    for i in range(12):
        s.bar(two[i], two[(i + 1) % 12], .034, 'violet')
        s.chain([rim[i - 1], two[i], rim[i]], .034, 'violet')
        s.ball(two[i], .075, 'violet')
    turn, above = (-20, 0, -8), 1.6*X + 1.72*Z
    local = rotation(*turn)
    for z, dots in ((1.02, ('bronze',)), (.34, ('violet',)), (-.34, ('bronze', 'violet'))):
        tag = 1.6*X + z*Z
        s.bar(above, tag + local @ np.array([0, 0, .24]), .022, 'silver')
        s.ball(tag + local @ np.array([0, 0, .24]), .05, 'gold')
        s.box(tag, (1., .07, .48), 'cream', turn, .03)
        for k, mat in enumerate(dots):
            s.disc(tag + local @ np.array([.24*k - .3, -.05, 0]), .09, .05, mat, local @ Y)
        above = tag - local @ np.array([0, 0, .24])


@edition(957, "github:hexacluster/pgdsat",
         "DATABASE CHECKUP",
         "Three stacked blue discs, the usual shape of a database, hang on a quadrant scale whose pointer sweeps "
         "an arc of small blocks, jade for checks that passed and coral for checks that failed.",
         8, 18, "lapis")
def database_checkup(s):
    pivot = .25*X + 1.25*Z
    s.box(.1*X - 1.42*Z, (3.9, 1.4, .14), 'ink')
    s.bar(pivot + .3*Y, .25*X + .3*Y - 1.38*Z, .085, 'silver')
    s.disc(pivot, .16, .66, 'brass', Y)
    s.tube([pivot + .1*Y + swing(a, 2.1) for a in np.linspace(-86, -6, 60)], .05, 'silver', normal=Y)
    for a in (-84, -8):
        s.bar(pivot + .1*Y, pivot + .1*Y + swing(a, 2.1), .03, 'silver')
    for i in range(12):
        a = -82 + i*6.7
        s.box(pivot + swing(a, 2.1), (.2, .3, .34), 'coral' if i in (3, 8, 9) else 'jade', (0, -a, 0), .03)
    a = -44
    s.bar(pivot - .1*Y - swing(a, .3), pivot - .1*Y + swing(a, 1.72), .045, 'brass')
    s.ball(pivot - .1*Y + swing(a, 1.28), .23, 'brass')
    end = pivot + 1.15*X + .12*Z
    s.bar(pivot, end, .06, 'brass')
    s.ball(end, .1, 'gold')
    s.bar(end, end - .5*Z, .025, 'silver')
    for k in range(3):
        s.disc(end - (.7 + .4*k)*Z, .72, .32, 'lapis')
        s.disc(end - (.9 + .4*k)*Z, .66, .1, 'silver')


@edition(958, "arxiv:2611.17052",
         "PLANTED PINS",
         "A horseshoe magnet swings over a cream page planted with coral pins; it has picked up two and passed "
         "over three, a count of the planted errors a reviewer finds and misses.",
         -22, 27, "coral")
def planted_pins(s):
    page = -1.2*Z
    s.box(page, (3.9, 2.5, .12), 'cream', (0, 0, 4))
    for i, length in enumerate((3.1, 2.7, 3.2, 1.6, 3., 2.8, 2.2)):
        s.box(page + (.95 - .31*i)*Y + (length/2 - 1.6)*X + .07*Z, (length, .07, .04), 'ink', (0, 0, 4), .02)

    def pin(foot, d):
        s.bar(foot, foot + .52*d, .028, 'silver')
        s.ball(foot + .56*d, .13, 'coral')

    for x, y in ((-1.45, -.55), (1.35, .62), (1.5, -.72)):
        pin(x*X + y*Y + page, Z)
    lean, pivot = 24, -.85*X + 1.75*Z
    down = swing(lean)
    side = cos(radians(lean))*X + sin(radians(lean))*Z
    c, r = pivot + 1.25*down, .56
    s.bar(pivot, c - r*down, .025, 'silver')
    s.ring(pivot, .12, .035, 'brass', Y)
    s.tube([c + r*(cos(a)*side - sin(a)*down) for a in np.linspace(0, pi, 50)], .2, 'lapis', 18, Y)
    for sign in (-1, 1):
        s.bar(c + sign*r*side, c + sign*r*side + .4*down, .2, 'lapis')
        s.bar(c + sign*r*side + .4*down, c + sign*r*side + .62*down, .205, 'silver')
        pin(c + sign*r*side + .62*down, unit(down - .2*sign*X))


def sheep(s, foot, turn, wool):
    """Small sheep standing at a point; `turn` is the direction (degrees) it looks in."""
    ahead, side = rotation(0, 0, turn)[:, :2].T
    for a, b in ((-.13, -.08), (-.13, .08), (.13, -.08), (.13, .08)):
        s.bar(foot + a*ahead + b*side, foot + a*ahead + b*side + .22*Z, .03, 'ink')
    for a, b, z, r in ((0, 0, .32, .18), (.14, 0, .33, .135), (-.15, 0, .32, .135), (0, .1, .36, .12), (0, -.1, .36, .12),
                       (.08, 0, .43, .12), (-.09, 0, .42, .12)):
        s.ball(foot + a*ahead + b*side + z*Z, r, wool)
    head = foot + .32*ahead + .43*Z
    s.ball(head, .09, 'ink')
    s.ball(head + .07*ahead - .035*Z, .065, 'ink')
    s.bar(head - .06*ahead - .13*side + .03*Z, head - .06*ahead + .13*side + .03*Z, .028, 'ink')


def pen(s, centre, r, gate=None):
    """Round rail fence with ten posts; `gate` is the direction (degrees) of an opened gate."""
    start = 0 if gate is None else gate
    arc = (0, 360) if gate is None else (gate + 18, gate + 342)
    for i in range(10):
        d = rotation(0, 0, start + 18 + 36*i)[:, 0]
        s.bar(centre + r*d, centre + r*d + .36*Z, .036, 'brass')
    for z in (.15, .29):
        s.ring(centre + z*Z, r, .026, 'brass', Z, arc)
    if gate is not None:
        hinge, leaf = centre + r*rotation(0, 0, gate + 18)[:, 0], .42*rotation(0, 0, gate + 40)[:, 0]
        for z in (.08, .3):
            s.bar(hinge + z*Z, hinge + leaf + z*Z, .024, 'gold')
        s.bar(hinge + leaf + .03*Z, hinge + leaf + .34*Z, .03, 'gold')
        s.bar(hinge + .08*Z, hinge + leaf + .3*Z, .02, 'gold')


@edition(959, "arxiv:2507.12286",
         "COUNTING SHEEP",
         "On a level seesaw the closed pen holds exactly three sheep, so its count is final; the other pen has an "
         "open gate and a glowing sheep outside, so more may still turn up.",
         8, 26, "jade")
def counting_sheep(s):
    s.box(-1.12*Z, (2.4, 1.5, .14), 'ink')
    frustum(s, -1.05*Z, (.6, .52), (.08, .52), .96, 'lapis')
    s.box(O, (3.7, .56, .18), 'brass')
    for x in (-1.24, 1.24):
        s.disc(x*X + .17*Z, 1.03, .16, 'olive')
    shut, wide = -1.27*X + .05*Y + .25*Z, 1.13*X + .08*Y + .25*Z
    pen(s, shut, .75)
    pen(s, wide, .75, gate=-35)
    for x, y, turn in ((-.36, .2, 190), (.36, .27, 15), (.02, -.36, -25)):
        sheep(s, shut + x*X + y*Y, turn, 'bone')
    for x, y, turn in ((-.34, -.14, 205), (.1, .34, 15)):
        sheep(s, wide + x*X + y*Y, turn, 'bone')
    sheep(s, wide + .84*rotation(0, 0, -44)[:, 0], -62, 'mint')


@edition(960, "github:wanteatfruit/sqlwitness",
         "TWINS TOLD APART",
         "Two metronomes that look exactly alike are started by the same glowing bead between them, yet their arms "
         "lean to opposite sides, so one small shared input proves they are not equal.",
         -14, 16, "brass")
def twins_told_apart(s):
    s.box(-1.32*Z, (4.6, 2., .14), 'ink')
    up = unit(.36*Y + 2.1*Z)
    for x, lean in ((-1.28, -25), (1.28, 25)):
        foot = x*X - 1.2*Z
        frustum(s, foot, (.78, .6), (.3, .24), 2.1, 'red')
        s.box(foot + .02*Z, (1.68, 1.32, .16), 'brass')
        s.box(foot + 2.12*Z, (.7, .58, .1), 'brass')
        front = foot - .6*Y
        s.box(front + 1.12*up, (.44, .05, 1.5), 'cream', (degrees(-asin(up[1])), 0, 0), .02)
        for i in range(9):
            s.bar(front + (.5 + .155*i)*up - .035*Y - .14*X, front + (.5 + .155*i)*up - .035*Y + .14*X, .014, 'ink')
        pivot = front + .3*up - .1*Y
        arm = sin(radians(lean))*X + cos(radians(lean))*up
        s.disc(pivot, .13, .14, 'gold', Y)
        s.bar(pivot, pivot + 2.05*arm, .04, 'silver')
        s.box(pivot + 1.38*arm, (.36, .16, .26), 'gold', (0, lean, 0), .04)
        s.bar(-.42*Y - 1.12*Z, x*X - .42*Y - 1.12*Z, .05, 'brass')
    s.disc(-.42*Y - 1.14*Z, .24, .24, 'gold')
    s.ball(-.42*Y - .84*Z, .22, 'mint')

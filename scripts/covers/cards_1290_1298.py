"""Mixed loads, handovers, observation gaps and the origin of each measurement."""
from math import cos, pi, sin

from covers import O, X, Y, Z, edition, orbit


@edition(1290, 'doi:10.1007/978-3-031-82225-4_25', 'A CASE AND LOOSE UNITS',
         'A strapped green case and three small ivory parcels share the same slatted pallet.',
         24, 28, 'jade')
def separate_units(s):
    for i in (-1, 0, 1):
        s.box(1.99*i*X-.34*Z, (.44, 3.04, .49), 'bronze')
    for j in range(7):
        s.box((j-3)*.46*Y-.09*Z, (4.98, .4, .19), 'brass', edge=.034)
    case = -1.01*X
    s.box(case+.81*Z, (2.27, 2.47, 1.62), 'jade', edge=.13)
    s.box(case+1.47*Z, (2.36, 2.55, .36), 'jade', edge=.085)
    for i in (-1, 1):
        s.box(case+i*.67*X+.83*Z, (.16, 2.59, 1.7), 'gold', edge=.025)
    s.box(case-1.24*Y+.79*Z, (.78, .04, .5), 'bone', edge=.015)
    for i in range(5):
        s.box(case+(.13*i-.26)*X-1.27*Y+.79*Z, (.048, .02, .32), 'ink', edge=.005)
    for i in (-1, 0, 1):
        p = 1.33*X+.95*i*Y+.44*Z
        s.box(p, (1.26, .86, .87), 'cream', edge=.07)
        s.box(p, (.21, .88, .89), 'coral', edge=.023)


@edition(1291, 'github:rwth-pads/qrpm', 'TRANSFER BY MEASURE',
         'A rising copper pipe connects two graduated vessels with different fill levels.',
         8, 24, 'ice')
def transfer_gauge(s):
    for d, level in ((-1, 2.25), (1, .87)):
        p = d*1.65*X
        s.disc(p, .98, .25, 'ink')
        s.disc(p+.5*level*Z, .78, level, 'lapis')
        s.disc(p+level*Z, .77, .09, 'star')
        for i in range(8):
            s.ring(p+(.28+.32*i)*Z, .81, .023 if i % 2 else .052, 'silver')
        s.ring(p+2.72*Z, .82, .095, 'brass')
        for a in orbit(4, .84, offset=.54):
            s.bar(p+a, p+a+2.7*Z, .034, 'bronze')
    def pipe(t):
        return 1.65*cos(pi*t)*X + (1.05+2.48*sin(pi*t))*Z

    s.tube([pipe(i/96) for i in range(97)], .139, 'brass', segments=24, normal=Y)
    for t in (.284, .716):
        s.disc(pipe(t), .225, .205, 'coral', axis=pipe(t+.005)-pipe(t-.005))
    s.disc(3.53*Z, .42, .38, 'ink', axis=Y)
    s.disc(3.53*Z-.22*Y, .33, .1, 'cream', axis=Y)
    s.bar(3.53*Z-.29*Y, 3.72*Z-.29*Y+.173*X, .041, 'red')


@edition(1292, 'doi:10.1016/j.is.2021.101810', 'EITHER ORDER',
         'Two clock faces float on separate arcs that depart from the same point and meet again.',
         -16, 16, 'lapis')
def either_order(s):
    for d in (-1, 1):
        s.curve(lambda t: (t-.5)*5.6*X + d*sin(pi*t)*(.6*Y+1.16*Z),
                .11, 'ice' if d == 1 else 'coral')
        p = d*(.6*Y+1.16*Z+.57*X)
        s.disc(p, .87, .36, 'ink', axis=Y)
        s.disc(p-.19*Y, .79, .08, 'bone', axis=Y)
        s.ring(p-.24*Y, .77, .067, 'brass', axis=Y)
        for tick in orbit(12, .62, axis=Y):
            s.bar(p+tick-.25*Y, p+1.12*tick-.25*Y, .018, 'ink')
        s.bar(p-.27*Y, p-.27*Y+.54*Z, .038, 'ink')
        s.bar(p-.28*Y, p-.28*Y+.36*d*X+.21*Z, .052, 'red')
        s.ball(p-.29*Y, .08, 'gold')
        s.ball(d*2.8*X, .27, 'brass')


@edition(1293, 'doi:10.1007/s44311-026-00043-x', 'THE MISSING JOINT',
         'An unfilled joint in a spatial lattice separates a pair of bright fractured rods.',
         22, 24, 'violet')
def missing_joint(s):
    for i in range(-2, 3):
        for j in range(-1, 2):
            p = 1.24*i*X+1.4*j*Z
            if i == j == 0:
                continue
            s.ball(p, .215, 'bone' if j else 'coral')
            s.bar(p, p+1.12*Y, .066, 'bronze')
            s.ball(p+1.12*Y, .13, 'lapis')
            if j < 1 and i:
                s.bar(p, p+1.4*Z, .062, 'silver')
            if i < 2 and (j or i != -1):
                s.bar(p, p+1.24*X, .077, 'brass')
    for d in (-1, 1):
        s.bar(1.24*d*X, .5*d*X, .125, 'coral')
        s.disc(.5*d*X, .177, .075, 'ember', axis=X)
    s.ring(-.18*Y, .64, .032, 'gold', axis=Y, arc=(24, 333))


@edition(1294, 'github:openepcis/epcis-testdata-generator', 'REPEAT THE TEMPLATE',
         'A brass stamping press marks a run of small tiles carried on a blue roller bed.',
         29, 22, 'coral')
def template_press(s):
    for i in range(13):
        s.disc((i-6)*.45*X, .208, 2.06, 'lapis', axis=Y)
    for d in (-1, 1):
        s.box(d*1.08*Y, (5.9, .14, .31), 'silver')
        for j in range(7):
            s.disc((j-3)*.9*X+1.16*d*Y, .085, .09, 'ink', axis=Y)
    s.box(1.32*Y+1.37*Z, (1.14, .47, 3.05), 'ink', edge=.15)
    s.box(.55*Y+2.72*Z, (1.14, 2.21, .46), 'coral', edge=.13)
    s.disc(2.2*Z, .32, .86, 'silver')
    s.box(1.64*Z, (1.41, 1.54, .4), 'brass', edge=.11)
    for i in (-1, 0, 1):
        p = i*1.74*X+.43*Z
        s.box(p, (1.4, 1.52, .43), 'cream')
        if i >= 0:
            for j in range(5):
                s.box(p+(.21*j-.42)*X+.22*Z, (.082+.045*(j%2), .95, .032), 'ink', edge=.01)


@edition(1295, 'doi:10.21203/rs.3.rs-11950030/v1', 'A BATTERY IN TRANSIT',
         'Two cradles on opposing rails align with the terminals of a suspended battery pack.',
         21, 26, 'jade')
def battery_custody(s):
    for d in (-1, 1):
        x = d*2.28*X
        s.box(x-.94*Z, (1.71, 2.17, .36), 'ink', edge=.11)
        s.box(x+.49*d*X-.09*Z, (.41, 2.08, 1.69), 'bronze', edge=.1)
        for j in (-1, 1):
            p = x+.59*j*Y
            s.box(p-.7*Z, (1.57, .18, .23), 'silver')
            s.disc(p+.16*Z, .25, .84, 'brass', axis=X)
            s.disc(p+.16*Z-.43*d*X, .17, .05, 'ember', axis=X)
            s.disc(.99*d*X+.16*Z+.59*j*Y, .235, .3, 'gold', axis=X)
    s.box(O, (1.94, 2.21, 1.42), 'jade', edge=.16)
    for j in range(-2, 3):
        s.box(j*.397*Y+.73*Z, (1.66, .34, .12), 'bone', edge=.044)
    s.box(-1.11*Y, (.68, .06, .19), 'cream')
    s.box(-1.125*Y, (.19, .06, .68), 'cream')


@edition(1296, 'doi:10.21203/rs.3.rs-12239864/v1', 'INSIDE THE RFID TAG',
         'A tight rectangular copper coil surrounds a chip with three waves radiating from one end.',
         -19, 46, 'jade')
def antenna(s):
    s.box(-.13*Z, (4.76, 3.37, .25), 'bone', edge=.21)
    s.box(.015*Z, (4.48, 3.07, .06), 'ink')
    for i in range(5):
        w, h = 2.05-i*.153, 1.36-i*.154

        def coil(t):
            def corner(a):
                return abs(a)**.31 * (-1 if a < 0 else 1)
            return w*corner(cos(2*pi*t))*X + h*corner(sin(2*pi*t))*Y+.105*Z
        s.tube([coil(t/176) for t in range(177)], .056, 'brass', segments=18, normal=Z)
    s.box(.2*Z, (1.29, .99, .32), 'jade', edge=.09)
    s.box(.38*Z, (.88, .68, .075), 'gold', edge=.04)
    for j in (-1, 0, 1):
        s.box(j*.25*X+.43*Z, (.018, .65, .02), 'bronze', edge=.005)
    for d in (-1, 1):
        for j in range(3):
            s.bar(d*.63*X+(j-1)*.29*Y+.17*Z, d*1.45*X+(j-1)*.29*Y+.11*Z, .042, 'silver')
    for r in (.47, .91, 1.35):
        s.curve(lambda t: 2.12*X+.26*Z+r*(cos((t-.5)*2.2)*X+sin((t-.5)*2.2)*Y), .066, 'mint')


@edition(1297, 'arxiv:2610.24003', 'INTERRUPTED LIGHT',
         'A high arc of detector beads falls dark directly above the vacant places in a readout strip.',
         9, 17, 'lapis')
def detector_gap(s):
    for i in range(15):
        x = (i-7)*.4
        p = x*X+.36*cos(x)*Y+(1.23*cos(x*.92)+.94)*Z
        base = x*X-1.13*Z
        if i not in (8, 9, 10):
            s.bar(base, p, .019, 'lapis')
            s.ball(p, .16, 'star')
            s.box(base, (.34, .94, .47), 'ice', edge=.063)
        else:
            s.ring(p, .145, .028, 'bronze', axis=Y)
            s.box(base-.17*Z, (.32, .84, .12), 'carbon')
        s.ball(base-.53*Y-.23*Z, .062, 'ember' if 8 <= i <= 10 else 'mint')
    s.box(-1.5*Z, (6.32, 1.24, .33), 'ink', edge=.11)
    for z in (1.68, 1.8):
        s.curve(lambda t: 6*(t-.5)*X+.88*Y+(z+1.25*cos((t-.5)*4.72))*Z, .031, 'silver')


@edition(1298, 'doi:10.3847/2515-5172/ad3dfc', 'FOLLOW THE THREAD',
         'A single red thread runs from a wound spool through a brass eye to a second reel.',
         23, 28, 'coral')
def recorded_path(s):
    for d in (-1, 1):
        p = d*2.21*X+d*.49*Y
        s.disc(p, .53, 1.74, 'bronze')
        for i in (-1, 1):
            s.disc(p+i*.91*Z, .96, .19, 'brass', hole=.28)
        s.disc(p, .26, 2.17, 'ink', hole=.13)
        for i in range(11):
            s.ring(p+(i-5)*.147*Z, .694, .079, 'coral' if d < 0 else 'cream')
    s.ring(-.694*Y, .48, .118, 'gold', axis=X)
    s.bar(-.694*Y-.54*Z, -.694*Y-1.32*Z, .102, 'brass')
    s.disc(-.694*Y-1.39*Z, .55, .19, 'ink')
    s.curve(lambda t: (2*t-1)*(2.21*X+.49*Y+.59*Z)-.694*Y, .057, 'red')
    for d in (-1, 1):
        s.ball(d*(.93*X+.206*Y+.248*Z)-.694*Y, .126, 'ember')

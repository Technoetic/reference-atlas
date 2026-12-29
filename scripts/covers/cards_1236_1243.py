"""Table correspondences, catalogue matching, graph structure and source clocks."""
from math import cos, pi, sin

from covers import O, X, Y, Z, edition, unit


@edition(1236, "arxiv:2211.12641", "EXCHANGING CELLS",
         "Two coloured cells trade places over a porcelain table along a pair of curved rails.",
         22, 37, "jade")
def exchange(s):
    s.box(-.25*Z, (5.2, 3.26, .38), 'ink', edge=.16)
    for i in range(5):
        for j in range(3):
            p = (i-2)*X + (j-1)*Y
            if (i, j) in ((0, 1), (4, 1)):
                s.box(p, (.86, .84, .12), 'bronze', edge=.06)
                s.ring(p+.07*Z, .26, .025, 'gold')
            else:
                s.box(p+.03*Z, (.89, .89, .24), 'jade' if j == 2 else 'bone', edge=.07)
                for k in range(1+(i+2*j) % 3):
                    s.box(p+.16*Z+(.2-.18*k)*Y, (.52, .06, .028), 'mint' if j == 2 else 'lapis')
    for d, colour in ((-1, 'coral'), (1, 'gold')):
        def track(t):
            return 2*cos(pi*t)*X + sin(pi*t)*(.49*d*Y + (1.67+.49*d)*Z) + .15*Z
        s.curve(track, .047, 'silver')
        p = track(.5-.17*d)
        s.box(p, (.92, .87, .36), colour, (0, d*19, 0), .1)
        for dy in (-.12, .12):
            s.box(p+dy*Y+.19*Z, (.48, .075, .05), 'ink', (0, d*19, 0))


@edition(1237, "github:simonw/csv-diff", "A KEY FOR EACH ROW",
         "A brass key lines up two indexed files whose middle fields have different lengths.",
         -16, 18, "lapis")
def keyed_files(s):
    for d in (-1, 1):
        c = d*1.27*X
        s.box(c, (2.35, .44, 3.13), 'lapis' if d == -1 else 'jade', edge=.17)
        s.box(c+.51*d*X+1.58*Z, (1, .35, .42), 'brass', edge=.12)
        for row in (-1, 0, 1):
            p = c+.91*row*Z-.25*Y
            s.box(p, (2.03, .11, .73), 'bone')
            s.disc(p-.74*X-.07*Y, .122, .062, 'gold', Y)
            width = (.7+.4*d) if row == 0 else 1.09-.18*row
            s.box(p-.43*X+.5*width*X-.09*Y, (width, .055, .18),
                  ('ember' if d == -1 else 'mint') if row == 0 else 'ink')
    k = -1.6*X - .94*Y - 1.41*Z
    s.disc(k, .58, .22, 'gold', Y, hole=.32)
    s.ring(k-.11*Y, .455, .046, 'brass', Y)
    s.bar(k+.49*X, k+3.84*X, .14, 'gold')
    for t, depth in ((3.09, .28), (3.4, .48), (3.71, .36)):
        s.box(k+t*X-depth*.5*Z, (.21, .225, depth+.1), 'gold', edge=.04)


@edition(1238, "arxiv:1705.10711", "X RAY COUNTERPARTS",
         "A miniature space telescope sights a field of unequal stars through one broad targeting ring.",
         12, 17, "violet")
def telescope(s):
    axis = unit(1.5*X-.45*Y-.8*Z)
    centre = -1.12*X+.65*Z
    s.disc(centre, .53, 1.67, 'silver', axis)
    for u in (-.83, -.54, .5, .79):
        s.disc(centre+axis*u, .59, .13, 'gold', axis)
    for r in (.55, .41, .27):
        s.disc(centre+axis*.9, r, .14, 'ink', axis, hole=r-.083)
    s.bar(centre-1.55*Y, centre+1.55*Y, .065, 'silver')
    for d in (-1, 1):
        p = centre+1.45*d*Y
        s.box(p, (1.04, 1.75, .12), 'brass', (0, 28, 0))
        for i in (-1, 0, 1):
            for j in range(5):
                s.box(p+.297*i*X-.158*i*Z+(j-2)*.332*Y+.06*Z,
                      (.3, .31, .08), 'lapis', (0, 28, 0))
    c = centre+3.45*axis
    s.ring(c, 1.12, .056, 'ice', Y)
    s.ring(c, 1.24, .02, 'silver', Y, (12, 160))
    s.ring(c, 1.24, .02, 'silver', Y, (192, 340))
    for x, z, radius, mat in ((-.48, .4, .15, 'cream'), (.23, -.19, .26, 'star'),
                              (-.42, -.52, .09, 'ice'), (.47, .59, .1, 'rose'),
                              (.99, -.96, .085, 'silver'), (-1.26, -.5, .08, 'gold')):
        s.ball(c+x*X+z*Z, radius, mat)
    for t in (1.16, 1.46, 1.76, 2.06):
        s.bar(centre+t*axis, centre+(t+.15)*axis, .022, 'mint')


@edition(1239, "github:johannesbuchner/nway", "MATCHING CHANNELS",
         "Three catalogue sockets feed a selector with separate routes for each possible counterpart.",
         9, 13, "coral")
def channels(s):
    for side in (-1, 1):
        base = 2.58*side*X
        s.box(base+.34*Y, (.97, .52, 3.87), 'carbon', edge=.17)
        s.box(base+.06*Y, (.84, .09, 3.62), 'bronze')
        for i, mat in enumerate(('rose', 'mint', 'ice')):
            q = base+(i-1)*1.28*Z
            s.disc(q, .36, .19, 'gold', Y)
            s.disc(q-.122*Y, .28, .1, 'ink', Y)
            s.ball(q-.19*Y, .177, mat)
            end = (i-1)*.74
            s.curve(lambda t: q*(1-t)+(.86*side*X+end*Z)*t-.19*Y
                    -.31*sin(pi*t)*Y + (i-1)*.29*sin(pi*t)*Z, .069, mat, 38)
    s.disc(O, 1.19, .84, 'jade', Y)
    s.disc(-.45*Y, 1.03, .19, 'gold', Y, hole=.9)
    s.disc(-.46*Y, .89, .18, 'ink', Y)
    for i, mat in enumerate(('rose', 'mint', 'ice')):
        theta = (i-1)*pi/4
        d = cos(theta)*X + sin(theta)*Z
        s.disc(.72*d-.56*Y, .124, .055, mat, Y)
    s.bar(-.56*Y-.45*X, -.56*Y+.58*X, .09, 'cream')
    s.disc(-.62*Y, .235, .17, 'gold', Y)


@edition(1240, "arxiv:2207.11125", "ONE SKY MANY CATALOGUES",
         "A triangular observatory matches three coloured constellations across its open catalogue frames.",
         -13, 26, "ice")
def observatory(s):
    # Each corner hosts a catalogue. A colour follows one group across all three.
    corners = [1.95*(cos(a)*X + sin(a)*Y) for a in (pi/2, 7*pi/6, 11*pi/6)]
    for i, p in enumerate(corners):
        s.disc(p-1.4*Z, .42, .24, 'bronze')
        s.bar(p-1.4*Z, p+1.35*Z, .111, 'silver')
        s.disc(p+1.36*Z, .22, .19, 'brass')
        s.ball(p+1.54*Z, .125, 'star')
        s.bar(p-1.42*Z, corners[(i+1) % 3]-1.42*Z, .05, 'brass')
    for mat, zs in (('ice', (1.04, -.83, .04)), ('gold', (.05, 1.02, -.84)),
                    ('coral', (-.8, .12, 1.03))):
        points = [p+h*Z for p, h in zip(corners, zs)]
        for j, p in enumerate(points):
            s.disc(p, .31, .29, mat)
            s.disc(p+.15*Z, .22, .04, 'ink', hole=.15)
            s.bar(p, points[(j+1) % 3], .057, mat)
    s.ring(O-1.4*Z, 1.02, .035, 'brass')
    s.ticks(O-1.4*Z, 1.04, 30, depth=.073)


@edition(1241, "github:moj-analytical-services/splink", "ONE CROSSING",
         "A single luminous span links two triangulated groups of coloured beads.",
         -9, 12, "jade")
def bridge(s):
    for d, mat in ((-1, 'jade'), (1, 'lapis')):
        p = d*2*X
        nodes = [p+.95*d*X-.36*Y+.42*Z, p+1.4*Z, p+1.1*Y+.58*Z,
                 p-.87*Z+.37*Y, p-.76*Z-.61*Y+.55*d*X, p-1.18*d*X]
        for a, b in [(0, 1), (0, 4), (0, 2), (1, 2), (1, 5), (2, 3), (3, 4), (3, 5), (4, 5), (2, 5)]:
            s.bar(nodes[a], nodes[b], .061, 'silver')
        for i, q in enumerate(nodes):
            s.ball(q, .38 if i == 5 else .27, mat if i != 5 else 'gold')
    s.bar(-.83*X, .83*X, .111, 'ember')
    for k in (-1, 1):
        s.disc(k*.36*X, .165, .165, 'gold', X)
    s.ring(O, .48, .034, 'cream', unit(X+.49*Y))


@edition(1242, "github:networkx/networkx", "THE COMMON VERTEX",
         "Three independent loops of a folding instrument share a single gold pivot.",
         19, 58, "coral")
def pivot(s):
    for i, mat in enumerate(('jade', 'coral', 'violet')):
        a = 2*pi*i/3 + .25
        radial, tangent = cos(a)*X+sin(a)*Y, -sin(a)*X+cos(a)*Y
        base = .19*(i-1)*Z
        q = base + 1.4*radial
        s.ring(q, .85, .113, mat)
        for side in (-1, 1):
            p = q + .8*side*tangent - .3*radial
            s.bar(base, p, .113, mat)
            s.disc(p, .23, .25, 'gold')
            s.disc(p+.132*Z, .135, .04, 'ink')
        for t in (-.65, .65):
            p = q + .85*(cos(t)*radial + sin(t)*tangent)
            s.ball(p, .188, 'cream')
    s.disc(O, .43, .66, 'bronze')
    s.disc(.38*Z, .52, .19, 'gold', hole=.18)
    s.disc(.49*Z, .18, .14, 'ember')
    s.ring(-.4*Z, .49, .045, 'silver')


@edition(1243, "github:dbt-labs/dbt", "THE TWO CLOCKS",
         "A small brass dial on the data stack keeps a different time from the large observation clock.",
         -14, 16, "ice")
def clocks(s):
    base = -1.32*X
    for i in range(3):
        p = base+(i-1)*.715*Z
        s.disc(p, 1.18, .64, 'jade')
        s.ring(p+.29*Z, 1.15, .045, 'gold')
        for j in (-1, 0, 1):
            angle = .21*j+.27
            s.ball(p-1.17*(cos(angle)*Y+sin(angle)*X), .059, 'mint')
    main = 1.32*X+.91*Y+.33*Z
    small = base-1.49*Y-.73*Z
    for c, r, hand, face in ((main, 1.61, .76, 'lapis'), (small, .86, 2.51, 'ink')):
        s.disc(c, r, .35, 'brass', Y)
        centre = c-.17*Y
        s.disc(centre, .92*r, .095, face, Y)
        s.ring(centre-.07*Y, .96*r, .046, 'gold', Y)
        for i in range(24):
            a = i*pi/12
            v = cos(a)*X+sin(a)*Z
            t = centre-.06*Y
            s.bar(t+(.71 if i % 2 == 0 else .8)*r*v, t+.855*r*v, .021*r, 'cream')
        hub = centre-.13*Y
        s.bar(hub, hub+.69*r*(cos(hand)*X+sin(hand)*Z), .049*r, 'mint')
        s.bar(hub, hub+.53*r*(cos(hand+1.9)*X+sin(hand+1.9)*Z), .058*r, 'gold')
        s.disc(hub-.045*Y, r*.114, .175, 'coral', Y)

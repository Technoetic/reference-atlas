"""Rate limits, tool retrieval, review schedules and finite-sample diagnostics."""
from math import cos, exp, pi, sin

from covers import O, X, Y, Z, edition, orbit, unit


@edition(1277, "url:https://bizrouter.ai/docs/rate-limits", "A PAUSE AT THE GATE",
         "Two parallel request lanes share a striped barrier while a neighbouring lane stays open.",
         24, 34, "jade")
def endpoint_gate(s):
    s.box(-.27*Z, (5.6, 3.65, .46), 'ink', edge=.19)
    for i, colour in enumerate(('jade', 'lapis', 'lapis')):
        lane = (i - 1) * 1.53*X
        s.box(lane, (1.39, 3.42, .12), colour)
        for y in (-1.28, -.67, -.06, .56, 1.18):
            if not i or y < .25:
                s.box(lane+y*Y+.17*Z, (.78, .36, .21), 'bone' if i else 'mint')
    for x in (.02, 2.33):
        s.box(x*X+.36*Y+.54*Z, (.28, .54, 1.03), 'brass', edge=.09)
        s.ball(x*X+.36*Y+1.16*Z, .16, 'ember')
    for j in range(8):
        s.box((.15+j*.29)*X+.28*Y+.8*Z, (.3, .2, .37), 'coral' if j % 2 else 'cream')


@edition(1278, "github:urllib3/urllib3", "REUSE THE CONNECTION",
         "A bundle of curved hoses couples two brass ports around a socket left in reserve.",
         -22, 27, "lapis")
def connection_pool(s):
    for d in (-1, 1):
        rail = d*1.98*X
        s.box(rail-.02*Z, (1.1, 3.52, .51), 'ink', edge=.17)
        for j in (-1, 0, 1):
            p = rail+1.09*j*Y
            s.disc(p+.35*Z, .43, .32, 'brass', hole=.27)
            s.disc(p+.22*Z, .26, .06, 'carbon')
            s.ring(p+.55*Z, .31, .059, 'silver')
    for i, colour in ((-1, 'jade'), (1, 'coral')):
        def hose(t):
            return -1.98*cos(pi*t)*X + (1.09*i-.45*sin(pi*t))*Y + (.41+(1.39+i*.43)*sin(pi*t))*Z
        s.tube([hose(j/96) for j in range(97)], .225, colour, segments=32, normal=Y)
        for t in (.09, .91):
            s.disc(hose(t), .29, .16, 'gold', axis=hose(t+.01)-hose(t-.01))


@edition(1279, "arxiv:2510.04516", "THE METERED FLOW",
         "A mechanical water clock lets pale drops fall from a sculpted funnel into a shallow gauge.",
         17, 16, "ice")
def water_clock(s):
    s.disc(-1.21*Z, 1.5, .32, 'ink')
    s.disc(-1.02*Z, 1.32, .11, 'lapis')
    for radius in (.22, .54, .89, 1.24):
        s.ring(-.96*Z, radius, .032, 'ice')
    for d in (-1, 1):
        s.bar(d*1.42*X-1.15*Z, d*1.42*X+1.36*Z, .072, 'brass')
        s.ball(d*1.42*X+1.37*Z, .14, 'gold')
    for i in range(10):
        s.disc((.43+i*.097)*Z, .29+.124*i, .117, 'jade' if i < 9 else 'gold',
               hole=.17+.124*i)
    s.disc(.33*Z, .24, .22, 'bronze', hole=.12)
    for z, r in ((.12, .075), (-.23, .11), (-.69, .145)):
        s.ball(z*Z, r, 'star')


@edition(1280, "github:prefecthq/fastmcp", "THE PATCH BAY",
         "Looped leads connect an allowed pair of sockets on a panel while a cap covers another path.",
         -19, 21, "coral")
def patch_bay(s):
    s.box(O, (5.4, .76, 3.24), 'jade', edge=.2)
    s.box(-.41*Y, (5.07, .13, 2.9), 'ink', edge=.12)
    for j in range(2):
        for i in range(5):
            p = (i-2)*X-.55*Y+(.66-1.32*j)*Z
            s.disc(p, .36, .21, 'silver', Y, hole=.24)
            s.disc(p+.05*Y, .245, .07, 'carbon', Y)
            if (i, j) == (2, 0):
                s.disc(p-.19*Y, .33, .23, 'coral', Y)
                s.box(p-.32*Y, (.41, .04, .075), 'bone')
    for x, c in ((-2, 'gold'), (1, 'mint')):
        s.curve(lambda t: (x+t)*X-(.56+1.08*sin(pi*t))*Y+.66*cos(pi*t)*Z,
                .107, c)
        for j in (0, 1):
            s.disc((x+j)*X-.78*Y+(.66-1.32*j)*Z, .19, .48, 'brass', Y)


@edition(1281, "arxiv:2403.06551", "RANKED FAMILIES",
         "Coloured tokens from three families rise on a stair as a gold arc lifts the leading choice.",
         27, 26, "violet")
def ranked_families(s):
    for i, colour in enumerate(('violet', 'lapis', 'jade', 'lapis', 'jade')):
        p = (i-2)*1.06*X
        h = .43+.33*i
        s.box(p+h*.5*Z, (1.025, 1.83, h), 'ink', edge=.08)
        s.box(p+(h+.08)*Z, (.94, 1.72, .16), 'bone')
        for j in (-1, 1):
            q = p+.38*j*Y+(h+.256)*Z
            s.disc(q, .32, .2, colour, hole=.09)
            s.ring(q+.1*Z, .16, .022, 'gold')
    s.curve(lambda t: (-2.04+4.19*t)*X-1.12*Y+(.67+1.88*t+.77*sin(pi*t))*Z, .045, 'gold')
    s.ball(2.15*X-1.12*Y+2.55*Z, .18, 'ember')


@edition(1282, "arxiv:2610.41905", "ALL SPANS REQUIRED",
         "Suspension cables rise above a bridge whose final deck panel hangs in the gap.",
         16, 19, "jade")
def full_bridge(s):
    for d in (-1, 1):
        s.box(d*1.62*X-.55*Z, (.41, 1.98, 1.3), 'ink', edge=.08)
        for y in (-.83, .83):
            s.bar(d*1.62*X+y*Y-.21*Z, d*1.62*X+y*Y+1.77*Z, .105, 'jade')
            s.ball(d*1.62*X+y*Y+1.84*Z, .14, 'gold')
    for y in (-.83, .83):
        def cable(t):
            return ((t-.5)*3.24)*X+y*Y+(.85+3.68*(t-.5)**2)*Z
        s.tube([cable(j/60) for j in range(61)], .047, 'brass', normal=Y)
        for t in (.18, .33, .67, .82):
            s.bar(cable(t), (t-.5)*3.24*X+y*Y+.07*Z, .024, 'silver')
        for d in (-1, 1):
            s.bar(d*1.62*X+y*Y+1.77*Z, 3.21*d*X+y*Y+.03*Z, .05, 'brass')
    for j in range(-4, 5):
        s.box(.73*j*X+(.48 if j == 0 else 0)*Z, (.69, 1.57, .29),
              'coral' if j == 0 else 'bone', edge=.065)


@edition(1283, "arxiv:2010.05941", "A NIGHT TO ALLOCATE",
         "A brass telescope on a three legged mount turns toward a handful of coloured transients.",
         21, 12, "lapis")
def telescope(s):
    p = -.36*X+.36*Z
    a = unit(X-.37*Y+.48*Z)
    for d in orbit(3, 1.23):
        s.bar(p, p+d-1.81*Z, .078, 'silver')
        s.disc(p+d-1.8*Z, .16, .125, 'carbon')
    s.disc(p, .44, .28, 'brass', Y)
    s.ball(p-.27*Y, .18, 'coral')
    p = p+.38*Z
    for t, r, length, colour in ((-1.36, .16, .34, 'ink'), (-.97, .24, .46, 'brass'),
                                  (-.14, .35, 1.28, 'bone'), (.66, .43, .46, 'jade'),
                                  (1.09, .5, .52, 'bone'), (1.34, .53, .15, 'gold')):
        s.disc(p+t*a, r, length, colour, a)
    s.disc(p+1.43*a, .44, .05, 'lapis', a)
    for dx, h, r in ((2.52, 1.3, .17), (1.97, 1.92, .08), (2.97, .76, .07)):
        q = dx*X+h*Z
        s.ball(q, r, 'star')
        for d in (X, Z):
            s.bar(q-d*2*r, q+d*2*r, .015, 'cream')


@edition(1284, "github:cointoolbox/resspect", "SPLIT EXPOSURES",
         "Long and short exposure slots fill a pair of segmented bronze time wheels.",
         -16, 53, "coral")
def time_wheels(s):
    for d in (-1, 1):
        p = 1.58*d*X+.32*d*Y
        s.disc(p, 1.48, .42, 'bronze')
        s.disc(p+.22*Z, 1.35, .14, 'ink')
        s.ticks(p+.31*Z, 1.13, 30, Z, .1, 'cream')
        for j in range(6):
            a = j*60+15*d
            s.ring(p+.37*Z, .89, .165, ('jade', 'ice', 'gold')[j % 3] if j < 4+d else 'carbon',
                   Z, (a, a+47))
        needle = unit(X+d*1.55*Y)
        s.bar(p+.61*Z-.21*needle, p+.61*Z+1.11*needle, .075, 'coral')
        s.disc(p+.62*Z, .2, .18, 'silver')
        s.disc(p+.73*Z, .135, .06, 'gold')


@edition(1285, "url:https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.hypergeom.html",
         "DRAW WITHOUT REPLACEMENT",
         "An open blue urn holds a mix of beads beside a tray containing the drawn sample.",
         15, 39, "lapis")
def urn_sample(s):
    p = -1.16*X
    s.disc(p-.3*Z, 1.4, 1.65, 'lapis', hole=1.24)
    for h in (-1.1, -.93, .5):
        s.ring(p+h*Z, 1.33, .077, 'gold')
    for j, v in enumerate(orbit(9, .91, offset=.2) + orbit(3, .4, offset=.46)):
        s.ball(p+v+.44*Z, .307, 'coral' if j in (0, 3, 5, 9) else 'bone')
    for j, v in enumerate(orbit(4, .49)):
        s.ball(p+v+.978*Z, .33, 'coral' if j == 2 else 'cream')
    holder = 1.67*X-.28*Y-.88*Z
    s.box(holder, (1.84, 2.95, .45), 'jade', edge=.2)
    for i in (-1, 1):
        for j in (-1, 0, 1):
            q = holder+i*.411*X+.846*j*Y+.23*Z
            s.ring(q, .353, .037, 'brass')
            s.ball(q+.21*Z, .332, 'coral' if i+j == 0 else 'bone')


@edition(1286, "arxiv:2006.04347", "NARROWING BANDS",
         "Copper frames shrink along a path of suspended points as observations accumulate.",
         -25, 25, "violet")
def confidence_bands(s):
    for i in range(8):
        p = (i-3.5)*.81*X
        r = .36+1.42*exp(-.39*i)
        s.ring(p, r, .071, 'brass' if i % 2 else 'violet', X)
        s.ball(p+.16*cos(i)*Y+.37*sin(1.7*i)*Z, .139, 'mint')
    for d in (-1, 1):
        s.curve(lambda t: (t-.5)*5.67*X+d*(.36+1.42*exp(-2.73*t))*Z, .053, 'silver')
    s.bar(-3.13*X, 3.13*X, .017, 'mint')


@edition(1287, "arxiv:2404.04689", "OPPOSING ERRORS",
         "Two needles on opposite sides of a shared reference line make a level crossbar.",
         8, 14, "jade")
def signed_gaps(s):
    s.box(-1.1*Z, (5.67, 1.43, .41), 'ink', edge=.14)
    for d, colour in ((-1, 'coral'), (1, 'jade')):
        p = d*1.36*X+.36*Z
        s.disc(p, 1.2, .44, colour, axis=Y)
        s.disc(p-.23*Y, 1.04, .09, 'bone', axis=Y)
        s.ticks(p-.282*Y, .8, 30, Y, .087, 'ink')
        q = p-.35*Y
        s.bar(q, q+.9*Z, .027, 'silver')
        s.bar(q, q+.68*Z+.57*d*X, .072, colour)
        s.disc(q-.05*Y, .14, .13, 'brass', Y)
        s.bar(p-.4*Z, p-1.46*Z, .16, 'bronze')
    s.bar(-2.66*X-.64*Y-.72*Z, 2.66*X-.64*Y-.72*Z, .038, 'gold')
    s.ball(-.64*Y-.72*Z, .15, 'gold')


@edition(1288, "arxiv:2205.14568", "LOCAL DENSITIES",
         "A sequence of offset density crests crosses a gold slice on a dark plotting bed.",
         -26, 29, "ice")
def local_density(s):
    s.box(-.17*Z, (5.6, 3.45, .28), 'ink', edge=.12)
    for i in range(14):
        position = (i-6.5)*.22

        def profile(t):
            x = (t-.5)*5.12
            peak = 2.1*exp(-1.72*(x-position*.87)**2)
            shoulder = (1.16-.38*position)*exp(-3.1*(x+position*.51+.66)**2)
            return x*X+position*Y+(.13+peak+shoulder)*Z

        s.curve(profile, .055 if i != 5 else .096,
                'gold' if i == 5 else ('jade', 'ice', 'lapis')[i//5])
        if i == 5:
            s.ball(profile(.427), .18, 'cream')


@edition(1289, "github:lee-group-cmu/cal-pit", "THE DIAGNOSTIC LENS",
         "A brass inspection lens floats over a regular lattice whose centre has shifted.",
         31, 47, "coral")
def diagnostic_lens(s):
    s.box(-.16*Z, (5.1, 3.61, .31), 'cream', edge=.16)
    for i in range(-5, 6):
        for j in range(-3, 4):
            x, y = i*.417, j*.44
            peak = exp(-((x+.47)**2+(y-.1)**2))
            p = (x+.29*peak)*X+(y-.14*peak)*Y+.13*Z
            s.ball(p, .111+.043*peak, 'coral' if peak > .5 else 'lapis')
    focus = -.46*X+.05*Y+.81*Z
    s.disc(focus, 1.28, .29, 'brass', Z, hole=1.078)
    s.ring(focus+.145*Z, 1.092, .06, 'gold')
    d = unit(X-.86*Y)
    s.bar(focus+1.2*d, focus+1.73*d, .15, 'gold')
    s.bar(focus+1.68*d, focus+3.03*d, .25, 'jade')
    s.disc(focus+3.03*d, .26, .17, 'brass', d)

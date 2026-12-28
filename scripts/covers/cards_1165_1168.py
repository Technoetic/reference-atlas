"""Sources that EPCIS & CBV v0.18.0 cites for the first time: a provenance format, its reader, and two papers on shuffled data."""
from math import cos, pi, sin

from covers import X, Y, Z, edition
from covers.shapes import flow, plate


@edition(1165, "url:https://www.w3.org/submissions/prov-json", "ORIGIN IN BRACES",
         "Two tall gold curly braces enclose an oval, a block and a pentagon that a bright thread joins into one record.",
         -14, 17, "gold")
def origin_in_braces(s):
    s.box(-1.86*Z, (5.6, 1.7, .2), 'ink', edge=.07)
    s.bar(-2.6*X-.7*Y-1.74*Z, 2.6*X-.7*Y-1.74*Z, .035, 'brass')
    half = ((-1.72, 1.62), (-2.03, 1.52), (-2.14, 1.2), (-2.12, .5), (-2.2, .16), (-2.5, 0))
    line = [*half, *((x, -z) for x, z in half[-2::-1])]
    for side in (1, -1):
        s.tube(flow([side*x*X + (z-.02)*Z for x, z in line], 140), .125, 'gold', 16, Y)
        for z in (1.6, -1.64):
            s.ball(side*-1.72*X + z*Z, .127, 'gold')
    entity, activity, agent = -1.08*X+.66*Z, -.1*X-.62*Z, 1.12*X+.62*Z
    oval = [(.62*cos(i*pi/24), .42*sin(i*pi/24)) for i in range(48)]
    plate(s, oval, .34, 'cream', at=entity)
    s.box(activity, (1.22, .34, .74), 'lapis', edge=.05)
    corners = [(.6*cos(pi/2 + i*2*pi/5), .6*sin(pi/2 + i*2*pi/5)) for i in range(5)]
    plate(s, corners, .34, 'coral', at=agent)
    for a, b in ((activity-.36*X, entity), (activity+.36*X, agent), (agent, entity)):
        path = [a-.26*Y, (a+b)/2-.42*Y, b-.26*Y]
        s.tube(flow(path, 40), .042, 'mint', 10, Y)
        s.ball(b-.26*Y, .1, 'star')
    s.ball(activity-.36*X-.26*Y, .08, 'star')
    s.ball(activity+.36*X-.26*Y, .08, 'star')


@edition(1166, "github:trungdong/prov", "PAGE IN GRAPH OUT",
         "A cream strip of notches runs into a jade reader drum and leaves it as a chain of linked beads in the same order.",
         24, 27, "jade")
def page_in_graph_out(s):
    s.box(-1.5*Z, (5.6, 2.2, .2), 'carbon', edge=.07)
    for y in (-.86, .86):
        s.box(y*Y-.72*Z, (.62, .16, 1.42), 'bronze', edge=.05)
    s.disc(-.02*Z, .72, 1.52, 'jade', Y)
    for y in (-.66, 0, .66):
        s.ring(y*Y-.02*Z, .735, .04, 'gold', Y)
    s.disc(-.95*Y-.02*Z, .26, .16, 'brass', Y)
    s.box(-1.72*X-.36*Z, (2.5, 1.12, .07), 'cream', angles=(0, 6, 0), edge=.02)
    marks = ('ink', 'ink', 'coral', 'ink', 'lapis')
    for i, mat in enumerate(marks):
        x = -2.72 + .43*i
        for y, w in ((-.3, .3), (.12, .46 if i % 2 else .3)):
            s.box(x*X + y*Y + (-.245-.105*(x+1.72))*Z, (.15, w, .05), mat, edge=.012)
    beads = [.98*X+.1*Z, 1.42*X-.3*Y+.72*Z, 1.95*X+.34*Y+.3*Z, 2.32*X-.2*Y+1.02*Z, 1.62*X+.42*Y+1.36*Z]
    for a, b in ((0, 1), (1, 2), (2, 3), (1, 4), (4, 3)):
        s.bar(beads[a], beads[b], .04, 'silver')
    for p, r, mat in zip(beads, (.17, .23, .2, .23, .19), ('mint', 'cream', 'coral', 'lapis', 'mint')):
        s.ball(p, r, mat)
        s.ring(p, r+.02, .022, 'gold', X+.4*Z)


@edition(1167, "arxiv:1106.2068", "TALLEST OF EVERY SHUFFLE",
         "Five racks of shuffled rods each light their tallest one, and a gold rod in front is measured against that row of peaks.",
         -20, 24, "ice")
def tallest_of_every_shuffle(s):
    s.box(-1.62*Z, (5.7, 2.9, .2), 'ink', edge=.07)
    racks = ((.7, 1.28, .5, .92), (1.44, .62, .98, .44), (.52, .86, 1.12, .7), (.94, .5, .68, 1.52), (.6, 1.2, .82, .46))
    peaks = []
    for i, rods in enumerate(racks):
        x = -2.12 + 1.06*i
        s.box(x*X + .55*Y - 1.42*Z, (.88, .5, .22), 'carbon', edge=.045)
        for j, h in enumerate(rods):
            foot = (x-.3+.2*j)*X + .55*Y - 1.32*Z
            top = h == max(rods)
            s.bar(foot, foot + h*Z, .062 if top else .05, 'ice' if top else 'lapis')
            if top:
                s.ball(foot + (h+.04)*Z, .125, 'star')
                peaks.append(foot + (h+.04)*Z)
    s.chain([p-.02*Y for p in peaks], .022, 'silver')
    foot = .1*X - .78*Y - 1.5*Z
    s.disc(foot + .06*Z, .42, .16, 'brass')
    s.bar(foot, foot + 2.62*Z, .09, 'gold')
    s.ball(foot + 2.68*Z, .19, 'gold')
    level = max(p[2] for p in peaks)
    s.bar(-2.55*X - .78*Y + level*Z, 2.55*X - .78*Y + level*Z, .03, 'coral')
    for x in (-2.55, 2.55):
        s.bar(x*X - .78*Y - 1.5*Z, x*X - .78*Y + level*Z, .045, 'bronze')
        s.ball(x*X - .78*Y + level*Z, .085, 'coral')


@edition(1168, "doi:10.2202/1544-6115.1585", "ONE BEAD ABOVE ZERO",
         "Glass columns sink step by step toward a gold zero line, and the last one still holds a single coral bead.",
         17, 20, "coral")
def one_bead_above_zero(s):
    s.box(-1.52*Z, (5.8, 2.0, .2), 'ink', edge=.07)
    s.box(-.62*Y - 1.36*Z, (5.5, .13, .13), 'gold', edge=.03)
    for i, count in enumerate((9, 6, 4, 3, 2)):
        x = -2.3 + .86*i
        s.disc(x*X + .12*Y - 1.37*Z, .36, .1, 'silver')
        for k in range(count):
            s.disc(x*X + .12*Y + (-1.2 + .29*k)*Z, .27, .24, 'ice' if k % 2 else 'lapis')
        s.ring(x*X + .12*Y + (-1.2 + .29*count - .15)*Z, .27, .028, 'gold')
    at = 2.02*X + .12*Y
    s.disc(at - 1.37*Z, .36, .1, 'silver')
    s.ball(at - 1.12*Z, .21, 'coral')
    s.ring(at - 1.12*Z, .4, .035, 'ember', Y)
    s.bar(at + .1*Z, at - .56*Z, .035, 'star')
    for d in (-1, 1):
        s.bar(at - .58*Z, at + d*.15*X - .38*Z, .035, 'star')
    s.ball(at + .14*Z, .07, 'star')

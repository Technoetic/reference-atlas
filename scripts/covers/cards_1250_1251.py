"""Ontology workflow automation and SHACL shape generation."""
from math import cos, pi, sin

from covers import O, X, Y, Z, edition, unit


@edition(1250, "doi:10.1186/s12859-019-3002-3", "THE ONTOLOGY WORKBENCH",
         "A brass workbench carries a branching tree of labelled spheres through a conveyor gate.",
         15, 24, "lapis")
def robot_workbench(s):
    s.box(-.35*Z, (5.4, 3.0, .34), 'ink', edge=.15)
    s.bar(-2.4*X-.2*Z, 2.4*X-.2*Z, .09, 'silver')
    # branching tree of spheres
    nodes = [(0, 1.55), (-1.1, .75), (1.1, .75), (-1.7, -.05), (-.5, -.05), (.5, -.05), (1.7, -.05)]
    for (x1, z1), (x2, z2) in [((0,1.55),(-1.1,.75)), ((0,1.55),(1.1,.75)),
                              ((-1.1,.75),(-1.7,-.05)), ((-1.1,.75),(-.5,-.05)),
                              ((1.1,.75),(.5,-.05)), ((1.1,.75),(1.7,-.05))]:
        s.bar(x1*X+z1*Z, x2*X+z2*Z, .04, 'brass')
    for i, (x, z) in enumerate(nodes):
        s.ball(x*X+z*Z, .3 if i == 0 else .22, 'gold' if i == 0 else 'jade')
    # conveyor gate
    for dx in (-2.3, 2.3):
        s.bar(dx*X-.7*Z, dx*X+1.9*Z, .06, 'coral')
    s.bar(-2.3*X+1.9*Z, 2.3*X+1.9*Z, .06, 'coral')


@edition(1251, "doi:10.1007/978-3-030-49461-2_29", "SHAPES FROM A TREE",
         "A porcelain tree sheds geometric shape tiles that land in a ruled tray.",
         -16, 22, "violet")
def astrea_shapes(s):
    s.box(-.35*Z, (5.2, 3.1, .34), 'bone', edge=.14)
    s.bar(-1.4*X-1.0*Z, -1.4*X+.9*Z, .11, 'bronze')
    for a in (-.7, -.25, .25, .7):
        s.bar(-1.4*X+.5*Z, (-1.4+1.3*sin(a))*X+(.5+1.1*cos(a))*Z, .05, 'bronze')
        s.ball((-1.4+1.45*sin(a))*X+(.6+1.2*cos(a))*Z, .24, 'jade')
    # falling shape tiles
    for i, (x, z, colour) in enumerate(((-.1, .9, 'coral'), (.7, .35, 'gold'), (1.5, .8, 'lapis'))):
        s.box(x*X+z*Z, (.55, .12, .55), colour, (0, 0, 20*i), .05)
    # ruled tray
    s.box(.7*X-1.05*Z, (3.0, 1.1, .16), 'ink', edge=.05)
    for i in range(4):
        s.box((-.55+.85*i)*X-1.05*Z, (.06, .9, .2), 'silver')

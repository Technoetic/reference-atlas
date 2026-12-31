"""Barcode identifiers, audit exchange, SPC limits and permutation blocks."""
from math import cos, pi, sin

from covers import O, X, Y, Z, edition, unit


@edition(1244, "iso:15424", "THE NAME BEFORE THE NUMBER",
         "A brass nameplate of three raised glyphs stands before a row of black barcode bars.",
         18, 24, "lapis")
def aim_nameplate(s):
    s.box(-.3*Z, (5.4, 3.0, .35), 'ink', edge=.15)
    # nameplate with three glyph blocks
    s.box(-1.7*X+.55*Z, (1.7, .5, 1.5), 'brass', edge=.1)
    for i, h in enumerate((.9, .55, .75)):
        s.box((-2.15+.45*i)*X-.28*Y+.55*Z, (.26, .08, h), 'ink')
    # barcode bars of varying width
    x = -.55
    for w in (.12, .3, .12, .45, .18, .12, .6, .15, .3, .12, .42):
        s.box((x+w/2)*X+.55*Z, (w, .42, 1.9), 'bone')
        x += w + .14
    s.ring(-1.7*X+1.75*Z, .34, .045, 'gold')


@edition(1245, "url:https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html",
         "FINDINGS IN ENVELOPES",
         "Three sealed envelopes carry coloured finding pins above a ruled audit ledger.",
         -14, 20, "jade")
def sarif_envelopes(s):
    s.box(-.35*Z, (5.2, 3.2, .34), 'bone', edge=.14)
    for i in range(5):
        s.box((i-2)*.95*X-.2*Z, (.07, 2.6, .05), 'silver')
    for i, colour in enumerate(('coral', 'gold', 'mint')):
        p = (i-1)*1.55*X + .45*Z
        s.box(p, (1.3, .85, .95), colour, (0, 0, (i-1)*7), .08)
        s.disc(p+.55*Z, .17, .1, 'ink', Z)
        s.bar(p-.5*X+.2*Z, p+.5*X+.2*Z, .035, 'ink')


@edition(1246, "iso:7870-4", "THE CLIMBING SUM",
         "A staircase of small steps climbs toward a red decision line on a dark chart.",
         16, 26, "violet")
def cusum_stairs(s):
    s.box(-.3*Z, (5.4, 3.1, .34), 'ink', edge=.15)
    for i in range(9):
        h = .18 + .16*i*i/9
        s.box((-2.1+.52*i)*X+(-.9+h/2)*Z, (.44, .7, h), 'jade' if i < 7 else 'coral', edge=.04)
    s.bar(-2.4*X+1.05*Z, 2.4*X+1.05*Z, .045, 'coral')
    s.ring(2.05*X+1.05*Z, .3, .04, 'gold')


@edition(1247, "iso:22514-2", "THE CROOKED BELL",
         "A skewed bell of stacked discs leans between two percentile gate posts.",
         -18, 22, "ember")
def percentile_bell(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    for i in range(13):
        t = i/12
        h = .25 + 2.1*(sin(pi*(.15+.7*t))**2)*(0.55+0.45*t)
        s.box((-2.2+4.4*t)*X+(-1.0+h/2)*Z, (.3, .8, h), 'ember' if t > .75 else 'gold', edge=.03)
    for gx in (-1.55, 1.95):
        s.bar(gx*X-1.0*Z, gx*X+1.5*Z, .05, 'silver')
        s.disc(gx*X+1.62*Z, .16, .09, 'silver', Z)


@edition(1248, "doi:10.1016/j.neuroimage.2015.05.092", "BLOCKS KEEP THEIR SHAPE",
         "Coloured blocks shuffle only inside three fenced pens on a porcelain board.",
         20, 30, "mint")
def permutation_blocks(s):
    s.box(-.3*Z, (5.6, 3.4, .34), 'bone', edge=.15)
    colours = ('coral', 'gold', 'lapis')
    for pen in range(3):
        cx = (pen-1)*1.75*X
        for dx, dy in ((-0.78, 0), (0.78, 0)):
            s.bar(cx+dx*X-1.25*Y, cx+dx*X+1.25*Y, .04, 'silver')
        for i in range(4):
            a = pi/2*i + pen*.6
            p = cx + .42*cos(a)*X + .75*sin(a)*Y + .3*Z
            s.box(p, (.5, .5, .5), colours[(pen+i) % 3], (0, 0, 18*i), .06)


@edition(1249, "url:https://fsl.fmrib.ox.ac.uk/fsl/docs/statistics/palm/exchangeability_blocks.html",
         "THE FENCED EXCHANGE",
         "Two tokens trade places on curved rails inside a single fenced yard.",
         -12, 18, "bronze")
def fenced_exchange(s):
    s.box(-.3*Z, (5.2, 3.2, .34), 'jade', edge=.15)
    for dx in (-2.2, 2.2):
        s.bar(dx*X-1.3*Y, dx*X+1.3*Y, .045, 'silver')
    for dy in (-1.3, 1.3):
        s.bar(-2.2*X+dy*Y, 2.2*X+dy*Y, .045, 'silver')
    for d, colour in ((-1, 'coral'), (1, 'gold')):
        def track(t, d=d):
            return 1.5*cos(pi*t)*X + sin(pi*t)*(.45*d*Y + (1.1+.3*d)*Z) + .1*Z
        s.curve(track, .04, 'silver')
        s.disc(track(.5-.18*d), .34, .16, colour, Z)

"""Semantic Checker v0.71.0: conversion loss, SQL intent, floating-point oracle, allocation and identity checks."""
from math import cos, pi, sin

from covers import O, TAU, X, Y, Z, edition, orbit


@edition(1365, "github:linkml/linkml", "NAMED CONVERSION LOSSES",
         "A jade model block passes through a brass converter gate while three coral loss tags hang beside it, named instead of dropped.",
         24, 26, "jade")
def named_conversion_losses(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.box(-1.7*X + .42*Z, (1.25, 1.7, 1.5), 'jade', edge=.09)
    s.ring(0.0*X + .42*Z, .78, .11, 'brass', X)
    s.box(1.7*X + .42*Z, (1.25, 1.7, 1.5), 'lapis', edge=.09)
    s.bar(-1.05*X + .42*Z, 1.05*X + .42*Z, .055, 'silver')
    for i, z in enumerate((1.05, .55, .05)):
        s.box(.95*X - 1.05*Y + z*Z, (.62, .1, .34), 'coral', edge=.03)
        s.ball(.62*X - 1.12*Y + z*Z, .075, 'gold')


@edition(1366, "arxiv:2612.38209", "INTENT GUARD RAILS",
         "Silver query rails run between two guard posts while a gold intent peg checks each crossing bar.",
         -23, 25, "lapis")
def intent_guard_rails(s):
    s.box(-.58*Z, (5.5, 2.9, .34), 'ink', edge=.14)
    for sy in (-.62, .62):
        s.bar(-2.3*X + sy*Y + .3*Z, 2.3*X + sy*Y + .3*Z, .06, 'silver')
    for x in (-1.5, -.5, .5, 1.5):
        s.bar(x*X - .62*Y + .3*Z, x*X + .62*Y + .3*Z, .05, 'bronze')
        s.ball(x*X + .52*Z, .13, 'gold' if x == .5 else 'mint')
    for sx in (-2.05, 2.05):
        s.box(sx*X + .55*Z, (.34, .5, 1.5), 'lapis', edge=.05)
        s.ball(sx*X + 1.42*Z, .16, 'star')


@edition(1367, "github:zuhalsicim/sql-rewrite-scorecard", "REWRITE SCORECARD TILES",
         "Seven scorecard tiles stand in a row, five mint and two coral, under a silver rewrite arrow.",
         21, 27, "mint")
def rewrite_scorecard_tiles(s):
    s.box(-.56*Z, (5.6, 2.7, .34), 'ink', edge=.14)
    for i in range(7):
        x = -2.1 + i*.7
        s.box(x*X + .38*Z, (.52, .34, 1.15), 'coral' if i in (2, 5) else 'mint', edge=.05)
        s.ball(x*X + 1.08*Z, .09, 'cream')
    s.curve(lambda t: (t - .5)*4.6*X + (.55*Y) + (1.35 + .45*sin(pi*t))*Z, .06, 'silver')
    s.ball(2.3*X + .55*Y + 1.35*Z, .17, 'gold')


@edition(1368, "arxiv:2609.00381", "CONDITIONED ERROR BAND",
         "A violet aggregate curve runs inside a widening amber error band judged against a gold exact line.",
         -26, 24, "violet")
def conditioned_error_band(s):
    s.box(-.6*Z, (5.5, 2.8, .34), 'ink', edge=.14)
    s.curve(lambda t: (t - .5)*4.7*X + (.3 + .9*t)*Z, .045, 'gold')
    s.curve(lambda t: (t - .5)*4.7*X + (.3 + .9*t + .12 + .55*t*t)*Z, .07, 'ember')
    s.curve(lambda t: (t - .5)*4.7*X + (.3 + .9*t - .12 - .55*t*t)*Z, .07, 'ember')
    s.curve(lambda t: (t - .5)*4.7*X + (.3 + .9*t + .3*sin(3*pi*t)*t)*Z, .075, 'violet')
    for t in (.15, .45, .75, .95):
        s.ball((t - .5)*4.7*X + (.3 + .9*t)*Z, .11, 'cream')


@edition(1369, "doi:10.21203/rs.3.rs-12241056/v1", "ALLOCATION SWAP PRINT",
         "Two gold token stacks trade places along crossing silver arcs while their total height stays level.",
         25, 23, "ember")
def allocation_swap_fingerprint(s):
    s.box(-.56*Z, (5.4, 2.9, .34), 'ink', edge=.14)
    for sx, heights in ((-1.45, (.5, .85, 1.2)), (1.45, (1.2, .85, .5))):
        for z in heights:
            s.disc(sx*X + z*Z, .52, .24, 'gold')
    s.curve(lambda t: (t - .5)*2.9*X - .75*Y + (1.55 + .5*sin(pi*t))*Z, .055, 'silver')
    s.curve(lambda t: (.5 - t)*2.9*X + .75*Y + (1.55 + .5*sin(pi*t))*Z, .055, 'silver')
    s.bar(-2.2*X + 1.62*Z, 2.2*X + 1.62*Z, .035, 'mint')
    s.ball(-1.45*X + 1.62*Z, .1, 'star')
    s.ball(1.45*X + 1.62*Z, .1, 'star')

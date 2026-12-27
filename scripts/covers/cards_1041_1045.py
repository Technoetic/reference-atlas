"""Card scenes #1041 through #1045: declared boundaries, remindability, and silence scored."""
from math import cos, pi, sin

import numpy as np

from covers import X, Y, Z, edition, orbit
from covers.shapes import flow, heading


# ---- #1041 ----------------------------------------------------------------

@edition(1041, "arxiv:2503.18666", "THREE GATES ONE WALL",
         "A coral path meets three declared gates in order, deny, ask, then allow, before a closed default wall.",
         20, 17, "coral")
def three_gates_one_wall(s):
    s.box(-1.55*Z, (5.2, 2.0, .22), 'ink', edge=.06)
    s.bar(-2.45*X - .55*Y - 1.05*Z, 2.45*X - .55*Y - 1.05*Z, .06, 'coral')
    gates = [(-1.55, 'red', 1.9), (-.15, 'ember', 1.45), (1.25, 'jade', 1.0)]
    for x, mat, h in gates:
        for side in (-1, 1):
            s.bar(x*X + side*.42*Y - 1.35*Z, x*X + side*.42*Y + (h - 1.35)*Z, .07, mat)
        s.bar(x*X - .42*Y + (h - 1.35)*Z, x*X + .42*Y + (h - 1.35)*Z, .07, mat)
        s.ball(x*X + (h - 1.2)*Z, .11, 'gold')
    # The default wall behind the gates: closed unless a rule opens it.
    s.box(2.25*X + .1*Z, (.22, 1.7, 2.9), 'carbon', edge=.05)
    for z in (-.85, -.2, .45, 1.1):
        s.bar(2.1*X - .8*Y + z*Z, 2.1*X + .8*Y + z*Z, .035, 'silver')
    s.ball(-2.35*X - .55*Y - .8*Z, .16, 'ember')


# ---- #1042 ----------------------------------------------------------------

@edition(1042, "arxiv:2610.22671", "ONE THREAD FROM THE STACKS",
         "Tall memory shelves hold many dim beads while one golden thread leaves the stacks through a narrow timing gate.",
         -18, 20, "violet")
def one_thread_from_the_stacks(s):
    s.box(-1.6*Z, (5.2, 2.1, .22), 'ink', edge=.06)
    for shelf_x in (-1.95, -1.15, -.35):
        s.box(shelf_x*X + .35*Y - .1*Z, (.55, .5, 2.9), 'lapis', edge=.04)
        for row in range(5):
            for col in (-.14, .14):
                mat = 'violet' if (row + int(shelf_x*10)) % 3 else 'ice'
                s.ball((shelf_x + col)*X + .05*Y + (-1.15 + row*.55)*Z, .09, mat)
    thread = flow([-.35*X + .05*Y + .5*Z, .45*X - .25*Y + .75*Z,
                   1.15*X - .45*Y + .35*Z, 2.3*X - .55*Y + .8*Z])
    s.tube(thread, .05, 'gold', 14, Y)
    s.ball(2.3*X - .55*Y + .8*Z, .15, 'ember')
    # The remindability gate the thread must pass: open, unresolved, not a repeat.
    for side in (-1, 1):
        s.bar(1.15*X + side*.38*Y - 1.35*Z, 1.15*X + side*.38*Y + 1.15*Z, .06, 'brass')
    s.bar(1.15*X - .38*Y + 1.15*Z, 1.15*X + .38*Y + 1.15*Z, .06, 'brass')
    for r in (.42, .62):
        s.ring(1.15*X - .45*Y + .35*Z, r, .025, 'silver', X)


# ---- #1043 ----------------------------------------------------------------

@edition(1043, "arxiv:2410.12361", "SILENCE GETS A TRAY",
         "Three scoring trays labelled by height hold accepted, rejected and reject-all events, the silent tray fullest.",
         16, 22, "jade")
def silence_gets_a_tray(s):
    s.box(-1.6*Z, (5.2, 2.0, .22), 'ink', edge=.06)
    trays = [(-1.6, 'jade', 3), (0.0, 'ember', 5), (1.6, 'lapis', 9)]
    for x, mat, count in trays:
        s.disc(x*X - .35*Y - 1.3*Z, .62, .16, mat)
        s.ring(x*X - .35*Y - 1.16*Z, .62, .045, 'brass')
        s.bar(x*X + .55*Y - 1.4*Z, x*X + .55*Y + (-.15 + count*.11)*Z, .05, mat)
        s.ball(x*X + .55*Y + (-.02 + count*.11)*Z, .1, 'gold')
        for i, p in enumerate(orbit(count, .36)):
            s.ball(x*X - .35*Y + p - .95*Z + (i % 3)*.16*Z, .11, mat)
    # One event arc landing in the silent tray instead of speaking.
    arc = flow([-2.3*X - .35*Y + 1.35*Z, -.6*X - .5*Y + 1.85*Z, 1.6*X - .35*Y - .55*Z])
    s.tube(arc, .04, 'silver', 12, Y)
    s.ball(-2.3*X - .35*Y + 1.35*Z, .13, 'star')


# ---- #1044 ----------------------------------------------------------------

@edition(1044, "github:xiaowu0162/longmemeval", "NEEDLES IN A LONG YEAR",
         "A long timeline of pale session beads carries a few golden needles and one empty ring where the answer is withheld.",
         -14, 18, "ice")
def needles_in_a_long_year(s):
    s.box(-1.55*Z, (5.4, 1.9, .22), 'ink', edge=.06)
    t = np.linspace(-2.45, 2.45, 160)
    wave = np.stack([t, .45*np.sin(1.7*t), -.55 + .3*np.sin(2.3*t + .5)], 1)
    s.tube(wave, .035, 'silver', 10, Z)
    needles = {-1.7, -.45, .85}
    for i, x in enumerate(np.linspace(-2.45, 2.45, 41)):
        y, z = .45*sin(1.7*x), -.55 + .3*sin(2.3*x + .5)
        near = min(needles, key=lambda n: abs(n - x))
        if abs(near - x) < .07:
            s.bar(x*X + y*Y + z*Z, x*X + y*Y + (z + 1.15)*Z, .04, 'gold')
            s.ball(x*X + y*Y + (z + 1.3)*Z, .13, 'ember')
        else:
            s.ball(x*X + y*Y + z*Z, .075, 'ice' if i % 2 else 'bone')
    # Abstention: an empty ring above the timeline, nothing claimed.
    s.ring(1.95*X + .15*Y + .75*Z, .42, .05, 'violet', Y)
    s.bar(1.95*X + .15*Y - .35*Z, 1.95*X + .15*Y + .3*Z, .04, 'violet')


# ---- #1045 ----------------------------------------------------------------

@edition(1045, "url:https://youtube.com/watch?v=E-gf_s1dJ-c", "TWO CHAIRS ONE LEDGER",
         "Two studio chairs face each other across a ledger of sent notices, one speech arc bright and the other muted.",
         22, 15, "ember")
def two_chairs_one_ledger(s):
    s.box(-1.6*Z, (5.2, 2.1, .22), 'ink', edge=.06)
    for x, mat, facing in ((-1.7, 'ember', 1), (1.7, 'lapis', -1)):
        s.box(x*X - .2*Y - .95*Z, (.85, .9, .18), mat, edge=.05)
        s.box((x - facing*.42)*X - .2*Y - .1*Z, (.16, .9, 1.6), mat, edge=.05)
        for dy in (-.32, .32):
            s.bar(x*X + (-.2 + dy)*Y - 1.45*Z, x*X + (-.2 + dy)*Y - .95*Z, .05, 'bronze')
        s.ball(x*X - .2*Y + .35*Z, .2, 'cream')
    # The ledger between them: rows of notices already sent.
    s.box(-.55*Y - 1.15*Z, (1.5, .75, .16), 'bone', edge=.04)
    for i in range(4):
        s.bar(-.55*X + (-.8 + i*.17)*Y - 1.02*Z, .5*X + (-.8 + i*.17)*Y - 1.02*Z, .028, 'ink')
    s.ball(.62*X - .3*Y - .95*Z, .09, 'red')
    # One bright speech arc, one muted arc that stops short.
    bright = flow([-1.45*X - .2*Y + .75*Z, -.5*X - .45*Y + 1.5*Z, .9*X - .3*Y + 1.15*Z])
    s.tube(bright, .045, 'gold', 12, Y)
    muted = flow([1.45*X - .2*Y + .75*Z, .95*X - .1*Y + 1.05*Z])
    s.tube(muted, .04, 'silver', 12, Y)
    s.ball(.9*X - .3*Y + 1.15*Z, .11, 'ember')

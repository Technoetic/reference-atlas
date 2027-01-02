"""Offline status lists, witness quorums, SD-JWT binding, Arrhenius MKT, drift gating and conservation."""
from math import cos, pi, sin

import numpy as np

from covers import O, TAU, X, Y, Z, edition, orbit


@edition(1327, "url:https://w3.org/tr/vc-bitstring-status-list", "PUNCHED BIT RIBBON",
         "A coiled brass bit ribbon carries raised jade pins and three punched coral slots across an ink anvil.",
         23, 27, "jade")
def punched_bit_ribbon(s):
    s.box(-.52*Z, (5.4, 2.7, .38), 'ink', edge=.14)
    s.box(-.16*Z, (4.8, 1.35, .18), 'brass', edge=.06)
    for i in range(10):
        x = (i - 4.5) * .44
        if i in (2, 5, 8):
            s.disc(x*X + .06*Z, .14, .16, 'coral', hole=.07)
            s.ball(x*X + .28*Z, .09, 'ember')
        else:
            s.disc(x*X + .12*Z, .13, .28, 'jade')
            s.ball(x*X + .3*Z, .08, 'mint')
    s.ring(-2.15*X + .52*Z, .52, .06, 'gold', Y)
    s.ring(2.15*X + .52*Z, .52, .06, 'silver', Y)


@edition(1328, "url:https://w3.org/tr/vc-data-model-2.0", "TWIN SEAL FOLIO",
         "Two hinged cream tablets sit inside a lapis frame linked by twin brass clasp rings.",
         -22, 26, "lapis")
def twin_seal_folio(s):
    s.box(-.46*Z, (5.1, 3.2, .34), 'ink', edge=.15)
    for sign, accent in ((-1, 'gold'), (1, 'jade')):
        p = sign*1.25*X + .08*Z
        s.box(p, (2.15, 2.45, .36), 'lapis', edge=.09)
        s.box(p + .18*Z, (1.72, 1.98, .18), 'cream', edge=.05)
        s.disc(p + .34*Z - .45*Y, .32, .12, accent)
        for dy in (.18, .52):
            s.bar(p - .58*X + dy*Y + .32*Z, p + .58*X + dy*Y + .32*Z, .042, 'bronze')
    for dy in (-.62, .62):
        s.ring(dy*Y + .24*Z, .36, .065, 'brass', Y)


@edition(1329, "github:digitalbazaar/vc-bitstring-status-list", "COMPRESSED BIT DRUM",
         "A fluted silver cylinder feeds a dense spool of gold and mint beads into a narrow brass die.",
         28, 22, "mint")
def compressed_bit_drum(s):
    s.box(-.62*Z, (5.3, 2.6, .34), 'ink', edge=.14)
    s.disc(-1.25*X + .38*Z, .96, 1.55, 'silver', X)
    for k in range(6):
        s.ring((-1.88 + k*.25)*X + .38*Z, .99, .04, 'bronze', X)
    s.bar(-.48*X + .38*Z, .72*X + .38*Z, .28, 'brass')
    s.box(1.38*X + .38*Z, (1.15, 1.42, 1.15), 'bronze', edge=.11)
    s.disc(1.96*X + .38*Z, .38, .22, 'gold', X, hole=.16)
    for i, p in enumerate(orbit(8, .55, X)):
        s.ball(-1.25*X + .38*Z + p*1.85, .12, 'mint' if i % 2 == 0 else 'gold')
    for k in range(4):
        s.ball((2.2 + k*.3)*X + .38*Z, .1, 'mint' if k != 2 else 'coral')


@edition(1330, "doi:10.21203/rs.3.rs-11293635/v1", "THE THINNING HERD",
         "An outer ring of cream counters shrinks over three stepped arcs until one coral bead stands alone.",
         -19, 31, "coral")
def thinning_herd(s):
    s.disc(-.54*Z, 2.45, .3, 'ink')
    for radius, z, count, mat in ((2.05, -.15, 14, 'cream'), (1.32, .32, 7, 'ice'), (.64, .78, 3, 'brass')):
        s.ring(z*Z, radius, .045, 'bronze')
        for p in orbit(count, radius, offset=z):
            s.ball(p + (z + .16)*Z, .14, mat)
    s.disc(1.24*Z, .34, .22, 'lapis')
    s.ball(1.56*Z, .24, 'coral')
    s.ring(1.56*Z, .42, .035, 'ember', Y)


@edition(1331, "arxiv:2612.38116", "STALE SEAL ALARM",
         "A tilted bronze hourglass stands over a severed red wax disc while a brass bezel ticks past zero.",
         17, 25, "ember")
def stale_seal_alarm(s):
    s.box(-.58*Z, (5.0, 2.9, .34), 'ink', edge=.14)
    # Left severed wax seal
    for sign in (-1, 1):
        s.box((-1.32 + sign*.28)*X + .02*Z, (.44, 1.25, .28), 'red', edge=.06)
    s.bar(-1.32*X - .72*Y + .24*Z, -1.32*X + .72*Y + .24*Z, .045, 'ember')
    # Right hourglass + ticking bezel
    cx = 1.15*X
    s.disc(cx - .32*Z, .88, .18, 'bronze')
    s.disc(cx + 1.56*Z, .88, .18, 'bronze')
    for p in orbit(3, .68):
        s.bar(cx + p - .24*Z, cx + p + 1.48*Z, .05, 'brass')
    s.disc(cx + .15*Z, .56, .52, 'ice')
    s.disc(cx + 1.08*Z, .56, .52, 'ice')
    s.ball(cx + .62*Z, .18, 'gold')
    s.ticks(cx + 1.66*Z, .72, 12, Z, .12, 'coral')


@edition(1332, "github:transparency-dev/witness", "QUORUM WITNESS RING",
         "Five orbiting brass beacons cast matching gold pins onto a shared central lapis tablet.",
         26, 29, "gold")
def quorum_witness_ring(s):
    s.disc(-.52*Z, 2.48, .28, 'ink')
    s.disc(-.12*Z, .96, .46, 'lapis')
    s.ring(.18*Z, .82, .055, 'gold')
    s.ball(.32*Z, .24, 'star')
    for i, p in enumerate(orbit(5, 1.88, offset=.3)):
        s.disc(p + .12*Z, .36, .78, 'brass')
        s.ball(p + .66*Z, .18, 'mint' if i < 4 else 'coral')
        s.bar(p + .54*Z, p*.44 + .2*Z, .048, 'gold' if i < 4 else 'bronze')
    s.ring(.1*Z, 1.88, .035, 'silver')


@edition(1333, "github:transparency-dev/tessera", "TILED APPEND LEDGER",
         "Stepped mosaic tiles of jade and silver climb an ascending terrace anchored by bronze corner posts.",
         -27, 24, "jade")
def tiled_append_ledger(s):
    s.box(-.56*Z, (5.2, 3.1, .34), 'ink', edge=.14)
    for row in range(3):
        for col in range(4):
            x = (col - 1.5) * 1.08
            y = (row - 1.0) * .88
            h = .3 + row*.34 + col*.12
            mat = 'jade' if (row + col) % 2 == 0 else 'silver'
            s.box(x*X + y*Y + (-.35 + h/2)*Z, (.92, .74, h), mat, edge=.05)
            s.ball(x*X + y*Y + (-.35 + h + .11)*Z, .08, 'gold' if row == 2 else 'cream')
    for sx in (-2.32, 2.32):
        for sy in (-1.28, 1.28):
            s.bar(sx*X + sy*Y - .4*Z, sx*X + sy*Y + 1.32*Z, .075, 'bronze')


@edition(1334, "url:https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc", "HOLDER KEY CLASP",
         "A split ivory array tray reveals two lit tiles while a gold key clasp locks the front edge.",
         21, 26, "cream")
def holder_key_clasp(s):
    s.box(-.5*Z, (5.2, 3.0, .36), 'ink', edge=.15)
    s.box(.02*Z, (4.4, 2.1, .32), 'bronze', edge=.09)
    for i in range(4):
        x = (i - 1.5) * 1.02
        lit = i in (0, 2)
        s.box(x*X + .3*Z, (.82, 1.48, .28), 'cream' if lit else 'carbon', edge=.06)
        if lit:
            s.ball(x*X + .54*Z, .14, 'mint')
        else:
            s.ring(x*X + .48*Z, .24, .04, 'silver')
    # Holder key clasp in front
    s.bar(-1.2*X - 1.12*Y + .18*Z, 1.2*X - 1.12*Y + .18*Z, .09, 'gold')
    s.ring(-1.35*X - 1.12*Y + .18*Z, .32, .08, 'gold', Z)
    s.box(1.1*X - 1.12*Y + .18*Z, (.44, .34, .44), 'lapis', edge=.06)


@edition(1335, "doi:10.1002/jps.2600600629", "KINETIC CURVE THERMOMETER",
         "A sweeping ember arc rises above an ice thermal scale marked with graduated silver rings.",
         -24, 21, "ember")
def kinetic_curve_thermometer(s):
    s.box(-.64*Z, (5.4, 2.6, .34), 'ink', edge=.14)
    # Horizontal thermal bar
    s.disc(-.15*Z, .24, 4.4, 'ice', X)
    for i in range(9):
        x = (i - 4) * .5
        s.ring(x*X - .15*Z, .3, .036 if i % 2 else .06, 'silver', X)
    # Exponential Arrhenius arc rising over the scale
    s.curve(lambda t: (t - .5)*4.4*X + (.15 + 1.55*(t**2.4))*Z + .25*sin(pi*t)*Y, .085, 'ember')
    for t in (.15, .45, .72, .94):
        p = (t - .5)*4.4*X + (.15 + 1.55*(t**2.4))*Z + .25*sin(pi*t)*Y
        s.ball(p, .14, 'gold' if t < .8 else 'red')


@edition(1336, "url:https://www.usp.org/health-quality-safety/usp-general-chapter-1079-2", "EXCURSION BUDGET GAUGE",
         "A tall translucent ice column holds two glowing coral excursion bands below a brass ceiling stop.",
         18, 22, "ice")
def excursion_budget_gauge(s):
    s.disc(-.7*Z, 1.85, .3, 'ink')
    s.disc(.45*Z, .72, 2.1, 'ice')
    s.disc(.12*Z, .75, .26, 'coral')
    s.disc(.96*Z, .75, .32, 'ember')
    s.ring(1.48*Z, .94, .09, 'brass')
    for p in orbit(4, .92):
        s.bar(p - .55*Z, p + 1.65*Z, .048, 'silver')
    s.disc(1.72*Z, .98, .18, 'bronze')
    s.ball(1.98*Z, .2, 'gold')


@edition(1337, "arxiv:2612.41248", "THE SATELLITE HANDOFF",
         "Two orbital tracks cross an elevated brass meridian where a jade arc steps down to a coral path.",
         -28, 23, "violet")
def satellite_handoff(s):
    s.box(-.64*Z, (5.5, 2.8, .34), 'ink', edge=.14)
    # Central meridian switch gate
    s.ring(.48*Z, 1.24, .075, 'brass', X)
    s.curve(lambda t: (-2.4 + 2.4*t)*X + (.82 + .26*sin(pi*t))*Z - .35*Y, .08, 'jade')
    s.curve(lambda t: (2.4*t)*X + (.28 + .26*sin(pi*t))*Z + .35*Y, .08, 'coral')
    # Step discontinuity vertical connector
    s.bar(-.35*Y + .82*Z, .35*Y + .28*Z, .055, 'ember')
    s.ball(-2.2*X - .35*Y + .88*Z, .19, 'mint')
    s.ball(2.2*X + .35*Y + .34*Z, .19, 'rose')
    s.ball(.48*Z, .16, 'gold')


@edition(1338, "arxiv:2509.13010", "DRIFTING CALIBRATION ARC",
         "A curved silver baseline separates gently from a rose drift curve bridged by four bronze calipers.",
         24, 24, "rose")
def drifting_calibration_arc(s):
    s.box(-.6*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    base = lambda t: (t - .5)*4.6*X + (.35 + .4*sin(pi*t))*Z - .45*Y
    drift = lambda t: (t - .5)*4.6*X + (.35 + .4*sin(pi*t) + .95*t)*Z + .45*Y
    s.curve(base, .075, 'silver')
    s.curve(drift, .075, 'rose')
    for t in (.15, .4, .65, .88):
        a, b = base(t), drift(t)
        s.bar(a, b, .042, 'bronze')
        s.ball(a, .11, 'ice')
        s.ball(b, .12, 'coral')


@edition(1339, "arxiv:2204.03091", "THE QUALITY VETO GATE",
         "A twin-channel stream passes beneath a raised violet veto shutter that diverts flagged ember beads.",
         -20, 27, "violet")
def quality_veto_gate(s):
    s.box(-.54*Z, (5.4, 3.0, .34), 'ink', edge=.14)
    # Main clean channel
    s.bar(-2.3*X - .55*Y + .06*Z, 2.3*X - .55*Y + .06*Z, .085, 'jade')
    # Auxiliary quality veto channel
    s.bar(-2.3*X + .65*Y + .06*Z, 2.3*X + .65*Y + .06*Z, .07, 'violet')
    # Raised shutter frame
    for sy in (-1.05, 1.05):
        s.bar(sy*Y - .38*Z, sy*Y + 1.38*Z, .08, 'brass')
    s.box(.92*Z, (.22, 2.25, .64), 'violet', edge=.06)
    for x in (-1.75, -.9, .95, 1.8):
        s.ball(x*X - .55*Y + .24*Z, .14, 'mint')
    for x in (-1.4, -.55, .65):
        s.ball(x*X + .65*Y + .24*Z, .14, 'ember')


@edition(1340, "arxiv:2112.05698", "OUTLIER FILTER SIEVE",
         "Three rogue coral spheres catch on a tiered brass screen while clean mint beads settle beneath.",
         29, 28, "mint")
def outlier_filter_sieve(s):
    s.disc(-.66*Z, 2.05, .28, 'ink')
    # Upper brass sieve ring + crossbars
    s.ring(.62*Z, 1.48, .085, 'brass')
    for offset in (-.9, -.45, 0, .45, .9):
        span = (max(0.1, 1.44**2 - offset**2)) ** .5
        s.bar(offset*X - span*Y + .62*Z, offset*X + span*Y + .62*Z, .032, 'bronze')
        s.bar(-span*X + offset*Y + .62*Z, span*X + offset*Y + .62*Z, .032, 'bronze')
    for p in orbit(3, 1.48):
        s.bar(p - .54*Z, p + .62*Z, .06, 'silver')
    # Caught outliers above
    for p in ((-.55, .38), (.62, .24), (.05, -.64)):
        s.ball(p[0]*X + p[1]*Y + .92*Z, .24, 'coral')
    # Clean beads settled below
    for p in orbit(7, .85):
        s.ball(p - .36*Z, .13, 'mint')
    s.ball(-.36*Z, .14, 'jade')


@edition(1341, "arxiv:2612.29853", "UNFORCED BALANCE BEAM",
         "An honest bronze scale beam tilts unfixed under an unequal load beside an untouched seal block.",
         -23, 22, "brass")
def unforced_balance_beam(s):
    s.box(-.68*Z, (5.3, 2.8, .34), 'ink', edge=.14)
    # Central fulcrum pillar
    s.disc(-.38*Z, .62, .32, 'bronze')
    s.bar(-.22*Z, 1.05*Z, .11, 'brass')
    s.ball(1.12*Z, .18, 'gold')
    # Tilted beam (unrepaired honest imbalance)
    left = -1.78*X + .68*Z
    right = 1.78*X + 1.48*Z
    s.bar(left, right, .075, 'bronze')
    # Left heavy pan
    s.bar(left, left - .72*Z, .036, 'silver')
    s.disc(left - .74*Z, .62, .12, 'brass')
    s.box(left - .46*Z, (.68, .68, .44), 'coral', edge=.06)
    # Right light pan
    s.bar(right, right - .72*Z, .036, 'silver')
    s.disc(right - .74*Z, .62, .12, 'brass')
    s.box(right - .54*Z, (.44, .44, .28), 'jade', edge=.05)
    # Untouched provenance block
    s.box(.92*Y - .26*Z, (1.15, .58, .48), 'cream', edge=.06)


@edition(1342, "arxiv:2611.33282", "PRECISION OVER FIDELITY",
         "A finely ticked gold micrometer caliper measures a wide frosted ice band of systematic drift.",
         25, 25, "ice")
def precision_over_fidelity(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    # Wide systematic uncertainty slab
    s.box(.08*Z, (2.65, 1.75, .74), 'ice', edge=.1)
    # Finely ticked gold caliper jaws
    s.bar(-2.15*X + .88*Z, 2.15*X + .88*Z, .075, 'gold')
    for x in (-1.35, 1.35):
        s.bar(x*X + .88*Z, x*X - .22*Z, .075, 'brass')
        s.ball(x*X + .88*Z, .13, 'gold')
    for i in range(17):
        x = (i - 8) * .22
        s.bar(x*X + .88*Z, x*X + (.88 + (.22 if i % 4 == 0 else .11))*Z, .022, 'cream')
    s.ball(.18*X + .48*Z, .15, 'coral')


@edition(1343, "doi:10.21203/rs.3.rs-11913967/v1", "CONSERVATION ABACUS",
         "Four parallel brass rods hold matching counts of jade, cream, silver and coral beads inside one frame.",
         -18, 28, "gold")
def conservation_abacus(s):
    s.box(-.56*Z, (5.2, 3.2, .34), 'ink', edge=.14)
    # Rectangular bronze abacus frame
    for sx in (-2.15, 2.15):
        s.bar(sx*X - 1.25*Y + .34*Z, sx*X + 1.25*Y + .34*Z, .11, 'bronze')
    for sy in (-1.25, 1.25):
        s.bar(-2.15*X + sy*Y + .34*Z, 2.15*X + sy*Y + .34*Z, .11, 'bronze')
    rows = ((-.82, 'jade', (-1.5, -1.0, -.5, 0.0, .5, 1.0)),
            (-.28, 'cream', (-1.5, -1.0, -.5)),
            (.28, 'silver', (.6, 1.1)),
            (.82, 'coral', (1.45,)))
    for y, mat, xs in rows:
        s.bar(-2.1*X + y*Y + .34*Z, 2.1*X + y*Y + .34*Z, .042, 'brass')
        for x in xs:
            s.disc(x*X + y*Y + .34*Z, .24, .22, mat, X)


@edition(1344, "doi:10.21203/rs.3.rs-11789905/v1", "COLLAPSED NAMESPACE FORK",
         "Two distinct lapis and olive conduits collide inside a single brass funnel while a red warning ring glows.",
         22, 26, "olive")
def collapsed_namespace_fork(s):
    s.box(-.58*Z, (5.4, 3.0, .34), 'ink', edge=.14)
    # Two distinct upstream conduits
    s.curve(lambda t: (-2.2 + 2.2*t)*X + (.92*(1 - t))*Y + (.35 + .22*sin(pi*t))*Z, .11, 'lapis')
    s.curve(lambda t: (-2.2 + 2.2*t)*X + (-.92*(1 - t))*Y + (.35 + .22*sin(pi*t))*Z, .11, 'olive')
    # Single merged funnel and downstream spout
    s.disc(.35*Z, .52, .68, 'brass', X, hole=.26)
    s.ring(.02*X + .35*Z, .66, .065, 'red', X)
    s.bar(.32*X + .35*Z, 2.15*X + .35*Z, .12, 'bronze')
    s.ball(-2.2*X + .92*Y + .35*Z, .22, 'ice')
    s.ball(-2.2*X - .92*Y + .35*Z, .22, 'mint')
    s.ball(2.22*X + .35*Z, .22, 'coral')

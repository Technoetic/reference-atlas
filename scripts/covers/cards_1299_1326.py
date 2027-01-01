"""Runtime mediation, attenuating delegation, multi-path guards, policy replay and API contracts."""
from math import cos, pi, sin

import numpy as np

from covers import O, TAU, X, Y, Z, edition, orbit, unit


@edition(1299, "doi:10.17487/rfc9396", "THE DETAIL STAMP",
         "A square bronze seal press divides four recessed compartments for action, place, tool and limit.",
         24, 29, "gold")
def rar_detail_stamp(s):
    s.box(-.55*Z, (4.4, 3.6, .42), 'ink', edge=.16)
    s.box(-.22*Z, (3.6, 2.8, .28), 'bronze', edge=.1)
    for i, (dx, dy, mat) in enumerate(((-0.85, 0.58, 'jade'), (0.85, 0.58, 'lapis'), (-0.85, -0.58, 'coral'), (0.85, -0.58, 'cream'))):
        s.box(dx*X + dy*Y + .06*Z, (1.42, .96, .34), mat, edge=.07)
        s.ball(dx*X + dy*Y + .32*Z, .15, 'gold' if i % 2 == 0 else 'star')
    s.disc(.95*Z, .68, .26, 'brass')
    s.bar(.22*Z, 1.65*Z, .14, 'silver')
    s.ball(1.78*Z, .32, 'gold')


@edition(1300, "doi:10.20944/preprints202612.2000.v1", "SHARED SOCKET EIGHTY",
         "Two brass plugs crowd a single lit receptacle while an empty neighbour socket waits open.",
         -21, 26, "coral")
def shared_socket_eighty(s):
    s.box(-.38*Z, (5.2, 2.9, .45), 'ink', edge=.16)
    s.disc(-.95*X + .02*Z, .78, .36, 'coral', hole=.42)
    s.ball(-.95*X + .24*Z, .24, 'ember')
    s.disc(1.45*X + .02*Z, .78, .36, 'jade', hole=.42)
    s.ring(1.45*X + .22*Z, .52, .05, 'mint')
    for sign, mat in ((-1, 'brass'), (1, 'silver')):
        p = (-.95 + sign*.55)*X + sign*.75*Y + .92*Z
        s.box(p, (.62, .82, .68), mat, edge=.09)
        s.bar(p - .32*Z, -.95*X + .26*Z + sign*.18*Y, .09, 'gold')


@edition(1301, "arxiv:2612.41217", "THE VANISHING SCRIPT",
         "A pale translucent slip glides out from beneath a stamped brass ledger plate leaving no mark.",
         28, 24, "ice")
def vanishing_script(s):
    s.box(-.45*Z, (4.8, 3.2, .38), 'ink', edge=.15)
    s.box(-.55*X + .25*Z, (2.5, 2.2, .52), 'bronze', edge=.1)
    for y in (-.55, 0, .55):
        s.bar(-1.45*X + y*Y + .55*Z, .35*X + y*Y + .55*Z, .05, 'gold')
    s.box(1.15*X - .06*Z, (2.25, 1.55, .14), 'ice', edge=.05)
    for y in (-.38, 0, .38):
        s.bar(.45*X + y*Y + .06*Z, 1.85*X + y*Y + .06*Z, .035, 'star')
    s.ring(1.65*X + .68*Z, .46, .048, 'mint', Y)


@edition(1302, "arxiv:2612.26127", "THE WIDE KEYWAY",
         "One oversized skeleton key engages three bronze cylinders at once beside a single guarded pin.",
         -26, 22, "ember")
def wide_keyway(s):
    s.box(-.5*Z, (5.2, 2.8, .36), 'ink', edge=.14)
    for i, x in enumerate((-1.55, -.45, .65)):
        s.disc(x*X + .35*Z, .46, .95, 'bronze', Y, hole=.22)
        s.ring(x*X - .49*Y + .35*Z, .34, .045, 'coral', Y)
    s.bar(-2.05*X + .35*Z, 1.05*X + .35*Z, .11, 'ember')
    s.ring(-2.35*X + .35*Z, .36, .09, 'gold', Z)
    s.disc(1.92*X + .35*Z, .5, .95, 'jade', Y, hole=.16)
    s.ball(1.92*X - .54*Y + .35*Z, .15, 'mint')


@edition(1303, "arxiv:2612.36092", "SLEEPING GATEKEEPER",
         "An automated pendulum swings past an open barrier while a tall watch lantern dims beside it.",
         19, 21, "brass")
def sleeping_gatekeeper(s):
    s.box(-.72*Z, (5.1, 2.8, .34), 'ink', edge=.14)
    s.bar(-1.6*X - .55*Z, -1.6*X + 1.45*Z, .11, 'silver')
    s.bar(.6*X - .55*Z, .6*X + 1.45*Z, .11, 'silver')
    s.bar(-1.6*X + 1.45*Z, .6*X + 1.45*Z, .09, 'brass')
    s.bar(-.5*X + 1.45*Z, .18*X + .08*Z, .055, 'gold')
    s.disc(.18*X + .08*Z, .38, .18, 'coral', Y)
    s.disc(1.85*X + .25*Z, .44, 1.45, 'lapis')
    s.ball(1.85*X + 1.2*Z, .24, 'cream')
    s.ring(1.85*X + 1.2*Z, .36, .04, 'brass', X)


@edition(1304, "doi:10.21203/rs.3.rs-12218826/v1", "DUAL LATTICE SLUICE",
         "A dark canal passes through paired jade integrity and lapis confidentiality weir gates.",
         -18, 28, "jade")
def dual_lattice_sluice(s):
    s.box(-.38*Z, (5.5, 2.9, .4), 'ink', edge=.14)
    s.box(-.12*Z, (5.1, 1.12, .14), 'lapis')
    for x, mat, h in ((-1.15, 'jade', 1.35), (1.15, 'violet', 1.35)):
        for sy in (-1, 1):
            s.box(x*X + sy*.88*Y + .32*Z, (.34, .34, h), 'brass', edge=.06)
        s.box(x*X + .48*Z, (.18, 1.48, .82), mat, edge=.05)
        s.bar(x*X - .95*Y + .95*Z, x*X + .95*Y + .95*Z, .06, 'gold')
    for x in (-2.0, 0.0, 2.0):
        s.ball(x*X + .08*Z, .18, 'mint' if x < 0 else ('star' if x == 0 else 'cream'))


@edition(1305, "arxiv:2612.36688", "OUTSIDE THE GLASS",
         "A bright core sits under a clear ring cage while a separate brass badge orbits outside the wall.",
         31, 25, "lapis")
def outside_the_glass(s):
    s.disc(-.65*Z, 1.95, .28, 'ink')
    for z in (-.42, .08, .58):
        s.ring(z*Z, 1.05 - .14*abs(z), .055, 'ice')
    for p in orbit(6, 1.02):
        s.bar(p - .48*Z, p + .68*Z, .042, 'silver')
    s.ball(.12*Z, .46, 'star')
    s.ring(.12*Z, 1.68, .05, 'brass')
    s.box(1.68*X + .12*Z, (.52, .38, .72), 'gold', edge=.08)
    s.ball(1.68*X + .62*Z, .16, 'jade')


@edition(1306, "url:https://datatracker.ietf.org/doc/draft-niyikiza-oauth-attenuating-agent-tokens", "TELESCOPING RINGS",
         "Five nested metal hoops step strictly smaller along one tilted brass spine.",
         22, 23, "gold")
def telescoping_rings(s):
    n = unit(X + .28*Z)
    s.bar(-2.2*n, 2.2*n, .075, 'silver')
    mats = ('lapis', 'jade', 'brass', 'gold', 'mint')
    for i, mat in enumerate(mats):
        pos = (-1.6 + i*.8)*n
        r = 1.24 - i*.2
        s.ring(pos, r, .095, mat, n)
        s.ball(pos + Z*r*.12, .11, 'cream')


@edition(1307, "url:https://datatracker.ietf.org/doc/draft-hamr-oauth-agent-delegation", "SIGNED CHAIN LINKS",
         "Four descending brass chain rings interlock across the frame with a jade seal on every clasp.",
         -24, 24, "jade")
def signed_chain_links(s):
    for i in range(4):
        x = -1.75 + i*1.12
        r = .86 - i*.14
        axis = Y if i % 2 == 0 else Z
        s.ring(x*X + (.15*i - .2)*Z, r, .105, 'brass' if i % 2 == 0 else 'gold', axis)
        s.disc((x + r*.45)*X + (.15*i - .2 + r*.55)*Z, .22 - i*.02, .12, 'jade', Y)
        s.ball((x + r*.45)*X - .08*Y + (.15*i - .2 + r*.55)*Z, .08, 'star')


@edition(1308, "url:https://datatracker.ietf.org/doc/draft-davliatshin-oauth-attenuation-chains-report", "MONOTONIC CALIPER",
         "Stepped brass caliper jaws narrow smoothly down a graduated ink beam to prove monotonic bounds.",
         16, 27, "silver")
def monotonic_caliper(s):
    s.box(-.58*Z, (5.2, .62, .34), 'ink', edge=.1)
    for i in range(11):
        s.bar((-2.2 + i*.44)*X - .38*Z, (-2.2 + i*.44)*X - .22*Z, .03, 'silver')
    for i, mat in enumerate(('lapis', 'jade', 'brass', 'coral')):
        x = -1.65 + i*1.08
        span = 1.15 - i*.24
        for sy in (-1, 1):
            s.box(x*X + sy*span*Y + .28*Z, (.28, .22, 1.05), mat, edge=.05)
        s.bar(x*X - span*Y + .76*Z, x*X + span*Y + .76*Z, .065, 'gold')


@edition(1309, "url:https://datatracker.ietf.org/doc/draft-das-agent-network-api-action-authorization", "PER CALL TICKET",
         "Individual brass action discs drop through a single tall slot into a glowing relay drum.",
         -29, 25, "gold")
def per_call_ticket(s):
    s.disc(-.88*Z, 1.48, .36, 'ink')
    s.disc(-.52*Z, 1.06, .34, 'lapis', hole=.62)
    s.box(.26*Z, (1.55, .44, .78), 'brass', edge=.09)
    s.box(.26*Z, (.95, .48, .16), 'carbon')
    for i, z in enumerate((.85, 1.24, 1.63)):
        s.disc(z*Z + (.22*i - .22)*X, .44, .11, 'gold' if i == 0 else 'cream')
    for p in orbit(6, 1.28):
        s.ball(p - .52*Z, .1, 'mint')


@edition(1310, "github:pipelab-org/pipelock", "THE OUTER SEAL",
         "A dark conduit carries bright capsules beneath an external brass stamping hammer.",
         20, 22, "mint")
def outer_seal_pipelock(s):
    s.disc(O, .76, 4.4, 'ink', X, hole=.54)
    for x in (-1.35, 0.0, 1.35):
        s.ring(x*X, .82, .08, 'silver', X)
    for x, mat in ((-1.85, 'ice'), (0.0, 'mint'), (1.85, 'gold')):
        s.ball(x*X, .34, mat)
    s.box(1.18*Z, (1.28, .92, .48), 'brass', edge=.1)
    s.bar(-.48*X + .74*Z, -.48*X + 1.02*Z, .08, 'bronze')
    s.bar(.48*X + .74*Z, .48*X + 1.02*Z, .08, 'bronze')
    s.disc(.84*Z, .36, .18, 'gold')


@edition(1311, "doi:10.20944/preprints202612.3031.v1", "BRANCHING DECODER",
         "One entry stem splits into six angled channel tubes that recombine on a faceted prism.",
         25, 31, "violet")
def branching_decoder(s):
    s.ball(-2.05*X, .36, 'coral')
    s.disc(2.05*X, .56, .62, 'star', X, segments=6)
    s.ring(2.05*X, .74, .055, 'gold', X)
    mats = ('jade', 'ice', 'brass', 'violet', 'rose', 'mint')
    for i, mat in enumerate(mats):
        ang = TAU * i / 6
        mid = .95*(cos(ang)*Y + sin(ang)*Z)
        s.curve(lambda t, m=mid: (-2.05 + 4.1*t)*X + 4*t*(1 - t)*m, .072, mat)
        s.ball(mid, .14, 'cream')


@edition(1312, "doi:10.21203/rs.3.rs-12231195/v1", "HIDDEN GLYPH SHADOW",
         "A bright emblem medallion casts a neat trail of faint trailing silver beads behind its edge.",
         -33, 21, "rose")
def hidden_glyph_shadow(s):
    s.box(-.68*Z, (4.8, 3.0, .3), 'ink', edge=.13)
    s.disc(-.95*X + .38*Z, 1.02, .26, 'gold', Y)
    s.ring(-.95*X - .14*Y + .38*Z, .76, .06, 'rose', Y)
    for dx in (-.32, .32):
        s.ball((-.95 + dx)*X - .17*Y + .55*Z, .13, 'ink')
    for i in range(6):
        x = .15 + i*.38
        s.ball(x*X + .25*Y + (.42 - .06*i)*Z, .14 - i*.012, 'silver' if i % 2 == 0 else 'violet')
        s.ring(x*X + .25*Y - .48*Z, .16, .028, 'ice')


@edition(1313, "doi:10.20944/preprints202612.3169.v1", "REPLAY REEL",
         "Dual brass reels feed an audit ribbon across a sorting comb into two separate trays.",
         18, 29, "brass")
def replay_reel(s):
    s.box(-.56*Z, (5.4, 3.1, .34), 'ink', edge=.14)
    for sx in (-1, 1):
        p = sx*1.58*X + .45*Y + .18*Z
        s.disc(p, .82, .38, 'brass', hole=.28)
        s.ring(p + .2*Z, .66, .045, 'gold')
        s.ball(p + .24*Z, .16, 'silver')
    s.curve(lambda t: (-1.58 + 3.16*t)*X + (.45 - 1.35*sin(pi*t))*Y + .18*Z, .085, 'cream')
    for i in range(5):
        s.bar((-.7 + i*.35)*X - .88*Y - .38*Z, (-.7 + i*.35)*X - .88*Y + .45*Z, .045, 'jade' if i < 3 else 'coral')
    s.box(-.95*X - 1.05*Y - .24*Z, (1.1, .55, .28), 'jade', edge=.06)
    s.box(.95*X - 1.05*Y - .24*Z, (1.1, .55, .28), 'coral', edge=.06)


@edition(1314, "url:https://nextrxiv.org/docs", "TWO PHASE DEPOSIT",
         "A twin-bay archive tray pairs an ice preview prism with a locked gold publishing stamp.",
         -20, 27, "ice")
def two_phase_deposit(s):
    s.box(-.45*Z, (5.2, 3.0, .38), 'ink', edge=.15)
    s.box(-1.18*X + .06*Z, (1.95, 2.05, .52), 'lapis', edge=.09)
    s.disc(-1.18*X + .58*Z, .52, .42, 'ice', segments=6)
    s.box(1.18*X + .06*Z, (1.95, 2.05, .52), 'jade', edge=.09)
    s.disc(1.18*X + .62*Z, .55, .36, 'gold')
    s.ring(1.18*X + .86*Z, .42, .055, 'cream')
    s.bar(-.18*X + .28*Z, .18*X + .28*Z, .1, 'brass')
    s.ball(.28*Z, .19, 'mint')


@edition(1315, "url:https://datatracker.ietf.org/doc/draft-mohiuddin-mcp-security-considerations", "SEVEN WATCH POINTS",
         "Seven bronze beacons stand on a heptagonal stone parapet overlooking a single central bridge.",
         14, 32, "ember")
def seven_watch_points(s):
    s.disc(-.42*Z, 2.08, .36, 'ink', segments=7, hole=1.28)
    s.box(-.38*Z, (2.6, .66, .22), 'silver', edge=.05)
    for i, p in enumerate(orbit(7, 1.68)):
        s.disc(p + .12*Z, .2, .78, 'bronze')
        s.ball(p + .62*Z, .14, 'ember' if i % 2 == 0 else 'star')
    s.disc(-.08*Z, .52, .44, 'lapis')
    s.ring(.18*Z, .44, .048, 'gold')


@edition(1316, "arxiv:2612.38798", "PROBE BEFORE DRAWER",
         "A closed cabinet keeps its drawers shut while a slim brass dipstick lifts one bright bead.",
         27, 22, "mint")
def probe_before_drawer(s):
    s.box(-.1*Z, (3.4, 2.2, 2.15), 'ink', edge=.14)
    for i, z in enumerate((-.65, -.05, .55)):
        s.box(-1.14*Y + z*Z, (2.88, .16, .48), 'lapis' if i != 1 else 'jade', edge=.04)
        s.bar(-.42*X - 1.26*Y + z*Z, .42*X - 1.26*Y + z*Z, .048, 'brass')
    s.bar(1.08*Z, 1.98*Z, .065, 'gold')
    s.disc(1.06*Z, .32, .12, 'brass', hole=.14)
    s.ball(1.58*Z, .26, 'mint')


@edition(1317, "url:https://datatracker.ietf.org/doc/draft-ietf-wimse-aims", "WORKLOAD BADGE",
         "A hexagonal brass badge hangs between two slender silver towers on taut suspension cables.",
         -25, 20, "silver")
def workload_badge(s):
    s.box(-.88*Z, (5.2, 2.2, .3), 'ink', edge=.12)
    for sx in (-1, 1):
        s.box(sx*1.92*X + .12*Z, (.44, .44, 1.85), 'silver', edge=.07)
        s.ball(sx*1.92*X + 1.15*Z, .18, 'lapis')
        s.bar(sx*1.92*X + .92*Z, sx*.72*X + .38*Z, .035, 'cream')
        s.bar(sx*1.92*X - .22*Z, sx*.72*X + .06*Z, .035, 'cream')
    s.disc(.22*Z, .84, .22, 'gold', Y, segments=6)
    s.disc(-.13*Y + .22*Z, .48, .08, 'jade', Y, segments=6)


@edition(1318, "url:https://datatracker.ietf.org/doc/draft-klrc-aiagent-auth", "CREDENTIAL TURNSTILE",
         "A three-arm brass turnstile guards a crisp lapis arch on a circular floor plate.",
         23, 25, "lapis")
def credential_turnstile(s):
    s.disc(-.72*Z, 1.98, .28, 'ink')
    for sx in (-1, 1):
        s.bar(sx*1.32*X - .58*Z, sx*1.32*X + 1.18*Z, .13, 'lapis')
    s.curve(lambda t: 1.32*cos(pi*t)*X + (1.18 + .72*sin(pi*t))*Z, .13, 'lapis')
    s.disc(-.05*Z, .28, 1.25, 'brass')
    for p in orbit(3, 1.05):
        s.bar(.22*Z, p + .22*Z, .072, 'gold')
        s.ball(p + .22*Z, .13, 'cream')


@edition(1319, "arxiv:2612.38059", "TWIN SANDBOX BRIDGE",
         "Two walled stone enclosures connect across a single narrow ice bridge with a gated midpoint.",
         -17, 30, "jade")
def twin_sandbox_bridge(s):
    for sx, mat in ((-1, 'lapis'), (1, 'olive')):
        c = sx*1.82*X
        s.box(c - .45*Z, (1.85, 2.55, .36), 'ink', edge=.1)
        s.box(c - .05*Z, (1.58, 2.24, .56), mat, edge=.08)
        s.box(c + .12*Z, (1.16, 1.8, .44), 'cream', edge=.05)
    s.box(-.02*Z, (1.92, .62, .16), 'ice', edge=.04)
    for sy in (-1, 1):
        s.bar(-.92*X + sy*.3*Y + .24*Z, .92*X + sy*.3*Y + .24*Z, .035, 'silver')
    s.ring(.26*Z, .46, .08, 'gold', X)
    s.ball(.26*Z, .16, 'mint')


@edition(1320, "doi:10.6084/m9.figshare.35515147.v3", "THE CONTEXT FORK",
         "A brass Y-junction splits one bright conduit into two separate bounded parallel channels.",
         26, 26, "violet")
def context_fork(s):
    s.box(-.46*Z, (5.2, 3.1, .32), 'ink', edge=.14)
    s.bar(-2.15*X + .14*Z, -.35*X + .14*Z, .16, 'brass')
    s.ball(-2.15*X + .14*Z, .28, 'star')
    for sy, mat in ((-1, 'jade'), (1, 'violet')):
        s.curve(lambda t, side=sy: (-.35 + 2.45*t)*X + side*.95*sin(pi*t/2)*Y + .14*Z, .13, mat)
        s.ring(1.95*X + sy*.95*Y + .14*Z, .32, .06, 'gold', X)
    s.disc(-.35*X + .14*Z, .38, .44, 'gold')


@edition(1321, "doi:10.20944/preprints202612.2768.v1", "CONCURRENT LATCH",
         "Two opposing runners approach an interlocking brass tumbler over a split twin track.",
         -22, 28, "coral")
def concurrent_latch(s):
    s.box(-.44*Z, (5.3, 2.9, .34), 'ink', edge=.14)
    for sy in (-1, 1):
        s.bar(-2.2*X + sy*.68*Y - .16*Z, 2.2*X + sy*.68*Y - .16*Z, .08, 'silver')
        s.box(sy*1.12*X + sy*.68*Y + .14*Z, (.72, .48, .42), 'coral' if sy > 0 else 'ice', edge=.07)
    s.disc(.26*Z, .72, .62, 'brass', hole=.28)
    for ang in (0, pi/2, pi, 3*pi/2):
        p = .78*(cos(ang)*X + sin(ang)*Y)
        s.bar(.26*Z, p + .26*Z, .07, 'gold')
    s.ball(.64*Z, .2, 'ember')


@edition(1322, "arxiv:2612.44721", "FULL DUPLEX HORNS",
         "Two opposing acoustic bells flank a smaller floating relay sphere for simultaneous turns.",
         29, 20, "star")
def full_duplex_horns(s):
    s.disc(-.82*Z, 1.88, .26, 'ink')
    for sx, mat in ((-1, 'jade'), (1, 'lapis')):
        for i in range(6):
            x = sx*(.52 + i*.26)
            r = .22 + i*.13
            s.ring(x*X + .18*Z, r, .062, mat if i < 5 else 'gold', X)
    s.ball(.18*Z, .34, 'star')
    s.ring(.18*Z, .62, .042, 'mint', Y)
    s.ball(.92*Z, .22, 'coral')
    s.bar(.52*Z, .72*Z, .045, 'brass')


@edition(1323, "github:microsoft/quicksand", "DISPOSABLE CELL",
         "A crisp square micro-enclosure hovers above rippled bone sand ready to vanish cleanly.",
         -27, 25, "cream")
def disposable_cell(s):
    for i in range(7):
        y = -1.35 + i*.45
        s.curve(lambda t, yy=y, idx=i: (-2.2 + 4.4*t)*X + yy*Y + (-.62 + .1*sin(2*pi*t + idx))*Z, .14, 'cream' if i % 2 == 0 else 'bone')
    s.box(.42*Z, (2.18, 2.18, 1.18), 'ink', edge=.14)
    s.box(.42*Z, (1.76, 1.76, 1.24), 'lapis', edge=.08)
    s.ring(1.08*Z, .68, .06, 'gold')
    s.ball(1.08*Z, .24, 'mint')


@edition(1324, "github:duriantaco/skylos", "THE REVIEW GATE",
         "An arched brass portal straddles a single code track under twin amber and jade lanterns.",
         19, 23, "jade")
def review_gate_skylos(s):
    s.box(-.56*Z, (4.8, 3.2, .32), 'ink', edge=.14)
    s.box(-.32*Z, (1.35, 3.0, .14), 'silver', edge=.04)
    for sx in (-1, 1):
        s.box(sx*1.12*X + .38*Z, (.36, .52, 1.65), 'bronze', edge=.07)
    s.box(1.24*Z, (2.68, .56, .34), 'brass', edge=.08)
    s.ball(-.62*X + 1.54*Z, .2, 'ember')
    s.ball(.62*X + 1.54*Z, .2, 'mint')
    s.box(.55*Y - .06*Z, (.92, .72, .32), 'cream', edge=.06)


@edition(1325, "github:stacklok/toolhive", "HEXAGONAL HIVE",
         "Seven stepped hexagonal pods cluster tightly inside one gleaming brass policy collar.",
         21, 31, "gold")
def hexagonal_hive(s):
    s.disc(-.52*Z, 2.18, .3, 'ink', segments=6)
    s.ring(.18*Z, 1.92, .085, 'gold')
    s.disc(.26*Z, .52, 1.28, 'jade', segments=6)
    s.ball(.98*Z, .2, 'mint')
    for i, p in enumerate(orbit(6, 1.06)):
        h = .62 + (i % 3)*.22
        s.disc(p + (h/2 - .36)*Z, .46, h, ('lapis', 'brass', 'coral')[i % 3], segments=6)


@edition(1326, "github:treeol/hisn", "ROOTLESS CITADEL",
         "A terraced circular citadel sits light on a flat plate with overlapping bronze shield arcs.",
         -23, 27, "bronze")
def rootless_citadel(s):
    s.disc(-.64*Z, 2.1, .22, 'ink')
    for i, (r, h, mat) in enumerate(((1.56, .42, 'bronze'), (1.14, .48, 'brass'), (.72, .56, 'lapis'))):
        z = -.32 + i*.44
        s.disc(z*Z, r, h, mat, hole=r - .28)
    for i in range(6):
        a0 = i*60 + 8
        s.ring(.18*Z, 1.72, .075, 'gold' if i % 2 == 0 else 'silver', Z, (a0, a0 + 42))
    s.ball(.82*Z, .32, 'star')

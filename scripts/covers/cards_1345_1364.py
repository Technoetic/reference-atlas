"""Post-quantum transition controls, database connection security and barcode measurement statistics."""
from math import cos, pi, sin

from covers import O, TAU, X, Y, Z, edition, orbit


@edition(1345, "doi:10.17487/rfc5114", "RETIRED PRIME ARCH",
         "Three bronze modular rings stand behind a red prohibition bar across an aged stone plinth.",
         23, 25, "coral")
def retired_prime_arch(s):
    s.box(-.56*Z, (5.2, 2.8, .34), 'ink', edge=.14)
    for i, x in enumerate((-1.45, 0.0, 1.45)):
        s.ring(x*X + .46*Z, .62 + i*.1, .09, 'bronze', Y)
        s.ball(x*X + .46*Z, .14, 'brass')
    s.bar(-2.15*X - .72*Y + .92*Z, 2.15*X + .72*Y + .06*Z, .095, 'red')


@edition(1346, "doi:10.17487/rfc9370", "NESTED EXCHANGE RINGS",
         "Concentric jade and gold exchange rings interlock along a twin-rail tunnel bridge.",
         -22, 26, "jade")
def nested_exchange_rings(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    for sy in (-.58, .58):
        s.bar(-2.2*X + sy*Y + .25*Z, 2.2*X + sy*Y + .25*Z, .065, 'silver')
    for x, r1, r2 in ((-1.2, .72, .44), (0.0, .86, .52), (1.2, .72, .44)):
        s.ring(x*X + .36*Z, r1, .07, 'jade', X)
        s.ring(x*X + .36*Z, r2, .06, 'gold', X)
    s.ball(-2.2*X + .25*Z, .2, 'lapis')
    s.ball(2.2*X + .25*Z, .2, 'mint')


@edition(1347, "doi:10.1145/359168.359176", "THRESHOLD CURVE SHARES",
         "Five gold share tokens sit along a smooth violet curve where three pins suffice to lock the crest.",
         27, 23, "violet")
def threshold_curve_shares(s):
    s.box(-.6*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    poly = lambda t: (t - .5)*4.6*X + (.28 + 1.38*(4*t*(1 - t)))*Z
    s.curve(poly, .075, 'violet')
    for idx, t in enumerate((.08, .29, .5, .71, .92)):
        p = poly(t)
        active = idx in (0, 2, 4)
        s.bar(p, p[0]*X - .42*Z, .042, 'gold' if active else 'silver')
        s.disc(p, .26, .16, 'gold' if active else 'cream', Y)
    s.ball(poly(.5) + .34*Z, .19, 'star')


@edition(1348, "github:paragonie/ciphersweet", "BLIND INDEX DRAWERS",
         "Three sealed lapis vaults display matching brass tag plates on a staggered bronze rack.",
         -25, 24, "lapis")
def blind_index_drawers(s):
    s.box(-.58*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    for i, x in enumerate((-1.42, 0.0, 1.42)):
        s.box(x*X + .36*Z, (1.16, 1.75, 1.38), 'lapis', edge=.09)
        s.box(x*X - .9*Y + .52*Z, (.76, .1, .38), 'brass', edge=.03)
        s.ball(x*X - .97*Y + .52*Z, .09, 'mint' if i != 1 else 'gold')
        s.ring(x*X + 1.12*Z, .32, .055, 'silver')


@edition(1349, "url:https://www.cisa.gov/quantum", "QUANTUM TRANSITION COMPASS",
         "A silver compass rose rotates toward a raised emerald horizon arc over retiring copper bearings.",
         19, 29, "mint")
def quantum_transition_compass(s):
    s.disc(-.52*Z, 2.38, .28, 'ink')
    s.ring(-.02*Z, 1.85, .075, 'silver')
    s.ticks(-.02*Z, 1.55, 16, Z, .12, 'brass')
    s.curve(lambda t: 1.85*cos(pi*t)*X + 1.85*sin(pi*t)*Y + (.12 + .85*sin(pi*t))*Z, .09, 'mint')
    s.bar(-1.15*X + .24*Z, 1.15*X + .24*Z, .09, 'rust')
    s.bar(-1.15*Y + .24*Z, 1.45*Y + .24*Z, .1, 'gold')
    s.ball(.32*Z, .24, 'star')


@edition(1350, "github:nodejs/undici", "BOUNDED CACHE STREAM",
         "Measured silver stream packets file through a collared brass valve before an amber overflow lip.",
         -26, 22, "ember")
def bounded_cache_stream(s):
    s.box(-.56*Z, (5.5, 2.8, .34), 'ink', edge=.14)
    s.disc(-.3*X + .34*Z, .46, 3.8, 'lapis', X)
    s.ring(.72*X + .34*Z, .66, .12, 'brass', X)
    s.disc(.72*X + .92*Z, .32, .16, 'ember')
    for i in range(5):
        s.box((-1.95 + i*.58)*X + .95*Z, (.34, .48, .26), 'silver', edge=.04)
    s.box(1.92*X + .22*Z, (.72, 1.35, .96), 'bronze', edge=.08)
    s.ball(1.92*X + .86*Z, .18, 'coral')


@edition(1351, "github:vrana/adminer", "PINNED CONSOLE SLATE",
         "A single ivory ledger slab rests inside a locked brass bezel with a coral version bolt.",
         24, 27, "cream")
def pinned_console_slate(s):
    s.box(-.52*Z, (5.0, 3.1, .34), 'ink', edge=.14)
    s.box(.12*Z, (3.6, 2.3, .58), 'brass', edge=.1)
    s.box(.32*Z, (3.0, 1.75, .28), 'cream', edge=.06)
    for dy in (-.48, 0.0, .48):
        s.bar(-1.15*X + dy*Y + .52*Z, .65*X + dy*Y + .52*Z, .055, 'lapis')
    s.disc(1.42*X + .54*Z, .36, .34, 'coral')
    s.ball(1.42*X + .82*Z, .16, 'gold')


@edition(1352, "url:https://www.postgresql.org/docs/18/runtime-config-replication.html", "STANDBY REPLICA CHANNEL",
         "A mirrored pair of bronze cylinders link via a shielded silver conduit past a hidden key recess.",
         -20, 25, "ice")
def standby_replica_channel(s):
    s.box(-.58*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    for sign, mat in ((-1, 'lapis'), (1, 'ice')):
        s.disc(sign*1.65*X + .42*Z, .72, 1.35, mat)
        s.ring(sign*1.65*X + 1.08*Z, .76, .07, 'brass')
    s.bar(-1.0*X + .52*Z, 1.0*X + .52*Z, .14, 'silver')
    s.box(.52*Z, (.76, .76, .58), 'bronze', edge=.08)
    s.ball(.92*Z, .17, 'gold')


@edition(1353, "url:https://www.postgresql.org/docs/18/sql-createsubscription.html", "LOGICAL SUBSCRIPTION GATE",
         "Directional jade chevrons carry records from a publishing drum through a brass gate to a receiver.",
         28, 24, "jade")
def logical_subscription_gate(s):
    s.box(-.58*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-1.72*X + .4*Z, .68, 1.25, 'bronze')
    s.disc(1.72*X + .4*Z, .68, 1.25, 'jade')
    for x in (-.75, 0.0, .75):
        s.box(x*X + .38*Z, (.26, .95, .72), 'brass' if x == 0 else 'mint', edge=.05)
    s.bar(-1.1*X + .38*Z, 1.1*X + .38*Z, .065, 'silver')
    s.ball(.92*Z, .18, 'gold')


@edition(1354, "url:https://www.postgresql.org/docs/18/libpq-connect.html", "CHANNEL BINDING COUPLER",
         "Twin silver sleeve collars grip a brass coupling rod ringed by verification bands.",
         -23, 21, "brass")
def channel_binding_coupler(s):
    s.box(-.6*Z, (5.5, 2.7, .34), 'ink', edge=.14)
    s.bar(-2.15*X + .38*Z, 2.15*X + .38*Z, .18, 'brass')
    for sign in (-1, 1):
        s.disc(sign*1.12*X + .38*Z, .52, 1.05, 'silver', X)
        s.ring(sign*1.12*X + .38*Z, .62, .065, 'lapis', X)
    for x in (-.35, 0.0, .35):
        s.ring(x*X + .38*Z, .36, .065, 'mint' if x == 0 else 'gold', X)


@edition(1355, "url:https://nodejs.org/api/cli.html", "KEYLOG SWITCH GUARD",
         "A covered bronze toggle box shields a bright amber trace switch beside a muted indicator lamp.",
         21, 26, "gold")
def keylog_switch_guard(s):
    s.box(-.54*Z, (5.0, 3.0, .34), 'ink', edge=.14)
    s.box(-.55*X + .22*Z, (2.2, 1.85, .86), 'bronze', edge=.1)
    s.bar(-.55*X + .65*Z, -.12*X + 1.38*Z, .09, 'ember')
    s.ball(-.12*X + 1.44*Z, .18, 'coral')
    s.ring(-.55*X + .74*Z, .62, .065, 'gold')
    s.disc(1.48*X + .18*Z, .58, .76, 'lapis')
    s.ball(1.48*X + .72*Z, .24, 'cream')


@edition(1356, "arxiv:2612.39945", "PAIRED DRIFT FACTORIAL",
         "Four quadrant pedestals test intersecting drift rods while one clean jade corner stays quiet.",
         -24, 29, "violet")
def paired_drift_factorial(s):
    s.box(-.54*Z, (5.0, 3.6, .34), 'ink', edge=.14)
    cells = ((-1.15, -.78, 'jade', .45), (1.15, -.78, 'coral', .92),
             (-1.15, .78, 'lapis', .92), (1.15, .78, 'violet', 1.38))
    for x, y, mat, h in cells:
        s.box(x*X + y*Y + (-.35 + h/2)*Z, (1.72, 1.16, h), mat, edge=.08)
        s.ball(x*X + y*Y + (-.35 + h + .16)*Z, .16, 'mint' if mat == 'jade' else 'gold')
    s.bar(-1.15*X + .78*Y + .92*Z, 1.15*X + .78*Y + 1.25*Z, .055, 'silver')
    s.bar(1.15*X - .78*Y + .82*Z, 1.15*X + .78*Y + 1.25*Z, .055, 'brass')


@edition(1357, "url:https://ditto.ing.unimore.it/barber", "POLYGON BARCODE FRAME",
         "An angled brass quadrilateral frame aligns cleanly around seven high-contrast slate bars.",
         26, 25, "cream")
def polygon_barcode_frame(s):
    s.box(-.54*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    s.box(.04*Z, (3.65, 2.05, .24), 'cream', edge=.06)
    for i in range(7):
        x = (i - 3) * .42
        w = .12 if i % 2 == 0 else .21
        s.box(x*X + .22*Z, (w, 1.38, .12), 'carbon', edge=.02)
    pts = [(-1.95*X - 1.05*Y + .38*Z), (1.85*X - .88*Y + .52*Z),
           (2.05*X + 1.02*Y + .38*Z), (-1.78*X + .96*Y + .52*Z)]
    s.chain([*pts, pts[0]], .065, 'brass')
    for p in pts:
        s.ball(p, .13, 'coral')


@edition(1358, "github:henvezz95/barber", "LOCALIZER BENCHMARK GRID",
         "Calibrated silver sight rails scan across three tilted barcode tiles on a dark optical table.",
         -27, 23, "ice")
def localizer_benchmark_grid(s):
    s.box(-.56*Z, (5.4, 3.0, .34), 'ink', edge=.14)
    for sy in (-1.12, 1.12):
        s.bar(-2.25*X + sy*Y + .72*Z, 2.25*X + sy*Y + .72*Z, .06, 'silver')
    s.bar(-1.12*Y + .72*Z, 1.12*Y + .72*Z, .075, 'brass')
    s.disc(.72*Z, .32, .26, 'ice')
    for i, x in enumerate((-1.48, 0.0, 1.48)):
        s.box(x*X + .06*Z, (1.06, 1.48, .22), 'bone', edge=.05)
        for k in range(4):
            s.box((x - .27 + k*.18)*X + .2*Z, (.07, .96, .08), 'ink', edge=.01)
        s.ring(x*X + .34*Z, .46, .035, 'mint' if i == 1 else 'gold')


@edition(1359, "arxiv:2612.27796", "DOWNSTREAM TASK LENS",
         "A polished optical disc refracts blurred amber light into a sharp emerald target ring.",
         20, 22, "jade")
def downstream_task_lens(s):
    s.box(-.6*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    # Upstream blurred amber cloud
    for dy, dz in ((-.42, .18), (.42, .18), (0.0, .55), (-.22, .65), (.28, -.12)):
        s.ball(-1.72*X + dy*Y + (.35 + dz)*Z, .19, 'ember')
    # Central lens
    s.ring(.46*Z, 1.02, .09, 'brass', X)
    s.disc(.46*Z, .94, .16, 'ice', X)
    # Downstream sharp target
    s.ring(1.78*X + .46*Z, .72, .07, 'jade', X)
    s.ring(1.78*X + .46*Z, .42, .06, 'mint', X)
    s.ball(1.78*X + .46*Z, .16, 'star')


@edition(1360, "url:https://support.minitab.com/en-us/minitab/help-and-how-to/quality-and-process-improvement/measurement-system-analysis/how-to/attribute-agreement-analysis/attribute-agreement-analysis/interpret-the-results/all-statistics-and-graphs/assessment-agreement", "REPEAT APPRAISER MATRIX",
         "Three aligned brass columns hold repeated jade verdicts beside one split coral dissent.",
         -21, 28, "gold")
def repeat_appraiser_matrix(s):
    s.box(-.54*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    for col, x in enumerate((-1.42, 0.0, 1.42)):
        s.box(x*X - .14*Z, (1.12, 2.25, .28), 'bronze', edge=.06)
        for row, y in enumerate((-.68, 0.0, .68)):
            mat = 'coral' if (col == 2 and row == 1) else 'jade'
            s.disc(x*X + y*Y + .28*Z, .28, .48, mat)
            s.ball(x*X + y*Y + .64*Z, .12, 'ember' if mat == 'coral' else 'mint')


@edition(1361, "url:https://cran.r-project.org/package=irrCAC", "CHANCE ADJUSTED DIAL",
         "A graduated silver dial separates observed agreement from chance baseline with dual gold needles.",
         25, 27, "lapis")
def chance_adjusted_dial(s):
    s.disc(-.52*Z, 2.28, .28, 'ink')
    s.disc(-.16*Z, 1.88, .28, 'lapis')
    s.ring(.08*Z, 1.72, .075, 'silver')
    s.ticks(.1*Z, 1.38, 20, Z, .14, 'cream')
    s.bar(.2*Z, 1.28*X + .45*Y + .2*Z, .07, 'gold')
    s.bar(.2*Z, -.82*X + .92*Y + .2*Z, .06, 'coral')
    s.ball(.28*Z, .24, 'brass')


@edition(1362, "url:https://www.itl.nist.gov/div898/handbook/pmc/section1/pmc16.htm", "QUANTILE CAPABILITY ARCH",
         "A smooth bronze bell arch rests securely between twin sapphire specification boundary walls.",
         -18, 24, "lapis")
def quantile_capability_arch(s):
    s.box(-.58*Z, (5.5, 2.8, .34), 'ink', edge=.14)
    # Specification boundary walls
    for sign in (-1, 1):
        s.box(sign*1.85*X + .54*Z, (.24, 1.95, 1.65), 'lapis', edge=.06)
        s.bar(sign*1.85*X - .95*Y + 1.4*Z, sign*1.85*X + .95*Y + 1.4*Z, .055, 'ice')
    # Centered quantile bell curve
    s.curve(lambda t: (t - .5)*3.1*X + (.04 + 1.38*(sin(pi*t)**2))*Z, .1, 'brass')
    for t, mat in ((.15, 'silver'), (.5, 'gold'), (.85, 'silver')):
        x = (t - .5)*3.1
        z = .04 + 1.38*(sin(pi*t)**2)
        s.bar(x*X - .38*Z, x*X + z*Z, .038, mat)
        s.ball(x*X + z*Z, .14, mat)


@edition(1363, "github:luca-scr/qcc", "GEOMETRIC INTERVAL CHART",
         "Spaced brass interval posts count rising gaps between rare coral defect beads along a track.",
         23, 21, "olive")
def geometric_interval_chart(s):
    s.box(-.58*Z, (5.5, 2.7, .34), 'ink', edge=.14)
    s.bar(-2.3*X + .06*Z, 2.3*X + .06*Z, .065, 'silver')
    # Upper control limit rail
    s.bar(-2.3*X + 1.28*Z, 2.3*X + 1.28*Z, .048, 'coral')
    heights = [(-1.85, .52), (-1.12, .96), (-.38, .38), (.36, 1.15), (1.1, .68), (1.84, 1.48)]
    pts = []
    for x, h in heights:
        p = x*X + h*Z
        pts.append(p)
        s.bar(x*X + .06*Z, p, .055, 'olive' if h < 1.28 else 'coral')
        s.ball(p, .15, 'mint' if h < 1.28 else 'red')
    s.chain(pts, .04, 'gold')


@edition(1364, "arxiv:2612.36354", "AGREEMENT OFF CENTER",
         "Three bronze judges cluster tightly together on one side while a lone jade reference peg sits apart.",
         -25, 28, "coral")
def agreement_off_center(s):
    s.disc(-.52*Z, 2.36, .28, 'ink')
    s.ring(-.08*Z, 1.82, .05, 'silver')
    s.ring(-.08*Z, 1.02, .045, 'bronze')
    # True reference peg at center-left
    s.disc(-.72*X + .24*Z, .36, .95, 'jade')
    s.ball(-.72*X + .88*Z, .2, 'star')
    # Three tightly agreeing but off-center judges
    for dx, dy in ((.92, .42), (1.28, -.08), (.86, -.48)):
        s.disc(dx*X + dy*Y + .18*Z, .28, .82, 'brass')
        s.ball(dx*X + dy*Y + .72*Z, .17, 'coral')
    s.ring(1.02*X - .04*Y + .72*Z, .62, .045, 'ember')

"""Procedural studio covers for Decision Router v0.31.0 and Agent CLI Kit v0.12.2 sources (#1203-#1235)."""
from math import cos, pi, sin

from covers import O, X, Y, Z, basis, edition, orbit, unit


@edition(1203, "arxiv:2610.13276", "COMPLEMENTARY PAIR DIAL",
         "Two counter-rotating brass arcs bypass a paired red error wedge to bridge an emerald reviewer.",
         24, 25, "mint")
def complementary_pair_dial(s):
    s.disc(-1.1*Z, 1.85, .2, 'ink')
    s.ring(-.85*Z, 1.55, .055, 'brass')
    s.box(-1.0*X + .15*Z, (.72, .72, 1.35), 'lapis', edge=.05)
    s.box(-.05*X + .15*Z, (.72, .72, 1.35), 'coral', edge=.05)
    s.box(1.12*X + .15*Z, (.72, .72, 1.35), 'jade', edge=.05)
    s.curve(lambda t: (-1.0 + 2.12*t)*X + (.82 + .65*sin(pi*t))*Z, .062, 'mint')
    s.bar(-.62*X - .1*Z, -.42*X - .1*Z, .048, 'red')
    s.ball(1.12*X + 1.02*Z, .19, 'gold')


@edition(1204, "arxiv:2612.28080", "UNLABELED JURY WHEEL",
         "Four porcelain judge tokens orbit a glowing amber truth spindle without an external gold scale.",
         -28, 29, "ember")
def unlabeled_jury_wheel(s):
    s.disc(-1.08*Z, 1.9, .22, 'carbon')
    s.bar(-1.0*Z, 1.05*Z, .075, 'gold')
    s.ball(1.1*Z, .24, 'ember')
    mats = ('jade', 'lapis', 'ice', 'coral')
    heights = (.48, .36, .12, -.35)
    for pt, mat, h in zip(orbit(4, 1.28, offset=pi/4), mats, heights):
        s.bar(pt - .95*Z, pt + h*Z, .045, 'silver')
        s.disc(pt + h*Z, .36, .18, mat)
        s.bar(pt + h*Z, .4*h*Z, .036, 'brass')
    s.ring(.18*Z, 1.28, .038, 'brass')


@edition(1205, "arxiv:2411.04424", "BAYESIAN WIN BALANCE",
         "A brass balance beam anchors a small gold coin against a cluster of sapphire evaluator beads.",
         29, 22, "gold")
def bayesian_win_balance(s):
    s.box(-1.12*Z, (3.9, 1.85, .2), 'ink', edge=.06)
    s.bar(-1.02*Z, .92*Z, .08, 'bronze')
    s.disc(.95*Z, .22, .16, 'gold', Y)
    s.bar(-1.45*X + .78*Z, 1.45*X + .98*Z, .062, 'brass')
    s.bar(-1.35*X + .79*Z, -1.35*X - .2*Z, .036, 'silver')
    s.disc(-1.35*X - .25*Z, .55, .14, 'gold')
    s.ball(-1.35*X - .06*Z, .22, 'ember')
    s.bar(1.35*X + .97*Z, 1.35*X + .05*Z, .036, 'silver')
    s.disc(1.35*X, .62, .14, 'silver')
    for pt in orbit(5, .34):
        s.ball(1.35*X + pt + .18*Z, .13, 'lapis')


@edition(1206, "arxiv:2605.29800", "EFFECTIVE VOTE PRISM",
         "Nine upright ivory staves compress through a bronze funnel into two luminous teal pillars.",
         -22, 24, "jade")
def effective_vote_prism(s):
    s.box(-1.14*Z, (4.3, 2.2, .18), 'ink', edge=.06)
    for i in range(9):
        x = -1.6 + i * .4
        s.box(x*X + .68*Y - .35*Z, (.22, .22, 1.35), 'bone' if i % 3 else 'silver', edge=.02)
        s.bar(x*X + .56*Y + .15*Z, (-.55 if i < 5 else .55)*X - .45*Y + .15*Z, .026, 'bronze')
    s.box(-0.55*X - .62*Y - .22*Z, (.62, .56, 1.62), 'jade', edge=.05)
    s.box(0.55*X - .62*Y - .22*Z, (.62, .56, 1.62), 'mint', edge=.05)


@edition(1207, "arxiv:2208.02814", "MONOTONE RISK RAIL",
         "A descending jade staircase passes beneath a level crimson risk ceiling anchored by brass posts.",
         26, 21, "coral")
def monotone_risk_rail(s):
    s.box(-1.14*Z, (4.2, 2.1, .18), 'carbon', edge=.06)
    heights = (1.68, 1.34, 1.02, .72, .48, .28)
    for i, h in enumerate(heights):
        x = -1.5 + i * .6
        mat = 'coral' if h > .85 else 'jade'
        s.box(x*X + (-1.04 + h*.5)*Z, (.44, .78, h), mat, edge=.03)
    s.bar(-1.92*X - 1.0*Z, -1.92*X + .06*Z, .055, 'brass')
    s.bar(1.92*X - 1.0*Z, 1.92*X + .06*Z, .055, 'brass')
    s.bar(-1.95*X - .14*Z, 1.95*X - .14*Z, .052, 'gold')


@edition(1208, "arxiv:2310.01262", "DECAY WEIGHT PENDULUM",
         "Graduated bronze discs grow heavier toward the right end of a tilted violet balance track.",
         -30, 26, "violet")
def decay_weight_pendulum(s):
    s.box(-1.12*Z, (4.3, 2.0, .18), 'ink', edge=.06)
    s.bar(-1.75*X - .25*Z, 1.75*X + .45*Z, .062, 'silver')
    for i in range(6):
        t = i / 5.0
        x = -1.55 + 3.1 * t
        z = -0.21 + 0.62 * t
        r = 0.14 + 0.24 * (t ** 1.4)
        s.bar(x*X + z*Z, x*X + (z - .52)*Z, .03, 'brass')
        s.disc(x*X + (z - .56)*Z, r, .18, 'violet' if i < 4 else 'ember')
    s.ball(1.75*X + .45*Z, .17, 'gold')


@edition(1209, "arxiv:2202.13415", "DRIFT HORIZON GAUGE",
         "Two offset sapphire arcs measure a glowing amber gap between yesterday and today.",
         31, 28, "ice")
def drift_horizon_gauge(s):
    s.disc(-1.08*Z, 1.85, .2, 'carbon')
    s.ring(-.38*X + .1*Z, 1.18, .068, 'lapis', Y, arc=(-20, 200))
    s.ring(.42*X + .24*Z, 1.18, .068, 'ice', Y, arc=(-20, 200))
    for k in range(5):
        a = (.25 + k*.35) * pi
        p1 = (-.38 + 1.18*cos(a))*X + (.1 + 1.18*sin(a))*Z
        p2 = (.42 + 1.18*cos(a))*X + (.24 + 1.18*sin(a))*Z
        s.bar(p1, p2, .038, 'ember' if k == 2 else 'brass')
    s.ball(.02*X + 1.32*Z, .19, 'gold')


@edition(1210, "arxiv:1904.06019", "COVARIATE RATIO BRIDGE",
         "Five tilted silver planks tilt upward from a pale source quay to a bright sapphire target pier.",
         -25, 22, "lapis")
def covariate_ratio_bridge(s):
    s.box(-1.42*X - .52*Z, (.95, 2.2, 1.15), 'bone', edge=.05)
    s.box(1.42*X - .12*Z, (.95, 2.2, 1.95), 'lapis', edge=.05)
    for i in range(5):
        y = -.78 + i * .39
        h1 = .08 + (i % 2) * .12
        h2 = .58 + (4 - i) * .1
        s.bar(-.95*X + y*Y + h1*Z, .95*X + y*Y + h2*Z, .065, 'brass' if i != 2 else 'gold')
        s.ball(y*Y + .5*(h1 + h2)*Z, .13, 'ice' if i != 2 else 'ember')


@edition(1211, "arxiv:2501.11413", "SAMPLE SIZE HOURGLASS",
         "A brass hourglass narrows thick indigo weight beads into a compact gold core below.",
         19, 24, "brass")
def sample_size_hourglass(s):
    s.disc(-1.14*Z, 1.35, .18, 'ink')
    s.disc(1.14*Z, 1.35, .18, 'ink')
    for pt in orbit(3, 1.15):
        s.bar(pt - 1.05*Z, pt + 1.05*Z, .052, 'brass')
    for z, r, mat in ((.82, .95, 'lapis'), (.46, .62, 'ice'), (0.0, .24, 'gold'), (-.46, .58, 'jade'), (-.82, .88, 'mint')):
        s.ring(z*Z, r, .052, mat)
    for pt in orbit(6, .48):
        s.ball(pt + .72*Z, .13, 'lapis')
    s.ball(-.72*Z, .28, 'gold')


@edition(1212, "arxiv:2106.11211", "STRATUM LOCK CABINET",
         "Four stacked emerald and cobalt drawers slide out to capped brass stoppers along one vertical rail.",
         -27, 25, "jade")
def stratum_lock_cabinet(s):
    s.box(-.88*X, (1.42, 1.65, 2.35), 'ink', edge=.06)
    pulls = (.55, 1.18, .85, 1.38)
    mats = ('lapis', 'jade', 'ice', 'mint')
    for i, (dx, mat) in enumerate(zip(pulls, mats)):
        z = -.82 + i * .55
        s.box((-.45 + dx)*X + z*Z, (1.28, 1.32, .38), mat, edge=.03)
        s.ball((.2 + dx)*X + z*Z, .11, 'gold')
    s.bar(1.02*X - 1.22*Z, 1.02*X + 1.22*Z, .072, 'coral')


@edition(1213, "arxiv:2603.20000", "AMBIGUOUS LABEL CLOUD",
         "Three nested translucent rings suspend shimmering rose and ice dice over a calibrated slate dial.",
         28, 30, "rose")
def ambiguous_label_cloud(s):
    s.disc(-1.05*Z, 1.68, .22, 'ink')
    s.ticks(-1.05*Z + .14*Z, 1.32, 15, Z, .14, 'silver')
    for r, tilt, mat in ((1.15, (28, 0, 10), 'violet'), (.85, (0, 34, 40), 'ice'), (.55, (-25, 22, 0), 'rose')):
        n = unit(X*sin(tilt[1]*pi/180) + Y*sin(tilt[0]*pi/180) + Z)
        s.ring(.35*Z, r, .042, mat, n)
    for pt, m in zip(orbit(4, .42, offset=.3), ('rose', 'star', 'gold', 'ice')):
        s.box(pt + .38*Z, (.28, .28, .28), m, (25, 35, 15), edge=.03)


@edition(1214, "arxiv:2408.02581", "SAFE ENVELOPE CAGE",
         "A faceted brass boundary frame encloses an emerald core while holding an amber outlier at arm's length.",
         -24, 21, "olive")
def safe_envelope_cage(s):
    s.box(-1.12*Z, (4.0, 2.3, .18), 'carbon', edge=.06)
    s.ring(-.52*X + .05*Z, 1.12, .058, 'brass', X)
    s.ring(-.52*X + .05*Z, 1.12, .058, 'brass', Y)
    s.ring(-.52*X + .05*Z, 1.12, .058, 'gold', Z)
    s.ball(-.52*X + .05*Z, .52, 'jade')
    s.bar(.62*X + .05*Z, 1.48*X + .45*Z, .045, 'coral')
    s.ball(1.52*X + .48*Z, .28, 'ember')


@edition(1215, "arxiv:2510.07429", "SPLIT PREFERENCE SLIDER",
         "Two parallel brass vernier sliders move independently over sapphire quality and amber cost scales.",
         22, 27, "ember")
def split_preference_slider(s):
    s.box(-1.08*Z, (4.3, 2.3, .22), 'ink', edge=.07)
    for sy, pos, mat, knob in ((.58, .82, 'lapis', 'mint'), (-.58, -.68, 'bronze', 'ember')):
        s.bar(-1.68*X + sy*Y - .32*Z, 1.68*X + sy*Y - .32*Z, .072, 'silver')
        for k in range(7):
            s.box((-1.5 + k*.5)*X + sy*Y - .92*Z, (.16, .34, .1), mat, edge=.015)
        s.box(pos*X + sy*Y - .22*Z, (.52, .56, .78), knob, edge=.05)
        s.ball(pos*X + sy*Y + .32*Z, .14, 'gold')
    s.bar(.82*X + .58*Y + .32*Z, -.68*X - .58*Y + .32*Z, .042, 'gold')


@edition(1216, "arxiv:2506.14067", "ADAPTIVE ABSTAIN GATE",
         "A hinged crimson barrier rises on a threaded gold screw above a stream of passing ivory tokens.",
         -29, 23, "red")
def adaptive_abstain_gate(s):
    s.box(-1.12*Z, (4.3, 2.1, .18), 'carbon', edge=.06)
    for i in range(5):
        x = -1.55 + i * .76
        s.disc(x*X - .88*Z, .24, .18, 'mint' if i < 3 else 'bone')
    for sy in (-.88, .88):
        s.bar(.25*X + sy*Y - 1.0*Z, .25*X + sy*Y + 1.1*Z, .075, 'brass')
    s.box(.25*X + .38*Z, (.24, 1.98, .58), 'red', edge=.04)
    s.disc(.25*X + 1.15*Z, .32, .14, 'gold')


@edition(1217, "arxiv:2103.05331", "WEIGHTED URN SAMPLER",
         "A dark slate basin holds twelve spheres while brass calipers lift three bright coral specimens.",
         25, 31, "coral")
def weighted_urn_sampler(s):
    s.disc(-.92*Z, 1.72, .38, 'ink', hole=1.35)
    s.disc(-1.08*Z, 1.72, .16, 'carbon')
    for i, pt in enumerate(orbit(8, .92)):
        s.ball(pt - .75*Z, .2, 'silver' if i % 2 else 'lapis')
    for pt in orbit(3, .45, offset=.5):
        s.ball(pt + .35*Z, .23, 'coral')
        s.bar(pt + .55*Z, 1.25*Z, .045, 'gold')
    s.disc(1.28*Z, .34, .18, 'brass')


@edition(1218, "arxiv:2008.03303", "ALERT STREAM FUNNEL",
         "A wide cobalt parabolic dish channels incoming starlight beads into three sorted brass chutes.",
         -21, 24, "star")
def alert_stream_funnel(s):
    for k in range(6):
        z = .95 - k * .24
        r = 1.48 - k * .22
        s.ring(z*Z, r, .052, 'lapis' if k % 2 == 0 else 'ice')
    for i, x in enumerate((-1.15, 0.0, 1.15)):
        s.bar(-.25*Z, x*X - 1.05*Z, .055, 'brass')
        s.box(x*X - 1.12*Z, (.58, .58, .32), ('mint', 'ember', 'coral')[i], edge=.03)
    for pt in orbit(5, .85, offset=.2):
        s.ball(pt + 1.05*Z, .14, 'star')


@edition(1219, "arxiv:2502.19555", "SPECTROSCOPY QUEUE DIAL",
         "A revolving brass telescope slit singles out one burning ember star from six orbiting transients.",
         30, 26, "ember")
def spectroscopy_queue_dial(s):
    s.disc(-1.1*Z, 1.85, .2, 'ink')
    s.ring(-.2*Z, 1.42, .05, 'silver')
    for i, pt in enumerate(orbit(6, 1.42)):
        hot = i == 1
        s.ball(pt - .2*Z, .24 if hot else .14, 'ember' if hot else 'ice')
        if hot:
            s.bar(O + .65*Z, pt - .2*Z, .058, 'gold')
            s.ring(pt - .2*Z, .42, .042, 'gold', pt)
    s.disc(.68*Z, .42, .45, 'bronze')


@edition(1220, "arxiv:2612.11320", "EARLY LIGHT CURVE ARC",
         "A rising luminous gold trajectory cuts across three narrow emerald checkpoint gates near launch.",
         -26, 20, "mint")
def early_light_curve_arc(s):
    s.box(-1.12*Z, (4.3, 1.9, .18), 'carbon', edge=.06)
    s.curve(lambda t: (-1.75 + 3.5*t)*X + (-.82 + 1.85*(t**.55)*sin(pi*(.18 + .72*t)))*Z, .072, 'gold')
    for x, mat in ((-1.25, 'mint'), (-.65, 'jade'), (.05, 'ice')):
        s.ring(x*X + .12*Z, .68, .05, mat, X)
    s.ball(-1.25*X - .12*Z, .18, 'ember')


@edition(1221, "github:astrolabsoftware/fink-science", "BROKER MODULE RACK",
         "Five interchangeable teal and sapphire circuit blades slot cleanly into a heavy bronze backplane.",
         23, 25, "lapis")
def broker_module_rack(s):
    s.box(-1.05*Z, (4.2, 2.0, .24), 'bronze', edge=.06)
    s.box(.82*Y - .05*Z, (3.9, .24, 1.9), 'ink', edge=.05)
    mats = ('lapis', 'jade', 'ice', 'violet', 'mint')
    for i, mat in enumerate(mats):
        x = -1.4 + i * .7
        z = .25 if i == 2 else -.08
        s.box(x*X + z*Z, (.42, 1.38, 1.52), mat, edge=.035)
        s.bar(x*X - .72*Y + (z + .52)*Z, x*X - .72*Y + (z - .52)*Z, .038, 'gold')


@edition(1222, "arxiv:2404.17769", "TWO STAGE SIEVE",
         "Upper coarse cobalt bars and lower fine gold wires filter spheres into a compact emerald tray.",
         -24, 28, "ice")
def two_stage_sieve(s):
    s.box(-1.12*Z, (3.2, 2.2, .22), 'jade', edge=.05)
    for z, mat, count in ((.82, 'lapis', 4), (0.0, 'gold', 7)):
        s.box(z*Z, (3.4, 2.2, .12), 'ink', edge=.03)
        for i in range(count):
            x = -1.35 + 2.7 * i / (count - 1)
            s.bar(x*X - .95*Y + z*Z, x*X + .95*Y + z*Z, .042, mat)
    for i, x in enumerate((-0.9, -0.25, 0.4, 1.0)):
        s.ball(x*X + 1.18*Z, .19, 'silver' if i % 2 else 'ice')
    for x in (-0.55, 0.55):
        s.ball(x*X - .82*Z, .2, 'mint')


@edition(1223, "arxiv:2611.34954", "CONFORMAL TOOL SHELF",
         "Three bright teal tool blocks stay locked on a brass rail while faded grey blocks drop below the rim.",
         27, 22, "mint")
def conformal_tool_shelf(s):
    s.bar(-1.95*X + .18*Z, 1.95*X + .18*Z, .072, 'brass')
    for i in range(5):
        x = -1.44 + i * .72
        kept = i < 3
        z = .58 if kept else -.68
        s.box(x*X + z*Z, (.52, .72, .72), 'mint' if kept else 'silver', edge=.04)
        if kept:
            s.ball(x*X + 1.08*Z, .13, 'gold')
    s.bar(.36*X - 1.15*Z, .36*X + 1.15*Z, .052, 'coral')


@edition(1224, "arxiv:2609.32474", "SUBMODULAR FAN DECK",
         "Four distinct coloured tiles fan radially inside a brass semicircular caliper with zero overlap.",
         -28, 27, "gold")
def submodular_fan_deck(s):
    s.ring(-.35*Z, 1.62, .062, 'brass', Z, arc=(-15, 195))
    s.disc(-.35*Z, .36, .32, 'ink')
    mats = ('lapis', 'jade', 'ember', 'violet')
    for i, mat in enumerate(mats):
        ang = (22 + i * 44) * pi / 180
        p = .96 * (cos(ang)*X + sin(ang)*Y)
        s.box(p - .12*Z, (.72, .36, .88), mat, (0, 0, 22 + i*44), edge=.04)
        s.bar(-.35*Z, p - .35*Z, .035, 'gold')


@edition(1225, "arxiv:1605.04812", "SLATE MATRIX TABLET",
         "A three-by-three basalt slate grid links its diagonal tiles with intersecting brass estimation rods.",
         21, 30, "brass")
def slate_matrix_tablet(s):
    s.box(-1.05*Z, (3.6, 3.6, .2), 'carbon', edge=.06)
    for ix in range(-1, 2):
        for iy in range(-1, 2):
            diag = ix == iy
            s.box(ix*.98*X + iy*.98*Y - .58*Z, (.72, .72, .62 if diag else .32),
                  'gold' if diag else 'lapis', edge=.04)
    s.bar(-1.1*X - 1.1*Y + .18*Z, 1.1*X + 1.1*Y + .18*Z, .06, 'mint')
    s.bar(-1.1*X + 1.1*Y + .18*Z, 1.1*X - 1.1*Y + .18*Z, .048, 'brass')


@edition(1226, "github:aiueola/wsdm2022-cascade-dr", "CASCADE DOMINO LINE",
         "Four ranked cobalt dominoes fall sequentially into twin brass correction pillars.",
         -23, 24, "lapis")
def cascade_domino_line(s):
    s.box(-1.12*Z, (4.3, 1.9, .18), 'ink', edge=.06)
    tilts = (0, 12, 24, 38)
    for i, t in enumerate(tilts):
        x = -1.48 + i * .78
        s.box(x*X - .15*Z, (.32, 1.12, 1.65), 'lapis' if i < 2 else 'ice', (0, t, 0), edge=.04)
    s.bar(1.38*X - 1.0*Z, 1.38*X + .95*Z, .09, 'gold')
    s.ball(1.38*X + 1.05*Z, .22, 'mint')


@edition(1227, "github:aiueola/kdd2023-aips", "ADAPTIVE WEIGHT DIAL",
         "A split emerald and gold vernier ring trims tall inverse-propensity needles to one safe arc.",
         29, 25, "jade")
def adaptive_weight_dial(s):
    s.disc(-1.08*Z, 1.78, .22, 'ink')
    s.ring(.22*Z, 1.45, .058, 'gold', Z, arc=(0, 220))
    s.ring(.22*Z, 1.45, .058, 'coral', Z, arc=(220, 360))
    for i, pt in enumerate(orbit(8, 1.15)):
        h = .45 + (i % 4) * .28
        s.bar(pt - .95*Z, pt + (-0.95 + h)*Z, .055, 'jade' if i < 5 else 'ember')
        s.ball(pt + (-0.95 + h)*Z, .12, 'mint' if i < 5 else 'coral')


@edition(1228, "arxiv:2506.00446", "EMBEDDING ORBIT RANK",
         "A coiled violet trajectory threads floating pearl user-state beads along an ordered brass axis.",
         -31, 27, "violet")
def embedding_orbit_rank(s):
    s.bar(-1.85*X, 1.85*X, .062, 'brass')
    s.curve(lambda t: (-1.7 + 3.4*t)*X + (.82*cos(2.5*pi*t))*Y + (.82*sin(2.5*pi*t))*Z, .048, 'violet')
    for i in range(5):
        t = i / 4.0
        p = (-1.5 + 3.0*t)*X + (.82*cos(2.5*pi*t))*Y + (.82*sin(2.5*pi*t))*Z
        s.ball(p, .19, 'ice' if i % 2 == 0 else 'rose')
        s.bar((-1.5 + 3.0*t)*X, p, .028, 'silver')


@edition(1229, "arxiv:2308.14165", "LOWER TAIL CURVE",
         "A smooth sapphire bell silhouette slices its left red tail behind a sharp gold quantile blade.",
         24, 22, "coral")
def lower_tail_curve(s):
    s.box(-1.12*Z, (4.3, 1.9, .18), 'carbon', edge=.06)
    vals = (.28, .48, .85, 1.38, 1.72, 1.48, 1.02, .62, .32)
    for i, h in enumerate(vals):
        x = -1.6 + i * .4
        mat = 'coral' if i < 3 else 'lapis'
        s.box(x*X + (-1.02 + h*.5)*Z, (.3, .78, h), mat, edge=.025)
    s.box(-.62*X + .12*Z, (.08, 1.25, 2.05), 'gold', edge=.02)


@edition(1230, "github:snyk/agent-scan", "SEALED TOOL PIN",
         "Three interlocking brass padlocks secure a sapphire tool card while a red probe flags a cracked seal.",
         -22, 26, "red")
def sealed_tool_pin(s):
    s.box(-1.08*Z, (4.1, 2.1, .18), 'ink', edge=.06)
    for i, (x, mat) in enumerate(((-1.2, 'jade'), (0.0, 'lapis'), (1.2, 'red'))):
        s.box(x*X - .12*Z, (.88, .52, 1.18), mat, edge=.04)
        s.ring(x*X + .62*Z, .32, .062, 'gold' if i < 2 else 'coral', Y, arc=(0, 180 if i < 2 else 135))
        s.ball(x*X - .12*Z - .32*Y, .13, 'mint' if i < 2 else 'ember')


@edition(1231, "doi:10.17487/rfc9207", "ISSUER SEAL STAMP",
         "A heavy gold wax seal stamps an unmistakable sapphire issuer crest onto a folded ivory token.",
         26, 28, "gold")
def issuer_seal_stamp(s):
    s.box(-.82*Z, (3.2, 2.4, .24), 'cream', edge=.04)
    s.box(-.62*Z, (2.6, 1.8, .1), 'bone', edge=.02)
    s.disc(-.44*Z, .68, .22, 'lapis')
    s.ring(-.32*Z, .52, .05, 'gold')
    s.bar(.05*Z, 1.05*Z, .14, 'bronze')
    s.disc(1.12*Z, .38, .28, 'gold')


@edition(1232, "doi:10.17487/rfc8215", "NAT64 PREFIX BARRIER",
         "Twin indigo and teal bridges halt before a crimson local-prefix wall guarding an inner silver core.",
         -25, 24, "coral")
def nat64_prefix_barrier(s):
    s.box(-1.12*Z, (4.3, 2.2, .18), 'carbon', edge=.06)
    s.box(.22*X - .05*Z, (.28, 1.95, 1.82), 'red', edge=.04)
    for sy in (-.55, .55):
        s.bar(-1.75*X + sy*Y - .2*Z, -.05*X + sy*Y - .2*Z, .082, 'lapis' if sy < 0 else 'ice')
        s.ball(-.05*X + sy*Y - .2*Z, .16, 'coral')
    s.box(1.25*X - .18*Z, (.82, 1.02, 1.15), 'silver', edge=.05)
    s.ball(1.25*X + .65*Z, .2, 'mint')


@edition(1233, "arxiv:2610.26233", "HEARTBEAT PULSE COIL",
         "A luminous mint heartbeat waveform rises between three rhythmic brass metronome beads.",
         20, 23, "mint")
def heartbeat_pulse_coil(s):
    s.box(-1.12*Z, (4.4, 1.8, .18), 'ink', edge=.06)
    pts = [
        -1.85*X, -1.15*X, -.88*X + .45*Z, -.62*X - .42*Z, -.28*X + 1.18*Z,
        .05*X - .55*Z, .35*X + .38*Z, .72*X, 1.15*X + .58*Z, 1.42*X, 1.85*X,
    ]
    s.chain(pts, .062, 'mint')
    for x in (-1.15, -.28, 1.15):
        s.bar(x*X - 1.0*Z, x*X - .62*Z, .045, 'brass')
        s.ball(x*X - .58*Z, .17, 'gold')


@edition(1234, "arxiv:2609.20995", "DUPLEX ACOUSTIC ARCH",
         "Two opposing turquoise and amber sound waves interleave smoothly without colliding across a bronze bridge.",
         -27, 25, "ice")
def duplex_acoustic_arch(s):
    s.box(-1.12*Z, (4.3, 2.2, .18), 'carbon', edge=.06)
    s.curve(lambda t: (-1.72 + 3.44*t)*X + (.42*Y) + (.72*sin(2*pi*t))*Z, .065, 'ice')
    s.curve(lambda t: (-1.72 + 3.44*t)*X - (.42*Y) - (.72*sin(2*pi*t))*Z, .065, 'ember')
    for sx in (-1.72, 1.72):
        s.disc(sx*X, .48, .22, 'bronze', X)
        s.ring(sx*X, .58, .042, 'gold', X)


@edition(1235, "arxiv:2611.01953", "STEP ZERO SHIELD",
         "An upright curved obsidian and gold shield blocks a crimson dart before it crosses the starting line.",
         28, 22, "red")
def step_zero_shield(s):
    s.box(-1.12*Z, (4.2, 2.2, .18), 'carbon', edge=.06)
    s.bar(-1.75*X - .95*Z, -1.75*X + .95*Z, .055, 'silver')
    s.box(-.45*X + .08*Z, (.32, 1.72, 1.88), 'ink', (0, -8, 0), edge=.06)
    s.box(-.32*X + .08*Z, (.1, 1.38, 1.52), 'gold', (0, -8, 0), edge=.03)
    s.bar(-1.62*X + .25*Z, -.68*X + .25*Z, .068, 'coral')
    s.ball(-.65*X + .25*Z, .19, 'red')
    s.box(1.12*X - .05*Z, (.92, 1.05, 1.35), 'jade', edge=.05)

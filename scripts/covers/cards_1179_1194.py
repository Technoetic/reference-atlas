"""Sources from the 2026-12-28 citation-pin refresh across semantic-crosscheck, decision-router, epcis, and agent-cli-kit."""
from math import cos, pi, sin

from covers import O, X, Y, Z, edition, orbit


@edition(1179, "github:mapping-commons/sssom-py", "CURIE MAPPING TABLE",
         "Two parallel ivory ledgers link matching prefix tiles with crisp gold crossbars.",
         23, 27, "gold")
def curie_mapping_table(s):
    for sx, mat in ((-1.15, 'bone'), (1.15, 'silver')):
        s.box(sx*X - .25*Z, (1.15, 2.5, 1.55), 'ink', edge=.05)
        for i in range(4):
            y = -0.82 + i * .55
            s.box(sx*X + y*Y + .58*Z, (.82, .38, .12), mat, edge=.02)
    for i, m in enumerate(('gold', 'mint', 'gold', 'coral')):
        y = -0.82 + i * .55
        s.bar(-.68*X + y*Y + .64*Z, .68*X + y*Y + .64*Z, .048, m)
        s.ball(y*Y + .64*Z, .11, m)


@edition(1180, "arxiv:2504.12897", "ASTRO ONTOLOGY VAULT",
         "A tiered sapphire observatory dome houses brass version rings around a luminous star.",
         -26, 21, "lapis")
def astro_ontology_vault(s):
    s.disc(-1.05*Z, 1.85, .24, 'ink')
    for k, (r, z, mat) in enumerate(((1.55, -.65, 'lapis'), (1.22, -.15, 'jade'), (.88, .35, 'brass'))):
        s.ring(z*Z, r, .062, mat)
        for pt in orbit(6, r):
            s.ball(pt + z*Z, .085, 'gold' if k == 2 else 'ice')
    s.bar(-1.0*Z, .95*Z, .055, 'silver')
    s.ball(1.0*Z, .24, 'star')


@edition(1181, "arxiv:2207.01946", "GAIA VARIABLE CROSSMATCH",
         "Two intersecting bronze celestial hoops pair pulsing amber stars across twin catalogs.",
         32, 24, "ember")
def gaia_variable_crossmatch(s):
    s.ring(-.55*X, 1.38, .055, 'bronze', Z)
    s.ring(.55*X, 1.38, .055, 'lapis', Z)
    for i, a in enumerate((.4, 1.5, 2.7, 4.1, 5.2)):
        p1 = (-.55 + 1.38*cos(a))*X + 1.38*sin(a)*Y + .15*Z
        p2 = (.55 + 1.38*cos(a + .22))*X + 1.38*sin(a + .22)*Y - .2*Z
        s.ball(p1, .14, 'ember' if i % 2 == 0 else 'star')
        s.ball(p2, .12, 'ice')
        if i in (0, 2, 4):
            s.bar(p1, p2, .032, 'gold')


@edition(1182, "arxiv:1609.00818", "PROBABILISTIC STAR PAIR",
         "Three nested translucent error ellipses surround twin silver spheres linked by a probability bridge.",
         -31, 29, "ice")
def probabilistic_star_pair(s):
    s.box(-1.08*Z, (3.8, 2.8, .18), 'carbon', edge=.06)
    for sx, mat in ((-.82, 'ice'), (.82, 'mint')):
        for rad, z in ((.82, -.9), (.54, -.72), (.28, -.54)):
            s.ring(sx*X + z*Z, rad, .036, mat)
        s.ball(sx*X - .15*Z, .2, 'star' if sx < 0 else 'gold')
    s.curve(lambda t: (-0.82 + 1.64*t)*X + (.55*sin(pi*t))*Z, .052, 'brass')


@edition(1183, "url:https://w3.org/tr/skos-reference", "SKOS CONCEPT LATTICE",
         "A hierarchical jade pyramid connects broader and narrower concept cubes with brass rungs.",
         25, 22, "jade")
def skos_concept_lattice(s):
    apex = 1.05*Z
    mids = [-1.05*X + .12*Z, 1.05*X + .12*Z]
    bases = [-1.55*X - .82*Z, -.52*X - .82*Z, .52*X - .82*Z, 1.55*X - .82*Z]
    s.box(apex, (.78, .78, .48), 'gold', edge=.04)
    for m in mids:
        s.box(m, (.68, .68, .44), 'jade', edge=.035)
        s.bar(apex - .2*Z, m + .2*Z, .048, 'brass')
    for i, b in enumerate(bases):
        s.box(b, (.56, .56, .38), 'lapis' if i % 2 == 0 else 'mint', edge=.03)
        parent = mids[0] if i < 2 else mids[1]
        s.bar(parent - .18*Z, b + .18*Z, .04, 'silver')
    s.bar(mids[0] + .36*X, mids[1] - .36*X, .036, 'coral')


@edition(1184, "github:ernestojimenezruiz/logmap-matcher", "LOGMAP ALIGNMENT ARCH",
         "Two opposing marble columns join through a calibrated brass keystone that rejects a loose coral wedge.",
         -23, 25, "brass")
def logmap_alignment_arch(s):
    s.box(-1.12*Z, (4.1, 1.8, .2), 'ink', edge=.06)
    for sx in (-1.35, 1.35):
        s.box(sx*X - .18*Z, (.72, 1.15, 1.7), 'bone', edge=.05)
    s.curve(lambda t: (-1.35 + 2.7*t)*X + (.48 + .68*sin(pi*t))*Z, .09, 'brass')
    s.box(1.16*Z, (.44, .58, .46), 'gold', edge=.03)
    # Rejected inconsistent mapping floating off to the side
    s.box(.78*Y - .35*Z, (.48, .34, .34), 'coral', edge=.03)


@edition(1185, "arxiv:1307.5322", "MODULAR ALIGNMENT REPAIR",
         "A surgical brass frame lifts one cracked vermilion block cleanly out of an interlocked jade mosaic.",
         29, 28, "coral")
def modular_alignment_repair(s):
    for ix in range(-1, 2):
        for iy in range(-1, 2):
            bad = ix == 0 and iy == 0
            z = .58 if bad else -.55
            mat = 'coral' if bad else ('jade' if (ix + iy) % 2 == 0 else 'lapis')
            s.box(ix*.92*X + iy*.92*Y + z*Z, (.76, .76, .52), mat, edge=.04)
    # Lifting caliper tongs around the removed conflicting block
    for sx in (-1, 1):
        s.chain([sx*.44*X + .58*Z, sx*.62*X + 1.18*Z, 1.38*Z], .055, 'gold')
    s.ball(1.42*Z, .14, 'brass')


@edition(1186, "github:open-policy-agent/opa", "POLICY BRANCH GATE",
         "A dark steel turnstile splits incoming brass tracks into green allow, amber ask, and coral deny gates.",
         -27, 26, "mint")
def policy_branch_gate(s):
    s.box(-1.1*Z, (4.3, 2.6, .2), 'carbon', edge=.06)
    hub = -1.15*X - .35*Z
    s.disc(hub, .58, .72, 'ink')
    s.ring(hub + .38*Z, .55, .055, 'gold')
    branches = [
        (1.35*X + .92*Y - .35*Z, 'mint'),
        (1.48*X - .35*Z, 'ember'),
        (1.35*X - .92*Y - .35*Z, 'coral'),
    ]
    for tip, mat in branches:
        s.bar(hub, tip, .072, 'silver')
        s.box(tip, (.58, .58, .82), mat, edge=.04)


@edition(1187, "arxiv:2609.28197", "TRAJECTORY SAFETY RAIL",
         "A winding silver path threads five brass checkpoints before stopping short of a crimson cliff marker.",
         21, 23, "violet")
def trajectory_safety_rail(s):
    s.box(-1.12*Z, (4.4, 2.3, .18), 'ink', edge=.06)
    pts = [(-1.85 + .72*i)*X + (.65*sin(i * 1.05))*Y + (-.55 + .22*i)*Z for i in range(6)]
    s.tube(pts, .072, 'silver')
    for i, p in enumerate(pts):
        s.bar(p[0]*X + p[1]*Y - 1.02*Z, p, .028, 'brass')
        mat = 'coral' if i == 5 else ('mint' if i < 4 else 'ember')
        s.ring(p, .28, .048, mat, X)
        s.ball(p, .13, mat)


@edition(1188, "arxiv:2612.33482", "SCORE BIN REWEIGHT",
         "Five stepped cobalt bins adjust their heights on brass screws to match a shifted gold horizon bar.",
         -30, 20, "lapis")
def score_bin_reweight(s):
    s.box(-1.14*Z, (4.3, 1.9, .2), 'carbon', edge=.06)
    src_h = (1.15, .92, .68, .46, .32)
    tgt_h = (.45, .75, 1.12, 1.28, .92)
    for i in range(5):
        x = (i - 2) * .78
        s.box(x*X - .38*Y + (-1.02 + src_h[i]*.5)*Z, (.44, .44, src_h[i]), 'silver', edge=.03)
        s.box(x*X + .38*Y + (-1.02 + tgt_h[i]*.5)*Z, (.44, .44, tgt_h[i]), 'lapis' if i < 3 else 'ember', edge=.03)
    s.bar(-1.95*X + .38*Y + .32*Z, 1.95*X + .38*Y + .32*Z, .052, 'gold')


@edition(1189, "url:https://www.w3.org/submissions/prov-json", "PROV JSON LEDGER",
         "Connected bronze entity blocks, jade activity discs, and a brass agent crown form a provenance chain.",
         28, 25, "bronze")
def prov_json_ledger(s):
    s.box(-1.12*Z, (4.3, 2.2, .18), 'ink', edge=.06)
    e1 = -1.42*X - .25*Y - .35*Z
    act = 0*X + .15*Y - .15*Z
    e2 = 1.42*X - .25*Y + .15*Z
    ag = 0*X - .55*Y + .92*Z
    s.box(e1, (.78, .78, .65), 'bronze', edge=.04)
    s.disc(act, .56, .48, 'jade')
    s.box(e2, (.78, .78, .65), 'gold', edge=.04)
    s.disc(ag, .45, .28, 'brass')
    s.ball(ag + .25*Z, .16, 'star')
    s.bar(e1, act, .055, 'silver')
    s.bar(act, e2, .055, 'gold')
    s.bar(ag, act, .048, 'brass')


@edition(1190, "arxiv:1106.2068", "WESTFALL YOUNG PEAK",
         "A bronze crest bar sits atop shuffled slate bars, admitting only the tallest glowing emerald spire.",
         -22, 22, "mint")
def westfall_young_peak(s):
    s.box(-1.12*Z, (4.2, 2.0, .2), 'carbon', edge=.06)
    hs = (.42, .65, .58, .82, 1.72, .74, .48)
    for i, h in enumerate(hs):
        x = (i - 3) * .54
        top = i == 4
        s.box(x*X + (-1.0 + h*.5)*Z, (.34, .82, h), 'mint' if top else 'ink', edge=.03)
        if top:
            s.ball(x*X + (-1.0 + h + .18)*Z, .16, 'star')
    # Max-statistic permutation threshold bar across the null maxima
    s.bar(-1.95*X + .05*Z, 1.95*X + .05*Z, .055, 'gold')
    for sx in (-1.95, 1.95):
        s.bar(sx*X - 1.0*Z, sx*X + .08*Z, .048, 'brass')


@edition(1191, "arxiv:1603.05766", "NONZERO PERMUTATION P",
         "A brass floor rail holds a single luminous pearl strictly above zero beside stacked silver draw counters.",
         33, 21, "star")
def nonzero_permutation_p(s):
    s.box(-1.12*Z, (4.2, 2.0, .2), 'ink', edge=.06)
    # Elevated non-zero floor rail (+1 / (M+1))
    s.box(-.72*Z, (3.6, .68, .12), 'brass', edge=.02)
    s.ball(-1.35*X - .46*Z, .22, 'star')
    s.ring(-1.35*X - .46*Z, .36, .042, 'gold')
    for i in range(5):
        x = -.45 + i * .54
        h = .36 + i * .22
        s.disc(x*X + (-.65 + h*.5)*Z, .2, h, 'silver' if i < 4 else 'lapis')


@edition(1192, "doi:10.17487/rfc7638", "JWK THUMBPRINT SEAL",
         "Three interlocking brass key rings stamp a crisp hexagonal obsidian seal onto a luminous token.",
         -28, 30, "gold")
def jwk_thumbprint_seal(s):
    s.disc(-1.02*Z, 1.78, .22, 'ink')
    s.ring(-.88*Z, 1.65, .055, 'gold')
    for pt in orbit(6, 1.12):
        s.box(pt - .72*Z, (.34, .34, .34), 'brass', edge=.03)
    # Central JWK canonical hash core
    s.disc(-.12*Z, .65, .95, 'lapis')
    s.disc(.42*Z, .42, .16, 'gold')
    s.ball(.62*Z, .18, 'ember')
    for a in (0, 2*pi/3, 4*pi/3):
        p = .95*(cos(a)*X + sin(a)*Y) + .18*Z
        s.ring(p, .42, .046, 'silver', cos(a)*X + sin(a)*Y)


@edition(1193, "arxiv:2601.15690", "ACTIVE SIGNAL GAUGE",
         "A calibrated brass dial converts a hazy indigo uncertainty cloud into a focused amber pointer beam.",
         24, 24, "violet")
def active_signal_gauge(s):
    s.disc(-1.05*Z, 1.85, .2, 'carbon')
    s.ring(-.88*Z, 1.72, .055, 'brass')
    s.ticks(-.88*Z, 1.38, 24, Z, .14, 'silver')
    # Scattered uncertainty cloud beads on left
    for dx, dy, dz in ((-.95, .42, -.15), (-.72, -.38, .22), (-1.12, -.12, .35), (-.55, .28, .48)):
        s.ball(dx*X + dy*Y + dz*Z, .16, 'violet')
    # Focused needle beam on right
    s.disc(-.55*Z, .32, .45, 'ink')
    s.bar(-.2*X - .35*Z, 1.55*X + .68*Z, .068, 'gold')
    s.ball(1.58*X + .70*Z, .19, 'ember')


@edition(1194, "url:https://pypi.org/project/prov", "PROV PYTHON PARSER",
         "A brass inspection lens reads three linked provenance cubes sliding through a sapphire reader arch.",
         -25, 27, "ice")
def prov_python_parser(s):
    s.box(-1.08*Z, (4.3, 2.0, .2), 'carbon', edge=.06)
    # Three linked provenance tokens on a conveyor bar
    s.bar(-1.75*X - .72*Z, 1.75*X - .72*Z, .05, 'silver')
    for x, mat in ((-1.15, 'bronze'), (0.0, 'jade'), (1.15, 'gold')):
        s.box(x*X - .52*Z, (.68, .68, .54), mat, edge=.035)
    # Sapphire verification arch and top brass loupe
    s.ring(.18*Z, 1.15, .078, 'lapis', X)
    s.disc(.92*Z, .42, .16, 'brass')
    s.ring(.92*Z, .46, .042, 'gold')
    s.ball(.92*Z, .14, 'star')


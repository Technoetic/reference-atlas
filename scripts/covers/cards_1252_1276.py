"""Data test tools, CLI agent contracts and MCP security references (December 2026)."""
from math import cos, pi, sin

from covers import O, X, Y, Z, edition, unit


@edition(1252, "url:https://docs.getdbt.com/docs/build/data-tests", "FAILING ROWS RETURNED",
         "A grid of row tiles reports two coral failing rows, one circled in gold.",
         16, 24, "lapis")
def dbt_data_tests(s):
    s.box(-.35*Z, (5.4, 3.0, .34), 'ink', edge=.15)
    for r in range(4):
        for c in range(4):
            bad = (1, 2) if (r, c) == (1, 2) else (r, c) == (3, 1)
            colour = 'coral' if (r, c) in ((1, 2), (3, 1)) else 'bone'
            s.box(((c-1.5)*.95)*X+((r-1.5)*.62)*Y+.12*Z, (.72, .42, .22), colour, edge=.04)
    s.ring((.5)*X+(-.31)*Y+.42*Z, .34, .05, 'gold')
    s.bar(-2.1*X+1.35*Y, 2.1*X+1.35*Y, .05, 'silver')


@edition(1253, "url:https://docs.getdbt.com/docs/build/unit-tests", "SMALL FIXED INPUTS",
         "Three small fixed input blocks feed one model block through brass pipes.",
         18, 25, "jade")
def dbt_unit_tests(s):
    s.box(-.35*Z, (5.4, 3.0, .34), 'ink', edge=.15)
    for i, y in enumerate((-1.0, 0.0, 1.0)):
        p = -1.6*X + y*Y + .2*Z
        s.box(p, (.66, .46, .32), 'bone', edge=.05)
        s.bar(-1.25*X + y*Y + .2*Z, -.1*X + (y*.35)*Y + .2*Z, .045, 'brass')
    s.box(.75*X+.2*Z, (1.3, 1.5, .46), 'lapis', edge=.1)
    s.ring(.75*X+.2*Z+.45*Z, .3, .05, 'gold')


@edition(1254, "url:https://docs.greatexpectations.io/docs/core/introduction", "EXPECTATIONS FOR DATA",
         "A porcelain shelf holds three expectation seals above a row of data tiles.",
         -15, 23, "violet")
def great_expectations(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'bone', edge=.14)
    s.bar(-2.0*X+.55*Y, 2.0*X+.55*Y, .09, 'bronze')
    for i, x in enumerate((-1.3, 0, 1.3)):
        s.disc(x*X+1.0*Y+.2*Z, .34, .16, 'cream', Z)
        s.ring(x*X+1.0*Y+.34*Z, .22, .04, 'gold')
    for i in range(4):
        s.box((-1.5+.95*i)*X-1.0*Y+.15*Z, (.7, .5, .26), 'silver' if i % 2 else 'ink', edge=.04)


@edition(1255, "url:https://docs.soda.io/", "BUBBLES OVER THE DATA",
         "A bottle built from stacked rings releases small bubbles above a data tile.",
         14, 22, "mint")
def soda_bottle(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    s.disc(-1.0*X-.55*Y+.2*Z, .72, .28, 'jade', Z)
    s.disc(-1.0*X+.0*Y+.2*Z, .48, .28, 'jade', Z)
    s.disc(-1.0*X+.42*Y+.2*Z, .3, .24, 'jade', Z)
    s.disc(-1.0*X+.72*Y+.2*Z, .2, .2, 'gold', Z)
    for i, (x, y, r) in enumerate(((-.45, 1.0, .14), (-.05, 1.2, .1), (-.2, 1.45, .08))):
        s.ball(x*X+y*Y+.35*Z, r, 'bone')
    for i in range(3):
        s.box((.55+.55*i)*X-.9*Y+.15*Z, (.42, .3, .22), 'silver', edge=.03)


@edition(1256, "url:https://pgtap.org/", "TESTS TAPPED FROM SQL",
         "A brass tap drips test beads onto a stack of database discs.",
         20, 26, "jade")
def pgtap_tap(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    s.bar(-1.9*X+1.1*Y, .1*X+1.1*Y, .09, 'brass')
    s.bar(.1*X+1.1*Y, .1*X+.35*Y, .09, 'brass')
    s.disc(.1*X+.25*Y+.2*Z, .22, .16, 'silver', Z)
    for i, y in enumerate((-.1, -.35, -.6)):
        s.ball(.1*X+y*Y+.35*Z, .1, 'ice')
    for i in range(3):
        s.disc(.5*X+(-1.05-.14*i)*Y+.2*Z, .62-.08*i, .16, 'silver', Z)
    s.ring(-1.2*X-.9*Y+.3*Z, .26, .04, 'gold')


@edition(1257, "url:https://docs.cube.dev/admin/ai/evals", "KNOWN ANSWERS COMPARED",
         "A cube stands between two matching result hoops that compare an agent answer with the gold answer.",
         18, 24, "violet")
def cube_evals(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'bone', edge=.14)
    s.box(.2*Z, (.85, .85, .85), 'lapis', (0, 0, 18), .07)
    for x, mat in ((-1.6, 'jade'), (1.6, 'gold')):
        s.ring(x*X+.1*Y+.2*Z, .5, .07, mat)
        for dy in (-.14, .14):
            s.ball(x*X+(.1+dy)*Y+.3*Z, .11, 'ink')
    s.bar(-1.05*X+.1*Y+.2*Z, -.35*X+.1*Y+.2*Z, .045, 'silver')
    s.bar(1.05*X+.1*Y+.2*Z, .75*X+.1*Y+.2*Z, .045, 'silver')


@edition(1258, "url:https://zylos.ai/research/2026-12-12-unix-domain-socket-access-control-agent-supervisors",
         "SOCKET PERMISSION GATE",
         "A round socket in a dark plate sits behind a narrow keyed gate of silver bars.",
         -18, 22, "jade")
def zylos_socket(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.15)
    s.box(-1.25*X+.1*Y+.15*Z, (1.0, 2.1, .22), 'carbon', edge=.08)
    s.disc(-1.25*X+.1*Y+.34*Z, .52, .2, 'silver', Z)
    s.disc(-1.25*X+.1*Y+.48*Z, .28, .16, 'ink', Z)
    for i in range(3):
        s.bar(.05*X+(-.65+.65*i)*Y+.25*Z, .05*X+(-.65+.65*i)*Y+1.1*Y+.25*Z, .05, 'silver')
    s.ball(.7*X+.55*Y+.35*Z, .2, 'gold')
    s.box(1.35*X-.55*Y+.15*Z, (.7, .7, .22), 'jade', edge=.06)


@edition(1259, "doi:10.17487/rfc10092", "CHAINED AUTHORITY",
         "Three credential tokens hang on a brass chain, each passing a gold seal to the next.",
         15, 25, "lapis")
def rfc10092_chain(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    points = [(-1.7*X+.35*Y), (-.4*X-.15*Y), (1.1*X+.4*Y)]
    s.chain([p+.2*Z for p in points], .06, 'brass')
    for i, (x, y) in enumerate(((-1.7, .35), (-.4, -.15), (1.1, .4))):
        s.box(x*X+y*Y+.35*Z, (.72, .52, .24), 'bone' if i != 1 else 'cream', (0, 0, 8*i), .05)
        s.ball(x*X+y*Y+.56*Z, .12, 'gold')
    s.ring(1.85*X-.8*Y+.3*Z, .3, .05, 'gold')


@edition(1260, "arxiv:2605.22333", "OPEN ENDPOINTS COUNTED",
         "A wall of small server boxes shows only some carrying a lock ring.",
         -16, 23, "jade")
def remote_mcp_auth(s):
    s.box(-.35*Z, (5.4, 3.0, .34), 'ink', edge=.15)
    locked = {(0, 1), (1, 0), (1, 2), (2, 1), (3, 0), (3, 2), (4, 1)}
    for r in range(3):
        for c in range(5):
            p = ((c-2)*.95)*X+((r-1)*.85)*Y+.15*Z
            s.box(p, (.62, .56, .26), 'silver' if (c, r) in locked else 'carbon', edge=.04)
            if (c, r) in locked:
                s.ring(p+.2*Z, .2, .035, 'gold')
            else:
                s.ball(p+.2*Z, .08, 'coral')


@edition(1261, "arxiv:2510.21236", "BOUNDED EXECUTION",
         "A walking bead stays inside a square fence with one guarded gate.",
         20, 27, "violet")
def agentbound_fence(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'bone', edge=.14)
    for y in (-.85, .85):
        s.bar(-1.5*X+y*Y+.2*Z, .35*X+y*Y+.2*Z, .05, 'coral')
        s.bar(.75*X+y*Y+.2*Z, 1.5*X+y*Y+.2*Z, .05, 'coral')
    s.bar(-1.5*X-.85*Y+.2*Z, -1.5*X+.85*Y+.2*Z, .05, 'coral')
    s.bar(1.5*X-.85*Y+.2*Z, 1.5*X+.85*Y+.2*Z, .05, 'coral')
    s.ring(.55*X+.2*Z, .24, .045, 'gold')
    s.ball(-.45*X+.2*Z, .26, 'jade')
    s.bar(-.2*X-.2*Y+.2*Z, -.2*X+.2*Y+.2*Z, .02, 'silver')


@edition(1262, "arxiv:2610.40071", "THE EVIDENCE LEDGER",
         "A ledger tablet carries stacked evidence rows and a raised seal stamp.",
         -14, 24, "mint")
def ape_ledger(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    s.box(-.25*X+.05*Y+.2*Z, (2.6, 2.3, .26), 'cream', edge=.08)
    for i in range(4):
        s.bar(-1.2*X+(-.7+.45*i)*Y+.36*Z, (0.1+.08*i)*X+(-.7+.45*i)*Y+.36*Z, .04, 'silver')
    s.disc(1.15*X+.55*Y+.4*Z, .42, .22, 'gold', Z)
    s.ring(1.15*X+.55*Y+.56*Z, .24, .04, 'brass')


@edition(1263, "arxiv:2608.26130", "THE FIRST CHUNK",
         "From a tall stack of response slabs only the top slab is lifted and ringed in gold.",
         16, 24, "jade")
def first_chunk(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    for i in range(5):
        s.box(-.9*X+(-1.0+.46*i)*Y+.15*Z, (2.2, .32, .26), 'carbon' if i < 4 else 'gold', edge=.04)
    s.box(-.9*X+1.25*Y+.35*Z, (2.2, .32, .26), 'gold', edge=.04)
    s.ring(-.9*X+1.25*Y+.56*Z, .4, .05, 'gold')
    s.bar(.35*X+.75*Y+.3*Z, 1.4*X+.75*Y+.3*Z, .06, 'brass')


@edition(1264, "arxiv:2612.39352", "LOST IN TRANSLATION",
         "Two panels stand side by side while a small coral token fades from one into the other.",
         -18, 23, "violet")
def babeltox(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    s.box(-1.25*X+.05*Y+.15*Z, (1.35, 2.1, .24), 'bone', edge=.07)
    s.box(1.25*X+.05*Y+.15*Z, (1.35, 2.1, .24), 'carbon', edge=.07)
    s.ball(-1.25*X+.16*Y+.36*Z, .2, 'coral')
    s.ring(1.25*X+.16*Y+.36*Z, .2, .04, 'coral')
    s.bar(-.55*X+.16*Y+.3*Z, .55*X+.16*Y+.3*Z, .045, 'silver')
    s.ball(.0*X+.6*Y+.3*Z, .09, 'coral')


@edition(1265, "arxiv:2611.30932", "SKILLS CARRY THREATS",
         "Boxes ride a conveyor belt with one coral package marked by a warning ring.",
         -15, 25, "jade")
def skill_supply_chain(s):
    s.box(-.35*Z, (5.4, 3.0, .34), 'ink', edge=.14)
    s.bar(-2.2*X-.55*Y+.2*Z, 2.2*X-.55*Y+.2*Z, .09, 'silver')
    for i in range(5):
        s.disc((-1.9+.95*i)*X-.78*Y+.2*Z, .13, .1, 'brass', Z)
    for i, x in enumerate((-1.5, -.5, .5, 1.5)):
        mat = 'coral' if x == .5 else 'bone'
        s.box(x*X+.05*Y+.25*Z, (.66, .7, .42), mat, edge=.05)
        if x == .5:
            s.ring(x*X+.05*Y+.5*Z, .24, .04, 'gold')


@edition(1266, "arxiv:2612.25155", "ONE PAGE OF COMMANDS",
         "A single cream index sheet of command rows outweighs a tall stack of dark help pages.",
         18, 23, "lapis")
def cli_first(s):
    s.box(-.35*Z, (5.4, 3.0, .34), 'ink', edge=.15)
    for i in range(6):
        s.box(-1.35*X+(-.85+.32*i)*Y+.15*Z, (1.1, .22, .3), 'carbon', edge=.03)
    s.box(.65*X+.0*Y+.25*Z, (2.1, 2.2, .16), 'cream', (0, 0, -4), .05)
    for i in range(5):
        s.bar(-.2*X+(-.7+.42*i)*Y+.36*Z, (1.35-.12*(i % 2))*X+(-.7+.42*i)*Y+.36*Z, .045, 'lapis')
    s.ring(.65*X+1.3*Y+.4*Z, .18, .04, 'gold')


@edition(1267, "arxiv:2612.20339", "THE GAP BETWEEN CHECK",
         "A bead slips through the narrow gap between a check gate and an act gate.",
         20, 25, "violet")
def sbx_toctou(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'bone', edge=.14)
    for x, mat in ((-1.25, 'silver'), (.55, 'silver')):
        s.bar(x*X-.95*Y+.2*Z, x*X+.95*Y+.2*Z, .07, mat)
    s.ring(-1.25*X+.1*Y+.25*Z, .22, .04, 'jade')
    s.box(.55*X+.1*Y+.22*Z, (.36, .36, .2), 'ink', edge=.04)
    s.ball(-.35*X+.1*Y+.3*Z, .2, 'coral')
    s.bar(-.35*X-.25*Y+.3*Z, -.35*X+.45*Y+.3*Z, .03, 'coral')


@edition(1268, "arxiv:2610.22301", "DECLARED WITHOUT FILES",
         "A server box pulls open a hidden drawer holding a gold key.",
         -16, 24, "lapis")
def credential_laundering(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    s.box(-.75*X+.1*Y+.2*Z, (1.4, 1.9, .4), 'carbon', edge=.08)
    s.box(.35*X+.1*Y+.45*Z, (1.3, 1.1, .3), 'silver', edge=.06)
    s.bar(-.05*X+.1*Y+.56*Z, .55*X+.1*Y+.56*Z, .05, 'gold')
    s.ring(.65*X+.1*Y+.56*Z, .13, .04, 'gold')
    s.bar(-.05*X+.1*Y+.56*Z, -.05*X-.05*Y+.56*Z, .04, 'gold')


@edition(1269, "arxiv:2609.12582", "TAMPER EVIDENT RUN",
         "A chain of receipt plates has one bent link glowing ember red.",
         -14, 25, "jade")
def novafabric_chain(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    for i, x in enumerate((-1.5, 0, 1.5)):
        s.box(x*X+(-.15+.12*(i == 1))*Y+.2*Z, (.95, 1.3, .2), 'bone' if i != 1 else 'cream', (0, 0, 4*(i-1)), .05)
        s.bar(x*X+(-.6+.12*(i == 1))*Y+.34*Z, x*X+(.3+.12*(i == 1))*Y+.34*Z, .035, 'silver')
    s.bar(-1.0*X+.2*Y+.25*Z, -.55*X-.1*Y+.25*Z, .05, 'brass')
    s.bar(-.5*X-.1*Y+.25*Z, .55*X-.35*Y+.25*Z, .05, 'ember')
    s.bar(.55*X-.35*Y+.25*Z, 1.0*X+.2*Y+.25*Z, .05, 'brass')
    s.ball(0*X-.25*Y+.3*Z, .12, 'ember')


@edition(1270, "arxiv:2609.35692", "LOAD ONLY WHAT IS NEEDED",
         "Three drawers open in steps and each releases only a few token beads.",
         17, 23, "violet")
def progressive_disclosure(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    for i, x in enumerate((-1.5, 0, 1.5)):
        s.box(x*X+.25*Y+.15*Z, (.95, .85, .3), 'carbon', edge=.05)
        s.box(x*X-.15*Y+.35*Z, (.8, .3, .24), 'cream', edge=.04)
        for k in range(i+1):
            s.ball((x-.25+.5*k)*X+.62*Y+.35*Z, .11, 'gold' if k == 0 else 'jade')


@edition(1271, "arxiv:2612.22975", "KEY ON THE FIRST WRITE",
         "A gold key stamps the first write card while a later retry card stands without its mark.",
         -16, 24, "lapis")
def retry_safety(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    for i, x in enumerate((-1.5, 0, 1.5)):
        s.box(x*X-.1*Y+.2*Z, (.9, 1.3, .22), 'cream' if i == 0 else 'bone', edge=.05)
        s.ring(x*X+.35*Y+.34*Z, .2, .04, 'gold' if i == 0 else 'coral')
    s.bar(-2.1*X-1.0*Y+.3*Z, -1.85*X-.1*Y+.3*Z, .05, 'gold')
    s.ring(-2.15*X-1.1*Y+.3*Z, .13, .04, 'gold')
    s.bar(-.2*X+.8*Y+.35*Z, .35*X+.8*Y+.35*Z, .045, 'silver')
    s.bar(.35*X+.8*Y+.35*Z, .75*X+.8*Y+.35*Z, .045, 'silver')
    s.ball(.35*X+.8*Y+.35*Z, .09, 'silver')


@edition(1272, "arxiv:2612.03586", "INTENT BOUND TICKET",
         "A signed passport ticket joins a bead and its stated intent to the tool it may use.",
         -17, 25, "violet")
def intent_ticket(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'bone', edge=.14)
    s.box(-.75*X+.1*Y+.2*Z, (1.9, 1.25, .22), 'cream', (0, 0, 5), .05)
    s.ball(-1.25*X+.1*Y+.36*Z, .2, 'jade')
    s.disc(-.55*X+.35*Y+.36*Z, .26, .14, 'gold', Z)
    s.bar(-.1*X+.1*Y+.3*Z, .85*X+.1*Y+.3*Z, .05, 'brass')
    s.box(1.25*X+.1*Y+.25*Z, (.66, .9, .3), 'lapis', edge=.06)
    s.ring(1.25*X+.1*Y+.42*Z, .2, .04, 'gold')


@edition(1273, "arxiv:2612.11838", "STOPPED BEFORE IT ACTS",
         "A gate stops a bead before it reaches a tool block, checked by a pre-install seal.",
         19, 24, "jade")
def skill_mediator(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    s.ball(-1.55*X+.05*Y+.25*Z, .28, 'coral')
    for i in range(3):
        s.bar((-.55+.4*i)*X-.9*Y+.2*Z, (-.55+.4*i)*X+.9*Y+.2*Z, .055, 'silver')
    s.ring(-.35*X+.1*Y+.28*Z, .22, .045, 'gold')
    s.box(1.2*X+.05*Y+.2*Z, (.95, 1.3, .34), 'lapis', edge=.07)
    s.bar(1.2*X-.2*Y+.4*Z, 1.2*X+.1*Y+.4*Z, .045, 'gold')
    s.bar(1.2*X+.1*Y+.4*Z, 1.05*X+.3*Y+.4*Z, .045, 'gold')


@edition(1274, "doi:10.5281/zenodo.22075469", "GUARD THE SOCKET",
         "Three different pipes lead into one socket ring pinned by a gold seal.",
         15, 23, "lapis")
def ssrf_beyond_http(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'ink', edge=.14)
    centre = .1*X-.05*Y+.3*Z
    for angle in (25, 155, 270):
        a = angle*pi/180
        start = centre - 1.75*(cos(a)*X + sin(a)*Y)
        s.bar(start, centre, .07, 'brass' if angle != 155 else 'coral')
    s.ring(centre, .55, .08, 'gold')
    s.ball(centre, .24, 'jade')
    s.ball(centre+.85*X+.35*Y, .12, 'gold')


@edition(1275, "doi:10.5281/zenodo.21990776", "LOOKALIKE LETTERS FOLD",
         "Two similar glyph blocks slide together into a single folded plate ringed in gold.",
         18, 24, "violet")
def theriac_confusables(s):
    s.box(-.35*Z, (5.2, 3.0, .34), 'bone', edge=.14)
    for x, mat in ((-1.8, 'silver'), (-.85, 'cream')):
        s.box(x*X+.1*Y+.2*Z, (.62, 1.5, .22), mat, edge=.05)
        s.bar(x*X-.2*Y+.34*Z, x*X+.2*Y+.34*Z, .05, 'ink')
        s.bar(x*X+.35*Y+.34*Z, x*X+.55*Y+.34*Z, .05, 'ink')
    s.bar(.1*X+.1*Y+.25*Z, .75*X+.1*Y+.25*Z, .06, 'brass')
    s.box(1.35*X+.1*Y+.2*Z, (.7, 1.6, .26), 'jade', edge=.06)
    s.ring(1.35*X+.1*Y+.36*Z, .32, .05, 'gold')
    s.bar(1.35*X-.15*Y+.36*Z, 1.35*X+.18*Y+.36*Z, .045, 'ink')


@edition(1276, "arxiv:2609.29095", "THE DUPLICATE WRITE",
         "Behind a lost reply bead, two identical write boxes appear one after the other.",
         -16, 24, "jade")
def limbo_exactly_once(s):
    s.box(-.35*Z, (5.4, 3.0, .34), 'ink', edge=.14)
    s.ring(0*X+1.05*Y+.3*Z, .28, .05, 'silver')
    s.ball(0*X+1.05*Y+.3*Z, .13, 'coral')
    s.bar(0*X+.75*Y+.2*Z, 0*X+.35*Y+.2*Z, .04, 'silver')
    s.bar(0*X+.35*Y+.2*Z, -1.15*X-.4*Y+.2*Z, .045, 'silver')
    s.bar(0*X+.35*Y+.2*Z, 1.15*X-.4*Y+.2*Z, .045, 'silver')
    for x in (-1.15, 1.15):
        s.box(x*X-.75*Y+.25*Z, (1.05, .9, .3), 'cream', edge=.06)
        s.ring(x*X-.75*Y+.44*Z, .2, .04, 'coral' if x > 0 else 'gold')

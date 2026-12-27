"""Card scenes #1063 through #1097: agent CLI kit axis — plugins, skills, credentials, OAuth, HTTP, pooling, and API testing."""
from math import cos, pi, sin

import numpy as np

from covers import X, Y, Z, edition
from covers.shapes import flow, lathe, turned


# ---- #1063 ----------------------------------------------------------------

@edition(1063, "url:https://agent-plugins.org/", "PLUGIN SOCKETS SNAP IN",
         "Four coloured plugin cartridges plug radially into a central brass socket hub on a dark plinth.",
         24, 19, "gold")
def plugin_sockets_snap_in(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-.15*Z, .72, 1.5, 'brass', Z, hole=.3)
    s.ring(.62*Z, .74, .045, 'gold', Z)
    s.ball(.85*Z, .2, 'mint')
    for i, mat in enumerate(('jade', 'lapis', 'coral', 'violet')):
        a = pi/4 + i*pi/2
        d = cos(a)*X + sin(a)*Y
        s.bar(d*.72 - .15*Z, d*1.55 - .15*Z, .09, 'silver')
        s.box(d*1.95 - .15*Z, (.78, .78, .95), mat, angles=(0, 0, i*45 + 20), edge=.05)
        s.ball(d*1.95 + .55*Z, .11, 'star')


# ---- #1064 ----------------------------------------------------------------

@edition(1064, "url:https://agentskills.io/specification", "SKILL FOLDER UNFOLDS",
         "A cream skill booklet fans open in three hinged leaves above a jade folder spine with tab markers.",
         -21, 22, "jade")
def skill_folder_unfolds(s):
    s.box(-1.6*Z, (5.2, 2.0, .22), 'carbon', edge=.06)
    s.box(-1.15*Z, (3.4, 1.5, .3), 'jade', edge=.05)
    for i, (ang, mat) in enumerate(((-38, 'cream'), (0, 'bone'), (38, 'cream'))):
        s.box((i - 1)*1.02*X - .15*Z, (1.15, .16, 2.0), mat, angles=(0, ang, 0), edge=.03)
        for z in (.45, .05, -.35):
            s.bar((i - 1)*1.02*X - .38*X - .12*Y + z*Z, (i - 1)*1.02*X + .38*X - .12*Y + z*Z, .026, 'ink')
    for i, mat in enumerate(('ember', 'mint', 'rose')):
        s.ball((i - 1)*1.02*X + .95*Z, .12, mat)


# ---- #1065 ----------------------------------------------------------------

@edition(1065, "url:https://docs.aws.amazon.com/cli/latest/userguide/cli-authentication-credsd.html",
         "DAEMON FEEDS THE KEY",
         "A squat bronze credential daemon drum feeds a glowing key orb through a pipe into a waiting terminal block.",
         19, 18, "ember")
def daemon_feeds_the_key(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    turned(s, -1.7*X - 1.25*Z, [(.62, 0), (.78, .35), (.78, 1.55), (.55, 1.95), (.3, 2.1)], 'bronze')
    s.ring(-1.7*X + .1*Z, .8, .04, 'gold', Z)
    s.ball(-1.7*X + .95*Z, .15, 'ember')
    pipe = flow([-1.05*X + .45*Z, -.3*X - .3*Y + .8*Z, .55*X - .3*Y + .55*Z, 1.35*X + .2*Z])
    s.tube(pipe, .085, 'silver', 14, Y)
    s.ball(.15*X - .3*Y + .72*Z, .17, 'gold')
    s.box(1.85*X - .35*Z, (1.15, .9, 1.9), 'lapis', edge=.05)
    s.box(1.85*X - .48*Y + .25*Z, (.8, .08, .55), 'mint', edge=.02)


# ---- #1066 ----------------------------------------------------------------

@edition(1066, "url:https://docs.aws.amazon.com/cli/latest/userguide/cli-usage-pagination.html",
         "PAGES TURN BY TOKEN",
         "Offset bone page slabs stair upward while a gold continuation token hops from slab to slab.",
         -24, 20, "cream")
def pages_turn_by_token(s):
    s.box(-1.65*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for i in range(4):
        x, z = -1.8 + i*1.05, -1.05 + i*.52
        s.box(x*X + z*Z, (1.5, 1.25, .24), 'bone' if i % 2 == 0 else 'cream', angles=(0, 0, -7 + i*4), edge=.04)
        for dz in (-.28, .05):
            s.bar((x - .5)*X - .35*Y + (z + dz)*Z, (x + .35)*X - .35*Y + (z + dz)*Z, .028, 'lapis')
    hop = flow([-1.8*X - .55*Z, -.75*X + .55*Z, .3*X + .35*Z, 1.35*X + 1.35*Z, 2.15*X + 1.15*Z])
    s.tube(hop, .04, 'gold', 12, Y)
    s.ball(2.2*X + 1.12*Z, .17, 'ember')
    s.ring(2.2*X + 1.12*Z, .32, .03, 'mint', Y)


# ---- #1067 ----------------------------------------------------------------

@edition(1067, "url:https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sourcing-external.html",
         "EXTERNAL SOURCE DRAWS",
         "A pipe dips into an outside olive well and draws a bright credential stream up into a CLI vessel.",
         22, 17, "olive")
def external_source_draws(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.disc(-1.8*X - .85*Z, .82, 1.25, 'olive', Z, hole=.52)
    s.disc(-1.8*X - .95*Z, .5, .18, 'ice', Z)
    s.ring(-1.8*X - .2*Z, .84, .04, 'brass', Z)
    draw = flow([-1.8*X - .75*Z, -1.55*X + .75*Z, -.35*X + 1.25*Z, .85*X + .75*Z, 1.6*X + .35*Z])
    s.tube(draw, .075, 'silver', 14, Y)
    stream = flow([-1.8*X - .6*Z, -1.5*X + .8*Z, -.3*X + 1.3*Z, .9*X + .8*Z, 1.62*X + .4*Z])
    s.tube(stream, .032, 'mint', 10, Y)
    s.box(1.85*X - .45*Z, (1.05, .95, 1.8), 'lapis', edge=.05)
    s.ball(1.85*X + .62*Z, .14, 'star')


# ---- #1068 ----------------------------------------------------------------

@edition(1068, "url:https://github.blog/engineering/platform-security/behind-githubs-new-authentication-token-formats",
         "PREFIX BODY CHECKSUM",
         "A long segmented token bar shows a coral prefix block, silver body beads, and a gold checksum ring.",
         -18, 21, "coral")
def prefix_body_checksum(s):
    s.box(-1.6*Z, (5.4, 2.0, .22), 'ink', edge=.06)
    s.box(-1.95*X - .1*Z, (.95, .85, 1.15), 'coral', edge=.05)
    s.ball(-1.95*X - .48*Y + .18*Z, .13, 'cream')
    s.bar(-1.45*X - .1*Z, 1.15*X - .1*Z, .16, 'silver')
    for i in range(7):
        s.ring((-1.15 + i*.36)*X - .1*Z, .24, .032, 'lapis' if i % 2 else 'ice', X)
    s.disc(1.72*X - .1*Z, .52, .5, 'gold', X, hole=.2)
    s.ring(1.72*X - .1*Z, .64, .04, 'ember', X)
    s.ball(2.25*X + .45*Z, .12, 'mint')


# ---- #1069 ----------------------------------------------------------------

@edition(1069, "url:https://clig.dev/", "HUMANE COMMAND RAILS",
         "Twin guide rails carry friendly command beads past signpost flags toward a bright terminal gate.",
         20, 23, "mint")
def humane_command_rails(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'carbon', edge=.06)
    for side in (-1, 1):
        rail = flow([-2.35*X + side*.55*Y - .75*Z, -.8*X + side*.55*Y - .25*Z,
                     .8*X + side*.55*Y + .25*Z, 2.0*X + side*.4*Y + .55*Z])
        s.tube(rail, .05, 'brass', 12, Z)
    for i, mat in enumerate(('mint', 'star', 'rose', 'gold')):
        s.ball((-1.75 + i*1.05)*X + (-.52 + i*.34)*Z, .16, mat)
    for x, z, mat in ((-1.3, .55, 'jade'), (.15, .95, 'coral'), (1.55, 1.3, 'violet')):
        s.bar(x*X + .72*Y - 1.35*Z, x*X + .72*Y + z*Z, .045, 'silver')
        s.box((x + .28)*X + .72*Y + (z - .22)*Z, (.56, .08, .4), mat, edge=.02)


# ---- #1070 ----------------------------------------------------------------

@edition(1070, "url:https://zylos.ai/research/2026-12-17-credential-injecting-egress-proxies-sandboxed-ai-agents",
         "EGRESS GATE STAMPS KEY",
         "A sealed sandbox box sends plain request orbs through an egress tunnel where a gold stamp injects credentials.",
         -22, 19, "gold")
def egress_gate_stamps_key(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-1.75*X - .25*Z, (1.5, 1.35, 1.9), 'violet', edge=.05)
    s.ring(-1.75*X - .25*Z, .95, .035, 'silver', Y)
    s.ball(-1.75*X - .72*Y + .25*Z, .15, 'star')
    s.disc(.05*X - .1*Z, .62, 1.5, 'carbon', X, hole=.4)
    s.ring(.05*X - .1*Z, .7, .05, 'brass', X)
    # Injector stamp pressing down on the tunnel crown.
    s.bar(.05*X + .95*Z, .05*X + 1.45*Z, .07, 'gold')
    s.box(.05*X + .82*Z, (.62, .62, .26), 'ember', edge=.03)
    for x, mat in ((-.95, 'bone'), (1.15, 'gold'), (1.95, 'mint')):
        s.ball(x*X - .1*Z, .17, mat)
    s.bar(-1.0*X - .1*Z, 2.1*X - .1*Z, .035, 'silver')


# ---- #1071 ----------------------------------------------------------------

@edition(1071, "url:https://cli.github.com/manual/gh_help_formatting", "TEMPLATE SHAPES OUTPUT",
         "Rough output blocks pour through a brass template sieve and emerge as neat aligned rows below.",
         17, 24, "brass")
def template_shapes_output(s):
    s.box(-1.65*Z, (5.2, 2.1, .22), 'ink', edge=.06)
    for x, z, mat in ((-1.35, .95, 'rust'), (-.45, 1.2, 'olive'), (.5, .9, 'lapis'), (1.35, 1.15, 'violet')):
        s.box(x*X + z*Z, (.58, .58, .58), mat, angles=(12, 18, x*20), edge=.04)
    s.box(.05*Z, (3.5, 1.25, .2), 'brass', edge=.04)
    for i in range(6):
        s.disc((-1.45 + i*.58)*X + .05*Z, .17, .3, 'carbon', Z)
    for row in range(3):
        for col in range(4):
            s.box((-1.3 + col*.85)*X - .45*Y + (-.55 - row*.42)*Z, (.62, .1, .24),
                  'mint' if col == 0 else 'bone', edge=.02)


# ---- #1072 ----------------------------------------------------------------

@edition(1072, "url:https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html",
         "INJECTION HITS SHIELD",
         "A coral injection dart shatters against a round jade shield guarding a calm instruction core.",
         -20, 20, "jade")
def injection_hits_shield(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.disc(.15*X - .1*Z, 1.02, .28, 'jade', X, hole=.22)
    s.ring(.15*X - .1*Z, 1.14, .05, 'silver', X)
    s.ball(.15*X - .1*Z, .2, 'gold')
    s.ball(1.45*X - .1*Z, .36, 'star')
    s.ring(1.45*X - .1*Z, .58, .035, 'mint', X)
    s.bar(.35*X - .1*Z, 1.05*X - .1*Z, .04, 'mint')
    dart = flow([-2.35*X + .75*Z, -1.5*X + .35*Z, -.55*X - .02*Z])
    s.tube(dart, .07, 'coral', 12, Y)
    s.ball(-2.4*X + .78*Z, .15, 'ember')
    for a in (-.7, 0, .7):
        s.bar(-.5*X - .02*Z, (-1.1)*X + a*Y + (-.02 + a*.55)*Z, .035, 'rose')
        s.ball((-1.13)*X + a*Y + (-.02 + a*.58)*Z, .08, 'rose')


# ---- #1074 ----------------------------------------------------------------

@edition(1074, "url:https://node-postgres.com/features/queries", "PLACEHOLDERS HOLD VALUES",
         "A query slab carries three empty numbered sockets while value orbs wait on separate gold leads.",
         -19, 22, "lapis")
def placeholders_hold_values(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.box(-.55*X - .15*Z, (3.2, .35, 2.0), 'lapis', edge=.05)
    for z in (.62, .22, -.55):
        s.bar(-1.9*X - .22*Y + z*Z, .75*X - .22*Y + z*Z, .032, 'ice')
    for i, z in enumerate((.62, .22, -.55)):
        s.ring(.95*X - .15*Y + z*Z, .21, .045, 'gold', Y)
        s.ball(1.85*X + .35*Y + z*Z, .17, ('mint', 'rose', 'star')[i])
        lead = flow([1.05*X - .1*Y + z*Z, 1.45*X + .15*Y + z*Z, 1.72*X + .32*Y + z*Z])
        s.tube(lead, .032, 'gold', 10, Z)


# ---- #1075 ----------------------------------------------------------------

@edition(1075, "url:https://spec.openapis.org/oas/v3.2.0.html", "API MAP DRAWN ONCE",
         "A flat blueprint map links route nodes with brass paths and a compass rose at its corner.",
         18, 25, "ice")
def api_map_drawn_once(s):
    s.box(-1.55*Z, (5.0, 2.3, .22), 'lapis', edge=.05)
    nodes = [(-1.85, -.55), (-.95, .45), (-.1, -.35), (.85, .55), (1.8, -.25)]
    for (x1, y1), (x2, y2) in zip(nodes, nodes[1:]):
        s.bar(x1*X + y1*Y - 1.32*Z, x2*X + y2*Y - 1.32*Z, .045, 'gold')
    for i, (x, y) in enumerate(nodes):
        s.disc(x*X + y*Y - 1.25*Z, .24, .35, 'mint' if i % 2 else 'cream', Z, hole=.09)
    # Raised operation markers above two nodes.
    for x, y in (nodes[1], nodes[3]):
        s.bar(x*X + y*Y - 1.1*Z, x*X + y*Y - .35*Z, .04, 'silver')
        s.ball(x*X + y*Y - .28*Z, .13, 'ember')
    s.ring(1.95*X + .78*Y - 1.3*Z, .34, .035, 'gold', Z)
    s.ball(1.95*X + .78*Y - 1.28*Z, .09, 'star')


# ---- #1076 ----------------------------------------------------------------

@edition(1076, "url:https://owasp.org/API-Security", "TEN SENTRIES AT GATE",
         "Ten small sentry posts ring a central API gateway drum beneath a watchful silver halo.",
         -23, 24, "silver")
def ten_sentries_at_gate(s):
    s.disc(-1.55*Z, 2.35, .24, 'ink', Z)
    s.disc(-.35*Z, .72, 1.7, 'lapis', Z, hole=.3)
    s.ring(.55*Z, .76, .045, 'gold', Z)
    s.ball(.85*Z, .18, 'mint')
    for i in range(10):
        a = i*2*pi/10
        p = 1.85*cos(a)*X + 1.85*sin(a)*Y
        s.bar(p - 1.4*Z, p - .35*Z, .055, 'silver')
        s.ball(p - .22*Z, .13, 'coral' if i % 3 == 0 else 'ice')
    s.ring(1.15*Z, 1.35, .032, 'silver', Z)


# ---- #1077 ----------------------------------------------------------------

@edition(1077, "url:https://www.pgbouncer.org/features.html", "MANY CLIENTS FEW PIPES",
         "Six thin client streams funnel into a jade pool basin that drains through only two server pipes.",
         21, 20, "jade")
def many_clients_few_pipes(s):
    s.box(-1.7*Z, (5.4, 2.2, .22), 'carbon', edge=.06)
    lathe(s, .15*Z, [(.35, -.55), (1.15, -.25), (1.45, .25), (1.5, .55)], 'jade')
    s.disc(.45*Z, 1.32, .16, 'ice', Z)
    for i in range(6):
        a = -2.4 + i*.96
        src = 2.25*cos(a)*X + .95*sin(a)*Y + 1.35*Z
        stream = flow([src, src*.55 + .95*Z, .25*X + .55*Z])
        s.tube(stream, .045, 'mint' if i % 2 else 'star', 10, Y)
        s.ball(src, .11, 'bone')
    for x in (-.55, .55):
        s.bar(x*X - .35*Z, x*X - 1.45*Z, .11, 'brass')
        s.ring(x*X - 1.1*Z, .17, .035, 'gold', Z)


# ---- #1078 ----------------------------------------------------------------

@edition(1078, "url:https://www.pgpool.net/docs/latest/en/html/runtime-config-load-balancing.html",
         "WEIGHTED READS BALANCE",
         "A tilted balance beam deals read orbs unevenly to three replica drums by their gold weights.",
         -17, 19, "brass")
def weighted_reads_balance(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-.95*Z, .4, 1.0, 'carbon', Z)
    s.bar(-2.3*X + .75*Z, 2.3*X + .05*Z, .06, 'brass')
    s.ball(.0*X + .48*Z, .15, 'gold')
    for x, h, mat, w in ((-1.85, 1.15, 'lapis', 3), (0.0, .85, 'jade', 2), (1.85, .55, 'violet', 1)):
        s.disc(x*X + (-1.35 + h/2)*Z, .52, h, mat, Z, hole=.18)
        s.ring(x*X + (-1.3 + h)*Z, .55, .04, 'silver', Z)
        for k in range(w):
            s.ball((x - .22 + k*.22)*X - .68*Y + (-1.05 + h)*Z, .09, 'gold')
    for x, z in ((-1.85, .62), (0.0, .4), (1.85, .18)):
        s.ball(x*X + z*Z, .12, 'mint')


# ---- #1079 ----------------------------------------------------------------

@edition(1079, "url:https://www.postgresql.org/docs/17/sql-notify.html", "CHANNEL BELL RINGS OUT",
         "A brass channel bell radiates mint rings toward three listening posts on separate rails.",
         25, 21, "mint")
def channel_bell_rings_out(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'carbon', edge=.06)
    turned(s, -1.65*X - .75*Z, [(.08, 1.55), (.34, 1.35), (.52, .8), (.68, .25), (.72, 0)], 'brass')
    s.ball(-1.65*X + .92*Z, .13, 'gold')
    s.ball(-1.65*X - .85*Z, .14, 'ember')
    for r in (.55, .9, 1.25):
        s.ring(-.55*X - .1*Z, r, .032, 'mint', X, arc=(-70, 70))
    for y, z, mat in ((-.7, .65, 'jade'), (0, -.1, 'lapis'), (.7, -.85, 'violet')):
        s.bar(1.55*X + y*Y - 1.35*Z, 1.55*X + y*Y + z*Z, .055, 'silver')
        s.disc(1.55*X + y*Y + (z + .18)*Z, .3, .22, mat, Z, hole=.12)
        s.ball(1.55*X + y*Y + (z + .42)*Z, .1, 'star')


# ---- #1080 ----------------------------------------------------------------

@edition(1080, "url:https://www.postgresql.org/docs/17/sql-set-transaction.html", "ISOLATION DIAL SET",
         "A large setting dial with three detent notches locks a transaction drum between glassy walls.",
         -20, 23, "ice")
def isolation_dial_set(s):
    s.box(-1.6*Z, (5.2, 2.1, .22), 'ink', edge=.06)
    for x in (-1.55, 1.55):
        s.box(x*X - .25*Z, (.16, 1.5, 2.1), 'ice', edge=.03)
    s.disc(-.3*Z, .78, 1.15, 'lapis', Z, hole=.3)
    s.ball(.35*Z, .2, 'mint')
    s.ring(.85*Z, 1.05, .06, 'silver', Z)
    for i, mat in enumerate(('bone', 'gold', 'ember')):
        a = pi*.78 - i*pi*.42
        p = 1.05*cos(a)*X + 1.05*sin(a)*Y + .85*Z
        s.ball(p, .13, mat)
    needle = flow([.85*Z, .45*X + .62*Y + .85*Z, .72*X + .78*Y + .85*Z])
    s.tube(needle, .05, 'coral', 10, Z)
    s.ball(.85*Z, .14, 'gold')


# ---- #1081 ----------------------------------------------------------------

@edition(1081, "url:https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers",
         "REMAINING TICKS RESET",
         "A semicircular rate gauge shows remaining mint ticks, spent coral ticks, and a reset clock hand.",
         19, 20, "rose")
def remaining_ticks_reset(s):
    s.box(-1.6*Z, (5.4, 2.0, .22), 'carbon', edge=.06)
    s.disc(-.55*Z, 1.35, .35, 'ink', Y)
    s.ring(-.42*Y - .55*Z, 1.42, .05, 'silver', Y)
    for i in range(11):
        a = pi - i*pi/10
        inner = 1.02*cos(a)*X - .48*Y + (-.55 + 1.02*sin(a))*Z
        outer = 1.3*cos(a)*X - .48*Y + (-.55 + 1.3*sin(a))*Z
        s.bar(inner, outer, .045, 'mint' if i < 7 else 'coral')
    s.bar(-.48*Y - .55*Z, .62*X - .48*Y + .28*Z, .055, 'gold')
    s.ball(-.48*Y - .55*Z, .15, 'gold')
    s.ring(1.95*X + .55*Z, .42, .04, 'star', Y)
    s.bar(1.95*X + .55*Z, 1.95*X + .92*Z, .04, 'star')
    s.bar(1.95*X + .55*Z, 2.22*X + .55*Z, .04, 'star')


# ---- #1082 ----------------------------------------------------------------

@edition(1082, "url:https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.pdf",
         "FINDINGS IN ONE LEDGER",
         "An open bone ledger holds ranked finding pins in coral, gold, and mint above ruled rows.",
         -24, 22, "cream")
def findings_in_one_ledger(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for side in (-1, 1):
        s.box(side*1.12*X - .3*Z, (2.15, .22, 2.15), 'bone', angles=(0, side*-9, 0), edge=.04)
        for z in (.55, .15, -.25, -.65):
            s.bar((side*1.12 - .72)*X - .16*Y + z*Z, (side*1.12 + .72)*X - .16*Y + z*Z, .028, 'silver')
    s.bar(-.0*X - .1*Y - 1.35*Z, -.0*X - .1*Y + .85*Z, .06, 'brass')
    for x, z, mat, h in ((-1.55, .55, 'coral', .85), (-.75, .15, 'gold', .6), (.65, -.25, 'mint', .45), (1.5, -.65, 'ice', .35)):
        s.bar(x*X - .2*Y + z*Z, x*X - .2*Y + (z + h)*Z, .04, mat)
        s.ball(x*X - .2*Y + (z + h + .1)*Z, .13, mat)


# ---- #1083 ----------------------------------------------------------------

@edition(1083, "url:https://simonwillison.net/2025/Jun/16/the-lethal-trifecta", "THREE LEGS ONE TRAP",
         "Three unlike orbs for private data, untrusted content, and outward sending lock into a red triangle.",
         22, 24, "coral")
def three_legs_one_trap(s):
    s.disc(-1.55*Z, 2.3, .24, 'carbon', Z)
    pts = [(0, 1.35, 'gold'), (-1.45, -.85, 'violet'), (1.45, -.85, 'coral')]
    for (x1, y1, _), (x2, y2, _) in zip(pts, pts[1:] + pts[:1]):
        s.bar(x1*X + y1*Y - .35*Z, x2*X + y2*Y - .35*Z, .07, 'red')
    for x, y, mat in pts:
        s.ball(x*X + y*Y - .3*Z, .42, mat)
        s.ring(x*X + y*Y - .3*Z, .58, .035, 'silver', Z)
    s.ball(-.25*Z, .3, 'ember')
    s.ring(-.25*Z, .52, .04, 'red', Y)
    for x, y, _ in pts:
        s.bar(x*.45*X + y*.45*Y - .3*Z, -.25*Z, .035, 'ember')


# ---- #1084 ----------------------------------------------------------------

@edition(1084, "doi:10.17487/rfc10095", "CREDENTIALS STAY VAULTED",
         "A heavy vault drum keeps a gold credential sealed behind portcullis bars beside an API conduit.",
         -18, 18, "gold")
def credentials_stay_vaulted(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-.85*X - .15*Z, 1.05, .75, 'carbon', Y, hole=.55)
    s.ring(-.85*X - .55*Y - .15*Z, 1.08, .06, 'brass', Y)
    s.ball(-.85*X - .3*Y - .15*Z, .3, 'gold')
    for i in range(5):
        x = -1.65 + i*.4
        s.bar(x*X - .68*Y - 1.25*Z, x*X - .68*Y + .95*Z, .045, 'silver')
    s.bar(-1.85*X - .68*Y + .95*Z, .15*X - .68*Y + .95*Z, .05, 'silver')
    conduit = flow([.45*X - .75*Z, 1.15*X - .25*Y - .55*Z, 1.85*X - .35*Z])
    s.tube(conduit, .1, 'jade', 14, Y)
    s.disc(2.05*X - .3*Z, .42, .95, 'lapis', Z, hole=.16)
    s.ring(2.05*X + .2*Z, .45, .04, 'gold', Z)
    s.ball(2.05*X + .35*Z, .13, 'mint')


# ---- #1085 ----------------------------------------------------------------

@edition(1085, "doi:10.17487/rfc6749", "FOUR ROLES ONE GRANT",
         "Four role posts exchange a grant orb around a square of brass flow rails.",
         24, 21, "violet")
def four_roles_one_grant(s):
    s.disc(-1.55*Z, 2.35, .24, 'ink', Z)
    corners = [(-1.55, -1.05, 'lapis'), (1.55, -1.05, 'jade'), (1.55, 1.05, 'violet'), (-1.55, 1.05, 'coral')]
    for (x1, y1, _), (x2, y2, _) in zip(corners, corners[1:] + corners[:1]):
        s.bar(x1*X + y1*Y - .55*Z, x2*X + y2*Y - .55*Z, .05, 'brass')
        mid = ((x1 + x2)/2)*X + ((y1 + y2)/2)*Y - .45*Z
        s.ball(mid, .1, 'mint')
    for x, y, mat in corners:
        s.disc(x*X + y*Y - .55*Z, .42, 1.5, mat, Z, hole=.16)
        s.ball(x*X + y*Y + .32*Z, .14, 'star')
    s.ball(-.15*Z, .34, 'gold')
    s.ring(-.15*Z, .58, .04, 'ember', Z)


# ---- #1086 ----------------------------------------------------------------

@edition(1086, "doi:10.17487/rfc6750", "BEARER SHOWS THE PASS",
         "A cream bearer pass disc is held in a brass clamp before an open gate arch.",
         -21, 19, "cream")
def bearer_shows_the_pass(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    for side in (-1, 1):
        s.bar(1.7*X + side*.8*Y - 1.35*Z, 1.7*X + side*.8*Y + 1.1*Z, .1, 'jade')
        s.ball(1.7*X + side*.8*Y + 1.18*Z, .13, 'gold')
    s.bar(1.7*X - .8*Y + 1.1*Z, 1.7*X + .8*Y + 1.1*Z, .1, 'jade')
    s.disc(-.55*X - .1*Z, .78, .34, 'bone', Y, hole=.2)
    s.ring(-.55*X - .28*Y - .1*Z, .8, .045, 'gold', Y)
    s.ball(-.55*X - .3*Y - .1*Z, .18, 'coral')
    for side in (-1, 1):
        s.bar(-1.55*X + side*.5*Y - .1*Z, -.85*X + side*.28*Y - .1*Z, .07, 'brass')
    s.bar(-1.7*X - .55*Y - .1*Z, -1.7*X + .55*Y - .1*Z, .07, 'brass')
    s.ball(.75*X - .1*Z, .13, 'mint')


# ---- #1087 ----------------------------------------------------------------

@edition(1087, "doi:10.17487/rfc8693", "EXCHANGE NARROWS SCOPE",
         "A broad violet token ring passes through a brass funnel and leaves as a narrow mint ring.",
         18, 22, "violet")
def exchange_narrows_scope(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.ring(-1.8*X - .1*Z, .82, .09, 'violet', X)
    s.ball(-1.8*X - .1*Z, .2, 'rose')
    lathe(s, -.95*X - .1*Z, [(.78, 0), (.55, .65), (.34, 1.25), (.3, 1.7)], 'brass', axis=X)
    s.ring(.82*X - .1*Z, .34, .04, 'gold', X)
    s.ring(1.75*X - .1*Z, .42, .07, 'mint', X)
    s.ball(1.75*X - .1*Z, .14, 'star')
    for y in (-.45, .45):
        s.bar(-1.05*X + y*Y - .85*Z, -.35*X + y*.6*Y - .85*Z, .04, 'silver')


# ---- #1088 ----------------------------------------------------------------

@edition(1088, "doi:10.17487/rfc8705", "CERTIFICATE BINDS TOKEN",
         "Two certificate discs face each other in mutual handshake while a token is chained to one thumbprint.",
         -25, 20, "ice")
def certificate_binds_token(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    for x, mat in ((-1.55, 'lapis'), (1.15, 'jade')):
        s.disc(x*X - .15*Z, .82, .32, mat, X, hole=.3)
        s.ring(x*X - .15*Z, .94, .04, 'silver', X)
        s.ball(x*X - .15*Z, .17, 'star')
    for y, z in ((-.45, .35), (.45, -.65)):
        link = flow([-.85*X + y*Y + z*Z, -.2*X + y*.6*Y + (z + .15)*Z, .45*X + y*Y + z*Z])
        s.tube(link, .045, 'mint', 12, Z)
    s.ring(2.15*X + .55*Z, .4, .065, 'gold', Y)
    s.ball(2.15*X + .55*Z, .15, 'ember')
    chain = flow([1.55*X + .35*Z, 1.85*X + .62*Z, 2.05*X + .55*Z])
    s.tube(chain, .035, 'gold', 10, Y)


# ---- #1089 ----------------------------------------------------------------

@edition(1089, "doi:10.17487/rfc9110", "MEANING BEHIND METHODS",
         "Four method pillars support a shared lintel while a status beacon answers from the far side.",
         20, 18, "lapis")
def meaning_behind_methods(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for i, mat in enumerate(('jade', 'lapis', 'violet', 'bronze')):
        x = -1.95 + i*.95
        s.box(x*X - .35*Z, (.62, .85, 1.9), mat, edge=.04)
        s.ball(x*X - .48*Y + .35*Z, .1, 'cream')
    s.box(-.52*X + .72*Z, (3.9, 1.0, .34), 'silver', edge=.04)
    s.bar(1.55*X - 1.3*Z, 1.55*X + .55*Z, .06, 'brass')
    s.ball(1.55*X + .78*Z, .24, 'mint')
    s.ring(1.55*X + .78*Z, .44, .035, 'star', Y)
    s.bar(-2.2*X - .62*Y - 1.25*Z, 2.2*X - .62*Y - 1.25*Z, .04, 'gold')


# ---- #1090 ----------------------------------------------------------------

@edition(1090, "doi:10.17487/rfc9449", "PROOF WITH EVERY CALL",
         "A brass key stamp presses a fresh proof seal onto each token disc along a request rail.",
         -19, 21, "gold")
def proof_with_every_call(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.bar(-2.3*X - .75*Z, 2.3*X - .75*Z, .055, 'silver')
    for i, x in enumerate((-1.7, -.55, .6, 1.75)):
        s.disc(x*X - .45*Z, .44, .3, 'lapis' if i % 2 else 'violet', Z, hole=.16)
        s.ring(x*X - .25*Z, .3, .04, 'gold', Z)
        s.ball(x*X - .12*Z, .11, 'ember')
    s.bar(.6*X + .25*Z, .6*X + 1.3*Z, .08, 'brass')
    s.box(.6*X + .12*Z, (.78, .78, .3), 'gold', edge=.04)
    s.ring(.6*X + 1.5*Z, .3, .05, 'gold', Y)
    s.box(1.02*X + .95*Z, (.42, .12, .2), 'gold', edge=.02)


# ---- #1091 ----------------------------------------------------------------

@edition(1091, "doi:10.17487/rfc9457", "ERRORS WITH FIELDS",
         "A cracked coral problem slab is neatly divided into labelled field rows with status pins.",
         23, 19, "coral")
def errors_with_fields(s):
    s.box(-1.6*Z, (5.2, 2.0, .22), 'ink', edge=.06)
    s.box(-.35*X - .2*Z, (3.1, .32, 2.15), 'bone', angles=(6, 0, -4), edge=.04)
    s.box(-1.45*X - .42*Y + .62*Z, (.85, .1, .5), 'coral', edge=.02)
    for i, z in enumerate((.62, .18, -.26, -.7)):
        s.bar(-.75*X - .42*Y + z*Z, 1.0*X - .42*Y + z*Z, .04, 'ink')
        s.ball(1.25*X - .42*Y + z*Z, .1, ('coral', 'gold', 'mint', 'ice')[i])
    crack = flow([-1.75*X - .45*Y + .95*Z, -1.25*X - .45*Y + .45*Z, -1.55*X - .45*Y - .05*Z, -1.05*X - .45*Y - .6*Z])
    s.tube(crack, .035, 'red', 10, Y)
    s.ring(2.0*X + .45*Z, .45, .05, 'coral', Y)
    s.bar(2.0*X + .18*Z, 2.0*X + .72*Z, .05, 'coral')
    s.ball(2.0*X - .05*Z, .09, 'coral')


# ---- #1092 ----------------------------------------------------------------

@edition(1092, "doi:10.17487/rfc9651", "FIELDS WITH TYPES",
         "Three sorting bins hold list beads, dictionary pairs, and parameter tags in distinct shapes.",
         -22, 23, "olive")
def fields_with_types(s):
    s.box(-1.65*Z, (5.4, 2.2, .22), 'carbon', edge=.06)
    for x, mat in ((-1.75, 'jade'), (0.0, 'lapis'), (1.75, 'violet')):
        s.box(x*X - .95*Z, (1.35, 1.25, .28), mat, edge=.04)
        for side in (-1, 1):
            s.box((x + side*.62)*X - .45*Z, (.12, 1.25, 1.15), mat, edge=.03)
    for i in range(4):
        s.ball((-2.15 + i*.28)*X - .15*Z, .13, 'mint')
    for i in range(3):
        s.box((-.35 + i*.35)*X - .2*Z, (.24, .5, .62), 'gold', edge=.02)
        s.ball((-.35 + i*.35)*X + .28*Z, .09, 'ember')
    for i in range(3):
        s.box((1.45 + i*.32)*X - .25*Z, (.2, .12, .95), 'rose', angles=(0, 0, -14 + i*14), edge=.02)
        s.ring((1.45 + i*.32)*X + .32*Z, .13, .028, 'silver', Y)


# ---- #1093 ----------------------------------------------------------------

@edition(1093, "doi:10.17487/rfc9700", "HARDENED FLOW CHECKLIST",
         "An OAuth flow path threads through three checkpoint gates each marked with a mint check pin.",
         17, 20, "mint")
def hardened_flow_checklist(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'ink', edge=.06)
    path = flow([-2.35*X - .55*Y - .65*Z, -1.2*X + .45*Y - .15*Z, 0.0*X - .45*Y + .3*Z,
                 1.2*X + .45*Y + .7*Z, 2.35*X - .35*Y + 1.0*Z])
    s.tube(path, .06, 'violet', 14, Z)
    for x, y, z in ((-1.55, .18, -.38), (0.0, -.45, .3), (1.55, .18, .82)):
        for side in (-1, 1):
            s.bar(x*X + (y + side*.42)*Y + (z - .75)*Z, x*X + (y + side*.42)*Y + (z + .75)*Z, .055, 'silver')
        s.bar(x*X + (y - .42)*Y + (z + .75)*Z, x*X + (y + .42)*Y + (z + .75)*Z, .055, 'silver')
        check = flow([(x - .2)*X + y*Y + (z + .95)*Z, (x - .05)*X + y*Y + (z + .78)*Z, (x + .28)*X + y*Y + (z + 1.18)*Z])
        s.tube(check, .045, 'mint', 10, Y)
    s.ball(2.4*X - .35*Y + 1.02*Z, .16, 'gold')


# ---- #1094 ----------------------------------------------------------------

@edition(1094, "arxiv:2610.30157", "TWO ROUTES MEASURED",
         "A plug-in protocol track and a plain command rail race side by side toward one agent orb.",
         -20, 22, "star")
def two_routes_measured(s):
    s.box(-1.6*Z, (5.4, 2.3, .22), 'carbon', edge=.06)
    plug = flow([-2.35*X - .62*Y + .55*Z, -1.0*X - .62*Y + .85*Z, .45*X - .45*Y + .55*Z, 1.55*X - .15*Y + .25*Z])
    s.tube(plug, .085, 'lapis', 14, Z)
    for x in (-1.9, -.7, .5):
        s.ring(x*X - .6*Y + .68*Z, .24, .04, 'ice', X)
    for side in (-1, 1):
        s.bar(-2.35*X + (.55 + side*.22)*Y - .55*Z, 1.55*X + (.18 + side*.12)*Y - .35*Z, .045, 'brass')
    for i in range(5):
        s.box((-2.05 + i*.85)*X + .5*Y - .62*Z, (.3, .72, .14), 'bronze', edge=.02)
    s.ball(2.05*X + .05*Y + .1*Z, .36, 'star')
    s.ring(2.05*X + .05*Y + .1*Z, .58, .035, 'mint', Y)
    for x, mat in ((-2.35, 'ice'), (-2.35, 'gold')):
        s.ball(x*X + (-.62 if mat == 'ice' else .55)*Y + (.55 if mat == 'ice' else -.45)*Z, .13, mat)


# ---- #1095 ----------------------------------------------------------------

@edition(1095, "github:dubzzz/fast-check", "SHRINK TO SMALLEST FAIL",
         "A crowd of random test orbs shrinks down a staircase to one minimal coral counterexample.",
         24, 20, "rose")
def shrink_to_smallest_fail(s):
    s.box(-1.65*Z, (5.4, 2.2, .22), 'ink', edge=.06)
    rng = np.random.default_rng(1095)
    for i in range(16):
        x = -2.25 + rng.random()*1.5
        y = -.8 + rng.random()*1.6
        z = -.55 + rng.random()*1.55
        s.ball(x*X + y*Y + z*Z, .1 + rng.random()*.13, ('ice', 'violet', 'jade', 'bone')[i % 4])
    for i in range(4):
        x, z = -.35 + i*.68, .75 - i*.48
        s.box(x*X + (z - .55)*Z, (.6, 1.15, .24), 'silver', edge=.03)
        s.ball(x*X + (z - .25)*Z, .24 - i*.045, 'gold' if i < 3 else 'coral')
    s.ring(1.72*X - 1.0*Z, .34, .04, 'red', Y)
    s.ball(1.72*X - 1.0*Z, .13, 'coral')


# ---- #1096 ----------------------------------------------------------------

@edition(1096, "github:schemathesis/schemathesis", "SCHEMA DRIVES THE FUZZ",
         "A blueprint schema sheet launches generated test darts at three endpoint drums.",
         -18, 21, "ice")
def schema_drives_the_fuzz(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.box(-1.8*X - .1*Z, (1.35, .24, 2.1), 'lapis', angles=(0, 10, 0), edge=.04)
    for z in (.65, .25, -.15, -.55):
        s.bar(-2.3*X - .16*Y + z*Z, -1.35*X - .16*Y + z*Z, .03, 'ice')
    targets = [(1.85, .75, 'jade'), (2.05, -.1, 'gold'), (1.85, -.95, 'violet')]
    for y, z, mat in targets:
        s.disc(1.95*X + y*.45*Y + z*Z, .42, .45, mat, X, hole=.16)
        s.ring(1.72*X + y*.45*Y + z*Z, .46, .035, 'silver', X)
        dart = flow([-.95*X + .1*Z, .1*X + y*.3*Y + (z*.6)*Z, 1.55*X + y*.45*Y + z*Z])
        s.tube(dart, .04, 'ember', 10, Y)
        s.ball(-.98*X + .1*Z, .09, 'rose')
    s.ball(-.35*X + .95*Z, .12, 'mint')


# ---- #1097 ----------------------------------------------------------------

@edition(1097, "github:stripe/stripe-cli", "WEBHOOKS TUNNEL HOME",
         "Event orbs travel a violet tunnel from a distant service drum down to a local terminal box.",
         21, 19, "violet")
def webhooks_tunnel_home(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-1.85*X + .35*Z, .68, 1.15, 'violet', Z, hole=.28)
    s.ring(-1.85*X + .95*Z, .7, .045, 'silver', Z)
    s.box(-1.85*X - .72*Y + .35*Z, (1.0, .1, .3), 'cream', edge=.02)
    tunnel = flow([-1.45*X + .45*Z, -.55*X - .35*Y + .95*Z, .55*X - .35*Y + .55*Z, 1.45*X + .15*Z])
    s.tube(tunnel, .13, 'violet', 16, Y)
    inner = flow([-1.45*X + .45*Z, -.55*X - .38*Y + .95*Z, .55*X - .38*Y + .55*Z, 1.45*X + .15*Z])
    s.tube(inner, .045, 'mint', 12, Y)
    for p in (tunnel[18], tunnel[45], tunnel[72]):
        s.ball(p, .12, 'gold')
    s.box(1.9*X - .45*Z, (1.1, .95, 1.75), 'carbon', edge=.05)
    s.box(1.9*X - .5*Y + .2*Z, (.78, .08, .6), 'mint', edge=.02)
    s.ball(1.9*X - .5*Y + .68*Z, .1, 'star')

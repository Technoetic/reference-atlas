"""Card scenes #1098 through #1137: agent CLI kit v0.4.0–v0.6.0 sources — MCP security, HTTP signing, caching, voice budgets, and roadmap papers."""
from math import cos, pi, sin

from covers import X, Y, Z, edition
from covers.shapes import flow


# ---- #1098 ----------------------------------------------------------------

@edition(1098, "arxiv:2506.02040", "POISONED TOOL PULLS",
         "A glowing coral tool cartridge hangs from thin puppet strings while a small agent orb waits below on a proxy rail.",
         -20, 22, "coral")
def poisoned_tool_pulls(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.bar(-1.8*X + 1.35*Z, 1.8*X + 1.35*Z, .05, 'brass')
    for x in (-1.5, 0.0, 1.5):
        s.bar(x*X + 1.35*Z, x*X + .8*Z, .022, 'silver')
    s.box(.8*Z, (1.7, .55, .55), 'coral', angles=(0, 0, 12), edge=.05)
    s.ball(.85*X + .1*Y + .8*Z, .12, 'ember')
    s.bar(-2.0*X - .95*Z, 2.0*X - .95*Z, .06, 'silver')
    s.ball(.15*X - .95*Z, .3, 'star')
    s.ring(.15*X - .95*Z, .48, .035, 'mint', Z)
    s.ball(1.55*X - .95*Z, .17, 'gold')


# ---- #1099 ----------------------------------------------------------------

@edition(1099, "arxiv:2506.13538", "SURVEY OF MANY SERVERS",
         "A wide tray holds rows of tiny server blocks with two coral warning markers among the quiet mint ones.",
         22, 25, "mint")
def survey_of_many_servers(s):
    s.box(-1.65*Z, (5.3, 2.2, .22), 'carbon', edge=.06)
    s.box(-1.15*Z, (4.2, 1.35, .18), 'olive', edge=.05)
    for row in range(3):
        for col in range(8):
            x, y = -1.75 + col*.5, -.42 + row*.42
            hot = (row, col) in ((0, 3), (2, 6))
            s.box(x*X + y*Y - .75*Z, (.34, .26, .3), 'coral' if hot else 'mint', edge=.03)
    s.ring(1.55*X + .55*Y + .55*Z, .42, .04, 'gold', Z)
    s.ball(1.55*X + .55*Y + .55*Z, .09, 'star')


# ---- #1100 ----------------------------------------------------------------

@edition(1100, "arxiv:2508.14925", "BENCH OF POISONED TOOLS",
         "A rack of tool slots feeds a brass testing hopper where one poisoned coral tool glows brighter than the others.",
         -19, 21, "ember")
def bench_of_poisoned_tools(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for i in range(5):
        x = -1.9 + i*.55
        s.bar(x*X - .15*Y - 1.3*Z, x*X - .15*Y + .7*Z, .05, 'silver')
        s.box(x*X - .15*Y + (.78 if i == 2 else .52)*Z, (.34, .34, .34), 'coral' if i == 2 else 'bone', edge=.04)
    s.disc(1.25*X - .1*Z, .78, 1.05, 'brass', Z, hole=.42)
    s.ring(1.25*X - .1*Z, .84, .045, 'gold', Z)
    s.ball(1.25*X - .1*Z + .25*Z, .2, 'ember')
    s.bar(-.95*X - .15*Y + .55*Z, .55*X - .1*Z + .55*Z, .04, 'brass')


# ---- #1101 ----------------------------------------------------------------

@edition(1101, "arxiv:2510.23673", "GUARD RAIL AROUND MCP",
         "A round jade guard rail circles an MCP hub and stops three coral attack arrows at its rim.",
         24, 22, "jade")
def guard_rail_around_mcp(s):
    s.disc(-1.6*Z, 2.3, .24, 'carbon', Z)
    s.disc(-.35*Z, .7, 1.4, 'lapis', Z, hole=.28)
    s.ring(.35*Z, .74, .045, 'gold', Z)
    s.ball(.62*Z, .18, 'star')
    s.ring(-.15*Z, 1.62, .07, 'jade', Z)
    for i in range(3):
        a = i*2*pi/3 + .4
        hit = 1.62*cos(a)*X + 1.62*sin(a)*Y - .1*Z
        tail = 2.35*cos(a)*X + 2.35*sin(a)*Y + .35*Z
        s.tube(flow([tail, (hit + tail)/2 + .25*Z, hit]), .055, 'coral', 10, Y)
        s.ball(hit, .12, 'rose')


# ---- #1102 ----------------------------------------------------------------

@edition(1102, "arxiv:2601.01241", "WASM BOX TESTS TOOLS",
         "A glass sandbox cube encloses a mint tool core while a scanner bar sweeps along the top of its walls.",
         -22, 20, "ice")
def wasm_box_tests_tools(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    for x in (-.9, .9):
        for y in (-.9, .9):
            s.bar(x*X + y*Y - 1.35*Z, x*X + y*Y + 1.1*Z, .045, 'ice')
    for z in (-1.35, 1.1):
        for y in (-.9, .9):
            s.bar(-.9*X + y*Y + z*Z, .9*X + y*Y + z*Z, .04, 'ice')
        for x in (-.9, .9):
            s.bar(x*X - .9*Y + z*Z, x*X + .9*Y + z*Z, .04, 'ice')
    s.ball(.1*Z, .42, 'mint')
    s.ring(.1*Z, .6, .035, 'star', Z)
    s.bar(-1.3*X - 1.35*Z, 1.3*X - 1.35*Z, .05, 'brass')
    s.box(.1*X + 1.22*Z, (1.0, .12, .12), 'gold', edge=.02)
    s.ball(.68*X + 1.22*Z, .1, 'ember')


# ---- #1103 ----------------------------------------------------------------

@edition(1103, "arxiv:2601.23132", "MANIFEST SIGNED AND SHOWN",
         "A cream manifest slab bears a round wax seal tied by a brass chain beneath a clear transparency glass.",
         18, 23, "cream")
def manifest_signed_and_shown(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-.55*X - .15*Z, (2.4, .22, 2.0), 'cream', angles=(0, -8, 0), edge=.04)
    for z in (.55, .15, -.25):
        s.bar(-1.45*X - .08*Y + z*Z, .35*X - .08*Y + z*Z, .03, 'lapis')
    s.disc(.85*X - .1*Y - .25*Z, .5, .16, 'red', Y, hole=.12)
    s.ring(.85*X - .22*Y - .25*Z, .56, .045, 'gold', Y)
    s.ball(.85*X - .22*Y - .25*Z, .14, 'gold')
    s.chain([(.85*X - .1*Y + .15*Z), (1.35*X + .55*Z), (1.75*X + .95*Z), (1.75*X + 1.3*Z)], .03, 'brass')
    s.disc(1.75*X + 1.38*Z, .42, .12, 'ice', Z, hole=.08)


# ---- #1104 ----------------------------------------------------------------

@edition(1104, "arxiv:2603.21641", "CAPABILITY LADDER CUT",
         "A tall ladder of capability rungs has its top excess trimmed by a silver caliper above a small gold core.",
         20, 24, "silver")
def capability_ladder_cut(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for x in (-1.75, -1.1):
        s.bar(x*X - .4*Z, x*X + 1.85*Z, .055, 'brass')
    for i in range(6):
        z = -.25 + i*.36
        s.bar(-1.9*X + z*Z, -.95*X + z*Z, .045, 'coral' if i >= 4 else 'mint')
    s.bar(-.55*X + 1.42*Z, .45*X + 1.42*Z, .06, 'silver')
    s.box(.05*X + 1.42*Z, (.34, .6, .3), 'ice', edge=.04)
    s.ball(.05*X - .95*Z, .32, 'gold')
    s.ring(.05*X - .95*Z, .5, .04, 'gold', Z)
    s.ball(1.15*X + .35*Z, .2, 'star')


# ---- #1105 ----------------------------------------------------------------

@edition(1105, "arxiv:2604.16762", "CAP SEAL MINTS SECRET",
         "A brass stamp presses a violet capability cap onto a hidden gold secret orb inside a sealed capsule.",
         -21, 19, "violet")
def cap_seal_mints_secret(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.disc(-.65*X - .3*Z, .85, 1.5, 'violet', Z, hole=.42)
    s.ball(-.65*X - .3*Z + .2*Z, .3, 'gold')
    s.ring(-.65*X - .3*Z + .6*Z, .5, .045, 'silver', Z)
    s.bar(-.65*X + .2*Z, -1.1*X + .2*Z, .04, 'silver')
    s.bar(-.65*X + .2*Z, -.2*X + .2*Z, .04, 'silver')
    s.disc(-.65*X + .2*Z, .32, .26, 'brass', Z)
    s.ball(-.65*X + .62*Z, .13, 'gold')
    s.disc(1.25*X - .25*Z, .55, 1.45, 'lapis', Z, hole=.2)
    s.ring(1.25*X + .5*Z, .57, .04, 'mint', Z)
    s.ball(1.25*X + .8*Z, .15, 'star')


# ---- #1106 ----------------------------------------------------------------

@edition(1106, "arxiv:2609.01931", "FLIGHT RECORDER BLOCKS",
         "A black flight recorder drum links out a chain of gold audit blocks toward a bright anchored ledger post.",
         23, 21, "gold")
def flight_recorder_blocks(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-1.55*X - .15*Z, .72, 1.05, 'carbon', X, hole=.24)
    s.ring(-1.5*X - .15*Z, .8, .05, 'brass', X)
    s.ball(-1.5*X - .15*Z, .16, 'ember')
    for i in range(4):
        x = -.75 + i*.58
        s.box(x*X + (.05 + i*.1)*Z, (.42, .72, .42), 'gold' if i % 2 else 'brass', angles=(0, 0, 10), edge=.04)
        if i < 3:
            s.bar((x + .22)*X + (.05 + i*.1)*Z, (x + .36)*X + (.05 + (i + 1)*.1)*Z, .035, 'silver')
    s.bar(1.85*X - 1.35*Z, 1.85*X + 1.15*Z, .07, 'brass')
    s.disc(1.85*X + 1.15*Z, .34, .28, 'mint', Z, hole=.12)
    s.ball(1.85*X + 1.42*Z, .12, 'star')


# ---- #1107 ----------------------------------------------------------------

@edition(1107, "arxiv:2609.35659", "EACH RUN HASH CHAIN",
         "A row of run slips links end to end by small brass hash links into one sealed verification packet.",
         -18, 22, "brass")
def each_run_hash_chain(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for i in range(4):
        x = -1.85 + i*.72
        s.box(x*X - .05*Z, (.5, .9, .22), 'bone' if i % 2 else 'cream', angles=(0, 0, -6 + i*4), edge=.03)
        s.bar((x - .16)*X - .05*Z + .28*Y, (x + .16)*X - .05*Z + .28*Y, .03, 'lapis')
        if i < 3:
            s.ring((x + .36)*X + .01*Z, .16, .04, 'brass', X)
            s.ball((x + .36)*X + .01*Z, .07, 'gold')
    s.box(1.45*X + .35*Z, (.7, .95, .5), 'jade', angles=(0, 0, 9), edge=.04)
    s.bar(1.12*X + .62*Z, 1.45*X + .62*Z, .03, 'mint')
    s.bar(1.45*X + .62*Z, 1.78*X + .62*Z, .03, 'mint')
    s.ball(1.45*X + .68*Z, .13, 'star')


# ---- #1108 ----------------------------------------------------------------

@edition(1108, "arxiv:2610.38458", "MICRO VM SEALS EGRESS",
         "A compact micro-VM box shows one gold egress door where a sliding pin locks the single open port.",
         -20, 21, "ice")
def micro_vm_seals_egress(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.box(-.75*X - .2*Z, (1.8, 1.5, 1.7), 'lapis', edge=.05)
    s.disc(-.75*X - .2*Z, .78, .16, 'ice', Y, hole=.32)
    s.ring(-.75*X - .95*Z, .8, .04, 'silver', Y)
    s.ball(-.75*X - .9*Z, .16, 'star')
    s.box(1.0*X - .15*Z, (.5, .9, 1.1), 'gold', edge=.04)
    s.bar(1.0*X - 1.45*Z, 1.0*X + 1.15*Z, .07, 'brass')
    s.box(1.0*X + .55*Z, (.18, .3, .22), 'ember', edge=.03)
    s.bar(.35*X + .9*Z, 1.65*X + .9*Z, .05, 'brass')
    s.ball(1.7*X + .9*Z, .14, 'coral')
    for x in (-1.2, -.75):
        s.ball(x*X - .98*Z + .3*Z, .11, 'mint')
    s.ball(2.05*X - .9*Z, .16, 'gold')


# ---- #1109 ----------------------------------------------------------------

@edition(1109, "arxiv:2611.08516", "TENANT SHIELDS STACK",
         "Three layered shield plates divide tenant compartments so one approval key opens only a single slot.",
         -23, 22, "lapis")
def tenant_shields_stack(s):
    s.disc(-1.6*Z, 2.3, .24, 'ink', Z)
    for i, mat in enumerate(('jade', 'lapis', 'violet')):
        s.box((i - 1)*1.15*X + .15*Z, (.22, 1.5, 1.9), mat, angles=(0, 0, (-.5 + i*.5)*12), edge=.04)
        s.ring((i - 1)*1.15*X - .88*Z + .35*Z, .28, .04, 'silver', Y)
        s.ball((i - 1)*1.15*X - .82*Z + .35*Z, .12, 'gold' if i == 1 else 'ice')
    s.bar(-1.75*X - 1.1*Z, 1.75*X - 1.1*Z, .05, 'brass')
    s.box(-.95*Y - .55*Z, (.5, .3, .5), 'ember', edge=.03)
    s.ball(.05*X - .95*Y - .3*Z, .12, 'star')


# ---- #1110 ----------------------------------------------------------------

@edition(1110, "doi:10.1109/ojcs.2026.3664314", "RUNTIME ACCESS GATE",
         "A metal access gate stands before a tool rack while a silver token wheel turns to check privilege levels.",
         21, 20, "silver")
def runtime_access_gate(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for x in (-1.55, -.55):
        s.bar(x*X - .25*Y - 1.35*Z, x*X - .25*Y + 1.45*Z, .075, 'silver')
    for z in (.2, .65, 1.1):
        s.bar(-1.55*X - .25*Y + z*Z, -.55*X - .25*Y + z*Z, .04, 'brass')
    s.disc(-1.05*X - .25*Y + 1.5*Z, .34, .22, 'lapis', Y, hole=.1)
    s.ball(-1.05*X - .3*Y + 1.5*Z, .11, 'gold')
    for i in range(3):
        x = .35 + i*.6
        s.bar(x*X + .15*Y - 1.3*Z, x*X + .15*Y + 1.0*Z, .055, 'brass')
        s.box(x*X + .1*Z, (.34, .34, .34), ('mint', 'ice', 'coral')[i], angles=(0, 0, 14), edge=.04)
    s.ring(1.75*X - .35*Z, .46, .045, 'star', Y)
    s.bar(1.75*X - .35*Z, 1.75*X - .35*Z + .38*Z, .04, 'star')


# ---- #1111 ----------------------------------------------------------------

@edition(1111, "doi:10.17487/rfc5861", "STALE COPY SERVED NOW",
         "A warm lamp keeps an old goal slab on a serving tray while a fresh copy is still baking in a small oven.",
         -19, 22, "ember")
def stale_copy_served_now(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-1.25*X - .35*Z, .92, .2, 'brass', Z, hole=.06)
    s.box(-1.25*X - .25*Z + .22*Z, (.95, .8, .26), 'cream', edge=.04)
    s.ball(-1.25*X + .62*Z, .13, 'ember')
    for a in (-.6, 0, .6):
        s.bar(-1.25*X + a*.55*Y + .58*Z, -1.25*X + a*.55*Y + .88*Z, .025, 'gold')
    s.box(1.15*X - .1*Z, (1.5, 1.3, 1.35), 'carbon', edge=.05)
    s.box(1.15*X - .78*Z + .05*Z, (.95, .12, .65), 'ember', edge=.03)
    for z in (.05, .5, .95):
        s.bar(.55*X - .35*Y + z*Z, 1.75*X - .35*Y + z*Z, .025, 'silver')
    s.ball(1.15*X + .72*Z, .14, 'star')
    s.bar(.45*X + .55*Z, -.65*X + .55*Z, .04, 'mint')


# ---- #1112 ----------------------------------------------------------------

@edition(1112, "doi:10.17487/rfc8246", "IMMUTABLE SEAL ON RESPONSE",
         "A bone response tablet sits locked in a clear ice shell with a small gold padlock that holds it unchanged.",
         20, 23, "ice")
def immutable_seal_on_response(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.box(-.15*X - .15*Z, (2.4, 1.45, .42), 'bone', angles=(0, 0, 4), edge=.05)
    for z in (.32, -.05, -.42):
        s.bar(-1.1*X - .2*Y + z*Z, .8*X - .2*Y + z*Z, .035, 'lapis')
    for x in (-1.3, 1.0):
        for y in (-.55, .55):
            s.bar(x*X + y*Y - .6*Z, x*X + y*Y + .65*Z, .05, 'ice')
    s.bar(-1.3*X + .55*Y + .62*Z, 1.0*X + .55*Y + .62*Z, .045, 'ice')
    s.bar(-1.3*X - .55*Y + .62*Z, 1.0*X - .55*Y + .62*Z, .045, 'ice')
    s.disc(1.22*X - .2*Y - .1*Z, .3, .22, 'gold', Y, hole=.08)
    s.ring(1.22*X - .32*Y - .1*Z, .22, .045, 'brass', Y, arc=(0, 180))
    s.ball(1.22*X - .35*Y - .1*Z, .09, 'ember')


# ---- #1113 ----------------------------------------------------------------

@edition(1113, "doi:10.17487/rfc8707", "RESOURCE POSTCARD ROUTES",
         "A cream postcard carrying one absolute address line rides a brass rail straight to a single resource building.",
         -21, 23, "lapis")
def resource_postcard_routes(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.bar(-2.15*X - .85*Z, 1.35*X - .85*Z, .06, 'brass')
    s.box(-.75*X - .45*Z + .42*Y, (1.5, .9, .14), 'cream', angles=(0, 0, -6), edge=.03)
    s.bar(-1.3*X + .4*Y - .5*Z, -.2*X + .4*Y - .5*Z, .03, 'lapis')
    s.ball(-1.32*X + .35*Y - .42*Z, .1, 'coral')
    s.box(1.45*X - .45*Z, (1.05, 1.1, 1.85), 'lapis', edge=.05)
    s.ring(1.45*X - .45*Z, .62, .04, 'gold', Z)
    s.ball(1.45*X + .5*Z, .16, 'mint')
    s.bar(.55*X - .85*Z, 1.45*X - .85*Z, .04, 'silver')


# ---- #1114 ----------------------------------------------------------------

@edition(1114, "doi:10.17487/rfc9111", "CONDITIONAL CACHE LOCKER",
         "A row of tiny cache lockers holds stored response boxes, one door tagged with a gold If-None-Match label.",
         22, 21, "gold")
def conditional_cache_locker(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-.1*X - .25*Z, (4.0, 1.65, 1.5), 'carbon', edge=.05)
    for row in range(2):
        for col in range(5):
            x, z = -1.55 + col*.72, -.55 + row*.72
            hot = (row, col) == (1, 2)
            s.box(x*X - .92*Z + z*Z, (.52, .1, .52), 'gold' if hot else 'lapis', edge=.03)
            s.ring(x*X - .99*Z + z*Z, .12, .03, 'mint' if hot else 'silver', Y)
    s.box(-.1*X - 1.3*Y + .17*Z, (.5, .36, .36), 'cream', edge=.03)
    s.ball(-.1*X - 1.3*Y + .5*Z, .12, 'ember')
    s.ring(-.1*X - 1.45*Y + .17*Z, .24, .03, 'gold', Y)


# ---- #1115 ----------------------------------------------------------------

@edition(1115, "doi:10.17487/rfc9421", "MESSAGE SEALED IN ED25519",
         "An envelope slab is stamped by an Ed25519 key ring whose silver signature beam locks the flap shut.",
         -20, 20, "violet")
def message_sealed_in_ed25519(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.box(-.85*X - .2*Z, (2.2, .28, 1.5), 'cream', angles=(0, 10, 0), edge=.04)
    s.bar(-1.85*X - .12*Y + .55*Z, -.85*X - .12*Y - .1*Z, .04, 'silver')
    s.bar(.15*X - .12*Y + .55*Z, -.85*X - .12*Y - .1*Z, .04, 'silver')
    s.disc(-.85*X - .22*Y - .1*Z, .24, .1, 'red', Y, hole=.06)
    s.ring(.95*X + .15*Z, .55, .055, 'gold', X)
    s.bar(.95*X + .15*Z, .95*X + .95*Z, .05, 'gold')
    s.ball(.95*X + 1.0*Z, .15, 'star')
    s.tube(flow([.95*X - .15*Z, .15*X - .25*Y - .05*Z, -.65*X - .2*Y - .05*Z]), .04, 'mint', 10, Z)
    s.ball(1.85*X - .75*Z, .15, 'violet')


# ---- #1116 ----------------------------------------------------------------

@edition(1116, "doi:10.17487/rfc9530", "CONTENT DIGEST IMPRINT",
         "A document block presses into a wax pad and leaves a short sha-256 digest imprint beside the seal.",
         19, 24, "coral")
def content_digest_imprint(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-1.15*X - .15*Z, (1.6, .22, 1.75), 'bone', angles=(0, 12, 0), edge=.04)
    for z in (.5, .1, -.3, -.7):
        s.bar(-1.75*X - .06*Y + z*Z, -.55*X - .06*Y + z*Z, .03, 'silver')
    s.disc(.55*X - .3*Z, .82, .2, 'red', Z)
    s.ring(.55*X - .3*Z, .5, .05, 'coral', Z)
    for i in range(8):
        a = i*pi/4
        s.ball(.55*X - .3*Z + .3*Z + .3*(cos(a)*X + sin(a)*Y), .075, 'gold')
    s.bar(.55*X + .9*Z, .55*X + 1.45*Z, .06, 'brass')
    s.box(.55*X + 1.5*Z, (.5, .5, .22), 'brass', edge=.03)
    s.ball(1.75*X + .55*Z, .14, 'star')


# ---- #1117 ----------------------------------------------------------------

@edition(1117, "doi:10.17487/rfc9728", "PROTECTED RESOURCE SIGN",
         "A tall signpost beside a locked resource gate points to a small metadata plaque hanging from a silver ring.",
         -22, 22, "silver")
def protected_resource_sign(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.bar(-1.45*X - .2*Z, -1.45*X + 1.75*Z, .07, 'brass')
    s.box(-.65*X + 1.35*Z, (1.25, .18, .55), 'mint', angles=(0, 0, 10), edge=.03)
    s.ring(-1.45*X + 1.75*Z, .22, .04, 'silver', X)
    s.ball(-1.45*X + 1.95*Z, .1, 'gold')
    s.ring(.55*X + 1.5*Z, .26, .045, 'silver', X)
    s.box(.55*X + .95*Z, (.9, .14, .62), 'cream', edge=.03)
    for z in (1.1, .9, .7):
        s.bar(.18*X - .09*Y + z*Z, .92*X - .09*Y + z*Z, .025, 'lapis')
    s.box(1.35*X - .35*Z, (.9, 1.4, 1.3), 'lapis', edge=.05)
    s.disc(1.35*X - .98*Z - .35*Z, .3, .14, 'gold', Y, hole=.08)
    s.ball(1.35*X + .55*Z, .15, 'star')


# ---- #1118 ----------------------------------------------------------------

@edition(1118, "doi:10.18653/2026.emnlp-demos.20", "THREE STAGES OF SHIELD",
         "Three shield plates in a row filter a passing orb stage by stage — description, parameter, then response.",
         20, 21, "jade")
def three_stages_of_shield(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for i, (x, mat) in enumerate(((-1.45, 'jade'), (0.0, 'mint'), (1.45, 'ice'))):
        s.disc(x*X - .25*Z + .15*Y, .82 - i*.08, .22, mat, Y, hole=.3)
        s.ring(x*X - .38*Z + .15*Y, .88 - i*.08, .045, 'silver', Y)
        s.ball(x*X - .42*Z + .15*Y, .12, 'gold')
    s.tube(flow([-2.25*X + .15*Y + .2*Z, -1.45*X + .15*Y + .1*Z, .15*Y - .05*Z,
                 1.45*X + .15*Y - .12*Z, 2.2*X + .15*Y - .15*Z]), .04, 'coral', 10, Z)
    s.ball(-2.25*X + .15*Y + .2*Z, .13, 'coral')
    s.ball(2.2*X + .15*Y - .15*Z, .13, 'star')


# ---- #1119 ----------------------------------------------------------------

@edition(1119, "github:cdalar/sandbox-proxy", "SANDBOX PROXY ALLOWS",
         "A sandbox box sends a request orb through a brass proxy gate that checks two allowlist tags before opening.",
         23, 21, "jade")
def sandbox_proxy_allows(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-1.6*X - .25*Z, (1.5, 1.35, 1.7), 'lapis', edge=.05)
    s.disc(-1.6*X - .25*Z, .72, .14, 'ice', Y, hole=.3)
    s.ball(-1.6*X - .29*Y - .25*Z, .14, 'star')
    for y in (-.55, .55):
        s.bar(.15*X + y*Y - 1.35*Z, .15*X + y*Y + 1.4*Z, .07, 'brass')
    s.bar(.15*X - .55*Y + 1.32*Z, .15*X + .55*Y + 1.32*Z, .06, 'brass')
    for i, y in enumerate((-.28, .28)):
        s.box(.15*X + y*Y + .8*Z, (.3, .3, .34), 'mint' if i == 0 else 'gold', edge=.03)
    rail = flow([-1.0*X - .1*Y - .65*Z, .15*X - .05*Y - .55*Z, 1.35*X + .05*Z, 2.1*X + .1*Y + .35*Z])
    s.tube(rail, .045, 'mint', 10, Z)
    s.ball(-1.05*X - .1*Y - .65*Z, .13, 'coral')
    s.ball(2.1*X + .1*Y + .35*Z, .14, 'star')


# ---- #1120 ----------------------------------------------------------------

@edition(1120, "github:dmytrosytnyk/claw-wrap", "CLAW WRAP HOLDS SECRET",
         "A hinged metal claw wraps around a warm secret amulet and hands it only to a signed host daemon stamp.",
         -20, 19, "ember")
def claw_wrap_holds_secret(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.ball(-1.35*X - .15*Z, .5, 'gold')
    s.ring(-1.35*X - .15*Z, .68, .04, 'ember', Z)
    for a in (-1.05, -.55, -.15, .35):
        d = cos(a)*X + sin(a)*Y
        p = -1.35*X - .15*Z + .62*d
        s.tube(flow([-1.35*X - .15*Z + .2*d, p + .15*Z, -1.35*X + .35*Z + .62*d]), .04, 'silver', 8, Z)
    s.box(1.25*X - .15*Z, (1.45, 1.15, 1.25), 'carbon', edge=.05)
    s.disc(1.25*X - .78*Z - .15*Z, .4, .16, 'red', Y, hole=.1)
    s.ring(1.25*X - .9*Z - .15*Z, .44, .04, 'gold', Y)
    s.bar(1.15*X - .95*Z - .15*Z, 1.15*X - .95*Z + .85*Z, .05, 'gold')
    s.ball(1.15*X - .95*Z + .9*Z, .13, 'star')
    s.bar(-.45*X - .15*Z, .45*X - .15*Z, .05, 'mint')


# ---- #1121 ----------------------------------------------------------------

@edition(1121, "github:keycardai/egress-proxy", "KEYCARD EGRESS TOKEN",
         "A keycard slot on an egress tunnel reads a policy card and turns a token exchange wheel behind it.",
         -21, 21, "gold")
def keycard_egress_token(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-1.05*X - .15*Z, .95, 1.55, 'carbon', X, hole=.45)
    s.ring(-1.05*X - .15*Z, 1.0, .05, 'brass', X)
    s.ball(-1.05*X - .15*Z, .18, 'star')
    s.box(-2.05*X + .55*Y - .1*Z, (1.2, .12, .72), 'lapis', angles=(0, 0, -12), edge=.03)
    s.bar(-2.5*X + .55*Y + .02*Z, -1.75*X + .55*Y + .02*Z, .03, 'gold')
    s.box(-1.05*X - .72*Y - .15*Z, (.5, .16, .3), 'mint', edge=.03)
    s.ring(1.15*X - .1*Z, .62, .05, 'gold', X)
    s.ball(1.15*X - .1*Z, .2, 'violet')
    for i in range(4):
        a = i*pi/2 + .4
        s.bar(1.15*X - .1*Z, 1.15*X - .1*Z + .6*(cos(a)*Y + sin(a)*Z), .035, 'silver')
    s.ball(2.05*X + .45*Z, .14, 'mint')


# ---- #1122 ----------------------------------------------------------------

@edition(1122, "github:rpagliuca/secrets-broker", "BROKER BINDS SECRET HOST",
         "A small broker cabinet matches a host nameplate to one secret vial and binds them together with a silver clamp.",
         -19, 22, "violet")
def broker_binds_secret_host(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-1.45*X - .25*Z, (1.25, 1.0, 1.55), 'carbon', edge=.05)
    for z in (-.95, -.55, -.15):
        s.box(-1.45*X - .78*Z + z*Z, (.95, .1, .26), 'bone', edge=.02)
    s.ball(-1.45*X + .62*Z, .15, 'ember')
    s.box(.05*X - .15*Z, (.85, .14, .62), 'lapis', edge=.03)
    s.bar(-.28*X - .25*Y + .15*Z, .38*X - .25*Y + .15*Z, .035, 'gold')
    s.disc(.75*X - .15*Z, .26, 1.25, 'violet', Z, hole=.08)
    s.ball(.75*X + .46*Z, .13, 'gold')
    s.bar(-.35*X - .3*Y - .1*Z, -.35*X - .3*Y + .75*Z, .045, 'silver')
    s.bar(-.35*X - .3*Y + .75*Z, 1.05*X - .3*Y + .75*Z, .045, 'silver')
    s.bar(1.05*X - .3*Y + .75*Z, 1.05*X - .3*Y - .1*Z, .045, 'silver')
    s.ball(1.75*X + .25*Z, .16, 'mint')


# ---- #1123 ----------------------------------------------------------------

@edition(1123, "github:technopoetic/credproxy", "SENTINEL SWAP AT PROXY",
         "A ceramic sentinel token enters a proxy slot and emerges on the far side as a real glowing gold key orb.",
         22, 20, "gold")
def sentinel_swap_at_proxy(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.disc(-.1*X - .1*Z, .82, 1.45, 'jade', X, hole=.34)
    s.ring(-.1*X - .1*Z, .9, .05, 'brass', X)
    s.ball(-.1*X - .1*Z, .16, 'mint')
    s.box(-1.85*X - .1*Y - .05*Z, (.55, .55, .16), 'cream', angles=(0, 20, 0), edge=.03)
    s.ball(-1.85*X - .1*Y - .05*Z, .11, 'ice')
    s.ball(1.55*X - .1*Y - .05*Z, .32, 'gold')
    s.ring(1.55*X - .1*Y - .05*Z, .48, .04, 'ember', X)
    s.bar(-1.4*X - .1*Y - .05*Z, 1.15*X - .1*Y - .05*Z, .05, 'silver')
    s.ball(2.1*X + .35*Z, .13, 'star')


# ---- #1124 ----------------------------------------------------------------

@edition(1124, "url:https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html",
         "REQUEST REFUSES INNER ROOM",
         "A request marble rolls toward a silver gate that turns it away from a dark private inner door.",
         20, 22, "silver")
def request_refuses_inner_room(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(.95*X + .55*Y - .35*Z, (1.1, .16, 1.6), 'carbon', edge=.05)
    s.ring(.95*X + .45*Y - .35*Z, .2, .04, 'red', Y)
    s.box(.95*X + .45*Y + .25*Z, (.6, .1, .12), 'coral', edge=.02)
    s.bar(-.35*X - .5*Y - 1.35*Z, -.35*X - .5*Y + 1.35*Z, .07, 'silver')
    s.bar(-.9*X - .5*Y + .85*Z, .2*X - .5*Y + .85*Z, .055, 'silver')
    s.bar(-.9*X - .5*Y - .45*Z, .2*X - .5*Y - .45*Z, .055, 'silver')
    path = flow([-2.15*X - .25*Y - .65*Z, -1.1*X - .35*Y - .55*Z, -.55*X - .5*Y - .35*Z,
                 -1.0*X + .55*Y + .15*Z, -1.85*X + .85*Y + .55*Z])
    s.tube(path, .045, 'mint', 10, Z)
    s.ball(-2.15*X - .25*Y - .65*Z, .14, 'star')
    s.ball(-1.9*X + .85*Y + .58*Z, .12, 'ice')


# ---- #1125 ----------------------------------------------------------------

@edition(1125, "url:https://cwe.mitre.org/data/definitions/918.html", "WEAKNESS 918 CATALOGUED",
         "An open bone catalog drawer stamped 918 holds a curled coral arrow that loops back into its own cabinet.",
         -18, 23, "coral")
def weakness_918_catalogued(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-.35*X - .2*Z, (3.4, 1.5, 1.15), 'bone', edge=.05)
    s.box(-.35*X - .85*Y - .05*Z, (2.6, .12, .72), 'cream', edge=.03)
    for i in range(3):
        s.box((-1.2 + i*.85)*X - .55*Y - .05*Z, (.34, .3, .36), ('lapis', 'coral', 'jade')[i], edge=.03)
    s.box(1.35*X - .15*Z, (.28, .95, 1.2), 'brass', angles=(0, 0, 8), edge=.03)
    s.bar(1.2*X - .7*Y + .2*Z, 1.5*X - .7*Y + .2*Z, .035, 'ink')
    loop = flow([-.95*X + .95*Z, .35*X + 1.45*Z, .95*X + .95*Z, .45*X + .55*Z, -.55*X + .65*Z])
    s.tube(loop, .06, 'coral', 12, Y)
    s.ball(-.55*X + .65*Z, .14, 'ember')
    s.ring(.1*X + .15*Z, .5, .04, 'rose', Y)


# ---- #1126 ----------------------------------------------------------------

@edition(1126, "url:https://datatracker.ietf.org/doc/draft-das-agent-network-egress-finality",
         "DIALED ADDRESS PINNED",
         "A DNS globe hands an address bead to a dial where a brass pin locks the dialed socket before it opens.",
         -20, 21, "ice")
def dialed_address_pinned(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.ball(-1.45*X, .65, 'lapis')
    s.ring(-1.45*X, .82, .04, 'silver', Z)
    for a in (.2, 1.5, 2.7, 4.1):
        s.bar(-1.45*X, -1.45*X + .62*(cos(a)*X + sin(a)*Y), .025, 'ice')
    s.disc(.75*X - .2*Z, .88, .3, 'silver', Z, hole=.16)
    s.ring(.75*X - .2*Z, .95, .045, 'brass', Z)
    s.ticks(.75*X - .02*Z, .62, 12, Z, .14, 'gold')
    s.ball(.75*X - .2*Z + .45*Z, .22, 'ember')
    s.bar(.75*X + .55*Z, .75*X + 1.35*Z, .06, 'brass')
    s.box(.75*X + 1.4*Z, (.3, .3, .24), 'gold', edge=.03)
    s.ball(-.35*X + .5*Z, .13, 'star')
    s.bar(-.75*X - .05*Z, -.15*X + .35*Z, .035, 'mint')


# ---- #1127 ----------------------------------------------------------------

@edition(1127, "url:https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header",
         "ONE KEY ONE DELIVERY",
         "Two identical parcel boxes wait at a doorway where a single brass key lets only one of them through.",
         -21, 22, "gold")
def one_key_one_delivery(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for z in (-1.35, 1.3):
        s.bar(1.05*X - .35*Y + z*Z, 1.05*X + .35*Y + z*Z, .06, 'silver')
    s.bar(1.05*X - .35*Y + 1.3*Z, 1.05*X + .35*Y + 1.3*Z, .06, 'silver')
    s.box(-1.05*X - .75*Y - .3*Z, (1.15, .85, .9), 'cream', edge=.04)
    s.bar(-1.5*X - .75*Y - .05*Z, -.6*X - .75*Y - .05*Z, .03, 'lapis')
    s.box(-1.05*X + .2*Y - .3*Z, (1.15, .85, .9), 'cream', edge=.04)
    s.bar(-1.5*X + .2*Y - .05*Z, -.6*X + .2*Y - .05*Z, .03, 'lapis')
    s.ring(.1*X + 1.25*Z, .3, .05, 'gold', X)
    s.bar(.1*X + 1.25*Z, .1*X + .55*Z, .05, 'gold')
    s.box(.1*X + .5*Z, (.22, .22, .22), 'gold', edge=.03)
    s.ball(1.75*X + .65*Z, .14, 'mint')
    s.bar(.25*X - .3*Y + .35*Z, 1.02*X - .3*Y + .35*Z, .04, 'mint')


# ---- #1128 ----------------------------------------------------------------

@edition(1128, "url:https://dom.spec.whatwg.org/", "ABORT SIGNAL STOPS TREE",
         "A branching DOM tree carries a glowing AbortController lamp at its root that stops a running ticker.",
         -19, 20, "jade")
def abort_signal_stops_tree(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.bar(-.1*Y - 1.35*Z, -.1*Y + 1.1*Z, .075, 'brass')
    for x, z in ((-1.5, .6), (1.5, .6), (-.9, -.4), (.9, -.4)):
        s.tube(flow([-.1*Y + .9*Z, x*.45*X - .1*Y + .85*Z, x*X - .1*Y + (z + .2)*Z]), .045, 'silver', 10, Z)
        s.box(x*X - .1*Y + z*Z, (.5, .3, .42), 'bone' if z > 0 else 'cream', edge=.03)
    s.disc(-.1*Y + 1.25*Z, .3, .2, 'red', Z, hole=.1)
    s.ball(-.1*Y + 1.4*Z, .12, 'rose')
    s.ring(1.95*X + .55*Z, .32, .045, 'mint', Y)
    s.bar(1.95*X + .55*Z, 1.95*X + .75*Z, .04, 'ember')
    s.ball(1.95*X + .55*Z - .06*Y, .1, 'ink')


# ---- #1129 ----------------------------------------------------------------

@edition(1129, "url:https://genai.owasp.org/resource/cheatsheet-a-practical-guide-for-securely-using-third-party-mcp-servers-1-0",
         "THIRD PARTY MCP CHECKLIST",
         "A clipboard checklist stands beside a packed MCP toolbox whose lid is sealed with a jade approval tab.",
         21, 22, "jade")
def third_party_mcp_checklist(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-1.2*X - .15*Z + .25*Y, (1.35, .16, 1.9), 'cream', angles=(0, 0, -7), edge=.04)
    s.box(-1.2*X + .21*Y + 1.05*Z, (.5, .14, .26), 'brass', edge=.03)
    for i in range(4):
        z = .55 - i*.42
        s.bar(-1.62*X + .35*Y + z*Z, -1.5*X + .35*Y + z*Z, .05, 'lapis')
        s.bar(-1.42*X + .35*Y + z*Z, -.62*X + .35*Y + z*Z, .028, 'ink')
        s.ball(-1.5*X + .35*Y + z*Z, .075, 'mint' if i < 3 else 'gold')
    s.box(1.05*X - .15*Z, (1.65, 1.25, 1.15), 'carbon', edge=.05)
    s.box(1.05*X - .15*Z + .62*Z, (1.5, 1.15, .14), 'brass', edge=.03)
    s.box(.4*X - .78*Z - .1*Z, (.42, .12, .5), 'jade', edge=.03)
    s.ball(1.72*X + .62*Z, .12, 'gold')
    s.ring(1.05*X + .72*Z, .35, .04, 'mint', Z)


# ---- #1130 ----------------------------------------------------------------

@edition(1130, "url:https://google.aip.dev/158", "CLAMPED PAGE TURNS NEXT",
         "A bone page stack has a sliding clamp that holds the page size while a next-token tab moves to the next sheet.",
         -22, 21, "cream")
def clamped_page_turns_next(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    for i in range(3):
        s.box((-1.25 + i*.9)*X + (-.85 + i*.3)*Z, (1.25, .12, 1.35), 'bone' if i % 2 else 'cream', angles=(0, 0, -8 + i*5), edge=.03)
    for z in (.3, -.75):
        s.bar(-2.25*X - .35*Y + z*Z, -.1*X - .35*Y + z*Z, .05, 'silver')
    s.box(-1.15*X - .35*Y + .4*Z, (.3, .28, .28), 'lapis', edge=.03)
    s.ball(-1.15*X - .35*Y + .56*Z, .1, 'gold')
    s.box(1.35*X + .5*Z, (.75, .12, .42), 'mint', angles=(0, 0, 12), edge=.03)
    s.ball(1.75*X + .58*Z, .12, 'star')
    s.bar(.35*X - .1*Z, 1.0*X + .35*Z, .04, 'gold')


# ---- #1131 ----------------------------------------------------------------

@edition(1131, "url:https://nodejs.org/api/globals.html", "TIMEOUT SIGNAL RINGS",
         "A round silver signal bell swings inside a timer ring that drops a coral flag when the timeout expires.",
         18, 22, "silver")
def timeout_signal_rings(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-.45*X - .15*Z, .92, .26, 'silver', X, hole=.3)
    s.ring(-.45*X - .15*Z, .98, .06, 'brass', X)
    s.ball(-.45*X - .15*Z, .2, 'gold')
    s.ticks(-.35*X - .15*Z, .7, 12, X, .2, 'mint')
    s.bar(-.3*X - .1*Y - .15*Z, -.3*X - .1*Y + .55*Z, .045, 'ember')
    s.ball(-.3*X - .12*Y - .15*Z, .12, 'coral')
    s.bar(1.25*X + .55*Z, 1.25*X + 1.55*Z, .055, 'silver')
    s.box(1.55*X + 1.25*Z, (.62, .1, .4), 'coral', angles=(0, 0, 14), edge=.03)
    s.ball(1.25*X + 1.62*Z, .12, 'star')


# ---- #1132 ----------------------------------------------------------------

@edition(1132, "url:https://openmoat.dev/docs/egress-proxy", "MOAT GATE ASKS FOR 407",
         "A moat bridge gate raises a small 407 sign before handing over a session credential key.",
         -20, 22, "jade")
def moat_gate_asks_for_407(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.box(-1.25*Z, (4.2, 1.5, .14), 'lapis', edge=.03)
    for x in (-1.5, 1.5):
        s.bar(x*X - .1*Y - 1.15*Z, x*X - .1*Y + 1.35*Z, .07, 'brass')
    s.bar(-1.5*X - .1*Y + 1.35*Z, 1.5*X - .1*Y + 1.35*Z, .065, 'brass')
    s.box(-1.2*X + 1.05*Y + .95*Z, (.6, .1, .38), 'coral', edge=.03)
    for i in range(3):
        s.bar((-1.45 + i*.24)*X + .95*Y + .95*Z, (-1.45 + i*.24)*X + 1.05*Y + .95*Z, .035, 'bone')
    s.bar(-.35*X - .2*Y - 1.1*Z, .65*X + .15*Y + .15*Z, .05, 'silver')
    s.ring(.65*X + .15*Y + .15*Z, .22, .045, 'gold', Y)
    s.bar(.65*X + .15*Y + .15*Z, .65*X + .15*Y - .35*Z, .045, 'gold')
    s.ball(1.05*X + .35*Y + .35*Z, .13, 'mint')


# ---- #1133 ----------------------------------------------------------------

@edition(1133, "url:https://openmoat.dev/docs/mcp-servers/tool-pinning", "TOOL DESCRIPTION PINNED",
         "A tool description plate is fixed by three brass pins so no hand can lift or swap it.",
         -18, 21, "brass")
def tool_description_pinned(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-.15*X - .15*Z + .45*Y, (2.6, .16, 1.5), 'cream', edge=.04)
    for z in (.35, .05, -.25):
        s.bar(-1.25*X + .36*Y + z*Z, .95*X + .36*Y + z*Z, .03, 'lapis')
    for x, z in ((-1.05, .45), (1.05, .45), (1.05, -.35)):
        s.ring(x*X + .3*Y + z*Z, .16, .045, 'brass', Y)
        s.ball(x*X + .38*Y + z*Z, .11, 'gold')
        s.bar(x*X + .36*Y + z*Z, x*X + .85*Y + z*Z, .03, 'silver')
    s.ring(1.55*X + .55*Z, .36, .045, 'mint', Z)
    s.ball(1.55*X + .55*Z, .1, 'star')


# ---- #1134 ----------------------------------------------------------------

@edition(1134, "url:https://openmoat.dev/docs/session-taint", "SESSION TAKES A DYE LABEL",
         "A clear session jar takes a drop of coral dye that tags every bead inside with a small warning label.",
         -21, 20, "coral")
def session_takes_a_dye_label(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.disc(-.55*X - .15*Z, .82, 1.55, 'ice', Z, hole=.18)
    s.ring(-.55*X - .15*Z, .9, .045, 'silver', Z)
    for x, z, mat in ((-.75, .25, 'coral'), (-.35, .05, 'rose'), (-.55, -.3, 'coral')):
        s.ball(x*X - .15*Z + z*Z, .16, mat)
    s.bar(-.55*X + .15*Z, -.55*X + 1.3*Z, .06, 'silver')
    s.disc(-.55*X + 1.32*Z, .26, .24, 'brass', Z)
    s.ball(-.55*X + 1.1*Z, .13, 'coral')
    for z in (.55, 0, -.55):
        s.box(1.25*X - .1*Z + z*Z, (.5, .12, .34), 'ember', angles=(0, 0, 8), edge=.03)
    s.ring(1.25*X + .75*Z, .3, .04, 'coral', Z)


# ---- #1135 ----------------------------------------------------------------

@edition(1135, "url:https://thebuild.com/blog/all-your-gucs-in-a-row-search_path", "SEARCH PATH ORDERED ROW",
         "A row of schema folders stands along a path rail while a blue search lamp walks them in the required order.",
         -19, 22, "lapis")
def search_path_ordered_row(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.bar(-2.2*X - .75*Z, 2.2*X - .75*Z, .055, 'silver')
    for i, (x, mat) in enumerate(((-1.65, 'lapis'), (-.55, 'jade'), (.55, 'violet'), (1.65, 'brass'))):
        s.box(x*X - .45*Z, (.62, .85, 1.05), mat, angles=(0, 0, -6 + i*4), edge=.04)
        s.ball(x*X - .45*Y - .45*Z + .45*Z, .1, 'gold' if i == 3 else 'cream')
    s.bar(-.55*X + .55*Z, -1.65*X + .55*Z, .04, 'star')
    s.bar(-1.65*X + .55*Z, -2.0*X + .25*Y + .55*Z, .04, 'star')
    s.ball(-2.0*X + .25*Y + .55*Z, .15, 'star')
    s.ring(1.65*X + .55*Z, .3, .045, 'mint', Z)


# ---- #1136 ----------------------------------------------------------------

@edition(1136, "url:https://w3.org/tr/trace-context", "TRACE PARENT PASSES LINE",
         "A trace token tag rides one long horizontal wire across three service posts, keeping the same parent line.",
         -18, 20, "ice")
def trace_parent_passes_line(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.bar(-2.25*X - .1*Y - .35*Z, 2.25*X - .1*Y - .35*Z, .05, 'ice')
    for i, x in enumerate((-1.65, 0.0, 1.65)):
        s.bar(x*X - .1*Y - 1.35*Z, x*X - .1*Y + .85*Z, .06, 'silver')
        s.box(x*X - .1*Y + .85*Z, (.55, .6, .42), ('jade', 'lapis', 'violet')[i], edge=.04)
        s.ball(x*X - .1*Y - .6*Z, .12, 'mint')
    s.box(-.85*X - .1*Y + .35*Z, (.55, .16, .42), 'gold', edge=.03)
    s.ball(-.85*X - .1*Y + .62*Z, .11, 'ember')
    s.ring(2.05*X - .1*Y - .35*Z, .26, .04, 'star', X)


# ---- #1137 ----------------------------------------------------------------

@edition(1137, "url:https://www.anthropic.com/engineering/writing-tools-for-agents", "FEWER ROUND TRIPS BRIEF",
         "A compact command index booklet sits beside a one-line voice brief card at a lean tool counter.",
         -20, 22, "mint")
def fewer_round_trips_brief(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-1.35*X - .2*Z + .2*Y, (1.1, .16, 1.5), 'jade', angles=(0, 0, -8), edge=.04)
    for i in range(4):
        z = .42 - i*.34
        s.bar(-1.7*X + .28*Y + z*Z, -.95*X + .28*Y + z*Z, .03, 'cream')
    s.ring(-1.35*X + .28*Y + .78*Z, .17, .035, 'gold', Y)
    s.box(.7*X - .15*Z, (1.75, .14, .72), 'cream', angles=(0, 0, 5), edge=.03)
    s.bar(-.05*X - .02*Y + .12*Z, 1.35*X - .02*Y + .12*Z, .035, 'coral')
    s.ball(1.45*X + .35*Z, .13, 'mint')
    s.tube(flow([-1.5*X + .35*Y + .95*Z, -.35*X + .3*Y + 1.2*Z, .85*X + .2*Y + 1.15*Z]), .045, 'mint', 10, Z)
    s.ball(1.0*X + .2*Y + 1.15*Z, .12, 'star')

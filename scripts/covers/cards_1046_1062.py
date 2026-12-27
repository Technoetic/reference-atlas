"""Card scenes #1046 through #1062: Node PG Defense v0.33.0 PQC streaming, transparency, CIRCL interop, and 2026 configs."""
from math import cos, pi, sin

import numpy as np

from covers import O, TAU, X, Y, Z, edition, orbit
from covers.shapes import flow, heading, lathe, slab, turned


# ---- #1046 ----------------------------------------------------------------

@edition(1046, "url:https://eprint.iacr.org/2015/189", "SEALED CHUNKS LAST FLAG",
         "Numbered jade encryption chunks slide along a rail with gold nonce collars and a red terminal flag.",
         24, 18, "jade")
def sealed_chunks_last_flag(s):
    s.box(-1.55*Z, (5.4, 2.0, .22), 'ink', edge=.06)
    s.bar(-2.45*X - 1.05*Z, 2.45*X - 1.05*Z, .055, 'silver')
    for i, x in enumerate((-1.9, -.85, .2, 1.25)):
        mat = 'jade' if i < 3 else 'lapis'
        s.box(x*X - .55*Z, (.72, .85, .82), mat, edge=.05)
        s.ring(x*X - .55*Z, .52, .035, 'gold', X)
        s.ball(x*X - .55*Y + .02*Z, .09, 'mint' if i < 3 else 'ember')
    # Terminal final-chunk flag forbidding truncation.
    s.bar(2.05*X - 1.35*Z, 2.05*X + 1.35*Z, .055, 'brass')
    s.box(2.38*X + .85*Z, (.62, .12, .56), 'coral', edge=.03)
    s.ball(2.05*X + 1.42*Z, .13, 'ember')


# ---- #1047 ----------------------------------------------------------------

@edition(1047, "github:tink-crypto/tink-go", "STREAMING LOCK IN GO",
         "Twin sapphire cylinders feed a bright mint stream through a framed bronze counter gate.",
         -22, 20, "ice")
def streaming_lock_in_go(s):
    s.box(-1.6*Z, (5.2, 2.1, .22), 'ink', edge=.06)
    for x in (-1.65, 1.65):
        s.disc(x*X - .25*Z, .58, 1.9, 'lapis', Z, hole=.2)
        s.ring(x*X + .72*Z, .6, .045, 'silver', Z)
        s.ring(x*X - 1.18*Z, .6, .045, 'brass', Z)
    # Central streaming lock arch.
    for side in (-1, 1):
        s.bar(side*.52*Y - 1.4*Z, side*.52*Y + 1.15*Z, .07, 'bronze')
    s.bar(-.52*Y + 1.15*Z, .52*Y + 1.15*Z, .07, 'bronze')
    s.ring(.15*Z, .48, .045, 'gold', X)
    stream = flow([-1.65*X + .25*Z, -.65*X - .25*Y + .45*Z, .0*X + .15*Z, .75*X + .25*Y - .1*Z, 1.65*X + .2*Z])
    s.tube(stream, .06, 'mint', 14, Z)
    s.ball(.0*X + 1.35*Z, .14, 'star')


# ---- #1048 ----------------------------------------------------------------

@edition(1048, "github:filosottile/age", "CLEAN STAVE ONE KEY",
         "A minimal bone cylinder is clasped by a single brass key bar and a glowing amber end seal.",
         18, 22, "ember")
def clean_stave_one_key(s):
    s.box(-1.6*Z, (5.0, 2.0, .22), 'carbon', edge=.06)
    profile = [(.42, -1.2), (.68, -.95), (.72, .75), (.55, 1.05), (.35, 1.15)]
    turned(s, -.25*X - .1*Z, profile, 'bone', Z)
    for z in (-.65, .0, .65):
        s.ring(-.25*X + z*Z, .76, .035, 'ink', Z)
    # Single clean brass key bar beside the vessel.
    s.bar(1.35*X - 1.3*Z, 1.35*X + .95*Z, .07, 'brass')
    s.ring(1.35*X + 1.18*Z, .28, .055, 'gold', Y)
    s.box(1.62*X - .95*Z, (.42, .12, .22), 'gold', edge=.02)
    s.box(1.56*X - .55*Z, (.3, .12, .16), 'gold', edge=.02)
    s.ball(-.25*X + 1.2*Z, .17, 'ember')


# ---- #1049 ----------------------------------------------------------------

@edition(1049, "doi:10.17487/rfc9864", "FIXED NAME NO GUESS",
         "Three violet plates lock flush into a steel gauge while an ambiguous cylinder waits outside.",
         -18, 17, "violet")
def fixed_name_no_guess(s):
    s.box(-1.55*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-.55*X - .25*Z, (3.1, .9, 1.95), 'carbon', edge=.05)
    for i, x in enumerate((-1.45, -.55, .35)):
        s.box(x*X - .46*Y - .15*Z, (.62, .2, 1.35), 'violet', edge=.03)
        s.bar(x*X - .58*Y - .55*Z, x*X - .58*Y + .35*Z, .035, 'gold')
        s.ball(x*X - .58*Y + .55*Z, .09, 'mint')
    # Rejected polymorphic drum standing outside the steel wall.
    s.box(1.18*X - .2*Z, (.14, 1.6, 2.3), 'silver', edge=.03)
    s.disc(2.05*X - .55*Z, .44, 1.45, 'rust', Z)
    s.ring(2.05*X + .38*Z, .46, .04, 'red', Y)


# ---- #1050 ----------------------------------------------------------------

@edition(1050, "doi:10.17487/rfc7519", "THREE RINGS ONE CLAIM",
         "Three flat token rings in cream, lapis, and brass link through dot hinges to a golden audience pin.",
         20, 24, "gold")
def three_rings_one_claim(s):
    s.box(-1.6*Z, (5.4, 2.0, .22), 'ink', edge=.06)
    specs = [(-1.65, 'cream', .68), (0.0, 'lapis', .82), (1.65, 'brass', .68)]
    for x, mat, r in specs:
        s.disc(x*X - .35*Z, r, .26, mat, Y, hole=r*.42)
        s.ring(x*X - .35*Z, r + .06, .032, 'silver', Y)
    for x in (-.82, .82):
        s.ball(x*X - .35*Z, .14, 'ember')
    # Exact-match audience pin rising cleanly from the center payload ring.
    s.bar(.0*X - .35*Z, .0*X + 1.25*Z, .055, 'gold')
    s.ball(.0*X + 1.32*Z, .16, 'star')


# ---- #1051 ----------------------------------------------------------------

@edition(1051, "doi:10.17487/rfc7515", "WAX SEAL STRICT HEADER",
         "A bone parchment slab bears a crimson wax seal and a silver collar blocking an unknown tab.",
         -24, 19, "coral")
def wax_seal_strict_header(s):
    s.box(-1.6*Z, (5.2, 2.0, .22), 'ink', edge=.06)
    s.box(-.3*X - .2*Z, (2.8, .28, 2.1), 'bone', angles=(8, 0, -6), edge=.04)
    for z in (.35, .05, -.25):
        s.bar(-1.25*X - .2*Y + z*Z, .65*X - .12*Y + z*Z, .028, 'ink')
    # Crimson wax signature disc.
    s.disc(.55*X - .26*Y - .55*Z, .42, .16, 'red', Y)
    s.ring(.55*X - .32*Y - .55*Z, .42, .035, 'gold', Y)
    # Unknown crit extension tab halted behind a silver barrier bar.
    s.bar(1.38*X - 1.3*Z, 1.38*X + 1.15*Z, .06, 'silver')
    s.box(2.05*X + .25*Z, (.68, .35, .72), 'rust', angles=(0, 14, 12), edge=.03)
    s.ball(2.05*X + .8*Z, .12, 'coral')


# ---- #1052 ----------------------------------------------------------------

@edition(1052, "doi:10.6028/nist.sp.800-232", "LIGHT SPONGE TINY CHIP",
         "A five-lane golden sponge weave hovers above an olive constrained-device plinth inside a ring fence.",
         16, 25, "olive")
def light_sponge_tiny_chip(s):
    s.box(-1.6*Z, (5.2, 2.2, .22), 'ink', edge=.06)
    s.box(-.95*Z, (1.85, 1.45, .52), 'olive', edge=.05)
    for i in range(6):
        x = -.75 + i*.3
        for side in (-1, 1):
            s.bar(x*X + side*.72*Y - 1.05*Z, x*X + side*1.02*Y - 1.05*Z, .03, 'silver')
    # Five Ascon state lanes woven in gold and mint above the chip.
    for lane in range(5):
        t = np.linspace(-1.45, 1.45, 90)
        z = .05 + lane*.24 + .12*np.sin(2.4*t + lane*1.1)
        y = .32*np.cos(1.8*t + lane*.9)
        pts = np.stack([t, y, z], 1)
        s.tube(pts, .036, 'gold' if lane % 2 == 0 else 'mint', 10, Z)
    # Constrained-device boundary ring around the chip.
    s.ring(-1.35*Z, 1.85, .04, 'brass', Z)


# ---- #1053 ----------------------------------------------------------------

@edition(1053, "arxiv:2411.00072", "ORDERED LINKS UPWARD",
         "Linked bronze and ice tiles climb in a strict upward spiral from a dark anchor to a bright apex.",
         -20, 21, "star")
def ordered_links_upward(s):
    s.box(-1.6*Z, (5.0, 2.1, .22), 'ink', edge=.06)
    s.disc(-1.35*Z, .95, .24, 'carbon', Z)
    pts = []
    for i in range(9):
        a = -pi*.75 + i*.44
        r = 1.35 - i*.1
        z = -1.1 + i*.29
        p = r*cos(a)*X + r*sin(a)*Y + z*Z
        pts.append(p)
        s.box(p, (.56, .34, .18), 'ice' if i % 2 else 'bronze', angles=(0, 0, i*25), edge=.03)
    s.chain(pts, .04, 'gold')
    s.ball(pts[-1] + .34*Z, .19, 'star')
    s.ring(pts[-1] + .34*Z, .36, .03, 'mint', Y)


# ---- #1054 ----------------------------------------------------------------

@edition(1054, "github:c2sp/c2sp", "CHECKPOINT ON STONE",
         "Three bright inscription bars rest on a dark slate stele stamped by twin jade and gold witness seals.",
         22, 16, "mint")
def checkpoint_on_stone(s):
    s.box(-1.6*Z, (5.2, 2.0, .22), 'carbon', edge=.06)
    s.box(-.1*Z, (2.6, .48, 2.65), 'ink', edge=.06)
    # Three canonical C2SP checkpoint lines: origin, tree size, root hash.
    for z, w, mat in ((.72, 1.65, 'silver'), (.28, 1.1, 'mint'), (-.16, 1.95, 'gold')):
        s.bar(-w*.5*X - .28*Y + z*Z, w*.5*X - .28*Y + z*Z, .055, mat)
    # Twin witness signature seals at the foot.
    for x, mat in ((-.62, 'jade'), (.62, 'brass')):
        s.disc(x*X - .3*Y - .82*Z, .34, .16, mat, Y)
        s.ring(x*X - .36*Y - .82*Z, .34, .03, 'gold', Y)
    s.bar(-1.55*X - 1.35*Z, 1.55*X - 1.35*Z, .045, 'brass')


# ---- #1055 ----------------------------------------------------------------

@edition(1055, "github:cloudflare/circl", "TWO ENGINES ONE PROOF",
         "A copper lattice and a smooth cyan drum send dual glowing arcs into a single golden verification ring.",
         -16, 19, "gold")
def two_engines_one_proof(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    # Left engine: faceted copper/bronze lattice tower.
    for i in range(4):
        s.box(-1.75*X + (-1.05 + i*.58)*Z, (.92, .92, .22), 'bronze', angles=(0, 0, i*22), edge=.03)
    s.bar(-1.75*X - 1.25*Z, -1.75*X + .95*Z, .06, 'gold')
    # Right engine: smooth ice/lapis Go cylinder.
    s.disc(1.75*X - .2*Z, .56, 2.05, 'ice', Z, hole=.18)
    s.ring(1.75*X + .82*Z, .58, .045, 'lapis', Z)
    # Dual bidirectional interop arcs converging on a central gold ring.
    top_arc = flow([-1.75*X + 1.05*Z, -.6*X - .25*Y + 1.55*Z, .0*X + .45*Z, .6*X + .25*Y + 1.55*Z, 1.75*X + .95*Z])
    bot_arc = flow([-1.25*X - .45*Z, -.5*X + .3*Y - .15*Z, .0*X + .45*Z, .5*X - .3*Y - .15*Z, 1.25*X - .45*Z])
    s.tube(top_arc, .045, 'ember', 12, Y)
    s.tube(bot_arc, .042, 'mint', 12, Y)
    s.ring(.45*Z, .46, .06, 'gold', Y)


# ---- #1056 ----------------------------------------------------------------

@edition(1056, "url:https://eprint.iacr.org/2020/534", "HANDSHAKE WITHOUT PEN",
         "Two domed capsules exchange a glowing violet key orb across a bridge while a brass quill rests aside.",
         25, 18, "violet")
def handshake_without_pen(s):
    s.box(-1.6*Z, (5.4, 2.0, .22), 'ink', edge=.06)
    dome = [(.58, -1.1), (.58, .15), (.5, .55), (.3, .85), (.04, .98)]
    lathe(s, -1.75*X - .25*Z, dome, 'lapis')
    lathe(s, 1.75*X - .25*Z, dome, 'jade')
    bridge = flow([-1.45*X + .35*Z, -.55*X - .25*Y + 1.15*Z, .55*X - .25*Y + 1.15*Z, 1.45*X + .35*Z])
    s.tube(bridge, .05, 'silver', 12, Y)
    s.ball(.0*X - .25*Y + 1.12*Z, .24, 'violet')
    s.ring(.0*X - .25*Y + 1.12*Z, .42, .032, 'star', Y)
    # Retired signing quill resting flat in the foreground.
    s.bar(-.75*X - .72*Y - 1.28*Z, .85*X - .72*Y - 1.28*Z, .04, 'brass')
    s.ball(.88*X - .72*Y - 1.28*Z, .08, 'gold')


# ---- #1057 ----------------------------------------------------------------

@edition(1057, "arxiv:2607.28918", "RUNNING BET SAFE STOP",
         "A stepped balance beam holds coral and star-blue evidence weights along an open-ended rail with a stop ring.",
         -22, 18, "rose")
def running_bet_safe_stop(s):
    s.box(-1.6*Z, (5.4, 2.0, .22), 'ink', edge=.06)
    s.bar(-2.35*X - .35*Z, 2.35*X + .55*Z, .06, 'silver')
    # Pivot fulcrum.
    s.disc(-.95*Z, .42, 1.05, 'carbon', Z)
    for i, (x, h, mat) in enumerate(((-1.85, .45, 'ice'), (-1.0, .62, 'star'), (-.15, .82, 'rose'), (.7, 1.08, 'coral'), (1.55, 1.32, 'ember'))):
        z_rail = -.35 + (x + 2.35)/4.7*.9
        s.bar(x*X + z_rail*Z, x*X + (z_rail + h*.55)*Z, .045, mat)
        s.ball(x*X + (z_rail + h*.62)*Z, .13, mat)
    # Sliding optional-stopping collar.
    s.ring(1.95*X + .48*Z, .36, .055, 'gold', X)


# ---- #1058 ----------------------------------------------------------------

@edition(1058, "url:https://www.postgresql.org/docs/19/release-19.html", "FLOOR AT NINETEEN ZERO",
         "Ascending lapis steps settle onto a broad golden top platform marked by a bright baseline rod.",
         20, 21, "lapis")
def floor_at_nineteen_zero(s):
    s.box(-1.6*Z, (5.2, 2.1, .22), 'ink', edge=.06)
    for i in range(4):
        s.box((-1.85 + i*.72)*X + (-1.1 + i*.45)*Z, (.68, 1.3, .32), 'lapis', edge=.04)
    # Broad golden 19.0 floor platform.
    s.box(1.38*X + .72*Z, (1.85, 1.45, .36), 'gold', edge=.05)
    s.bar(.45*X - .78*Y + .95*Z, 2.3*X - .78*Y + .95*Z, .05, 'mint')
    s.ball(2.15*X - .78*Y + 1.18*Z, .13, 'star')


# ---- #1059 ----------------------------------------------------------------

@edition(1059, "url:https://www.postgresql.org/docs/18/release-18.html", "NEW GROUP OLD ALIAS",
         "A bright mint conduit and a muted bronze conduit merge smoothly into one jade valve manifold.",
         -18, 22, "mint")
def new_group_old_alias(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    new_pipe = flow([-2.3*X - .45*Y + .65*Z, -.8*X - .45*Y + .55*Z, .4*X - .1*Y + .05*Z, 1.45*X + .0*Z])
    old_pipe = flow([-2.3*X + .45*Y - .65*Z, -.8*X + .45*Y - .55*Z, .4*X + .1*Y - .05*Z, 1.45*X + .0*Z])
    s.tube(new_pipe, .09, 'mint', 16, Z)
    s.tube(old_pipe, .08, 'bronze', 16, Z)
    # Unified jade manifold drum on the right.
    s.disc(1.75*X + .0*Z, .66, 1.35, 'jade', X, hole=.22)
    s.ring(1.75*X + .0*Z, .72, .05, 'gold', X)
    s.ball(-2.3*X - .45*Y + .65*Z, .14, 'star')


# ---- #1060 ----------------------------------------------------------------

@edition(1060, "url:https://docs.haproxy.org/", "BIND LINE OVERRIDE",
         "A dark slate front arch directs traffic onto three brass rails while a bright collar overrides the default ring.",
         23, 19, "brass")
def bind_line_override(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    # Front bind arch.
    for side in (-1, 1):
        s.bar(-1.55*X + side*.68*Y - 1.35*Z, -1.55*X + side*.68*Y + 1.05*Z, .08, 'carbon')
    s.bar(-1.55*X - .68*Y + 1.05*Z, -1.55*X + .68*Y + 1.05*Z, .08, 'carbon')
    # Background global default ring (dim).
    s.ring(.15*X + .25*Z, .78, .04, 'silver', X)
    # Three backend server rails fanning out.
    for dy, mat in ((-.62, 'brass'), (0.0, 'gold'), (.62, 'bronze')):
        rail = flow([-2.35*X - .15*Z, -1.55*X - .15*Z, .2*X + dy*Y - .2*Z, 2.25*X + dy*Y - .2*Z])
        s.tube(rail, .05, mat, 12, Z)
    # Bright override collar right on the bind arch.
    s.ring(-1.55*X - .15*Z, .46, .06, 'ember', X)


# ---- #1061 ----------------------------------------------------------------

@edition(1061, "url:https://nginx.org/en/docs/http/ngx_http_ssl_module.html", "SEMICOLON CURVE GATE",
         "An emerald gateway topped with semicolon finials guides an auto-curve arc through a silver lens.",
         -21, 20, "jade")
def semicolon_curve_gate(s):
    s.box(-1.6*Z, (5.2, 2.0, .22), 'ink', edge=.06)
    for x in (-1.45, 1.45):
        s.box(x*X - .35*Z, (.44, .75, 2.05), 'jade', edge=.05)
        # Semicolon finial above each pillar: a sphere over a short curved tail.
        s.ball(x*X + 1.15*Z, .13, 'gold')
        tail = flow([x*X + .88*Z, (x + .06)*X + .76*Z, (x - .05)*X + .65*Z])
        s.tube(tail, .04, 'gold', 10, Y)
    # Central silver curve lens and sweeping auto-curve arc.
    s.ring(.1*Z, .66, .055, 'silver', Y)
    curve = flow([-2.2*X - .55*Z, -.75*X + .65*Z, .0*X + .1*Z, .75*X - .35*Z, 2.2*X + .75*Z])
    s.tube(curve, .055, 'mint', 14, Y)


# ---- #1062 ----------------------------------------------------------------

@edition(1062, "url:https://nodejs.org/en/blog/release/v24.15.0", "RAW SEED BARE KEY",
         "A split jade capsule reveals a compact golden seed core on one half and an unframed silver plate on the other.",
         19, 17, "jade")
def raw_seed_bare_key(s):
    s.box(-1.6*Z, (5.4, 2.0, .22), 'ink', edge=.06)
    # Left split capsule half housing the exposed raw-seed core.
    s.disc(-1.75*X - .15*Z, .76, 1.1, 'jade', X, hole=.42)
    s.ball(-.65*X - .15*Z, .32, 'gold')
    s.ring(-.65*X - .15*Z, .48, .038, 'ember', X)
    # Right split half holding the bare raw-public plate in clear view.
    s.disc(1.75*X - .15*Z, .76, 1.1, 'lapis', X, hole=.42)
    s.box(.62*X - .15*Z, (.16, .95, .95), 'silver', edge=.03)
    s.ring(.62*X - .15*Z, .62, .032, 'mint', X)
    s.bar(-1.2*X - .15*Z, 1.2*X - .15*Z, .045, 'mint')

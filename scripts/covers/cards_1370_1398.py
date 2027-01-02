"""Backlog citations from the other axes, registered so the catalogue check passes."""
from math import cos, pi, sin

from covers import O, TAU, X, Y, Z, edition, orbit

@edition(1370, "url:https://doc4.ai/v/9VnNgj", "NINETY DAY DEFENSE LOG",
         "A coral shield plate stands over ninety small brass day ticks on an ink ledger.",
         -28, 21, "coral")
def scene_1370(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.ring(-1.3*X + .5*Z, .72, .09, 'jade', Y)
    s.box(.55*X + .42*Z, (1.5, 1.5, 1.35), 'coral', edge=.09)
    s.ball(1.85*X + .95*Z, .24, 'silver')
    s.bar(-.55*X + .5*Z, -.15*X + .5*Z, .05, 'silver')

@edition(1371, "url:https://code.claude.com/docs/en/memory", "AUTOMATIC MEMORY SHELF",
         "Mint memory blocks settle themselves onto a silver shelf beside a gold notebook.",
         -21, 24, "mint")
def scene_1371(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-1.6*X + 0.47*Z, .42, .5, 'lapis')
    s.disc(-0.55*X + 0.69*Z, .42, .5, 'mint')
    s.disc(0.55*X + 0.25*Z, .42, .5, 'coral')
    s.disc(1.6*X + 0.47*Z, .42, .5, 'violet')
    s.curve(lambda t: (t - .5)*4.4*X + (1.25 + .4*sin(pi*t))*Z, .055, 'lapis')

@edition(1372, "url:https://datatracker.ietf.org/doc/draft-ni-oauth-batch-authorization-delegation", "BATCH DELEGATION KEYS",
         "Three brass keys hang from one lapis delegation ring above a sealed gate.",
         -14, 27, "lapis")
def scene_1372(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-.4*Z, 2.0, .26, 'ink')
    s.ring(.05*Z, 1.5, .07, 'mint')
    s.ticks(.05*Z, 1.22, 12, Z, .1, 'brass')
    s.ball(.45*Z, .3, 'ember')
    s.bar(-1.2*X + .2*Z, 1.35*Y + .55*Z, .07, 'bronze')

@edition(1373, "url:https://datatracker.ietf.org/doc/draft-watts-oauth-agent-revocation-closure", "REVOCATION CLOSURE SEAL",
         "A red revocation bar closes over a jade authority ring in three honest segments.",
         -7, 30, "jade")
def scene_1373(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.box(-1.8*X + 0.70*Z, (.58, .8, 1.39), 'coral', edge=.05)
    s.box(-0.9*X + 0.42*Z, (.58, .8, 0.83), 'violet', edge=.05)
    s.box(0.0*X + 0.70*Z, (.58, .8, 1.39), 'ember', edge=.05)
    s.box(0.9000000000000001*X + 0.42*Z, (.58, .8, 0.83), 'silver', edge=.05)
    s.box(1.8*X + 0.70*Z, (.58, .8, 1.39), 'gold', edge=.05)
    s.bar(-2.2*X + 1.55*Z, 2.2*X + 1.55*Z, .035, 'coral')

@edition(1374, "url:https://expressjs.com/en/guide/behind-proxies.html", "TRUSTED PROXY GATE",
         "A silver proxy gate passes one gold request bead and stops a coral impostor.",
         0, 23, "silver")
def scene_1374(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.ring(-1.3*X + .5*Z, .72, .09, 'violet', Y)
    s.box(.55*X + .42*Z, (1.5, 1.5, 1.35), 'gold', edge=.09)
    s.ball(1.85*X + .95*Z, .24, 'jade')
    s.bar(-.55*X + .5*Z, -.15*X + .5*Z, .05, 'silver')

@edition(1375, "url:https://ir-measur.es/en/latest/measures.html", "MEASURE RULER SET",
         "Five brass rulers of different lengths measure one violet ranking staircase.",
         7, 26, "violet")
def scene_1375(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-1.6*X + 0.69*Z, .42, .5, 'ember')
    s.disc(-0.55*X + 0.25*Z, .42, .5, 'silver')
    s.disc(0.55*X + 0.47*Z, .42, .5, 'gold')
    s.disc(1.6*X + 0.69*Z, .42, .5, 'bronze')
    s.curve(lambda t: (t - .5)*4.4*X + (1.25 + .4*sin(pi*t))*Z, .055, 'ember')

@edition(1376, "url:https://www.itl.nist.gov/div898/handbook/mpc/section2/mpc21.htm", "CONTROLLED MEASURE PEG",
         "A gold reference peg stands inside mint control bands while silver readings scatter.",
         14, 29, "mint")
def scene_1376(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-.4*Z, 2.0, .26, 'ink')
    s.ring(.05*Z, 1.5, .07, 'silver')
    s.ticks(.05*Z, 1.22, 12, Z, .1, 'brass')
    s.ball(.45*Z, .3, 'cream')
    s.bar(-1.2*X + .2*Z, 1.35*Y + .55*Z, .07, 'mint')

@edition(1377, "url:https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html", "PASSWORD RESET LOCK",
         "A brass reset key turns inside a lapis lock ring guarded by two mint checks.",
         21, 22, "lapis")
def scene_1377(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.box(-1.8*X + 0.70*Z, (.58, .8, 1.39), 'gold', edge=.05)
    s.box(-0.9*X + 0.42*Z, (.58, .8, 0.83), 'bronze', edge=.05)
    s.box(0.0*X + 0.70*Z, (.58, .8, 1.39), 'cream', edge=.05)
    s.box(0.9000000000000001*X + 0.42*Z, (.58, .8, 0.83), 'jade', edge=.05)
    s.box(1.8*X + 0.70*Z, (.58, .8, 1.39), 'lapis', edge=.05)
    s.bar(-2.2*X + 1.55*Z, 2.2*X + 1.55*Z, .035, 'gold')

@edition(1378, "arxiv:2612.45640", "RERANKING SECOND LOOK",
         "A violet ranking ladder is viewed again through a gold ring that reveals a missing rung.",
         -28, 25, "violet")
def scene_1378(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.ring(-1.3*X + .5*Z, .72, .09, 'bronze', Y)
    s.box(.55*X + .42*Z, (1.5, 1.5, 1.35), 'lapis', edge=.09)
    s.ball(1.85*X + .95*Z, .24, 'violet')
    s.bar(-.55*X + .5*Z, -.15*X + .5*Z, .05, 'silver')

@edition(1379, "arxiv:2612.48035", "DISMISSIVE ASIDE FLAG",
         "A coral aside flag tries to cover a mint safety bell on a silver log rail.",
         -21, 28, "coral")
def scene_1379(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-1.6*X + 0.25*Z, .42, .5, 'cream')
    s.disc(-0.55*X + 0.47*Z, .42, .5, 'jade')
    s.disc(0.55*X + 0.69*Z, .42, .5, 'lapis')
    s.disc(1.6*X + 0.25*Z, .42, .5, 'mint')
    s.curve(lambda t: (t - .5)*4.4*X + (1.25 + .4*sin(pi*t))*Z, .055, 'cream')

@edition(1380, "arxiv:2612.36374", "ACCURACY HIDES CRACKS",
         "A smooth gold accuracy disc hides coral cracks along its lower rim.",
         -14, 21, "ember")
def scene_1380(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-.4*Z, 2.0, .26, 'ink')
    s.ring(.05*Z, 1.5, .07, 'jade')
    s.ticks(.05*Z, 1.22, 12, Z, .1, 'brass')
    s.ball(.45*Z, .3, 'coral')
    s.bar(-1.2*X + .2*Z, 1.35*Y + .55*Z, .07, 'silver')

@edition(1381, "arxiv:2612.32947", "SEALED COMPLETENESS CHAIN",
         "A silver chain of sealed links keeps one coral deleted link visible in place.",
         -7, 24, "silver")
def scene_1381(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.box(-1.8*X + 0.70*Z, (.58, .8, 1.39), 'lapis', edge=.05)
    s.box(-0.9*X + 0.42*Z, (.58, .8, 0.83), 'mint', edge=.05)
    s.box(0.0*X + 0.70*Z, (.58, .8, 1.39), 'coral', edge=.05)
    s.box(0.9000000000000001*X + 0.42*Z, (.58, .8, 0.83), 'violet', edge=.05)
    s.box(1.8*X + 0.70*Z, (.58, .8, 1.39), 'ember', edge=.05)
    s.bar(-2.2*X + 1.55*Z, 2.2*X + 1.55*Z, .035, 'lapis')

@edition(1382, "arxiv:2612.38589", "READINESS CERTIFICATE GATE",
         "A jade certificate plate must fit a brass gate before a long silver road opens.",
         0, 27, "jade")
def scene_1382(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.ring(-1.3*X + .5*Z, .72, .09, 'mint', Y)
    s.box(.55*X + .42*Z, (1.5, 1.5, 1.35), 'ember', edge=.09)
    s.ball(1.85*X + .95*Z, .24, 'bronze')
    s.bar(-.55*X + .5*Z, -.15*X + .5*Z, .05, 'silver')

@edition(1383, "arxiv:2612.29045", "BATCH EFFECT WELLS",
         "A grid of mint wells shows one coral batch row glowing apart from the rest.",
         7, 30, "mint")
def scene_1383(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-1.6*X + 0.47*Z, .42, .5, 'coral')
    s.disc(-0.55*X + 0.69*Z, .42, .5, 'violet')
    s.disc(0.55*X + 0.25*Z, .42, .5, 'ember')
    s.disc(1.6*X + 0.47*Z, .42, .5, 'silver')
    s.curve(lambda t: (t - .5)*4.4*X + (1.25 + .4*sin(pi*t))*Z, .055, 'coral')

@edition(1384, "doi:10.20944/preprints202612.2747.v1", "OBSERVATION CACHE SHELF",
         "Silver observation beads age along a shelf while fresh gold ones stay near the front.",
         14, 23, "ember")
def scene_1384(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-.4*Z, 2.0, .26, 'ink')
    s.ring(.05*Z, 1.5, .07, 'violet')
    s.ticks(.05*Z, 1.22, 12, Z, .1, 'brass')
    s.ball(.45*Z, .3, 'gold')
    s.bar(-1.2*X + .2*Z, 1.35*Y + .55*Z, .07, 'jade')

@edition(1385, "doi:10.21203/rs.3.rs-12057916/v1", "CAUSAL SLICE BLADE",
         "A violet blade slices one gold causal thread out of a tangled silver audit chain.",
         21, 26, "violet")
def scene_1385(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.box(-1.8*X + 0.70*Z, (.58, .8, 1.39), 'ember', edge=.05)
    s.box(-0.9*X + 0.42*Z, (.58, .8, 0.83), 'silver', edge=.05)
    s.box(0.0*X + 0.70*Z, (.58, .8, 1.39), 'gold', edge=.05)
    s.box(0.9000000000000001*X + 0.42*Z, (.58, .8, 0.83), 'bronze', edge=.05)
    s.box(1.8*X + 0.70*Z, (.58, .8, 1.39), 'cream', edge=.05)
    s.bar(-2.2*X + 1.55*Z, 2.2*X + 1.55*Z, .035, 'ember')

@edition(1386, "arxiv:2612.47747", "SPECTRAL GUARD POSTS",
         "Gold guard posts stand at the brightest crossings of a lapis tool graph.",
         -28, 29, "lapis")
def scene_1386(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.ring(-1.3*X + .5*Z, .72, .09, 'silver', Y)
    s.box(.55*X + .42*Z, (1.5, 1.5, 1.35), 'cream', edge=.09)
    s.ball(1.85*X + .95*Z, .24, 'mint')
    s.bar(-.55*X + .5*Z, -.15*X + .5*Z, .05, 'silver')

@edition(1387, "arxiv:2612.48936", "PROTOCOL STATE GATE",
         "A finite ring of jade state beads turns only through one brass protocol gate.",
         -21, 22, "jade")
def scene_1387(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-1.6*X + 0.69*Z, .42, .5, 'gold')
    s.disc(-0.55*X + 0.25*Z, .42, .5, 'bronze')
    s.disc(0.55*X + 0.47*Z, .42, .5, 'cream')
    s.disc(1.6*X + 0.69*Z, .42, .5, 'jade')
    s.curve(lambda t: (t - .5)*4.4*X + (1.25 + .4*sin(pi*t))*Z, .055, 'gold')

@edition(1388, "arxiv:2612.40035", "CALIBRATION BALANCE",
         "A brass balance weighs mint verifier beads against coral distribution weights.",
         -14, 25, "ember")
def scene_1388(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-.4*Z, 2.0, .26, 'ink')
    s.ring(.05*Z, 1.5, .07, 'bronze')
    s.ticks(.05*Z, 1.22, 12, Z, .1, 'brass')
    s.ball(.45*Z, .3, 'lapis')
    s.bar(-1.2*X + .2*Z, 1.35*Y + .55*Z, .07, 'violet')

@edition(1389, "arxiv:2612.48948", "SECOND LOOK CHECKPOINT",
         "A gold checkpoint ring pauses a silver tool arm for one structured second look.",
         -7, 28, "mint")
def scene_1389(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.box(-1.8*X + 0.70*Z, (.58, .8, 1.39), 'cream', edge=.05)
    s.box(-0.9*X + 0.42*Z, (.58, .8, 0.83), 'jade', edge=.05)
    s.box(0.0*X + 0.70*Z, (.58, .8, 1.39), 'lapis', edge=.05)
    s.box(0.9000000000000001*X + 0.42*Z, (.58, .8, 0.83), 'mint', edge=.05)
    s.box(1.8*X + 0.70*Z, (.58, .8, 1.39), 'coral', edge=.05)
    s.bar(-2.2*X + 1.55*Z, 2.2*X + 1.55*Z, .035, 'cream')

@edition(1390, "github:agentic-community/mcp-gateway-registry", "GATEWAY REGISTRY BOARD",
         "A lapis registry board lists silver gateway doors in neat brass rows.",
         0, 21, "lapis")
def scene_1390(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.ring(-1.3*X + .5*Z, .72, .09, 'jade', Y)
    s.box(.55*X + .42*Z, (1.5, 1.5, 1.35), 'coral', edge=.09)
    s.ball(1.85*X + .95*Z, .24, 'silver')
    s.bar(-.55*X + .5*Z, -.15*X + .5*Z, .05, 'silver')

@edition(1391, "github:ai3inc/redme-shield", "DEDICATED PATH SHIELD",
         "A coral shield guards one dedicated silver path while side lanes stay dark.",
         7, 24, "coral")
def scene_1391(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-1.6*X + 0.25*Z, .42, .5, 'lapis')
    s.disc(-0.55*X + 0.47*Z, .42, .5, 'mint')
    s.disc(0.55*X + 0.69*Z, .42, .5, 'coral')
    s.disc(1.6*X + 0.25*Z, .42, .5, 'violet')
    s.curve(lambda t: (t - .5)*4.4*X + (1.25 + .4*sin(pi*t))*Z, .055, 'lapis')

@edition(1392, "github:google/or-tools", "CONSTRAINT SOLVER GRID",
         "Gold tokens settle into a violet constraint grid where every row and column fits.",
         14, 27, "violet")
def scene_1392(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-.4*Z, 2.0, .26, 'ink')
    s.ring(.05*Z, 1.5, .07, 'mint')
    s.ticks(.05*Z, 1.22, 12, Z, .1, 'brass')
    s.ball(.45*Z, .3, 'ember')
    s.bar(-1.2*X + .2*Z, 1.35*Y + .55*Z, .07, 'bronze')

@edition(1393, "github:headroomlabs-ai/headroom", "HEADROOM COMPRESSION RING",
         "A wide mint ring compresses silver context blocks without crushing the gold core.",
         21, 30, "mint")
def scene_1393(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.box(-1.8*X + 0.70*Z, (.58, .8, 1.39), 'coral', edge=.05)
    s.box(-0.9*X + 0.42*Z, (.58, .8, 0.83), 'violet', edge=.05)
    s.box(0.0*X + 0.70*Z, (.58, .8, 1.39), 'ember', edge=.05)
    s.box(0.9000000000000001*X + 0.42*Z, (.58, .8, 0.83), 'silver', edge=.05)
    s.box(1.8*X + 0.70*Z, (.58, .8, 1.39), 'gold', edge=.05)
    s.bar(-2.2*X + 1.55*Z, 2.2*X + 1.55*Z, .035, 'coral')

@edition(1394, "github:microsoft/agent-governance-toolkit", "SESSION KILL SWITCH",
         "A red kill switch lever stands ready beside a calm jade session ring.",
         -28, 23, "jade")
def scene_1394(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.ring(-1.3*X + .5*Z, .72, .09, 'violet', Y)
    s.box(.55*X + .42*Z, (1.5, 1.5, 1.35), 'gold', edge=.09)
    s.ball(1.85*X + .95*Z, .24, 'jade')
    s.bar(-.55*X + .5*Z, -.15*X + .5*Z, .05, 'silver')

@edition(1395, "github:nvidia/skillevaluator", "SKILL EVALUATION STAGE",
         "A gold skill token is weighed on a silver stage under three mint judge lights.",
         -21, 26, "silver")
def scene_1395(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-1.6*X + 0.47*Z, .42, .5, 'ember')
    s.disc(-0.55*X + 0.69*Z, .42, .5, 'silver')
    s.disc(0.55*X + 0.25*Z, .42, .5, 'gold')
    s.disc(1.6*X + 0.47*Z, .42, .5, 'bronze')
    s.curve(lambda t: (t - .5)*4.4*X + (1.25 + .4*sin(pi*t))*Z, .055, 'ember')

@edition(1396, "github:rtk-ai/rtk", "COLUMNAR FOLD PRESS",
         "Silver JSON columns fold into one compact brass column under a mint press.",
         -14, 29, "mint")
def scene_1396(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.disc(-.4*Z, 2.0, .26, 'ink')
    s.ring(.05*Z, 1.5, .07, 'silver')
    s.ticks(.05*Z, 1.22, 12, Z, .1, 'brass')
    s.ball(.45*Z, .3, 'cream')
    s.bar(-1.2*X + .2*Z, 1.35*Y + .55*Z, .07, 'mint')

@edition(1397, "github:statsmodels/statsmodels", "CONTINGENCY TABLE GRID",
         "A brass contingency grid holds mint and coral count beads in matched cells.",
         -7, 22, "ember")
def scene_1397(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.box(-1.8*X + 0.70*Z, (.58, .8, 1.39), 'gold', edge=.05)
    s.box(-0.9*X + 0.42*Z, (.58, .8, 0.83), 'bronze', edge=.05)
    s.box(0.0*X + 0.70*Z, (.58, .8, 1.39), 'cream', edge=.05)
    s.box(0.9000000000000001*X + 0.42*Z, (.58, .8, 0.83), 'jade', edge=.05)
    s.box(1.8*X + 0.70*Z, (.58, .8, 1.39), 'lapis', edge=.05)
    s.bar(-2.2*X + 1.55*Z, 2.2*X + 1.55*Z, .035, 'gold')

@edition(1398, "github:usnistgov/trec_eval", "JUDGMENT COVERAGE METER",
         "A silver coverage meter shows judged gold segments beside unjudged dark ones.",
         0, 25, "lapis")
def scene_1398(s):
    s.box(-.56*Z, (5.4, 2.8, .34), 'ink', edge=.14)
    s.ring(-1.3*X + .5*Z, .72, .09, 'bronze', Y)
    s.box(.55*X + .42*Z, (1.5, 1.5, 1.35), 'lapis', edge=.09)
    s.ball(1.85*X + .95*Z, .24, 'violet')
    s.bar(-.55*X + .5*Z, -.15*X + .5*Z, .05, 'silver')

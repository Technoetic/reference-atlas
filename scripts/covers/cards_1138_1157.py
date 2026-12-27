"""Card scenes #1138 through #1157: EPCIS & CBV v0.16.0–v0.17.0 sources — SD-JWT, BBS, periodic defrost, cross-sensor drift, VUS, lineage reconciliation, PROV-JSON, SHACL-DS, and EPCIS ecosystem tools."""
from math import cos, pi, sin

from covers import X, Y, Z, edition
from covers.shapes import flow


# ---- #1138 ----------------------------------------------------------------

@edition(1138, "doi:10.17487/rfc9901", "SALTED CLAIM VEIL",
         "A cream JWT seal slab holds four recessed hash wells where two salted gold claim discs step forward while two coral decoys stay veiled behind an ice screen.",
         -22, 22, "gold")
def salted_claim_veil(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'ink', edge=.06)
    s.box(-.3*Y - .05*Z, (3.6, .34, 1.95), 'cream', edge=.05)
    for i, x in enumerate((-1.2, -.4, .4, 1.2)):
        revealed = i in (0, 2)
        s.disc(x*X - .14*Y + .15*Z, .3, .14, 'lapis', Y, hole=.11)
        if revealed:
            s.disc(x*X - .88*Y + .38*Z, .28, .18, 'gold', Y)
            s.bar(x*X - .22*Y + .15*Z, x*X - .78*Y + .35*Z, .03, 'brass')
        else:
            s.ball(x*X - .46*Y + .12*Z, .19, 'coral')
    s.box(-.68*Y + .12*Z, (1.9, .06, 1.35), 'ice', angles=(0, 0, -6), edge=.02)
    s.ring(-1.2*X - .95*Y + .38*Z, .36, .035, 'star', Y)
    s.ball(1.55*X - .5*Y + .85*Z, .14, 'gold')


# ---- #1139 ----------------------------------------------------------------

@edition(1139, "url:https://w3.org/tr/vc-di-bbs", "UNLINKED PAIRING RING",
         "Two tilted violet and ice pairing rings interlock around a floating silver credential prism casting unlinked star reflections.",
         24, 21, "violet")
def unlinked_pairing_ring(s):
    s.disc(-1.6*Z, 2.35, .22, 'carbon', Z)
    s.ring(-.55*X + .05*Z, 1.12, .085, 'violet', X + .45*Z)
    s.ring(.55*X + .05*Z, 1.12, .085, 'ice', -X + .45*Z)
    s.box(.12*Z, (.72, .72, .95), 'silver', angles=(18, 22, 35), edge=.05)
    for a in (0, 2*pi/3, 4*pi/3):
        p = 1.65*cos(a)*X + 1.65*sin(a)*Y - .72*Z
        s.disc(p, .28, .16, 'lapis', Z, hole=.09)
        s.ball(p + .26*Z, .11, 'star')
    s.ball(.12*Z + .85*Z, .16, 'gold')


# ---- #1140 ----------------------------------------------------------------

@edition(1140, "arxiv:2405.12324", "ONE NORM CYCLE WAVE",
         "A jagged brass baseline supports a smooth mint cosine wave trimmed by crisp L1 vertical bars so two tall coral outlier spikes leave the cycle intact.",
         -18, 24, "mint")
def one_norm_cycle_wave(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.bar(-2.2*X - .95*Z, 2.2*X - .95*Z, .055, 'brass')
    pts = [(-2.0 + 4.0*i/16)*X + (.55*cos(2*pi*i/8) - .1)*Z for i in range(17)]
    s.tube(flow(pts), .065, 'mint', 12, Y)
    for i in range(0, 17, 2):
        x = -2.0 + 4.0*i/16
        z = .55*cos(2*pi*i/8) - .1
        s.bar(x*X - .95*Z, x*X + z*Z, .028, 'silver')
        s.ball(x*X + z*Z, .09, 'star')
    for x in (-1.0, .75):
        s.bar(x*X + .25*Y - .95*Z, x*X + .25*Y + 1.48*Z, .055, 'coral')
        s.ball(x*X + .25*Y + 1.54*Z, .16, 'ember')


# ---- #1141 ----------------------------------------------------------------

@edition(1141, "arxiv:0711.0330", "FALSE ALARM CEILING",
         "A curved silver significance dome arches over a row of periodogram needles while one tall gold harmonic spear pierces above the ceiling ring.",
         20, 20, "silver")
def false_alarm_ceiling(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    heights = (.45, .62, .38, .71, .52, 1.95, .44, .58, .41)
    for i, h in enumerate(heights):
        x = -1.9 + i*.48
        tall = i == 5
        s.bar(x*X - 1.35*Z, x*X + (-1.35 + h)*Z, .055 if tall else .038, 'gold' if tall else 'lapis')
        s.ball(x*X + (-1.35 + h)*Z, .14 if tall else .08, 'star' if tall else 'ice')
    arch = flow([-2.15*X - .1*Z, -1.1*X + .42*Z, .0*X + .58*Z, 1.1*X + .42*Z, 2.15*X - .1*Z])
    s.tube(arch, .05, 'silver', 12, Y)
    s.ring(.5*X + .56*Z, .36, .04, 'brass', Z)


# ---- #1142 ----------------------------------------------------------------

@edition(1142, "arxiv:2505.06368", "GAPPED COHERENCE BRIDGE",
         "Two parallel lapis signal rails with open gaps carry a glowing jade coherence arch only across the shared overlapping spans.",
         -24, 23, "jade")
def gapped_coherence_bridge(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'ink', edge=.06)
    for y, spans in ((-.55, ((-2.2, -.85), (-.35, 1.05), (1.55, 2.2))), (.55, ((-2.2, -1.35), (-.35, 1.05), (1.35, 2.2)))):
        for a, b in spans:
            s.bar(a*X + y*Y - .75*Z, b*X + y*Y - .75*Z, .085, 'lapis')
            s.ball(a*X + y*Y - .75*Z, .1, 'silver')
            s.ball(b*X + y*Y - .75*Z, .1, 'silver')
    for x in (-.15, .35, .85):
        span = flow([x*X - .55*Y - .72*Z, x*X + .42*Z, x*X + .55*Y - .72*Z])
        s.tube(span, .06, 'jade', 10, X)
        s.ball(x*X + .44*Z, .13, 'mint')
    s.bar(-.35*X + .44*Z, 1.05*X + .44*Z, .04, 'gold')


# ---- #1143 ----------------------------------------------------------------

@edition(1143, "arxiv:2502.15074", "DRIFTING PROBE ENSEMBLE",
         "Four upright mint sensor rods stand aligned in a bronze fixture while a fifth coral probe leans off center with a rose drift flag at its tip.",
         19, 25, "coral")
def drifting_probe_ensemble(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.box(-1.05*Z, (4.2, .72, .38), 'bronze', edge=.05)
    for i, x in enumerate((-1.55, -.78, 0.0, .78)):
        s.bar(x*X - .9*Z, x*X + .92*Z, .07, 'mint')
        s.ring(x*X + .92*Z, .18, .035, 'silver', Z)
        s.ball(x*X + 1.02*Z, .12, 'star')
    s.bar(1.45*X - .9*Z, 2.02*X + 1.15*Z, .075, 'coral')
    s.box(2.08*X + 1.25*Z, (.48, .12, .3), 'rose', angles=(0, 18, 0), edge=.03)
    s.ball(2.02*X + 1.15*Z, .14, 'ember')
    s.bar(-1.55*X + .42*Z, .78*X + .42*Z, .03, 'gold')


# ---- #1144 ----------------------------------------------------------------

@edition(1144, "doi:10.14778/3551793.3551830", "SLOPED SURFACE VOLUME",
         "A terraced jade and ice buffer ramp curves smoothly under a gold precision ridge forming a sculpted volume over an ink base.",
         -21, 26, "ice")
def sloped_surface_volume(s):
    s.box(-1.6*Z, (5.4, 2.3, .22), 'ink', edge=.06)
    for i in range(6):
        t = i/5
        x = -1.65 + i*.66
        h = .38 + 1.25*(1 - (1 - t)**2)
        s.box(x*X - .15*Y + (-1.45 + h/2)*Z, (.52, 1.35 - .14*i, h), 'jade' if i % 2 else 'ice', edge=.04)
    ridge = flow([(-1.85 + 3.7*k/6)*X - .15*Y + (-.85 + 1.75*(1 - (1 - k/6)**2))*Z for k in range(7)])
    s.tube(ridge, .06, 'gold', 12, Y)
    s.ball(1.85*X - .15*Y + .92*Z, .16, 'star')


# ---- #1145 ----------------------------------------------------------------

@edition(1145, "arxiv:1203.0847", "LINEAGE CATALOG RINGS",
         "Two intersecting bronze and lapis catalog platters share an amber overlap lens joined by fine silver provenance threads to a top root bead.",
         23, 22, "bronze")
def lineage_catalog_rings(s):
    s.box(-1.65*Z, (5.4, 2.3, .2), 'ink', edge=.06)
    s.disc(-.82*X - .55*Z, 1.28, .22, 'bronze', Z, hole=.72)
    s.disc(.82*X - .42*Z, 1.28, .22, 'lapis', Z, hole=.72)
    s.disc(-.0*X - .22*Z, .48, .26, 'gold', Z)
    root = 1.32*Z
    s.ball(root, .24, 'star')
    s.ring(root, .38, .04, 'brass', Z)
    for p in (-1.35*X - .45*Z, 0.0*X - .08*Z, 1.35*X - .32*Z):
        s.bar(root, p, .03, 'silver')
        s.ball(p, .11, 'mint')


# ---- #1146 ----------------------------------------------------------------

@edition(1146, "arxiv:2610.04707", "TWIN TORQUE DISAGREE",
         "A balanced brass torsion beam holds opposing cream and coral measurement weights separated by a gleaming silver tolerance caliper.",
         -19, 20, "brass")
def twin_torque_disagree(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.bar(-1.45*Z, 1.25*Z, .08, 'brass')
    s.ring(1.25*Z, .36, .045, 'gold', Z)
    s.bar(-1.75*X + .45*Z, 1.75*X + .78*Z, .07, 'brass')
    s.bar(-1.55*X + .48*Z, -1.55*X - .35*Z, .035, 'silver')
    s.box(-1.55*X - .55*Z, (.68, .68, .55), 'cream', edge=.05)
    s.bar(1.55*X + .75*Z, 1.55*X - .08*Z, .035, 'silver')
    s.box(1.55*X - .28*Z, (.68, .68, .55), 'coral', edge=.05)
    s.ring(.1*X + .58*Z, .44, .05, 'silver', Y)
    s.ball(1.55*X - .28*Z + .48*Z, .13, 'ember')


# ---- #1147 ----------------------------------------------------------------

@edition(1147, "arxiv:2407.14290", "PROVENANCE JSON PRISM",
         "Three faceted bone entity, activity, and agent blocks revolve around a central lapis prism linked by directed gold arrows.",
         22, 24, "lapis")
def provenance_json_prism(s):
    s.disc(-1.6*Z, 2.35, .22, 'ink', Z)
    s.box(.08*Z, (.86, .86, 1.18), 'lapis', angles=(0, 0, 45), edge=.06)
    s.ring(.68*Z, .62, .045, 'gold', Z)
    nodes = [(-1.55*X - .35*Y + .12*Z, 'bone'), (.15*X + 1.38*Y + .48*Z, 'mint'), (1.48*X - .52*Y - .15*Z, 'cream')]
    for pos, mat in nodes:
        s.box(pos, (.62, .52, .52), mat, angles=(0, 12, 20), edge=.04)
        s.bar(pos*.38 + .08*Z, pos*.85, .042, 'gold')
        s.ball(pos*.82, .12, 'star')


# ---- #1148 ----------------------------------------------------------------

@edition(1148, "arxiv:2505.09198", "NAMED GRAPH DECK",
         "Three stacked translucent ice graph plates float on silver corner pins while a glowing ember cross-graph beam checks an orphan link between decks.",
         -23, 21, "ember")
def named_graph_deck(s):
    s.box(-1.65*Z, (5.2, 2.3, .2), 'carbon', edge=.06)
    for x in (-1.45, 1.45):
        for y in (-.72, .72):
            s.bar(x*X + y*Y - 1.45*Z, x*X + y*Y + 1.2*Z, .04, 'silver')
    for z, mat in ((-.85, 'lapis'), (.08, 'ice'), (1.0, 'mint')):
        s.box(z*Z, (3.2, 1.65, .14), mat, edge=.03)
    s.ball(-.75*X + .08*Z + .14*Z, .16, 'gold')
    s.ball(.82*X + 1.0*Z + .14*Z, .18, 'ember')
    s.bar(-.75*X - .72*Z, -.75*X + .22*Z, .045, 'mint')
    s.bar(-.75*X + .22*Z, .82*X + 1.14*Z, .055, 'ember')
    s.ring(.82*X + 1.14*Z, .32, .04, 'coral', Z)


# ---- #1149 ----------------------------------------------------------------

@edition(1149, "arxiv:2111.04127", "SELECTION WINDOW DOME",
         "A pierced bronze hemisphere frames a tilted field of tiny star beads where an inner mint aperture separates counted entries from missed sky.",
         25, 23, "star")
def selection_window_dome(s):
    s.disc(-1.6*Z, 2.3, .22, 'ink', Z)
    s.ring(.0*Z, 1.52, .09, 'bronze', Z)
    s.ring(.0*Z, 1.52, .07, 'bronze', X + .3*Y)
    s.ring(.12*Z, .92, .065, 'mint', Z + .35*Y)
    for i in range(12):
        a = i*2*pi/12
        r = .52 if i % 2 == 0 else 1.24
        p = r*cos(a)*X + r*sin(a)*Y + (.35*sin(2*a))*Z
        s.ball(p, .13 if r < .9 else .09, 'star' if r < .9 else 'lapis')
    s.ball(.15*Z, .22, 'gold')


# ---- #1150 ----------------------------------------------------------------

@edition(1150, "arxiv:2011.12385", "STREAM BROKER FUNNEL",
         "A wide lapis collector dish channels falling star alerts through concentric brass filter rings into three sorted jade and rose troughs.",
         -20, 22, "rose")
def stream_broker_funnel(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.ring(1.08*Z, 1.28, .085, 'lapis', Z)
    s.ring(.58*Z, .88, .065, 'brass', Z)
    s.ring(.12*Z, .52, .055, 'gold', Z)
    for x, mat in ((-1.35, 'jade'), (0.0, 'mint'), (1.35, 'rose')):
        s.box(x*X - 1.08*Z, (.95, .75, .42), mat, edge=.04)
        s.tube(flow([.0*X + .12*Z, x*.6*X - .35*Z, x*X - .82*Z]), .045, 'silver', 10, Y)
    for p in (-.55*X + 1.48*Z, .1*X + 1.62*Z, .65*X + 1.38*Z):
        s.ball(p, .13, 'star')


# ---- #1151 ----------------------------------------------------------------

@edition(1151, "arxiv:2308.05011", "THREE INLIER SHELLS",
         "Three separate mint, ice, and gold spherical cages stand apart on a carbon stage keeping a solitary red anomaly orb outside every boundary.",
         21, 19, "red")
def three_inlier_shells(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'carbon', edge=.06)
    for pos, mat in ((-1.55*X - .25*Z, 'mint'), (0.0*X + .22*Z, 'ice'), (1.42*X - .25*Z, 'gold')):
        s.ring(pos, .62, .05, mat, Z)
        s.ring(pos, .62, .05, mat, X)
        s.ball(pos, .24, mat)
    out = .72*X - .65*Y + 1.18*Z
    s.ball(out, .26, 'red')
    s.ring(out, .44, .04, 'coral', Y)


# ---- #1152 ----------------------------------------------------------------

@edition(1152, "arxiv:2403.14742", "TRANSIENT CLASS GATES",
         "Four stepped olive and cream classifier arches channel distinct normal arcs while diverting an unexpected ember spike onto a side spur.",
         -25, 24, "olive")
def transient_class_gates(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'ink', edge=.06)
    for i, x in enumerate((-1.5, -.5, .5, 1.5)):
        mat = 'olive' if i % 2 == 0 else 'cream'
        h = 1.25 + .18*i
        s.bar(x*X - .62*Y - 1.4*Z, x*X - .62*Y + (-1.4 + h)*Z, .065, mat)
        s.bar(x*X + .62*Y - 1.4*Z, x*X + .62*Y + (-1.4 + h)*Z, .065, mat)
        s.bar(x*X - .62*Y + (-1.4 + h)*Z, x*X + .62*Y + (-1.4 + h)*Z, .07, mat)
    s.tube(flow([-2.1*X - .72*Z, -.6*X - .52*Z, .6*X - .42*Z, 1.95*X - .35*Z]), .055, 'mint', 12, Y)
    s.tube(flow([-.5*X - .52*Z, .2*X + .45*Y + .38*Z, 1.25*X + .78*Y + 1.18*Z]), .055, 'ember', 10, Y)
    s.ball(1.25*X + .78*Y + 1.22*Z, .18, 'coral')


# ---- #1153 ----------------------------------------------------------------

@edition(1153, "arxiv:2203.04173", "INJECTED TRANSIT DIP",
         "A polished silver mirror dish reflects a curved cream light-curve ribbon dipping cleanly into a known mint recovery notch above a rust noise floor.",
         18, 22, "rust")
def injected_transit_dip(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'carbon', edge=.06)
    s.box(-1.22*Z, (4.8, 1.45, .18), 'rust', edge=.04)
    s.disc(-1.55*X + .25*Z, .78, .22, 'silver', X, hole=.16)
    curve = flow([(-1.1*X + .45*Z), (-.45*X + .42*Z), (0.0*X - .52*Z), (.45*X - .52*Z), (.9*X + .42*Z), (1.95*X + .45*Z)])
    s.tube(curve, .07, 'cream', 12, Y)
    s.box(.22*X - .55*Z, (.72, .45, .28), 'mint', edge=.04)
    s.ball(.22*X - .35*Z, .14, 'gold')


# ---- #1154 ----------------------------------------------------------------

@edition(1154, "github:openepcis/openepcis-document-converter", "XML TO JSON TURNSTILE",
         "An angled cream XML sheet feeds into a revolving brass cylinder and emerges on the far side as nested mint JSON tiles.",
         -17, 23, "cream")
def xml_to_json_turnstile(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'ink', edge=.06)
    s.box(-1.55*X + .12*Z, (1.25, .16, 1.48), 'cream', angles=(0, 12, -10), edge=.04)
    for z in (.55, .15, -.25):
        s.bar(-1.95*X - .1*Y + z*Z, -1.15*X - .1*Y + z*Z, .03, 'coral')
    s.disc(.0*Z, .68, 1.35, 'brass', Y, hole=.26)
    s.ring(.0*Z, .76, .05, 'gold', Y)
    for i, (x, z, m) in enumerate(((1.18, .48, 'mint'), (1.58, .02, 'jade'), (1.96, -.44, 'ice'))):
        s.box(x*X + z*Z, (.56, .52, .34), m, angles=(0, 0, 8 - i*5), edge=.04)
    s.ball(.0*Z + .88*Z, .15, 'star')


# ---- #1155 ----------------------------------------------------------------

@edition(1155, "github:louisaxel-ambroise/epcis", "SHARED EVENT VAULT",
         "A tall bone database cylinder flanked by three lapis intake pipes anchors a glowing gold query ring for multi-user event lookup.",
         26, 21, "bone")
def shared_event_vault(s):
    s.disc(-1.6*Z, 2.35, .22, 'carbon', Z)
    s.disc(-.15*Z, .82, 2.05, 'bone', Z, hole=.25)
    for z in (-.75, -.15, .45):
        s.ring(z*Z, .88, .048, 'brass', Z)
    for i in range(3):
        a = i*2*pi/3 + .35
        outer = 1.95*cos(a)*X + 1.95*sin(a)*Y + (.15 + .22*i)*Z
        inner = .85*cos(a)*X + .85*sin(a)*Y + (.05 + .18*i)*Z
        s.bar(outer, inner, .07, 'lapis')
        s.ball(outer, .16, 'silver')
    s.ring(1.08*Z, 1.18, .055, 'gold', Z)
    s.ball(1.08*Z + .1*Z, .18, 'star')


# ---- #1156 ----------------------------------------------------------------

@edition(1156, "github:openepcis/epcis-repository-ce", "OPEN SANDBOX DEPOT",
         "An open-walled carbon warehouse frame with bright mint storage crates displays a tilted brass warning gate marking its non-production boundary.",
         -21, 25, "carbon")
def open_sandbox_depot(s):
    s.box(-1.6*Z, (5.4, 2.2, .22), 'ink', edge=.06)
    for x in (-1.65, 1.05):
        for y in (-.72, .72):
            s.bar(x*X + y*Y - 1.4*Z, x*X + y*Y + .92*Z, .06, 'silver')
    s.bar(-1.65*X - .72*Y + .92*Z, 1.05*X - .72*Y + .92*Z, .055, 'silver')
    s.bar(-1.65*X + .72*Y + .92*Z, 1.05*X + .72*Y + .92*Z, .055, 'silver')
    for pos, mat in ((-.95*X - .95*Z, 'mint'), (-.15*X - .95*Z, 'jade'), (-.55*X - .25*Z, 'ice')):
        s.box(pos, (.62, .62, .56), mat, edge=.04)
    s.bar(1.35*X - 1.4*Z, 1.35*X + .85*Z, .065, 'brass')
    s.bar(1.35*X + .45*Z, 2.25*X - .15*Z, .06, 'coral')
    s.ball(1.35*X + .92*Z, .16, 'gold')


# ---- #1157 ----------------------------------------------------------------

@edition(1157, "github:spotd-com/epcis2.js", "EVENT PACKET LAUNCHER",
         "A crisp silver assembly cradle snaps modular gold and jade JSON event blocks together and sends them along a curved wire toward a receiver tower.",
         20, 22, "ink")
def event_packet_launcher(s):
    s.box(-1.6*Z, (5.4, 2.1, .22), 'carbon', edge=.06)
    s.box(-1.25*X - 1.05*Z, (1.65, .95, .34), 'silver', edge=.04)
    s.box(-1.55*X - .45*Z, (.52, .52, .48), 'gold', edge=.04)
    s.box(-.92*X - .45*Z, (.52, .52, .48), 'jade', edge=.04)
    arc_path = flow([-.92*X - .15*Z, -.1*X + .82*Z, .85*X + .98*Z, 1.75*X + .45*Z])
    s.tube(arc_path, .05, 'ice', 12, Y)
    s.ball(.38*X + .96*Z, .18, 'mint')
    s.bar(1.75*X - 1.4*Z, 1.75*X + 1.05*Z, .08, 'lapis')
    s.ring(1.75*X + .58*Z, .36, .045, 'brass', X)
    s.ball(1.75*X + 1.15*Z, .14, 'star')

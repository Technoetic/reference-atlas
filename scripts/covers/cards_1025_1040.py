"""Card scenes #1025 through #1040: periodic signals, burst calipers, lucky stacks, deconvolution, RCR sieves, and Radon compasses."""
from math import cos, pi, radians, sin

import numpy as np

from art_studio import rotation
from covers import TAU, X, Y, Z, basis, edition, orbit, unit
from covers.shapes import FRONT, arc, flow, heading, lathe, plate, skin


# ---- #1025 ----------------------------------------------------------------

@edition(1025, "arxiv:0901.2573", "FLOATING MEAN PENDULUM",
         "Unevenly spaced brass pins support a waving ribbon whose floating crossbar rises cleanly to match the true vertical offset.",
         22, 16, "brass")
def floating_mean_pendulum(s):
    s.box(-1.55*Z, (4.8, 1.8, .22), 'ink', edge=.06)
    s.bar(-2.15*X + .25*Z, 2.15*X + .25*Z, .055, 'gold')
    for x in (-2.05, 2.05):
        s.bar(x*X - 1.45*Z, x*X + 1.35*Z, .065, 'bronze')
        s.ball(x*X + 1.35*Z, .12, 'gold')
    xs = [-1.85, -1.52, -1.05, -.88, -.35, .12, .29, .78, 1.32, 1.56, 1.82]
    for x in xs:
        h = .25 + .85*sin(2.4*x + .4)
        s.bar(x*X - 1.42*Z, x*X + h*Z, .035, 'silver')
        s.ball(x*X + h*Z, .1, 'brass')
    t = np.linspace(-1.95, 1.95, 140)
    wave = np.stack([t, np.zeros_like(t), .25 + .85*np.sin(2.4*t + .4)], 1)
    s.tube(wave, .065, 'coral', 14, Y)


# ---- #1026 ----------------------------------------------------------------

@edition(1026, "arxiv:1703.09824", "GHOST ECHO PICKET",
         "A row of evenly spaced blue sampling pickets casts pale alias echoes beside one true golden tuning fork vibrating on center.",
         -24, 19, "lapis")
def ghost_echo_picket(s):
    s.box(-1.5*Z, (5.0, 2.1, .22), 'ink', edge=.06)
    for k in range(-4, 5):
        x = k * .52
        s.box(x*X + .65*Y - .35*Z, (.14, .14, 2.1), 'lapis', edge=.03)
        if k != 0:
            s.disc(x*X - .35*Y - 1.32*Z, .14, .12 + .28*(abs(k) % 2), 'ice')
    # True golden resonance tuning fork in front
    stem = -.55*Y - 1.38*Z
    s.bar(stem, stem + .72*Z, .07, 'gold')
    for side in (-1, 1):
        prong = flow([stem + .65*Z, stem + .35*side*X + .92*Z, stem + .38*side*X + 2.25*Z])
        s.tube(prong, .065, 'gold', 14, Y)
    for r in (.68, .96, 1.24):
        s.ring(-.55*Y + .55*Z, r, .028, 'brass', Y)


# ---- #1027 ----------------------------------------------------------------

@edition(1027, "arxiv:2608.20436", "THREE SHELVES ONE WAVE",
         "Three instruments stand on steps of different heights while one shared golden sine ribbon links their staggered pins.",
         18, 14, "jade")
def three_shelves_one_wave(s):
    steps = [(-1.55, -1.15, 'jade'), (0.0, -.55, 'bronze'), (1.55, .15, 'coral')]
    s.box(-1.62*Z, (5.0, 2.0, .2), 'ink', edge=.06)
    for cx, top_z, mat in steps:
        h = top_z - (-1.52)
        s.box(cx*X + (top_z - h/2)*Z, (1.35, 1.45, h), mat, edge=.06)
    t = np.linspace(-2.05, 2.05, 150)
    z_wave = .72 + .42*np.sin(3.0*t)
    s.tube(np.stack([t, np.zeros_like(t), z_wave], 1), .06, 'gold', 14, Y)
    for cx, top_z, mat in steps:
        for dx in (-.45, -.1, .28, .5):
            x = cx + dx
            zw = .72 + .42*sin(3.0*x)
            s.bar(x*X + top_z*Z, x*X + zw*Z, .032, 'silver')
            s.ball(x*X + zw*Z, .095, mat)


# ---- #1028 ----------------------------------------------------------------

@edition(1028, "arxiv:2611.05510", "RARE DROPS ON A RING",
         "A dark phase dial holds only a few bright coral droplets clustered in one narrow arc beside a tall brass false-alarm gate.",
         -16, 24, "coral")
def rare_drops_on_a_ring(s):
    s.disc(-1.1*Z, 2.05, .26, 'ink')
    s.ring(-.94*Z, 1.65, .07, 'silver')
    s.ticks(-.94*Z, 1.42, 24, Z, .12, 'brass')
    for deg in (18, 28, 36, 47, 55, 64, 215):
        d = heading(deg)
        c = 1.65*d - .86*Z
        s.ball(c + .16*Z, .14, 'coral')
        s.disc(c, .18, .06, 'gold')
    # Calibrated threshold gate straddling the rare cluster
    for deg in (8, 74):
        p = 1.65*heading(deg) - .94*Z
        s.bar(p, p + 1.35*Z, .055, 'brass')
    s.bar(1.65*heading(8) + .41*Z, 1.65*heading(74) + .41*Z, .055, 'gold')


# ---- #1029 ----------------------------------------------------------------

@edition(1029, "arxiv:2605.02843", "TWO GATES IN ONE SWEEP",
         "Twin brass caliper jaws glide forward along one silver rail to bracket two compact ember-red clusters in a single pass.",
         14, 17, "ember")
def two_gates_in_one_sweep(s):
    s.box(-1.35*Z, (5.2, 1.7, .22), 'ink', edge=.06)
    s.bar(-2.35*X - .9*Z, 2.35*X - .9*Z, .07, 'silver')
    s.bar(-2.35*X - .55*Z, 2.35*X - .55*Z, .045, 'silver')
    bursts = [(-1.45, -.75), (.65, 1.4)]
    for x in np.linspace(-2.2, 2.2, 34):
        in_b = any(a <= x <= b for a, b in bursts)
        h = .78 if in_b else .18
        mat = 'ember' if in_b else 'bone'
        s.bar(x*X - .9*Z, x*X + (h - .9)*Z, .04, mat)
        s.ball(x*X + (h - .9)*Z, .09 if in_b else .055, mat)
    for a, b in bursts:
        for edge_x in (a - .08, b + .08):
            s.box(edge_x*X - .3*Z, (.08, .75, 1.45), 'brass', edge=.02)
        s.bar((a - .08)*X + .42*Z, (b + .08)*X + .42*Z, .05, 'gold')


# ---- #1030 ----------------------------------------------------------------

@edition(1030, "arxiv:1304.2405", "TWO SHADOWS LOCKED",
         "A frosted lens floats above two perpendicular walls where collapsed X and Y shadow ridges snap into sub-pixel alignment.",
         -28, 20, "ice")
def two_shadows_locked(s):
    s.box(-1.45*Z, (4.2, 4.2, .18), 'ink', edge=.06)
    s.box(1.55*Y - .15*Z, (4.0, .14, 2.4), 'lapis', edge=.04)
    s.box(1.55*X - .15*Z, (.14, 4.0, 2.4), 'lapis', edge=.04)
    # Defocused translucent crystal block in middle
    s.box(-.2*X - .2*Y + .15*Z, (1.15, 1.15, .45), 'ice', edge=.18)
    s.ring(-.2*X - .2*Y + .15*Z, .95, .045, 'silver')
    # Collapsed 1D X profile on back wall & Y profile on side wall
    u = np.linspace(-1.4, 1.4, 90)
    prof = .65*np.exp(-((u + .15)/.42)**2) + .45*np.exp(-((u - .65)/.3)**2)
    s.tube(np.stack([u, np.full_like(u, 1.38), -.85 + prof], 1), .055, 'gold', 12, Y)
    s.tube(np.stack([u + .12, np.full_like(u, 1.24), -.85 + prof], 1), .04, 'coral', 12, Y)
    s.tube(np.stack([np.full_like(u, 1.38), u, -.85 + prof], 1), .055, 'gold', 12, X)
    s.tube(np.stack([np.full_like(u, 1.24), u - .12, -.85 + prof], 1), .04, 'coral', 12, X)


# ---- #1031 ----------------------------------------------------------------

@edition(1031, "arxiv:1804.00174", "PEAK ABOVE THE GRAVEL",
         "A smooth violet parabolic arch rises over rough scattered slate gravel to set a gleaming gold needle between two coarse ticks.",
         26, 15, "violet")
def peak_above_the_gravel(s):
    s.box(-1.45*Z, (4.8, 2.2, .22), 'ink', edge=.06)
    rng = np.random.default_rng(1031)
    for _ in range(72):
        gx = rng.uniform(-2.15, 2.15)
        gy = rng.uniform(-.85, .85)
        r = rng.uniform(.07, .15)
        s.ball(gx*X + gy*Y + (-1.32 + r*.6)*Z, r, ('carbon', 'silver', 'bone')[rng.integers(3)])
    t = np.linspace(-1.45, 1.45, 90)
    arch = np.stack([t, np.zeros_like(t), 1.05 - .85*(t/1.45)**2], 1)
    s.tube(arch, .085, 'violet', 16, Y)
    for tx in (-1.0, 0.0, 1.0):
        s.bar(tx*X - 1.34*Z, tx*X - .72*Z, .04, 'silver')
    # Exact fractional peak needle at +0.28
    s.bar(.28*X - 1.34*Z, .28*X + 1.32*Z, .045, 'gold')
    s.ball(.28*X + 1.34*Z, .13, 'gold')


# ---- #1032 ----------------------------------------------------------------

@edition(1032, "arxiv:2012.05480", "SHARP CARDS STACKED",
         "Three blurred tilted plates sit discarded behind a neat aligned stack of five mint frames topped by one crisp bar relief.",
         -20, 18, "mint")
def sharp_cards_stacked(s):
    s.box(-1.55*Z, (5.2, 2.7, .2), 'ink', edge=.06)
    # Three clearly visible tilted discarded carbon plates fanned to the left/back
    rect = np.array([(-.52, -.34), (.52, -.34), (.52, .34), (-.52, .34)])
    discards = [
        (-1.82*X + .32*Y - .92*Z, unit(Z + .42*X - .28*Y)),
        (-1.26*X + .72*Y - .48*Z, unit(Z - .36*X - .32*Y)),
        (-.62*X + .96*Y - .12*Z, unit(Z + .34*X - .38*Y)),
    ]
    for center, normal in discards:
        plate(s, rect, .08, 'carbon', center, normal, lip=.02)
    # Five aligned sharp mint glass plates stacked cleanly in front-right
    cx, cy = .78, -.28
    for k in range(5):
        z = -1.2 + k*.28
        s.box(cx*X + cy*Y + z*Z, (2.2, 1.25, .1), 'mint', edge=.03)
    # Crisp embossed barcode relief on top of stack
    top_z = -1.2 + 5*.28
    for dx, w in ((-.78, .12), (-.52, .06), (-.3, .18), (-.02, .07), (.2, .14), (.46, .06), (.68, .16), (.9, .08)):
        s.box((cx + dx)*X + cy*Y + (top_z + .16)*Z, (w, .82, .26), 'gold', edge=.015)


# ---- #1033 ----------------------------------------------------------------

@edition(1033, "arxiv:1905.07096", "UNSMEARED COMB TEETH",
         "A blurred clay ridge passes through brass rings and sharpens step by step into distinct golden comb teeth.",
         15, 22, "gold")
def unsmeared_comb_teeth(s):
    s.box(-1.45*Z, (5.2, 2.0, .2), 'ink', edge=.06)
    # Left blurred mound
    t = np.linspace(-2.25, -.75, 70)
    mound = .35 + .55*np.exp(-((t + 1.5)/.55)**2) + .12*np.sin(6*t)
    s.tube(np.stack([t, np.zeros_like(t), -1.3 + mound], 1), .16, 'rust', 14, Y)
    # Iterative brass deconvolution rings in center
    for x in (-.35, .05, .45):
        s.ring(x*X - .45*Z, .72, .05, 'brass', X)
    # Crisp resolved golden comb teeth on right
    for k, x in enumerate((.95, 1.2, 1.48, 1.72, 2.02, 2.24)):
        h = 1.45 if k % 2 == 0 else 1.1
        s.box(x*X + (-1.35 + h/2)*Z, (.12, .55, h), 'gold', edge=.02)


# ---- #1034 ----------------------------------------------------------------

@edition(1034, "arxiv:2411.00991", "DAMPED SPRING RINGING",
         "An olive damper sleeve stills ringing oscillations along the edges while holding a crisp central brass spire steady.",
         -18, 16, "olive")
def damped_spring_ringing(s):
    s.box(-1.5*Z, (4.8, 1.9, .22), 'ink', edge=.06)
    # Left undamped ringing spiral vs right damped flat line around central spire
    for side, damp in ((-1, .25), (1, 1.6)):
        t = np.linspace(.35, 2.05, 100)
        amp = .58*np.exp(-damp*(t - .35))*np.cos(14*(t - .35))
        mat = 'coral' if side < 0 else 'mint'
        s.tube(np.stack([side*t, np.zeros_like(t), -.65 + amp], 1), .05, mat, 12, Y)
    # Olive hydraulic damper sleeve framing central clean spire
    lathe(s, -1.35*Z, [(.46, 0), (.46, 1.15), (.38, 1.25), (.38, 1.55)], 'olive')
    s.ring(-.1*Z, .52, .055, 'brass')
    s.box(.48*Z, (.34, .34, 1.65), 'gold', edge=.04)


# ---- #1035 ----------------------------------------------------------------

@edition(1035, "arxiv:2301.07838", "SIEVE FOR BRIGHT SPIKES",
         "A brass sieve ring encircles a calm bowl of cream beads while rejecting tall red glare spikes outside the rim.",
         24, 21, "red")
def sieve_for_bright_spikes(s):
    lathe(s, -1.35*Z, [(.2, 0), (1.35, .18), (1.42, .52), (1.28, .55), (1.18, .25)], 'bronze')
    s.ring(-.72*Z, 1.48, .065, 'gold')
    rng = np.random.default_rng(1035)
    for _ in range(28):
        r = rng.uniform(0, .95)
        a = rng.uniform(0, TAU)
        s.ball(r*cos(a)*X + r*sin(a)*Y - .92*Z, .13, 'cream')
    # Rejected outlier glare spikes outside the Chauvenet ring
    for deg, h in ((20, 1.75), (85, 1.45), (160, 1.95), (245, 1.6), (315, 1.85)):
        d = heading(deg)
        base = 1.95*d - 1.32*Z
        s.bar(base, base + h*Z, .06, 'red')
        s.ball(base + h*Z, .14, 'star')


# ---- #1036 ----------------------------------------------------------------

@edition(1036, "arxiv:2602.17816", "TURNED COMPASS PAST GLARE",
         "A brass protractor compass locks cleanly onto tilted parallel silver bars despite a bright glare dome sitting on the corner.",
         -22, 25, "star")
def turned_compass_past_glare(s):
    s.disc(-1.25*Z, 2.2, .18, 'ink')
    ang = radians(32)
    u = cos(ang)*X + sin(ang)*Y
    v = -sin(ang)*X + cos(ang)*Y
    for k in range(-5, 6):
        c = k * .32 * u - 1.04*Z
        s.bar(c - 1.35*v, c + 1.35*v, .055, 'silver')
    # Bright glare hotspot dome off-center
    s.ball(1.05*X - .85*Y - .95*Z, .48, 'star')
    # Protractor ring & locked brass pointer perpendicular to bars
    s.ring(-.48*Z, 1.85, .065, 'brass')
    s.ticks(-.48*Z, 1.65, 36, Z, .1, 'gold')
    s.bar(-1.75*u - .48*Z, 1.75*u - .48*Z, .05, 'gold')
    s.ball(1.75*u - .48*Z, .13, 'coral')


# ---- #1037 ----------------------------------------------------------------

@edition(1037, "arxiv:2409.08090", "UNEQUAL SPOKES FAST WHEEL",
         "An irregularly spoked bronze wheel meshes into an evenly toothed silver gear ring to turn uneven samples into fast frequencies.",
         29, 19, "bronze")
def unequal_spokes_fast_wheel(s):
    s.box(-1.55*Z, (4.8, 2.0, .2), 'ink', edge=.06)
    c_left = -1.05*X - .15*Z
    c_right = 1.05*X - .15*Z
    s.ring(c_left, 1.05, .075, 'bronze', Y)
    s.disc(c_left, .24, .22, 'gold', Y)
    for deg in (0, 22, 58, 79, 145, 190, 215, 290, 326):
        r = radians(deg)
        s.bar(c_left, c_left + 1.02*(cos(r)*X + sin(r)*Z), .04, 'brass')
    s.ring(c_right, 1.05, .075, 'silver', Y)
    s.disc(c_right, .24, .22, 'lapis', Y)
    for p in orbit(16, 1.05, Y):
        s.bar(c_right + p*.92, c_right + p*1.16, .048, 'silver')


# ---- #1038 ----------------------------------------------------------------

@edition(1038, "github:flatironinstitute/nifty-ls", "GEARBOX FOR UNEVEN TICKS",
         "An open silver calibration housing holds stacked frequency drums beside a brass speed gauge on a workbench.",
         -14, 15, "silver")
def gearbox_for_uneven_ticks(s):
    s.box(-1.52*Z, (4.8, 2.2, .22), 'ink', edge=.06)
    # Open-fronted machined silver housing (back, top, bottom, and side walls; front completely open)
    cx = -.45
    s.box(cx*X + .58*Y - .45*Z, (2.5, .16, 1.9), 'silver', edge=.04)
    s.box(cx*X + .46*Y - .45*Z, (2.2, .06, 1.62), 'carbon', edge=.02)
    s.box(cx*X - .05*Y + .44*Z, (2.5, 1.38, .14), 'silver', edge=.04)
    s.box(cx*X - .05*Y - 1.34*Z, (2.5, 1.38, .14), 'silver', edge=.04)
    for sx in (-1.18, 1.18):
        s.box((cx + sx)*X - .05*Y - .45*Z, (.16, 1.38, 1.9), 'silver', edge=.04)
    # Central shaft holding three clearly visible stacked frequency drums inside the open bay
    s.bar(cx*X - .08*Y - 1.28*Z, cx*X - .08*Y + .38*Z, .085, 'silver')
    for k, (rad, mat) in enumerate(((.58, 'brass'), (.74, 'gold'), (.46, 'lapis'))):
        z = -.98 + k*.52
        s.disc(cx*X - .08*Y + z*Z, rad, .28, mat)
        s.ring(cx*X - .08*Y + (z + .15)*Z, rad, .025, 'silver')
    # Standalone brass speed gauge on right
    g = 1.65*X - .55*Z
    s.bar(g - .92*Z, g, .07, 'bronze')
    s.disc(g + .35*Z, .55, .16, 'brass', Y)
    s.bar(g + .35*Z - .09*Y, g + .35*Z - .09*Y + .38*(cos(radians(42))*X + sin(radians(42))*Z), .035, 'coral')


# ---- #1039 ----------------------------------------------------------------

@edition(1039, "doi:10.1016/0197-2456(86)90046-2", "UNEVEN SCALES ONE BEAM",
         "Five weighing pans of different sizes hang along one rose-brass balance beam whose widened fulcrum marks fleet spread.",
         12, 14, "rose")
def uneven_scales_one_beam(s):
    s.box(-1.58*Z, (5.0, 1.9, .22), 'ink', edge=.06)
    # Central fulcrum pillar + twin random-effects spread bracket
    s.bar(-1.48*Z, .95*Z, .09, 'bronze')
    s.box(.95*Z, (.72, .28, .18), 'gold', edge=.04)
    s.bar(-2.15*X + .95*Z, 2.15*X + .95*Z, .065, 'brass')
    pans = [(-1.9, -.45, .36, 'rose'), (-1.0, -.75, .28, 'coral'), (0.0, -.5, .32, 'gold'),
            (1.0, -.85, .24, 'jade'), (1.9, .05, .4, 'red')]
    for x, pz, r, mat in pans:
        s.bar(x*X + .95*Z, x*X + pz*Z, .028, 'silver')
        s.disc(x*X + pz*Z, r, .12, mat)
        s.ring(x*X + (pz + .08)*Z, r, .028, 'brass')


# ---- #1040 ----------------------------------------------------------------

@edition(1040, "github:nickk124/robust-outlier-rejection", "GLASS CASE ROUND THE SIEVE",
         "A sealed pale-bone vitrine frames an untouched brass outlier-sieve model to mark a clean-room concept-only boundary.",
         -25, 17, "bone")
def glass_case_round_the_sieve(s):
    s.box(-1.5*Z, (4.4, 2.6, .24), 'ink', edge=.06)
    s.box(-1.26*Z, (3.2, 1.85, .24), 'bone', edge=.05)
    # Four corner pillars of the sealed vitrine
    for sx in (-1.45, 1.45):
        for sy in (-.78, .78):
            s.bar(sx*X + sy*Y - 1.14*Z, sx*X + sy*Y + 1.18*Z, .045, 'silver')
    # Top glass frame rails
    for sy in (-.78, .78):
        s.bar(-1.45*X + sy*Y + 1.18*Z, 1.45*X + sy*Y + 1.18*Z, .045, 'silver')
    for sx in (-1.45, 1.45):
        s.bar(sx*X - .78*Y + 1.18*Z, sx*X + .78*Y + 1.18*Z, .045, 'silver')
    # Untouched miniature sieve ring and sealed red wax medallion in front
    s.ring(-.2*Z, .72, .065, 'brass')
    s.ball(-.2*Z, .24, 'cream')
    s.ring(-1.14*Z, 1.1, .035, 'red')
    s.disc(-.94*Y - 1.24*Z, .22, .08, 'red', Y)

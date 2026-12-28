"""Sources behind BarcodeQA v0.7.0 periodic dip, optical restoration, and conformal calibration."""
from math import cos, pi, sin

from covers import O, X, Y, Z, edition, orbit


@edition(1165, "arxiv:astro-ph/0206099", "BOX NOTCH WINDOW",
         "A brass wheel of phase slots drops one luminous coral block into a square notch.",
         28, 26, "coral")
def box_notch_window(s):
    s.disc(-.95*Z, 1.95, .22, 'ink')
    s.ring(-.83*Z, 1.88, .055, 'brass')
    for i, pt in enumerate(orbit(20, 1.48)):
        in_box = 7 <= i <= 9
        h = .34 if in_box else .92
        mat = 'coral' if in_box else ('lapis' if i % 2 else 'silver')
        s.box(pt + (-.82 + h * .5)*Z, (.24, .34, h), mat, edge=.03)
    # Sliding square bracket frame marking the dip window
    for x in (-.42, .42):
        s.bar(x*X + 1.15*Y - .82*Z, x*X + 1.15*Y + .55*Z, .055, 'gold')
    s.bar(-.42*X + 1.15*Y + .55*Z, .42*X + 1.15*Y + .55*Z, .055, 'gold')
    s.disc(O + -.75*Z, .55, .28, 'bronze')
    s.ball(O + -.55*Z, .2, 'ember')


@edition(1166, "arxiv:2103.06193", "UNBINNED PHASE BEADS",
         "Irregularly spaced beads ride a slender gold ring while two brass calipers clasp a tight dip.",
         -31, 22, "gold")
def unbinned_phase_beads(s):
    s.ring(O, 1.72, .055, 'gold')
    s.ring(-.12*Z, 1.72, .028, 'ink')
    angles = (.12, .41, .68, 1.15, 1.32, 1.44, 1.56, 2.08, 2.55, 2.91, 3.48, 3.92, 4.35, 5.12, 5.69)
    for a in angles:
        dip = 1.28 <= a <= 1.62
        r = 1.72
        z = -.52 if dip else .18
        p = r*(cos(a)*X + sin(a)*Y) + z*Z
        s.bar(r*(cos(a)*X + sin(a)*Y), p, .024, 'silver')
        s.ball(p, .16 if dip else .12, 'ember' if dip else 'ice')
    # Twin caliper arms spanning exact unbinned interval
    for a in (1.24, 1.64):
        tip = 1.72*(cos(a)*X + sin(a)*Y) - .58*Z
        s.chain([-.9*Z, .65*(cos(a)*X + sin(a)*Y) - .85*Z, tip], .062, 'brass')
    s.disc(-.95*Z, .72, .22, 'carbon')


@edition(1167, "arxiv:1901.02015", "SLOPED DIP TEMPLATE",
         "A continuous silver ribbon descends smoothly down angled ramps into a glowing amber trough.",
         22, 18, "ember")
def sloped_dip_template(s):
    s.box(-1.1*Z, (4.4, 1.7, .24), 'ink', edge=.07)
    pts = []
    for i in range(41):
        u = -2.0 + 4.0 * (i / 40.0)
        if abs(u) < .55:
            z = -.48
        elif abs(u) < 1.05:
            t = (abs(u) - .55) / .50
            z = -.48 + 1.18 * (3*t*t - 2*t*t*t)
        else:
            z = .70
        pts.append(u*X + z*Z)
    s.tube(pts, .095, 'silver')
    for i in range(0, 41, 4):
        p = pts[i]
        in_ramp = .45 <= abs(p[0]) <= 1.1
        mat = 'ember' if abs(p[0]) < .55 else ('gold' if in_ramp else 'ice')
        s.ball(p + .18*Y, .095, mat)
        s.bar(p[0]*X - .98*Z, p, .025, 'brass')
    for sx in (-1, 1):
        s.box(sx*.8*X - .25*Y - .22*Z, (.42, .22, .85), 'lapis', edge=.03)


@edition(1168, "github:hippke/tls", "TRANSIT DIP BENCH",
         "An optical caliper bench compares a square block gauge beside a beveled brass trough.",
         -26, 29, "lapis")
def transit_dip_bench(s):
    s.box(-1.05*Z, (4.3, 2.3, .22), 'carbon', edge=.07)
    # Left gauge: sharp square box
    s.box(-1.1*X - .35*Y - .35*Z, (1.55, .62, 1.15), 'ink', edge=.05)
    s.box(-1.1*X - .35*Y + .18*Z, (.62, .68, .62), 'silver', edge=.03)
    # Right gauge: beveled trapezoid trough
    s.box(1.05*X + .3*Y - .35*Z, (1.65, .62, 1.15), 'lapis', edge=.05)
    s.chain([.35*X + .3*Y + .38*Z, .68*X + .3*Y + .38*Z, .88*X + .3*Y - .22*Z,
             1.22*X + .3*Y - .22*Z, 1.42*X + .3*Y + .38*Z, 1.75*X + .3*Y + .38*Z], .075, 'gold')
    # Overhead bridge rail connecting both gauges
    for sx in (-1.85, 1.85):
        s.bar(sx*X - .95*Z, sx*X + .92*Z, .075, 'brass')
    s.bar(-1.85*X + .92*Z, 1.85*X + .92*Z, .065, 'brass')
    s.disc(.92*Z, .28, .14, 'ember', X)


@edition(1169, "arxiv:2509.10619", "TARGET PIXEL SHIELD",
         "A central brass aperture isolates a bright target column while blocking an off-axis coral flare.",
         34, 24, "mint")
def target_pixel_shield(s):
    # 5x5 pixel sensor tile grid
    for ix in range(-2, 3):
        for iy in range(-2, 3):
            in_roi = abs(ix) <= 1 and abs(iy) <= 1
            hot_target = ix == 0 and iy == 0
            off_flare = ix == 2 and iy == -1
            p = ix*.68*X + iy*.68*Y - .85*Z
            h = 1.25 if hot_target else (.95 if off_flare else .28)
            mat = 'mint' if hot_target else ('coral' if off_flare else ('lapis' if in_roi else 'ink'))
            s.box(p + h*.5*Z, (.56, .56, h), mat, edge=.035)
    # Raised brass ROI aperture frame separating on-target from off-target
    for sx in (-1.05, 1.05):
        s.bar(sx*X - 1.05*Y + .55*Z, sx*X + 1.05*Y + .55*Z, .065, 'gold')
        s.bar(-1.05*X + sx*Y + .55*Z, 1.05*X + sx*Y + .55*Z, .065, 'gold')
    s.ball(2*.68*X - .68*Y + .35*Z, .19, 'ember')


@edition(1170, "arxiv:astro-ph/0108003", "LAPLACIAN SPARK SIEVE",
         "A fine perforated brass sieve lifts sharp white glare needles away from parallel black barcode bars.",
         -22, 31, "star")
def laplacian_spark_sieve(s):
    # Lower barcode plate with crisp parallel dark bars
    s.box(-1.05*Z, (3.8, 2.4, .18), 'bone', edge=.05)
    for i, dx in enumerate((-1.4, -1.0, -.65, -.15, .25, .7, 1.15, 1.48)):
        w = .22 if i % 2 == 0 else .12
        s.box(dx*X - .91*Z, (w, 1.9, .14), 'ink', edge=.015)
    # Suspended brass sieve ring catching sharp outlier needles
    s.ring(.18*Z, 1.52, .065, 'brass')
    for gx in (-1.0, -.35, .35, 1.0):
        s.bar(gx*X - 1.15*Y + .18*Z, gx*X + 1.15*Y + .18*Z, .018, 'silver')
        s.bar(-1.15*X + gx*Y + .18*Z, 1.15*X + gx*Y + .18*Z, .018, 'silver')
    # Three sharp specular spikes arrested above the sieve
    for sx, sy in ((-.55, .42), (.18, -.35), (.78, .28)):
        s.bar(sx*X + sy*Y + .18*Z, sx*X + sy*Y + 1.15*Z, .052, 'star')
        s.ball(sx*X + sy*Y + 1.18*Z, .15, 'ember')


@edition(1171, "github:astropy/photutils", "MESH LIGHT CANOPY",
         "A curved luminous canopy floats above a grid of leveled silver measurement pedestals.",
         29, 21, "ice")
def mesh_light_canopy(s):
    s.box(-1.18*Z, (4.1, 3.2, .18), 'carbon', edge=.06)
    # Curved 2D illumination mesh above
    grid = []
    for r in range(5):
        row = []
        for c in range(5):
            x = -1.6 + c * .8
            y = -1.2 + r * .6
            z = .55 + .48 * (x / 1.6) - .18 * (y / 1.2)**2
            p = x*X + y*Y + z*Z
            row.append(p)
            s.ball(p, .095, 'star' if x > .4 else 'ice')
            s.bar(x*X + y*Y - 1.08*Z, p, .022, 'silver')
        grid.append(row)
    for r in range(5):
        s.chain(grid[r], .032, 'gold')
    for c in range(5):
        s.chain([grid[r][c] for r in range(5)], .032, 'brass')


@edition(1172, "arxiv:2312.12518", "LAYERED SIGMA DECK",
         "Three stepped jade decks clip away outlying amber spheres to leave a calm central plane.",
         -34, 24, "jade")
def layered_sigma_deck(s):
    for k, (z, sz, mat) in enumerate(((-1.05, 3.2, 'ink'), (-.32, 2.5, 'jade'), (.42, 1.75, 'mint'))):
        s.box(z*Z, (sz, sz*.78, .18), mat, edge=.045)
        for sx in (-1, 1):
            for sy in (-1, 1):
                if k < 2:
                    s.bar(sx*(sz*.35)*X + sy*(sz*.25)*Y + z*Z,
                          sx*(sz*.35)*X + sy*(sz*.25)*Y + (z + .73)*Z, .045, 'brass')
    # Calm inlier tokens resting on top deck
    for ix, iy in ((-.45, -.25), (0, .18), (.42, -.15), (-.18, -.32), (.35, .28)):
        s.disc(ix*X + iy*Y + .58*Z, .17, .12, 'cream')
    # Clipped outlier beads drifting outside the deck edges
    for ox, oy, oz in ((-1.75, .95, .85), (1.65, -.95, .75), (1.55, 1.05, -.1), (-1.62, -.88, .15)):
        s.ball(ox*X + oy*Y + oz*Z, .16, 'coral')


@edition(1173, "github:dlbeer/quirc", "FOUR CORNER UNWARP",
         "Four gold tension rods pull a tilted slate quadrilateral flat onto a crisp white square frame.",
         24, 27, "gold")
def four_corner_unwarp(s):
    # Lower rectified target square frame
    dst = [(-1.35*X - 1.35*Y - .95*Z), (1.35*X - 1.35*Y - .95*Z),
           (1.35*X + 1.35*Y - .95*Z), (-1.35*X + 1.35*Y - .95*Z)]
    s.box(-.98*Z, (2.8, 2.8, .14), 'bone', edge=.04)
    # Finder squares on corners of lower rectified frame
    for cx, cy in ((-.92, -.92), (.92, -.92), (-.92, .92)):
        s.box(cx*X + cy*Y - .87*Z, (.52, .52, .09), 'ink', edge=.02)
        s.box(cx*X + cy*Y - .81*Z, (.24, .24, .06), 'gold', edge=.01)
    # Upper tilted projective trapezoid
    src = [(-1.05*X - .95*Y + .68*Z), (1.52*X - .62*Y + .95*Z),
           (1.12*X + 1.38*Y + .45*Z), (-1.45*X + .88*Y + .32*Z)]
    s.chain([*src, src[0]], .072, 'lapis')
    for a, b in zip(dst, src):
        s.bar(a, b, .038, 'gold')
        s.ball(b, .14, 'ember')
        s.ball(a + .08*Z, .11, 'brass')


@edition(1174, "github:wanzenbug/rqrr", "PROJECTIVE GRID FRAME",
         "A copper-toned lattice casts straight sample rays through a slanted mesh onto dark module cells.",
         -28, 23, "bronze")
def projective_grid_frame(s):
    s.box(-1.05*Z, (3.2, 3.2, .16), 'carbon', edge=.05)
    # Checkerboard module grid on base
    for r in range(4):
        for c in range(4):
            x = -1.05 + c * .7
            y = -1.05 + r * .7
            dark = (r + c) % 2 == 0 or (r == 0 and c == 0)
            s.box(x*X + y*Y - .91*Z, (.58, .58, .12), 'ink' if dark else 'cream', edge=.02)
    # Slanted projective lattice hovering above
    for r in range(4):
        pts = []
        for c in range(4):
            u = (c - 1.5) * .62
            v = (r - 1.5) * .54
            scale = 1.0 - .12 * (v + 1.0)
            p = (u * scale + .18)*X + v*Y + (.52 + .22 * u - .16 * v)*Z
            pts.append(p)
            if r in (0, 3) and c in (0, 3):
                s.ball(p, .13, 'coral')
                s.bar((-1.05 + c * .7)*X + (-1.05 + r * .7)*Y - .85*Z, p, .025, 'gold')
        s.chain(pts, .042, 'bronze')


@edition(1175, "doi:10.1364/ol.33.000156", "SUBPIXEL PHASE PEAK",
         "Concentric blue phase rings focus into a fine brass reticle pinpointing a fractional-pixel peak.",
         31, 33, "lapis")
def subpixel_phase_peak(s):
    s.disc(-1.02*Z, 1.95, .18, 'ink')
    for rad, z, mat in ((1.62, -.88, 'lapis'), (1.22, -.84, 'ice'), (.82, -.80, 'silver'), (.42, -.76, 'gold')):
        s.ring(z*Z, rad, .048, mat)
    # Off-center subpixel peak shifted by (+0.35, -0.25)
    peak = .35*X - .25*Y
    s.disc(peak - .32*Z, .24, 1.25, 'lapis')
    s.disc(peak + .35*Z, .14, .42, 'ember')
    s.ball(peak + .62*Z, .16, 'star')
    # Crosshair brass vernier axes above peak
    for d in (X, Y):
        s.bar(peak - 1.55*d + .62*Z, peak + 1.55*d + .62*Z, .028, 'brass')


@edition(1176, "arxiv:2312.11784", "SCATTER EDGE RESTORE",
         "Twin brass guard plates gather stray edge light back onto a sharpened central bar profile.",
         -24, 20, "brass")
def scatter_edge_restore(s):
    s.box(-1.08*Z, (4.3, 1.8, .2), 'ink', edge=.06)
    # Sharpened central signal pillars
    heights = (.85, .28, 1.05, .32, 1.12, .30, 1.08, .28, .88)
    for i, h in enumerate(heights):
        x = (i - 4) * .42
        mat = 'gold' if i in (0, 8) else ('ice' if h > .6 else 'silver')
        s.box(x*X + (-1.0 + h*.5)*Z, (.28, .92, h), mat, edge=.028)
    # Curved FOV boundary guard mirrors at both ends
    for sx in (-1, 1):
        s.box(sx*2.02*X - .28*Z, (.16, 1.45, 1.48), 'brass', edge=.04)
        for dy in (-.42, 0, .42):
            s.bar(sx*1.92*X + dy*Y + .18*Z, sx*1.58*X + dy*Y - .15*Z, .032, 'ember')


@edition(1177, "arxiv:2505.10283", "MISE STOP METER",
         "A brass balance beam descends along a U-shaped valley and halts an indicator jewel at the exact minimum.",
         26, 22, "violet")
def mise_stop_meter(s):
    s.box(-1.12*Z, (4.2, 1.9, .2), 'carbon', edge=.06)
    # U-shaped MISE error curve across iteration steps
    pts = []
    for i in range(25):
        t = i / 24.0
        x = -1.8 + 3.6 * t
        # Drops sharply then rises with noise amplification
        u = (t - .46)
        z = -.52 + 3.4 * u * u + (.18 if t > .55 else 0) * (t - .55)
        pts.append(x*X + z*Z)
    s.tube(pts, .078, 'violet')
    for i in range(0, 25, 3):
        p = pts[i]
        s.bar(p[0]*X - 1.02*Z, p, .022, 'silver')
    # Exact optimal stop pin at valley minimum (t = 0.46)
    min_x = -1.8 + 3.6 * .46
    s.bar(min_x*X - 1.02*Z, min_x*X + .92*Z, .055, 'gold')
    s.ball(min_x*X - .52*Z, .19, 'mint')
    s.disc(min_x*X + .92*Z, .32, .12, 'brass', Y)


@edition(1178, "arxiv:2609.11401", "WEIGHTED GRADE BAND",
         "Weighted bronze counterweights widen two translucent jade brackets around a floating golden grade mark.",
         -29, 25, "olive")
def weighted_grade_band(s):
    s.box(-1.1*Z, (4.2, 2.0, .2), 'ink', edge=.06)
    # Central predicted point mark
    s.bar(-.98*Z, .88*Z, .052, 'gold')
    s.ball(.15*Z, .22, 'star')
    # Lower and upper conformal bracket plates
    for sx in (-1.15, 1.15):
        s.box(sx*X + .12*Z, (.18, 1.35, 1.42), 'jade', edge=.04)
        s.bar(sx*X + .15*Z, O + .15*Z, .042, 'mint')
    # Covariate-shift bronze weights hanging along a calibration scale bar
    s.bar(-1.85*X - .72*Y - .45*Z, 1.85*X - .72*Y - .45*Z, .042, 'brass')
    for x, r, mat in ((-1.45, .14, 'silver'), (-.85, .18, 'bronze'), (.72, .24, 'bronze'), (1.42, .30, 'coral')):
        s.bar(x*X - .72*Y - .45*Z, x*X - .72*Y - .82*Z, .026, 'gold')
        s.disc(x*X - .72*Y - .86*Z, r, .18, mat)

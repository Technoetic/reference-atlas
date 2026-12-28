"""Distinct reading, attribution and review instruments for the citation sources."""
from math import cos, pi, sin

from covers import X, Y, Z, basis, edition, unit


@edition(1195, "url:https://w3.org/tr/annotation-model", "BETWEEN QUOTATION MARKS",
         "Two pairs of sculpted quotation marks suspend a turquoise phrase between brass end stops.",
         18, 20, "ice")
def between_marks(s):
    s.box(-1.35*Z, (5.2, 1.58, .28), 'ink', edge=.11)
    s.box(-1.18*Z, (4.9, 1.35, .08), 'brass', edge=.03)
    for side in (-1, 1):
        base = side*1.85*X
        s.bar(base-1.15*Z, base+.14*Z, .1, 'silver')
        s.disc(base-1.09*Z, .29, .15, 'bronze')
        s.disc(base, .4, .2, 'gold', X)
        for k in (-1, 1):
            q = base + .32*k*X + 1.09*Z
            s.disc(q, .27, .4, 'cream', Y)
            d = -side
            s.curve(lambda a: q+d*.2*cos(a*1.45)*X+d*.54*sin(a*1.45)*Z,
                    .095, 'cream', 15)
    s.bar(-1.85*X, 1.85*X, .045, 'silver')
    for i in range(9):
        pos = (i-4)*.36*X
        depth = (1, 1.34, 1.15, .85, 1.26, .98, .76, 1.29, .97)[i]
        s.box(pos, (.31, .38, depth), 'jade' if 2 <= i <= 6 else 'lapis', edge=.06)
        s.box(pos-.202*Y, (.23, .03, .2), 'mint' if 2 <= i <= 6 else 'ice', edge=.013)


@edition(1196, "github:hypothesis/client", "A NOTE IN THE MARGIN",
         "A highlighted passage on an upright page connects to a red pin and a small note outside the margin.",
         -23, 16, "coral")
def margin(s):
    p = -.98*X
    s.box(p+.16*Y, (3.47, .38, 4.15), 'jade', edge=.15)
    s.box(p-.09*Y, (3.18, .15, 3.88), 'bone')
    s.box(p-.21*Y+1.47*Z-.41*X, (1.85, .095, .21), 'ink')
    for i, length in enumerate((2.73, 2.44, 2.15, 2.36, 2.74, 1.98, 2.63, 1.89)):
        pos = p - .2*Y + (1.03-.335*i)*Z + (length/2-1.35)*X
        if i == 3:
            s.box(pos, (2.55, .09, .27), 'ember')
            s.disc(pos+1.27*X-.12*Y, .13, .16, 'gold', Y)
        s.box(pos-.07*Y, (length, .06, .082), 'ink' if i == 3 else 'silver')
    s.chain([.12*X-.34*Y, 1.15*X-.34*Y, 1.15*X-.34*Y+.78*Z,
             2.32*X-.34*Y+.78*Z], .044, 'gold')
    pos = 2.43*X-.49*Y+.16*Z
    s.box(pos, (1.82, .21, 1.53), 'cream', (0, -7, 0), edge=.13)
    for h in (-.37, -.06, .25):
        s.box(pos-.13*Y+h*Z, (1.15+h*.58, .07, .085), 'bronze', (0, -7, 0))
    tip = pos+.62*Z-.31*Y
    s.bar(tip+.3*Y, tip-.24*Y, .075, 'silver')
    s.disc(tip-.18*Y, .25, .21, 'red', Y)
    s.ball(tip-.32*Y, .165, 'coral')


@edition(1197, "arxiv:2610.32135", "WHO TOOK THE SIGNAL",
         "A dish antenna feeds a single glowing observation into a row of sockets on an instrument rack.",
         24, 20, "mint")
def signal(s):
    foot = -1.18*X
    base = foot+1.45*Z
    normal = unit(-.59*X-.45*Y+.92*Z)
    u, v, _ = basis(normal)
    s.disc(foot, .78, .29, 'ink')
    s.disc(foot+.2*Z, .59, .12, 'gold')
    s.bar(foot, base-.4*normal, .19, 'silver')
    s.disc(base-.39*normal, .41, .57, 'lapis', normal)
    for k in range(10):
        radius = .17 + k*.14
        centre = base+.28*radius**2*normal
        s.disc(centre, radius, .115, 'ice' if k%2 else 'silver', normal,
               hole=max(0, radius-.183))
    s.ring(centre, radius, .055, 'gold', normal)
    tip = base+1.66*normal
    for t in (0, 2*pi/3, 4*pi/3):
        s.bar(centre+radius*(u*cos(t)+v*sin(t)), tip, .04, 'brass')
    s.disc(tip, .18, .37, 'ink', normal)
    s.ball(tip+.19*normal, .15, 'mint')
    rack = 1.66*X+.26*Y+.76*Z
    s.box(rack, (1.83, 1.06, 1.69), 'ink', edge=.135)
    for j in range(4):
        pt = rack-.55*Y+(.57-.38*j)*Z
        s.box(pt, (1.59, .06, .29), 'silver')
        s.disc(pt-.53*X-.052*Y, .107, .08, 'mint' if j == 1 else 'carbon', Y)
        for x in (.04, .22, .4, .58):
            s.box(pt+x*X-.05*Y, (.07, .05, .14), 'jade' if j == 1 else 'ink')
    s.chain([foot+.61*X+.12*Z, .42*X+.12*Z, .42*X+.95*Z,
             1.13*X+.95*Z-.35*Y], .047, 'mint')


@edition(1198, "arxiv:1904.01608", "SCAFFOLD FOR INTENT",
         "A triangular construction truss holds three distinct symbols above a single open manuscript.",
         -17, 27, "gold")
def scaffold(s):
    for side in (-1, 1):
        p = side*1.1*X-.1*Y
        s.box(p, (2.28, 2.62, .21), 'red', (0, side*7, 0))
        s.box(p+.21*Z, (2.21, 2.49, .32), 'cream', (0, side*7, 0))
        for i in range(5):
            s.box(p+.38*Z+(.69-i*.35)*Y, (1.62, .095, .046), 'bronze', (0, side*7, 0))
        p = side*2.48*X
        s.disc(p, .31, .21, 'ink')
        for dx in (-.18, .18):
            s.bar(p+dx*X, p+dx*X+2.84*Z, .06, 'gold')
        s.chain([p+(-1)**j*.18*X+j*.46*Z for j in range(7)], .037, 'brass')
    for z in (2.4, 2.84):
        s.bar(-2.7*X+z*Z, 2.7*X+z*Z, .075, 'brass')
    s.chain([(.45*i-2.7)*X+(2.4+.44*(i%2))*Z for i in range(13)], .043, 'gold')
    for x in (-1.35, 0, 1.35):
        s.bar(x*X+2.38*Z, x*X+1.78*Z, .04, 'silver')
    s.ball(-1.35*X+1.48*Z, .4, 'lapis')
    s.box(1.48*Z, (.68, .68, .68), 'jade', (0, 0, 33), edge=.09)
    s.disc(1.35*X+1.48*Z, .46, .25, 'coral', Y, hole=.23)


@edition(1199, "github:allenai/scicite", "CITATION SORTER",
         "Three fanned collections of paper slips sit in a dark tray beneath differently coloured index tabs.",
         29, 35, "jade")
def sorter(s):
    s.box(-.27*Z, (5.2, 2.78, .28), 'ink', edge=.13)
    for k, mat in enumerate(('ice', 'coral', 'jade')):
        x = 1.66*(k-1)
        for i in range(6):
            tilt = -18+5*i
            h = .54 + i*.133
            centre = x*X + (.87-.355*i)*Y + h*Z
            s.box(centre, (1.43, .12, 1.91), 'cream' if i == 5 else 'bone',
                  (tilt, 0, 0))
            s.box(centre+.96*Z+.15*Y, (.74, .14, .39), mat, (tilt, 0, 0))
        for i in range(3):
            s.box(centre-(.12+.008*i)*Y+(.54-i*.19)*Z,
                  (1.14-i*.13, .07, .071), 'bronze', (tilt, 0, 0))
        s.box(x*X-1.33*Y+.21*Z, (1.59, .21, 1.06), 'lapis', edge=.08)
        s.box(x*X-1.47*Y+.22*Z, (.95, .09, .53), 'gold')
        s.box(x*X-1.53*Y+.22*Z, (.78, .06, .36), mat)
    for k in (-1, 1):
        s.box(k*2.51*X+.28*Z, (.2, 2.72, 1.27), 'ink', edge=.085)


@edition(1200, "arxiv:2611.08583", "A CATALOGUE OF HALOS",
         "A spiral of star tracers circles a dark centre above three indexed layers of a catalogue.",
         -27, 30, "violet")
def halos(s):
    for i, tint in enumerate(('lapis', 'violet', 'ink')):
        pos = -.18*X-1.28*Z+i*.285*Z
        s.box(pos, (3.44, 2.65, .225), tint, (0, 0, i*6-6), edge=.086)
        s.box(pos+(.87-i*.85)*X-1.34*Y, (.58, .38, .11), 'brass')
    centre = .56*Z
    normal = unit(.45*X-.37*Y+1.1*Z)
    u, v, _ = basis(normal)
    s.ball(centre, .49, 'carbon')
    s.ring(centre, .61, .035, 'rose', normal)
    for j in range(3):
        def point(t):
            a = 2*j*pi/3+3.5*t
            return centre+(.62+1.55*t)*(u*cos(a)+v*sin(a))
        s.curve(point, .029, 'silver')
        for k in range(14):
            pos = point((k+.25)/14)
            s.ball(pos+.055*sin(3*k)*normal, .045+(k%4)*.018,
                   ('star', 'lapis', 'ice', 'violet')[k%4], 14)
    s.ring(centre, 2.35, .03, 'brass', normal)
    for angle in (.72, 3.8, 5.1):
        s.ball(centre+2.35*(u*cos(angle)+v*sin(angle)), .1, 'gold')


@edition(1201, "github:ioanazelko/darkmatterfm-registry", "ONE WEIGHT PER FINDING",
         "Three sets of brass weights slide up independent posts and only the highest collar on each post glows.",
         27, 23, "coral")
def weights(s):
    s.box(-1.43*Z, (5.23, 2.08, .42), 'carbon', edge=.18)
    for lane, count in enumerate((2, 5, 3)):
        p = (lane-1)*1.635*X
        s.disc(p-1.15*Z, .66, .16, 'gold')
        s.disc(p-1.04*Z, .56, .17, 'ink')
        s.bar(p-.98*Z, p+1.95*Z, .11, 'silver')
        s.ball(p+1.95*Z, .17, 'brass')
        for i in range(count):
            q = p+(-.79+.49*i)*Z
            s.disc(q, .58, .33, 'bronze' if i%2 else 'brass', Z, hole=.125)
            s.disc(q+.15*Z, .59, .11, 'mint' if i==count-1 else 'ink', Z, hole=.14)
        h = -.64+.49*(count-1)
        s.bar(p-.85*Y-1.2*Z, p-.85*Y+h*Z, .046, 'lapis')
        s.disc(p-.85*Y+h*Z, .163, .14, 'jade', Y)
        s.disc(p-.944*Y+h*Z, .1, .06, 'mint', Y)
    for i in range(21):
        s.box((i-10)*.22*X-1.056*Y-1.41*Z, (.042, .06, .21 if i%5==0 else .11),
              'cream', edge=.01)


@edition(1202, "github:inigozubeldia/skepthical-benchmark", "FIND THE ALTERED TILE",
         "A jeweller's loupe frames one rotated red tile on a pair of otherwise matching manuscript plates.",
         -11, 15, "ice")
def altered_tile(s):
    for page in (-1, 1):
        p = page*1.34*X
        s.box(p, (2.48, .24, 3.43), 'lapis' if page<0 else 'jade', edge=.12)
        s.box(p-.15*Y, (2.22, .12, 3.12), 'bone', edge=.05)
        s.box(p-.26*Y+1.22*Z-.29*X, (1.28, .1, .17), 'ink')
        for i in range(3):
            s.box(p-.265*Y+(.91-.18*i)*Z, (1.86-i*.1, .1, .08), 'silver')
        for i in range(3):
            for j in range(4):
                pos = p-.25*Y+(j-1.5)*.49*X+(.14-i*.49)*Z
                altered = page == 1 and i == 1 and j == 1
                if altered:
                    target = pos
                s.box(pos, (.32, .12, .32), 'coral' if altered else 'ink',
                      (0, 45 if altered else 0, 0), edge=.05)
        s.box(p-.25*Y-1.25*Z, (1.76, .09, .08), 'brass')
    lens = target-.67*Y-.12*X+.17*Z
    s.disc(lens, .76, .21, 'gold', Y, hole=.63)
    s.ring(lens-.115*Y, .655, .035, 'star', Y)
    stem = unit(X-.98*Z)
    s.bar(lens+.72*stem, lens+1.11*stem, .106, 'silver')
    s.disc(lens+1.62*stem, .187, 1.21, 'red', stem)
    for at in (1.11, 2.17):
        s.disc(lens+at*stem, .201, .11, 'brass', stem)

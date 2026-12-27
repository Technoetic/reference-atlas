"""Sources behind the Agentic Vault search and revision checks."""
from math import cos, pi, sin

from covers import X, Y, Z, edition


@edition(1158, "doi:10.1016/j.softx.2021.100677", "OBSERVING WINDOWS",
         "Two interferometer arms feed a segmented timeline with two empty observing intervals.",
         32, 32, "ice")
def observing_windows(s):
    hub = -1.48*X - .48*Y + .22*Z
    for axis, reach in ((X, 3.84), (Y, 3.12)):
        tip = hub + reach*axis
        s.bar(hub, tip, .14, 'silver')
        s.bar(hub+.155*Z, tip+.155*Z, .034, 'star')
        for d in (.28, reach-.28):
            s.disc(hub+d*axis, .23, .12, 'brass', axis)
        s.box(tip, (.65, .65, .75), 'lapis', edge=.08)
        s.disc(tip + .4*Z, .2, .08, 'gold')
    s.box(hub, (.82, .82, .92), 'ink', edge=.07)
    s.disc(hub+.5*Z, .3, .11, 'silver')
    s.ball(hub+.55*Z, .18, 'ember')
    rail = .35*X - 1.31*Y - .37*Z
    s.box(rail, (5.2, .72, .28), 'ink', edge=.07)
    for i in range(12):
        p = rail + (i-5.5)*.41*X
        s.box(p-.36*Y, (.043, .04, .22), 'gold', edge=.007)
        if i not in (3, 4, 9):
            s.box(p+.2*Z, (.35, .48, .13), 'mint' if i in (1, 2, 6, 11) else 'jade', edge=.03)


@edition(1159, "github:gwpy/gwpy", "KNOWN AND ACTIVE",
         "A brass dial indicates known observing arcs in blue and active intervals in luminous orange.",
         -24, 14, "gold")
def known_and_active(s):
    s.disc(.14*Y, 1.8, .42, 'ink', Y)
    s.disc(-.11*Y, 1.83, .17, 'brass', Y, hole=1.66)
    for i in range(36):
        a = i*pi/18
        r = X*cos(a) + Z*sin(a)
        s.bar(1.61*r-.155*Y, (1.46 if i%3 else 1.39)*r-.155*Y,
              .024 if i%3 else .045, 'bone')
    for a, b in ((7, 119), (151, 262), (297, 346)):
        s.ring(-.19*Y, 1.22, .092, 'ice', -Y, (a, b))
    for a, b in ((16, 53), (88, 113), (191, 232), (307, 339)):
        s.ring(-.19*Y, .9, .112, 'ember', -Y, (a, b))
    s.bar(-.25*X-.37*Y-.3*Z, .85*X-.37*Y+1.04*Z, .06, 'cream')
    s.disc(-.39*Y, .225, .22, 'gold', Y)
    s.disc(-.52*Y, .12, .09, 'coral', Y)
    for i in (-1, 1):
        s.bar(i*.89*X-1.36*Z, i*1.16*X-1.92*Z, .13, 'bronze')
    s.box(-1.95*Z, (3.45, .99, .21), 'carbon', edge=.07)


@edition(1160, "doi:10.1007/s10686-012-9296-z", "TRACE A STAR BACK",
         "A telescope projects one star across three stepped plates connected by a luminous thread.",
         27, 23, "lapis")
def trace_a_star_back(s):
    eye = -1.43*X + .74*Z
    axis = -.88*X + .47*Z
    s.disc(eye, .53, 1.87, 'lapis', axis)
    for distance, height, radius in ((-.95,.25,.39),(-.71,.14,.58),(.75,.14,.58),(.98,.19,.69)):
        s.disc(eye+distance*axis, radius, height, 'gold', axis)
    s.disc(eye+1.09*axis, .56, .05, 'ink', axis)
    s.bar(eye, eye-1.11*Z, .155, 'brass')
    for leg in (-.7*X-.75*Y, .86*X-.54*Y, .76*Y):
        s.bar(eye-1.04*Z, eye-2.02*Z+leg, .085, 'silver')
    ray = [eye-1.1*axis]
    for i in range(3):
        p = (.39+i*.83)*X + (.42-i*.25)*Y - (.27+i*.4)*Z
        s.box(p, (.98, 1.15, .11), 'brass', edge=.031)
        s.box(p+.072*Z, (.88, 1.04, .065), ('ink', 'lapis', 'jade')[i], edge=.023)
        for x,y in ((-.3,.34),(-.25,-.22),(.24,.26),(.26,-.35)):
            s.ball(p+x*X+y*Y+.12*Z,.038,'bone')
        ray.append(p+.15*Z)
        s.ball(ray[-1], .12, 'star')
    for p,q in zip(ray,ray[1:]):
        s.bar(p,q,.028,'mint')
    star = ray[0]+1.18*X+.96*Z
    for axis in (X, Z, Y):
        s.bar(star-.28*axis, star+.28*axis, .026, 'star')
    s.ball(star,.135,'star')


@edition(1161, "github:dagster-io/dagster", "VERSION FORK",
         "Twin conveyor lines split from a version drum and one line swaps a single coral cartridge.",
         -25, 35, "jade")
def version_fork(s):
    s.disc(-1.94*X, .68, .75, 'ink')
    for z in (-.31, 0, .31):
        s.ring(-1.94*X+z*Z, .67, .054, 'gold')
    s.disc(-1.94*X+.4*Z, .42, .074, 'jade')
    for side in (-1, 1):
        for delta in (-.28, .28):
            y = (1.02*side+delta)*Y
            s.chain([-1.72*X+delta*Y, -.55*X+y, 2.42*X+y], .086, 'silver')
        for i in range(3):
            p = (-.24+1.21*i)*X + 1.02*side*Y
            hot = side == -1 and i == 1
            s.box(p+.11*Z, (1.0,.95,.19), 'carbon', edge=.055)
            p = p+(.95 if hot else .5)*Z
            s.box(p,(.78,.75,.53),'coral' if hot else 'jade',edge=.065)
            s.box(p+.28*Z,(.52,.105,.048),'ember' if hot else 'mint',edge=.016)
            if hot:
                for dx in (-.27,.27):
                    s.bar(p+dx*X-.3*Z,p+dx*X-.73*Z,.048,'gold')


@edition(1162, "arxiv:2611.35443", "ONE LEAF TO REPAIR",
         "A small brass tree has a loupe over one chipped leaf while the other leaves stay intact.",
         13, 12, "olive")
def one_leaf_to_repair(s):
    s.disc(-1.28*Z, 1.27, .2, 'ink')
    s.ring(-1.2*Z, 1.23, .052, 'brass')
    s.disc(-1.1*Z, .44, .18, 'brass')
    s.bar(-1.12*Z, .1*Z, .14, 'bronze')
    for x,z,a in ((-1.65,.63,-45),(-.74,1.5,-28),(.31,1.62,28),(1.54,.92,52),(.93,.18,78)):
        joint = x*.7*X + (z-.43)*Z
        tip = x*X + z*Z
        s.chain([-.45*Z, joint, tip],.073,'brass')
        s.ball(joint, .11, 'gold')
        focus = x == 1.54
        leaf = X*sin(a*pi/180)+Z*cos(a*pi/180)
        width = X*cos(a*pi/180)-Z*sin(a*pi/180)
        for j in (-1, 1):
            if focus and j == 1:
                continue
            s.box(tip+j*.146*width, (.26,.18,.64), 'coral' if focus else 'jade',
                  angles=(0,a,0), edge=.066)
        s.bar(tip-.38*leaf-.1*Y,tip+.32*leaf-.1*Y,.026,'ember' if focus else 'mint')
    centre = 1.54*X-.32*Y+.89*Z
    s.ring(centre,.665,.078,'gold',-Y)
    s.bar(centre+.46*X-.47*Z, centre+1.31*X-1.32*Z, .112, 'ink')
    s.bar(centre+.64*X-.65*Z, centre+.78*X-.79*Z, .127, 'gold')


@edition(1163, "arxiv:2507.15715", "GAUGES FOR THE SKY",
         "Three calibrated sliders line up with different stars on the curved edge of a midnight chart.",
         -18, 14, "violet")
def gauges_for_the_sky(s):
    s.box(.09*Y, (4.82,.29,3.15), 'ink', edge=.12)
    for r in (1.18, 1.61, 2.06):
        s.ring(-1.85*X-.09*Y-.98*Z, r, .018, 'lapis', -Y, (94, 181))
    for x,z in ((-2,1.08),(-1.84,.41),(-1.11,1.18),(-.5,.51),(-.8,-.16),(.3,1.2),
                (.58,.98),(1.17,.77),(1.34,1.09),(2.04,1.29),(1.99,-.33)):
        s.ball(x*X-.12*Y+z*Z,.045,'star')
    stars = [-1.47*X-.2*Y+.24*Z, -.2*Y+.99*Z, 1.49*X-.2*Y+.05*Z]
    s.chain(stars,.025,'silver')
    for i, at in enumerate(stars):
        s.ball(at,.14,'star')
        s.ring(at,.255,.031,'gold',-Y)
        foot = (i-1)*1.47*X-.2*Y-1.24*Z
        s.bar(foot,at-.25*Z,.047,'brass')
        for j in range(5):
            p = foot+.16*j*Z
            s.bar(p+.12*X,p+.25*X,.018,'silver')
        s.box(foot+(.55,1.08,.29)[i]*Z, (.47,.23,.21), ('coral','jade','violet')[i],edge=.055)
        s.box(foot-.04*Z, (.93,.19,.15),'cream',edge=.041)


@edition(1164, "arxiv:2611.35619", "THE MISSING PASSAGE",
         "An open Korean report carries a Hangul tile and a vacant line with its missing strip lifted away.",
         16, 42, "coral")
def the_missing_passage(s):
    for side in (-1,1):
        theta = side*12*pi/180
        across = cos(theta)*X+sin(theta)*Z
        up = -sin(theta)*X+cos(theta)*Z
        centre = side*1.09*across
        for z,w,h,t,m in ((-.23,2.28,3.15,.12,'red'),(-.07,2.13,3.03,.23,'cream'),(.08,2.1,3,.055,'bone')):
            s.box(centre+z*up,(w,h,t),m,angles=(0,-12*side,0),edge=.022)
        for i in range(7):
            if side < 0 and i < 4:
                continue
            y = 1.13-.38*i
            point = centre+y*Y+.123*up
            if side == 1 and i == 3:
                s.box(point,(1.58,.22,.05),'ink',angles=(0,-12,0),edge=.02)
                s.box(point+.8*up,(1.5,.2,.126),'coral',angles=(0,-12,0),edge=.04)
                for dx in (-.66,.66):
                    s.bar(point+dx*across,point+dx*across+.74*up,.022,'gold')
            else:
                s.box(point, (1.18 if i == 6 else 1.59,.09,.035),
                      'lapis' if i == 0 else 'ink',angles=(0,-12*side,0),edge=.014)
        if side < 0:
            at = centre+.54*Y+.15*up
            s.box(at,(1.26,1.23,.082),'jade',angles=(0,12,0),edge=.04)
            at = at+.07*up
            for x,y,w,h in ((-.19,.27,.53,.105),(.024,-.023,.105,.67),(.268,0,.106,.86),(.39,0,.26,.106)):
                s.box(at+x*across+y*Y,(w,h,.061),'bone',angles=(0,12,0),edge=.022)
    s.bar(-1.57*Y-.064*Z,1.57*Y-.064*Z,.116,'bronze')

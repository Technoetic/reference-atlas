"""Card scenes #915 to #937: frames, windows, cabinets and shelves."""
from math import cos, pi, sin

import numpy as np

from art_studio import rotation
from covers import O, TAU, X, Y, Z, edition, orbit, unit


def leaning(origin, *angles):
    """Local coordinates of a tilted part: at(x, y, z) in studio units, plus its three axes."""
    turn = rotation(*angles)
    return (lambda x=0, y=0, z=0: origin + turn @ np.array([x, y, z])), turn.T


def pose(turn):
    """Box angles that reproduce a rotation matrix."""
    return tuple(np.degrees((np.arctan2(turn[2, 1], turn[2, 2]), -np.arcsin(turn[2, 0]), np.arctan2(turn[1, 0], turn[0, 0]))))


def rim(s, centre, width, height, thick, deep, mat, angles=(0, 0, 0), edge=.05):
    """An open rectangular frame that faces the viewer; width and height are the outer sizes."""
    at, _ = leaning(centre, *angles)
    for side in (-1, 1):
        s.box(at(side*(width - thick)/2), (thick, deep, height), mat, angles, edge)
        s.box(at(0, 0, side*(height - thick)/2), (width - 2*thick + .02, deep, thick), mat, angles, edge)


def egg(s, centre, radii, mat, angles=(0, 0, 0)):
    """A sphere stretched along its three axes, then turned."""
    a, b = np.meshgrid(np.linspace(0, TAU, 29), np.linspace(-pi/2, pi/2, 15))
    n = np.stack((np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)), axis=-1)
    r = rotation(*angles).T
    s.surface(centre + (n*radii) @ r, unit(n/radii) @ r, mat)


def clock(s, centre, radius, hour, minute, hand='ink', case='gold'):
    """A dial facing the viewer; hour and minute are angles in degrees, clockwise from twelve."""
    s.disc(centre, radius, .1, 'bone', Y)
    s.ring(centre - .04*Y, radius, radius*.13, case, Y)
    for i, d in enumerate(orbit(12, radius*.8, Y)):
        s.ball(centre + d - .055*Y, radius*(.07 if i % 3 == 0 else .04), 'ink', 12)
    for angle, length, thick in ((hour, .46, .075), (minute, .7, .05)):
        a = angle*pi/180
        s.bar(centre - .1*Y, centre - .1*Y + radius*length*(sin(a)*X + cos(a)*Z), radius*thick, hand)
    s.ball(centre - .1*Y, radius*.1, hand, 16)


@edition(915, "url:https://learn.microsoft.com/en-us/windows/win32/sysinfo/file-times", "THREE FILE CLOCKS",
         "A filing cabinet carries a clock on each of its three blue drawers; the lowest drawer stands open with "
         "folders inside, and its coral hands still lag behind the two clocks above.",
         22, 17, "lapis")
def three_file_clocks(s):
    s.box(.45*Y, (3.3, 1.5, 3.4), 'ink', edge=.09)
    for i, (out, hour, minute) in enumerate(((0, 62, 24), (0, 62, 24), (1.35, 305, 60))):
        z = 1.06 - 1.06*i
        front = (-.36 - out)*Y + z*Z
        s.box(front, (3.08, .14, .96), 'lapis', edge=.05)
        clock(s, front - .85*X - .12*Y, .39, hour, minute, 'coral' if i == 2 else 'ink')
        for x in (.16, .94):
            s.bar(front + x*X, front + x*X - .26*Y, .04, 'brass')
        s.bar(front + .02*X - .26*Y, front + 1.08*X - .26*Y, .07, 'brass')
        if out:
            for x in (-1.45, 1.45):
                s.box(x*X + (-.3 - out/2)*Y + (z - .05)*Z, (.07, out, .7), 'silver', edge=.02)
            for k in range(5):
                s.box((-1.42 + .23*k)*Y + (z + .05)*Z, (2.7, .05, .86), 'cream', (-7, 0, 0), .02)
                s.box((1.0 - .5*k)*X + (-1.36 + .23*k)*Y + (z + .54)*Z, (.46, .06, .18), 'brass', (-7, 0, 0), .02)


@edition(916, "url:https://docs.python.org/3/library/re.html", "PATTERN TEETH",
         "A silver key with four teeth of different lengths hangs from a brass rail above a row of uneven bars; the "
         "pattern fits in one place only, where four coral bars rise to just below the four teeth.",
         21, 13, "ice")
def pattern_teeth(s):
    text, start = (2, 4, 1, 3, 2, 1, 4, 2, 3, 1, 4, 3, 1), 5
    s.box(-.09*Z, (4.9, 1.0, .18), 'ink')
    for i, height in enumerate(text):
        x = (i - 6)*.35
        hit = start <= i < start + 4
        s.box(x*X + height*.16*Z, (.28, .56, height*.32), 'coral' if hit else 'cream', edge=.03)
        if hit:
            low, high = height*.32 + .13, 1.92
            s.box(x*X + (low + high)/2*Z, (.28, .56, high - low), 'silver', edge=.03)
    middle = (start + 1.5 - 6)*.35*X
    s.box(middle + 1.98*Z, (1.42, .56, .3), 'silver')
    s.bar(middle + 2.1*Z, middle + 2.62*Z, .09, 'brass')
    s.bar(-2.34*X + 2.62*Z, 2.34*X + 2.62*Z, .07, 'brass')
    for x in (-2.34, 2.34):
        s.bar(x*X, x*X + 2.7*Z, .07, 'brass')


@edition(917, "url:https://www.loc.gov/standards/datetime", "OPEN ENDED CALENDAR",
         "A desk calendar marks one certain day with a solid coral block and an approximate day with a loose gold "
         "ring, while a jade bar starts on a day and runs off the page without an end.",
         22, 19, "jade")
def open_ended_calendar(s):
    at, (_, front, _) = leaning(O, -17, 0, 0)
    s.box(at(), (3.5, .1, 2.7), 'bone', (-17, 0, 0), .04)
    s.box(at(0, -.05, 1.08), (3.5, .12, .56), 'red', (-17, 0, 0), .04)
    back, _ = leaning(at(0, 0, 1.35), 17, 0, 0)
    s.box(back(0, .06, -1.35), (3.5, .08, 2.7), 'silver', (17, 0, 0), .04)
    for i in range(11):
        s.ring(at((i - 5)*.3, .05, 1.38), .13, .028, 'gold', X)
    for row in range(4):
        for column in range(7):
            s.box(at((column - 3)*.46, -.06, .5 - .5*row), (.33, .06, .33), 'ice', (-17, 0, 0), .03)
    s.box(at(-.92, -.16, .5), (.38, .26, .38), 'coral', (-17, 0, 0), .05)
    s.ring(at(.92, -.13, 0), .34, .05, 'gold', front)
    s.ball(at(-.46, -.2, -.5), .17, 'jade')
    s.bar(at(-.46, -.2, -.5), at(2.75, -.2, -.5), .09, 'jade')


@edition(918, "url:https://huggingface.co/datasets/princeton-nlp/SWE-bench", "PINNED BUG DRAWER",
         "Twelve beetles lie in tidy rows in a collector's drawer, each above its own brass plate; gold pins hold "
         "eleven of them, and a glowing pin has just caught the coral one, a bug that finally has its fix.",
         17, 47, "coral")
def pinned_bug_drawer(s):
    s.box(-.06*Z, (4.6, 4.2, .12), 'bone')
    for side in (-1, 1):
        s.box(side*2.32*X + .08*Z, (.16, 4.36, .48), 'bronze', edge=.04)
        s.box(side*2.1*Y + .08*Z, (4.6, .16, .48), 'bronze', edge=.04)
    for x in (-1.1, 1.1):
        s.ring(x*X - 2.23*Y + .06*Z, .15, .04, 'brass', Y)
    mats = ('lapis', 'jade', 'ink', 'violet', 'jade', 'olive', 'coral', 'lapis', 'ink', 'violet', 'lapis', 'jade')
    sizes = (1, .84, .95, 1.06, .9, 1.04, 1.08, .86, 1.05, .88, 1, .94)
    for i, (mat, k) in enumerate(zip(mats, sizes)):
        p = (i % 4 - 1.5)*1.09*X + (1.46 - 1.32*(i//4))*Y
        s.box(p - .5*Y + .015*Z, (.56, .15, .03), 'brass', edge=.01)
        c = p + .02*Y + .15*Z
        egg(s, c, np.array((.21, .27, .15))*k, mat)
        egg(s, c + .3*k*Y - .01*Z, np.array((.15, .1, .11))*k, mat)
        s.ball(c + .43*k*Y - .02*Z, .075*k, 'carbon', 16)
        s.tube([c + k*(y*Y + .152*(1 - (y/.27)**2)**.5*Z) for y in np.linspace(-.25, .22, 16)], .011, 'carbon', 8)
        for side in (-1, 1):
            for y, reach in ((.24, .16), (.04, .02), (-.12, -.16)):
                hip, knee = c + k*(side*.14*X + y*Y), c + k*(side*.31*X + (y + reach*.6)*Y + .06*Z)
                s.bar(hip, knee, .018, 'carbon')
                s.bar(knee, c + k*(side*.4*X + (y + reach*1.5)*Y) - .13*Z, .015, 'carbon')
            s.bar(c + k*(side*.03*X + .47*Y), c + k*(side*.15*X + .6*Y) + .03*Z, .012, 'carbon')
        new = mat == 'coral'
        pin = c + k*(.09*X + .04*Y)
        s.bar(pin, pin + (.85 if new else .42)*Z, .022, 'silver')
        s.ball(pin + (.85 if new else .42)*Z, .1 if new else .055, 'mint' if new else 'gold', 20)


@edition(919, "url:https://www.dynamsoft.com/codepool/python-zxing-zbar-barcode.html", "THREE READER SHELVES",
         "Three camera heads look out from the top of one cabinet; striped cartons fill five of the six shelves "
         "below the first, three below the second and two below the third, so the shelves tell which reader managed "
         "the most.",
         21, 14, "brass")
def three_reader_shelves(s):
    step, wide = .46, 1.36
    s.box(.44*Y + 1.38*Z, (3*wide + .1, .08, 6*step + .1), 'carbon')
    for i in range(4):
        s.box((i - 1.5)*wide*X + 1.38*Z, (.09, .96, 6*step + .07), 'silver', edge=.02)
    for k in range(7):
        s.box(k*step*Z, (3*wide + .09, .96, .07), 'silver', edge=.02)
    for bay, (full, mat) in enumerate(((5, 'jade'), (3, 'lapis'), (2, 'bronze'))):
        head = (bay - 1)*wide*X + (6*step + .26)*Z
        s.box(head, (.62, .62, .44), mat, edge=.08)
        s.disc(head - .36*Y, .17, .14, 'ink', Y)
        s.ring(head - .42*Y, .16, .035, 'gold', Y)
        for k in range(full):
            c = (bay - 1)*wide*X - .08*Y + (k*step + .2)*Z
            s.box(c, (1.08, .72, .32), mat, edge=.03)
            for j, thick in enumerate((.05, .1, .04, .04, .09, .05)):
                s.box(c + (-.32 + .12*j)*X - .37*Y, (thick, .03, .22), 'cream', edge=.01)


@edition(920, "url:https://automation.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/campaigns/"
         "swiftdecoder/documents/sps-ast-swiftdecoder-datasheet.pdf", "POCKET SCAN WINDOW",
         "A jade phone frame stands in front of a dark wall of cartons, and only the three labels seen through its "
         "open screen turn bright with clear stripes.",
         21, 14, "ice")
def pocket_scan_window(s):
    out = s.camera[:, 2]
    half, column_x = (.68, 1.42), -.6

    def ahead(p, y=-1.3):
        return p + (y - p[1])/out[1]*out
    centre = ahead(column_x*X)
    for row in range(3):
        for column in range(4):
            c = (column - 1.5)*1.2*X + (row - 1)*.98*Z
            s.box(c + .5*Y, (1.13, 1.0, .91), 'ink')
            lit = abs(ahead(c)[0] - centre[0]) < half[0]
            if lit:
                s.box(c - .02*Y, (.94, .06, .7), 'bone', edge=.02)
            for j, thick in enumerate((.05, .13, .04, .09, .04, .11)):
                s.box(c + (-.33 + .132*j)*X - .06*Y, (thick, .05, .5), 'ink' if lit else 'carbon', edge=.01)
    rim(s, centre, 2*half[0] + .32, 2*half[1] + .72, .16, .2, 'jade')
    for side in (-1, 1):
        s.box(centre + side*(half[1] + .17)*Z, (2*half[0] + .1, .2, .36), 'jade')
    s.disc(centre - .11*Y - (half[1] + .17)*Z, .12, .06, 'gold', Y)
    s.bar(centre - .11*Y + (half[1] + .17)*Z - .2*X, centre - .11*Y + (half[1] + .17)*Z + .2*X, .035, 'ink')


@edition(921, "url:https://medium.com/@limousyf/reconstructing-blurred-barcodes-with-generative-models-what-14-"
         "architectures-and-a-pile-of-07caa72734fb", "SHARPENED BAR EASEL",
         "An easel holds a framed label whose bars are swollen and run together on the left; past a coral blade they "
         "come out thin and sharp, and fourteen small brushes hang ready below the tray.",
         22, 12, "violet")
def sharpened_bar_easel(s):
    lean = (-11, 0, 0)
    at, _ = leaning(.35*Z, *lean)
    s.box(at(), (4.0, .06, 2.1), 'bone', lean, .02)
    rim(s, at(), 4.3, 2.4, .17, .22, 'brass', lean)
    for x, wide in ((-1.72, .34), (-1.33, .56), (-.88, .46), (-.45, .54)):
        s.box(at(x, -.1), (wide, .36, 1.9), 'violet', lean, .18)
    for x, wide in ((.24, .06), (.42, .13), (.62, .06), (.8, .06), (1.03, .2), (1.27, .06), (1.44, .11), (1.68, .06)):
        s.box(at(x, -.03), (wide, .05, 1.9), 'violet', lean, .01)
    s.box(at(-.05, -.22), (.12, .34, 2.06), 'coral', lean, .04)
    s.bar(at(-.05, -.3), at(-.05, -.75), .06, 'gold')
    s.ball(at(-.05, -.8), .15, 'gold')
    s.box(at(0, -.18, -1.32), (3.5, .46, .13), 'bronze', lean)
    for i in range(14):
        x = (i - 6.5)*.23
        s.bar(at(x, -.28, -1.36), at(x, -.28, -1.66), .03, 'silver')
        s.bar(at(x, -.28, -1.66), at(x, -.28, -1.86), .055, 'cream')
    top = at(0, .2, 1.62)
    for x in (-1.5, 1.5):
        s.bar(top + .1*np.sign(x)*X, x*X - .1*Y - 1.95*Z, .08, 'bronze')
    s.bar(top, 1.3*Y - 1.95*Z, .08, 'bronze')
    s.bar(top - .26*X + .04*Z, top + .26*X + .04*Z, .13, 'brass')


@edition(922, "url:https://cdn.standards.iteh.ai/samples/87123/95e7f4c6516b436685501fe759e0b8be/"
         "ISO-IEC-29158-2025.pdf", "GRADED DOT FAN",
         "Five metal leaves fan out from one brass pivot like a feeler gauge; each is punched with the same patch of "
         "dots, crisp and complete on the first leaf and almost gone on the rusty last one.",
         24, 14, "ice")
def graded_dot_fan(s):
    base, pivot = rotation(-20, 0, 0), -1.3*Z

    def at(x, y, z):
        return pivot + base @ np.array([x, y, z])
    dots = ('101010', '110101', '101100', '111011', '100110', '111111')
    rng = np.random.default_rng(3)
    for i in range(5):
        turn = base @ rotation(0, (i - 2)*27, 0) @ rotation(0, 0, 2.5*(i - 2))
        mat = 'rust' if i == 4 else 'silver'

        def leaf(x, y, z):
            return at(0, -.18*i, 0) + turn @ np.array([x, y, z])
        s.box(leaf(0, 0, 1.3), (.98, .09, 2.6), mat, pose(turn), .03)
        s.disc(leaf(0, 0, 2.6), .49, .09, mat, turn @ Y)
        size, slip, keep = ((.06, 0, 1), (.054, .008, 1), (.049, .016, .82), (.042, .026, .62), (.034, .036, .4))[i]
        for row, line in enumerate(dots):
            for column, on in enumerate(line):
                if on == '1' and rng.random() < keep:
                    x, z = rng.uniform(-slip, slip, 2)
                    s.disc(leaf((column - 2.5)*.14 + x, -.05, 2.66 - .14*row + z), size, .04, 'ink', turn @ Y)
    s.box(at(0, -.36, -.62), (1.1, 1.0, 1.5), 'jade', (-20, 0, 0), .16)
    s.disc(at(0, -.36, 0), .55, 1.0, 'jade', base @ Y)
    s.disc(at(0, -.9, 0), .3, .16, 'brass', base @ Y)
    s.box(at(0, -.99, 0), (.42, .04, .08), 'ink', pose(base @ rotation(0, 30, 0)), .01)


@edition(923, "doi:10.1145/3632410.3632461", "COARSE TO FINE",
         "A folding screen has three hinged panels, each taller than the last; the smallest shows a label only as "
         "nine rough blocks, the next as three broad bars, and the tallest as a row of fine crisp ones.",
         -6, 16, "gold")
def coarse_to_fine(s):
    hinge, floor = -2.0*X, -1.3
    broad = ((-.4, .26), (.02, .16), (.42, .24))
    fine = ((-.72, .05), (-.55, .13), (-.37, .05), (-.22, .05), (-.02, .17), (.18, .05), (.33, .05), (.5, .13), (.68, .05))
    for k, (wide, high) in enumerate(((1.2, 1.3), (1.5, 2.0), (1.95, 2.8))):
        turn = (0, 0, 28 if k % 2 else -28)
        at, (along, _, _) = leaning(hinge + (floor + high/2)*Z, *turn)
        s.box(at(wide/2), (wide - .1, .06, high - .1), 'bone', turn, .02)
        rim(s, at(wide/2), wide, high, .14, .2, 'red', turn)
        if k == 0:
            for i in range(9):
                s.box(at(.3 + .3*(i % 3), -.08, (i//3 - 1)*.335), (.285, .16, .32), ('carbon', 'cream', 'silver')[i % 3], turn, .04)
        for x, thick in ((), broad, fine)[k]:
            s.box(at(wide/2 + x, -.05), (thick, .2 - .075*k, high - .5), 'ink', turn, .05 if k == 1 else .01)
        for x in (.1, wide - .1):
            s.bar(at(x, 0, -high/2), at(x, 0, -high/2 - .2), .06, 'gold')
        hinge = hinge + wide*along
        if k < 2:
            for z in (.25, .75):
                s.bar(hinge + (floor + high*z - .13)*Z, hinge + (floor + high*z + .13)*Z, .09, 'gold')


@edition(924, "url:https://www.researchgate.net/publication/224257638_Fast_Chase_Decoding_Algorithms_and_"
         "Architectures_for_Reed-Solomon_Codes", "TWO WRONG STRINGS",
         "Most strings of a harp end exactly on its smooth curved neck, but two coral strings stop at the wrong "
         "height; mint rings on the neck show where the corrected strings would end.",
         -16, 12, "red")
def two_wrong_strings(s):
    def neck(x):
        u = (x + 1.8)/3.6
        return 1.55 - 1.1*u + .42*sin(TAU*u*.98)

    def board(x):
        return -1.62 + .47*(x + 1.8)
    s.tube([x*X + neck(x)*Z for x in np.linspace(-1.84, 1.95, 90)], .15, 'gold', normal=Y)
    s.bar(-1.86*X - 1.75*Z, -1.86*X + 1.6*Z, .13, 'gold')
    s.ball(-1.86*X + 1.62*Z, .27, 'gold')
    s.bar(-1.9*X - 1.72*Z, 1.98*X + (board(1.98) - .05)*Z, .2, 'red')
    s.disc(-1.6*X - 1.92*Z, .62, .18, 'red')
    s.ball(-1.9*X - 1.72*Z, .2, 'red')
    s.ball(1.95*X + neck(1.95)*Z, .19, 'gold')
    for i in range(13):
        x = -1.5 + i*.245
        wrong = {4: -.62, 9: .55}.get(i)
        top = neck(x) + (wrong or 0)
        s.bar(x*X + board(x)*Z, x*X + top*Z, .04 if wrong else .03, 'coral' if wrong else 'silver')
        if wrong:
            s.ball(x*X + top*Z, .12, 'coral')
            s.ring(x*X + neck(x)*Z, .2, .04, 'mint', unit(X + (neck(x + .01) - neck(x - .01))/.02*Z))


@edition(925, "doi:10.1016/j.engappai.2025.110259", "FRAMES ON TRIAL",
         "Three wire frames try to outline one tilted striped label on a blue parcel: the coral one cuts across it, "
         "the brass one is far too wide, and only the mint one follows its edges.",
         20, 12, "bronze")
def frames_on_trial(s):
    out = s.camera[:, 2]
    s.box(.5*Y - .1*Z, (4.0, 1.0, 2.7), 'lapis', edge=.08)
    for side in (-1, 1):
        s.box(.5*Y + side*1.35*Z - .1*Z, (.5, 1.02, .03), 'cream', edge=.01)
    s.box(-.01*Y - .1*Z, (.5, .03, 2.68), 'cream', edge=.01)
    label = -.05*Y - .1*Z
    turn = (0, -14, 0)
    at, _ = leaning(label, *turn)
    s.box(at(), (2.1, .08, 1.05), 'bone', turn, .02)
    for x, wide in ((-.84, .06), (-.65, .15), (-.44, .06), (-.25, .06), (-.02, .19), (.21, .06), (.4, .13), (.59, .06), (.8, .13)):
        s.box(at(x, -.03), (wide, .05, .84), 'ink', turn, .01)
    for far, size, shift, tilt, mat, thick in ((1.2, (2.34, 1.29), O, turn, 'mint', .07),
                                              (1.7, (3.1, 2.15), O, (0, 0, 0), 'brass', .1),
                                              (2.2, (2.1, 1.3), .55*X + .45*Z, (0, 0, 0), 'coral', .1)):
        rim(s, label + far*out + shift, *size, thick, thick, mat, tilt, .02)


@edition(926, "github:mchehab/zbar", "WEBCAM MIRROR",
         "A small card stands with its blank back to us; the webcam on top of the monitor sees the other side, and "
         "the bars appear large on the screen with one thin glowing line across them.",
         21, 13, "ember")
def webcam_mirror(s):
    lean = (-6, 0, 0)
    at, _ = leaning(.6*Y + .3*Z, *lean)
    s.box(at(0, .1), (3.9, .12, 2.5), 'ink', lean)
    rim(s, at(), 4.0, 2.6, .15, .3, 'silver', lean)
    s.bar(at(0, .3, -.8), at(0, .3, -1.95), .15, 'silver')
    s.disc(.75*Y - 1.66*Z, .85, .12, 'silver')
    s.box(at(0, .02), (3.1, .06, 1.86), 'bone', lean, .02)
    x = -1.32
    for wide, gap in ((.08, .11), (.2, .11), (.08, .13), (.08, .11), (.28, .13), (.08, .11), (.16, .11), (.08, .11), (.24, .13), (.08, .11), (.14, 0)):
        s.box(at(x + wide/2, -.02), (wide, .04, 1.56), 'ink', lean, .01)
        x += wide + gap
    s.bar(at(-1.55, -.1), at(1.55, -.1), .032, 'ember')
    card = -1.35*X - 1.5*Y - 1.05*Z
    eye = at(0, -.05, 1.8)
    look = unit(-.5*X - .85*Y - .42*Z)
    s.box(at(0, 0, 1.4), (.6, .46, .16), 'ink', lean)
    s.ball(eye, .42, 'jade')
    s.disc(eye + .37*look, .27, .16, 'ink', look)
    s.ring(eye + .45*look, .25, .055, 'gold', look)
    s.ball(eye + .4*look, .11, 'ice', 16)
    s.box(card, (1.5, .07, .95), 'cream', (0, 0, -8), .02)
    s.box(card - .55*Z, (.62, .4, .18), 'brass', (0, 0, -8), .04)


@edition(927, "github:metafloor/bwip-js", "BARCODE TYPEWRITER",
         "A red typewriter rolls out a pale sheet that already carries thick and thin upright bars, and one coral "
         "type arm is raised against the roller to strike the next one.",
         20, 20, "red")
def barcode_typewriter(s):
    s.box(-.75*Z - .1*Y, (3.5, 2.6, .34), 'red', edge=.12)
    s.box(.55*Y - .2*Z, (3.2, 1.2, .95), 'red', edge=.14)
    s.box(-.065*Y - .2*Z, (2.86, .05, .72), 'ink', edge=.02)
    for row in range(3):
        for column in range(9 - row % 2):
            p = ((column - 4 + .5*(row % 2))*.34)*X + (-1.12 + .32*row)*Y + (-.42 + .16*row)*Z
            s.bar(p - .3*Z, p, .035, 'silver')
            s.disc(p, .125, .08, 'cream')
    s.bar(-1.75*X + .6*Y + .52*Z, 1.75*X + .6*Y + .52*Z, .3, 'carbon')
    for x in (-1.85, 1.85):
        s.disc(x*X + .6*Y + .52*Z, .26, .16, 'brass', X)
    s.bar(-1.7*X + .35*Y + .62*Z, -2.25*X - .25*Y + .95*Z, .045, 'silver')
    lean = (-9, 0, 0)
    at, _ = leaning(.42*Y + .6*Z, *lean)
    s.box(at(0, 0, .95), (2.5, .05, 2.0), 'bone', lean, .02)
    for x, wide in ((-.95, .08), (-.74, .17), (-.52, .06), (-.36, .06), (-.12, .22), (.12, .06), (.28, .06), (.48, .15), (.72, .08), (.92, .13)):
        s.box(at(x, -.02, .85), (wide, .04, 1.5), 'ink', lean, .01)
    s.bar(-.3*Y + .3*Z, .22*Y + .98*Z, .05, 'coral')
    s.box(.24*Y + 1.02*Z, (.2, .12, .26), 'coral', (-9, 0, 0), .03)


@edition(928, "arxiv:2612.10543", "SMALL ON STILTS",
         "A small brass figure on stilts of stacked coloured blocks stands as tall as the big silver one, and the two hold up the same "
         "quickening mint wave: curated skills lift the lesser model.",
         -12, 13, "ice")
def small_on_stilts(s):
    def figure(foot, tall, wide, mat):
        """A bell-shaped body with a round head."""
        k = np.linspace(0, 1, 60)
        r = np.interp(k, (0, .04, .3, .6, .76, .85, .92, 1), (.31, .33, .21, .18, .26, .2, .1, .09))
        r = np.convolve(np.pad(r, 3, 'edge'), np.ones(7)/7, 'valid')*wide
        s.tube(foot + k[:, None]*tall*Z, r[:, None, None], mat, 40, X)
        s.disc(foot + .03*Z, .34*wide, .06, mat)
        s.ball(foot + (tall + .2*wide)*Z, .29*wide, mat, 40)

    def arm(mat, shoulder, elbow, hand):
        t = np.linspace(0, 1, 30)[:, None]
        s.tube((1-t)**2*shoulder + 2*t*(1-t)*elbow + t*t*hand, .085, mat)
        s.ball(hand, .125, mat)
    figure(1.7*X, 2.55, 1.45, 'silver')
    arm('silver', 1.42*X + 2.0*Z, .95*X + 1.9*Z, .98*X - .05*Y + 2.6*Z)
    arm('silver', 2.02*X + 2.0*Z, 2.75*X + 1.6*Z, 2.0*X - .3*Y + 1.35*Z)
    small = -1.7*X + 1.86*Z
    figure(small, 1.05, .95, 'brass')
    arm('brass', small + .18*X + .84*Z, small + .45*X + .6*Z, -1.1*X - .05*Y + 2.6*Z)
    arm('brass', small - .18*X + .84*Z, small - .55*X + .6*Z, small - .65*X - .05*Y + 1.05*Z)
    s.box(small - .05*Z, (1.0, .5, .1), 'brass', edge=.04)
    for e in (-1, 1):
        for i, mat in enumerate(('jade', 'coral', 'violet')*2):
            s.box((-1.7 + e*(.5 - .045*i))*X + (.15 + .3*i)*Z, (.28, .28, .285), mat, (0, -9*e, 0), .05)
    t = np.linspace(0, 1, 300)
    size = np.where(t < .82, .07 + .75*t**2.4, .536*np.exp(-22*(t - .82)))
    wave = size*np.sin(TAU*(1.7*t + 4.4*t**3.4))
    s.tube((-1.1 + 2.08*t)[:, None]*X - .05*Y + (2.6 + wave)[:, None]*Z, .055, 'mint', 12, Y)


@edition(929, "url:https://nodejs.org/en/blog/release/v24.7.0", "SEVENTH DOOR OPEN",
         "A curved wall has twenty-four small doors in three rows; only the seventh door of the top row has dropped "
         "open, and on it lies a new capsule made of a brass half and a pale half.",
         -20, 16, "jade")
def seventh_door_open(s):
    radius, step, high = 3.2, 12.6, .92
    wide = 2*radius*sin(step*pi/360)
    for row in range(3):
        for column in range(8):
            a = (column - 3.5)*step
            turn = (0, 0, -a)
            at, _ = leaning(radius*(sin(a*pi/180)*X + cos(a*pi/180)*Y) + (1 - row)*high*Z, *turn)
            if row == 0 and column == 6:
                s.box(at(0, .4), (wide - .1, .06, high - .1), 'ember', turn, .02)
                for side in (-1, 1):
                    s.box(at(side*(wide/2 - .04), .25), (.08, .5, high), 'ink', turn, .02)
                    s.box(at(0, .25, side*(high/2 - .04)), (wide, .5, .08), 'ink', turn, .02)
                s.box(at(0, -.46, -high/2 + .02), (wide - .09, .92, .1), 'jade', turn, .03)
                s.bar(at(-.17, -.5, -.17), at(.02, -.5, -.17), .2, 'brass')
                s.bar(at(.02, -.5, -.17), at(.2, -.5, -.17), .2, 'cream')
                s.ball(at(-.17, -.5, -.17), .2, 'brass')
                s.ball(at(.2, -.5, -.17), .2, 'cream')
                continue
            s.box(at(0, .25), (wide, .5, high), 'ink', turn, .02)
            s.box(at(0, -.04), (wide - .09, .1, high - .1), 'jade', turn, .03)
            s.ball(at(.2, -.12), .06, 'gold', 16)


@edition(930, "url:https://www.postgresql.org/docs/17/sql-do.html", "NAMELESS PERFORMER",
         "On a toy stage with its red curtains tied back, a cream block in a dark eye mask stands behind a row of "
         "glowing bulbs; the plaque below is blank, for this block of code has no name and plays only once.",
         14, 14, "violet")
def nameless_performer(s):
    s.box(.1*Y - 1.45*Z, (4.3, 1.9, .54), 'bronze', edge=.05)
    s.box(.9*Y - .05*Z, (4.0, .08, 2.4), 'ink')
    s.box(.2*Y + 1.2*Z, (4.0, 1.4, .1), 'ink')
    s.box(-.6*Y + 1.27*Z, (4.3, .34, .32), 'gold', edge=.05)
    for side in (-1, 1):
        s.box(side*1.96*X - .6*Y - .05*Z, (.24, .3, 2.4), 'gold', edge=.05)
        s.box(side*1.96*X + .2*Y - .05*Z, (.1, 1.4, 2.4), 'ink')
        s.ball(side*1.96*X - .6*Y + 1.58*Z, .17, 'gold')
        for fold in range(6):
            top, tie, foot = 1.78 - .19*fold, 1.76 - .055*fold, 1.78 - .12*fold
            path = []
            for t in np.linspace(0, 1, 40):
                pull = (.5 + .5*cos(pi*t/.6))*(top - tie) if t < .6 else (.5 - .5*cos(pi*(t - .6)/.4))*(foot - tie)
                path.append(side*(tie + pull)*X + (.07*(fold % 2) - .36)*Y + (1.1 - 2.27*t)*Z)
            s.tube(path, .115, 'red', normal=Y)
        s.ring(side*1.62*X - .36*Y - .26*Z, .24, .045, 'gold', Z)
    for i in range(5):
        for r in (.33, .2, .07):
            s.ring((i - 2)*.74*X - .56*Y + 1.12*Z, r, .075, 'red', -Y, (180, 360))
    for i in range(7):
        s.ball((i - 3)*.5*X - .87*Y - 1.24*Z, .07, 'ember', 16)
    half = .63
    block = .12*Y + (half - 1.18)*Z
    s.box(block, (2*half, 2*half, 2*half), 'cream', edge=.07)
    s.box(block + .17*Z, (2*half + .06, 2*half + .06, .2), 'ink', edge=.03)
    for side in (-1, 1):
        lobe, tilt = block + side*.29*X - (half + .02)*Y + .19*Z, (0, -18*side, 0)
        egg(s, lobe, np.array((.42, .1, .28)), 'ink', tilt)
        egg(s, lobe + side*.02*X - .08*Y + .01*Z, np.array((.19, .05, .1)), 'bone', tilt)
    s.box(-.87*Y - 1.51*Z, (1.4, .05, .25), 'cream', edge=.02)
    for x in (-.6, .6):
        s.ball(x*X - .9*Y - 1.51*Z, .045, 'brass', 12)


@edition(931, "url:https://www.postgresql.org/docs/current/pgcrypto.html", "FOUR CIPHER TOOLS",
         "The two doors of a tool cupboard stand open and show four compartments: a coral fingerprint on a card, a "
         "salt shaker, a pair of gold keys and a jade padlock.",
         11, 12, "lapis")
def four_cipher_tools(s):
    s.box(.4*Y, (2.7, .1, 3.0), 'ink')
    rim(s, O, 2.8, 3.1, .13, .8, 'bronze')
    s.box(O, (2.6, .74, .1), 'bronze', edge=.03)
    s.box(O, (.1, .74, 2.9), 'bronze', edge=.03)
    for side in (-1, 1):
        turn = (0, 0, side*58)
        door, _ = leaning(side*1.4*X - .42*Y, *turn)
        s.box(door(side*.68), (1.36, .1, 3.1), 'lapis', turn, .04)
        for z in (-.76, .76):
            s.box(door(side*.68, -.06, z), (.95, .05, 1.1), 'ink', turn, .02)
        s.ball(door(side*1.22, -.12), .08, 'gold', 16)
    c = -.67*X + .74*Z
    s.box(c + .1*Y, (1.0, .08, 1.12), 'cream', (-6, 0, 0), .03)
    for r, left, right in ((.09, .3, .16), (.19, .36, .34), (.29, .3, .4), (.39, .16, .26)):
        s.ring(c - .02*Y + .06*Z, r, .034, 'coral', -Y, (0, 180))
        for side, drop in ((-1, left), (1, right)):
            s.bar(c - .02*Y + side*r*X + .06*Z, c - .05*Y + side*r*X - drop*Z, .034, 'coral')
    c = .67*X + .48*Z
    s.disc(c, .31, .72, 'ice', segments=10)
    s.disc(c + .38*Z, .34, .12, 'silver')
    s.ball(c + .4*Z, .31, 'silver')
    for x, z in ((0, .3), (-.13, .25), (.13, .25), (-.07, .17), (.08, .17)):
        s.ball(c + .4*Z + x*X + z*Z - (.093 - x*x - z*z)**.5*Y, .03, 'ink', 12)
    for x, lean in ((-.9, 12), (-.46, -12)):
        at, _ = leaning(x*X - .5*Z, 0, lean, 0)
        s.ring(at(), .17, .055, 'gold', Y)
        s.bar(at(0, 0, -.15), at(0, 0, -.8), .05, 'gold')
        for z in (-.6, -.74):
            s.bar(at(0, 0, z), at(.17, 0, z), .045, 'gold')
    c = .67*X - .95*Z
    s.box(c, (.72, .4, .6), 'jade')
    s.ring(c + .3*Z, .24, .065, 'silver', -Y, (0, 180))
    s.ball(c - .2*Y + .02*Z, .08, 'ink', 16)


@edition(932, "doi:10.6028/nist.cswp.39", "GAPLESS PANE SWAP",
         "Two panes share one track behind a gold window frame: a new jade pane studded with a lattice of points "
         "pushes out the old rust pane with its single curve, and the window never stands open.",
         19, 15, "gold")
def gapless_pane_swap(s):
    for side in (-1, 1):
        s.box(.62*X + side*1.2*Z, (4.5, .42, .17), 'ink', edge=.04)
    s.box(2.84*X, (.14, .42, 2.57), 'ink', edge=.04)
    meet, wide, high = .02, 2.55, 2.2
    s.box((meet - wide/2)*X, (wide, .14, high), 'rust', edge=.03)
    curve = []
    for u in np.linspace(-1.62, 1.62, 90):
        x = u*u - 1.3247
        curve.append((meet - 1.72 + .47*x)*X - .08*Y + .47*np.sign(u)*max(0, x**3 - x + 1)**.5*Z)
    s.tube(curve, .06, 'cream', normal=Y)
    s.box((meet + wide/2 + .01)*X, (wide, .14, high), 'jade', edge=.03)
    for x in range(6):
        for z in range(5):
            s.ball((meet + .28 + .37*x + .1*(z % 2))*X - .08*Y + (z - 2)*.4*Z, .065, 'gold', 16)
    rim(s, -.24*Y, 2.1, 2.92, .2, .3, 'gold')


@edition(933, "url:https://www.rfc-editor.org/info/rfc9763", "SPLIT SEAL PAIR",
         "Two framed certificates stand hinged like an open book; both show the same portrait, and each carries one "
         "half of a coral seal that is whole only while they stand together.",
         7, 9, "bronze")
def split_seal_pair(s):
    for side, mat in ((-1, 'lapis'), (1, 'jade')):
        turn = (0, 0, -side*17)
        at, (_, back, _) = leaning(O, *turn)
        middle = side*1.14
        s.box(at(middle), (2.0, .06, 2.7), 'bone', turn, .02)
        rim(s, at(middle), 2.24, 2.94, .16, .2, mat, turn)
        face = side*.12 + middle
        s.disc(at(face, -.09, .84), .25, .14, 'ink', back)
        s.disc(at(face, -.09, .22), .4, .14, 'ink', back)
        s.box(at(face, -.09, .01), (.8, .14, .42), 'ink', turn, .03)
        for k, wide in enumerate((1.2, .9, 1.2)):
            s.box(at(face, -.04, -.42 - .25*k), (wide, .04, .1), mat, turn, .02)
        for r in (.08, .22, .36, .5):
            s.ring(at(side*.061, -.2, -.62), r, .075, 'coral', -back, (90, 270) if side < 0 else (-90, 90))


@edition(934, "github:openssl/openssl", "BOOKCASE PADLOCK",
         "A large padlock with its steel shackle lifted open has a bookcase for a body; two shelves full of coloured "
         "volumes stand where the locking parts would be.",
         -24, 15, "brass")
def bookcase_padlock(s):
    wide, high = 3.7, 2.4
    s.box(.42*Y, (wide - .1, .1, high - .1), 'ink')
    rim(s, O, wide, high, .24, .95, 'brass', edge=.1)
    s.box(O, (wide - .4, .9, .16), 'brass', edge=.04)
    rng = np.random.default_rng(4)
    mats = ('lapis', 'jade', 'red', 'cream', 'violet', 'ice', 'coral', 'olive')
    for shelf in (-1, 1):
        x, k = -1.58, 0
        while x < 1.42:
            thick, tall = rng.uniform(.13, .25), rng.uniform(.62, .82)
            floor = -.96 if shelf < 0 else .08
            mat = mats[(3*k + (shelf > 0)*5) % 8]
            s.box((x + thick/2)*X - .08*Y + (floor + tall/2)*Z, (thick - .02, .62, tall), mat, edge=.03)
            for z in (.16, tall - .14):
                s.box((x + thick/2)*X - .4*Y + (floor + z)*Z, (thick - .02, .03, .04), 'gold', edge=.01)
            x, k = x + thick, k + 1
    r, top = 1.0, high/2
    path = [-r*X + (top - .1 + 1.05*k/14)*Z for k in range(14)]
    path += [-r*cos(a)*X + (top + .95 + r*sin(a))*Z for a in np.linspace(0, pi, 42)]
    path += [r*X + (top + .95 - .075*k)*Z for k in range(1, 9)]
    s.tube(path, .2, 'silver', 24, Y)
    for x in (-r, r):
        s.disc(x*X + (top + .02)*Z, .3, .1, 'ink')


@edition(935, "url:https://www.w3.org/TR/sparql12-rl", "ROLLING RULE FRAME",
         "A silver frame rolls along a zigzag of linked nodes; behind it every two links are closed into a triangle "
         "by a new bar, the newest one glows, and ahead the zigzag is still open.",
         -18, 13, "olive")
def rolling_rule_frame(s):
    step, now = .84, 4
    nodes = [((i - 3.7)*step)*X + (.82 if i % 2 else -.72)*Z for i in range(8)]
    s.box(-1.72*Z - .1*X, (7.2*step, .56, .18), 'ink')
    for i in (0, 6):
        s.bar(nodes[i], nodes[i]*[1, 1, 0] - 1.7*Z, .05, 'silver')
    for i, p in enumerate(nodes):
        s.ball(p, .21, 'cream')
        if i:
            s.bar(nodes[i - 1], p, .07, 'brass')
        if 2 <= i <= now:
            s.bar(nodes[i - 2], p, .085, 'mint' if i == now else 'jade')
    centre = nodes[now - 1]*[1, 1, 0]
    rim(s, centre + .06*Z, 2.56, 2.74, .19, .5, 'silver')
    for x in (-.9, .9):
        s.disc(centre + x*X - 1.46*Z - .3*Y, .2, .14, 'coral', Y)


@edition(936, "doi:10.14778/3749646.3749727", "TWIN MARBLE BOARDS",
         "Two marble boards look alike, but one ramp on the right board has a gap; three marbles share a tray on the "
         "left, while on the right one glowing marble has dropped into the other tray.",
         22, 12, "coral")
def twin_marble_boards(s):
    lean = (-7, 0, 0)
    s.box(-1.72*Z + .1*Y, (4.7, 1.1, .16), 'ink')
    for side in (-1, 1):
        at, _ = leaning(side*1.14*X, *lean)
        s.box(at(0, .1), (2.1, .08, 3.2), 'lapis', lean, .02)
        rim(s, at(0, -.05), 2.16, 3.26, .12, .4, 'brass', lean)
        for k, z in enumerate((1.0, .42, -.16)):
            way = 1 if k % 2 == 0 else -1
            slope = (-7, way*13, 0)
            mat = 'coral' if side > 0 and k == 2 else 'cream'
            for part in ((-.42, .56), (.42, .56)) if mat == 'coral' else ((0, 1.44),):
                x = -way*.2 + part[0]
                s.box(at(x, -.08, z - way*x*.23), (part[1], .3, .09), mat, slope, .02)
        s.box(at(0, -.08, -1.12), (.08, .34, .7), 'brass', lean, .02)
        for x, z in ((.3, -1.42), (.58, -1.42), (.44, -1.18)) if side < 0 else ((.3, -1.42), (.58, -1.42), (-.4, -1.42)):
            s.ball(at(x, -.1, z), .14, 'silver' if x > 0 else 'ember')


@edition(937, "github:motleyai/slayer", "FIVE KEY ORGAN",
         "A small organ has only five broad keys in front of twenty uneven pipes; every key has the colour of the "
         "four pipes it plays, and the pressed coral key makes its pipes glow.",
         -19, 16, "jade")
def five_key_organ(s):
    s.box(.25*Y - 1.15*Z, (4.5, 1.3, 1.0), 'ink', edge=.08)
    s.box(-.95*Y - 1.0*Z, (4.5, 1.2, .16), 'bronze', edge=.05)
    tall = (1.5, 2.3, 1.2, 1.9, 2.6, 1.6, 2.2, 1.3, 1.8, 2.7, 1.5, 2.4, 1.4, 2.0, 1.1, 2.5, 1.7, 1.2, 2.1, 1.6)
    mats = ('gold', 'jade', 'coral', 'silver', 'lapis')
    for i, h in enumerate(tall):
        group = i//4
        x = (i - 9.5)*.215
        s.bar(x*X + .25*Y - .66*Z, x*X + .25*Y + (h - .66)*Z, .1, mats[group])
        s.box(x*X + .155*Y - .42*Z, (.1, .04, .1), 'ember' if group == 2 else 'ink', edge=.01)
        if group == 2:
            s.ball(x*X + .25*Y + (h - .66)*Z, .1, 'ember')
    for k, mat in enumerate(mats):
        down = k == 2
        s.box((k - 2)*.86*X - 1.05*Y - (.86 if down else .8)*Z, (.8, .9, .16), mat, (8 if down else 0, 0, 0), .04)

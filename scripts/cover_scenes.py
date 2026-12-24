"""One distinct sculpture per published source. Coordinates use a vertical Z axis.

These are conceptual illustrations of the named subjects, not measured plots,
photographs or reproductions of figures in the cited works.
"""
from math import cos, sin, pi
import numpy as np

from art_studio import Studio, X, Y, Z, O, TAU, basis, rotation, unit


def orbit(count, radius=1., axis=Z, offset=0):
    u, v, _ = basis(axis)
    return [radius*(u*cos(angle)+v*sin(angle))
            for angle in (offset+TAU*i/count for i in range(count))]


def sculpture(index):
    source, label, idea, angle, elevation, cast = EDITIONS[index]
    scene = Studio(angle, elevation, cast)
    ball, bar, box = scene.bead, scene.rod, scene.block
    ring, disc, tube = scene.hoop, scene.drum, scene.tube
    symmetric = (-1, 1)
    time = np.linspace(0, 1, 100)
    def chain(points, radius=.042, mat='brass'):
        for a,b in zip(points, points[1:]):
            bar(a,b,radius,mat)

    def spiral(turns, radius, length, axis=Z, phase=0):
        u,v,w = basis(axis)
        return np.array([u*radius*cos(TAU*turns*t+phase) + v*radius*sin(TAU*turns*t+phase)
                         + w*length*(t-.5) for t in time])

    def ticks(p, r, n, axis=Z, depth=.1, mat="gold"):
        for i,d in enumerate(orbit(n, 1, axis)):
            bar(p+d*r,p+d*(r+depth*(2 if i%5==0 else 1)),.016,mat)


    if index == 414:  # sealed record
        disc(O,1.04,3.7,'ink',X)
        for x,m in zip((-1.12,0,1.12),('jade','cream','brass')):
            disc(x*X,1.2,.88,m,X)
            ring((x-.32)*X,1.2,.03,'gold',X)
        for sign in symmetric:
            disc(sign*1.88*X,.89,.08,'brass',X,hole=.68)
            ball(sign*1.6*X,.64,'ember')

    elif index == 417:  # intent sorter
        for i,mat in enumerate(('jade','brass','coral')):
            p=(i-1)*1.51*X
            disc(p,.68,.62,mat,hole=.53)
            ring(p+.31*Z,.61,.07,'gold')
            bar(p+.37*Z,1.42*Z,.06,'silver')
        disc(1.45*Z,.56,.51,'ink',hole=.29)
        ball(2.21*Z,.38,'cream')

    elif index == 418:  # vector reordering
        for i,y in enumerate((-1.2,-.6,0,.6,1.2)):
            p=y*Y
            box(p,(4.8,.42,.18),'ink')
            bar(p-2.2*X+.13*Z,p+2.2*X+.13*Z,.064,'silver')
            disc(p+(-2+.33*[1,3,0,4,2][i])*X+.23*Z,.22,.41,'jade')
            box(p+(.25+.43*i)*X+.45*Z,(.32,.44,.85),'gold' if i==4 else 'cream')

    elif index == 419:  # root authority
        for i in range(4):
            disc((i*.25)*Z,.95+.18*i,.19,'brass' if i%2 else 'jade',hole=.65)
        for p in orbit(9,.88):
            bar(p,p*1.43-1.13*Z,.085,'silver')
            ball(p*1.43-1.13*Z,.18,'cream')
        ball(.63*Z,.62,'ember')

    elif index == 420:  # migration bridge
        box(-1.8*X,(1.3,1.8,.63),'ink')
        for i in range(9):
            box((i-4)*.38*X + (.35+.064*i)*Z,(.31,1.26,.14),'brass' if i<4 else 'cream')
        for y in symmetric:
            tube(np.array([X*(3.46*t-1.73)+Y*.8*y+Z*(.37+t*.55+sin(pi*t)*.8) for t in time]),.045,'bronze')
        disc(1.98*X+.38*Z,.89,.95,'jade')
        ring(1.98*X+1.71*Z,.83,.125,'gold',X)

    elif index == 421:  # three patches
        for i in range(-2,3):
            for j in range(-1,2):
                p=.94*i*X+(1.08*j+.54*(i%2))*Y
                raised={(1,0):.39,(-1,-1):.79,(0,0):1.1}.get((i,j),0)
                disc(p,.597,.35,'ink',segments=6)
                if raised:
                    bar(p,p+Z*raised,.16,'gold')
                    disc(p+Z*raised,.56,.27,'coral',segments=6)
                    disc(p+Z*(raised+.14),.33,.035,'brass',segments=6)

    elif index == 422:  # ephemeral identity
        for x in (-.32,.32):
            disc(x*X,1.31,.13,'silver',X,.99)
            ticks(x*X,1.32,28,X,.07,'jade')
        bar(-2.1*X,.43*X,.15,'brass')
        ring(-2.37*X,.43,.13,'gold',Y)
        for i in range(4):
            bar(X*(i*.23-1), X*(i*.23-1)-Z*(.25+.11*(i%2)),.09,'gold')
        disc(1.35*X,.79,1.36,'jade',X,.25,8)

    elif index == 423:  # key encapsulation
        n=unit(X+.32*Z)
        for s in symmetric:
            disc(n*s*1.68,.95,1.32,'lapis',n,.75,9)
            ring(n*s*1.04,.81,.08,'gold',n)
            disc(n*s*2.36,.9,.16,'silver',n,segments=9)
        ball(O,.62,'cream')
        ring(O,.75,.026,'mint',n)

    elif index == 424:  # transition compass
        disc(O,1.78,.4,'ink')
        ticks(.23*Z,1.35,60,Z,.15,'cream')
        for i in range(4):
            ring(.28*Z,1.22,.075,('gold','jade','bronze','silver')[i],Z,(i*90+6,i*90+87))
        n=unit(X+1.4*Y)
        for s,m in zip(symmetric,('cream','coral')):
            box(.43*Z+n*s*.66,(.28,1.26,.15),m,(0,0,-36))
        ball(.51*Z,.28,'gold')

    elif index == 425:  # before the call
        for i in range(3):
            box((i*.23-1.23)*Z,(2.7,1.39,.18),('ink','jade','cream')[i])
        ring(.04*Z,.51,.16,'brass',Y,(18,272))
        bar(.51*Z,.51*Z+Z*1.24,.14,'brass')
        ring(1.99*Z,.29,.09,'gold',Y)
        disc(-.66*Z,.48,.21,'ember')
        for p in (-1.04*X,1.04*X):
            disc(p-.73*Z,.13,.55,'silver')

    elif index == 426:  # connection groups
        box(O,(4.6,.9,1.49),'ink')
        for i,x in enumerate((-1.62,-.55,.55,1.62)):
            p=X*x-.45*Y
            disc(p,.45,.3,'brass',Y,.31,8)
            disc(p-.47*Y,.26,.87,'ice' if i<2 else 'jade',Y)
            tube(np.array([p-X*.3*t-Y*(.8+1.06*t)-Z*(1.12*t*t) for t in time]),.12,'lapis' if i<2 else 'silver')

    elif index == 427:  # live session gauges
        box(-1.17*Z,(4.59,.91,.36),'jade')
        for i,x in enumerate((-1.4,0,1.4)):
            p=x*X+(.49 if i==1 else 0)*Z
            bar(x*X-Z,p,.13,'brass')
            disc(p,.72,.39,'brass',Y)
            disc(p-.23*Y,.62,.12,'ink',Y)
            ticks(p-.31*Y,.45,22,Y,.06,'bone')
            bar(p-.36*Y,p-.36*Y+.47*orbit(8,axis=Y)[i*2+1],.036,'coral')
            ball(p-.37*Y,.091,'gold')

    elif index == 428:  # model inventory
        for i,m in enumerate(('violet','lapis','ice','jade','gold')):
            p=1.08*(i-2)*X-.42*i*Z
            box(p,(1,.96,.15),'brass')
            disc(p+.34*Z,.45,.47,m,segments=i+3)
            bar(p+.65*Y,p+.65*Y+(i*.42-2)*Z,.064,'silver')

    elif index == 429:  # crypto parts list
        for i,mat in enumerate(('carbon','brass','jade','cream')):
            disc(i*.73*Z,1.41-.14*i,.16,mat,hole=.49,segments=8 if i%2==0 else 48)
        for p in orbit(6,.88):
            bar(p-.61*Z,p+2.49*Z,.051,'silver')
            disc(p+2.53*Z,.13,.09,'gold',segments=6)
        disc(1.18*Z,.29,3.52,'bronze')

    elif index == 430:  # profile interfaces
        for i,(sides,mat) in enumerate(((5,'olive'),(8,'silver'),(32,'brass'))):
            p=Y*(1.31-i*1.31)
            box(p-1.21*Z,(2.2,.49,.25),'carbon')
            disc(p,1.32-.16*i,.26,mat,Y,.77-.14*i,sides)
        bar(-1.98*Y,2.2*Y,.21,'ember')

    elif index == 431:  # hybrid agreement
        for phase,mat in ((0,'jade'),(pi,'brass')):
            tube(spiral(1.5,.62,3.6,X,phase),.205,mat,24,X)
        for s in symmetric:
            disc(s*1.94*X,.93,.36,'silver',X,segments=8)
            disc(s*2.17*X,.72,.19,'ink',X,.23)

    elif index == 432:  # paired ssh channel
        for s,m in zip(symmetric,('silver','gold')):
            tube(np.array([X*(3*t-2.76)+s*Y*(1.46-t)+s*Z*(.7-.47*t) for t in time]),.245,m)
        disc(.9*X,1.13,1.51,'lapis',X,.57,6)
        disc(1.69*X,.8,.18,'brass',X,.49)
        ball(1.57*X,.45,'star')

    elif index == 433:  # composite certificate
        for i,mat in enumerate(('jade','cream')):
            box(.28*i*Z,(3.61,2.16,.21),mat,(0,0,i*14))
        for i,mat in enumerate(('brass','bronze')):
            p=(i-.5)*.95*X
            disc(p+Z*(.47+i*.22),.81,.19,mat,hole=.34,segments=12)
        for x in (-1.25,1.25):
            disc(x*X+.45*Z,.09,.06,'gold')

    elif index == 434:  # dual message seal
        box(O,(3.9,2.54,.39),'red')
        for s in symmetric:
            bar(X*(s*1.83)+Y*1.17+.22*Z,-.28*Y+.22*Z,.06,'gold')
            disc(X*s*.42-.28*Y+.33*Z,.41,.28,'brass' if s<0 else 'cream',segments=8)
            disc(X*s*.42-.28*Y+.5*Z,.17,.07,'bronze')

    elif index == 435:  # password archive
        bar(-2.38*X,2.38*X,.58,'bronze')
        for i in range(5):
            p=(i-2)*.83*X
            disc(p,1.1,.68,'brass' if i==2 else 'carbon',X,segments=12)
            for d in orbit(12,1.09,X,i*.524):
                ball(p+d,.095,'mint' if i==2 else 'cream')
            ring(p+.32*X,1.1,.03,'gold',X)

    elif index == 436:  # signature forest
        disc(-.25*Z,.73,.45,'brass',segments=8)
        last=[O]
        for level in range(3):
            nodes=[]
            for p in last:
                for s in symmetric:
                    q=p+.68*Z+s*1.05/(2**level)*X+(-1)**level*.33*s*Y
                    bar(p,q,.065,'jade')
                    ball(q,.18,'gold' if level==2 else 'cream')
                    nodes.append(q)
            last=nodes

    elif index == 437:  # stateless seal
        disc(-1.16*Z,1.51,.25,'violet',hole=.57)
        pts=spiral(2.4,1.03,2.11)
        tube(pts,.039,'gold',12,Z)
        for i,p in enumerate(pts[::4]):
            ball(p,.16,'cream' if i%4 else 'ember')
        disc(O,.31,2.43,'silver',segments=6)

    elif index == 438:  # protocol sunset
        box(-.4*Z,(3.8,1.73,.54),'ink')
        for i,m in enumerate(('bronze','silver','jade')):
            p=(i-1)*1.16*X
            disc(p,.43,.23,'brass',hole=.28)
            q=p+(-.73*Y+.39*Z if i!=2 else .13*Y+1.46*Z)
            bar(p,q,.097,'silver')
            ball(q,.34,m)

    elif index == 439:  # signed message lattice
        for x in range(-3,4):
            bar(x*.7*X-1.25*Y,x*.7*X+1.25*Y,.031,'silver')
            for i in range(4):
                ball(x*.7*X+(i-1.5)*.79*Y,.121,'jade')
        for i in range(4):
            bar(-2.1*X+(i-1.5)*.79*Y,2.1*X+(i-1.5)*.79*Y,.03,'silver')
        tube(np.array([X*(t*4.2-2.1)+Y*sin(t*TAU*2)+(.23+.95*t)*Z for t in time]),.128,'brass',16,Z)

    elif index == 440:  # identifier profiles
        box(.2*Y,(4.57,.52,.58),'cream')
        for i in range(6):
            p=(i-2.5)*.74*X
            bar(p-1.24*Y,p+1.25*Y,.093,'brass')
            disc(p-1.23*Y,.34,.27,'lapis' if i%2 else 'jade',Y,segments=i+3)
            disc(p+1.26*Y,.21,.18,'gold',Y)

    elif index == 441:  # radio parallax
        for s in symmetric:
            p=1.21*s*X
            disc(p,.67,.23,'ink')
            bar(p,p+.85*Z,.18,'gold')
            a,r=np.meshgrid(np.linspace(0,TAU,80),np.linspace(0,1.04,18))
            q=np.stack([r*np.cos(a),r*np.sin(a),r*r*.46],axis=-1)
            scene.surface(p+.75*Z+q,unit(Z-q*[.92,.92,0]),'cream')
            ring(p+1.24*Z,1.04,.05,'brass')
            feed=p+1.77*Z+s*X*.15
            for d in orbit(3,1.04):
                bar(p+1.24*Z+d,feed,.027,'silver')
            ball(feed,.13,'coral')

    elif index == 442:  # cascade switch
        for i in range(3):
            p=(i-1)*X*1.25+(1-i)*Z*.53
            box(p,(1.25,1.82,.2),('bone','jade','brass')[i])
            for s in symmetric:
                bar(p+s*Y*.88-.6*X+.15*Z,p+s*Y*.88+.6*X+.15*Z,.066,'brass')
        chain([-.82*X+Z,O,.7*X+.82*Y],.08,'ink')
        ball(-.82*X+1.08*Z,.34,'ember')

    elif index == 443:  # tension metrics
        for s in symmetric:
            p=.54*s*X
            for r in (.55,.78,1.,1.18):
                a=time*TAU
                v=np.column_stack((1.34*np.cos(a),a*0,.69*np.sin(a)))@rotation(b=28*s).T
                tube(p+r*v,.033,'ice' if s==1 else 'gold',normal=Y)
            ball(p,.24,'star' if s==1 else 'ember')
        bar(-.5*X,.5*X,.045,'silver')

    elif index == 444:  # signature bounds
        disc(O,1.42,.38,'red')
        ring(.19*Z,1.3,.081,'coral')
        tube(spiral(1.6,.28,1.94,X)+.47*Z,.06,'gold',16,X)
        for s in symmetric:
            x=.57*s*X
            chain([x+t*Y*1.43+z*Z for t,z in ((-1,0),(-1,1.05),(1,1.05),(1,0))],.065,'silver')

    elif index == 445:  # calibrated fall
        for i in range(3):
            p=(i-1)*1.45*X-i*.69*Z
            for k in range(5):
                ring(p+k*.115*Z,.2+k*.105,.083,'jade' if i!=1 else 'cream')
            for k in range(i+1):
                ball(p+.82*Z+.18*(k-i/2)*X+.11*k*Z,.11,'ember')

    elif index == 446:  # concordance lens
        for s in symmetric:
            p=s*.68*X+.13*s*Z
            disc(p,1.31,.14,'lapis' if s<0 else 'jade')
            ring(p+.095*Z,1.31,.047,'gold')
            for d in orbit(13,.96,offset=.2):
                if d[0]*s>-.31:
                    ball(d+p+.08*Z,.062,'star')
            ring(s*.68*X+.31*Z,1.31,.07,'brass',Z,(-59,59) if s<0 else (121,239))
        ball(.31*Z,.29,'ember')

    elif index == 447:  # conformal fork
        disc(-1.32*X,.86,.42,'ink',X,hole=.29)
        ring(-1.54*X,.56,.081,'gold',X)
        bar(-2*X,-.85*X,.14,'cream')
        bar(-.85*X,1.85*X-.72*Y,.13,'jade')
        tube(spiral(4,.36,2.61,X)+.51*X+.58*Y,.09,'brass',16,X)
        ball(-.85*X,.28,'star')

    elif index == 448:  # coupled skies
        pts=[(-1.18,-.27),(-.76,.39),(-.19,-.56),(.34,.12),(.64,-.42),(1.21,.51)]
        for s in symmetric:
            p=s*.75*Z
            box(p,(3.21,1.98,.1),'ink' if s<0 else 'lapis')
            nodes=[p+.13*Z+np.array([x,y,0])*(1+s*.08) for x,y in pts]
            for v in nodes:
                ball(v,.098,'star')
                if s>0:
                    bar(v,v-1.49*Z,.041,'silver')
            chain(nodes,.035,'gold')

    elif index == 449:  # stratified samples
        for i,n in enumerate((3,7,5)):
            p=(i-1)*.84*Y+.24*i*Z
            box(p,(4.1,.76,.28),('olive','jade','ink')[i])
            for j in range(n):
                ball(p+(j-(n-1)/2)*.46*X+.33*Z,.18,'cream')
            for s in symmetric:
                box(p+s*n*.238*X+.27*Z,(.075,.7,.53),'gold')

    elif index == 450:  # escalation beacon
        box(O,(4.56,1.11,.28),'carbon')
        for i in range(5):
            p=(i-2)*.86*X
            disc(p+.18*Z,.36,.19,'silver')
            for j in range(i+1):
                disc(p+(.38+.32*j)*Z,.29,.29,'ember' if i==4 and j>2 else 'jade' if i<3 else 'rust')

    elif index == 451:  # drift intervals
        for s in symmetric:
            bar(-2*X+s*Z*.48,2*X+s*Z*.48,.072,'gold')
        for i in range(12):
            x=(i-5.5)*.34
            z=.17*sin(i*2)+.093*max(0,x+.61)**3
            ball(x*X+z*Z,.14,'coral' if z>.48 else 'ice')

    elif index == 452:  # decision plinth
        for i in range(6):
            box(-X+.15*(i%2)*Y+.185*i*Z,(1.6,1.91,.16),'cream' if i%2 else 'ink')
        disc(1.18*X+.55*Z,.83,1.24,'jade',segments=8)
        box(1.18*X+1.34*Z,(1.62,1.94,.23),'gold',(0,0,9))
        ball(1.18*X+1.72*Z,.31,'mint')

    elif index == 453:  # kem shells
        for i,m in enumerate(('brass','jade','silver','ink')):
            r=.56+.29*i
            for k in range(7):
                ring((k-3)*.134*Z,r,.084,m,Z,(-29+12*i,220-6*i))
        ball(O,.46,'ember')

    elif index == 454:  # tool seeker
        disc(O,1.55,.34,'ink')
        for i,p in enumerate(orbit(8,1.08)):
            disc(p+.4*Z,.32,.42,'jade' if i else 'ember',hole=.13,segments=i+3)
        bar(O,Z,.13,'silver')
        bar(Z,X*1.08+Z,.09,'gold')
        ring(X*1.08+Z,.49,.08,'gold')

    elif index == 455:  # local redaction
        for i in range(5):
            z=.51*(i-2)*Z
            bar(-1.91*X+z,1.91*X+z,.047,'silver')
            for x in (-1.48,-.78,.73,1.37):
                if x<0 or i%2==0:
                    ball(x*X+z,.19,'rose' if i%2 else 'cream')
            box(z,(.34,1.32,.49),'ink' if i%2 else 'brass')

    elif index == 456:  # one use leaves
        for level in range(4):
            n=2**level
            for i in range(n):
                p=(i-(n-1)/2)*4.4/n*X+level*.69*Z
                if level:
                    bar(p,p+(-1 if i%2 else 1)*2.2/n*X-.69*Z,.041,'gold')
                ball(p,.19 if level==3 else .23,'carbon' if level==3 and i<5 else 'jade')
        ring(.825*X+2.07*Z,.32,.062,'ember',Y)

    elif index == 457:  # counter blocks
        for j in range(4):
            p=(j-1.5)*.87*X
            disc(p-Y,.56,.8,'ink',X)
            for i,d in enumerate(orbit(10,.56,X,.4*j)):
                ball(p-Y+d,.083,'ember' if i==2 else 'silver')
            for k in range(3):
                box(p+k*.74*Y,(.74,.66,.58),'jade' if (j+k)%3 else 'brass')

    elif index == 458:  # pitfall scanner
        for j in range(3):
            p=(j-1)*Y
            for i in range(4):
                q=p+(i-1.5)*X
                ball(q,.18,'coral' if i in (1,2) and j==1 else 'cream')
                if i and (i,j)!=(2,1):
                    bar(q,q-X,.058,'jade')
                if j:
                    bar(q,q-Y,.058,'jade')
        ring(.47*Z,.87,.104,'gold')
        bar(.47*Z+.58*X-.59*Y,.47*Z+1.65*X-1.66*Y,.15,'ink')

    elif index == 459:  # private device
        box(O,(1.71,3.15,.25),'silver',edge=.14)
        box(.12*Z,(1.58,2.97,.13),'ink')
        for i in range(3):
            box((i-1)*.55*Y+.25*Z,(1.17,.29,.11),'coral' if i==1 else 'bone')
        for p,r in ((Y,.53),(Y+.52*X,.38),(Y-.54*X,.41)):
            ball(p+1.75*Z,r,'ice')
        for h in (.64,1.,1.37):
            ball(h*Z+.36*Y,.102,'star')

    elif index == 460:  # prompt shelf
        box(O,(4.3,1.85,.17),'ink')
        for i in range(8):
            p=(i-3.5)*.49*X
            lifted=i==5
            p=p+.91*Z+(.76*Z-.92*Y if lifted else O)
            box(p,(.39,1.26,1.57),'ember' if lifted else ('jade','cream','rust')[i%3])
            for h in (-.42,.42):
                box(p-.64*Y+h*Z,(.33,.046,.079),'gold')

    elif index == 461:  # reciprocal merge
        for j in range(3):
            for i in range(5):
                p=(i-3)*.77*X+(1-j)*(.41+(4-i)*.29)*Y
                disc(p,.37/(1+i*.33),.36,('jade','cream','rust')[j])
                if i==4:
                    bar(p,1.72*X,.061,'brass')
        disc(1.95*X,.64,.54,'gold')
        ring(1.95*X+.28*Z,.38,.04,'ink')

    elif index == 462:  # tool misfit
        for i,n in enumerate((4,32,6)):
            p=(i-1)*1.38*X
            disc(p,.79,.57,'ink',hole=.51,segments=n)
            disc(p+(.43 if i!=1 else 1.34)*Z,.43,.86,'coral' if i==1 else 'cream',segments=3 if i==1 else n)

    elif index == 463:  # reversed padding
        for i in range(9):
            p=(i-4)*.45*X
            box(p,(.38,1.36,1.28),'brass' if i in (0,8) else 'ink' if i<6 else 'cream')
        ring(.71*Z,.94,.105,'coral',Y,(0,180))
        disc(-.94*X+.71*Z,.19,.35,'coral',segments=3)

    elif index == 464:  # preference balance
        disc(-Z,.72,.31,'jade')
        bar(-Z,O,.12,'silver')
        ball(O,.22,'gold')
        for s in symmetric:
            p=s*(1.42*X+.31*Z)
            bar(O,p,.09,'gold')
            for d in orbit(3,.58):
                bar(p,p+d-.94*Z,.025,'silver')
            disc(p-.94*Z,.62,.12,'brass')
            ball(p-(.47 if s<0 else .66)*Z,.41 if s<0 else .22,'cream')

    elif index == 465:  # routing tracks
        for i in range(4):
            t=TAU*time
            r=.66+.31*i
            tube(np.column_stack((r*1.5*np.cos(t),r*np.sin(t),0*t)),.067,'silver',normal=Z)
            angle=(.43,-1.22,2.78,1.6)[i]
            ball((1.5*r*cos(angle),r*sin(angle),0),.21,('jade','coral','gold','mint')[i])
        bar(.78*X+.09*Z,2.54*X+.09*Z,.08,'cream')

    elif index == 466:  # sync wheel
        for s in symmetric:
            p=s*1.19*X
            disc(p,1.08,.27,'ink',hole=.41)
            for i,d in enumerate(orbit(8,.79)):
                disc(p+d+.18*Z,.22,.31,'gold' if i%2 else 'jade',segments=3+i)
        chain([-1.2*X,O+Z,1.2*X],.07,'silver')
        disc(Z,.28,.46,'mint',segments=4)

    elif index == 467:  # error allowance
        box(O,(3.52,1.91,.28),'ink')
        for i,n in enumerate((3,10)):
            p=(i-.5)*1.66*X
            for j in range(n):
                disc(p+(.24+.19*j)*Z,.69,.16,'coral' if not i else 'cream')
            ring(p+2.17*Z,.68,.06,'gold')
            for d in orbit(3,.73):
                bar(p+d,p+d+2.17*Z,.039,'gold')

    elif index == 468:  # nine spectra
        for i,p in enumerate(orbit(9,1.46)):
            bar(O,p,.037,'silver')
            for j,m in enumerate(('red','brass','jade','ice','violet')):
                disc(p*(1+.05*j),.31,.065,m,p,segments=6)
        ball(O,.61,'star')
        ring(O,.79,.053,'gold')

    elif index == 469:  # galaxy velocities
        for s in symmetric:
            for i in range(34):
                t=i/34
                p=(.36+1.58*t)*s*(cos(5*t)*X+sin(5*t)*Y)+.15*sin(i*2)*Z
                ball(p,.19-.087*t,'star' if t<.15 else 'ice' if p[0]<0 else 'coral')
        ball(O,.37,'cream')

    elif index == 470:  # abstention stop
        for i in range(5):
            h=.34+.31*i
            p=(i-2)*.83*X
            box(p+h/2*Z,(.74,1.12,h),'ink' if i==4 else 'jade')
            if i<4:
                ball(p+(h+.23)*Z,.23,'cream')
        bar(1.18*X+1.96*Z,2.17*X+1.96*Z,.12,'coral')

    elif index == 471:  # cost valve
        disc(-.31*Y,.96,.49,'ink',Y)
        ring(-.56*Y,.92,.056,'silver',Y)
        ticks(-.57*Y,.71,30,Y)
        bar(-.59*Y,-.59*Y-.62*X+.39*Z,.064,'ember')
        ball(-.59*Y,.093,'brass')
        for s in symmetric:
            bar(-2.23*X+s*.46*Z,2.23*X+s*.46*Z,.24+.11*s,'brass')
            disc(s*1.95*X+s*.46*Z,.39+.12*s,.16,'silver',X)

    elif index == 472:  # verified cache
        for i in range(4):
            disc(i*.37*Z,1.26,.31,'jade' if i==3 else 'ink')
            for j in range(3):
                ball(i*.37*Z+Y*-1.23+X*.21*(j-1),.056,'mint')
        chain([-.65*X+1.59*Z,-.14*X+1.35*Z,.71*X+2.11*Z],.108,'gold')

    elif index == 473:  # vault notebook
        box(O,(3.68,2.74,.59),'cream')
        for s in symmetric:
            box(.33*s*Z,(3.79,2.83,.13),'jade')
        bar(-1.78*X-1.34*Y,-1.78*X+1.34*Y,.37,'ink')
        disc(.48*Z,.86,.19,'gold')
        disc(.63*Z,.65,.16,'ink')
        ticks(.73*Z,.46,28)
        disc(.8*Z,.34,.19,'brass')

    elif index == 474:  # intent orbits
        for i,p in enumerate(orbit(3,1.34,offset=.24)):
            for d in orbit(i+3,.44):
                ball(p+d,.18,('violet','ice','jade')[i])
            ball(p,.19,'cream')
            bar(p,O,.062,'gold' if i==2 else 'silver')
        ball(O,.37,'ember')

    elif index == 475:  # class antlers
        ball(O,.32,'brass')
        for s in symmetric:
            path=[O,.76*s*X+.52*Z,1.27*s*X+.71*Z,1.81*s*X+1.16*Z,2.04*s*X+1.85*Z]
            chain(path,.122,'brass')
            for i,p in enumerate(path[1:-1]):
                q=p-.19*s*X+(.74+.22*i)*Z
                bar(p,q,.075,'cream')
                ball(q,.17,'jade')
            ball(path[-1],.16,'mint')

    elif index == 476:  # korean lattice
        for i in range(7):
            p=(i-3)*.48
            bar(p*X-1.47*Y,p*X+1.47*Y,.035,'silver')
            bar(p*Y-1.47*X,p*Y+1.47*X,.04,'brass')
        disc(.23*Z,1.25,.32,'cream')
        for i in range(2):
            ring(.53*Z,.83,.34,'lapis' if i else 'red',arc=(180*i,180*(i+1)))
            ball(.53*Z+(-.44 if i else .44)*X,.41,'lapis' if i else 'red')

    elif index == 477:  # tool library
        for i in range(7):
            a=.26+i*.43
            p=cos(a)*X+sin(a)*Y
            bar(i*.14*Z,i*.14*Z+p*2.56,.091,'silver')
            disc(i*.14*Z+p*2.58,.48,.23,'jade' if i%2 else 'brass',hole=.23,segments=i+3)
        disc(.43*Z,.46,1.14,'ink')
        ball(1.04*Z,.24,'gold')

    elif index == 478:  # learned crossover
        for s in symmetric:
            t=time*2-1
            tube(np.column_stack((2.25*t,s*np.tanh(t*3.7),s*.32*np.cos(t*pi/2))),.139,'gold' if s<0 else 'jade',normal=Z)
            disc(2.24*X+s*Y,.41,.53,'cream',X)
        ring(O,.67,.06,'silver',X)

    elif index == 479:  # graph to table
        for i in range(5):
            for j in range(3):
                box((i-2)*.77*X+(j-1)*.73*Y,(.71,.68,.19),'jade' if j else 'ink')
        for p in (-1.39*X,-.28*X+.62*Y,1.24*X,-.56*Y):
            ball(p+1.34*Z,.22,'cream')
            bar(p,p+1.34*Z,.031,'silver')
            bar(p+1.34*Z,2.01*Z,.064,'gold')
        ball(2.01*Z,.33,'ember')

    elif index == 480:  # shape stencil
        for s in symmetric:
            disc(s*.86*X,1.13,.31,'jade' if s<0 else 'lapis',hole=.67,segments=3)
            disc(s*.86*X+(.71 if s<0 else -.45)*Z,.51,.42,'gold' if s<0 else 'cream',segments=3)
        bar(-1.58*X-.53*Y,1.59*X-.53*Y,.085,'brass')

    elif index == 481:  # validation engine
        for s in symmetric:
            p=.92*s*X
            disc(p,.89,.36,'brass',Y,hole=.53)
            for d in orbit(6,.71,Y):
                bar(p,p+d,.073,'silver')
            disc(p,.24,.68,'ink',Y)
            bar(p-.33*Y,p-.33*Y+.41*Z,.09,'coral')
        bar(-.92*X-.39*Y+.41*Z,.92*X-.39*Y+.41*Z,.09,'jade')

    elif index == 482:  # traversal path
        pts=[-2*X,-1.25*X+Y,-.26*X+.53*Y,.15*X-.58*Y,1.23*X-.85*Y,1.96*X+.29*Y]
        chain(pts,.086,'gold')
        for i,p in enumerate(pts):
            ball(p,.23,'ember' if i==4 else 'cream')
            if i%2:
                for q in (p+Z,p-.88*Y):
                    bar(p,q,.046,'silver')
                    ball(q,.19,'ink')

    elif index == 483:  # router workbench
        box(O,(3.86,2.52,.42),'ink')
        for i in range(4):
            p=(i-1.5)*.88*X+.22*Z
            box(p,(.73,2.15,.19),'lapis' if i%2 else 'jade')
            disc(p-.49*Y+.27*Z,.26,.36,'silver')
            bar(p+.51*Y,p+.51*Y+.81*Z+.24*(-1)**i*X,.062,'brass')
            ball(p+.51*Y+.81*Z+.24*(-1)**i*X,.175,'coral')

    elif index == 484:  # batched routes
        for i in range(5):
            p=(i-2)*.53*Y
            for j in range(3):
                box(p-(1.72-.38*j)*X,(.3,.39,.42),'cream' if (j+i)%3 else 'violet')
            bar(p-.81*X,O,.05,'gold')
        disc(O,.57,.67,'jade',X)
        for i in range(3):
            bar(O,1.84*X+(i-1)*Y,.12,('coral','gold','ice')[i])

    elif index == 485:  # benchmark matrix
        box(O,(4.11,2.72,.21),'ink')
        for i in range(6):
            for j in range(4):
                h=.32+.15*((i*7+j*3)%9)
                disc((i-2.5)*.65*X+(j-1.5)*.65*Y+h*.5*Z,.24,h,'gold' if j==(i//2) else 'jade',segments=6)

    elif index == 486:  # path advisory
        for i in range(4):
            p=(i-1.5)*.94*X
            box(p,(.8,1.53,.72),'coral' if i==1 else 'ink')
            box(p+.34*Z+.46*Y,(.81,.53,.23),'brass')
        disc(-.47*X+1.27*Z,.56,.19,'coral',Y,segments=3)
        ball(-.47*X+1.27*Z-.1*Y,.12,'cream')

    elif index == 487:  # lookup boundary
        ring(O,1.31,.135,'brass',Z,(-48,292))
        for p in (-.66*X,.61*Y,-.65*Y,1.94*X):
            disc(p,.44,.93,'red' if p[0]>1 else 'ink',hole=.23,segments=6)
            ring(p+.48*Z,.28,.04,'ember' if p[0]>1 else 'cream')

    elif index == 488:  # archive rewind
        for s in symmetric:
            p=1.24*s*X
            disc(p,.92,.42,'ink')
            disc(p+.26*Z,.93,.14,'silver',hole=.37)
            for d in orbit(5,.63):
                disc(p+d+.35*Z,.16,.07,'jade')
        bar(-1.25*X-.92*Y,1.25*X-.92*Y,.095,'cream')
        box(-.91*Y,(.37,.37,.84),'gold')

    elif index == 489:  # ike exchange
        for s in symmetric:
            p=1.75*s*X
            ring(p,.54,.164,'gold' if s<0 else 'jade',Y)
            bar(p-.46*s*X,.1*s*X,.124,'silver')
            for x in (.36,.85):
                bar(x*s*X,x*s*X+.39*s*Z,.09,'silver')
        ring(O,.77,.076,'cream',X)

    elif index == 490:  # name tunnel
        for i in range(5):
            p=(.08+i*.35)*X
            disc(p,.81,.31,'lapis' if i%2 else 'ice',X,hole=.57)
        for k in range(3):
            p=-1.81*X+(k-1)*.81*Z
            bar(p,-.78*X,.065,'silver')
            ball(p,.24,'cream')
        bar(-.78*X,1.94*X,.14,'gold')

    elif index == 491:  # web resolver
        box(O,(3.48,2.55,.21),'cream')
        box(1.05*Y+.13*Z,(3.5,.46,.13),'ink')
        for i in range(3):
            ball((i*.29-1.38)*X+1.05*Y+.21*Z,.073,'gold')
            box((i-1)*.87*X-.26*Y+.29*Z,(.68,.97,.24),('jade','brass','lapis')[i])
        bar(-1.14*X-.26*Y+.44*Z,1.14*X-.26*Y+.44*Z,.046,'silver')

    elif index == 492:  # quic streams
        for i,m in enumerate(('jade','ice','coral')):
            p=(i-1)*.67*Z
            bar(-2.19*X+p,2.19*X+p,.073,'silver')
            for j in range(3):
                box((-1.62+j*1.34+i*.32)*X+p,(.74,.39,.45),m)
        ring(O,1.13,.104,'gold',X)

    elif index == 493:  # query multiplex
        for i in range(4):
            a=pi*time
            r=.58+.38*i
            tube(np.column_stack((r*np.cos(a),r*np.sin(a),a*0)),.113,'jade' if i%2 else 'lapis',normal=Z)
            for s in symmetric:
                ball(s*X*r,.18,'gold' if s>0 else 'ice')
        box(1.16*Y,(.46,1.86,.42),'brass')

    elif index == 494:  # release difference
        for s in symmetric:
            p=s*1.04*X
            box(p,(1.93,2.48,.17),'cream')
            for i in range(5):
                changed=(i==1 and s<0) or (i==3 and s>0)
                mat=('coral' if s<0 else 'jade') if changed else 'ink'
                box(p+(i-2)*.41*Y+(.34 if changed else .13)*Z,(1.41,.16,.16),mat)

    elif index == 495:  # context pressure
        for i in range(9):
            box(i*.164*Z,(2.81,1.98,.148),'cream' if i%3 else 'rust',(0,0,4*sin(i)))
        for s in symmetric:
            bar(1.65*s*X-.18*Z,1.65*s*X+1.92*Z,.08,'gold')
        box(1.72*Z,(3.64,2.23,.18),'ink')
        disc(1.92*Z,.48,.26,'coral')

    elif index == 496:  # variance components
        for i in range(3):
            p=(i-1)*1.45*X
            box(p,(1.34,1.18,.27),'ink')
            for j,d in enumerate(orbit(5,.42)):
                q=p+d
                v=q+(.72+i*.51+.26*sin(j*4+i))*Z
                bar(q,v,.04,'silver')
                ball(v,.144,('jade','gold','violet')[i])

    elif index == 497:  # metadata tabs
        for i in range(4):
            p=(i-1.5)*.47*Y
            box(p,(3.29,.28,1.62),'olive' if i%2 else 'cream')
            box(p+(i-1.5)*.75*X+.93*Z,(.68,.27,.42),'coral' if i==2 else 'gold')
        ring(.44*X+.19*Y+1.1*Z,.47,.048,'ink',Y)

    elif index == 498:  # lesson proposals
        for i in range(3):
            box(.18*i*Z,(2.82,1.97,.15),'cream')
        box(1.17*Z,(2.41,1.57,.19),'jade',(0,0,14))
        for s in symmetric:
            ring(1.32*s*X+.82*Z,.81,.07,'brass',Y,(-82,82) if s<0 else (98,262))

    elif index == 499:  # model mixer
        box(O,(3.11,2.64,.44),'ink')
        for i in range(3):
            p=(i-1)*.86*X+.25*Z
            bar(p-Y,p+.47*Y,.047,'silver')
            box(p+(.28,-.71,-.23)[i]*Y+.13*Z,(.65,.29,.29),('jade','ice','gold')[i])
            disc(p+.86*Y,.22,.32,'brass')

    elif index == 500:  # frugal cascade
        for i,n in enumerate((9,6,3,1)):
            p=(i-1.5)*1.07*X
            for j in range(n):
                disc(p+.21*j*Z,.49,.19,'jade' if n==1 else 'gold')
            ring(p+(.21*(n-1)+.1)*Z,.36,.033,'brass')

    elif index == 501:  # harness overhead
        for s in symmetric:
            for i in range(3):
                box(s*(.61+i*.4)*X,(.27,1.62,1.94),'brass' if i==2 else 'ink')
        ball(O,.45,'ember')
        bar(-2*X,2*X,.085,'cream')

    elif index == 502:  # quality dial
        disc(O,1.44,.28,'ink')
        ticks(.16*Z,1.07,42)
        disc(.43*Z,.83,.65,'jade')
        bar(.78*Z,.63*X-.26*Y+.78*Z,.068,'cream')
        for s in symmetric:
            box(1.92*s*X,(.67,1.11+.33*s,.76+.29*s),'gold' if s>0 else 'silver')

    elif index == 503:  # research maturity
        for i in range(5):
            p=(i-2)*.79*X
            h=.4+.31*i
            box(p+h*.5*Z,(.71,1.54,h),'lapis' if i<4 else 'ice')
            bar(p-.66*Y+h*Z,p+.62*Y+h*Z,.048,'cream')
        disc(1.32*X+2.39*Z,.61,.39,'gold',Z,hole=.45)
        disc(1.32*X+2.39*Z,.45,.15,'ice')

    elif index == 504:  # global evidence
        for i in range(6):
            ring(O,1.42,.038,'silver',cos(i*pi/6)*X+sin(i*pi/6)*Y)
        for p in orbit(7,1.42,axis=(.4,.3,1)):
            bar(O,p,.048,'gold')
            ball(p,.19,'jade')
        ball(O,.52,'ember')

    elif index == 505:  # memory timeline
        bar(-2.28*X,2.28*X,.072,'silver')
        for i in range(7):
            p=(i-3)*.68*X
            box(p,(.51,1.36,.39),'gold' if i in (1,5) else 'violet')
        ring(.19*Z,1.36,.074,'brass',Y,(180,360))

    elif index == 506:  # bandit selector
        disc(O,.87,.43,'ink')
        for i in range(5):
            p=1.01*(i-2)*X+(.41+.35*(2-abs(i-2)))*Z
            bar(O,p,.084,'silver')
            ball(p,.31,'gold' if i==3 else 'jade')
        disc(1.01*X+1.55*Z,.37,.14,'ember',Y)

    elif index == 507:  # plausible error
        for s in symmetric:
            p=s*1.11*X
            box(p,(1.86,2.11,.29),'ink')
            for i in range(3):
                q=p+(i-1)*.52*X+.23*Z
                bar(q-.74*Y,q+.74*Y,.094,'silver')
                ball(q+(-.54 if s>0 and i==1 else .54)*Y,.19,'coral' if i==1 else 'cream')

    elif index == 508:  # information loss
        for i in range(7):
            for j in range(5):
                p=(i-3)*.53*X+(j-2)*.53*Y
                if j in (1,2,3) or i<3:
                    box(p,(.47,.47,.35),'ice' if (i*j+i)%3 else 'ink')
                else:
                    ring(p,.19,.037,'gold')

    elif index == 509:  # missing inference
        for i in range(7):
            p=(i-3)*.59*X
            box(p+(.91*Z if i==3 else O),(.54,1.48,.31),'ember' if i==3 else 'cream')
        for s in symmetric:
            disc(1.76*s*X-.63*Z,.54,1.17,'rust',segments=8)
            bar(.33*s*X,.23*s*X+.86*Z,.037,'gold')

    elif index == 510:  # rdf unit tests
        box(O,(3.59,2.82,.21),'ink')
        for i in range(4):
            p=(i-1.5)*.66*Y+.27*Z
            bar(p-1.23*X,p+.24*X,.05,'silver')
            for j in range(3):
                ball(p+(.23-j*.73)*X,.21,'cream' if j!=1 else 'jade')
            disc(p+1.21*X,.23,.24,'coral' if i==2 else 'mint')

    elif index == 511:  # triple store
        for i in range(3):
            disc(i*.34*Z,1.44,.29,'lapis' if i==2 else 'ink')
        pts=[]
        for i,d in enumerate(orbit(3,.82)):
            ring(d+.89*Z,.25,.063,'brass')
            pts.append(d+(1.66+.36*i)*Z)
            bar(d+.89*Z,pts[-1],.058,'silver')
            ball(pts[-1],.26,'ice')
        chain(pts+[pts[0]],.066,'gold')

    elif index == 512:  # fallback circuit
        box(O,(4.14,1.95,.31),'ink')
        for s in symmetric:
            p=s*.99*X+.42*Z
            for t in symmetric:
                disc(p+t*.58*X,.23,.59,'silver')
            bar(p-.58*X+.33*Z,p+.58*X+(.33 if s==1 else 1.24)*Z,.103,'jade' if s==1 else 'coral')
        chain([-1.51*X,.77*Y-1.51*X+.29*Z,.77*Y+1.51*X+.29*Z,1.51*X],.079,'gold')

    elif index == 513:  # evidence workspace
        disc(O,1.14,.27,'brass')
        disc(.51*Z,.35,.78,'ink')
        for i,d in enumerate(orbit(3,1.32)):
            p=d+1.29*Z
            bar(.83*Z,p,.075,'gold')
            box(p,(1.48,.17,1.83),('jade','cream','olive')[i],(0,0,90+120*i))
            ball(p+.93*Z,.14,'silver')

    elif index == 514:  # shape translator
        for i in range(3):
            p=(i-1)*.91*X
            disc(p,.55,.27,'jade',hole=.33,segments=i+3)
            bar(p+.22*Z,1.49*Z,.059,'brass')
            ball(p+2.23*Z,.21,'cream')
            bar(p+2.23*Z,1.49*Z,.052,'silver')
        disc(1.49*Z,1.24,.34,'brass')

    elif index == 515:  # ontology assembly
        disc(-1.49*X,.68,.42,'ink')
        pts=[-1.49*X,-1.25*X+1.36*Z,.52*X+2.19*Z,1.43*X+1.11*Z]
        chain(pts,.21,'cream')
        for p in pts[1:]:
            disc(p,.29,.53,'lapis',Y)
        for s in symmetric:
            bar(pts[-1],pts[-1]+s*.37*X-.56*Z,.074,'brass')
        ball(1.43*X+.48*Z,.29,'ember')

    elif index == 516:  # rule closure
        pts=orbit(7,1.61)
        chain(pts,.101,'silver')
        bar(pts[-1],pts[0],.13,'ember')
        for i,p in enumerate(pts):
            ball(p,.31,'gold' if i in (0,6) else 'violet')
            bar(p,O,.044,'brass')
        disc(O,.49,.94,'ink',segments=7)

    elif index == 517:  # constraint quadrants
        for i in range(4):
            p=(i%2-.5)*1.88*X+(i//2-.5)*1.88*Y
            box(p,(1.79,1.79,.29),'ink')
            disc(p+.22*Z,.77,.16,'gold',hole=.47,segments=i+3)
            disc(p+(.93 if i==2 else .42)*Z,.37,.61,'coral' if i==2 else 'jade',segments=3 if i==2 else i+3)

    elif index == 518:  # paired decisions after a warning
        box(-.42*Z, (3.65, 2.95, .34), 'ink', edge=.18)
        for side in symmetric:
            p = 1.02*side*X
            box(p-.2*Z, (1.35, 2.68, .17), 'carbon', edge=.11)
            for rail in symmetric:
                bar(p+.37*rail*X-1.19*Y, p+.37*rail*X+1.19*Y, .055, 'gold')
            ball(p-.94*side*Y+.23*Z, .32, 'cream')
            bar(p-.66*X, p-.66*X+.55*Z, .09, 'silver')
            pivot = p-.66*X+.49*Z
            tip = pivot+(1.3*X if side < 0 else .42*X+1.23*Z)
            bar(pivot,tip,.115,'coral' if side < 0 else 'jade')
            ball(pivot,.14,'brass')
            ball(tip,.14,'ember' if side < 0 else 'mint')

    elif index == 519:  # symmetry on the Boolean cube
        for i in symmetric:
            for j in symmetric:
                for a,b,c in ((X,Y,Z),(Y,Z,X),(Z,X,Y)):
                    bar(i*a+j*b-c,i*a+j*b+c,.045,'brass')
                for k in symmetric:
                    ball(i*X+j*Y+k*Z,.22,'coral' if i*j*k < 0 else 'ice')
        for a in np.linspace(0, pi, 7, endpoint=False):
            ring(O,.87,.023,'gold',X*cos(a)+Y*sin(a))
        ball(O,.46,'star')

    elif index == 520:  # proof obligations in adjacent intervals
        box(-.78*Z, (4.3, 1.54, .29), 'ink')
        for n in range(7):
            p = (n-3)*.57*X
            box(p-.48*Z, (.51, 1.29, .32), 'brass')
            disc(p-.24*Z,.165,.24,'gold')
            lift = 1.13 if n == 4 else .18
            box(p+lift*Z, (.53, 1.25, .94), 'cream' if n == 4 else 'jade')
            disc(p+(lift+.49)*Z,.14,.06,'ink')
            ball(p+(lift+.55)*Z,.084,'ember' if n == 4 else 'mint')
            if n == 4:
                bar(p-.15*Z,p+.73*Z,.052,'silver')

    elif index == 521:  # equivalent expression branches around a trivalent prism
        box(-.74*Z, (4.0, 2.55, .26), 'ink', edge=.14)
        disc(.05*Z, .66, 1.22, 'jade', segments=3)
        ring(.05*Z, 1.02, .034, 'gold')
        ball(.86*Z, .24, 'star')
        disc(-1.58*X-.43*Z, .36, .34, 'brass')
        ball(-1.58*X+.05*Z, .27, 'cream')
        disc(1.58*X-.43*Z, .42, .34, 'gold')
        ball(1.58*X+.05*Z, .31, 'mint')
        p_in, p_out = -1.58*X+.05*Z, 1.58*X+.05*Z
        top_a, top_b = -.72*X+.92*Y+.34*Z, .72*X+.92*Y+.34*Z
        chain((p_in, top_a, top_b, p_out), .055, 'silver')
        for node in (top_a, top_b):
            ball(node, .17, 'ice')
        bot_a, bot_m, bot_b = -.84*X-.88*Y-.06*Z, -1.06*Y+.44*Z, .84*X-.88*Y-.06*Z
        chain((p_in, bot_a, bot_m, bot_b, p_out), .055, 'gold')
        ball(bot_a, .16, 'coral')
        ball(bot_m, .2, 'cream')
        ball(bot_b, .16, 'coral')

    elif index == 522:  # distinct agent identity badges across a shared handoff deck
        box(-.66*Z, (4.1, 2.35, .28), 'ink', edge=.14)
        for i, mat in enumerate(('jade', 'lapis', 'coral')):
            x = (i - 1) * 1.28
            disc(x*X-.34*Z, .52, .32, 'brass', segments=6)
            bar(x*X-.18*Z, x*X+.74*Z, .068, 'silver')
            ball(x*X+.88*Z, .29, mat)
            ring(x*X+.32*Z, .46, .028, 'gold')
        chain((-1.28*X+.32*Z, .32*Z, 1.28*X+.32*Z), .045, 'gold')

    elif index == 523:  # pre-signing quote prism guarding a wax-sealed requirement bar
        box(-.62*Z, (3.9, 2.2, .26), 'ink', edge=.12)
        box(-1.12*X+.08*Z, (1.18, 1.48, 1.02), 'cream', edge=.08)
        disc(.06*X+.08*Z, .72, .26, 'gold', X, hole=.42)
        box(1.18*X+.08*Z, (1.12, 1.38, .92), 'jade', edge=.08)
        bar(-.52*X+.08*Z, .62*X+.08*Z, .072, 'silver')
        ball(.06*X+.92*Z, .24, 'ember')
        bar(.06*X+.46*Z, .06*X+.74*Z, .048, 'brass')

    elif index == 524:  # delayed drift: repeating dark pearls quarantined from a golden spine
        box(-.72*Z, (4.2, 2.4, .24), 'ink', edge=.12)
        bar(-1.7*X+.48*Z, 1.7*X+.48*Z, .062, 'gold')
        for i in range(4):
            x = (i - 1.5) * .96
            ball(x*X+.48*Z, .21, 'mint')
            disc(x*X-.36*Z, .34, .26, 'carbon')
            ball(x*X-.08*Z, .19, 'coral')
            ring(x*X-.08*Z, .36, .022, 'silver')

    elif index == 525:  # two parallel tracks diverging in height after a shared handoff hub
        box(-.72*Z, (4.25, 2.65, .26), 'ink', edge=.14)
        ball(-1.55*X+.05*Z, .34, 'star')
        upper = (-1.55*X+.05*Z, -.55*X+.72*Y+.45*Z, .55*X+.72*Y+.88*Z, 1.55*X+.72*Y+.96*Z)
        lower = (-1.55*X+.05*Z, -.55*X-.72*Y+.12*Z, .55*X-.72*Y-.18*Z, 1.55*X-.72*Y+.44*Z)
        chain(upper, .058, 'gold')
        chain(lower, .058, 'silver')
        for p in upper[1:]:
            ball(p, .18, 'jade')
        for p in lower[1:]:
            ball(p, .18, 'coral')

    elif index == 526:  # bounded novelty slice lifted above a dense regular stream
        box(-.78*Z, (4.1, 2.5, .24), 'ink', edge=.12)
        for ix in range(-2, 3):
            for iy in (-1, 1):
                p = ix*.72*X + iy*.58*Y - .38*Z
                disc(p, .22, .34, 'carbon')
        for j, x in enumerate((-.72, 0.0, .72)):
            p = x*X + .74*Z
            ring(p, .34, .03, 'gold')
            ball(p, .22, 'ember' if j == 1 else 'ice')
            bar(x*X-.2*Z, p-.22*Z, .042, 'silver')

    elif index == 527:  # multi-catalog value bands stacked without collapsing conflict
        box(-.78*Z, (3.85, 2.45, .26), 'ink', edge=.14)
        for k, (z, mat) in enumerate(((-.32, 'jade'), (.14, 'cream'), (.6, 'coral'), (1.06, 'lapis'))):
            disc(z*Z, 1.18 - k*.14, .22, mat, hole=.54 - k*.06)
            ring(z*Z+.12*Z, 1.18 - k*.14, .022, 'gold')
        bar(-.7*Z, 1.38*Z, .065, 'brass')
        ball(1.48*Z, .19, 'star')

    elif index == 528:  # preregistered nine-stage observatory ring with locked control gate
        box(-.76*Z, (4.1, 3.1, .24), 'ink', edge=.14)
        ring(.08*Z, 1.34, .045, 'brass')
        for i, p in enumerate(orbit(9, 1.34, Z)):
            ball(p+.08*Z, .19 if i % 3 == 0 else .14, 'gold' if i == 0 else ('coral' if i == 4 else 'jade'))
        disc(.08*Z, .56, .64, 'carbon', hole=.28)
        ball(.64*Z, .28, 'star')

    elif index == 529:  # shared crew logbook leaves bound on twin brass spines
        box(-.72*Z, (4.0, 2.5, .26), 'ink', edge=.14)
        for x in (-1.05, 1.05):
            bar(x*X-.45*Z, x*X+.92*Z, .068, 'brass')
        for k in range(5):
            z = -.24 + k * .26
            box(z*Z, (2.68, 1.56 - k*.08, .12), 'cream' if k % 2 == 0 else 'ice', edge=.05)
            ball((k - 2)*.52*X + z*Z + .1*Z, .11, 'gold' if k == 2 else 'jade')
    elif index == 530:  # full skill bodies indexed in a long catalog rack, one lifted whole
        box(-.5*Z, (4.5, 1.5, .22), 'carbon', edge=.1)
        for s in symmetric:
            bar(-2.12*X+s*.6*Y-.33*Z, 2.12*X+s*.6*Y-.33*Z, .045, 'silver')
        for i in range(15):
            if i == 9:
                continue
            box((i-7)*.27*X-.08*Z, (.07, 1.02, .46), 'cream' if i % 3 else 'bone', edge=.03)
        p = 2*.27*X + .78*Z
        box(p, (.09, 1.1, 1.86), 'jade', edge=.04)
        ring(p+.1*Z, .7, .045, 'gold')
        ring(p-.5*Z, .7, .045, 'gold')
        ball(p+1.06*Z, .13, 'star')
    elif index == 531:  # wobbling empirical threshold rings below a compensated gold gate
        disc(-.55*Z, 1.75, .3, 'ink')
        bar(-.4*Z, 1.75*Z, .07, 'silver')
        for k, h in enumerate((.12, .36, .02, .48, .25)):
            tilt = unit(Z + .3*cos(2.1*k)*X + .3*sin(2.1*k)*Y)
            ring((.0+h)*Z, .58+.08*k, .024, 'silver', tilt)
        disc(1.0*Z, 1.05, .11, 'gold', hole=.1)
        for p in orbit(5, .66, offset=.3):
            ball(p+1.21*Z, .15, 'jade')
        for p in orbit(7, 1.4, offset=.2):
            ball(p-.24*Z, .13, 'coral')
        ball(1.86*Z, .16, 'star')
    elif index == 532:  # merging pair above spacetime ripples with a calibrated detector post
        for k in range(6):
            ring(-.6*Z, .55+.3*k, .028+.004*k, 'ice' if k % 2 == 0 else 'lapis')
        swirl = np.array([(1.25-.95*t)*(cos(TAU*2.25*t)*X + sin(TAU*2.25*t)*Y) + .5*Z for t in time])
        tube(swirl, .03, 'mint', normal=Z)
        ball(-.27*X+.5*Z, .22, 'star')
        ball(.27*X+.5*Z, .18, 'gold')
        q = 1.95*X - 1.5*Y
        bar(q-.6*Z, q+1.25*Z, .05, 'silver')
        for k in range(5):
            disc(q+(-.25+.32*k)*Z, .22 if k == 3 else .15, .07, 'gold' if k == 3 else 'carbon')
        ball(q+1.32*Z, .1, 'ember')
    elif index == 533:  # many scattered trials, one tall fluke still under the raised gold hoop
        disc(-.6*Z, 1.95, .26, 'olive', segments=6)
        rng = np.random.default_rng(533)
        for k in range(19):
            r, a = 1.5*np.sqrt((k+.5)/19), k*2.39996
            p = r*(cos(a)*X + sin(a)*Y) - .47*Z
            h = 1.05 if k == 3 else .2 + .45*rng.random()
            bar(p, p+h*Z, .03, 'silver')
            ball(p+h*Z, .17 if k == 3 else .1, 'coral' if k == 3 else 'ice')
        for p in orbit(3, 1.72, offset=.5):
            bar(p-.47*Z, p+2.05*Z, .05, 'brass')
        ring(2.05*Z, 1.72, .055, 'gold')
    elif index == 534:  # timed cheap attempt on a ticked dial handing off to a heavy hexagonal fallback
        a = -1.3*X - .5*Y
        disc(a-.55*Z, .95, .14, 'ink')
        ticks(a-.48*Z, .74, 30, Z, .09, 'cream')
        ring(a-.42*Z, .62, .06, 'coral', Z, (215, 290))
        bar(a-.4*Z, a-.4*Z+.6*(cos(TAU*290/360)*X+sin(TAU*290/360)*Y), .03, 'coral')
        disc(a-.2*Z, .3, .36, 'ice')
        ball(a+.14*Z, .19, 'mint')
        b = 1.2*X + .45*Y
        disc(b-.1*Z, .82, 1.0, 'bronze', segments=6)
        ring(b+.42*Z, .36, .05, 'gold')
        ball(b+.8*Z, .5, 'gold')
        end = b + .8*Z + .48*unit(a-b)
        tube(np.array([a+.33*Z + (end-a-.33*Z)*t + Z*sin(pi*t)*.85 for t in time]), .045, 'silver')
    elif index == 535:  # fixed bead budget in a hopper, jade prior sleeve steering spend among three cups
        disc(-.86*Z, 2.05, .2, 'carbon', segments=7)
        hub = -1.25*X+.35*Y
        bar(hub-.76*Z, hub+.62*Z, .085, 'silver')
        for k in range(9):
            r = .24 + k*.07
            disc(hub+(.9+k*.075)*Z, r, .09, 'gold' if k == 8 else 'lapis', hole=r-.05)
        for k, d in enumerate(orbit(7, .3)):
            ball(hub+1.24*Z+d, .13, 'gold')
        ball(hub+1.44*Z, .13, 'gold')
        disc(hub+.74*Z, .26, .16, 'coral')
        cups = ((.55*X-1.35*Y, .3), (1.5*X-.25*Y, .44), (.95*X+1.25*Y, .6))
        neck = hub+.62*Z
        for i, (c, r) in enumerate(cups):
            base = c-.6*Z
            disc(base+.02*Z, r, .1, 'ink')
            disc(base+.2*Z, r, .4, 'cream', hole=r-.06)
            top = base+.48*Z
            mid = (neck+top)*.5+.3*Z
            pts = [(1-t)**2*neck+2*t*(1-t)*mid+t*t*top for t in time]
            tube(pts, .055, 'silver')
        top = cups[1][0]-.12*Z
        mid = (neck+top)*.5+.3*Z
        guide = [(1-t)**2*neck+2*t*(1-t)*mid+t*t*top for t in time[:52]]
        tube(guide, .1, 'jade')
        ring(neck+.04*Z, .3, .045, 'jade')
        c, r = cups[1]
        for j, d in enumerate(orbit(3, .16)):
            ball(c-.26*Z+d, .11, 'gold')
        ball(c-.1*Z, .11, 'gold')
        ball(cups[0][0]-.26*Z, .11, 'gold')
    elif index == 536:  # one global threshold gate, uneven escalation tubes per language lane
        disc(-.74*Z, 2.05, .24, 'carbon')
        for k, (y, mat, r) in enumerate(((-.82, 'jade', .028), (0., 'coral', .062), (.82, 'lapis', .11))):
            bar(-1.72*X+y*Y-.42*Z, .2*X+y*Y-.42*Z, .055, 'silver')
            ball(-1.72*X+y*Y-.3*Z, .21, mat)
            start = .2*X+y*Y-.42*Z
            end = 1.32*X+y*.18*Y+.52*Z
            tube(np.array([start*(1-t)+end*t+Z*.55*sin(pi*t) for t in time]), r, mat)
        for y in symmetric:
            bar(-.62*X+1.18*y*Y-.62*Z, -.62*X+1.18*y*Y+.08*Z, .05, 'brass')
        bar(-.62*X-1.18*Y+.08*Z, -.62*X+1.18*Y+.08*Z, .07, 'gold')
        ball(1.38*X+.62*Z, .58, 'ice')
        ring(1.38*X+.62*Z, .7, .03, 'gold')
    elif index == 537:  # gilded lure plaque pulling a selector arm along a tool rack
        for x in (-1.9, 1.9):
            disc(x*X-.78*Z, .26, .12, 'carbon')
            bar(x*X-.72*Z, x*X-.18*Z, .05, 'silver')
        bar(-1.98*X-.18*Z, 1.98*X-.18*Z, .06, 'silver')
        for i in range(5):
            p = (i-2)*.78*X
            if i == 3:
                box(p+.42*Z, (.5, .14, 1.16), 'gold', edge=.05)
                ring(p+1.08*Z, .3, .03, 'ember', Y)
                ball(p+1.08*Z, .12, 'ember')
            else:
                box(p+.18*Z, (.46, .12, .7), 'cream', edge=.05)
                disc(p+.38*Z-.07*Y, .07, .02, 'jade', Y)
        disc(-2.05*X+.7*Y-.78*Z, .3, .1, 'carbon')
        bar(-2.05*X+.7*Y-.74*Z, -2.05*X+.7*Y+2.0*Z, .07, 'brass')
        bar(-2.05*X+.7*Y+2.0*Z, .2*X+.7*Y+2.0*Z, .06, 'brass')
        ball(.2*X+.7*Y+2.0*Z, .1, 'brass')
        bar(.2*X+.7*Y+2.0*Z, .74*X+.05*Y+1.42*Z, .05, 'lapis')
        ring(.78*X+1.4*Z, .14, .028, 'lapis', X)
    elif index == 538:  # same four beads threaded in two orders under one shared verdict arch
        orders = (('violet', 'olive', 'rose', 'ember'), ('rose', 'ember', 'olive', 'violet'))
        feet = []
        for s, order in zip(symmetric, orders):
            c = 1.12*s*X
            ring(c, .82, .055, 'silver')
            disc(c-.08*Z, .3, .16, 'carbon', segments=8)
            for i, mat in enumerate(order):
                ball(c+.82*(cos(pi/4+i*pi/2)*X+sin(pi/4+i*pi/2)*Y), .23, mat)
            feet.append(c)
        apex = 1.95*Z
        for c in feet:
            ctrl = c*.55+2.1*Z
            tube([(1-t)**2*c+2*t*(1-t)*ctrl+t*t*apex for t in time], .06, 'gold')
        disc(apex-.2*Z, .2, .08, 'gold')
        ball(apex, .3, 'mint')
    elif index == 539:  # conical helix of repetition beads tightening toward a narrow gold band
        disc(-.74*Z, 1.95, .24, 'ink', segments=10)
        bar(-.62*Z, 2.08*Z, .045, 'brass')
        helix = np.array([(1.62*(1-t)+.3*t)*(cos(TAU*2.4*t)*X+sin(TAU*2.4*t)*Y)+(-.42+2.1*t)*Z for t in time])
        tube(helix, .022, 'silver')
        for i in range(0, 100, 3):
            ball(helix[i], .13-.05*i/99, 'violet' if (i//3) % 4 else 'ice')
        ring(1.82*Z, .4, .035, 'gold')
        ring(-.55*Z, 1.72, .03, 'silver')
    elif index == 540:  # paired fusion units with alternating sign-flip coins and an empty winner plinth
        box(-.72*Z, (4.3, 1.7, .22), 'ink', edge=.1)
        for i in range(5):
            x = -1.72 + .7*i
            box(x*X-.58*Z, (.42, 1.22, .06), 'brass', edge=.03)
            box(x*X+.42*Y-.36*Z, (.38, .38, .38), 'cream', edge=.05)
            ball(x*X-.42*Y-.36*Z, .19, 'jade')
            bar(x*X-.23*Y-.36*Z, x*X+.23*Y-.36*Z, .036, 'gold')
            if i < 4:
                s = 1 if i % 2 == 0 else -1
                bar((x+.35)*X-.61*Z, (x+.35)*X-.3*Z, .024, 'silver')
                disc((x+.35)*X-.26*Z, .16, .035, 'gold', unit(.5*Z+s*.94*X+s*.34*Y))
        disc(1.82*X-.41*Z, .27, .4, 'carbon')
        ring(1.82*X-.2*Z, .22, .03, 'gold')
    elif index == 541:  # stepped arena where perturbed copies keep the route except one flipped pointer
        for k in range(3):
            disc((-.72+k*.16)*Z, 2.0-k*.5, .2+k*.16, ('ink', 'lapis', 'ice')[k])
        disc(-.04*Z, .34, .3, 'carbon')
        bar(.12*Z, .12*Z+1.1*X+.3*Z, .07, 'gold')
        ball(.12*Z+1.1*X+.3*Z, .12, 'gold')
        for i, q in enumerate(orbit(8, 1.62, Z, pi/8)):
            p = q-.62*Z
            bar(p, p+.32*Z, .035, 'silver')
            flipped = i == 5
            ball(p+.38*Z, .13, 'coral' if flipped else 'cream')
            d = -X if flipped else X
            bar(p+.38*Z, p+.38*Z+.46*d, .034, 'coral' if flipped else 'gold')
    elif index == 542:  # perturbed prompt beads converge on one fork; a single variant flips route
        disc(-.62*Z, 2.05, .2, 'carbon', segments=72)
        ticks(-.5*Z, 1.86, 40, Z, .1, 'silver')
        hub = .1*X+.3*Z
        disc(hub-.24*Z, .34, .4, 'brass', segments=8)
        ball(hub+.12*Z, .22, 'gold')
        for k, (dy, dz) in enumerate(((-.36, .02), (-.17, .21), (.03, -.04), (.21, .17), (.4, .0))):
            p = -1.35*X+dy*Y+(.42+dz)*Z+(.06*(k % 2))*X
            ball(p, .15, 'coral' if k == 3 else 'ice')
            bar(p, hub, .03, 'silver')
        keep, flip = 1.38*X+.78*Y+.62*Z, 1.38*X-.86*Y+.62*Z
        disc(keep-.86*Z, .3, .5, 'ink')
        disc(flip-.86*Z, .3, .5, 'ink')
        bar(keep-.6*Z, keep-.2*Z, .07, 'silver')
        bar(flip-.6*Z, flip-.2*Z, .07, 'silver')
        bar(hub, keep, .09, 'jade')
        bar(hub, flip, .04, 'coral')
        ball(keep, .27, 'jade')
        ball(flip, .2, 'coral')
        ring(keep, .38, .03, 'gold')
    elif index == 543:  # one seed block feeds two stacked identical jittered strands, rung-joined bead for bead
        rng = np.random.default_rng(543)
        amp, freq, phase = rng.uniform(.06, .17, 4), rng.uniform(1.2, 4.6, 4), rng.uniform(0, TAU, 4)
        xs = np.linspace(-1.0, 2.0, 120)
        wave = sum(a*np.sin(f*xs+p) for a, f, p in zip(amp, freq, phase))
        lift = .06*np.sin(2.3*xs+phase[0])
        path = np.stack((xs, wave-wave[0], lift-lift[0]), axis=1)
        picks = (8, 19, 27, 49, 57, 78, 96, 104)
        mats = ('cream', 'gold', 'cream', 'ice', 'gold', 'ice', 'cream', 'gold')
        box(.12*X-.5*Z, (4.25, 1.5, .14), 'ink')
        box(-1.7*X-.1*Z, (.5, .5, .6), 'carbon')
        ball(-1.7*X+.35*Z, .15, 'ember')
        low = path - path[0] + xs[0]*X - .02*Z
        high = low + .6*Z
        fork = -1.3*X+.2*Z  # one feed from the seed splits into both strands
        bar(-1.7*X+.35*Z, fork, .05, 'silver')
        bar(fork, low[0], .05, 'silver')
        bar(fork, high[0], .05, 'silver')
        ball(fork, .06, 'silver')
        for strand in (low, high):
            tube(strand, .045, 'silver')
            for k, m in zip(picks, mats):
                ball(strand[k], .14 if m != 'gold' else .17, m)
            disc(strand[-1]+.05*X, .12, .1, 'brass', X)
        for k in picks:
            bar(low[k], high[k], .02, 'silver')
        bar(low[-1]+.12*X-.43*Z, high[-1]+.12*X, .035, 'silver')
    elif index == 544:  # twin spirals of counts whose beads shrink geometrically into the past
        disc(-.66*Z, .5, .3, 'ink', segments=10)
        bar(-.5*Z, .72*Z, .07, 'silver')
        ball(.8*Z, .17, 'star')
        for mat, phase in (('jade', 0.), ('coral', pi)):
            pts = [.8*Z]
            for k in range(10):
                a = phase+.78*k
                r = .48+.165*k
                p = r*(cos(a)*X+sin(a)*Y)+(.8-.05*k)*Z
                pts.append(p)
                ball(p, .23*.82**k, mat)
            chain(pts, .02, 'gold')
    elif index == 545:  # two normalised score ladders balanced at the midpoint of a blending beam
        box(-.78*Z, (4.4, 1.7, .26), 'ink', edge=.13)
        for side, mat in ((-1, 'ice'), (1, 'gold')):
            c = 1.5*side*X
            for z in (-.48, 1.3):
                bar(c-.42*X+z*Z, c+.42*X+z*Z, .04, 'silver')
            for s in symmetric:
                bar(c+.42*s*X-.62*Z, c+.42*s*X+1.3*Z, .035, 'silver')
            bar(c-.62*Z, c+1.3*Z, .025, 'silver')
            for h in (-.3, .22, .71, 1.12):
                ball(c+h*Z, .12, mat)
        disc(-.32*Z, .52, .5, 'brass', Y, segments=3)
        beam = .38*Z
        bar(beam-1.0*X, beam+1.0*X, .07, 'cream')
        ball(beam-1.0*X, .15, 'ice')
        ball(beam+1.0*X, .15, 'gold')
        ball(beam+.08*Z, .28, 'jade')
    elif index == 546:  # arched prefix comb nests one prong into the raised token's hex head
        box(.2*Y-.72*Z, (4.1, 2.55, .2), 'carbon', edge=.1)
        hub, reach, top = .9*Y, 1.75, 1.0
        for i, a in enumerate(np.radians((-60, -30, 0, 30, 60))):
            d = sin(a)*X - cos(a)*Y
            z = .43 if i == 2 else -.52
            bar(hub+.55*d+z*Z, hub+1.55*d+z*Z, .1, 'ice' if i == 2 else 'cream')
            if i == 2:
                disc(hub+reach*d+z*Z, .21, .24, 'coral', Z, hole=.085, segments=6)
                for t in (.75, 1.45):
                    bar(hub+t*d-.62*Z, hub+t*d+(z-.1)*Z, .045, 'silver')
            else:
                box(hub+reach*d-.49*Z, (.26, .26, .26), 'silver', (0, 0, np.degrees(a)), edge=.03)
        arc = np.array([hub+reach*(sin(a)*X-cos(a)*Y)+top*Z for a in np.radians(np.linspace(-68, 68, 100))])
        tube(arc, .055, 'silver')
        for p in (arc[0], arc[-1]):
            bar(p-1.62*Z, p, .06, 'silver')
        for k in range(9):
            a = np.radians(-60 + 15*k)
            p = hub+reach*(sin(a)*X-cos(a)*Y)
            bar(p+top*Z, p+.46*Z, .028, 'gold')
            ball(p+.46*Z, .045, 'gold')
    elif index == 547:  # an arched address tube hides a red credential bead between two bounding collars
        for s in symmetric:
            disc(s*1.82*X-.78*Z, .34, .22, 'ink', segments=8)
        arc = np.array([X*(3.64*t-1.82)+Z*(-.6+2.0*sin(pi*t)) for t in time])
        tube(arc[:36], .1, 'lapis')
        tube(arc[64:], .1, 'lapis')
        tube(arc[35:65], .1, 'ice')
        for k, mat in ((34, 'gold'), (65, 'silver')):
            d = unit(arc[k+1]-arc[k-1])
            disc(arc[k], .19, .1, mat, d, hole=.09)
        for k in (31, 37):
            ring(arc[k], .17, .025, 'gold', unit(arc[k+1]-arc[k-1]))
        ball(arc[50], .19, 'coral')
        ring(arc[50], .32, .035, 'coral', X)
        ring(arc[50], .32, .035, 'coral', Z)
    elif index == 548:  # confidence-target high jump: jade cleared into a cup, wide coral tub, empty abstain dish
        disc(-.72*Z, 2.05, .22, 'ink', segments=64)
        for s in symmetric:
            post = s*.72*X
            disc(post-.56*Z, .17, .1, 'brass')
            bar(post-.6*Z, post+1.12*Z, .045, 'silver')
            for k in range(5):
                ring(post+(-.24+.28*k)*Z, .07, .018, 'gold' if k == 4 else 'brass')
        bar(-.78*X+.88*Z, .78*X+.88*Z, .052, 'gold')
        disc(1.6*Y-.57*Z, .22, .08, 'brass')
        for t in np.arange(.04, .9, .055):
            ball((1.6-3.2*t)*Y+(-.42+7.6*t*(1-t))*Z, .04, 'silver')
        ball((1.6-3.2*.91)*Y+(-.42+7.6*.91*.09)*Z, .14, 'jade')
        disc(-1.55*Y-.51*Z, .27, .2, 'jade', hole=.19)
        disc(1.05*X-1.05*Y-.31*Z, .5, .6, 'coral', hole=.4)
        disc(-1.15*X+1.05*Y-.57*Z, .36, .08, 'carbon')
        ring(-1.15*X+1.05*Y-.53*Z, .36, .025, 'silver')
    elif index == 549:  # fixed-sequence walk down pre-set hoops on a sloping rail, stop and escalate
        top, low = -1.95*X+.55*Y+2.05*Z, 1.95*X-.55*Y-.42*Z
        d = unit(low - top)
        disc(-1.95*X+.55*Y-.62*Z, .46, .16, 'carbon')
        bar(-1.95*X+.55*Y-.56*Z, top+.12*Z, .075, 'brass')
        ball(top+.14*Z, .13, 'brass')
        box(low-.12*Z, (.5, .5, .24), 'carbon', edge=.06)
        bar(top, low, .045, 'silver')
        for k in range(7):
            p = top + (low - top)*(.16 + k*.12)
            if k == 3:
                ring(p, .27, .055, 'coral', d)
                side = unit(np.cross(d, Z))
                bar(p + side*.27, p + side*.92, .045, 'silver')
                ball(p + side*1.06, .17, 'star')
                ball(p - d*.21, .19, 'gold')
            else:
                ring(p, .22, .032, 'silver', d)
                if k < 3:
                    disc(p, .15, .13, 'jade', d, hole=.05)
    elif index == 550:  # one answer at the centre, three protocol channels hold the confidence at different reaches
        disc(-.13*Z, 2.15, .26, 'ink', segments=3)
        disc(.06*Z, .34, .14, 'silver')
        ball(.46*Z, .34, 'ice')
        corners = [2.15*.8*(cos(a)*X + sin(a)*Y) + .14*Z for a in (0, TAU/3, 2*TAU/3)]
        reach = (.22, .52, .84)
        for k, (c, f) in enumerate(zip(corners, reach)):
            d = unit(c - .14*Z)
            start = .34*d + .14*Z
            s = start + (c - start)*f
            if k == 0:
                tube([start + (c - start)*t for t in time], .075, 'jade', 6)
                disc(s, .17, .13, 'gold', d, hole=.085, segments=6)
            elif k == 1:
                deg = np.degrees(np.arctan2(d[1], d[0]))
                box((start + c)/2, (np.linalg.norm(c - start), .15, .15), 'coral', (0, 0, deg), edge=.02)
                box(s, (.13, .3, .3), 'gold', (0, 0, deg), edge=.03)
            else:
                bar(start, c, .07, 'lapis')
                disc(s, .16, .13, 'gold', d, hole=.08)
            disc(c, .14, .08, 'brass', d)
    elif index == 551:  # events flowing freely through an open listening ring that records but never blocks
        bar(-2.1*X + .34*Z, 2.1*X + .34*Z, .05, 'silver')
        for x in (-1.9, 1.9):
            bar(x*X - .5*Z, x*X + .34*Z, .05, 'brass')
            disc(x*X - .55*Z, .3, .1, 'carbon')
        for x, mat in zip((-1.55, -1.05, -.55, .62, 1.12, 1.6), ('ice', 'cream', 'lapis', 'ice', 'lapis', 'cream')):
            ball(x*X + .34*Z, .17, mat)
        ring(.34*Z, .44, .05, 'gold', X)
        ball(.34*Z, .12, 'mint')
        ball(-.1*Z, .09, 'ember')
        chain((-.1*Z, -.55*Y - .14*Z, -1.0*Y - .1*Z), .028, 'gold')
        for k in range(4):
            disc(-1.0*Y + (-.62 + .14*k)*Z, .3, .1, 'cream' if k % 2 == 0 else 'bone')
    elif index == 552:  # algorithm emits output and witness; a separate checker confirms the pair
        box(-1.25*X - .2*Z, (1.3, 1.3, 1.2), 'violet', edge=.12)
        disc(-1.25*X + .45*Z, .3, .12, 'brass')
        out, wit = .05*X + .55*Y + .82*Z, .05*X - .55*Y + .34*Z
        ball(out, .26, 'gold')
        disc(wit, .24, .26, 'bronze', segments=6)
        bar(-.6*X + .4*Y + .3*Z, out, .035, 'brass')
        bar(-.6*X - .4*Y - .05*Z, wit, .035, 'brass')
        disc(1.45*X - .66*Z, .62, .16, 'carbon')
        bar(1.45*X - .58*Z, 1.45*X + .05*Z, .05, 'silver')
        ring(1.45*X + .62*Z, .54, .05, 'silver', X)
        ticks(1.45*X + .62*Z, .54, 20, X, .09, 'gold')
        ball(1.45*X + .62*Z, .16, 'mint')
        bar(out, 1.45*X + .2*Y + .82*Z, .022, 'gold')
        bar(wit, 1.45*X - .2*Y + .42*Z, .022, 'gold')
    elif index == 553:  # generated cases shrunk by chunk deletion down to one failing case
        box(-.74*Z, (4.2, 1.5, .2), 'lapis', edge=.08)
        prev = None
        for k, n in enumerate((12, 6, 3, 1)):
            z = -.47 + .52*k
            xs = [(j - n//2)*.32 for j in range(n)]
            for j, x in enumerate(xs):
                box(x*X + z*Z, (.28, .28, .28), 'coral' if j == n//2 else 'cream', edge=.05)
            if prev:
                for lo, hi in ((prev[0], xs[0] - .32), (xs[-1] + .32, prev[-1])):
                    if hi >= lo - 1e-6:
                        box((lo + hi)/2*X + .18*Y + (z - .05)*Z, (hi - lo + .22, .16, .16), 'carbon', edge=.04)
            prev = xs
        ball(1.33*Z, .13, 'ember')
    elif index == 554:  # crafted tool document planted among honest ones and plucked by the selector
        def egg(p, r, mat):
            ball(p, r, mat)
            ball(p + .3*r*Z, .86*r, mat)
            ball(p + .58*r*Z, .64*r, mat)
        disc(-.42*Z, 1.05, .16, 'carbon')
        for k in range(6):
            tilt = unit(Z + .14*(cos(k*1.9)*X + sin(k*1.9)*Y))
            ring((-.26 + k*.11)*Z, 1.02 + k*.075, .07, 'bronze' if k % 2 else 'brass', tilt)
        for a in (.4, 1.45, 2.5, 3.4, 4.35):
            egg(.58*(cos(a)*X + sin(a)*Y) - .1*Z, .25, 'ice')
        planted = .52*(cos(5.4)*X + sin(5.4)*Y) - .05*Z
        egg(planted, .36, 'coral')
        grip = planted + .14*Z
        side = cos(-22*pi/180)*X + sin(-22*pi/180)*Y
        pivot = planted + 1.0*X + .55*Y + 1.5*Z
        for s in symmetric:
            tip = grip + s*.37*side
            knee = pivot + (tip - pivot)*.55 + s*.12*side
            chain((pivot, knee, tip), .045, 'gold')
            ball(tip, .065, 'gold')
        ball(pivot, .1, 'brass')
        bar(pivot, pivot + .45*X + .3*Y + .45*Z, .055, 'gold')
    elif index == 555:  # sealed model housing may only lift one token from a fixed tray of shapes
        box(-1.62*X-.05*Z, (1.0, 1.3, 1.3), 'ink', edge=.1)
        disc(-1.1*X+.12*Z, .2, .08, 'silver', X)
        box(.72*X-.68*Z, (3.1, .95, .2), 'lapis', edge=.08)
        for i, n in enumerate((3, 4, 5, 6, 8)):
            p = (.72+(i-2)*.6)*X-.55*Z
            disc(p, .24, .06, 'silver', hole=.18, segments=n)
            if i == 3:
                bar(p, p+.86*Z, .045, 'silver')
                disc(p+.92*Z, .22, .14, 'gold', segments=n)
                tube(np.array([(-1.1+2.42*t)*X+(.12+.8*sin(pi*t)+.42*t)*Z for t in time]), .04, 'brass')
            else:
                disc(p+.06*Z, .2, .14, 'cream', segments=n)
    elif index == 556:  # three overlapping clue hoops single out one bead from an anonymous field
        disc(-.62*Z, 2.05, .12, 'ink', segments=48)
        rng = np.random.default_rng(556)
        for k in range(160):
            p = rng.uniform(-1.9, 1.9, 2)
            if .3 < np.hypot(*p) < 1.9:
                ball(p[0]*X+p[1]*Y-.47*Z, .085, 'cream', 16)
        for k, (d, m) in enumerate(zip(orbit(3, .62, Z, pi/2), ('gold', 'jade', 'coral'))):
            ring(d+(-.36+.1*k)*Z, .98, .042, m)
        bar(-.56*Z, -.18*Z, .035, 'silver')
        ball(-.08*Z, .17, 'ember')
        box(1.72*X-1.35*Y-.44*Z, (.5, .3, .1), 'silver', (0, 0, 28), .04)
    elif index == 557:  # router and two plain baselines carrying one level frame with a centred bubble vial
        turn = pi*22/180
        d = cos(turn)*X + sin(turn)*Y
        disc(-.72*Z, 2.05, .24, 'ink')
        corners = [p + .35*Z for p in orbit(3, 1.22, Z, turn-pi/2)]
        base = [p - .505*Z for p in corners]
        ball(base[0], .45, 'jade')
        box(base[1], (.88, .88, .9), 'cream', angles=(0, 0, 22), edge=.07)
        disc(base[2], .42, .9, 'silver')
        chain(corners + corners[:1], .055, 'gold')
        for p in corners:
            ball(p, .085, 'gold')
            bar(p, .35*Z, .026, 'gold')
        disc(.43*Z, .1, .66, 'ice', d)
        for s in symmetric:
            ball(s*.33*d + .43*Z, .1, 'ice')
            ring(s*.13*d + .43*Z, .106, .014, 'gold', d)
        ball(.5*Z, .065, 'star')
    elif index == 558:  # inspect-then-allocate manifold: lamp at the inlet, only a few of nine taps open
        box(-.74*Z, (4.4, 1.6, .22), 'ink', edge=.1)
        disc(.12*X + .95*Z, .14, 3.7, 'silver', X)
        disc(1.99*X + .95*Z, .19, .1, 'brass', X)
        disc(-1.75*X + .95*Z, .22, .14, 'brass', X)
        ball(-2.02*X + .95*Z, .2, 'star')
        ring(-2.02*X + .95*Z, .3, .035, 'gold', X)
        for x in (-1.5, 1.9):
            bar(x*X - .63*Z, x*X + .82*Z, .05, 'carbon')
        open_taps = {1, 3, 5, 7}
        for g, cx in enumerate((-.95, .2, 1.35)):
            box(cx*X - .58*Z, (.98, .62, .1), 'carbon', edge=.04)
            for j in range(3):
                k = 3*g + j
                p = (cx + (j-1)*.3)*X
                bar(p + .85*Z, p + .45*Z, .045, 'silver')
                if k in open_taps:
                    ring(p + .45*Z, .065, .025, 'gold')
                    ball(p + .16*Z, .085, 'ember')
                    disc(p - .51*Z, .11, .04, 'gold')
                else:
                    disc(p + .42*Z, .075, .08, 'carbon')
    elif index == 559:  # cut fixed on open calibration beads, carried over a wall to a sealed canister
        box(-.62*Z, (4.4, 1.9, .24), 'ink', edge=.1)
        c, d, cut = -1.2*X, 1.15*X, .12
        disc(c - .47*Z, .72, .05, 'cream')
        disc(c - .42*Z, .8, .14, 'silver', hole=.72)
        rng = np.random.default_rng(559)
        for k in range(13):
            r, a = .58*np.sqrt((k+.5)/13), k*2.39996 + .3
            p = c + r*(cos(a)*X + sin(a)*Y) + .025*rng.standard_normal()*Y - .365*Z
            ball(p, .075, 'mint' if p[0] < c[0] + cut else 'ice')
        bar(c + cut*X - .76*Y - .3*Z, c + cut*X + .76*Y - .3*Z, .035, 'gold')
        box(-.1*X - .2*Z, (.06, 1.5, .6), 'ice', edge=.02)
        disc(d - .1*Z, .62, .8, 'lapis')
        disc(d + .33*Z, .66, .06, 'silver')
        bar(d + cut*X - .64*Y + .37*Z, d + cut*X + .64*Y + .37*Z, .03, 'gold')
        for side in symmetric:
            bar(d + cut*X + side*.615*Y + .36*Z, d + cut*X + side*.615*Y - .45*Z, .03, 'gold')
        p0, p1, p2 = c + cut*X - .3*Z, -.05*X + 1.25*Z, d + cut*X + .42*Z
        tube(np.array([(1-t)**2*p0 + 2*(1-t)*t*p1 + t**2*p2 for t in np.linspace(0, 1, 48)]), .03, 'silver')
        ball(p0, .06, 'gold')
        ball(p2, .08, 'red')
    elif index == 560:  # physical lineage from raw spool to tagged assemblies
        spool = -1.68*X + .1*Z
        disc(spool, .49, 1.25, 'brass')
        for z in symmetric:
            disc(spool + z*.64*Z, .63, .12, 'ink', hole=.14)
        for z in np.linspace(-.47, .47, 9):
            ring(spool + z*Z, .49, .029, 'gold')
        for side, mat, signal in [(-1, 'jade', 'mint'), (1, 'rust', 'ember')]:
            fork = -.23*X + side*.78*Y
            chain([spool, -.82*X, fork], .082, mat)
            disc(fork, .3, .68, mat)
            disc(fork + .36*Z, .26, .05, 'gold', hole=.11)
            ball(fork + .36*Z, .106, signal)
            for y in ([-1.22, 0] if side < 0 else [1.22]):
                end = 1.53*X + y*Y
                chain([fork, fork + .61*X, end], .061, mat)
                box(end, (.92, .85, .72), 'cream', edge=.1)
                box(end, (.23, .89, .76), mat)
                disc(end + .39*Z, .13, .05, 'ink')
                ball(end + .42*Z, .068, signal)
    elif index == 561:  # retry with an atomic completion receipt
        box(-1.16*X - .34*Z, (2.35, .97, .15), 'carbon')
        for x in (-1.91, -1.02):
            disc(x*X, .34, .17, 'cream', X, hole=.115)
            ring((x+.09)*X, .23, .035, 'gold', X)
        for side in symmetric:
            box(-.33*X + side*.46*Y, (.18, .17, 1.6), 'brass')
        box(-.33*X + .81*Z, (.23, 1.12, .16), 'gold')
        p = 1.01*X
        box(p - .31*Z, (1.88, 1.35, .36), 'jade', edge=.15)
        box(p + .12*Z, (1.72, 1.17, .13), 'cream')
        for y in (-.39, -.13, .13, .39):
            box(p + .53*X + y*Y + .19*Z, (.45, .083, .04), 'bronze')
        p -= .32*X
        disc(p, .094, 1.68, 'gold')
        disc(p+.61*Z, .3, .22, 'brass')
        ball(p+.73*Z, .139, 'mint')
        disc(p-.65*Z, .26, .09, 'bronze')
    elif index == 562:  # one as-of timestamp across all three relationships
        for j, split in enumerate([-.8, 1.29, -.54]):
            p = (j - 1)*.83*Y
            box(p - .17*Z, (4.66, .58, .19), 'ink')
            for start, end, mat in [(-2.24, split, 'lapis'), (split, 2.24, 'ice')]:
                box(p + (start+end)*.5*X, (end-start-.05, .45, .14), mat)
            disc(p + .34*X + .1*Z, .155, .11, 'gold')
        for side in symmetric:
            p = .34*X + side*1.39*Y
            disc(p - .2*Z, .2, .27, 'brass')
            bar(p - .1*Z, p + .88*Z, .08, 'silver')
            ball(p + .9*Z, .13, 'gold')
        bar(.34*X - 1.39*Y + .9*Z, .34*X + 1.39*Y + .9*Z, .054, 'star')
        for j in range(3):
            p = .34*X + (j-1)*.83*Y
            bar(p + .18*Z, p + .9*Z, .023, 'mint')
    elif index == 563:  # a correction refers to a specific earlier event
        disc(-.42*Z, .115, 4.18, 'silver', X)
        for j in range(4):
            p = (j-1.5)*1.07*X
            disc(p-.22*Z, .4, .85, 'jade' if j != 1 else 'red')
            disc(p+.23*Z, .4, .08, 'gold' if j == 1 else 'bone')
            disc(p+.29*Z, .14, .07, 'ink')
        ring(-.535*X-.26*Z, .485, .046, 'ember')
        t = time[:, None]
        tube((1.62-2.155*t)*X + (.85*(1-t)+.33+2.58*t*(1-t))*Z, .062, 'coral')
        ball(-.535*X+.34*Z, .119, 'ember')
        disc(1.62*X+.96*Z, .058, .58, 'silver')
        ball(1.62*X+1.28*Z, .245, 'rose')
    elif index == 564:  # distinct destinations reached by a single input batch
        for i, p in enumerate(orbit(6, 1.48, offset=pi/6)):
            disc(p-.43*Z, .51, .47, 'cream', hole=.4)
            disc(p-.63*Z, .42, .09, 'bronze')
            if i in (0, 4, 5):
                bar(-.05*Z, p-.25*Z, .05, 'gold')
                for d in orbit(3, .19):
                    ball(p+d-.3*Z, .16, 'ember')
        disc(-.05*Z, .45, .22, 'brass')
        box(-.42*X+.24*Z, (1.09, .52, .1), 'gold', (0, 36, 0))
        p = -.93*X+.94*Z
        axis = unit(X-.6*Z)
        disc(p, .53, 1.04, 'lapis', axis, hole=.39)
        for side in symmetric:
            ring(p+side*.47*axis, .53, .037, 'silver', axis)
        for i in range(3):
            ball(p+(.55+.22*i)*axis-.16*Z, .12, 'ember')
    elif index == 565:  # stock split preserves parent identification
        for i, p in enumerate([-.78*X-.4*Z, 1.13*X-.66*Y-.18*Z, 1.13*X+.66*Y+.41*Z]):
            w = 1.69 if not i else 1.28
            d = 1 if i else 1.95
            for offset in (-.35, 0, .35):
                box(p+offset*w*X-.09*Z, (.19, d, .2), 'bronze')
            for j in range(4):
                box(p+(j-1.5)*.246*d*Y+.06*Z, (w, .2*d, .12), 'brass')
            for j in range(3 if not i else 2):
                box(p+(.25+.26*j)*Z, (w*.9, d*.88, .234), 'jade' if i else 'lapis')
            box(p-.46*d*Y+.36*Z, (.48, .09, .35), 'coral')
            for dx in (-.12, 0, .1):
                box(p+dx*X-(.46*d+.055)*Y+.36*Z, (.041, .042, .21), 'gold')
    elif index == 566:  # equal keys require a second check on the input
        ring(-1.58*X+.43*Z, .39, .127, 'brass', Y)
        bar(-1.17*X+.43*Z, -.18*X+.43*Z, .117, 'gold')
        for x in (-.55, -.24):
            box(x*X+.27*Z, (.16, .18, .34), 'brass')
        for side, mat in [(-1,'jade'), (1,'red')]:
            p = 1.11*X+side*.82*Y
            disc(p-.14*Z, .72, .36, mat)
            disc(p+.07*Z, .65, .1, 'silver', hole=.51)
            box(p+.056*Z, (.79, .17, .05), 'ink')
            for x in (.05, .28):
                box(p+x*X+(.15 if x<.1 or side<0 else -.15)*Y+.06*Z, (.115, .3, .056), 'ink')
            ball(p-.49*X-.31*Y+.16*Z, .09, 'rose' if side>0 else 'mint')
    elif index == 567:  # one cover versus a union of adjacent intervals
        for y in symmetric:
            p = y*.61*Y
            box(p-.29*Z, (4.28, .86, .26), 'carbon', edge=.11)
            if y < 0:
                for x, mat in [(-1, 'violet'), (1, 'lapis')]:
                    box(p+x*X-.036*Z, (1.95, .73, .24), mat)
                box(p, (.032, .84, .24), 'rose')
            else:
                box(p-.036*Z, (3.95, .73, .24), 'jade')
            for side in symmetric:
                disc(p+side*1.6*X+.17*Z, .127, .16, 'cream')
                bar(p+side*1.6*X+.18*Z, side*1.6*X+.78*Z, .055, 'brass')
        box(.78*Z, (3.56, .31, .16), 'gold')
        for i in range(-8, 9):
            box(.2*i*X-.046*Y+.86*Z, (.027, .128 if i%4 else .22, .012), 'ink')
    elif index == 568:  # field boundaries and length rules
        p = .31*X
        box(p, (3.78, 2, .15), 'cream', edge=.074)
        disc(-1.32*X+.09*Z, .16, .08, 'brass', hole=.08)
        ring(-1.72*X+.16*Z, .42, .051, 'gold', unit(Y+Z))
        for j, mat in enumerate(('lapis', 'jade', 'coral', 'red', 'violet')):
            for i, w in enumerate((.061, .104, .05, .12, .064)):
                x = -.96+.63*j+.112*i
                size = 1.13+.094*((i+3*j)%4)
                box(x*X+.134*Y+.107*Z, (w, size, .066), 'ink', edge=.011)
            box((-.735+.63*j)*X-.76*Y+.105*Z, (.55, .133, .06), mat)
    elif index == 569:  # an array of encodable characters and a rejected glyph
        disc(O, 1.25, .37, 'jade', hole=.28)
        disc(.25*Z, .65, .23, 'gold', hole=.28)
        for i,p in enumerate(orbit(21, 1.24)):
            a = i*360/21
            box(p+.16*Z, (.62, .26, .33), 'cream', (0,0,a))
            box(p*1.08+.37*Z, (.12, .077, .095), 'ink', (0,0,a))
        disc(.67*Z, .195, 1.14, 'silver')
        p = 1.91*X+.64*Z
        chain([1.14*Z, 1.24*X+1.14*Z, p], .089, 'brass')
        box(p-.26*Z, (.52, .45, .53), 'coral', (0, 14, 0))
        ring(p-.26*Z, .44, .046, 'rose', Y)
    elif index == 570:  # a paired library of illustrative event records
        for side in symmetric:
            p = side*1.06*X
            box(p-.2*Z, (2.02, 2.46, .31), 'carbon' if side < 0 else 'jade', edge=.15)
            box(p-.035*Z, (1.73, 2.16, .085), 'bronze')
            if side < 0:
                for k, d in enumerate(orbit(5, .51, offset=pi/2)):
                    ball(p+d+.23*Z, .23, 'bone' if k else 'coral')
            else:
                box(p+.32*Z, (1.02, 1.02, .61), 'cream')
                for j in range(2):
                    ring(p+(j-.5)*.38*X+.66*Z, .16, .049, 'coral' if j else 'gold')
        for y in (-.87, 0, .87):
            disc(y*Y, .101, .58, 'gold', Y)
    elif index == 571:  # common validation precedes a narrower local profile
        for side in symmetric:
            bar(-2.16*X+side*.2*Y-.38*Z, 2.16*X+side*.2*Y-.38*Z, .063, 'silver')
        for x, r, mat in [(-1.14, 1.04, 'lapis'), (.93, .67, 'brass')]:
            p = x*X
            ring(p, r, .155, mat, X, (90, 270))
            for side in symmetric:
                box(p+side*r*Y-.32*Z, (.31, .31, .76), mat)
                box(p+side*r*Y-.7*Z, (.6, .53, .19), 'ink')
            if x>0:
                ball(p+r*Z, .16, 'mint')
                bar(p+r*Z, p+.26*Z, .021, 'star')
        for x in (-1.87, -.28, 1.84):
            disc(x*X-.05*Z, .33, .19, 'gold', X, hole=.116)
            disc(x*X-.05*Z, .093, .24, 'ice', X)
    elif index == 572:  # match each required field to its typed opening
        box(-.42*Z, (4.01, 1.45, .24), 'lapis', edge=.111)
        for side in symmetric:
            box(side*.56*Y+.74*Z, (3.98, .13, .14), 'gold')
        for i in range(4):
            box((i-1.5)*1.28*X+.74*Z, (.117, 1.12, .14), 'brass')
        for i, mat in enumerate(('jade', 'cream', 'violet')):
            p = (i-1)*1.28*X
            if i==1:
                box(p-.07*Z, (.61, .61, .46), mat)
                for s in symmetric:
                    for axis, size in [(X, (.09, .81, .1)), (Y, (.81, .09, .1))]:
                        box(p+.37*s*axis+.74*Z, size, 'silver')
            else:
                n = 64 if not i else 3
                disc(p-.07*Z, .32 if not i else .401, .46, mat, segments=n)
                disc(p+.74*Z, .486 if not i else .573, .129, 'silver', hole=.394 if not i else .465, segments=n)
    elif index == 573:  # input substances and output items keep their lineage
        box(-1.39*X-.35*Y, (1.87, .39, .105), 'coral')
        bar(-2.32*X+.35*Y, O+.35*Y, .11, 'gold')
        box(O, (1.18, 1.49, 1.16), 'jade', edge=.21)
        for z in (-.37, .37):
            box(z*Z, (1.22, 1.53, .059), 'brass')
        ring(.59*Z, .39, .05, 'gold')
        ball(.6*Z, .19, 'mint')
        for i in range(2):
            p = (1.17+.96*i)*X
            disc(p, .28, 1.01, 'brass', hole=.14)
            for z in np.linspace(-.29, .29, 6):
                ring(p+z*Z, .31, .068, 'coral')
            for side in symmetric:
                disc(p+side*.411*Z, .43, .085, 'gold', hole=.14)
    elif index == 574:  # five GS1 application identifiers on one shipment
        box(O, (3.35, 1.84, 1.63), 'cream', edge=.15)
        for x in (-1.31, 1.31):
            box(x*X, (.26, 1.88, 1.672), 'jade')
            box(x*X+.85*Z, (.37, .53, .085), 'brass')
        bar(-1.54*X-Y+.56*Z, 1.54*X-Y+.56*Z, .046, 'bronze')
        for j, mat in enumerate(('lapis', 'jade', 'red', 'violet', 'brass')):
            p = (j-2)*.591*X - 1.03*Y
            ring(p+.48*Z, .17, .041, 'gold', X)
            box(p-.096*Z, (.53, .102, 1), mat)
            for i in range(j+1):
                ball(p-.065*Y+(.234-.165*i)*Z, .044, 'bone')
    elif index == 575:  # time prefix followed by the version field
        p = -1.42*X+.51*Y
        disc(p, .89, .34, 'bronze')
        disc(p+.19*Z, .81, .088, 'cream')
        ticks(p+.248*Z, .55, 12, mat='ink')
        for d in [X*.377+Y*.38, -.36*X+.12*Y]:
            bar(p+.263*Z, p+.263*Z+d, .044, 'carbon')
        ball(p+.29*Z, .085, 'red')
        box(-.71*Y, (4.65, .82, .23), 'ink')
        for i in range(16):
            q = (i-7.5)*.275*X-.71*Y+.22*Z
            box(q, (.234, .618, .24), 'brass' if i<6 else 'lapis')
            if i==6:
                box(q+.155*Y+.134*Z, (.23, .29, .04), 'ember')
        bar(p-.41*Y, -1.42*X-.32*Y, .096, 'brass')
    elif index == 576:  # recursive traversal with a cycle guard
        for side in symmetric:
            prev = -1.73*X-.66*Z
            for i in range(3):
                p = (i-1)*1.26*X+side*.73*Y+(.17+.43*i-.62)*Z
                bar(prev, p, .081, 'silver')
                disc(p, .39, .153, 'jade' if side<0 else 'lapis')
                disc(p+.1*Z, .23, .048, 'gold')
                prev = p
        disc(-1.73*X-.66*Z, .48, .23, 'cream')
        ball(1.26*X-.73*Y+.58*Z, .17, 'mint')
        t = time[:,None]
        tube((1.26-1.26*t)*X + .73*Y + (.48-.49*t+3.76*t*(1-t))*Z, .06, 'coral')
        ball(.73*Y+.172*Z, .182, 'red')
    elif index == 577:  # an overlap in the same equality group
        root = .99*Z+.52*Y
        box(root, (1.12, .62, .3), 'brass')
        for side in symmetric:
            split = 1.13*side*X+.28*Z
            bar(root, split, .072, 'gold')
            box(split, (.86, .41, .22), 'gold')
            for j in symmetric:
                p = split+j*.515*X-.86*Z-.51*Y
                bar(split, p, .05, 'brass')
                box(p, (.99, .96, .25), 'ink')
                for a in symmetric:
                    box(p+.184*Z+a*.17*Y, (.73, .21, .131), 'jade' if a>0 else 'ice')
        box(1.14*X-.94*Y+.02*Z, (1.4, .29, .24), 'coral', (0,-14,10))
    elif index == 578:  # I/O versus checkpointer activity
        for side in symmetric:
            p = side*.91*X
            disc(p, .847, .45, 'brass', Y)
            disc(p-.242*Y, .75, .067, 'ink', Y)
            ticks(p-.29*Y, .52, 20, Y, depth=.07, mat='cream')
            q = .45*side*X+(.38 if side==1 else -.2)*Z
            bar(p-.33*Y, p-.33*Y+q, .043, 'coral' if side>0 else 'mint')
            ball(p-.33*Y, .088, 'silver')
            for i in range(4):
                p2 = 1.94*side*X+(.35*i-.48)*Z
                if side<0:
                    ball(p2-.063*(i%2)*X, .144, 'ice')
                else:
                    box(p2, (.46, .62, .14), 'cream')
    elif index == 579:  # configuration controls introduced with PostgreSQL 17
        disc(-.285*Z, 1.65, .4, 'lapis')
        ring(-.056*Z, 1.51, .069, 'brass', Z, (-20,200))
        for a in np.linspace(-pi/9, pi+pi/9, 17):
            disc(1.5*(cos(a)*X+sin(a)*Y)+.055*Z, .081, .24, 'silver')
        for i, mat in enumerate(('jade','coral','violet','ice')):
            p = (i-1.5)*.59*X-.31*Y
            box(p-.067*Z, (.33, 1.19, .08), 'ink')
            q = p+(.46+.19*i)*Z+.145*(i-1)*Y
            bar(p, q, .068, 'silver')
            disc(q, .173, .37, mat, X)
    elif index == 580:  # only one transaction can claim the resource
        for side in symmetric:
            bar(-2.07*X+side*.38*Y-.07*Z, 2.07*X+side*.38*Y-.07*Z, .091, 'silver')
            p = side*1.99*X
            box(p, (.22, 1.18, .51), 'carbon')
            box(p+.46*Z, (.158, .129, .78), 'silver')
            disc(p+.89*Z, .121, .88, 'brass', Y)
        for x, mat in [(-.26, 'jade'), (1.08, 'coral')]:
            box(x*X, (1, 1.18, .65), mat, edge=.12)
            disc(x*X+.32*Z, .24, .068, 'ink', hole=.125)
        box(-.26*X-.5*Z, (1.21, 1.61, .31), 'bronze')
        chain([-.26*X+.16*Z, -.26*X+.81*Z, .36*X+.81*Z, .36*X-.38*Z], .109, 'gold')
        ball(-.26*X+.806*Z, .139, 'mint')
    elif index == 581:  # trip levers on both sides of the event
        box(-.57*Z, (4.19, 1.24, .19), 'carbon')
        for i in range(-6, 7):
            box(i*.309*X-.382*Z, (.18, 1.01, .15), 'cream')
        disc(.15*Z, .51, .82, 'jade', Y, hole=.17)
        ring(.15*Z-.4*Y, .35, .046, 'gold', Y)
        for side in symmetric:
            p = 1.51*side*X+.345*Z
            box(p+.34*Y-.38*Z, (.19, .22, 1.03), 'lapis')
            disc(p, .165, .92, 'silver', Y)
            d = unit(-side*X+side*.52*Z)
            bar(p-.45*d, p+.81*d, .085, 'brass')
            ball(p+.81*d, .14, 'coral' if side<0 else 'mint')
    elif index == 582:  # adjoining records jointly cover the referenced interval
        for i, mat in enumerate(('bronze','brass','gold')):
            p = (i-1)*1.39*X
            for j in range(4):
                box(p+(j%2)*.22*X+(.31*j-.46)*Y-.18*Z, (1.375, .303, .31), mat)
        for side in symmetric:
            box(side*1.75*X+.28*Z, (.14, .84, .68), 'silver')
            disc(side*1.75*X+.75*Z, .142, .12, 'jade')
        box(.61*Z, (3.91, .8, .19), 'silver')
        box(.71*Z, (3.26, .123, .06), 'mint')
    elif index == 583:  # create the next range without disturbing the earlier ones
        hinge = -.86*X+.01*Y
        disc(hinge, .166, 2.32, 'gold')
        for i, mat in enumerate(('violet', 'lapis', 'jade', 'brass', 'bone')):
            a = -54+i*27
            d = rotation(0,0,a)@X
            p = hinge+(.36*i-.81+(.35 if i==4 else 0))*Z
            box(p+.96*d, (2.57, 1.19, .252), mat, (0,0,a))
            box(p+2.3*d, (.28, .49, .14), 'gold' if i<4 else 'mint', (0,0,a))
            disc(p+.144*Z, .224, .074, 'silver', hole=.175)
    elif index == 584:  # six clients share two database sessions
        box(O, (.46, 2.29, .88), 'brass', edge=.12)
        t = time[:,None]
        for j in range(6):
            y = (j-2.5)*.506
            p = -2.01*X+y*Y+(.34 if j%2 else -.34)*Z
            q = -.21*X+.68*y*Y
            tube((1-t)*p+t*q+.4*np.sin(pi*t)*Z, .068, ('cream','coral','ice')[j%3])
            disc(p, .148, .308, 'silver', X, hole=.052)
        for side in symmetric:
            p = .54*side*Y
            disc(p+.83*X, .207, 1.32, 'lapis', X)
            disc(p+1.54*X, .38, .42, 'silver', X, hole=.192)
            ring(p+1.78*X, .28, .044, 'gold', X)
    elif index == 585:  # one active primary per lease
        ring(-.24*Z, 1.26, .086, 'brass')
        for i,p in enumerate(orbit(3, 1.26, offset=pi/2)):
            for j in range(3):
                box(p+(.31*j-.48)*Z, (1, .925, .277), 'jade' if not i else 'ink')
                ball(p-.47*Y-.32*X+(.31*j-.48)*Z, .049, 'mint' if not i else 'ice')
            if not i:
                disc(p+.57*Z, .51, .25, 'brass', hole=.395)
                for d in orbit(3,.446,offset=pi/2):
                    ball(p+d+.96*Z, .105, 'ember')
                    bar(p+d+.67*Z,p+d+.95*Z, .081, 'gold')
                ring(p+.52*Z, .515, .037, 'gold')
    elif index == 586:  # retention and compression
        box(-.47*X-.62*Z, (3.16, 1.68, .23), 'ink')
        for x in (-1.86, .91):
            box(x*X+.26*Z, (.155, 1.57, 1.76), 'brass')
        bar(-2.05*X+.27*Z, 1.18*X+.27*Z, .119, 'silver')
        tube(spiral(16,.142,3.31,X)-.443*X+.27*Z, .032, 'gold')
        for i in range(4):
            p = (-1.31+i*.821)*X+.27*Z
            if i==3:
                p = 1.83*X+.106*Z
                box(1.83*X-.61*Z, (1.26, 1.57, .19), 'bronze')
            for j in range(-2,3):
                disc(p+j*.121*X, .631, .105, 'cream' if i<3 else 'rust', X, hole=.184)
            ring(p, .624, .053, 'jade' if i<3 else 'coral', X)
    elif index == 587:  # distance from the primary commit position
        for side, n in [(-1, 6), (1, 4)]:
            p = side*1.07*X
            for i in range(n):
                q = p+(.308*i-.84)*Z
                disc(q, .75, .246, 'jade' if side<0 else 'lapis')
                ball(q-.75*Y, .044, 'mint')
            for i in range(n,6):
                ring(p+(.308*i-.84)*Z, .75, .039, 'gold')
        q = .08*Z
        bar(q, q+.62*Z, .043, 'silver')
        for z in (0, .62):
            bar(q+z*Z-.33*X, q+z*Z+.33*X, .038, 'silver')
        ball(q+.31*Z, .143, 'ember')
    elif index == 588:  # rows in a bulk transfer
        for side in symmetric:
            p = side*1.69*X
            disc(p, .727, .48, 'gold', X, hole=.436)
            disc(p+side*.44*X, .57, .49, 'ink', X)
            for d in orbit(6, .578, X):
                disc(p+d-side*.239*X, .06, .06, 'silver', X)
        for d in orbit(3, .42, X, pi/3):
            bar(-1.72*X+d, 1.72*X+d, .041, 'silver')
        for j in range(8):
            box((j-3.5)*.353*X, (.197, .54, .49), 'jade' if j%3 else 'bone')
    elif index == 589:  # checkpoint a side log into the main file
        for i in range(5):
            box(-1.22*X+(.195*i-.42)*Z, (1.76, 1.68, .17), 'ink', edge=.079)
        for j in range(3):
            box(-1.59*X+(.41*j-.41)*Y+.469*Z, (.55, .21, .065), 'cream')
        for i in range(7):
            p = (.012+.331*i)*X-.123*Z
            angle = 41 if i%2 else -41
            box(p, (.44, 1.31, .079), 'coral' if i%2 else 'brass', (0, angle, 0))
        for side in symmetric:
            bar(.694*X+side*.76*Y-.44*Z, .694*X+side*.76*Y+.54*Z, .071, 'silver')
        bar(.694*X-.76*Y+.54*Z, .694*X+.76*Y+.54*Z, .084, 'silver')
        bar(.694*X+.54*Z, -.81*X+.54*Z, .073, 'gold')
        disc(-.81*X+.544*Z, .185, .183, 'jade')
        ball(-.81*X+.687*Z, .1, 'mint')
    elif index == 590:  # always valid funnel narrowing over time
        box(O-.55*Z, (4.0, 1.5, .16), 'ink')
        for s in symmetric:
            pts = np.array([X*(3.6*t-1.8) + Y*(s*(.95-.68*(t**.6))) + Z*(.25+.18*t) for t in time])
            tube(pts, .055, 'gold')
        for i in range(7):
            x = -1.45 + .48*i
            ring(x*X+.32*Z, .76-.085*i, .035, 'jade' if i%2 else 'silver', X)
            ball(x*X+.32*Z, .09, 'mint' if i==6 else 'cream')
    elif index == 591:  # calibration bench comparing four curves
        box(O-.48*Z, (3.8, 2.0, .18), 'ink')
        bar(-1.6*X-.2*Z, 1.6*X+.85*Z, .045, 'silver')
        for j, (mat, bend) in enumerate((('coral', .35), ('gold', .18), ('jade', .06), ('lapis', -.15))):
            y = (j-1.5)*.46
            pts = np.array([X*(3.1*t-1.55) + y*Y + Z*(-.2+1.05*t+bend*sin(pi*t)) for t in time])
            tube(pts, .048, mat)
        disc(1.58*X+.85*Z, .24, .18, 'gold', X)
    elif index == 592:  # beta curve three-parameter S-arch
        disc(-1.5*X-.3*Z, .62, .22, 'ink', X)
        disc(1.5*X+.55*Z, .62, .22, 'ink', X)
        pts = np.array([X*(3.0*t-1.5) + Z*(-.3+.85*(3*t*t-2*t*t*t)) for t in time])
        tube(pts, .095, 'brass')
        for i, m in enumerate(('coral', 'jade', 'gold')):
            t0 = .22 + .28*i
            p = X*(3.0*t0-1.5) + Z*(-.3+.85*(3*t0*t0-2*t0*t0*t0))
            ring(p, .34, .045, m, X)
            ball(p+.42*Y, .13, m)
            bar(p, p+.42*Y, .035, 'silver')
    elif index == 593:  # decision curve net benefit wedge
        box(O-.5*Z, (3.8, 1.8, .15), 'ink')
        bar(-1.6*X-.35*Z, 1.6*X-.35*Z, .05, 'silver')
        bar(-1.6*X+.75*Z, 1.2*X-.35*Z, .055, 'coral')
        pts = np.array([X*(3.0*t-1.5) + Z*(-.32+1.15*(1-t)**1.5+.25*sin(pi*t)) for t in time])
        tube(pts, .08, 'jade')
        for i in range(5):
            t0 = .15 + .17*i
            x = 3.0*t0 - 1.5
            z = -.32 + 1.15*(1-t0)**1.5 + .25*sin(pi*t0)
            bar(x*X-.35*Z, x*X+z*Z, .04, 'gold')
            ball(x*X+z*Z, .09, 'mint' if i==2 else 'cream')
    elif index == 594:  # bandit pipeline logged propensities
        for i, m in enumerate(('lapis', 'brass', 'jade')):
            x = (i-1)*1.35
            disc(x*X, .58, .32, m, X, hole=.32)
            ring(x*X, .74, .045, 'gold', X)
        bar(-2.0*X, 2.0*X, .065, 'silver')
        for j in range(6):
            p = (-1.65+.66*j)*X + (.48 if j%2 else -.48)*Y
            ball(p, .14, 'coral' if j%2 else 'cream')
            bar(p, (-1.65+.66*j)*X, .032, 'bronze')
    elif index == 595:  # confidence sequence twin wealth rails
        for s, m in zip(symmetric, ('jade', 'coral')):
            pts = np.array([X*(3.6*t-1.8) + s*.62*Y + Z*(.45*sin(2*pi*t)*.35 + s*.35*(1-t)) for t in time])
            tube(pts, .068, m)
        for i in range(9):
            x = -1.6 + .4*i
            box(x*X-.45*Z, (.22, 1.5, .12), 'ink')
            ball(x*X+.08*Z, .1, 'gold' if i==4 else 'bone')
    elif index == 596:  # venn abers twin isotonic plates
        for s, m in zip(symmetric, ('lapis', 'jade')):
            for i in range(5):
                box((-1.3+.65*i)*X + s*.55*Y + (-.35+.2*i+s*.1)*Z, (.52, .48, .12), m)
        for i in range(5):
            x = -1.3 + .65*i
            z = -.35 + .2*i
            bar(x*X-.55*Y+(z-.1)*Z, x*X+.55*Y+(z+.1)*Z, .038, 'gold')
            ball(x*X+z*Z, .11, 'ember' if i==3 else 'cream')
    elif index == 597:  # inductive interval split slab and caliper
        box(-1.05*X-.2*Z, (1.6, 1.7, .35), 'ink')
        box(1.15*X-.2*Z, (1.2, 1.7, .35), 'lapis')
        bar(-.12*X-.2*Z, -.12*X+.95*Z, .065, 'gold')
        for i in range(4):
            y = -.6 + .4*i
            bar(.65*X+y*Y+.15*Z, 1.65*X+y*Y+.15*Z, .04, 'silver')
            ball((.95+.15*i)*X+y*Y+.15*Z, .11, 'mint')
            ball((1.35-.08*i)*X+y*Y+.15*Z, .11, 'coral')
    elif index == 598:  # interval wrapper nested rings around bead
        disc(O-.42*Z, 1.45, .2, 'ink')
        for r, m, tilt in ((1.15, 'brass', 18), (.86, 'jade', -24), (.58, 'gold', 32)):
            n = unit(X*sin(tilt*pi/180) + Z*cos(tilt*pi/180))
            ring(.25*Z, r, .058, m, n)
        ball(.25*Z, .32, 'cream')
        for s in symmetric:
            ball(.25*Z+s*.92*X, .13, 'mint' if s>0 else 'coral')
    elif index == 599:  # dual isotonic stepped twin prisms
        for i in range(6):
            x = -1.5 + .6*i
            h0 = .28 + .16*i
            h1 = h0 + .34
            box(x*X-.36*Y+(h0/2-.5)*Z, (.44, .44, h0), 'lapis')
            box(x*X+.36*Y+(h1/2-.5)*Z, (.44, .44, h1), 'jade')
            bar(x*X-.36*Y+(h0-.5)*Z, x*X+.36*Y+(h1-.5)*Z, .034, 'gold')
    elif index == 600:  # dual pacing balance beam with sliding multiplier
        disc(O-.68*Z, .95, .24, 'ink')
        bar(O-.56*Z, O+.48*Z, .11, 'brass')
        bar(-1.85*X+.42*Z, 1.85*X+.68*Z, .085, 'silver')
        disc(-1.7*X+.08*Z, .52, .2, 'coral')
        bar(-1.7*X+.44*Z, -1.7*X+.18*Z, .04, 'gold')
        disc(1.7*X+.32*Z, .52, .2, 'jade')
        bar(1.7*X+.66*Z, 1.7*X+.42*Z, .04, 'gold')
        disc(.55*X+.58*Z, .28, .28, 'gold', X, hole=.12)
    elif index == 601:  # tail budget quantile gate over heavy tail bars
        box(O-.55*Z, (3.9, 1.5, .16), 'ink')
        heights = (.32, .38, .44, .52, .64, .88, 1.48)
        for i, h in enumerate(heights):
            x = -1.5 + .5*i
            box(x*X+(h/2-.47)*Z, (.34, .65, h), 'coral' if i==6 else 'lapis')
        bar(1.22*X-.45*Z, 1.22*X+1.15*Z, .06, 'gold')
        ring(1.22*X+.58*Z, .42, .05, 'ember', Y)
    elif index == 602:  # budget learning hourglass coil
        disc(O-.85*Z, 1.15, .18, 'ink')
        disc(O+.85*Z, 1.15, .18, 'ink')
        pts = spiral(3.5, .72, 1.5, Z)
        tube(pts, .055, 'brass')
        for p in orbit(5, .92):
            bar(p-.8*Z, p+.8*Z, .035, 'silver')
        ball(O, .28, 'jade')
        ring(O, .48, .042, 'gold')
    elif index == 603:  # risk control dual orthogonal gates
        box(O-.5*Z, (3.6, 2.2, .16), 'ink')
        for i in range(5):
            x = -1.2 + .6*i
            bar(x*X-.8*Y-.42*Z, x*X-.8*Y+.85*Z, .045, 'jade' if i<=2 else 'silver')
            bar(x*X+.8*Y-.42*Z, x*X+.8*Y+.85*Z, .045, 'coral' if i>=2 else 'silver')
        box(O+.35*Z, (.42, 1.75, .28), 'gold')
        ball(O+.72*Z, .19, 'mint')
    elif index == 604:  # interval grid calibrated matrix tiles
        for i in range(-2, 3):
            for j in range(-1, 2):
                p = .72*i*X + .72*j*Y
                box(p-.35*Z, (.56, .56, .16), 'ink')
                h = .18 + .15*(i+2) + .12*(j+1)
                box(p+(h/2-.27)*Z, (.42, .42, h), 'jade' if i+j>=1 else 'lapis')
                if (i, j) in ((0, 0), (1, 1)):
                    ring(p+(h-.18)*Z, .28, .038, 'gold')
    elif index == 605:  # local scaling hub deflated by neighbor ring
        ball(O+.15*Z, .36, 'coral')
        for p in orbit(7, 1.38):
            bar(O+.15*Z, p+.15*Z, .036, 'silver')
            disc(p+.15*Z, .28, .22, 'jade')
        ring(O+.15*Z, 1.38, .048, 'gold')
        disc(O-.42*Z, 1.65, .14, 'ink')
    elif index == 606:  # querybank norm softmax prism fan
        box(-1.35*X, (.75, 1.65, .75), 'lapis')
        for i in range(6):
            y = -.65 + .26*i
            bar(-.95*X+y*Y, .95*X+y*Y*1.35+(i-.5)*.08*Z, .042, 'silver')
            ball(1.12*X+y*Y*1.35+(i-.5)*.08*Z, .14 if i==4 else .09, 'mint' if i==4 else 'cream')
        ring(.1*X, .85, .055, 'gold', X)
    elif index == 607:  # hubness meter skewed occurrence dial
        disc(O-.38*Z, 1.55, .2, 'ink')
        ticks(-.24*Z, 1.28, 30, Z, .12, 'silver')
        for i, h in enumerate((.18, .22, .24, .3, 1.25)):
            ang = -1.1 + .55*i
            p = .75*(cos(ang)*X + sin(ang)*Y)
            disc(p+(h/2-.28)*Z, .22, h, 'coral' if i==4 else 'jade')
        bar(O-.2*Z, 1.1*X+.35*Y+.18*Z, .055, 'gold')
        ball(O-.18*Z, .18, 'brass')
    elif index == 608:  # change detector sharp step alarm spire
        box(O-.52*Z, (4.0, 1.4, .16), 'ink')
        for i in range(8):
            x = -1.6 + .46*i
            h = .24 if i < 5 else .24 + .36*(i-4)
            box(x*X+(h/2-.44)*Z, (.3, .55, h), 'lapis' if i<5 else 'coral')
        bar(.48*X-.42*Z, .48*X+1.25*Z, .062, 'gold')
        ball(.48*X+1.34*Z, .18, 'ember')
    elif index == 609:  # feature drift split halves histogram
        for side, offset, mat in ((-1, -.95, 'jade'), (1, .95, 'coral')):
            box(offset*X-.48*Z, (1.55, 1.65, .16), 'ink')
            for i in range(4):
                h = (.3+.24*i) if side < 0 else (1.02-.22*i)
                box((offset+(i-1.5)*.34)*X+(h/2-.4)*Z, (.24, .95, h), mat)
        bar(O-.42*Z, O+1.05*Z, .055, 'gold')
    elif index == 610:  # conformal PID three-loop governor
        disc(O-.48*Z, 1.4, .18, 'ink')
        for i, (r, m, z) in enumerate(((.98, 'lapis', .0), (.74, 'jade', .45), (.5, 'gold', .9))):
            ring(z*Z, r, .06, m)
            ball(z*Z+r*X*(1 if i%2==0 else -1), .14, 'ember' if i==2 else 'cream')
        bar(O-.4*Z, O+1.1*Z, .075, 'silver')
    elif index == 611:  # adaptive conformal sliding step track
        bar(-1.8*X, 1.8*X, .07, 'silver')
        bar(-1.8*X+.55*Z, 1.8*X+.55*Z, .07, 'silver')
        for i in range(6):
            x = -1.45 + .58*i
            z = .12 + .18*sin(i*1.1)
            box(x*X+z*Z, (.36, .72, .22), 'jade' if i%2 else 'lapis')
            ring(x*X+(z+.24)*Z, .2, .035, 'gold', Y)
    elif index == 612:  # stream drift river ribbon over pebbles
        pts = np.array([X*(3.8*t-1.9) + Y*(.55*sin(2.5*pi*t)) + Z*(.25*cos(2*pi*t)) for t in time])
        tube(pts, .085, 'ice')
        for i in range(6):
            p = (-1.4+.56*i)*X + (.42 if i%2 else -.42)*Y - .45*Z
            disc(p, .34, .18, 'ink' if i<4 else 'coral')
        ring(.65*X+.1*Z, .48, .05, 'gold', X)
    elif index == 613:  # pareto tail heavy-tail trumpet curve
        box(O-.52*Z, (3.8, 1.5, .15), 'ink')
        pts = np.array([X*(3.3*t-1.65) + Z*(-.38 + 1.45*(t**3.2)) for t in time])
        tube(pts, .075, 'brass')
        for i in range(5):
            t0 = .25 + .17*i
            p = X*(3.3*t0-1.65) + Z*(-.38 + 1.45*(t0**3.2))
            disc(p, .16+.05*i, .09, 'coral' if i>=3 else 'jade', X)
        bar(.75*X-.45*Z, .75*X+1.15*Z, .048, 'gold')
    elif index == 614:  # switch estimator railway turnout
        bar(-1.8*X, .0*X, .08, 'silver')
        bar(.0*X, 1.8*X+.68*Y, .08, 'jade')
        bar(.0*X, 1.8*X-.68*Y, .08, 'coral')
        disc(O, .42, .28, 'gold')
        bar(O+.14*Z, .65*X+.24*Y+.52*Z, .055, 'brass')
        ball(.65*X+.24*Y+.58*Z, .14, 'mint')
        box(1.5*X+.58*Y, (.45, .45, .36), 'jade')
        box(1.5*X-.58*Y, (.45, .45, .36), 'lapis')
    elif index == 615:  # policy sequence stepped promotion gate
        for i in range(5):
            x = -1.35 + .68*i
            box(x*X-.45*Z, (.48, 1.2, .16), 'ink')
            bar(x*X-.36*Z, x*X+(.18+.22*i)*Z, .055, 'jade' if i>=3 else 'silver')
            ball(x*X+(.24+.22*i)*Z, .12, 'mint' if i==4 else 'cream')
        bar(O-.75*Y+.45*Z, O+.75*Y+.45*Z, .065, 'gold')
        for s in symmetric:
            bar(s*.75*Y-.45*Z, s*.75*Y+.45*Z, .065, 'gold')
    elif index == 616:  # online bandit causal chain links
        for i in range(6):
            x = -1.5 + .6*i
            n = X if i%2==0 else Y
            ring(x*X+.15*Z, .42, .072, 'jade' if i<5 else 'gold', n)
            if i > 0:
                bar((x-.3)*X-.42*Z, x*X+.15*Z, .035, 'silver')
        box(O-.5*Z, (3.8, 1.2, .14), 'ink')
    elif index == 617:  # offpolicy bounds caliper brackets
        for s in symmetric:
            bar(s*1.45*X-.6*Z, s*1.45*X+.8*Z, .09, 'brass')
            bar(s*1.45*X+.8*Z, s*1.05*X+.8*Z, .09, 'brass')
            bar(s*1.45*X-.6*Z, s*1.05*X-.6*Z, .09, 'brass')
        for i in range(5):
            y = -.6 + .3*i
            bar(-.95*X+y*Y+.1*Z, .95*X+y*Y+.1*Z, .042, 'silver')
            ball((-.35+.2*i)*X+y*Y+.1*Z, .13, 'jade' if i==2 else 'lapis')
        ring(O+.1*Z, .65, .045, 'gold', Y)
    elif index == 618:  # KyberSlash division-timing notched wheel & pendulum
        disc(O-.42*Z, 1.45, .18, 'ink')
        ticks(-.3*Z, 1.22, 24, Z, .11, 'silver')
        for i in range(6):
            ang = i*TAU/6
            p = .88*(cos(ang)*X + sin(ang)*Y)
            h = .36 if i != 4 else .92
            box(p+(h/2-.32)*Z, (.22, .42, h), 'coral' if i==4 else 'lapis')
        bar(O-.32*Z, O+1.18*Z, .07, 'brass')
        ring(O+.65*Z, .52, .055, 'gold')
        ball(.88*(cos(4*TAU/6)*X+sin(4*TAU/6)*Y)+.72*Z, .16, 'ember')
    elif index == 619:  # NIST PQC draft watchlist glass quarantine bell
        disc(O-.48*Z, 1.55, .16, 'ink')
        for i, mat in enumerate(('jade', 'jade', 'jade')):
            x = (-1.05 + .52*i)*X
            box(x-.1*Z, (.34, .68, .58), mat)
            ball(x+.3*Z, .11, 'gold')
        for j, y in enumerate((-.38, .38)):
            p = .95*X + y*Y
            disc(p-.12*Z, .28, .48, 'brass')
            ring(p+.26*Z, .36, .042, 'coral')
        ring(.95*X+.08*Z, .84, .055, 'silver')
    elif index == 620:  # Node.js permission model walled sandbox with wildcard probe
        box(O-.5*Z, (3.4, 2.2, .16), 'ink')
        for s in symmetric:
            box(s*1.25*X+.12*Z, (.18, 1.65, 1.05), 'lapis')
            box(s*.82*Y+.12*Z, (2.3, .18, 1.05), 'lapis')
        ball(O+.18*Z, .36, 'jade')
        for p in orbit(6, .68):
            bar(O+.18*Z, p+.18*Z, .028, 'gold')
        bar(1.35*X+.75*Z, 2.0*X+1.05*Z, .06, 'coral')
        ball(2.05*X+1.08*Z, .16, 'ember')
    elif index == 621:  # CVE-2026-142201 pg-protocol NUL byte barrier
        for i in range(6):
            x = -1.55 + .62*i
            box(x*X, (.46, .75, .52), 'coral' if i==3 else 'jade' if i<3 else 'lapis')
        bar(-1.85*X, 1.85*X, .065, 'silver')
        ring(.31*X, .58, .065, 'gold', X)
        ball(.31*X+.72*Z, .17, 'ember')
    elif index == 622:  # PostgreSQL 18 extension_control_path precedence track
        box(O-.46*Z, (3.9, 1.5, .15), 'ink')
        for i, (m, h) in enumerate((('coral', .95), ('brass', .62), ('jade', .78), ('jade', .78))):
            x = -1.2 + .82*i
            box(x*X+(h/2-.38)*Z, (.52, .95, h), m)
            if i == 0:
                ring(x*X+.72*Z, .38, .048, 'ember', Y)
            elif i >= 2:
                ball(x*X+(h-.26)*Z, .12, 'mint')
        bar(-1.6*X+.05*Z, 1.6*X+.05*Z, .05, 'silver')
    elif index == 623:  # PostgreSQL 18 OAuth bearer handshake over TLS tunnel
        for s in symmetric:
            disc(s*1.45*X, .62, .72, 'lapis' if s<0 else 'jade', X)
            ring(s*1.05*X, .72, .055, 'gold', X)
        for i in range(5):
            x = -.76 + .38*i
            ring(x*X, .52, .042, 'silver', X)
        bar(-1.2*X, 1.2*X, .08, 'brass')
        ball(O+.58*Z, .22, 'mint')
        bar(O, O+.42*Z, .045, 'gold')
    elif index == 624:  # PostgreSQL Security Information advisory pillars
        disc(O-.48*Z, 1.6, .16, 'ink')
        for i, (h, m) in enumerate(((.5, 'lapis'), (.78, 'brass'), (1.05, 'coral'), (.68, 'jade'), (.9, 'lapis'))):
            ang = -.9 + .45*i
            p = .95*(cos(ang)*X + sin(ang)*Y)
            disc(p+(h/2-.4)*Z, .24, h, m)
        bar(O-.4*Z, O+1.15*Z, .08, 'gold')
        ring(O+.85*Z, .55, .05, 'silver')
        ball(O+1.25*Z, .19, 'ember')
    elif index == 625:  # draft-ietf-cose-pqc-kem compact CBOR capsule
        disc(O, .76, 1.8, 'lapis', X, hole=.48)
        for s in symmetric:
            disc(s*1.12*X, .56, .34, 'brass', X)
            ring(s*.62*X, .86, .048, 'gold', X)
        ball(O, .38, 'mint')
        for p in orbit(6, 1.05, X):
            bar(p-.45*X, p+.45*X, .032, 'silver')
    elif index == 626:  # draft-ietf-jose-hpke-pq-pqt layered JWE envelope
        for i, (r, m) in enumerate(((1.18, 'ink'), (.92, 'lapis'), (.64, 'jade'))):
            box(i*.28*Z-.35*Z, (r*2.2, r*1.3, .22), m)
        ring(.48*Z, .72, .058, 'gold')
        ring(.48*Z, .46, .045, 'coral', X)
        ball(.48*Z, .22, 'star')
    elif index == 627:  # draft-ietf-jose-pq-composite-sigs twin coupled stamps
        box(O-.48*Z, (3.4, 1.6, .16), 'ink')
        for s, m in ((-1, 'jade'), (1, 'lapis')):
            disc(s*.88*X+.1*Z, .58, .82, m)
            ring(s*.88*X+.55*Z, .48, .055, 'gold')
        bar(-.88*X+.55*Z, .88*X+.55*Z, .075, 'brass')
        disc(O+.55*Z, .28, .22, 'coral')
        ball(O+.82*Z, .16, 'mint')
    elif index == 628:  # draft-ietf-lamps-pq-composite-kem intertwined dual rings
        ring(-.52*X, .88, .095, 'jade', Y)
        ring(.52*X, .88, .095, 'lapis', X)
        ring(O, 1.25, .055, 'gold')
        for s in symmetric:
            ball(s*1.25*X, .18, 'brass')
        ball(O, .28, 'mint')
        disc(O-.95*Z, 1.35, .14, 'ink')
    elif index == 629:  # draft-ietf-plants-merkle-tree-certs tiered proof tree
        for i in range(4):
            x = -1.2 + .8*i
            box(x*X-.48*Z, (.44, .44, .24), 'lapis')
            bar(x*X-.36*Z, (-.6 if i<2 else .6)*X+.18*Z, .042, 'silver')
        for s in symmetric:
            box(s*.6*X+.18*Z, (.48, .48, .26), 'jade')
            bar(s*.6*X+.31*Z, .88*Z, .048, 'brass')
        disc(.92*Z, .44, .24, 'gold')
        ball(1.18*Z, .18, 'mint')
    elif index == 630:  # draft-ietf-tls-mlkem pure lattice key-agreement ring
        disc(O-.42*Z, 1.5, .14, 'ink')
        for i, p in enumerate(orbit(8, 1.05)):
            bar(p-.35*Z, p+.55*Z, .052, 'jade' if i%2==0 else 'ice')
            ball(p+.6*Z, .13, 'gold')
        ring(.22*Z, 1.05, .062, 'silver')
        ring(.55*Z, .65, .048, 'brass')
        ball(.22*Z, .26, 'star')
    elif index == 631:  # draft-irtf-cfrg-hybrid-kems Y-funnel combiner
        for s, m in ((-1, 'lapis'), (1, 'jade')):
            disc(s*1.05*X+.78*Z, .48, .28, m)
            bar(s*1.05*X+.64*Z, .05*Z, .072, 'silver')
        disc(O, .56, .42, 'gold')
        bar(O-.2*Z, -.82*Z, .09, 'brass')
        disc(-.92*Z, .78, .22, 'ink')
        ball(-.92*Z+.18*Z, .22, 'mint')
    elif index == 632:  # draft-westerbaan-dnssec-mldsa tiered DNS zone spire
        for i, (r, z, m) in enumerate(((1.35, -.42, 'ink'), (1.02, -.02, 'lapis'), (.72, .38, 'jade'), (.42, .78, 'brass'))):
            disc(z*Z, r, .22, m, hole=r*.45)
        bar(O-.42*Z, O+1.25*Z, .065, 'silver')
        ring(1.02*Z, .55, .048, 'gold', X)
        ball(1.3*Z, .18, 'mint')
    elif index == 633:  # IANA DNSSEC algorithm 18 numbered registry dial
        disc(O-.36*Z, 1.52, .2, 'ink')
        for i, p in enumerate(orbit(18, 1.18)):
            h = .58 if i == 17 else .22
            disc(p+(h/2-.26)*Z, .11, h, 'gold' if i==17 else 'silver' if i%3 else 'lapis')
        bar(O-.22*Z, 1.12*(cos(17*TAU/18)*X+sin(17*TAU/18)*Y)+.08*Z, .055, 'coral')
        ball(O-.18*Z, .22, 'brass')
    elif index == 634:  # RFC 9807 OPAQUE aPAKE masked mirror chambers
        for s, m in ((-1, 'lapis'), (1, 'jade')):
            box(s*1.2*X, (.88, 1.35, .95), m)
            ring(s*.62*X, .56, .052, 'silver', X)
        disc(O, .76, .26, 'ink', X)
        ring(O, .78, .06, 'gold', X)
        ball(O+.75*Z, .2, 'star')
    elif index == 635:  # RFC 9849 TLS ECH nested cloak shell
        disc(O, 1.12, 1.65, 'ink', X, hole=.78)
        disc(O, .64, 1.25, 'jade', X, hole=.34)
        for s in symmetric:
            ring(s*.88*X, 1.15, .058, 'gold', X)
            bar(s*.88*X, s*1.55*X, .065, 'silver')
        ball(O, .26, 'mint')
    elif index == 636:  # RFC 9980 OpenPGP PQC keyring with twin hybrid locks
        ring(O, 1.08, .085, 'brass')
        for i, (ang, m) in enumerate(((0, 'jade'), (TAU/3, 'lapis'), (2*TAU/3, 'coral'))):
            p = 1.08*(cos(ang)*X + sin(ang)*Y)
            disc(p-.28*Z, .36, .48, m)
            ring(p, .24, .042, 'gold', cos(ang)*X+sin(ang)*Y)
        ball(O+.35*Z, .28, 'cream')
        bar(O, O+.35*Z, .05, 'silver')
    elif index == 637:  # ePrint 2026/2124 Falcon float-conversion drip
        for i in range(7):
            x = -1.5 + .5*i
            box(x*X+.35*Z, (.36, .95, .22), 'lapis' if i<4 else 'coral')
            if i >= 4:
                bar(x*X+.24*Z, x*X-.45*Z, .034, 'ember')
                ball(x*X-.52*Z, .13, 'coral')
        box(O-.68*Z, (3.6, 1.25, .14), 'ink')
        ring(.5*X+.35*Z, .65, .05, 'gold', X)
    elif index == 638:  # ePrint 2026/2656 Falcon joint SamplerZ funnels
        for s in symmetric:
            disc(s*.82*X+.58*Z, .68, .22, 'lapis', hole=.36)
            disc(s*.82*X+.18*Z, .46, .22, 'jade', hole=.22)
            bar(s*.82*X+.08*Z, -.55*Z, .055, 'coral')
        disc(-.68*Z, 1.05, .2, 'ink')
        ring(-.52*Z, .55, .055, 'gold')
        ball(-.52*Z, .22, 'ember')
    elif index == 639:  # ePrint 2025/276 masked ML-DSA nonce y weak link
        for i in range(6):
            x = -1.5 + .6*i
            ring(x*X, .44, .072 if i != 3 else .036, 'coral' if i==3 else 'jade', X if i%2 else Y)
        bar(-1.7*X-.62*Z, 1.7*X-.62*Z, .055, 'silver')
        ball(.3*X+.65*Z, .17, 'ember')
        bar(.3*X+.18*Z, .3*X+.55*Z, .032, 'gold')
    elif index == 640:  # ePrint 2026/2865 HIT single-trace NTT wave
        box(O-.52*Z, (4.0, 1.35, .15), 'ink')
        pts = np.array([X*(3.6*t-1.8) + Z*(.55*sin(6*pi*t)*cos(pi*t) + .12) for t in time])
        tube(pts, .062, 'coral')
        for i in range(8):
            x = -1.4 + .4*i
            bar(x*X-.45*Z, x*X+.75*Z, .022, 'silver')
        ring(O+.12*Z, .72, .055, 'gold', X)
        ball(O+.88*Z, .16, 'ember')
    elif index == 641:  # ePrint 2025/1629 Concealed ILWE masked lattice grid
        for i in range(-1, 2):
            for j in range(-1, 2):
                p = .82*i*X + .82*j*Y
                bar(p-.65*Z, p+.65*Z, .036, 'silver')
                ball(p+((i+j)*.15)*Z, .16, 'coral' if (i, j)==(0, 0) else 'lapis')
        for k in (-0.5, 0.5):
            ring(k*Z, 1.22, .048, 'gold')
        disc(O-.75*Z, 1.48, .14, 'ink')
    elif index == 642:  # ePrint 2025/904 ML-DSA fault-injection hedged guard
        disc(O-.42*Z, 1.5, .16, 'ink')
        disc(O+.15*Z, .92, .75, 'jade', hole=.56)
        ring(O+.58*Z, .98, .065, 'gold')
        ball(O+.15*Z, .34, 'mint')
        bar(-1.85*X+.42*Z, -.98*X+.25*Z, .065, 'coral')
        ball(-1.9*X+.44*Z, .15, 'ember')
        bar(.98*X+.25*Z, 1.72*X+.52*Z, .05, 'silver')
    elif index == 643:  # ePrint 2026/070 ML-KEM failure-oracle LDPC web
        for p in orbit(6, 1.15):
            disc(p-.25*Z, .24, .42, 'lapis')
            bar(p, O+.45*Z, .036, 'silver')
        for p in orbit(3, .62, Z, pi/3):
            ball(p+.25*Z, .17, 'coral')
            bar(p+.25*Z, O+.45*Z, .042, 'gold')
        ball(O+.55*Z, .26, 'ember')
        disc(O-.52*Z, 1.52, .14, 'ink')
    elif index == 644:  # aws/aws-lc hardened FIPS assembly core
        box(O-.45*Z, (2.6, 2.0, .24), 'ink')
        for i in range(4):
            z = -.18 + .26*i
            box(z*Z, (1.9-.24*i, 1.35-.18*i, .16), 'brass' if i%2 else 'jade')
        for s in symmetric:
            bar(s*1.08*X-.35*Z, s*1.08*X+.85*Z, .065, 'silver')
        ring(.82*Z, .52, .055, 'gold')
        ball(.82*Z, .2, 'mint')
    elif index == 645:  # CloudNativePG read-only OCI image volume stack
        for i, (m, r) in enumerate((('ink', 1.35), ('lapis', 1.18), ('jade', 1.02), ('ice', .86))):
            z = -.52 + .36*i
            disc(z*Z, r, .24, m, hole=.32)
        bar(O-.55*Z, O+.95*Z, .09, 'silver')
        ring(.68*Z, .94, .058, 'gold')
        ball(1.02*Z, .19, 'mint')
    elif index == 646:  # cryspen/libcrux verified source vs unverified binary boundary
        box(-.95*X, (1.35, 1.45, .72), 'jade')
        box(.95*X, (1.35, 1.45, .72), 'carbon')
        for i in range(4):
            y = -.45 + .3*i
            bar(-.95*X+y*Y+.42*Z, -.95*X+y*Y+.78*Z, .042, 'gold')
        bar(O-.85*Y-.55*Z, O-.85*Y+.85*Z, .06, 'coral')
        bar(O+.85*Y-.55*Z, O+.85*Y+.85*Z, .06, 'coral')
        bar(O-.85*Y+.85*Z, O+.85*Y+.85*Z, .06, 'coral')
        ball(.95*X+.52*Z, .18, 'ember')
    elif index == 647:  # CycloneDX/cdxgen multi-language CBOM wheel
        disc(O-.36*Z, 1.48, .18, 'ink')
        for i, (ang, m) in enumerate(((0, 'jade'), (TAU/5, 'lapis'), (2*TAU/5, 'brass'), (3*TAU/5, 'ice'), (4*TAU/5, 'coral'))):
            p = 1.02*(cos(ang)*X + sin(ang)*Y)
            box(p+.1*Z, (.44, .44, .56), m)
            bar(p+.1*Z, O+.42*Z, .042, 'silver')
        ring(.42*Z, .55, .058, 'gold')
        ball(.42*Z, .22, 'mint')
    elif index == 648:  # dalibo/postgresql_anonymizer masking curtain shield
        box(O-.48*Z, (3.6, 1.6, .16), 'ink')
        for i in range(5):
            x = -1.2 + .6*i
            box(x*X-.12*Z, (.36, .42, .56), 'lapis')
            box(x*X+.38*Z, (.38, .92, .22), 'brass' if i==2 else 'jade')
        bar(-1.55*X+.72*Z, 1.55*X+.72*Z, .06, 'gold')
        ball(.72*Z, .18, 'coral')
    elif index == 649:  # knex/knex enum DDL guard gate
        box(O-.46*Z, (3.6, 1.5, .15), 'ink')
        for i in range(5):
            x = -1.25 + .62*i
            disc(x*X+.08*Z, .24, .65, 'coral' if i==3 else 'jade')
        for s in symmetric:
            bar(-1.55*X+s*.52*Y+.48*Z, 1.55*X+s*.52*Y+.48*Z, .052, 'silver')
        ring(.61*X+.42*Z, .46, .055, 'gold', X)
        ball(.61*X+.82*Z, .16, 'ember')
    elif index == 650:  # opentelemetry-js-contrib trace span redaction bar
        for i in range(5):
            y = -.92 + .46*i
            w = 2.6 - .32*abs(i-2)
            box(y*Y+.15*Z, (w, .28, .22), 'coral' if i==2 else 'ice' if i%2 else 'lapis')
        box(O+.36*Z, (.65, 2.25, .18), 'ink')
        bar(O-1.2*Y+.52*Z, O+1.2*Y+.52*Z, .055, 'gold')
        ball(O+.62*Z, .16, 'mint')
    elif index == 651:  # oreparaz/dudect dual constant-time timing distributions
        box(O-.5*Z, (3.8, 1.8, .15), 'ink')
        for s, m in ((-1, 'jade'), (1, 'ice')):
            pts = np.array([X*(3.2*t-1.6) + Y*(s*.38) + Z*(-.32 + 1.05*np.exp(-((t-.5)/.16)**2)) for t in time])
            tube(pts, .062, m)
        bar(O-.42*Z, O+.95*Z, .052, 'gold')
        ring(.75*Z, .46, .048, 'brass', X)
    elif index == 652:  # panva/jose RFC 9964 AKP JWK three-part JWT
        for i, (m, r) in enumerate((('lapis', .54), ('jade', .64), ('gold', .54))):
            x = (i-1)*1.18*X
            disc(x, r, .52, m, X, hole=.22)
        bar(-1.65*X, 1.65*X, .078, 'silver')
        for s in symmetric:
            ring(s*.59*X, .46, .045, 'brass', X)
        ball(.85*Z, .2, 'mint')
    elif index == 653:  # percona/pg_tde disk block layer vs app envelope
        for i in range(3):
            z = -.52 + .28*i
            box(z*Z, (2.6, 1.65, .2), 'carbon' if i<2 else 'brass')
        ring(.22*Z, 1.08, .048, 'coral')
        box(.68*Z, (1.45, .95, .36), 'jade')
        ring(.68*Z, .62, .055, 'gold', X)
        ball(1.02*Z, .18, 'mint')
    elif index == 654:  # pgAdmin 4 administration console & Kerberos gate
        box(O-.42*Z, (3.2, 2.0, .2), 'ink')
        for i in range(4):
            x = -1.05 + .7*i
            box(x*X+.15*Z, (.44, 1.25, .62 if i!=1 else .95), 'lapis' if i!=1 else 'coral')
        bar(-1.4*X+.78*Z, 1.4*X+.78*Z, .06, 'gold')
        ring(-.35*X+.78*Z, .36, .048, 'ember', Y)
    elif index == 655:  # pgvector IVFFlat/HNSW vector space clusters
        disc(O-.52*Z, 1.62, .14, 'ink')
        centers = [(-.95*X-.45*Y+.12*Z, 'jade'), (.95*X-.35*Y+.25*Z, 'lapis'), (0*X+.88*Y+.35*Z, 'ice')]
        for c, m in centers:
            ball(c, .24, m)
            for p in orbit(5, .45):
                q = c + p*.9 + .12*Z
                bar(c, q, .026, 'silver')
                ball(q, .09, 'cream')
        ring(.15*Z, 1.22, .048, 'gold')
    elif index == 656:  # PQCA/cbomkit scanning prism & material ledger
        box(-1.05*X, (.88, 1.75, .72), 'lapis')
        for i in range(5):
            y = -.6 + .3*i
            bar(-.58*X+y*Y, 1.15*X+y*Y, .04, 'silver')
            box(1.3*X+y*Y, (.42, .2, .45 if i%2==0 else .68), 'jade' if i<3 else 'brass')
        ring(.25*X, .92, .058, 'gold', X)
        ball(.25*X+.92*Z, .16, 'mint')
    elif index == 657:  # prisma/prisma ORM operator sieve
        disc(O+.52*Z, 1.12, .22, 'lapis', hole=.76)
        for p in orbit(8, .56):
            bar(p+.52*Z, p-.45*Z, .034, 'silver')
        disc(O-.45*Z, 1.22, .2, 'jade')
        ball(O+.92*Z, .24, 'coral')
        ring(O+.52*Z, 1.18, .052, 'gold')
        ball(O-.18*Z, .18, 'mint')
    elif index == 658:  # timescale/pgvectorscale DiskANN radial graph
        disc(O-.46*Z, 1.58, .18, 'ink')
        ring(O+.18*Z, 1.28, .055, 'lapis')
        ring(O+.18*Z, .72, .048, 'jade')
        for i, p in enumerate(orbit(8, 1.28)):
            q = orbit(8, .72)[(i+2)%8]
            bar(p+.18*Z, q+.18*Z, .032, 'silver')
            ball(p+.18*Z, .12, 'coral' if i==0 else 'ice')
        ball(O+.18*Z, .24, 'gold')
    elif index == 659:  # typeorm/typeorm sanitized query filter rails
        for s in symmetric:
            bar(-1.65*X+s*.65*Y, 1.65*X+s*.65*Y, .072, 'brass')
        for i in range(5):
            x = -1.2 + .6*i
            box(x*X, (.24, 1.18, .58 if i==2 else .34), 'gold' if i==2 else 'jade' if i>2 else 'lapis')
        ball(-1.45*X+.42*Z, .16, 'coral')
        ball(1.45*X+.42*Z, .16, 'mint')
    elif index == 660:  # wolfSSL SIMD partial comparison oracle leak
        box(O-.48*Z, (3.8, 1.6, .16), 'ink')
        for i in range(8):
            x = -1.4 + .4*i
            ok = i < 5
            box(x*X+.15*Z, (.28, .85, .52 if ok else .24), 'jade' if ok else 'coral')
            if ok:
                bar(x*X+.42*Z, x*X+.75*Z, .032, 'gold')
        bar(.42*X-.4*Z, .42*X+1.05*Z, .062, 'ember')
        ball(.42*X+1.14*Z, .18, 'coral')
    elif index == 661:  # oxigraph RDFC-1.0 canonicalization and triple rings
        disc(O-.56*Z, 1.38, .16, 'ink')
        bar(O-.5*Z, O+.96*Z, .068, 'silver')
        for k, (tilt, mat) in enumerate(((unit(Z+.45*X), 'carbon'), (unit(Z-.45*X+.25*Y), 'lapis'), (unit(Z-.25*Y+.35*X), 'jade'))):
            ring(O+(.02+.12*k)*Z, 1.05-.12*k, .058, mat, tilt)
        ring(O+.62*Z, .46, .045, 'gold')
        ball(O+1.04*Z, .22, 'mint')
    elif index == 662:  # semops positive-control SHACL gears
        box(O-.48*Z, (4.0, 1.55, .18), 'ink', edge=.08)
        for i in range(4):
            x = -1.35 + .9*i
            ok = i < 3
            disc(x*X+.04*Z, .38, .38, 'brass' if ok else 'coral', segments=8)
            ring(x*X+.32*Z, .32, .042, 'gold' if ok else 'silver')
            ball(x*X+.58*Z, .15, 'mint' if ok else 'ember')
        bar(-1.55*X+.04*Z, 1.55*X+.04*Z, .052, 'silver')
    elif index == 663:  # W3C SHACL 1.2 Core stepped discs and radial target rods
        disc(O-.42*Z, 1.55, .24, 'lapis', hole=.36)
        disc(O+.18*Z, 1.12, .22, 'ice', hole=.36)
        for p in orbit(6, 1.32):
            bar(p*.38+.28*Z, p+.28*Z, .044, 'silver')
            ball(p+.28*Z, .11, 'cream')
        disc(O+.48*Z, .42, .26, 'gold')
        ball(O+.72*Z, .16, 'mint')
    elif index == 664:  # W3C SHACL 1.2 Node Expressions derivation tubes
        disc(O-.56*Z, 1.48, .14, 'ink')
        for y, m in ((-.85, 'lapis'), (0, 'ice'), (.85, 'lapis')):
            p0 = -1.35*X + y*Y - .2*Z
            ball(p0, .22, m)
            pts = np.array([(-1.35 + 2.45*t)*X + y*(1-t)*Y + (-.2 + .95*t + .25*sin(pi*t))*Z for t in time])
            tube(pts, .048, 'silver')
        ring(.18*X+.46*Z, .52, .058, 'gold', X)
        ball(1.18*X+.78*Z, .28, 'mint')
    elif index == 665:  # W3C SHACL 1.2 Inference Rules bridge to entailed pillars
        box(-1.25*X-.36*Z, (1.15, 1.55, .24), 'ink', edge=.06)
        for y in (-.45, 0, .45):
            box(-1.25*X+y*Y-.12*Z, (.72, .28, .22), 'cream')
        pts = np.array([(-1.1 + 2.2*t)*X + (.05 + .92*sin(pi*t))*Z for t in time])
        tube(pts, .068, 'brass')
        ring(O+.96*Z, .38, .052, 'gold', X)
        for i, h in enumerate((.52, .82, 1.12)):
            box((.85+.38*i)*X+(h/2-.48)*Z, (.28, 1.05, h), 'jade')
    elif index == 666:  # W3C SHACL 1.2 SPARQL octagonal query plinth and guard pin
        disc(O-.44*Z, 1.52, .24, 'ink', segments=8)
        for i in range(5):
            x = -.92 + .46*i
            box(x*X+.04*Z, (.24, 1.2, .38 + .08*(i%3)), 'ice' if i%2==0 else 'lapis')
        ring(O+.48*Z, 1.08, .056, 'gold', Y)
        bar(1.22*X-.32*Z, 1.22*X+.86*Z, .058, 'brass')
        ball(1.22*X+.96*Z, .19, 'ember')
    elif index == 667:  # ValScope OSDI 2026 twin balance beams and value drums
        disc(O-.58*Z, 1.2, .16, 'ink')
        bar(O-.5*Z, O+.68*Z, .072, 'gold')
        for s in symmetric:
            bar(-1.55*X+s*.42*Y+.52*Z, 1.55*X+s*.42*Y+.52*Z, .055, 'silver')
        disc(-1.25*X+.16*Z, .52, .48, 'jade')
        disc(1.25*X+.16*Z, .52, .48, 'lapis')
        for x in (-1.25, 1.25):
            ring(x*X+.42*Z, .54, .042, 'gold')
        ball(O+.84*Z, .24, 'mint')
    elif index == 668:  # ValScope repo metamorphic pipeline valves
        bar(-1.95*X+.18*Z, 1.95*X+.18*Z, .085, 'silver')
        for i, (x, m) in enumerate(((-1.2, 'brass'), (0, 'gold'), (1.2, 'brass'))):
            disc(x*X+.18*Z, .48 if i==1 else .38, .44, m, X)
            bar(x*X+.18*Z, x*X+.86*Z, .048, 'bronze')
            ring(x*X+.92*Z, .26, .04, 'gold')
        ball(-1.72*X+.18*Z, .22, 'ice')
        ball(1.72*X+.18*Z, .22, 'jade')
        box(O-.48*Z, (3.2, 1.1, .16), 'ink', edge=.06)
    elif index == 669:  # EPSC SIGMOD 2026 prepared cache dual generic/custom drums
        box(O-.42*Z, (3.4, 1.75, .28), 'brass', edge=.08)
        for y, m in ((-.46, 'lapis'), (.46, 'jade')):
            disc(y*Y+.22*Z, .46, 2.3, m, X, hole=.16)
            ring(y*Y+.22*Z, .52, .045, 'gold', X)
        bar(-1.55*X+.22*Z, 1.55*X+.22*Z, .062, 'gold')
        for x in (-1.38, 1.38):
            ball(x*X+.22*Z, .16, 'mint')
    elif index == 670:  # Radar PVLDB 2024 indexed stack vs stripped raw block
        for i in range(3):
            box(-1.15*X+(-.34+.34*i)*Z, (1.15, 1.15, .24), 'lapis')
            ring(-1.15*X+(-.22+.34*i)*Z, .78, .038, 'brass')
        box(1.18*X+.02*Z, (1.15, 1.15, .94), 'cream', edge=.07)
        bar(-.52*X+.42*Z, .56*X+.42*Z, .062, 'gold')
        ring(.02*X+.42*Z, .36, .048, 'gold', X)
        ball(.02*X+.86*Z, .16, 'ice')
    elif index == 671:  # Logos tie-sensitive ORDER BY pillars with tiebreaker pin
        box(O-.52*Z, (4.2, 1.4, .18), 'ink', edge=.07)
        heights = (1.35, 1.12, .92, .72, .72, .48, .32)
        for i, h in enumerate(heights):
            x = -1.65 + .55*i
            tied = i in (3, 4)
            box(x*X+(h/2-.42)*Z, (.36, .82, h), 'coral' if tied else 'lapis')
        bar(.275*X-.42*Z, .275*X+1.08*Z, .058, 'gold')
        ball(.275*X+1.18*Z, .17, 'mint')
    elif index == 672:  # SHACL2FOL caliper bounds over satisfiability window
        bar(-1.85*X, 1.85*X, .072, 'silver')
        box(-1.02*X+.16*Z, (.44, 1.25, 1.1), 'lapis', edge=.06)
        box(1.02*X+.16*Z, (.44, 1.25, 1.1), 'coral', edge=.06)
        ring(O+.16*Z, .62, .062, 'gold', X)
        ball(O+.16*Z, .22, 'ember')
        for x in (-1.55, 1.55):
            disc(x*X, .24, .14, 'brass', X)
    elif index == 673:  # paolo7/SHACL2FOL shape prism to FOL tower
        disc(-1.18*X+.08*Z, .68, .92, 'jade', segments=6)
        ring(-1.18*X+.62*Z, .56, .046, 'gold')
        for z in (-.25, .08, .41):
            bar(-.58*X+z*Z, .58*X+z*Z, .048, 'brass')
        for i in range(4):
            box(1.18*X+(-.38+.3*i)*Z, (1.05, 1.05, .22), 'cream' if i%2==0 else 'bone')
        ring(1.18*X+.84*Z, .66, .052, 'gold')
    elif index == 674:  # SHACL Graph Updates hexagonal honeycomb impact propagation
        centers = [O] + orbit(6, 1.04)
        for i, c in enumerate(centers):
            mat = 'coral' if i == 0 else 'jade' if i in (1, 3, 5) else 'carbon'
            h = .52 if i == 0 else .38 if i in (1, 3, 5) else .22
            disc(c+(h/2-.32)*Z, .48, h, mat, segments=6)
            if i in (1, 3, 5):
                bar(O+.26*Z, c+.26*Z, .044, 'gold')
                ball(c+.32*Z, .11, 'mint')
        ball(O+.34*Z, .16, 'ember')
    elif index == 675:  # Evee concentric ontology ring and extracted module ring
        ring(O+.1*Z, 1.48, .12, 'lapis')
        ring(O+.1*Z, .78, .11, 'jade')
        for p in orbit(6, 1.48):
            q = p * (.78 / 1.48)
            bar(q+.1*Z, p+.1*Z, .044, 'gold')
            ball(q+.1*Z, .11, 'mint')
        disc(O-.42*Z, 1.15, .14, 'ink')
        ball(O+.1*Z, .24, 'gold')
    elif index == 676:  # rudof fifth Rust SHACL oracle pillar ring
        disc(O-.48*Z, 1.62, .16, 'ink')
        mats = ('brass', 'lapis', 'jade', 'cream', 'coral')
        for i, (p, m) in enumerate(zip(orbit(5, 1.12), mats)):
            h = .96 if i == 4 else .68
            disc(p+(h/2-.4)*Z, .28, h, m)
            bar(O+.12*Z, p+.12*Z, .042, 'silver')
            if i == 4:
                ring(p+.62*Z, .36, .048, 'gold')
        disc(O+.18*Z, .36, .52, 'silver')
        ball(O+.62*Z, .2, 'gold')
    elif index == 677:  # PG 18 pg_export_snapshot export conduit
        disc(-1.25*X-.05*Z, .66, .95, 'ink')
        ring(-1.25*X+.46*Z, .68, .048, 'gold')
        pts = np.array([(-1.25 + 2.5*t)*X + (.46 + .75*sin(pi*t))*Z for t in time])
        tube(pts, .056, 'gold')
        ball(O+1.21*Z, .24, 'ice')
        disc(1.25*X-.18*Z, .58, .66, 'jade')
        ball(1.25*X+.32*Z, .2, 'mint')
    elif index == 678:  # PG 18 SET TRANSACTION SNAPSHOT three isolated session chambers
        bar(-1.95*X+.74*Z, 1.95*X+.74*Z, .078, 'gold')
        for x, m in ((-1.3, 'jade'), (0, 'lapis'), (1.3, 'cream')):
            box(x*X-.08*Z, (.92, 1.15, .86), m, edge=.07)
            bar(x*X+.35*Z, x*X+.74*Z, .052, 'silver')
            ring(x*X+.74*Z, .22, .038, 'brass', X)
        box(O-.58*Z, (3.8, 1.4, .14), 'ink', edge=.05)
    elif index == 679:  # arbitrage quota between primary and guardian
        disc(-1.42*X-.85*Z, .6, 2.5, 'lapis')
        disc(1.42*X-1.05*Z, .5, 2.1, 'jade')
        box(O-.1*Z, (.12, 2.4, 1.85), 'gold')
        ring(.4*Z, .98, .055, 'coral', Z)
        ball(-.3*X+1.25*Z, .19, 'ember')
        for s in symmetric:
            ring(s*1.42*X-1.35*Z, .72, .045, 'silver', Z)
    elif index == 680:  # cost-capped model cascade
        steps = [(-1.55, .55, .76, 'jade'), (-.62, .18, .58, 'ice'), (.28, -.2, .44, 'lapis')]
        for x, z, size, mat in steps:
            box(x*X+z*Z, (size, size, size), mat)
        for a, b in zip(steps, steps[1:]):
            bar(a[0]*X+a[1]*Z, b[0]*X+b[1]*Z, .05, 'silver')
        bar(steps[-1][0]*X+steps[-1][1]*Z, (steps[-1][0]+1.0)*X-1.0*Z, .05, 'silver')
        ring(.15*X-.2*Z, 1.42, .07, 'brass', X)
        for s in symmetric:
            ball(s*.62*X-1.15*Z, .17, 'coral')
    elif index == 681:  # bounded boost above fused candidates
        for i in range(5):
            x = -1.62 + .7*i
            lifted = i == 3
            disc(x*X+(.5 if lifted else -.45)*Z, .3, 1.2 if lifted else .52,
                 'ice' if lifted else 'jade')
        bar(-1.72*X-.95*Z, 1.32*X-.95*Z, .04, 'silver')
        bar(1.62*X-.9*Z, 1.62*X+1.0*Z, .06, 'gold')
        ball(1.62*X+1.1*Z, .16, 'ember')
    elif index == 682:  # query planning fan-out into retrieval
        box(-1.6*X+.1*Z, (.95, .55, .55), 'ink')
        for i, dz in enumerate((.95, .15, -.65)):
            p = (-.35+.12*i)*X + dz*Z
            ball(p, .155, 'brass')
            bar(-1.12*X+.1*Z, p, .032, 'silver')
            tube(np.array([p, .55*X+.35*dz*Z+.1*Y, 1.5*X-.1*Z]), .04, 'silver')
        disc(1.95*X-.1*Z, .52, 1.15, 'lapis')
        ring(1.95*X+.52*Z, .54, .05, 'gold')
    elif index == 683:  # novelty density rings around familiar beads
        for r, mat, thick in ((1.62, 'jade', .055), (1.06, 'ice', .05), (.52, 'silver', .04)):
            ring(O, r, thick, mat, X)
        ball(-.25*Y+.3*Z, .21, 'jade')
        ball(.35*Y+.55*Z, .18, 'ice')
        ball(.2*Y-.45*Z, .22, 'lapis')
        ring(O, 1.95, .06, 'gold', X)
        ball(-1.0*Y+2.05*Z, .24, 'coral')
    elif index == 684:  # seed entropy and a faulted seed pointer
        for dz, mat in ((-.9, 'ink'), (-.3, 'jade'), (.3, 'ice'), (.9, 'lapis')):
            box(-1.35*X + dz*Y + .05*Z, (.72, .42, .42), mat)
        tube(np.array([-1.0*X+.05*Z, -.2*X+.45*Z, .55*X+.8*Z]), .05, 'gold')
        disc(.75*X-.55*Z, .62, .9, 'silver')
        ball(.75*X-.05*Z, .2, 'ember')
        for s in symmetric:
            bar(.05*X + s*.7*Y+.05*Z, .05*X + s*1.15*Y+.05*Z, .03, 'coral')
    elif index == 685:  # rejected signature challenges leak a signing key
        for i in range(6):
            a = TAU * i / 6
            p = (1.25*cos(a))*X + (1.25*sin(a))*Y + .1*Z
            box(p, (.42, .3, .18), 'coral' if i % 2 else 'brass')
        ring(O+.1*Z, 1.62, .055, 'silver', Z)
        disc(O-.25*Z, .5, .72, 'ink')
        ball(O+.35*Z, .24, 'ember')
        bar(.85*X-.95*Z, 1.7*X-.95*Z, .05, 'jade')
        ball(1.78*X-.95*Z, .16, 'mint')
    elif index == 686:  # hybrid PAKE between classical and PQ halves
        disc(-1.2*X-.15*Z, .58, 1.75, 'brass')
        disc(1.2*X-.15*Z, .58, 1.75, 'jade')
        bar(-1.2*X+.65*Z, 1.2*X+.65*Z, .08, 'gold')
        ball(O+.75*Z, .24, 'ice')
        ring(O+.05*Z, .92, .05, 'silver', X)
        ball(-1.2*X+.95*Z, .16, 'ember')
        ball(1.2*X+.95*Z, .16, 'ember')
    elif index == 687:  # threshold signers around a shared nonce core
        disc(O-.35*Z, .68, .58, 'ink')
        ring(O-.35*Z, .9, .05, 'gold')
        for i, p in enumerate(orbit(5, 1.45)):
            disc(p-.15*Z, .26, .72, 'jade' if i < 3 else 'ice')
            bar(p-.15*Z, O-.05*Z, .028, 'silver')
        ball(O+.3*Z, .2, 'ember')
    elif index == 688:  # Shamir nonce shares on a degree curve
        pts = np.array([(-1.7 + 3.4*t)*X + (.55 - .48*(2*t-1)**2)*Z for t in time])
        tube(pts, .052, 'gold')
        samples = ((-1.35, 'jade'), (-.65, 'ice'), (.05, 'lapis'), (.75, 'brass'), (1.45, 'jade'))
        for x, mat in samples:
            z = .55 - .48*(2*((x+1.7)/3.4)-1)**2
            ball(x*X + (z+.12)*Z, .15, mat)
            bar(x*X + .03*Z, x*X + (z+.02)*Z, .026, 'silver')
        box(O-.72*Z, (3.4, .72, .14), 'ink')
        ball(.35*X + 1.2*Z, .21, 'ember')
    elif index == 689:  # patch floor for pg 8.21.0
        for i in range(4):
            box((-.86 + .57*i)*X + .05*Z, (1.05, 1.4 - .18*i, .2), ('carbon', 'ink', 'jade', 'ice')[i])
        bar(-1.75*X+.32*Z, 1.75*X+.32*Z, .05, 'gold')
        disc(.98*X-.45*Z, .32, .8, 'brass')
        ball(.98*X+.02*Z, .15, 'ember')
    elif index == 690:  # prototype chain leading to a command gadget
        for i in range(3):
            disc((-1.2 + .95*i)*X - .05*Z, .42, .55, ('jade', 'ice', 'lapis')[i])
            bar((-1.2 + .95*i)*X + .38*Z, (-1.2 + .95*(i+1))*X - .35*Z, .034, 'silver')
        box(1.72*X - .05*Z, (.6, .7, .7), 'ink')
        ring(1.72*X - .05*Z, .58, .05, 'coral')
        ball(1.72*X + .48*Z, .18, 'ember')
        box(-1.05*X - .7*Z, (2.6, .8, .1), 'carbon')
    elif index == 691:  # session SET leaking tenant context across a pool
        bar(-1.9*X+.9*Z, 1.9*X+.9*Z, .055, 'silver')
        for i, x in enumerate((-.75, .05, .85)):
            disc(x*X+.35*Z, .36, .95, ('jade', 'lapis', 'coral')[i])
            bar(x*X+.82*Z, x*X+.9*Z, .032, 'silver')
        tube(np.array([-.75*X-.35*Z, .05*X-.55*Z, .85*X-.35*Z]), .04, 'ember')
        ball(1.5*X-.3*Z, .17, 'ember')
        box(O-1.05*Z, (3.6, .7, .12), 'ink')
    elif index == 692:  # dual-axis fail-closed fence for tenant and domain
        for i in range(5):
            bar((-.9 + .45*i)*X - .8*Z, (-.9 + .45*i)*X + .85*Z, .03, 'brass')
        for i in range(4):
            bar(-1.35*X + (.55*i - .8)*Y + .02*Z, 1.15*X + (.55*i - .8)*Y + .02*Z, .03, 'jade')
        box(1.55*X - .05*Z, (.42, 1.8, 1.8), 'ink')
        ball(1.55*X + 1.02*Z, .16, 'ember')
        ring(-1.42*X+.05*Z, .7, .05, 'gold', Y)
    elif index == 693:  # stacked statements escaping a read-only wrapper
        for i, (mat, z, w) in enumerate((('jade', .85, 1.5), ('ice', .37, 1.35), ('brass', -.11, 1.2), ('coral', -.59, 1.05))):
            box((-.15 + .09*i)*X + z*Z, (w, .68, .24), mat)
        ring(.18*X - .62*Z, .86, .05, 'silver', X)
        ball(-1.2*X - .75*Z, .2, 'ember')
        bar(-1.65*X+.05*Z, -1.7*X+1.45*Z, .045, 'gold')
    elif index == 694:  # SRV seedlist host compared before canonicalization
        disc(-1.25*X-.05*Z, .55, 1.55, 'ink')
        for i, (dz, mat) in enumerate(((.75, 'jade'), (0, 'ice'), (-.75, 'coral'))):
            disc(.25*X + dz*Y + .25*Z, .3, .6, mat)
            bar(-.7*X-.05*Z, .25*X + dz*Y+.25*Z, .03, 'silver')
        ball(1.5*X+.35*Z, .22, 'ember')
        tube(np.array([1.05*X-.65*Z, 1.3*X-.35*Z, 1.55*X-.72*Z]), .045, 'gold')
    elif index == 695:  # URL authority state and canonical host
        box(-1.1*X-.05*Z, (1.7, 1.1, .9), 'ink')
        bar(-.25*X-.05*Z, .65*X-.05*Z, .06, 'silver')
        disc(1.15*X-.1*Z, .58, .85, 'jade')
        ring(1.15*X+.34*Z, .58, .05, 'gold')
        for dz in (.55, 0, -.55):
            ball(.25*X + dz*Y+.3*Z, .12, 'brass')
        ball(1.15*X+.78*Z, .17, 'ember')
    elif index == 696:  # HTTP/2 stream reset interrupts an in-flight file read
        disc(-1.15*X-.1*Z, .62, 1.45, 'jade')
        for i in range(3):
            ring((-.4 + .28*i)*X + .12*i*Z, .78 - .12*i, .045, 'silver', X)
        box(1.15*X-.05*Z, (.72, .74, .74), 'ink')
        ball(1.15*X+.42*Z, .16, 'ember')
        tube(np.array([-.55*X+.62*Z, .2*X+.85*Z, .8*X+.3*Z]), .04, 'coral')
    elif index == 697:  # live PQ probe across hosts and endpoints
        ring(O+.05*Z, 1.35, .065, 'lapis', X, arc=(20, 340))
        disc(O-.55*Z, .48, .42, 'ink')
        ball(O+.08*Z, .24, 'jade')
        for s in symmetric:
            disc(s*1.02*X+.78*Z, .28, .5, 'ice')
            bar(s*1.02*X+.05*Z, s*1.02*X+.53*Z, .034, 'silver')
        ball(-.45*X-1.25*Z, .17, 'ember')
        tube(np.array([O+.32*Z, .65*X+.4*Z, 1.45*X-.15*Z]), .045, 'gold')
    elif index == 698:  # Gen 2 tag memory bank encoding an EPC
        box(O+.05*Z, (1.9, 1.15, .2), 'ink')
        for i in range(4):
            box((-.72 + .48*i)*X - .02*Y + .2*Z, (.36, .5, .16), ('jade', 'ice', 'brass', 'jade')[i])
        for s in symmetric:
            tube(np.array([s*.6*X+.05*Z, s*1.35*X+.55*Z, s*1.05*X+1.12*Z, s*.2*X+1.15*Z]), .045, 'gold')
        ball(O+1.12*Z, .19, 'ember')
    elif index == 699:  # URI chain from an EPC URN to a Digital Link web address
        for i, (mat, z) in enumerate((('ink', -.55), ('jade', -.15), ('ice', .25), ('gold', .65))):
            disc((-1.45 + .95*i)*X + z*Z, .34, .5, mat)
        for i in range(3):
            bar((-1.45 + .95*i)*X - .3*Z, (-1.45 + .95*(i+1))*X - .4*Z, .03, 'silver')
        ring(1.55*X + .65*Z, .52, .05, 'brass', X)
        ball(1.55*X + .65*Z, .2, 'ember')
    elif index == 700:  # bidirectional translator between URN and Digital Link
        disc(-1.25*X+.05*Z, .55, 1.25, 'lapis')
        disc(1.25*X+.05*Z, .55, 1.25, 'jade')
        for s in symmetric:
            bar(s*.4*X-.35*Z, s*1.0*X-.35*Z, .045, 'silver')
            ball(s*.95*X-.35*Z, .13, 'brass')
        tube(np.array([-.3*X+.5*Z, .3*X+.78*Z, .3*X+.5*Z]), .035, 'gold')
        ball(O-.78*Z, .17, 'ember')
    elif index == 701:  # verifiable credential envelope carrying traceability events
        box(O+.29*Z, (1.7, .42, 1.35), 'cream')
        box(O+.29*Z, (1.25, .18, .92), 'ink')
        for i, (dx, mat) in enumerate(((-.36, 'jade'), (0, 'ice'), (.36, 'brass'))):
            ball(dx*X - .3*Y + .3*Z, .13, mat)
        ring(O+.05*Z, 1.02, .055, 'gold', X)
        ball(1.18*X + .5*Z, .16, 'ember')
    elif index == 702:  # object URI and GLN replaced by hash URI and DID hashes
        for i in range(5):
            a = TAU * i / 5 + .3
            p = (1.2*cos(a))*X + (1.2*sin(a))*Y + .05*Z
            box(p, (.36, .36, .36), ('jade', 'ice', 'coral', 'brass', 'lapis')[i], angles=(0, 0, 25*i))
        ring(O+.05*Z, 1.62, .05, 'silver', Z)
        disc(O-.55*Z, .62, .28, 'ink')
        ball(O+.62*Z, .2, 'gold')
        bar(.05*X-.88*Z, 1.55*X-.88*Z, .035, 'gold')
    elif index == 703:  # event time and record time rails folded at an as_of cut
        for i, z in enumerate((.72, -.05)):
            bar(-1.65*X+z*Z, 1.65*X+z*Z, .055, 'jade' if i == 0 else 'ice')
        for i in range(4):
            x = -.95 + .62*i
            bar(x*X+.72*Z, x*X-.05*Z, .03, 'silver')
            ball(x*X+.72*Z, .1, 'brass')
        box(1.42*X-.05*Z, (.14, .9, 1.9), 'gold')
        disc(.15*X-.95*Z, .4, .28, 'ink')
        ball(.95*X-.95*Z, .16, 'ember')
    elif index == 704:  # salted commitments hide sensitive attributes off-chain
        box(-1.35*X-.05*Z, (.8, .95, 1.0), 'ink')
        ring(-1.35*X+.58*Z, .48, .045, 'silver', X)
        for mat, z in (('jade', -.55), ('ice', 0), ('lapis', .55)):
            disc(.15*X + z*Y + .05*Z, .26, .45, mat)
            bar(-.92*X-.05*Z, .15*X + z*Y+.05*Z, .03, 'gold')
        disc(1.3*X-.05*Z, .46, .75, 'coral')
        ball(1.3*X+.5*Z, .17, 'ember')
    elif index == 705:  # EPCIS 2.0 graph feeding a digital product passport
        for i, p in enumerate(orbit(5, 1.0)):
            disc(p+.1*Z, .26, .4, ('jade', 'ice', 'brass', 'lapis', 'jade')[i])
            bar(O+.1*Z, p+.1*Z, .026, 'silver')
        ball(O+.28*Z, .22, 'gold')
        box(1.72*X+.05*Z, (.55, .9, 1.15), 'ink')
        ring(1.72*X+.62*Z, .4, .04, 'coral')
        ball(1.72*X+1.12*Z, .14, 'ember')
    elif index == 706:  # mass balance scale reconciling two regulatory regimes
        bar(-1.35*X+.05*Z, 1.35*X+.05*Z, .055, 'gold')
        bar(O-1.25*Z, O+.95*Z, .06, 'brass')
        for s, mat in ((-1, 'jade'), (1, 'ice')):
            bar(s*1.25*X+.05*Z, s*1.25*X-.5*Z, .03, 'silver')
            disc(s*1.25*X-.68*Z, .42, .2, mat)
            for i in range(3):
                ball(s*(1.05 + .2*i)*X-.5*Z, .1, 'brass')
        ring(O-1.15*Z, .35, .04, 'coral', X)
        ball(O+1.1*Z, .18, 'ember')
    elif index == 707:  # flexible document schema kept on PostgreSQL JSONB
        box(-1.05*X-.1*Z, (1.25, 1.25, 1.55), 'jade')
        for dx, dz, mat in ((-.3, .45, 'ice'), (.05, -.1, 'brass'), (-.15, .05, 'cream')):
            box(-1.05*X+dx*X+dz*Z-.35*Z, (.55, .3, .38), mat)
        for i in range(3):
            disc(.15*X+(.9 - .65*i)*Y + .05*Z, .3, .45, ('lapis', 'jade', 'ice')[i])
            bar(-.4*X-.1*Z, .15*X+(.9 - .65*i)*Y+.05*Z, .028, 'silver')
        disc(1.35*X-.35*Z, .42, .95, 'ink')
        ball(1.35*X+.32*Z, .16, 'ember')
    elif index == 708:  # four vocabularies aligned into one DPP ring
        for i, mat in enumerate(('jade', 'ice', 'brass', 'lapis')):
            a = TAU * i / 4 + .4
            p = (1.35*cos(a))*X + (1.35*sin(a))*Y
            disc(p+.05*Z, .34, .55, mat)
            bar(p+.05*Z, O+.05*Z, .03, 'silver')
        ring(O+.05*Z, 1.7, .05, 'gold', Z)
        disc(O-.45*Z, .75, .26, 'ink')
        ball(O+.55*Z, .21, 'ember')
    elif index == 709:  # serialization engine on a packaging line
        bar(-1.8*X-.62*Z, 1.8*X-.62*Z, .05, 'silver')
        for i in range(5):
            x = -1.45 + .72*i
            box(x*X-.42*Z, (.46, .46, .3), ('jade', 'ice', 'brass', 'jade', 'lapis')[i])
            disc(x*X+.72*Z, .17, .2, 'ink')
        disc(1.65*X+.15*Z, .5, .95, 'ink')
        ring(1.65*X+.68*Z, .52, .05, 'gold', X)
        ball(-1.45*X+.95*Z, .16, 'ember')
    elif index == 710:  # eight vocabulary groups around the CBV core
        disc(O-.55*Z, .66, .34, 'ink')
        ring(O-.55*Z, .86, .045, 'gold')
        for i, p in enumerate(orbit(8, 1.45)):
            box(p+.05*Z, (.32, .32, .46), ('jade', 'ice', 'brass', 'lapis')[i % 4], angles=(0, 0, 22*i))
            bar(p+.28*Z, O-.4*Z, .022, 'silver')
        ball(O+.48*Z, .2, 'ember')
    elif index == 711:  # stacked archive editions of a standard
        for i in range(4):
            box(-1.0*X + .62*i*Z, (1.45 - .12*i, 1.2, .18), ('ink', 'jade', 'ice', 'brass')[i])
        bar(-1.6*X - .55*Z, 1.55*X - .55*Z, .05, 'silver')
        ring(1.65*X + .55*Z, .56, .045, 'gold', X)
        ball(1.65*X + .55*Z, .2, 'ember')
        disc(-1.35*X + .7*Z, .26, .38, 'coral')
    elif index == 712:  # context entries binding terms to web URIs
        ring(O+.05*Z, 1.35, .05, 'gold', Y)
        for p in orbit(6, 1.35, axis=Y):
            ball(p+.05*Z, .14, 'brass')
            bar(p+.05*Z, p*.55+.5*X+.05*Z, .028, 'silver')
        disc(.75*X-.35*Z, .5, .7, 'jade')
        for i in range(3):
            ball((.55 + .22*i)*X + .5*Z, .12, 'ice')
        ball(.75*X+.4*Z, .16, 'ember')
    elif index == 713:  # twin ontology rings pairing web URIs with URNs
        for s, mat in ((-1, 'jade'), (1, 'ice')):
            ring(s*.72*X-.05*Z, .72, .05, mat, X)
            ball(s*.72*X-.05*Z, .2, 'ink')
        for i in range(4):
            z = .45 - .3*i
            bar(-.72*X+z*Z, .72*X+z*Z, .028, 'silver')
            ball(-.72*X+z*Z, .09, 'brass')
            ball(.72*X+z*Z, .09, 'brass')
        disc(O+.95*Z, .32, .26, 'gold')
        ball(O+1.3*Z, .15, 'ember')
    elif index == 714:  # legal entity record and registration number
        box(O-.1*Z, (1.25, .9, 1.35), 'cream')
        disc(O-.1*Z+.32*Y, .34, .16, 'ink', X)
        for i in range(3):
            bar(-.55*X + (.5 - .35*i)*Z -.35*Y, .55*X + (.5 - .35*i)*Z -.35*Y, .026, 'silver')
        ring(O-.1*Z, 1.02, .055, 'gold')
        ball(1.1*X+.9*Z, .18, 'ember')
        disc(-1.18*X-.45*Z, .3, .5, 'jade')
    elif index == 715:  # pinned context stamp over the SEMIC release
        disc(O-.1*Z, .68, .26, 'bone')
        ring(O-.1*Z, .9, .05, 'brass', X)
        for i in range(4):
            box((-.9 + .6*i)*X-.1*Z+.55*Y, (.36, .22, .36), ('jade', 'ice', 'brass', 'lapis')[i])
        ball(.05*X+1.28*Z, .18, 'ember')
        bar(-1.45*X+.42*Y-.1*Z, 1.45*X+.42*Y-.1*Z, .04, 'silver')
    elif index == 716:  # prior CBV edition compared against the current one
        disc(-.9*X-.1*Z, .5, .95, 'brass')
        disc(.4*X-.1*Z, .55, 1.35, 'jade')
        disc(1.55*X-.1*Z, .55, 1.35, 'ice')
        ring(.98*X-.1*Z, .92, .045, 'gold', X)
        ball(.98*X+.62*Z, .17, 'ember')
        box(O-1.0*Z, (3.4, .8, .12), 'ink')
        bar(-.9*X+.55*Z, -.9*X+.75*Z, .03, 'coral')
    elif index == 717:  # compaction that cuts and drops text instead of rewriting it
        for i in range(4):
            box(-1.2*X + .55*i*Z, (2.15 - .34*i, 1.75 - .16*i, .22), ('jade', 'ice', 'brass', 'ink')[i])
        box(.95*X + .05*Z, (.1, 2.15, 1.85), 'gold')
        for i, mat in enumerate(('coral', 'rust', 'coral')):
            box((1.45 + .1*i)*X + (.9 - .55*i)*Z, (.3, .3, .3), mat, angles=(0, 0, 20*i))
        ball(1.5*X + .55*Z, .16, 'ember')
    elif index == 718:  # failures repaired one by one, rarely carried to new tasks
        for i, y in enumerate((-.9, -.3, .3, .9)):
            box(-1.05*X + y*Y + .05*Z, (.55, .34, .42), 'coral' if i % 3 else 'brass')
        box(.05*X + .05*Z, (.12, 2.25, 1.55), 'silver')
        for y in (-.75, 0, .75):
            disc(1.15*X + y*Y + .05*Z, .3, .46, 'jade')
            bar(1.15*X + y*Y + .05*Z, .4*X + y*Y + .05*Z, .026, 'silver')
        bar(.1*X + .05*Z, 1.1*X + .05*Z, .05, 'gold')
        ball(1.15*X + .62*Z, .17, 'ember')
    elif index == 719:  # spectroscopic binary candidates produced by callable tools
        disc(O - .35*Z, .44, .55, 'ink')
        ring(O - .35*Z, .98, .045, 'silver', Z)
        for i, mat in enumerate(('jade', 'ice')):
            ball(orbit(2, .98, offset=pi*i)[0] - .05*Z, .28, mat)
        for i in range(4):
            bar((.45 + .3*i)*X - .95*Z, (.45 + .3*i)*X - .35*Z, .022, 'brass')
        tube(np.array([1.5*X + .55*Z, 1.0*X + .92*Z, .55*X + .55*Z]), .035, 'gold')
        ball(O + .78*Z, .18, 'ember')
    elif index == 720:  # corrected experience weighed against the pre-fix run
        bar(O - 1.1*Z, O + .95*Z, .055, 'silver')
        for s, mat in ((-1, 'jade'), (1, 'ice')):
            bar(s*.98*X + .78*Z, s*.98*X - .08*Z, .028, 'brass')
            disc(s*.98*X - .24*Z, .38, .18, mat)
            ball(s*.98*X + .16*Z, .12, 'cream')
        for i in range(3):
            ball((-.34 + .34*i)*X + 1.16*Z, .1, 'gold')
        ring(O + .45*Z, .42, .04, 'coral', X)
        ball(O + 1.16*Z, .17, 'ember')
    elif index == 721:  # keep or drop chosen per calibration interval
        disc(-1.2*X - .1*Z, .52, 1.15, 'jade')
        disc(1.2*X - .1*Z, .52, 1.15, 'ink', hole=.3)
        box(O + .15*Z, (.14, .92, .95), 'silver', angles=(0, 0, 18))
        ring(O + .15*Z, .74, .05, 'gold', Y)
        for i in range(4):
            ball((-1.42 + .2*i)*X + .78*Z, .1, 'brass')
        bar(1.2*X + .55*Z, .58*X + .95*Z, .03, 'coral')
        ball(.16*X + 1.05*Z, .17, 'ember')
    elif index == 722:  # write-time screening crossed by a flood of poisoned entries
        for z in (-.62, 0, .62):
            bar(-1.45*X + z*Z - .95*Y, -1.45*X + z*Z + .95*Y, .02, 'silver')
        for y in (-.62, 0, .62):
            bar(-1.45*X + y*Y - .72*Z, -1.45*X + y*Y + .72*Z, .02, 'silver')
        for i in range(5):
            ball((-1.05 + .29*i)*X + (.55 - .28*i)*Y + (.75 - .32*i)*Z, .11, 'coral' if i % 2 else 'rust')
        disc(1.05*X - .15*Z, .62, .8, 'jade')
        ring(1.05*X - .15*Z, .8, .05, 'gold', Z)
        ball(1.05*X + .55*Z, .18, 'ember')
    elif index == 723:  # untrusted origin held under a provenance ceiling
        box(O + 1.05*Z, (2.6, 2.0, .16), 'gold')
        box(O - .9*Z, (2.3, 1.7, .18), 'ink')
        for i in range(4):
            box((-.75 + .5*i)*X + .35*Z, (.34, .42, .95 - .14*i), ('jade', 'ice', 'brass', 'lapis')[i])
        for s in symmetric:
            bar(s*1.15*X - .9*Z, s*1.15*X + 1.05*Z, .03, 'silver')
        ball(1.35*X - .9*Z, .16, 'ember')
    elif index == 724:  # a capability tag travelling beside the value
        box(-1.0*X - .1*Z, (1.0, 1.0, 1.0), 'jade', angles=(0, 0, 20))
        ring(-1.0*X + .62*Z, .52, .045, 'silver', Z)
        tube(np.array([-.3*X + .75*Z, .45*X + 1.15*Z, 1.2*X + .7*Z]), .03, 'gold')
        box(.95*X + .45*Z, (.62, .42, .1), 'cream', angles=(0, 25, 0))
        for i in range(3):
            ball((-.45 + .38*i)*X + (1.2 - .05*i)*Z, .09, 'brass')
        ball(1.25*X + .72*Z, .16, 'ember')
    elif index == 725:  # a killed process whose partial output was read as confirmed
        disc(-1.15*X - .55*Z, .62, .35, 'ink')
        box(-1.15*X + .35*Z, (.65, .65, 1.5), 'jade')
        box(-1.15*X + 1.25*Z, (.5, .5, .18), 'brass', angles=(0, 0, 14))
        for i in range(3):
            box((-.55 + .5*i)*X + (1.55 - .14*i)*Z, (.22, .22, .22), 'coral', angles=(18*i, 0, 0))
        bar(.05*X - .7*Z, 1.5*X - .7*Z, .03, 'silver')
        ring(.55*X + .55*Z, .5, .04, 'gold', X)
        ball(.55*X + .55*Z, .18, 'ember')
    elif index == 726:  # handoff generations with a broken original record
        for i in range(4):
            disc((-1.5 + .95*i)*X + .05*Z, .34, .5, ('jade', 'ice', 'brass', 'lapis')[i])
            if i < 3:
                bar((-1.5 + .95*i + .36)*X + .05*Z, (-1.5 + .95*(i + 1) - .36)*X + .05*Z, .032, 'silver')
        ring(1.35*X + .05*Z, .5, .04, 'coral', Z)
        bar(-1.12*X - .8*Z, 1.35*X - .8*Z, .028, 'gold')
        for i in range(3):
            ball((-.4 + .4*i)*X - .8*Z, .09, 'brass')
        ball(O + .85*Z, .18, 'ember')
    elif index == 727:  # RML mappings materializing one graph from three source shapes
        for mat, z in (('jade', -.7), ('ice', 0), ('brass', .7)):
            box(-1.45*X + z*Z, (.5, .75, .4), mat)
            bar(-1.15*X + z*Z, -.25*X + z*.4*Z, .028, 'silver')
        for i, p in enumerate(orbit(4, .8, axis=X)):
            ball(p + .45*X, .16, ('jade', 'ice', 'brass', 'lapis')[i])
            bar(.45*X, p + .45*X, .022, 'silver')
        disc(1.35*X + .05*Z, .34, .55, 'ink')
        ring(1.35*X + .55*Z, .36, .04, 'gold', X)
        ball(1.35*X + .9*Z, .16, 'ember')
    elif index == 728:  # a data contract document checked by an external lint
        box(-.9*X - .45*Z, (1.5, 2.0, .2), 'cream')
        for i, mat in enumerate(('jade', 'ice', 'brass', 'lapis')):
            box(-.9*X + (.62 - .38*i)*Y - .26*Z, (.95, .16, .06), mat)
        for i in range(3):
            box(-.9*X + (-.75 + .1*i)*Y - .26*Z, (.5, .05, .05), 'ink')
        disc(1.0*X + .15*Z, .5, .3, 'gold')
        ring(1.0*X + .35*Z, .38, .045, 'coral', Z)
        ball(1.0*X + .75*Z, .16, 'ember')
    elif index == 729:  # three-way offline verifier and closed boundary enclave
        box(O - .55*Z, (2.2, 1.65, .24), 'ink')
        ring(O + .12*Z, .88, .055, 'silver', Z)
        disc(-.95*X + .15*Z, .34, .32, 'jade')
        box(O + .18*Z, (.44, .44, .44), 'coral', angles=(0, 0, 22))
        ring(.95*X + .15*Z, .32, .055, 'brass', Y)
        for x in (-.95, 0.0, .95):
            bar(x*X - .42*Z, x*X + .15*Z, .03, 'gold')
        ball(O + .88*Z, .18, 'ember')
    elif index == 730:  # three read-only layers guarding a database drum
        disc(O - .9*Z, .95, .45, 'ink')
        ring(O - .62*Z, .72, .05, 'gold', Z)
        for i, mat in enumerate(('jade', 'ice', 'brass')):
            box((i - 1)*1.35*X + .15*Z + .34*i*Z, (.55, 1.55 - .18*i, .14), mat)
        box(.45*X - .55*Z, (.5, .5, .5), 'coral', angles=(0, 0, 18))
        ball(-1.3*X + .75*Z, .16, 'ember')
        bar(O + .55*Z, O + 1.15*Z, .03, 'silver')
    elif index == 731:  # nine verdict grades around a default-deny gate
        disc(O, .7, .3, 'ink')
        ring(O, 1.08, .055, 'silver', Z)
        for i, p in enumerate(orbit(9, 1.08)):
            mat = ('jade', 'ice', 'brass', 'coral', 'ink', 'lapis', 'rose', 'rust', 'violet')[i]
            ball(p + .06*Z, .17, mat)
            bar(p, p + .28*Z, .018, 'silver')
        box(O + .22*Z, (.9, .14, 1.1), 'gold')
        ball(O + 1.22*Z, .16, 'ember')
    elif index == 732:  # NTT, CRT and fault-detection axes around one core
        disc(O, .52, .6, 'ink')
        tube(spiral(2.5, .78, 1.55, Z), .05, 'brass')
        ring(O, 1.06, .055, 'jade', X)
        ring(O, 1.06, .055, 'silver', Y)
        bar(-1.5*X, 1.5*X, .035, 'silver')
        for s in symmetric:
            ball(s*1.32*X + .35*Z, .11, 'coral')
        ball(.7*X + .5*Y + .95*Z, .16, 'ember')
    elif index == 733:  # a pure-JS PQC baseline cube under a version ring
        disc(O - .95*Z, .95, .35, 'lapis')
        box(O - .2*Z, (.95, .95, .95), 'ice', angles=(0, 0, 20))
        ring(O + .55*Z, .78, .055, 'gold', Z)
        for i in range(3):
            box((-1.35 + .18*i)*X + .2*Z, (.22, .32, .8 - .12*i), 'coral', angles=(0, 0, 12))
        bar(.75*X - .5*Z, .75*X + .75*Z, .03, 'silver')
        ball(.75*X + .95*Z, .16, 'ember')
    elif index == 734:  # three implementations aligned on pinned ACVP vectors
        bar(-1.9*X - .55*Z, 1.9*X - .55*Z, .045, 'silver')
        for i, mat in enumerate(('jade', 'ice', 'brass')):
            p = (-1.2 + 1.2*i)*X - .55*Z
            disc(p, .34, .95, mat)
            ball(p + .48*Z, .09, 'cream')
        box(O + 1.1*Z, (3.6, .95, .15), 'gold')
        for i in range(4):
            bar((-1.5 + 1.0*i)*X + .55*Z, (-1.5 + 1.0*i)*X + 1.0*Z, .02, 'silver')
        ball(1.55*X + 1.15*Z, .15, 'ember')
    elif index == 735:  # sealed reproducibility artifact holding pinned vector cards
        box(-.5*X - .55*Z, (2.0, 1.45, .9), 'bone')
        box(-.5*X - .55*Z, (2.12, .22, 1.02), 'silver')
        for i, mat in enumerate(('jade', 'ice', 'brass')):
            box(-.5*X + (.4 - .4*i)*Y - .04*Z, (1.0, .26, .08), mat)
        disc(1.2*X + .25*Z, .42, .16, 'jade')
        ring(1.2*X + .42*Z, .32, .04, 'gold', Z)
        ball(1.2*X + .78*Z, .15, 'ember')
    elif index == 736:  # a stale policy cache reused after a role swap
        disc(-1.25*X - .15*Z, .62, 1.1, 'jade')
        disc(1.25*X - .15*Z, .62, 1.1, 'coral')
        disc(O + .55*Z, .5, .28, 'ink')
        ring(O + .55*Z, .66, .05, 'gold', X)
        tube(np.array([-1.25*X + .48*Z, -1.25*X + 1.15*Z, O + 1.32*Z, 1.25*X + 1.15*Z, 1.25*X + .48*Z]), .035, 'silver')
        ball(.55*X - .55*Z, .14, 'ember')
    elif index == 737:  # six patch slabs stacked for the August minor release
        box(O - .85*Z, (2.7, 1.75, .22), 'ink')
        for i in range(6):
            col, row = i % 3, i // 3
            p = (-.8 + .8*col)*X + (.42 - .84*row)*Y + (-.18 + .46*row)*Z
            box(p, (.62, .58, .26), ('jade', 'ice', 'silver')[col])
        ring(1.55*X + .3*Z, .46, .05, 'gold', Y)
        ball(1.55*X + .55*Z, .15, 'ember')
    elif index == 738:  # a restrictive policy plate lifted from non-owned tables
        for i, mat in enumerate(('jade', 'ice', 'brass')):
            disc((i - 1)*.8*X - .55*Z, .36, .75, mat)
        box(O + .55*Z, (1.7, 1.25, .14), 'jade', angles=(0, 0, 12))
        ring(.35*X + 1.05*Z, .48, .05, 'gold', X)
        tube(np.array([1.2*X + .85*Z, 1.62*X + .75*Z, 1.7*X + .25*Z]), .04, 'brass')
        ring(-1.1*X + .55*Y + .25*Z, .3, .045, 'coral', Z, (20, 250))
        ball(-1.25*X + .75*Z, .15, 'ember')
    elif index == 739:  # an upsert path piercing a view WHERE bar
        disc(-.65*X - .85*Z, .55, .4, 'ink')
        box(-.65*X + .1*Z, (1.95, .16, 1.55), 'ice', angles=(0, 20, 0))
        bar(-1.25*X + .35*Z, 1.25*X - .05*Z, .045, 'gold')
        tube(np.array([-.65*X - .65*Z, -.4*X - .1*Z, .15*X + .45*Z, .55*X + 1.1*Z]), .07, 'coral')
        ring(.55*X + 1.1*Z, .32, .04, 'coral', Z)
        ball(.55*X + 1.1*Z, .17, 'ember')
        ball(-1.45*X + .55*Z, .15, 'cream')
    elif index == 740:  # a tar restore.sql sheet fed into a psql slit
        disc(-1.15*X - .35*Z, .72, 1.15, 'brass', X)
        box(-.15*X + .15*Z, (1.05, 1.3, .1), 'cream', angles=(0, 28, 0))
        for i in range(3):
            box(-.1*X + (.25 - .2*i)*Y + .2*Z, (.65, .06, .03), 'ink', angles=(0, 28, 0))
        box(1.25*X - .75*Z, (.9, .9, .2), 'ink')
        bar(1.25*X - .1*Z, 1.25*X - .62*Z, .16, 'carbon')
        bar(.95*X + .7*Z, .95*X + .95*Z, .035, 'silver')
        bar(1.55*X + .7*Z, 1.55*X + .95*Z, .035, 'silver')
        ball(1.25*X + .9*Z, .16, 'ember')
    elif index == 741:  # four patch tiles on a November release plate with an EOL bar
        box(O + .95*Z, (2.2, 1.9, .14), 'silver')
        ring(O + 1.05*Z, .55, .055, 'brass', Z)
        for i in range(4):
            box((-.75 + .5*i)*X - 1.05*Z + .05*Z, (.38, .46, .32), ('jade', 'ice', 'jade', 'ice')[i])
        box(O - 1.3*Z, (2.4, 1.5, .16), 'ink')
        bar(-1.4*X + 1.0*Z, 1.4*X + 1.0*Z, .04, 'coral')
        bar(.95*X - 1.1*Z, .95*X - .35*Z, .03, 'gold')
        ball(-1.2*X + 1.55*Z, .16, 'ember')
    elif index == 742:  # a univariate time-series benchmark with one flagged outlier
        box(O - .95*Z, (3.4, 1.3, .16), 'ink')
        bar(-1.65*X - .55*Z, 1.65*X - .55*Z, .045, 'silver')
        for i, (x, z) in enumerate(zip((-1.5, -1.0, -.5, 0.0, .5, 1.0, 1.5),
                                       (.28, .46, .34, .92, .38, .56, .30))):
            mat = ('jade', 'ice', 'brass', 'jade', 'ice', 'brass', 'jade')[i]
            bar(x*X - .55*Z, x*X + (z - .55)*Z, .026, 'silver')
            ball(x*X + (z - .55)*Z, .16, 'coral' if i == 3 else mat)
        ring(.0*X + .4*Z, .4, .05, 'gold', Y)
        ball(-1.4*X + 1.05*Z, .16, 'ember')
    elif index == 743:  # a public benchmark repository rack of labeled series strips
        box(.05*X + .9*Z, (2.9, .18, 1.75), 'bone')
        for i, (mat, h) in enumerate(zip(('jade', 'ice', 'brass', 'jade'), (.55, 1.15, .8, .42))):
            box((-1.05 + .7*i)*X + (.9 - .95 + h/2)*Z - .16*Y, (.32, .12, h), mat)
        ball(-.35*X + 1.62*Z - .22*Y, .15, 'coral')
        bar(-1.55*X - .12*Z - .15*Y, 1.55*X - .12*Z - .15*Y, .045, 'silver')
        ring(1.98*X + .35*Z - .12*Y, .33, .05, 'gold', Y)
        ball(-1.78*X + .98*Z - .08*Y, .16, 'ember')
    elif index == 744:  # overlapping predicted and true ranges under a precision ring
        bar(-1.75*X - .62*Z, 1.75*X - .62*Z, .045, 'silver')
        bar(-1.45*X + .08*Y + .06*Z, .25*X + .08*Y + .06*Z, .18, 'jade')
        bar(-.3*X - .28*Y + .5*Z, 1.4*X - .28*Y + .5*Z, .18, 'coral')
        ring(-.02*X - .1*Y + .28*Z, .6, .055, 'gold', Y)
        bar(.55*X - .55*Z, .55*X + 1.02*Z, .03, 'brass')
        ball(-1.58*X + .08*Y + .08*Z, .12, 'cream')
        ball(1.52*X - .28*Y + .5*Z, .12, 'cream')
        ball(-1.48*X + 1.05*Z, .16, 'ember')
    elif index == 745:  # three-way decision triad around a 2-of-3 consensus ring
        disc(O - .55*Z, 1.48, .22, 'ink')
        ring(O + .22*Z, 1.18, .055, 'gold')
        for p, mat, h in zip(orbit(3, 1.08, offset=pi/6), ('jade', 'ice', 'brass'), (.95, .72, 1.12)):
            bar(p - .44*Z, p + (h - .44)*Z, .06, 'silver')
            disc(p + (h - .44)*Z, .36, .34, mat, hole=.16)
            bar(p + (h - .44)*Z, .62*Z, .04, 'gold' if mat != 'ice' else 'silver')
        ball(.68*Z, .3, 'cream')
        ring(.68*Z, .44, .035, 'coral', X)
        ball(-1.62*X + .96*Z, .16, 'ember')
    elif index == 746:  # Felis paper: one key reaches two measurements and their metadata
        disc(-.92*Z, 1.61, .18, 'ink')
        ring(-.8*Z, 1.43, .036, 'brass')
        bar(-1.08*X, 1.08*X, .066, 'gold')
        for x, mat, h in [(-1.06, 'jade', .55), (0, 'cream', 1.04), (1.06, 'lapis', .55)]:
            bar(x*X-.83*Z, x*X+h*Z, .058, 'silver')
            box(x*X+h*Z, (.72, .44, .62), mat)
            disc(x*X+h*Z-.24*Y, .12, .065, 'gold', Y)
        ring(1.05*Z, .62, .04, 'mint', Y)
        ball(O, .16, 'coral')
    elif index == 747:  # FITS: a missing section at the interface between file layers
        for i, mat in enumerate(('ink', 'jade', 'cream')):
            p = .56*(i-1)*Z
            box(p, (2.6, 1.94, .21), mat)
            for j in range(4):
                box(p + (-.81+.54*j)*X-.98*Y, (.27, .08, .11), 'gold', edge=.02)
        for k in range(3):
            box(-.68*X+(-.49+.48*k)*Y+.69*Z, (.76, .16, .09), 'lapis', edge=.02)
        ring(.61*X+.69*Z, .46, .05, 'coral', Z, arc=(16, 310))
        bar(.61*X+.69*Z, .61*X+1.33*Z, .023, 'silver')
        ball(.61*X+1.34*Z, .17, 'ember')
    elif index == 748:  # Gaia: two independent views of one sky
        disc(O, 1.67, .16, 'lapis', Y)
        ring(-.12*Y, 1.61, .045, 'gold', Y)
        for k, p in enumerate(orbit(11, 1.21, Y, .17)):
            ball(p*(1 if k % 3 else .6)-.14*Y, .082 if k % 2 else .048, 'star')
        for sign, mat in [(-1, 'ice'), (1, 'jade')]:
            ring(.48*sign*X-.4*Y, .87, .065, mat, Y)
            bar(1.13*sign*X-.4*Y-.59*Z, 1.72*sign*X-.4*Y-1.14*Z, .096, 'brass')
        ball(-.5*Y, .16, 'cream')
        ring(-.5*Y, .31, .03, 'coral', Y)
    elif index == 749:  # DANTE: a frozen waveform and its recorded identity
        box(-.36*Z, (3.76, 1.08, .22), 'ink')
        for k, mat in enumerate(('silver', 'jade', 'brass', 'ice', 'coral')):
            p = (-1.41+.705*k)*X
            box(p, (.52, .75, .45), mat)
            disc(p-.394*Y, .095, .06, 'cream', Y, hole=.041)
        tube([3.4*(t-.5)*X+(.94+(.09+.49*t)*sin(TAU*(1.5*t+2*t*t)))*Z
              for t in np.linspace(0, 1, 360)], .043, 'gold', segments=18, normal=Y)
        ball(1.7*X+.94*Z, .12, 'ember')
        bar(-1.7*X+.94*Z, -1.7*X-.3*Z, .026, 'silver')
    elif index == 750:  # crowded-field assignment: two plausible matches to one object
        for sign, mat in [(-1, 'jade'), (1, 'lapis')]:
            bar(1.41*sign*X-1.18*Z, 1.41*sign*X+1.18*Z, .055, 'ink')
            for h in (-1, 0, 1):
                ball(1.41*sign*X+h*Z, .205, mat)
        for i, j, mat in [(-1, -1, 'gold'), (0, 0, 'silver'), (1, 0, 'coral'), (1, 1, 'gold')]:
            bar(-1.41*X+i*Z, 1.41*X+j*Z, .048, mat)
        ring(1.41*X, .36, .053, 'ember', Y)
    elif index == 751:  # Faro: three visit measurements under a shared aperture
        disc(-.53*Z, 1.42, .32, 'ink')
        for p, mat, h in zip(orbit(3, .78, offset=-1.77), ('jade', 'gold', 'ice'), (.44, .87, 1.21)):
            disc(p+(.5*h-.37)*Z, .35, h, mat)
            disc(p+(h-.35)*Z, .24, .09, 'silver', hole=.14)
            ball(p+(h-.31)*Z, .11, 'star')
        ring(1.31*Z, 1.37, .078, 'brass')
        ticks(1.31*Z, 1.4, 30, depth=.145, mat='cream')
        bar(-1.37*X-.5*Z, -1.37*X+1.31*Z, .05, 'silver')
    elif index == 752:  # Felis library: structured comparison of column definitions
        for s, mat in [(-1, 'jade'), (1, 'lapis')]:
            p = 1.02*s*X
            box(p, (1.51, .26, 2.2), mat)
            for i, length in enumerate((.91, .56, .77, .91)):
                diff = s == 1 and i == 1
                box(p-.16*Y+(.72-.47*i)*Z, (1.11 if diff else length, .09, .154),
                    'coral' if diff else 'bone', edge=.034)
        ring(1.02*X-.3*Y+.25*Z, .41, .041, 'gold', Y)
        for h in (-.88, .88):
            bar(-.3*X+h*Z, .3*X+h*Z, .055, 'silver')
    elif index == 753:  # Faro pipelines: focal plane with a single flagged sensor
        disc(O, 1.73, .24, 'ink')
        for i in range(-2, 3):
            for j in range(-2, 3):
                if abs(i)+abs(j) > 3:
                    continue
                p = .54*i*X+.54*j*Y
                flagged = (i, j) == (1, -1)
                mat = 'coral' if flagged else ('jade' if (i+j)%2 else 'ice')
                box(p+(.55 if flagged else .25)*Z, (.46, .46, .25), mat)
        ring(.54*X-.54*Y+.84*Z, .39, .038, 'gold')
        ring(.22*Z, 1.63, .037, 'brass')
    elif index == 754:  # pandas: two key columns slide into a joined table
        for s, mat in [(-1, 'jade'), (1, 'ice')]:
            for h in range(3):
                p = 1.25*s*X + (.69-.63*h)*Z
                box(p, (1.15, .53, .43), mat)
                box(p-.36*s*X-.278*Y, (.25, .05, .29), 'cream', edge=.02)
                bar(p-.58*s*X, .31*s*X+(.69-.63*h)*Z, .032, 'silver')
        for h in range(3):
            disc((.69-.63*h)*Z, .29, .6, 'brass', Y, hole=.13)
        bar(-1.82*X-1.07*Z, 1.82*X-1.07*Z, .065, 'ink')
        ball(-.36*Y+.06*Z, .14, 'mint')
    elif index == 755:  # Argo: a rollout stops at an inconclusive measurement
        for i, mat in enumerate(('jade', 'jade', 'brass', 'silver')):
            p = (-1.44+.96*i)*X+(-.81+.54*i)*Z
            box(p, (.91, 1.05, .29), mat)
            if i == 2:
                for s in (-1, 1):
                    box(p+.14*s*X+.57*Z, (.155, .26, .54), 'gold', edge=.035)
                ring(p+.57*Z, .54, .044, 'coral', Y)
            elif i < 2:
                ball(p+.33*Z, .18, 'mint')
            else:
                ring(p+.24*Z, .21, .04, 'cream')
        bar(-1.87*X-1.12*Z+.32*Y, 1.78*X+.9*Z+.32*Y, .064, 'ink')
    elif index == 756:  # MCP: two protocol eras share one read-only doorway
        box(-.85*X-.55*Z, (1.25, 1.5, .22), 'ink')
        box(.85*X-.55*Z, (1.25, 1.5, .22), 'lapis')
        ring(-.85*X+.35*Z, .42, .045, 'silver', Y)
        ring(.85*X+.35*Z, .42, .045, 'gold', Y)
        for x in (-.85, .85):
            bar(x*X-.42*Z, x*X+.35*Z, .03, 'brass')
        ball(O+.95*Z, .17, 'mint')
        bar(-.85*X+.35*Z, .85*X+.35*Z, .028, 'silver')
    elif index == 757:  # ASI06: a poisoned note is quarantined outside the ring
        ring(O+.1*Z, 1.05, .05, 'jade', Z)
        disc(O-.55*Z, .8, .3, 'ink')
        for i, p in enumerate(orbit(6, .62)):
            ball(p+.05*Z, .15, ('ice', 'brass', 'cream')[i % 3])
        box(1.55*X+.35*Z, (.55, .75, .16), 'coral', angles=(0, 0, 24))
        ring(1.55*X+.35*Z, .52, .04, 'gold', Y)
        ball(O+.95*Z, .16, 'ember')
    elif index == 758:  # MinHash/LSH: banded signatures sort near-duplicates
        for i in range(4):
            box((i-1.5)*.82*X-.75*Z, (.62, 1.15, .18), ('jade', 'ice', 'lapis', 'violet')[i])
            for j in range(3):
                ball((i-1.5)*.82*X+(.25-.5*j)*Z, .11, 'cream')
        ring(-.41*X+.62*Z, .55, .04, 'gold', Y)
        ring(.41*X+.62*Z, .55, .04, 'coral', Y)
        bar(-1.23*X-.1*Z, 1.23*X-.1*Z, .03, 'silver')
    elif index == 759:  # dedup-first consolidation: duplicates fold into one stack
        for i, mat in enumerate(('ice', 'jade', 'brass', 'coral')):
            box((-1.35+.45*i)*X+(-.7+.28*i)*Z, (.95, 1.25, .14), mat, angles=(0, 0, -18+12*i))
        box(1.05*X+.25*Z, (1.0, 1.3, .3), 'cream')
        ring(1.05*X+.25*Z, .68, .045, 'gold', Y)
        ball(1.05*X+1.05*Z, .16, 'mint')
        bar(-.2*X-.1*Z, .55*X+.1*Z, .032, 'silver')
    elif index == 760:  # MAC: a merge threshold weighed against an error budget
        bar(O-.85*Z, O+.75*Z, .05, 'brass')
        bar(-1.35*X+.75*Z, 1.35*X+.75*Z, .04, 'silver')
        disc(-1.35*X+.35*Z, .5, .12, 'jade')
        disc(1.35*X+.45*Z, .5, .12, 'coral')
        for x in (-1.35, 1.35):
            bar(x*X+.75*Z, x*X+.42*Z, .025, 'gold')
        ball(-1.35*X+.62*Z, .15, 'mint')
        box(1.35*X+.72*Z, (.34, .34, .34), 'ink', angles=(0, 0, 20))
        ring(O+1.15*Z, .34, .04, 'gold', Z)
    elif index == 761:  # via-align: a visibly skipped input between otherwise aligned rows
        for h in (-.56, .56):
            box(.14*Y+h*Z, (3.98, .27, .88), 'ink', edge=.105)
            for x in (-1.82, 1.82):
                disc(x*X-.04*Y+h*Z, .068, .12, 'brass', Y)
        for i, mat in enumerate(('ice', 'jade', 'cream', 'lapis', 'jade')):
            p = (i-2)*.69*X
            for h in (-.56, .56):
                q = p-.14*Y+h*Z
                if h < 0 and i == 2:
                    ring(q, .302, .041, 'coral', Y)
                    ball(q-.04*Y, .105, 'ember')
                else:
                    box(q, (.54, .36, .62), mat, edge=.078)
                    box(q-.19*Y, (.26, .036, .078), 'gold' if i == 2 else 'bone', edge=.015)
            if i != 2:
                bar(p-.028*Y-.25*Z, p-.028*Y+.25*Z, .044, 'silver')
        for s in (-1, 1):
            x = s*1.83*X
            bar(x+.16*Y-.87*Z, x+.16*Y+.87*Z, .086, 'brass')
        bar(-1.28*X-1.19*Z, 1.28*X-1.19*Z, .052, 'gold')
    elif index == 762:  # Hydra paper: group-mean relative reward across receipt drums under a gate
        disc(O-.95*Z, 1.78, .22, 'ink')
        for x, h, mat in ((-1.05, .52, 'jade'), (0, 1.12, 'ice'), (1.05, .82, 'brass')):
            disc(x*X+(-.84+h/2)*Z, .27, h, mat)
            ring(x*X+(-.84+h+.045)*Z, .26, .03, 'gold' if x == 0 else 'silver', Z)
        ring(.12*Y+.08*Z, 1.16, .05, 'gold', Y)
        bar(-.5*X+.34*Z, .5*X+.34*Z, .034, 'silver')
        disc(.43*Z, .18, .12, 'brass')
        ring(.43*Z, .26, .03, 'coral', Z)
        bar(.02*X+.56*Z, .02*X+1.16*Z, .028, 'silver')
        ring(1.42*Z, .3, .042, 'gold', Y)
        ball(1.42*Z, .12, 'mint')
        bar(-1.72*X-.84*Z, -1.72*X-.32*Z, .03, 'silver')
        ring(-1.72*X-.32*Z, .24, .04, 'coral', Y)
        disc(-1.72*X-.32*Z, .11, .1, 'ink', Y)
        ball(-1.55*X+.95*Z, .15, 'ember')
    elif index == 763:  # Hydra repo: step-budget milestone posts below a force-answer bar
        box(O-.95*Z, (3.55, 1.0, .16), 'ink')
        bar(-1.62*X-.52*Z, 1.62*X-.52*Z, .04, 'silver')
        for x, h, mat in zip((-1.2, -.4, .4, 1.2), (.36, .64, .9, 1.16), ('jade', 'ice', 'lapis', 'brass')):
            bar(x*X-.87*Z, x*X+(-.87+h)*Z, .036, 'silver')
            disc(x*X+(-.87+h+.1)*Z, .14, .1, mat)
        bar(-1.68*X+.42*Z, 1.68*X+.42*Z, .052, 'gold')
        ring(.42*Z, .3, .036, 'coral', Y)
        for x, mat in ((-1.05, 'ice'), (-.35, 'jade'), (.35, 'cream')):
            box(x*X-.78*Z-.42*Y, (.44, .24, .18), mat)
        ball(1.65*X+.92*Z, .16, 'ember')
    elif index == 764:  # PurRDF: expression tiles evaluated through a rule gate
        box(O-.95*Z, (3.55, 1.0, .16), 'ink')
        for x, mat in zip((-1.35, -.45, .45), ('jade', 'ice', 'cream')):
            box(x*X-.45*Z, (.62, .3, .62), mat, edge=.08)
            bar(x*X-.1*Z, x*X+.35*Z, .04, 'silver')
        ring(1.35*X+.45*Z, .42, .05, 'gold', Y)
        ball(1.35*X+.45*Z, .16, 'mint')
        bar(-1.35*X+.35*Z, 1.35*X+.45*Z, .04, 'brass')
        ring(-.45*X+.72*Z, .24, .04, 'coral', Y)
        ball(1.62*X-.62*Z, .13, 'ember')
    elif index == 765:  # RML vocabulary: mapping bridges from rows to a triple term
        for h in (-.62, .62):
            box(h*Z, (3.7, .24, .7), 'ink', edge=.09)
        for i, mat in enumerate(('jade', 'ice', 'lapis')):
            x = (i-1)*1.05*X
            box(x-.62*Z, (.6, .34, .5), mat, edge=.07)
            bar(x-.32*Z, x+.32*Z, .045, 'silver')
            box(x+.62*Z, (.6, .34, .5), mat, edge=.07)
        ring(1.35*X+1.08*Z, .3, .04, 'gold', Y)
        ball(1.35*X+1.08*Z, .12, 'mint')
        bar(1.35*X+.78*Z, 1.35*X+1.08*Z, .035, 'silver')
        ball(-1.62*X-.95*Z, .13, 'ember')
    elif index == 766:  # proactive agent discussion: a bell held silent behind a cooldown ring
        box(O-.95*Z, (3.55, 1.0, .16), 'ink')
        disc(-.85*X-.25*Z, .62, .5, 'brass')
        ball(-.85*X+.18*Z, .2, 'gold')
        ring(.55*X+.25*Z, .55, .05, 'coral', Y)
        bar(.55*X-.3*Z, .55*X+.25*Z, .04, 'silver')
        for x, mat in zip((1.15, 1.5), ('jade', 'ice')):
            box(x*X-.62*Z, (.3, .26, .42), mat, edge=.06)
        ball(1.62*X+.72*Z, .13, 'ember')
    elif index == 767:  # FATT Chance: one standalone pillar against a paired hybrid span
        box(O-.95*Z, (3.55, 1.0, .16), 'ink')
        disc(-1.0*X-.4*Z, .36, .9, 'brass')
        ring(-1.0*X+.62*Z, .56, .05, 'coral', Z)
        ball(-1.0*X+1.24*Z, .15, 'ember')
        for x, mat, h in ((-.05, 'jade', .74), (.44, 'ice', .74)):
            bar(x*X-.87*Z, x*X+(-.87+h)*Z, .095, mat)
            disc(x*X+(-.87+h+.07)*Z, .14, .08, 'gold')
        bar(-.2*X-.12*Z, .59*X-.12*Z, .055, 'gold')
        ring(.2*X+.98*Z, .27, .045, 'mint', Y)
        ball(.2*X+.98*Z, .1, 'mint')
    elif index == 768:  # Shuffled Kyber CCA: shuffled tiles still leak through a classifier hoop
        disc(O-.92*Z, 1.72, .18, 'ink')
        for x, y, mat in ((-1.1, -.25, 'jade'), (-.52, .32, 'ice'), (.05, -.36, 'jade'),
                          (.6, .2, 'ice'), (1.08, -.22, 'jade')):
            box(x*X+y*Y-.42*Z, (.42, .42, .58), mat, edge=.07)
        ring(.02*X+.05*Y+.64*Z, .94, .045, 'coral', Z)
        for x in (1.05, 1.38, 1.71):
            bar(x*X+.6*Y+.36*Z, x*X+.6*Y+.76*Z, .03, 'silver')
            ball(x*X+.6*Y+.82*Z, .11, 'ember')
        ball(-1.5*X+.8*Z, .12, 'mint')
    elif index == 769:  # Mind the Faulty Keccak: a sponge spiral cut mid-loop by a loop-abort fault
        disc(O-.9*Z, 1.5, .2, 'ink')
        disc(O-.2*Z, .68, 1.15, 'lapis')
        ring(.35*Z, .72, .05, 'gold', Z)
        pts = spiral(2.6, .84, 1.75, Z)
        for i in range(0, len(pts)-13, 4):
            ball(pts[i], .085, 'silver')
        ball(.3*X+.92*Z, .14, 'ember')
        ring(.3*X+.92*Z, .26, .04, 'coral', Z)
        for x, mat in ((-1.22, 'ice'), (1.18, 'ice')):
            box(x*X-.55*Z+.35*Y, (.34, .34, .5), mat, edge=.06)
        ball(1.55*X+.86*Z, .11, 'mint')
    elif index == 770:  # ECDSA to ML-DSA migration: retiring drum, broken bridge and six checkpoints
        box(O-.95*Z, (3.55, 1.0, .16), 'ink')
        disc(-1.3*X-.4*Z, .48, .82, 'brass')
        ring(-1.3*X-.4*Z, .56, .045, 'silver', Z)
        box(-.68*X-.55*Z, (.3, .26, .2), 'coral', edge=.04)
        bar(-.95*X+.55*Z, -.42*X+.55*Z, .045, 'coral')
        disc(.25*X-.35*Z, .6, .95, 'lapis')
        for i in range(6):
            box((.25+(i-2.5)*.34)*X-.6*Y-.58*Z, (.24, .24, .32), 'cream', edge=.05)
        ring(.25*X+.68*Z, .46, .05, 'gold', Y)
        ball(.25*X+.68*Z, .15, 'mint')
        ball(1.58*X+.86*Z, .12, 'ember')
    elif index == 771:  # CVE-2026-19385: a long transform list overflowing the pg_dump buffer rim
        box(O-1.0*Z, (3.5, 1.0, .16), 'ink')
        for i in range(9):
            box(O+(-.7+.18*i)*Z, (.86, .54, .13), 'silver' if i < 7 else 'cream', edge=.03)
        for x in (-.56, .56):
            bar(x*X+.5*Z-.38*Y, x*X+.5*Z+.38*Y, .045, 'brass')
        for y in (-.38, .38):
            bar(-.56*X+.5*Z+y*Y, .56*X+.5*Z+y*Y, .045, 'brass')
        bar(.42*X+.72*Z, .95*X+.9*Z, .04, 'silver')
        ball(.98*X+.94*Z, .16, 'ember')
        ring(.98*X+.94*Z, .28, .045, 'coral', Y)
        ball(-1.32*X+.92*Z, .12, 'ice')

    elif index == 772:  # Why not?
        box(-.18*Z, (4.35, 1.2, .33), 'ink')
        for j in range(-2, 3):
            p = j*.81*X
            disc(p, .355, .13, 'brass', hole=.272)
            if j:
                disc(p+.09*Z, .256, .21, 'jade')
                disc(p+.202*Z, .11, .026, 'mint')
            else:
                disc(p, .22, .035, 'carbon')
                ring(p+.06*Z, .17, .023, 'ember')
        p = .74*Z
        ring(p, .67, .112, 'silver', Y)
        ring(p, .535, .025, 'gold', Y)
        bar(p+.46*X+.46*Z, p+1.24*X+1.24*Z, .12, 'ink')
        ball(p+1.24*X+1.24*Z, .139, 'gold')

    elif index == 773:  # IVOA provenance
        p = -.69*X+.56*Z
        direction = unit(-X+.52*Z)
        disc(p, .39, 1.98, 'lapis', direction)
        for shift in (-.93, -.68, .63, .97):
            disc(p+shift*direction, .43, .082, 'gold', direction)
        disc(p+1.03*direction, .33, .07, 'ice', direction)
        disc(p-1.16*direction, .18, .42, 'carbon', direction)
        for end in orbit(3, .83):
            bar(p-.18*Z, p+end-1.57*Z, .059, 'brass')
        for i in range(3):
            q = 1.08*X+.05*i*X+(.57-i*.55)*Z
            box(q, (1.05, .81, .155), 'bone', (0, -10, 5*i))
            ball(q-.45*Y, .086, 'mint')
            bar(q-.45*Y, p-1.37*direction, .026, 'silver')

    elif index == 774:  # Object traceability graph
        disc(-.12*Z, 1.68, .22, 'ink')
        ring(O, 1.63, .045, 'silver')
        ticks(O, 1.33, 60, depth=.12)
        bar(O, -.78*X+.38*Y, .045, 'cream')
        ball(O, .13, 'brass')
        route = [1.13*(cos(t)*X+sin(t)*Y)+(.17+i*.21)*Z
                 for i,t in enumerate(np.linspace(-pi*.8, pi*.75, 6))]
        chain(route, .041, 'mint')
        for i,p in enumerate(route):
            box(p, (.36, .36, .35), ('jade', 'cream', 'coral')[i%3], (0, 0, i*18))
            if i:
                bar(p-.18*Z, p-p[2]*Z, .027, 'brass')

    elif index == 775:  # Uncertain RFID
        box(-1.06*X, (1.24, .23, 1.81), 'cream')
        p = -1.06*X-.14*Y
        for r in (.22, .31, .4, .49):
            outline = [p+r*(x*X+1.35*z*Z) for x,z in ((1,1), (1,-1), (-1,-1), (-1,1), (1,1))]
            chain(outline, .025, 'bronze')
        box(p-.03*Y, (.24, .09, .32), 'ink')
        for r in (.49, .78, 1.07):
            tube([-.45*X+r*(cos(t)*X+sin(t)*Z) for t in np.linspace(-1., 1., 40)], .047, 'mint', normal=Y)
        for sign in symmetric:
            end = 1.5*X+sign*.67*Z
            bar(.65*X, end, .043, 'gold')
            ball(end, .22 if sign==1 else .125, 'jade' if sign==1 else 'coral')
            ring(end, .33, .032, 'silver', Y)

    elif index == 776:  # Bayesian blocks
        box(-.13*Z, (4.28, 1.12, .21), 'carbon')
        left = -2.
        for width, height, m in ((1.04, .62, 'lapis'), (.58, 1.78, 'jade'), (.37, 2.25, 'coral'),
                                 (.76, 1.12, 'brass'), (1.25, .44, 'lapis')):
            p = (left+width/2)*X
            box(p+height/2*Z, (width-.045, .64, height), m)
            box(p+height*Z, (width-.02, .71, .064), 'silver')
            left += width
        for j in range(21):
            ball((j-10)*.19*X-.47*Y+.051*Z, .047, 'mint')
        for x,h in ((-.96, 1.95), (-.01, 2.48)):
            bar(x*X-.39*Y, x*X-.39*Y+h*Z, .024, 'gold')
            ball(x*X-.39*Y+h*Z, .092, 'ember')

    elif index == 777:  # Gaps in a blazar time series
        axis = unit(.26*X+Z)
        ball(O, .31, 'ink')
        for i,m in enumerate(('gold', 'violet', 'rose', 'violet')):
            ring(O, .38+i*.105, .041, m, axis)
        for sign in symmetric:
            for i in range(7):
                ball(axis*sign*(.32+.14*i), .139-i*.015, 'ice' if i%2 else 'star')
            xs = np.linspace(.45, 2.14, 90)*sign
            tube([x*X-.87*Y+sin(6*x)*.3*Z for x in xs], .046, 'mint', normal=Y)
            ball(xs[0]*X-.87*Y+sin(6*xs[0])*.3*Z, .079, 'ember')

    elif index == 778:  # Measurement ontologies
        disc(-.97*Z, .62, .16, 'ink')
        bar(-.92*Z, .82*Z, .095, 'brass')
        ball(.85*Z, .153, 'gold')
        bar(-1.1*X+.85*Z, 1.1*X+.85*Z, .069, 'silver')
        for sign in symmetric:
            p = sign*1.1*X
            disc(p-.52*Z, .51, .078, 'brass')
            for q in orbit(3, .49):
                bar(p+.85*Z, p+q-.5*Z, .021, 'cream')
            if sign==1:
                box(p-.185*Z, (.56, .56, .6), 'jade')
                box(p-.185*Z, (.2, .57, .61), 'gold')
            else:
                disc(p-.13*Z, .227, .7, 'lapis')
                for i in range(5):
                    ring(p+(.16-.115*i)*Z, .232, .016, 'bone')

    elif index == 779:  # OpenLineage
        for i,z in enumerate((-.67, 0, .67)):
            chain([-1.8*X+z*Z, -.91*X+z*Z, -.34*X+.26*z*Z, .14*X+.26*z*Z], .092, 'brass')
            disc(-1.66*X+z*Z, .21, .25, ('lapis', 'jade', 'cream')[i], X)
            disc(-1.82*X+z*Z, .13, .09, 'gold', X)
        box(.29*X, (.54, .94, 1.31), 'jade')
        for z in (-.29, .05, .39):
            ball(.29*X-.47*Y+z*Z, .066, 'mint')
        disc(1.1*X, .205, 1.16, 'silver', X)
        disc(1.75*X, .31, .17, 'ink', X)
        bar(.29*X+.57*Z, .29*X+1.02*Z, .06, 'brass')
        ball(.29*X+1.13*Z, .18, 'coral')

    elif index == 780:  # PUG
        box(-.87*Z, (.65, .37, .65), 'lapis', (0, 45, 0))
        ball(-.21*Y-.87*Z, .1, 'ice')
        for sign in symmetric:
            p = sign*.88*X+.02*Z
            bar(-.87*Z, p, .064, 'bronze')
            ball(p, .217, 'gold')
            for s in symmetric:
                q = p+.95*Z+s*.43*X
                bar(p, q, .049, 'brass')
                if sign==1 and s==1:
                    ring(q, .235, .074, 'coral', Y)
                else:
                    disc(q, .22, .29, 'jade', Y)
                    disc(q-.16*Y, .135, .058, 'cream', Y)

    elif index == 781:  # OpenTraceability
        for s in (-1, 0, 1):
            box(.84*s*X-.83*Z, (.23, 1.98, .21), 'bronze')
        for y in np.linspace(-.87, .87, 6):
            box(y*Y-.68*Z, (2.39, .233, .11), 'cream')
        for i,(x,y) in enumerate(((-1,1), (-1,-1), (1,1), (1,-1))):
            p = .54*x*X+.44*y*Y+(.62 if i==3 else -.27)*Z
            box(p, (.98, .8, .7), 'jade' if i==3 else 'brass')
            box(p, (.174, .812, .715), 'gold' if i==3 else 'bronze')
            box(p-.416*Y, (.42, .033, .22), 'bone')
            for j in (-3, -1, 0, 2, 3):
                box(p+j*.048*X-.44*Y, (.022, .018, .16), 'ink')
        bar(.1*X-.95*Y+.62*Z, .98*X-.95*Y+.62*Z, .017, 'rose')
        for j in (-1,1):
            bar(.54*X+.39*j*X-.44*Y, .54*X+.39*j*X-.44*Y+.22*Z, .023, 'mint')

    elif index == 782:  # Graphlib
        tri = [-1.15*X-.42*Z, 1.11*X-.42*Z, .06*X+.39*Y+1.13*Z]
        for i,p in enumerate(tri):
            q = tri[(i+1)%3]
            m = ('jade', 'gold', 'coral')[i]
            ball(p, .263, m)
            bar(p, q, .088, m)
            for j,r in enumerate((.166,.127,.087)):
                disc(.42*p+.58*q+.068*j*unit(q-p), r, .083, 'cream', q-p)
        end = -.41*X-1.01*Y-1.16*Z
        bar(tri[0], end, .064, 'brass')
        ball(end, .209, 'silver')
        ring(end, .316, .027, 'ice', Z)

    elif index == 783:  # Lightkurve
        p = .43*Z
        disc(p, .84, .28, 'gold', Y)
        disc(p-.15*Y, .74, .079, 'ember', Y)
        for v in orbit(18, 1., Y):
            bar(p+.91*v, p+1.06*v, .026, 'brass')
        ball(p-.42*Y+.31*X, .26, 'ink')
        ring(p-.42*Y+.31*X, .283, .018, 'ice', Y)
        path = [x*X-.72*Y-(.72+.39*np.exp(-(x/.48)**4))*Z for x in np.linspace(-1.75, 1.75, 93)]
        tube(path, .037, 'mint', normal=Y)
        for pt in path[::6]:
            ball(pt, .067, 'bone')

    elif index == 784:  # GS1 implementation guideline
        disc(O, .094, 2.16, 'gold', Y)
        for s in symmetric:
            for j,m in enumerate(('jade', 'bone', 'cream')):
                box(.84*s*X+(.14+j*.074)*Z, (1.67, 2.08-.06*j, .11), m, (0, -12*s, 0))
            for i in range(4):
                box(.83*s*X+(.68-.17*i)*Y+.366*Z, (1.11-.12*i, .052, .047), 'bronze', (0, -12*s, 0))
        points = [x*X-.44*Y+(.235+abs(x)*.206)*Z for x in (-1.21, -.62, .08, .68, 1.23)]
        chain(points, .049, 'gold')
        for i,p in enumerate(points):
            box(p, (.26, .28, .24), ('lapis', 'jade', 'coral', 'ink', 'jade')[i])

    elif index == 785:  # Recommendation 20
        box(.42*Z, (3.91,.36,.39), 'silver')
        for j in range(25):
            z = .24 if j%4==0 else .38
            bar((j-12)*.145*X-.19*Y+z*Z, (j-12)*.145*X-.19*Y+.57*Z, .015, 'ink')
        for x,m in ((-1.43,'ink'), (.11,'bronze')):
            box(x*X+.1*Z, (.31,.49,1.54), m)
            box(x*X+.48*Z, (.49,.63,.6), m)
            disc(x*X-.341*Y+.48*Z, .161, .079, 'gold', Y)
        box(-.66*X-.32*Z, (1.21,1.08,1.08), 'jade')
        disc(-.66*X-.57*Y-.32*Z, .194, .08, 'brass', Y)
        ring(-.66*X-.62*Y-.32*Z, .122, .019, 'mint', Y)

    elif index == 786:  # UnitUnity
        disc(O, .63, .63, 'brass', hole=.24)
        ring(.33*Z, .42, .04, 'gold')
        for i,v in enumerate(orbit(3,1.,Z,.11)):
            disc(.77*v, .277, .44, 'silver', v)
            disc(1.14*v, .136, .33, 'cream', v)
            if i==0:
                ball(1.56*v, .388, 'lapis')
            elif i==1:
                disc(1.56*v, .369, .58, 'coral', v)
                for r in (1.43, 1.69):
                    ring(r*v, .375, .023, 'gold', v)
            else:
                box(1.56*v, (.67,.67,.67), 'jade', (0,0,36))
            disc(1.95*v, .18, .15, 'gold', v)

    elif index == 787:  # QUDT dimensions
        ball(O, .21, 'gold')
        for v in (X,-Y,Z):
            bar(O, 1.48*v, .044, 'brass')
        box(.94*X, (1.6,.21,.21), 'bone')
        for j in range(11):
            box((.33+j*.126)*X-.12*Y,(.027,.033,.146 if j%5==0 else .081),'ink')
        disc(-1.31*Y, .46, .62, 'lapis')
        disc(-1.31*Y+.34*Z, .35, .1, 'gold')
        ring(-1.31*Y+.51*Z, .132, .043, 'silver', Y)
        p = 1.53*Z
        disc(p, .51, .19, 'jade', Y)
        ring(p-.11*Y, .432, .027, 'gold', Y)
        ticks(p-.13*Y,.314,12,Y,.048,'bone')
        for v in (-X,Z):
            bar(p-.14*Y,p-.14*Y+.245*v,.023,'mint')

    elif index == 788:  # QUDT volt
        box(O, (2.84,.83,1.97), 'ink', edge=.18)
        box(.18*Z-.43*Y, (2.49,.073,1.27), 'cream')
        p = -.24*Z-.49*Y
        for i,t in enumerate(np.linspace(-1.16, 1.16, 23)):
            v = sin(t)*X+cos(t)*Z
            bar(p+(.7 if i%3==0 else .82)*v,p+.96*v,.018,'coral' if i>17 else 'ink')
        bar(p,p+.42*X+.792*Z,.033,'red')
        disc(p-.026*Y,.123,.108,'brass',Y)
        for sign,m in ((-1,'silver'), (1,'coral')):
            q = sign*.79*X-.74*Z-.54*Y
            disc(q,.151,.29,m,Y)
            tube([q+.51*t*t*sign*X-.29*(1-cos(5*t))*Y-.69*t*Z for t in time],.051,m,normal=X)
    elif index == 789:  # RCheck: high mean recall bar masking a steep tail recall drop
        box(O-.98*Z, (3.6, 1.05, .16), 'ink')
        heights = (1.38, 1.32, 1.28, 1.24, 1.18, .44, .24)
        for i, h in enumerate(heights):
            x = -1.38 + i*.46
            mat = 'jade' if i < 5 else 'coral'
            box(x*X+(-0.9+h*.5)*Z, (.28, .42, h), mat, edge=.04)
        bar(-1.55*X+.28*Z, 1.55*X+.28*Z, .048, 'silver')
        ring(1.15*X-.32*Z, .52, .048, 'gold', Y)
        ball(1.38*X-.52*Z, .14, 'ember')
        ball(-1.38*X+.66*Z, .11, 'mint')
    elif index == 790:  # VDBMS Bugs: three index blocks wired to a filter gate with a tilted fault tile
        box(O-.96*Z, (3.55, 1.15, .16), 'ink')
        for i, (x, mat) in enumerate(((-1.12, 'jade'), (0.0, 'ice'), (1.12, 'lapis'))):
            p = x*X+.25*Y-.32*Z
            box(p, (.66, .48, .92), mat, edge=.06)
            bar(p-.35*Y+.15*Z, x*X-.45*Y-.18*Z, .042, 'silver')
        box(O-.52*Y-.34*Z, (2.75, .24, .68), 'brass', edge=.04)
        box(.58*X-.58*Y+.22*Z, (.68, .28, .58), 'coral', (0, 22, -16), edge=.04)
        ring(.58*X-.58*Y+.22*Z, .48, .042, 'gold', Y)
        ball(.58*X-.58*Y+.78*Z, .14, 'ember')
    elif index == 791:  # VDBMS Testing Roadmap: four rising milestone arches and a narrow low-selectivity gate
        box(O-1.0*Z, (3.65, 1.1, .16), 'ink')
        road = [(-1.45+2.9*t)*X + .24*sin(pi*t)*Y + (-.82+.92*t)*Z for t in np.linspace(0, 1, 24)]
        tube(road, .065, 'bronze', normal=Z)
        for i, (x, z, r, mat) in enumerate(((-1.18, -.52, .42, 'jade'), (-.4, -.24, .5, 'ice'),
                                            (.38, .06, .58, 'lapis'), (1.16, .38, .66, 'gold'))):
            ring(x*X+z*Z, r, .055, mat, X)
            bar(x*X-.92*Z, x*X+(z-r)*Z, .038, 'silver')
        ring(.76*X+.22*Z, .34, .045, 'coral', X)
        ball(1.16*X+1.16*Z, .15, 'mint')
        ball(-.4*X+.52*Z, .11, 'ember')
    elif index == 792:  # MeTMaP: mirrored query beads with a diverging false-match bead outside equivalence ring
        box(O-.98*Z, (3.55, 1.05, .16), 'ink')
        box(O-.1*Z, (.1, 1.12, 1.56), 'silver', edge=.02)
        for sign, mat in ((-1, 'jade'), (1, 'ice')):
            box(sign*1.08*X-.35*Z, (.72, .68, .22), 'brass', edge=.04)
            bar(sign*.05*X+.12*Z, sign*1.08*X+.12*Z, .042, 'silver')
            ball(sign*1.08*X+.12*Z, .24, mat)
        ring(1.08*X+.12*Z, .46, .045, 'gold', Y)
        bar(1.08*X+.12*Z, 1.52*X+.78*Z, .04, 'coral')
        ball(1.56*X+.82*Z, .15, 'coral')
        ball(-1.08*X+.64*Z, .12, 'mint')
    elif index == 793:  # VDBFuzz: brass boundary cage around a lapis core probed at corners with overflow rim
        box(O-1.0*Z, (3.5, 1.1, .16), 'ink')
        disc(O-.22*Z, .56, .92, 'lapis')
        for sx in (-1, 1):
            for sy in (-1, 1):
                bar(sx*.82*X+sy*.48*Y-.86*Z, sx*.82*X+sy*.48*Y+.52*Z, .044, 'brass')
        for sz in (-.86, .52):
            corners = [sx*.82*X+sy*.48*Y+sz*Z for sx, sy in ((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))]
            chain(corners, .044, 'brass')
        ring(O+.62*Z, .78, .046, 'silver', Z)
        for p0, p1 in ((-1.48*X+.24*Z, -.84*X+.24*Z), (1.48*X-.18*Z, .84*X-.18*Z), (1.35*X+.52*Z, .82*X+.52*Z)):
            bar(p0, p1, .045, 'coral')
            ball(p0, .11, 'coral')
        ball(.18*X+.92*Z, .16, 'ember')
        box(-1.32*X-.56*Z, (.42, .42, .48), 'ice', edge=.05)
    elif index == 794:  # pgvector-bench: exact reference dial facing slotted HNSW drum over four comparator rails
        box(O-.98*Z, (3.6, 1.05, .16), 'ink')
        disc(-1.18*X-.08*Z, .66, .28, 'gold', X)
        ticks(-1.02*X-.08*Z, .52, 12, X, .06, 'ink')
        disc(1.12*X-.08*Z, .62, .56, 'jade', X)
        for i in range(4):
            z = -.52 + i*.32
            bar(-.98*X+z*Z, .84*X+z*Z, .036, 'silver')
            ball((-.42+i*.28)*X+z*Z, .13, 'mint' if i < 3 else 'coral')
        ring(1.12*X-.08*Z, .74, .044, 'brass', X)
        ball(.42*X+.74*Z, .14, 'ember')
    elif index == 795:  # Representation provenance: lapis encoder tower beside hollow carbon zero-norm drum
        box(O-1.0*Z, (3.55, 1.08, .16), 'ink')
        disc(-.98*X-.12*Z, .54, 1.56, 'lapis')
        for z in (-.55, -.1, .35):
            ring(-.98*X+z*Z, .62, .042, 'ice', Z)
        disc(.72*X-.34*Z, .64, 1.08, 'carbon', hole=.42)
        ring(.72*X+.24*Z, .72, .052, 'coral', Z)
        bar(-.42*X+.16*Z, .72*X+.16*Z, .048, 'brass')
        disc(.15*X+.16*Z, .24, .32, 'brass', X)
        bar(.72*X-.88*Z, .72*X+.96*Z, .042, 'silver')
        ball(.72*X+.98*Z, .17, 'ember')
    elif index == 796:  # Bound counts: paired cream report tablets locked to dark execution artifact drums
        box(O-.98*Z, (3.6, 1.1, .16), 'ink')
        bar(-1.45*X-.06*Z, 1.45*X-.06*Z, .052, 'silver')
        for i, x in enumerate((-.86, .86)):
            box(x*X+.32*Y-.18*Z, (.92, .22, 1.12), 'cream', edge=.05)
            disc(x*X-.34*Y-.32*Z, .42, .86, 'carbon')
            bar(x*X-.34*Y+.14*Z, x*X+.32*Y+.14*Z, .058, 'gold')
            bar(x*X-.34*Y-.32*Z, x*X+.32*Y-.32*Z, .058, 'gold')
        ring(.86*X+.32*Y+.56*Z, .32, .044, 'coral', Y)
        ball(-.86*X+.32*Y+.66*Z, .16, 'mint')
        ball(1.48*X-.06*Z, .12, 'ember')
    elif index == 797:  # Single fault: aligned rule tiles with one tilted coral tile
        box(O-.98*Z, (3.6, 1.1, .16), 'ink')
        for i in range(5):
            x = (i-2)*.68
            if i == 3:
                box(x*X+.1*Z, (.52, .18, 1.05), 'coral', angles=(0, .35, 0), edge=.05)
            else:
                box(x*X, (.52, .18, 1.05), 'jade', edge=.05)
        ring(0.68*X+.62*Z, .3, .042, 'gold', Y)
        box(1.5*X-.55*Y-.45*Z, (.7, .14, .5), 'cream', edge=.04)
        ball(-1.55*X+.55*Z, .14, 'mint')
    elif index == 798:  # Sealed rules: seal press over a folded ruleset scroll under a dome
        box(O-.98*Z, (3.4, 1.1, .16), 'ink')
        disc(O-.55*Z, .78, .5, 'cream')
        ring(O-.28*Z, .82, .045, 'brass', Z)
        bar(O+.95*Z, O-.05*Z, .09, 'brass')
        disc(O+1.02*Z, .42, .22, 'gold')
        ring(O-.1*Z, 1.05, .035, 'ice', Z, arc=(0, 180))
        ball(1.15*X-.6*Z, .2, 'mint')
        ball(-1.2*X-.68*Z, .13, 'ember')
    elif index == 799:  # Blast radius: concentric rings, solid exact core, hollow estimated lots
        box(O-.98*Z, (3.7, 1.2, .16), 'ink')
        ball(O-.35*Z, .34, 'jade')
        for r, mat in ((.75, 'brass'), (1.2, 'silver'), (1.62, 'coral')):
            ring(O-.35*Z, r, .04, mat, Z)
        for p in orbit(6, .75):
            ball(p-.35*Z, .13, 'mint')
        for p in orbit(8, 1.62, offset=.3):
            ring(p-.35*Z, .13, .035, 'cream', Z)
        bar(O-.35*Z, 1.62*X-.35*Z, .04, 'gold')
    elif index == 800:  # Pendulum experiment with graduated arc and physical stops
        box(-1.18*Z, (3.65, 1.32, .22), 'ink')
        for x in (-1.43, 1.43):
            bar(x*X+.33*Y-1.09*Z, x*X+.33*Y+1.2*Z, .081, 'silver')
            disc(x*X+.33*Y-1.03*Z, .22, .18, 'brass')
        bar(-1.57*X+.33*Y+1.2*Z, 1.57*X+.33*Y+1.2*Z, .09, 'brass')
        pivot = 1.2*Z-.16*Y
        disc(pivot+.22*Y, .18, .72, 'jade', Y)
        ball(pivot-.17*Y, .09, 'ember')
        def arc(theta, radius):
            return pivot+radius*(X*sin(theta)-Z*cos(theta))
        bar(pivot, arc(.41, 1.62), .033, 'gold')
        ball(arc(.41, 1.62), .28, 'brass')
        tube([arc(t, 2.08) for t in np.linspace(-.67, .67, 70)], .041, 'silver')
        for j in range(-10, 11):
            bar(arc(j*.062, 2.07), arc(j*.062, 1.9 if j%5 == 0 else 1.99), .016, 'cream')
        for d in (-.67, .67):
            disc(arc(d, 2.08), .137, .26, 'red', Y)
    elif index == 801:  # Two rows of counters with a separate hollow setup unit
        box(-.96*Z, (3.58, 1.12, .2), 'carbon')
        for d in symmetric:
            box(d*1.5*X, (.24, .42, 1.89), 'violet')
            disc(d*1.5*X+.98*Z, .184, .12, 'brass')
        for z, count, mat in ((.52, 8, 'bronze'), (-.38, 4, 'silver')):
            bar(-1.5*X+z*Z, 1.5*X+z*Z, .049, 'gold')
            for j in range(count):
                disc((-1.18+j*.217)*X+z*Z, .315, .165, mat, X, hole=.062)
        disc(.8*X-.38*Z, .373, .178, 'gold', X, hole=.24)
        ring(.8*X-.38*Z, .39, .032, 'ember', X)
    elif index == 802:  # Prospective cue window: quiet rail, gold timing arch, aligned jade conditions & mint beacon
        box(-.96*Z, (3.7, 1.24, .2), 'ink')
        bar(-1.58*X-.62*Z, 1.58*X-.62*Z, .052, 'silver')
        for x in (-1.34, -.86, -.38, .38, .86, 1.34):
            bar(x*X-.86*Z, x*X-.56*Z, .028, 'brass')
        for x, mat in ((-1.22, 'lapis'), (-.82, 'lapis'), (1.22, 'bronze')):
            bar(x*X-.86*Z, x*X-.34*Z, .024, 'brass')
            ball(x*X-.28*Z, .19, mat)
        ring(-.54*X-.12*Z, .28, .038, 'coral', unit(X+.3*Y+.22*Z))
        arch_pts = [(.04+.54*cos(a))*X + (-.86+1.72*sin(a))*Z for a in np.linspace(0, pi, 80)]
        tube(arch_pts, .064, 'gold', normal=Y)
        for sx in (-1, 1):
            disc((.04+sx*.54)*X-.82*Z, .14, .12, 'brass')
        for y in (-.27, .27):
            disc(.04*X+y*Y-.44*Z, .23, .17, 'jade', Z, hole=.07)
        bar(.04*X-.86*Z, .04*X+.32*Z, .034, 'silver')
        ball(.04*X+.38*Z, .23, 'mint')
        ring(.04*X+.38*Z, .33, .026, 'star', Z)
    elif index == 803:  # Mutation probe: four T1-T4 silver audit rings, jade axis & gold detector arm catching an offset coral defect
        disc(-1.02*Z, 1.48, .18, 'carbon', Z)
        bar(-1.02*Z, 1.24*Z, .07, 'jade')
        for i, (z, r) in enumerate(((-.62, 1.18), (-.16, 1.02), (.30, .86), (.76, .70))):
            ring(z*Z, r, .046, 'silver' if i % 2 == 0 else 'brass', Z)
            for p in orbit(4, r, Z, offset=pi/4 + i*pi/8):
                ball(p + z*Z, .095, 'jade')
        ball(1.32*Z, .20, 'gold')
        defect = 1.28*X + .34*Y + .18*Z
        ball(defect, .26, 'coral')
        ring(defect, .39, .036, 'mint', unit(X - .3*Y + .4*Z))
        bar(.18*Z, defect, .038, 'gold')
        tube([(.72*cos(a))*X + (.72*sin(a))*Y + (.30 + .22*sin(2*a))*Z for a in np.linspace(-.3, 1.1, 60)], .03, 'star')
    elif index == 804:  # Readback lock: twin brass & silver artifact columns bridged by three glowing ice readback beams & gold provenance lock
        box(-1.04*Z, (3.6, 1.4, .22), 'ink')
        for sx, mat in ((-1.02, 'brass'), (1.02, 'silver')):
            box(sx*X - .14*Z, (.72, .84, 1.56), mat)
            for z in (-.58, -.10, .38):
                disc(sx*X + z*Z, .26, .08, 'ink', X, hole=.11)
                ring(sx*X + z*Z, .28, .026, 'gold', X)
        for z, mat in ((-.58, 'ice'), (-.10, 'star'), (.38, 'mint')):
            bar(-.64*X + z*Z, .64*X + z*Z, .038, mat)
            ball(z*Z, .13, mat)
        arch = [(1.02*cos(a))*X + (.66 + .62*sin(a))*Z for a in np.linspace(0, pi, 80)]
        tube(arch, .062, 'gold', normal=Y)
        disc(1.28*Z, .30, .14, 'jade', Y, hole=.12)
        ring(1.28*Z, .34, .03, 'ember', Y)
    elif index == 805:  # Odd key: four brass keys seated on a silver rail, one coral key with a foreign bit held out by a gold ring
        box(-1.22*Z, (3.7, 1.7, .2), 'carbon')
        for sx in (-1.62, 1.62):
            bar(sx*X + .34*Y - 1.12*Z, sx*X + .34*Y + 1.12*Z, .07, 'ink')
        bar(-1.72*X + .34*Y + 1.12*Z, 1.72*X + .34*Y + 1.12*Z, .055, 'silver')
        for x, mat in ((-1.2, 'brass'), (-.6, 'gold'), (.6, 'brass'), (1.2, 'gold')):
            top = x*X + .34*Y
            ring(top + .84*Z, .24, .06, mat, Y)
            bar(top + .60*Z, top - .62*Z, .055, mat)
            for z in (-.34, -.52):
                box(top + .14*X + z*Z, (.24, .09, .09), mat)
        ring(.34*Y + 1.02*Z, .1, .026, 'ice', Y)
        odd = -.62*Y
        lean = unit(.34*X + Z)
        ring(odd + .62*lean, .27, .07, 'coral', Y)
        bar(odd + .35*lean, odd - .98*lean, .062, 'coral')
        for step in (-.42, -.62, -.82):
            ball(odd + step*lean - .15*X, .085, 'ember')
        ring(odd - .60*lean, .42, .034, 'gold', lean)
        ball(odd + 1.12*lean, .1, 'mint')
    elif index == 806:  # Native key interfaces
        disc(-.12*Z, .77, 1.04, 'brass', hole=.53)
        disc(.20*Z, .47, .99, 'jade')
        disc(.73*Z, .34, .08, 'ink')
        for offset in (-.04, .21, .41):
            ring(offset*Z, .76, .035, 'gold')
        for i, mat in enumerate(('gold', 'mint', 'coral')):
            x = (i-1)*1.36
            target = x*X - .86*Y - 1.07*Z
            tube([x*(3*t*t-2*t**3)*X - .86*t*t*Y - (.37 + .70*t)*Z for t in time], .069, 'silver')
            if i == 1:
                ball(target, .23, mat)
            elif i == 2:
                box(target, (.39, .39, .39), mat)
            else:
                disc(target, .25, .24, mat, Y, hole=.12)
        for v in orbit(6, .25):
            bar(v + .74*Z, v + 1.1*Z, .04, 'gold')
    elif index == 807:  # A typed envelope with a single seal
        box(O, (3.4, .38, 2.25), 'cream', edge=.14)
        for sign in symmetric:
            chain([sign*1.58*X - .23*Y + Z, -.34*Y - .19*Z,
                   sign*1.58*X - .23*Y - Z], .069, 'brass')
        for j in range(9):
            box((.94-.11*j)*Z - .2*Y, (2.56-j*.26, .1, .14), 'lapis')
        disc(-.4*Y-.17*Z, .48, .23, 'coral', Y)
        ring(-.52*Y-.17*Z, .36, .034, 'gold', Y)
        ball(-.54*Y-.17*Z, .13, 'ember')
    elif index == 808:  # Byte count
        for z, metal in ((-.88, 'brass'), (.88, 'silver')):
            box(z*Z, (4.1, .40, .18), metal)
            for i in range(21):
                x = (i-10)*.19
                box(x*X + z*Z - .09*Y + .10*Z, (.026, .38 if i%5 == 0 else .19, .023), 'ink')
        bar(-2*X, 2*X, .075, 'silver')
        for x, r, width, mat in ((-1.52, .32, .44, 'gold'), (-.77, .46, .83, 'lapis'),
                                (.055, .27, .43, 'brass'), (1.03, .57, 1.2, 'jade')):
            disc(x*X, r, width, mat, X)
            disc((x+width/2)*X, r+.03, .052, 'silver', X)
    elif index == 809:  # A witness magnifier
        box(-.42*Z, (3.56, 2.56, .24), 'ink', angles=(0, 0, -.14), edge=.13)
        for i, t in enumerate(np.linspace(-1.44, 1.44, 23)):
            p = t*X + (.44*sin(t*5)-.13*t)*Y - .25*Z
            ball(p, .14 if i == 11 else .061, 'mint' if i == 11 else 'silver')
        normal = unit(Z - .51*Y)
        axis = unit(X - .62*Y - .316*Z)
        center = .29*Z-.08*X
        for offset in (-.06, .06):
            ring(center+offset*normal, .77, .062, 'gold', normal)
        bar(center+.78*axis, center+1.9*axis, .091, 'silver')
        bar(center+1.02*axis, center+1.84*axis, .145, 'jade')
        ball(center+1.89*axis, .151, 'gold')
    elif index == 810:  # Transfer station
        for y in (-.54, .54):
            box(y*Y-.69*Z, (4.36, .14, .29), 'brass')
        for x in np.linspace(-1.97, 1.97, 15):
            bar(x*X-.59*Y-.61*Z, x*X+.59*Y-.61*Z, .114, 'silver')
        box(-1.42*X-.09*Z, (.79, .68, .81), 'lapis')
        disc(-.1*Z, .38, .8, 'jade')
        ball(1.44*X-.06*Z, .44, 'cream')
        for x in (-1.42, 0, 1.44):
            disc(x*X+.38*Z, .15, .14, 'gold')
        for y in (-.81, .81):
            bar(y*Y-.9*Z, y*Y+.69*Z, .082, 'silver')
            ball(y*Y+.71*Z, .14, 'mint')
        tube([.81*cos(a)*Y+(.69+.63*sin(a))*Z for a in np.linspace(0, pi, 60)], .088, 'silver', normal=X)
    elif index == 811:  # Artifact identity tags
        tube([1.65*cos(a)*X+(.75+.92*sin(a))*Z for a in np.linspace(.02, pi-.02, 60)], .041, 'gold')
        bar(-1.65*X+.75*Z, 1.65*X+.75*Z, .042, 'gold')
        for x, size, metal in ((-.64, 1., 'silver'), (.76, .78, 'lapis')):
            top = x*X+.45*Z
            ring(top+.18*Z, .23, .047, 'gold', X)
            box(top-.84*size*Z, (1.25*size, .25, 1.78*size), metal, edge=.13)
            disc(top-.16*Z-.14*Y, .16, .07, 'brass', Y, hole=.079)
            for i, w in enumerate((.85, .64, .85, .38, .61)):
                box(top-.138*Y-(.53+.195*i)*size*Z, (w*size, .065, .091), 'jade' if x<0 else 'cream')
    elif index == 812:  # One ticket through a turnstile
        disc(-1.04*Z, .95, .22, 'carbon')
        disc(-.54*Z, .5, .94, 'jade')
        for z in np.linspace(-.92, -.18, 6):
            ring(z*Z, .50, .028, 'brass')
        disc(-.05*Z, .63, .19, 'gold')
        for v in orbit(3, 1.42, offset=.32):
            bar(O, v, .081, 'brass')
            bar(v-.04*Z, v+.34*Z, .071, 'gold')
        ball(.08*Z, .24, 'silver')
        for dh in (-.11, .11):
            bar(-1.85*X+(1+dh)*Y+Z, 1.84*X+(1+dh)*Y-.1*Z, .024, 'silver')
        ball(-.88*X+Y+.92*Z, .22, 'cream')
        box(-.56*X+Y+.85*Z, (.09, .6, .54), 'coral')
        ball(1.14*X+Y+.32*Z, .23, 'mint')
    elif index == 813:  # Retire and replace
        box(-1.07*Z, (2.44, .95, .17), 'ink')
        for x in (-.50, .50):
            bar(x*X-.98*Z, O, .122, 'brass')
        disc(O, .28, .44, 'gold', Y)
        for sign, metal in ((-1, 'coral'), (1, 'jade')):
            p = sign*(1.49*X+.41*Z)
            bar(O, p, .053, 'gold')
            box(p, (1.18, .72, .10), 'silver')
            start = p+.15*Z
            ring(start+.69*Z, .22, .057, metal, Y)
            if sign == 1:
                bar(start+.47*Z, start, .061, metal)
                box(start+.13*X, (.3, .13, .13), metal)
            else:
                bar(start+.47*Z, start+.31*Z, .061, metal)
                bar(start-.27*X, start+.25*X, .059, metal)
    elif index == 814:  # Expiration
        disc(O, 1.31, .51, 'ink', Y)
        disc(-.28*Y, 1.16, .1, 'lapis', Y)
        ring(-.34*Y, 1.2, .062, 'brass', Y)
        ticks(-.35*Y, .91, 36, Y, depth=.095)
        for v in (.34*X+.81*Z, -.59*X-.09*Z):
            bar(-.41*Y, v-.41*Y, .046, 'gold')
        ball(-.44*Y, .115, 'mint')
        for sign, mat in ((-1, 'silver'), (1, 'jade')):
            for i in range(6):
                tube([sign*(1.45*cos(a)+.09*i)*X+1.44*sin(a)*Z for a in np.linspace(-1.05,1.05,42)],
                     .069, mat, normal=Y)
        box(1.67*X-.08*Y, (.57, .26, .38), 'coral')
    elif index == 815:  # A page in a local store
        box(-.42*X-1.09*Z, (2.44, 2.42, .22), 'carbon')
        for i in range(7):
            page = -.42*X + (.26*i-.84)*Z
            box(page, (2, 1.87, .20), 'silver' if i%2 else 'jade', angles=(0, 0, .065*(i-3)))
        for y in (-.65, .65):
            bar(.61*X+y*Y+.1*Z, 2.09*X+y*Y+.1*Z, .044, 'brass')
        box(1.34*X+.19*Z, (1.42, 1.43, .105), 'gold')
        for x in (1, 1.23, 1.46, 1.69):
            box(x*X+.257*Z, (.10, .98, .027), 'ink')
        disc(-.42*X+.81*Z, .5, .12, 'silver', hole=.34)
    elif index == 816:  # Two writers, one pending request
        for sign, mat in ((-1, 'brass'), (1, 'silver')):
            for dy in (-.145, .145):
                tube([(-2+2.42*t)*X+(sign*(1.15*(1-3*t*t+2*t**3)) + dy)*Y+.12*Z for t in time],
                     .069, mat, normal=Z)
        for dy in (-.145, .145):
            bar(.42*X+dy*Y+.12*Z, 2.11*X+dy*Y+.12*Z, .07, 'gold')
        for x in (.38, .69):
            disc(x*X+.34*Z, .58, .23, 'jade', X, hole=.39)
        ball(1.58*X+.37*Z, .27, 'mint')
        ball(-1.52*X-1.02*Y+.37*Z, .27, 'coral')
        ball(-1.71*X+1.09*Y+.37*Z, .27, 'cream')
    elif index == 817:  # One durable outcome
        box(-1.12*Z, (3.68, 1.45, .27), 'ink')
        for x in (-1.45, 1.45):
            bar(x*X-Z, x*X+1.21*Z, .116, 'silver')
            for z in (-.9, .92):
                disc(x*X+z*Z, .237, .17, 'brass')
        box(1.08*Z,(3.56, .81, .24), 'carbon')
        disc(.72*Z, .28, .84, 'gold')
        disc(.19*Z, .72, .23, 'brass')
        for z in (.13, .25):
            ring(z*Z, .73, .029, 'gold')
        box(-.82*Z,(1.62, 1.17, .22), 'jade')
        box(.31*X-.48*Y-.49*Z,(1.21, 1.02, .11), 'bronze', angles=(0, 0, -.25))
        ball(.12*X-.82*Y-.35*Z, .094, 'ember')
    elif index == 818:  # Skip links and collective observers
        bar(-1.8*X-.74*Z, 1.8*X-.74*Z, .063, 'ink')
        for i in range(5):
            station = (i-2)*.88*X-.74*Z
            disc(station, .36, .38, 'lapis' if i%2 else 'brass')
            disc(station+.2*Z, .074, .08, 'ice')
        for offset, radius, mat in ((-.44, 1.32, 'gold'), (.44, 1.32, 'silver')):
            tube([(offset+radius*cos(a))*X+(-.52+radius*sin(a))*Z+.24*offset*Y for a in np.linspace(0,pi,80)],
                 .055, mat, normal=Y)
        for i, mat in enumerate(('mint','star','ice')):
            p = (i-1)*.56*X+1.31*Z
            ring(p, .23, .03, 'brass', Y)
            ball(p, .115, mat)
    elif index == 819:  # Enclosing heading context for cited line selection
        box(-.86*Z, (3.85, 2.25, .24), 'ink')
        for i, mat in enumerate(('lapis', 'jade', 'brass')):
            x = (i - 1) * 1.18
            box(x*X - .56*Z, (.86, 1.56, .26), 'cream')
            box(x*X + .68*Z, (.92, 1.06, .34), mat)
            for dy in (-.34, .34):
                bar(x*X + dy*Y - .44*Z, x*X + dy*Y + .56*Z, .048, 'silver')
        ring(-.34*Z, .62, .078, 'gold')
        ball(1.16*Z, .24, 'mint')
        bar(.0*X + .84*Z, .0*X + 1.02*Z, .052, 'gold')
    elif index == 820:  # Provenance tags, doc/code parity rails and skip stop
        box(-.96*Z, (4.1, 2.1, .24), 'carbon')
        for i, (h, mat) in enumerate(((1.18, 'brass'), (1.58, 'silver'), (1.98, 'lapis'))):
            p = (-1.38 + i*.72)*X - .84*Z
            disc(p + .5*h*Z, .28, h, mat)
            ring(p + h*Z, .32, .045, 'gold')
        for dz in (-.30, .14):
            bar(-1.52*X + dz*Z, 1.48*X + dz*Z, .052, 'gold')
        disc(.72*X - .08*Z, .72, .26, 'jade', X, hole=.46)
        ball(1.56*X + .14*Z, .27, 'mint')
        box(1.54*X - .62*Y - .44*Z, (.34, .66, .58), 'coral', angles=(0, .42, -.28))
    return scene


# Canonical ID, caption, art direction and camera setup. Identity is independent of catalog order.
EDITIONS = {
    414: ("url:https://www.rfc-editor.org/rfc/rfc8446", "SEALED RECORD",
          "Three insulated record layers encircle a warm rotating message drum with an unbroken copper seam.",
          -24, 29, "jade"),
    417: ("url:https://bizrouter.ai/docs/systemone", "INTENT SORTER",
          "A hinged three-way sorter receives one porcelain bead above three unequal inspection cups.",
          19, 28, "ice"),
    418: ("url:https://bizrouter.ai/docs/embeddings", "VECTOR REORDERING",
          "Five parallel rails carry alternate vector samples from an oblique index to a sorted staircase.",
          -22, 41, "jade"),
    419: ("url:https://googlechrome.github.io/chromerootprogram/cqrp/policy", "ROOT AUTHORITY",
          "One bronze root descends from a crown of concentric certificate collars into a foundation of ceramic pins.",
          17, 19, "jade"),
    420: ("url:https://www.ncsc.go.kr/", "MIGRATION BRIDGE",
          "A suspended passage replaces a square key bed with a stepped circular portal.",
          24, 31, "olive"),
    421: ("url:https://nodejs.org/en/blog/vulnerability/december-2026-security-releases", "THREE PATCHES",
          "Three bright hexagonal replacement tiles interrupt a fault line in a dark graphite honeycomb.",
          12, 49, "coral"),
    422: ("url:https://nodejs.org/api/tls.html", "EPHEMERAL IDENTITY",
          "An upright identity lens aligns a temporary brass key with a notched jade receiver.",
          -35, 24, "ice"),
    423: ("url:https://nodejs.org/api/webcrypto.html", "KEY ENCAPSULATION",
          "A pale cryptographic seed floats between two faceted blue capsule halves on a tilted axis.",
          18, 35, "lapis"),
    424: ("url:https://www.nsa.gov/Cybersecurity/Quantum", "TRANSITION COMPASS",
          "A two-tone compass needle defines an upgrade direction across nested segmented measurement scales.",
          -8, 50, "lapis"),
    425: ("url:https://learn.chatgpt.com/docs/hooks", "BEFORE THE CALL",
          "A suspended hook draws an amber trigger out of a layered event switch before contact.",
          22, 16, "jade"),
    426: ("url:https://www.postgresql.org/docs/18/runtime-config-connection.html", "CONNECTION GROUPS",
          "Different-sized metal plugs join a grouped socket rail in graded order.",
          31, 23, "lapis"),
    427: ("url:https://www.postgresql.org/docs/current/monitoring-stats.html", "LIVE SESSION GAUGES",
          "Three pressure dials with independent readings rise from an instrument manifold.",
          -14, 17, "jade"),
    428: ("url:https://docs.typesafe.ai/models", "MODEL INVENTORY",
          "Five individually shaped ceramic samples sit in a descending model catalog made from bronze shelves.",
          -18, 23, "violet"),
    429: ("url:https://cyclonedx.org/docs/1.6/json", "CRYPTO PARTS LIST",
          "An exploded mechanical assembly separates the core, collars, six bolts and a bore into a vertical inventory.",
          27, 27, "coral"),
    430: ("url:https://docs.oasis-open.org/kmip/kmip-profiles/v3.0/kmip-profiles-v3.0.pdf", "PROFILE INTERFACES",
          "A vertical gallery of three nested adapter plates exposes three distinct key profiles.",
          45, 21, "olive"),
    431: ("url:https://www.rfc-editor.org/rfc/rfc10024.html", "HYBRID AGREEMENT",
          "A copper helix and a turquoise helix share twin couplings and terminate in a single brass nut.",
          22, 26, "jade"),
    432: ("url:https://www.rfc-editor.org/info/rfc10042", "PAIRED SSH CHANNEL",
          "Two bent pipes converge on a hexagonal tunnel whose central line glows blue.",
          -38, 19, "lapis"),
    433: ("url:https://www.rfc-editor.org/info/rfc10073", "COMPOSITE CERTIFICATE",
          "Interlocking signature seals anchor opposite corners of two offset ceramic credential plates.",
          -24, 39, "ice"),
    434: ("url:https://www.rfc-editor.org/info/rfc10082", "DUAL MESSAGE SEAL",
          "A red envelope with two hinged brass clasps combines separate signatures into one package.",
          19, 54, "coral"),
    435: ("url:https://www.rfc-editor.org/rfc/rfc9579", "PASSWORD ARCHIVE",
          "Five independent combination drums turn around a shared sealed axle.",
          -26, 20, "olive"),
    436: ("url:https://www.rfc-editor.org/rfc/rfc9802.html", "SIGNATURE FOREST",
          "A layered hash tree branches from one certificate base to eight independent golden leaf nodes.",
          12, 24, "jade"),
    437: ("url:https://www.rfc-editor.org/info/rfc9814", "STATELESS SEAL",
          "A beaded signature spiral winds above a clean unmarked seal without a counter.",
          20, 38, "violet"),
    438: ("url:https://www.rfc-editor.org/info/rfc9846", "PROTOCOL SUNSET",
          "Two lowered brass levers and one raised jade lever indicate retirement and the remaining active protocol.",
          -24, 26, "coral"),
    439: ("url:https://www.rfc-editor.org/info/rfc9882", "SIGNED MESSAGE LATTICE",
          "A folded copper wave crosses the nodes of a rectangular signature grid.",
          16, 39, "jade"),
    440: ("url:https://www.rfc-editor.org/info/rfc9909", "IDENTIFIER PROFILES",
          "An ivory indexing comb carries six gold pins with individually faceted heads for signature identifiers.",
          24, 22, "ice"),
    441: ("arxiv:1309.7129", "RADIO PARALLAX",
          "Offset feed horns stand over two paraboloid dishes measuring an uncertain radio position.",
          -25, 24, "ice"),
    442: ("arxiv:2410.10347", "CASCADE SWITCH",
          "A branching chute feeds one of three cascading levels through a pivoting switch.",
          27, 24, "jade"),
    443: ("arxiv:1910.07820", "TENSION METRICS",
          "Two tilted copper ellipses frame displaced lights around a shared sky coordinate.",
          -9, 18, "lapis"),
    444: ("url:https://eprint.iacr.org/2020/1525", "SIGNATURE BOUNDS",
          "A wax cylinder carries a signature in relief beneath a raised double inspection frame.",
          26, 38, "red"),
    445: ("arxiv:2609.11446", "CALIBRATED FALL",
          "Graduated funnels catch a descending group of uncertain samples at different levels.",
          -28, 23, "jade"),
    446: ("arxiv:1806.04649", "CONCORDANCE LENS",
          "Twin survey discs merge into a gold lens shaped region where two sky samples agree.",
          28, 47, "violet"),
    447: ("arxiv:2505.19970", "CONFORMAL FORK",
          "A narrow confidence gate splits a short direct path from a long reasoning coil.",
          17, 30, "lapis"),
    448: ("arxiv:2610.03447", "COUPLED SKIES",
          "A constellation suspended between survey plates repeats correlated points on two scales.",
          -25, 29, "violet"),
    449: ("arxiv:2602.19363", "STRATIFIED SAMPLES",
          "Three calibrated strata contain unequal numbers of ceramic samples within separate interval markers.",
          19, 39, "olive"),
    450: ("arxiv:2610.07354", "ESCALATION BEACON",
          "Stacked signal lamps step up from a low reading to a bright escalation threshold.",
          28, 17, "red"),
    451: ("arxiv:2412.10544", "DRIFT INTERVALS",
          "A rising trail of samples gradually escapes a pair of fixed forecast rails.",
          -11, 21, "ice"),
    452: ("arxiv:2612.00868", "DECISION PLINTH",
          "One indexed candidate leaves the ranked stack and seats itself in a raised decision cradle.",
          -27, 30, "jade"),
    453: ("url:https://eprint.iacr.org/2023/1933", "KEM SHELLS",
          "Cutaway nesting shells protect a single luminous key under progressively stronger constraints.",
          -29, 34, "lapis"),
    454: ("arxiv:2506.01056", "TOOL SEEKER",
          "A rotating search arm isolates one fitted socket from a carousel of unlike tool heads.",
          18, 44, "jade"),
    455: ("arxiv:2606.13949", "LOCAL REDACTION",
          "A perforated curtain filters private red beads out of the outgoing message stream.",
          23, 24, "red"),
    456: ("url:https://csrc.nist.gov/pubs/sp/800/208/final", "ONE USE LEAVES",
          "A hash tree retains dark spent leaves as its golden cursor advances to the next state.",
          -14, 16, "olive"),
    457: ("url:https://csrc.nist.gov/pubs/sp/800/38/d/final", "COUNTER BLOCKS",
          "A brass counter train runs beside a finite field of authenticated blocks.",
          34, 29, "jade"),
    458: ("doi:10.4018/ijswis.2014040102", "PITFALL SCANNER",
          "A broad optical loupe encloses the broken edge of an otherwise regular ontology lattice.",
          -21, 43, "olive"),
    459: ("arxiv:2610.16778", "PRIVATE DEVICE",
          "Personal identifiers remain encased in a pocket terminal while neutral signals rise to a cloud.",
          -28, 33, "lapis"),
    460: ("arxiv:2505.03275", "PROMPT SHELF",
          "A miniature library opens one retrieved volume above a small rectangular prompt tray.",
          26, 28, "rust"),
    461: ("doi:10.1145/1571941.1572114", "RECIPROCAL MERGE",
          "Three ordered streams shrink by rank and converge at a single scored medallion.",
          -29, 37, "jade"),
    462: ("arxiv:2503.01763", "TOOL MISFIT",
          "A triangular peg hangs over a circular socket beside two correctly retrieved shapes.",
          20, 34, "coral"),
    463: ("url:https://eprint.iacr.org/2026/2414", "REVERSED PADDING",
          "A displaced header and contrasting end caps reveal the order of a legacy padded envelope.",
          -26, 22, "red"),
    464: ("arxiv:2406.18665", "PREFERENCE BALANCE",
          "A decision beam tips toward the candidate carrying the greater preference weight.",
          12, 20, "olive"),
    465: ("arxiv:2403.12031", "ROUTING TRACKS",
          "Racing markers travel around nested benchmark loops with one common starting gate.",
          31, 46, "jade"),
    466: ("arxiv:2505.06416", "SYNC WHEEL",
          "Two matching socket wheels exchange a fresh tool through a radial coupler.",
          23, 38, "jade"),
    467: ("arxiv:2611.02498", "ERROR ALLOWANCE",
          "An almost empty stack of coral error tokens sits beside a tall cylinder of reusable prompts.",
          -30, 24, "coral"),
    468: ("arxiv:2611.07936", "NINE SPECTRA",
          "Nine stellar spectra at different angles converge on a central reference star.",
          -14, 47, "lapis"),
    469: ("arxiv:2110.09316", "GALAXY VELOCITIES",
          "A spiral of stellar knots stretches from cool blue approaching stars to warmer receding stars.",
          19, 41, "violet"),
    470: ("arxiv:2402.12997", "ABSTENTION STOP",
          "A ranking staircase ends in an unoccupied seat under a red stopping bar.",
          -25, 19, "red"),
    471: ("arxiv:2605.18796", "COST VALVE",
          "A calibrated dial controls the cost of a cascade through a pair of unequal pipes.",
          21, 27, "rust"),
    472: ("arxiv:2502.03771", "VERIFIED CACHE",
          "A gold check sits over a stack of retrieved semantic entries in a round archive.",
          -18, 26, "jade"),
    473: ("github:technoetic/agentic-vault", "VAULT NOTEBOOK",
          "A miniature brass safe door protects the leaves of a thick, jade-bound knowledge notebook.",
          29, 43, "jade"),
    474: ("github:aurelio-labs/semantic-router", "INTENT ORBITS",
          "Unequal intent clusters nominate a central semantic route using a bright diagonal connection.",
          -29, 36, "violet"),
    475: ("github:liveontologies/elk-reasoner", "CLASS ANTLERS",
          "A paired inference tree branches into antler-like chains of more specific classes.",
          13, 18, "olive"),
    476: ("url:https://www.kpqc.or.kr/", "KOREAN LATTICE",
          "Blue and red curved inlays meet over a diagonally woven post-quantum lattice.",
          -26, 48, "red"),
    477: ("github:langchain-ai/langgraph-bigtool", "TOOL LIBRARY",
          "A hinged rack carries a fan of different tool handles on a single graph pivot.",
          -24, 38, "olive"),
    478: ("github:lm-sys/routellm", "LEARNED CROSSOVER",
          "Two rails trade lanes around the learned switching point of a paired model router.",
          22, 38, "jade"),
    479: ("github:ontop/ontop", "GRAPH TO TABLE",
          "A virtual knowledge graph descends into a regular field of relational columns.",
          31, 37, "lapis"),
    480: ("github:rdflib/pyshacl", "SHAPE STENCIL",
          "A bright triangular graph token passes through a matching Python validation stencil.",
          -28, 27, "jade"),
    481: ("github:rdf-ext/shacl-engine", "VALIDATION ENGINE",
          "Triples enter a shape engine with two offset flywheels and one common crank.",
          22, 26, "coral"),
    482: ("github:sdm-tib/trav-shacl", "TRAVERSAL PATH",
          "An amber route winds through linked shape clusters and leaves unvisited branches in silver.",
          19, 43, "jade"),
    483: ("github:ulab-uiuc/llmrouter", "ROUTER WORKBENCH",
          "Replaceable decision switches share a common experimental backplane.",
          30, 40, "lapis"),
    484: ("github:vllm-project/semantic-router", "BATCHED ROUTES",
          "Parallel inference batches compress into one semantic intake before fanning out to model lanes.",
          -23, 31, "violet"),
    485: ("github:withmartian/routerbench", "BENCHMARK MATRIX",
          "A high and low field of individual test pillars casts a route across a common benchmark grid.",
          -32, 35, "olive"),
    486: ("url:https://nvd.nist.gov/vuln/detail/CVE-2026-115791", "PATH ADVISORY",
          "A red waypoint interrupts a sequence of search directories under a lifted warning marker.",
          -27, 26, "red"),
    487: ("url:https://nvd.nist.gov/vuln/detail/CVE-2026-88066", "LOOKUP BOUNDARY",
          "Three matching component sockets sit inside a protected arc while a red fourth remains outside.",
          20, 37, "red"),
    488: ("url:https://www.postgresql.org/docs/current/continuous-archiving.html", "ARCHIVE REWIND",
          "A continuous archive tape winds between two reels past a golden recovery point.",
          22, 39, "jade"),
    489: ("url:https://www.rfc-editor.org/info/rfc7296", "IKE EXCHANGE",
          "Two rotating key barrels share a matching half of a central handshake.",
          -29, 32, "jade"),
    490: ("url:https://www.rfc-editor.org/info/rfc7858", "NAME TUNNEL",
          "A name hierarchy enters a sealed TLS tunnel as a single protected query.",
          20, 24, "ice"),
    491: ("url:https://www.rfc-editor.org/info/rfc8484", "WEB RESOLVER",
          "A web envelope carries a nested set of domain labels through an HTTP exchange.",
          -23, 39, "jade"),
    492: ("url:https://www.rfc-editor.org/info/rfc9000", "QUIC STREAMS",
          "Independent colored streams carry interleaved packets past a shared transport collar.",
          -24, 25, "coral"),
    493: ("url:https://www.rfc-editor.org/info/rfc9250", "QUERY MULTIPLEX",
          "Domain beads use distinct QUIC lanes inside a curved resolver manifold.",
          27, 33, "lapis"),
    494: ("url:https://robot.obolibrary.org/examples/release-diff.txt", "RELEASE DIFFERENCE",
          "Removed and added axioms stand proud of two otherwise matching ontology sheets.",
          -22, 44, "jade"),
    495: ("arxiv:2601.06007", "CONTEXT PRESSURE",
          "A growing stack of instruction sheets pushes against a fixed upper byte limit.",
          26, 24, "rust"),
    496: ("arxiv:2606.00920", "VARIANCE COMPONENTS",
          "Repeated measurements cluster within three separate frames under a shared sample scale.",
          -24, 33, "violet"),
    497: ("arxiv:2608.08453", "METADATA TABS",
          "Removable index tabs mark skill descriptions for inspection before loading the full files.",
          20, 26, "olive"),
    498: ("arxiv:2612.07908", "LESSON PROPOSALS",
          "A proposed lesson card hovers between two curved review arms above a stack of existing notes.",
          -30, 26, "jade"),
    499: ("arxiv:2310.12963", "MODEL MIXER",
          "A miniature sound desk combines language model outputs at three different fader settings.",
          -25, 39, "violet"),
    500: ("arxiv:2305.05176", "FRUGAL CASCADE",
          "A stair of decreasing coin stacks leads to a final small-cost answer token.",
          26, 24, "olive"),
    501: ("arxiv:2612.05657", "HARNESS OVERHEAD",
          "Heavy outer test frames expose the overhead around a small central unit of work.",
          -30, 23, "rust"),
    502: ("arxiv:2404.14618", "QUALITY DIAL",
          "A single rotary knob sweeps between a compact economy model and a wider quality model.",
          21, 42, "jade"),
    503: ("arxiv:2611.23334", "RESEARCH MATURITY",
          "Five proof milestones support a laboratory lens focused on the highest level of evidence.",
          28, 25, "lapis"),
    504: ("arxiv:2601.03436", "GLOBAL EVIDENCE",
          "Evidence pinned to the surface of a globe leads to a common central claim.",
          -22, 27, "lapis"),
    505: ("arxiv:2605.12477", "MEMORY TIMELINE",
          "A chain of dated entries returns to the same gold event across distant time windows.",
          16, 29, "violet"),
    506: ("arxiv:2407.10834", "BANDIT SELECTOR",
          "Unequal pull arms fan out from a shared model selector with one rewarded choice.",
          -20, 25, "jade"),
    507: ("arxiv:2604.25345", "PLAUSIBLE ERROR",
          "Two apparently matching assemblies differ by one inverted internal contact.",
          25, 34, "red"),
    508: ("arxiv:2605.11154", "INFORMATION LOSS",
          "A partial binary mosaic measures which pieces survive the reduction to a narrower channel.",
          -28, 40, "ice"),
    509: ("arxiv:2609.35900", "MISSING INFERENCE",
          "A suspended bridge segment reconstructs the hidden step between two visible scientific claims.",
          24, 26, "rust"),
    510: ("github:aksw/rdfunit", "RDF UNIT TESTS",
          "A row of RDF triples is checked by individual indicator lamps, with one anomalous result.",
          22, 39, "jade"),
    511: ("url:https://jena.apache.org/", "TRIPLE STORE",
          "Graph nodes emerge from a ceramic triple store through three separate query apertures.",
          -20, 32, "lapis"),
    512: ("github:berriai/litellm", "FALLBACK CIRCUIT",
          "A first relay disengages while a second model takes over on a brass bypass.",
          19, 31, "coral"),
    513: ("github:nikhil-mukund/marvel", "EVIDENCE WORKSPACE",
          "A rotating clamp holds three evidence cards open for cross-document review.",
          21, 31, "olive"),
    514: ("github:oeg-upm/astrea", "SHAPE TRANSLATOR",
          "An ontology fan turns into a stack of discrete constraint plates beneath a brass press.",
          -29, 29, "jade"),
    515: ("github:ontodev/robot", "ONTOLOGY ASSEMBLY",
          "An articulated ontology work arm moves a class node from a rack to a graph.",
          -26, 22, "ice"),
    516: ("github:rdflib/owl-rl", "RULE CLOSURE",
          "A chain of inferred relations closes a ring around a compact reasoning core.",
          21, 39, "violet"),
    517: ("github:topquadrant/shacl", "CONSTRAINT QUADRANTS",
          "Four conformance fixtures share a single validation plane with an elevated mismatch.",
          -23, 39, "jade"),
    518: ("url:https://deploymentsafety.openai.com/gpt-6-3-astra", "WARNING PAIRS",
          "Two brass tracks meet matched checkpoints. One barrier stays lowered while the other opens for an approved continuation.",
          -19, 36, "coral"),
    519: ("arxiv:2612.11578", "CUBE SYMMETRY",
          "Two alternating classes of vertices surround the luminous center of a wire cube with mirrored longitude circles.",
          35, 24, "lapis"),
    520: ("github:google-research/symmetric-q-stability-lean", "PROOF INTERVALS",
          "A single ivory proof segment hovers over its socket in an ordered sequence of jade interval certificates.",
          21, 27, "jade"),
    521: ("url:https://www.usenix.org/conference/osdi24/presentation/jiang", "EQUIVALENT FORMS",
          "Two expression arms split around a trivalent jade prism with distinct transform beads and reconverge on one balanced outcome.",
          -26, 33, "ice"),
    522: ("arxiv:2612.13980", "HANDOFF IDENTITY",
          "Three hex-pedestal agent markers stand on one dark deck, linked by a brass correlation rail with distinct identity spheres.",
          -22, 34, "jade"),
    523: ("arxiv:2611.07483", "SIGNED REQUIREMENTS",
          "An ivory source prism passes through a perforated gold seal ring into a jade decision block guarded by a crimson sentinel.",
          24, 29, "gold"),
    524: ("arxiv:2612.06851", "DELAYED DRIFT",
          "Four quarantined coral beads sit ringed below an elevated golden spine of verified mint pearls.",
          -18, 35, "coral"),
    525: ("arxiv:2610.36523", "TWO-TRACK TAKEOVER",
          "Two luminous tracks fork from one handoff hub, separating jade evidence recovery from coral state continuation.",
          28, 31, "jade"),
    526: ("arxiv:2610.30656", "NOVELTY TRIAGE",
          "Three ringed anomaly orbs rise on silver stems above an ordered grid of dark catalog tiles for bounded review.",
          -31, 37, "ice"),
    527: ("arxiv:2609.04322", "MULTI-CATALOG ARRAY",
          "Four concentric color bands stack cleanly around one brass axis so conflicting measurements remain distinct.",
          19, 32, "lapis"),
    528: ("url:https://astroq.us/parallax", "PREREGISTERED LAB",
          "Nine orbital stage beads circle a central locked observatory drum with a gold lock marker and coral circuit gate.",
          -27, 36, "gold"),
    529: ("github:eugeniughelbur/obsidian-second-brain", "CREW LOGBOOK",
          "Five alternating ivory and ice ledger plates thread onto twin brass binding spines for shared multi-agent records.",
          23, 30, "jade"),
    530: ("arxiv:2603.22455", "SKILL BODIES",
          "A long rack of short ivory skill plates leaves one gap where a full-height jade plate rises through two gold indexing hoops, so the whole body serves as retrieval evidence.",
          -24, 30, "lapis"),
    531: ("arxiv:2611.21384", "COMPENSATED THRESHOLD",
          "Five tilted silver rings wobble around a post below a gold gate set higher by a safety margin, with accepted jade beads above it and rejected coral beads on the drum below.",
          22, 31, "gold"),
    532: ("arxiv:2402.19313", "CHIRP CALIBRATION",
          "A mint inspiral tightens around a luminous merging pair above concentric ice and lapis ripples, while a nearby detector post carries one enlarged gold collar as its calibrated threshold.",
          -18, 36, "ice"),
    533: ("arxiv:2602.10178", "LOOK-ELSEWHERE",
          "Eighteen scattered ice probes and one tall coral fluke rise from a hexagonal olive field, and the fluke still stops below a raised gold hoop that accounts for every place searched.",
          27, 33, "coral"),
    534: ("arxiv:2611.24324", "TIMEOUT CASCADE",
          "A small ice attempt sits on a ticked dial whose coral arc marks its time slice, and a silver arc carries the task onward to a large gold sphere on a heavy bronze hexagonal block.",
          -24, 32, "ice"),
    535: ("arxiv:2508.21141", "BUDGET HOPPER",
          "A lapis hopper holds a fixed handful of gold beads above a coral gate whose three silver chutes feed cream cups of rising cost, while a curved jade sleeve on the middle chute pre-shapes where the spending flows.",
          -24, 32, "gold"),
    536: ("arxiv:2610.23249", "UNEVEN ESCALATION",
          "Three coloured language lanes pass under one gold threshold gate and climb to a large ice sphere through tubes of very different thickness, so a single cutoff sends unequal traffic to the costly model.",
          -24, 32, "ice"),
    537: ("arxiv:2510.02554", "TOOL LURE",
          "A rack of ivory tool plaques holds one taller gilded plaque crowned by an ember lure, and the brass selector arm overhead bends toward the embellished plaque instead of the plain ones.",
          22, 30, "gold"),
    538: ("doi:10.1145/3143561", "ORDER INVARIANCE",
          "Two flat silver rings thread the same violet, olive, rose and ember beads in different orders, and one gold arch rises from both to a single shared mint verdict sphere.",
          18, 34, "violet"),
    539: ("doi:10.1002/sim.8086", "SIMULATION PRECISION",
          "Violet repetition beads wind up a conical helix around a brass spindle and tighten into a narrow gold band, showing precision growing with the number of simulated runs.",
          26, 34, "lapis"),
    540: ("arxiv:2608.00183", "PAIRED FUSION",
          "Five brass trays each pair an ivory block with a jade sphere on one level gold link, gold coins between the trays tilt alternately toward either side, and the row ends at an empty carbon plinth, so the two fusion methods are compared unit by unit with a sign-flip check and no winner is crowned.",
          20, 33, "gold"),
    541: ("arxiv:2510.00202", "FLIP ROBUSTNESS",
          "A stepped blue arena rings a central gold route pointer with eight perturbed copies whose small pointers all agree except one coral pointer that flips away.",
          18, 38, "violet"),
    542: ("github:routeworks/routerarena", "ROUTE STABILITY",
          "Five jittered prompt beads converge on one brass fork inside a ticked arena disc, and only one variant flips onto a thin coral route away from the jade choice.",
          -24, 34, "ice"),
    543: ("url:https://docs.python.org/3/library/random.html", "SEEDED REPLAY",
          "A small ember seed on a carbon block feeds two stacked jittered silver strands through one silver fork, the upper an exact raised copy of the lower, with thin silver rungs joining each cream, gold and ice bead to its identical twin.",
          -16, 30, "coral"),
    544: ("arxiv:2604.00136", "FADING COUNTS",
          "Jade and coral count beads wind out in twin gold-threaded spirals from a glowing hub on a silver post, each bead geometrically smaller than the last so older feedback fades.",
          18, 38, "jade"),
    545: ("arxiv:2210.11934", "CONVEX BLEND",
          "Ice and gold score beads climb rods inside matching silver min-max frames while a cream beam balanced on a central brass prism blends them into one jade sphere.",
          -20, 28, "gold"),
    546: ("github:gitleaks/gitleaks", "PREFIX RULES",
          "An arched silver comb hangs nine gold prongs over the heads of a fan of four cream tokens and one ice token, and only the raised ice token on silver posts lifts its coral hexagonal head around a prong while the square silver heads below miss, so a token matches only by its anchored prefix.",
          -18, 38, "coral"),
    547: ("github:yelp/detect-secrets", "URI CREDENTIAL",
          "A lapis address tube arches between two dark piers, and between a gold separator collar and a silver one it hides a coral bead caught in crossed coral hoops.",
          -14, 26, "lapis"),
    548: ("arxiv:2509.04664", "CONFIDENCE BAR",
          "A jade bead clears a gold high-jump bar set at the target height on two graduated silver posts and drops into a small jade cup, while a wider and taller coral tub waits for a wrong answer and an empty carbon dish beside the start stands for abstaining at zero.",
          -12, 30, "jade"),
    549: ("arxiv:2407.18370", "FIXED SEQUENCE",
          "A silver rail slopes down from a brass mast through seven evenly spaced hoops set in advance; a gold bead has cleared the jade-collared hoops and halts at a coral hoop whose short side spur leads to a star for escalation.",
          -14, 30, "jade"),
    550: ("arxiv:2605.27752", "PROTOCOL SPREAD",
          "One ice sphere sits at the centre of a dark triangular slab while a hexagonal, a square and a round channel run to the three corners, each holding a matching gold slider at a different distance from the same answer.",
          -30, 40, "ice"),
    551: ("url:https://peps.python.org/pep-0578", "AUDIT HOOK",
          "Mixed event beads slide along a straight silver rail through an open gold listening ring whose tap feeds a stacked ivory log without stopping the flow.",
          22, 30, "jade"),
    552: ("doi:10.1016/j.cosrev.2010.09.009", "WITNESS CHECK",
          "A violet algorithm block emits a gold output sphere and a bronze hexagonal witness token, both threaded into a separate ticked checker ring with a mint confirmation core.",
          -28, 33, "coral"),
    553: ("doi:10.21105/joss.01891", "CASE SHRINKING",
          "Tiers of ivory cubes shrink from twelve to one while deleted dark chunks drift aside, keeping a single coral failing cube aligned through every tier.",
          18, 30, "jade"),
    554: ("arxiv:2504.19793", "PLANTED DECOY",
          "A woven nest of tilted brass and bronze hoops holds five identical ice eggs and one larger planted coral egg, which a pair of gold tongs reaches in to pick.",
          -22, 34, "coral"),
    555: ("arxiv:2506.08837", "FIXED CHOICES",
          "A sealed ink housing sends one brass arc to lift a single gold token from a lapis tray of fixed shaped sockets.",
          22, 30, "lapis"),
    556: ("arxiv:2608.09140", "COMBINED CLUES",
          "Three overlapping gold, jade and coral hoops over a field of anonymous ivory beads isolate one ember bead while a silver name tag lies set aside.",
          -16, 38, "ice"),
    557: ("arxiv:2601.07206", "LEVEL BASELINES",
          "A jade router sphere, a cream cube and a silver cylinder of equal height hold up one level triangular gold frame whose centred bubble vial shows no gain claimed over the plain baselines.",
          22, 38, "jade"),
    558: ("arxiv:2611.34112", "SPARSE ALLOCATION",
          "A star lamp inspects the inlet of a silver manifold whose nine taps in three groups stay capped in carbon except four that release glowing drops into their trays.",
          -22, 30, "gold"),
    559: ("doi:10.1103/physrevlett.93.211301", "BLIND ANALYSIS",
          "A gold cut laid across an open silver dish of mint and ice calibration beads is carried by a thin silver arch over a glass wall to the same line on a closed lapis canister, where a gold strap and a red seal keep the lid shut.",
          -22, 30, "gold"),
    560: ("doi:10.1016/s0268-4012(03)00066-5", "LOT GENEALOGY",
          "One brass bobbin feeds two smaller spools and three finished, banded assemblies. Jade and orange wires identify which child batches share a physical parent.",
          -18, 34, "jade"),
    561: ("doi:10.1145/2815400.2815416", "COMPLETION RECEIPT",
          "Two equal ivory request discs approach a single brass gate which fastens one notched receipt to a single jade record, with a glowing pin passing through both layers.",
          19, 27, "coral"),
    562: ("doi:10.4230/lipics.time.2018.2", "SHIPMENT INSTANT",
          "A luminous crosspiece on a silver gantry marks one instant across three parallel timelines, each of whose divided intervals has a gold rivet at the intersection.",
          -23, 47, "lapis"),
    563: ("doi:10.3390/fi18100549", "CORRECTION TARGET",
          "A rose correction pin above four identical event cylinders trails a red lead back past the latest cylinder to its intended, ringed predecessor.",
          20, 30, "jade"),
    564: ("doi:10.1016/j.jfoodeng.2004.05.074", "BATCH DISPERSION",
          "A tipped drum on an inclined chute delivers glowing orange portions to only three of six porcelain cups, revealing the extent of a dispersed lot.",
          -18, 40, "coral"),
    565: ("github:inventree/inventree", "STOCK DIVISION",
          "An exploded inventory pallet with two offset stacks carries matching orange tags on a parent bundle and its separated child trays.",
          23, 31, "coral"),
    566: ("github:aws-powertools/powertools-lambda-python", "REPLAY CHECK",
          "A two-pronged brass key pairs up with a pair of payload gauges. The same key can turn the mint disc but stalls at a differently notched red disc.",
          -26, 39, "jade"),
    567: ("github:xocolatl/periods", "PERIOD BOUNDARIES",
          "A gold measure bridges adjoining violet and blue plates in the front row while a single continuous green plate spans the full measure behind them.",
          16, 39, "lapis"),
    568: ("github:gs1/gs1-syntax-dictionary", "BARCODE FIELDS",
          "Five bands of alternating ink bars of different lengths sit on an ivory stock tag with a gold eyelet, a trailing loop and coloured field stops.",
          -26, 54, "coral"),
    569: ("github:gs1/gs1-syntax-engine", "CHARACTER SET",
          "A jade rotary type wheel spreads its ivory keys around a central axle as a single red element is set aside by a sprung brass arm.",
          25, 42, "jade"),
    570: ("github:openepcis/openepcis-test-resources", "TRANSFORMATION EXAMPLES",
          "A hinged specimen case opens on a set of pale input balls opposite a matching finished product. The second lid holds small rings for corrected records.",
          -24, 39, "coral"),
    571: ("github:openepcis/openepcis-event-sentry", "PROFILE SCREEN",
          "Three tracking tokens pass under a broad plain arch toward a second smaller bronze arch with a precisely sized opening and its own light sensor.",
          19, 29, "lapis"),
    572: ("github:gs1/epcis", "SCHEMA SLOTS",
          "A brass rectangular stencil suspended above an indigo tray has three different open bays corresponding to a disc, a box and a matching violet triangle below.",
          -20, 40, "jade"),
    573: ("url:https://ref.gs1.org/standards/epcis/2.0.1", "PRODUCT TRANSFORMATION",
          "A coral strip and a brass rod feed a jade conversion chamber, emerging on the other side as two spools with orange winding and brass cores.",
          -23, 29, "gold"),
    574: ("url:https://ref.gs1.org/standards/genspecs", "ITEM IDENTIFIERS",
          "A single strapped freight box carries five colour coded hanging plaques along its near face. Individually placed pins identify fields on each plaque.",
          24, 28, "ice"),
    575: ("url:https://www.rfc-editor.org/rfc/rfc9562", "TIME ORDERED UUID",
          "An ivory clock head with two dark hands feeds a straight row of sixteen brass and blue byte tiles, with six time tiles and a highlighted version nibble.",
          -16, 42, "lapis"),
    576: ("url:https://www.postgresql.org/docs/17/queries-with.html", "RECURSIVE WALK",
          "A branching silver staircase joins six landing pads. One path reaches a bright upper step while a red cable curls back to an earlier landing beside a stop bead.",
          -24, 33, "lapis"),
    577: ("url:https://www.postgresql.org/docs/17/btree-gist.html", "EXCLUSION INDEX",
          "A three-level brass index forks into leaf trays of disjoint jade intervals, with a tilted scarlet bar held above a conflicting range.",
          18, 34, "coral"),
    578: ("url:https://www.postgresql.org/docs/17/monitoring-stats.html", "CHECKPOINT METERS",
          "Two different-sized needles sit on twin counter dials, with a spill of blue input beads on one side and a stack of checkpoint plates on the other.",
          -17, 30, "ice"),
    579: ("url:https://www.postgresql.org/docs/17/release-17.html", "SEVENTEEN SETTINGS",
          "Seventeen silver detents on a curved brass scale surround four vertical adjustment levers of different heights in a blue console.",
          23, 40, "jade"),
    580: ("url:https://www.postgresql.org/docs/17/explicit-locking.html", "ADVISORY LOCK",
          "Two opposed handles slide on a silver guide. One jade carriage occupies a shared notch, holding back a coral carriage with a lowered brass latch.",
          -25, 30, "coral"),
    581: ("url:https://www.postgresql.org/docs/17/sql-createtrigger.html", "TRIGGER TIMING",
          "Before and after a central turquoise event roller, two copper trip levers hover at different heights over a toothed conveyor strip.",
          18, 33, "lapis"),
    582: ("url:https://www.postgresql.org/docs/18/sql-createtable.html", "TEMPORAL COVERAGE",
          "The teeth of three interlocking brass period segments fill a continuous interval beneath one long silver referencing bridge.",
          -19, 38, "gold"),
    583: ("github:pgpartman/pg_partman", "PARTITION RANGES",
          "A stack of four tabbed range drawers fans out from a common hinge. One pale new tray waits above the next allocation slot.",
          23, 31, "ice"),
    584: ("url:https://www.pgbouncer.org/config.html", "CONNECTION POOL",
          "A knot of six bent client leads meets a common gold manifold, with just two stout blue database couplers on the far side.",
          -20, 36, "lapis"),
    585: ("url:https://patroni.readthedocs.io/", "LEADER LEASE",
          "Three small server towers stand around a raised connecting ring. A single three-pointed gold crown identifies the current lease holder.",
          21, 28, "jade"),
    586: ("url:https://pgbackrest.org/configuration.html", "BACKUP RETENTION",
          "A threaded archive spindle carries three compressed ivory bundles inside a brass frame. An older bundle sits outside the frame on its own tray.",
          -17, 34, "gold"),
    587: ("github:prometheus-community/postgres_exporter", "REPLICA LAG",
          "A small gauge taps the vertical difference between a leading column of jade commits and a shorter indigo replica stack, with the missing pair outlined in brass.",
          24, 26, "ice"),
    588: ("url:https://www.psycopg.org/psycopg3/docs", "COPY STREAM",
          "Two gold connector halves face each other along a rigid transparent path of silver guide rails carrying a batch of turquoise and white row blocks.",
          -17, 32, "coral"),
    589: ("url:https://www.sqlite.org/wal.html", "WRITE AHEAD LOG",
          "A long fanfold of orange log plates joins the nearest edge of a dark file block. A silver transfer bar crosses the fold at the checkpoint.",
          21, 38, "coral"),
    590: ("doi:10.1287/opre.2021.2135", "ALWAYS VALID",
          "Two narrowing gold rails guide seven concentric inspection rings above a dark slate base toward a glowing terminal bead.",
          -22, 31, "jade"),
    591: ("url:https://scikit-learn.org/1.8/modules/calibration.html", "CALIBRATION BENCH",
          "Four coloured calibration curves bow gently around a straight silver diagonal on an obsidian bench.",
          24, 34, "lapis"),
    592: ("github:betacal/python", "BETA CURVE",
          "A thick brass S-arch links two dark end drums while three coloured parameter rings stand on silver stems along its bend.",
          -19, 28, "gold"),
    593: ("url:https://pypi.org/project/dcurves/0.0.3", "DECISION CURVE",
          "A sweeping jade net-benefit curve rises cleanly above crossed silver and coral baseline bars on gold measurement pins.",
          23, 30, "jade"),
    594: ("github:st-tech/zr-obp", "BANDIT PIPELINE",
          "Three ringed propensity collars ride a central silver rail while alternating coral and ivory logged outcomes branch to either side.",
          -25, 33, "lapis"),
    595: ("github:gostevehoward/confseq", "CONFIDENCE SEQUENCE",
          "Twin jade and coral wealth ribbons taper across nine dark observation slats flanking a line of bone beads.",
          20, 36, "coral"),
    596: ("arxiv:1211.0025", "VENN ABERS",
          "Two parallel staircases of blue and green isotonic tiles are linked by fine gold tie rods carrying a luminous centre bead.",
          -24, 34, "jade"),
    597: ("arxiv:1511.00213", "INDUCTIVE INTERVAL",
          "A gold dividing post separates a dark calibration block from a blue validation slab bridged by four silver interval rods.",
          22, 32, "lapis"),
    598: ("github:ip200/venn-abers", "INTERVAL WRAPPER",
          "Three tilted brass, jade and gold rings orbit an ivory probability sphere flanked by twin lower and upper endpoint beads.",
          -20, 30, "gold"),
    599: ("github:ptocca/vennabers", "DUAL ISOTONIC",
          "Six pairs of stepped blue and jade prisms rise in tandem, each joined at the top by a sloped gold interval rod.",
          26, 33, "jade"),
    600: ("arxiv:2011.10124", "DUAL PACING",
          "A tilted silver balance beam carries a coral spend pan and a jade budget pan regulated by a sliding gold dual ring.",
          -23, 29, "coral"),
    601: ("arxiv:2611.05835", "TAIL BUDGET",
          "Six blue cost pillars step gradually toward one tall coral tail column guarded by an upright gold threshold post and glowing ring.",
          21, 31, "coral"),
    602: ("arxiv:2610.11074", "BUDGET LEARNING",
          "A coiled brass helix winds between two dark end caps around a jade core encircled by a gold pacing ring.",
          -21, 32, "gold"),
    603: ("github:aangelopoulos/ltt", "RISK CONTROL",
          "Opposing rows of jade and coral risk posts converge on a single gold central gate topped with a mint passing beacon.",
          24, 34, "jade"),
    604: ("github:scikit-learn-contrib/mapie", "INTERVAL GRID",
          "A calibrated fifteen-tile grid rises diagonally from indigo to jade pillars with gold rings marking two certified grid points.",
          -26, 38, "lapis"),
    605: ("arxiv:1710.04087", "LOCAL SCALING",
          "Seven jade neighbour discs on a golden ring pull outward around a central coral hub sphere to normalize its reach.",
          19, 36, "jade"),
    606: ("arxiv:2112.12777", "QUERYBANK NORM",
          "Six silver rays fan from a blue querybank block through a gold softmax collar toward one highlighted mint retrieval bead.",
          -22, 31, "ice"),
    607: ("github:varir/scikit-hubness", "HUBNESS METER",
          "Four modest jade bars and one towering coral hub column stand inside a graduated dial swept by a gold skewness pointer.",
          25, 35, "coral"),
    608: ("arxiv:2203.03532", "CHANGE DETECTOR",
          "Five low blue pre-change columns jump abruptly into three rising coral bars beside a tall gold alarm spire.",
          -21, 29, "coral"),
    609: ("arxiv:2105.01714", "FEATURE DRIFT",
          "A vertical gold divider separates a rising jade baseline histogram from an inverted coral recent-half distribution.",
          22, 33, "jade"),
    610: ("arxiv:2307.16895", "CONFORMAL PID",
          "Three stacked blue, jade and gold feedback hoops climb a vertical silver spindle with offset indicator beads.",
          -19, 30, "lapis"),
    611: ("arxiv:2106.00170", "ADAPTIVE CONFORMAL",
          "Six alternating jade and blue blocks slide smoothly along twin silver rails with small golden threshold hoops.",
          23, 32, "jade"),
    612: ("github:online-ml/river", "STREAM DRIFT",
          "A sinuous ice-blue stream ribbon weaves over dark and coral riverbed discs through a circular gold drift gauge.",
          -24, 34, "ice"),
    613: ("arxiv:1507.02646", "PARETO TAIL",
          "A curving brass curve climbs steeply through five discs turning from jade to coral past a golden tail-threshold rod.",
          20, 30, "coral"),
    614: ("arxiv:1612.01205", "SWITCH ESTIMATOR",
          "A silver input rail splits at a gold rotary switch between a jade doubly-robust branch and a coral direct-model branch.",
          -25, 37, "jade"),
    615: ("arxiv:2102.09540", "POLICY SEQUENCE",
          "Five rising indicator posts march toward a golden archway where the final mint beacon clears the promotion gate.",
          22, 31, "jade"),
    616: ("arxiv:2210.10768", "ONLINE BANDIT",
          "Six interlocking jade and gold rings form a causal chain braced from below by angled silver struts.",
          -20, 32, "lapis"),
    617: ("github:vowpalwabbit/estimators", "OFFPOLICY BOUNDS",
          "Opposed brass caliper brackets enclose five horizontal silver tracks holding blue and jade estimator beads.",
          24, 33, "gold"),
    618: ("url:https://kyberslash.cr.yp.to/", "DIVISION TIMING",
          "Six radial bars stand on a ticked slate timing dial where one tall coral outlier bar exposes a secret-dependent division spike.",
          -23, 34, "coral"),
    619: ("url:https://csrc.nist.gov/projects/post-quantum-cryptography", "DRAFT WATCHLIST",
          "Three finalized jade standard blocks stand clear while two brass candidate drums sit ringed inside a silver quarantine loop.",
          21, 31, "lapis"),
    620: ("url:https://nodejs.org/api/permissions.html", "PERMISSION BOUNDARY",
          "Four blue containment walls surround a jade runtime core on gold rays while a coral wildcard probe pierces an outer corner.",
          -26, 36, "lapis"),
    621: ("url:https://nvd.nist.gov/vuln/detail/CVE-2026-142201", "NULL PARAMETER",
          "A silver startup wire threads six protocol blocks, passing through a gold barrier ring around one coral NUL-byte splice.",
          19, 29, "coral"),
    622: ("url:https://www.postgresql.org/docs/18/runtime-config-client.html", "EXTENSION PATH",
          "Four ordered search-path blocks align along a silver rail, with a ringed coral writable block shadowing two mint system blocks behind it.",
          -22, 33, "coral"),
    623: ("url:https://www.postgresql.org/docs/18/auth-oauth.html", "BEARER HANDSHAKE",
          "Two gold-collared client and server drums exchange a glowing mint bearer token through five concentric silver TLS rings.",
          24, 30, "jade"),
    624: ("url:https://www.postgresql.org/support/security", "SECURITY BULLETIN",
          "Five curved advisory drums of varying height surround a tall central gold beacon pillar on a dark circular plinth.",
          -20, 35, "lapis"),
    625: ("url:https://datatracker.ietf.org/doc/draft-ietf-cose-pqc-kem", "COSE ENCAPSULATION",
          "A compact blue cylindrical capsule banded by twin gold rings and six silver ribs seals a glowing mint key core.",
          22, 31, "ice"),
    626: ("url:https://datatracker.ietf.org/doc/draft-ietf-jose-hpke-pq-pqt", "HYBRID ENVELOPE",
          "Three stepped slate, blue and jade header plates support crossed gold and coral HPKE rings around a luminous star core.",
          -25, 34, "lapis"),
    627: ("url:https://datatracker.ietf.org/doc/draft-ietf-jose-pq-composite-sigs", "COMPOSITE SIGNATURE",
          "Twin jade and blue signing drums stand coupled by a rigid brass bridge topped with a coral lock disc and mint witness bead.",
          20, 32, "jade"),
    628: ("url:https://datatracker.ietf.org/doc/draft-ietf-lamps-pq-composite-kem", "DUAL ENCAPSULATION",
          "Interlocked vertical jade and blue KEM rings sit centered inside a horizontal gold binding ring around a shared mint sphere.",
          -24, 30, "jade"),
    629: ("url:https://datatracker.ietf.org/doc/draft-ietf-plants-merkle-tree-certs", "MERKLE CERTIFICATE",
          "Four blue leaf tiles join upward in silver pairs through two jade checkpoint nodes to a single gold root disc.",
          23, 33, "gold"),
    630: ("url:https://datatracker.ietf.org/doc/draft-ietf-tls-mlkem", "PURE AGREEMENT",
          "Eight alternating jade and ice lattice posts rise inside twin silver and brass hoops orbiting a luminous star center.",
          -21, 35, "ice"),
    631: ("url:https://datatracker.ietf.org/doc/draft-irtf-cfrg-hybrid-kems", "HYBRID COMBINER",
          "Two raised blue and jade input drums feed silver channels into one central gold combiner collar above a single mint output.",
          25, 29, "gold"),
    632: ("url:https://datatracker.ietf.org/doc/draft-westerbaan-dnssec-mldsa", "ZONE SIGNATURE",
          "Four stepped concentric DNS zone discs climb a central silver spindle crowned by an upright gold ML-DSA verification ring.",
          -19, 34, "jade"),
    633: ("url:https://www.iana.org/assignments/dns-sec-alg-numbers/dns-sec-alg-numbers.xhtml", "ALGORITHM EIGHTEEN",
          "Eighteen numbered posts ring an obsidian registry dial where a coral pointer singles out the elevated eighteenth gold post.",
          26, 36, "gold"),
    634: ("url:https://www.rfc-editor.org/info/rfc9807", "OPAQUE EXCHANGE",
          "Blue and jade authentication chambers face each other across an opaque obsidian barrier disc ringed in gold beneath a star beacon.",
          -22, 31, "lapis"),
    635: ("url:https://datatracker.ietf.org/doc/draft-ietf-tls-esni", "ENCRYPTED HELLO",
          "A dark outer TLS cloak shell banded in gold completely encloses an inner jade ClientHello barrel carrying a mint payload bead.",
          21, 29, "jade"),
    636: ("url:https://www.rfc-editor.org/info/rfc9980", "OPENPGP QUANTUM",
          "A heavy brass keyring links three jade, blue and coral subkey drums with gold eyelets around a central ivory trust sphere.",
          -24, 33, "gold"),
    637: ("url:https://eprint.iacr.org/2026/2124", "FLOAT LEAKAGE",
          "Seven raised mantissa blocks cross a gold gauge ring where three coral blocks drip glowing ember droplets onto the dark base.",
          23, 30, "coral"),
    638: ("url:https://eprint.iacr.org/2026/2656", "SAMPLER LEAKAGE",
          "Paired blue and jade discrete sampler funnels converge through coral side-channel stems onto a glowing ember recovery ring.",
          -21, 34, "coral"),
    639: ("url:https://eprint.iacr.org/2025/276", "MASKED NONCE",
          "Six interlocking jade chain links span a silver bar with one thinned coral link spotlighted by an overhead ember probe.",
          24, 32, "coral"),
    640: ("url:https://eprint.iacr.org/2026/2865", "SINGLE TRACE",
          "A single undulating coral NTT power-trace wave threads eight vertical silver clock pins through a gold inference ring.",
          -25, 31, "coral"),
    641: ("url:https://eprint.iacr.org/2025/1629", "CONCEALED LATTICE",
          "A nine-post silver lattice grid framed by twin gold rings conceals one central coral defect bead among eight blue nodes.",
          22, 35, "lapis"),
    642: ("url:https://eprint.iacr.org/2025/904", "HEDGED GUARD",
          "A thick jade hedged ring crowned in gold shields a mint signing core while deflecting an incoming coral fault-injection bolt.",
          -20, 32, "jade"),
    643: ("url:https://eprint.iacr.org/2026/070", "FAILURE ORACLE",
          "Six outer blue query drums and three inner coral failure nodes wire upward along silver and gold struts to an ember oracle sphere.",
          25, 34, "coral"),
    644: ("github:aws/aws-lc", "VERIFIED CRYPTO",
          "Four stepped brass and jade cryptographic layers stack between twin silver guide rods under a golden FIPS verification ring.",
          -22, 33, "jade"),
    645: ("url:https://cloudnative-pg.io/", "IMMUTABLE VOLUME",
          "Four coaxial slate, blue, jade and ice OCI image discs lock onto a vertical silver mount spindle under a gold digest collar.",
          20, 31, "ice"),
    646: ("github:cryspen/libcrux", "PROOF BOUNDARY",
          "A gold-pinned jade verified source block faces a dark carbon binary block across a raised coral scope-boundary frame.",
          -24, 30, "jade"),
    647: ("github:cyclonedx/cdxgen", "CRYPTO INVENTORY",
          "Five multicolored source-module blocks orbit an obsidian base and wire into a central golden CBOM hub ring.",
          23, 34, "lapis"),
    648: ("url:https://gitlab.com/dalibo/postgresql_anonymizer", "MASKING SHIELD",
          "Five blue data columns sit beneath an overhanging row of jade and brass masking baffles suspended from a gold rail.",
          -19, 32, "jade"),
    649: ("github:knex/knex", "ENUM GUARD",
          "Five vertical enum value drums run between twin silver DDL rails where a gold collar isolates one coral unescaped entry.",
          22, 31, "coral"),
    650: ("github:open-telemetry/opentelemetry-js-contrib", "SPAN REDACTION",
          "Five tiered blue, ice and coral trace-span bars pass beneath a heavy obsidian redaction plate strapped in gold.",
          -23, 35, "ice"),
    651: ("github:oreparaz/dudect", "CONSTANT TIMING",
          "Twin parallel jade and ice bell-curve timing tubes arch identically over a dark bench bisected by a gold t-statistic post.",
          21, 30, "jade"),
    652: ("github:panva/jose", "TOKEN KEYPAIR",
          "Three coaxial blue header, jade payload and gold ML-DSA signature drums thread a rigid silver axis with brass couplers.",
          -25, 32, "gold"),
    653: ("github:percona/pg_tde", "STORAGE ENCRYPTION",
          "Three stacked disk-block plates sit below a coral boundary ring that separates them from a gold-banded jade application envelope above.",
          24, 33, "jade"),
    654: ("url:https://www.pgadmin.org/", "ADMIN GATEWAY",
          "Four console blocks sit on a dark deck beneath a gold authentication bar where an ember ring flags one tall coral Kerberos gate.",
          -21, 31, "lapis"),
    655: ("github:pgvector/pgvector", "VECTOR INDEX",
          "Three color-coded jade, blue and ice centroid spheres radiate fine silver neighborhood spokes inside a shared golden index hoop.",
          22, 36, "ice"),
    656: ("github:pqca/cbomkit", "BILL SCANNER",
          "Five silver scan beams cross from a blue repository block through a vertical gold aperture into stepped jade and brass inventory bars.",
          -24, 31, "gold"),
    657: ("github:prisma/prisma", "OPERATOR FILTER",
          "A gold-rimmed blue sieve ring drops eight silver filter bars onto a jade base, holding an untrusted coral operator orb above the mesh.",
          19, 33, "jade"),
    658: ("github:timescale/pgvectorscale", "DISKANN GRAPH",
          "Concentric blue and jade graph rings connect eight outer nodes to inner shortcuts by silver chords around a central gold hub.",
          -23, 35, "lapis"),
    659: ("github:typeorm/typeorm", "QUERY SANITIZER",
          "Five gate blocks ride between twin brass rails where a tall central gold sanitizer turns an incoming coral bead into a mint output.",
          25, 29, "jade"),
    660: ("url:https://www.wolfssl.com/", "PARTIAL COMPARE",
          "Five matching jade byte blocks stand pinned in gold beside three shortened coral tail blocks separated by an ember oracle divider.",
          -20, 32, "coral"),
    661: ("github:oxigraph/oxigraph", "CANONICAL DIGEST",
          "Three tilted obsidian, blue and jade triple hoops orbit a vertical silver canonicalization shaft crowned by a glowing mint digest sphere.",
          22, 33, "jade"),
    662: ("github:pwin/semopssystem", "POSITIVE SHACL",
          "Three geared brass validation drums carry mint positive-control beads along a silver rail while a fourth coral rule drum glows ember.",
          -24, 30, "gold"),
    663: ("url:https://www.w3.org/TR/shacl12-core", "CORE DRAFT",
          "Stepped blue and ice specification discs radiate six silver constraint spokes toward a central gold targetWhere hub and mint beacon.",
          20, 35, "lapis"),
    664: ("url:https://www.w3.org/TR/shacl12-node-expr", "NODE EXPRESSIONS",
          "Three blue input spheres channel along sweeping silver curves through a gold operator collar into one raised mint derived-value orb.",
          -22, 31, "ice"),
    665: ("url:https://www.w3.org/TR/shacl12-inference-rules", "INFERENCE RULES",
          "A sweeping brass rule arch spans from a dark premise tray through a gold inference collar to three stepped jade entailed columns.",
          24, 32, "jade"),
    666: ("url:https://www.w3.org/TR/shacl12-sparql", "SPARQL SHAPES",
          "Five alternating ice and blue query bars rest on an octagonal slate plinth inside a vertical gold hoop beside an ember guard post.",
          -25, 34, "lapis"),
    667: ("url:https://www.usenix.org/conference/osdi26/presentation/lin-li", "VALUE SEMANTICS",
          "Twin silver balance rails pair jade original and blue rewritten value drums across a central gold pivot topped with a mint null bead.",
          19, 30, "jade"),
    668: ("github:linli1724647576/valscope", "METAMORPHIC VALVES",
          "Three brass and gold valve drums straddle a silver pipeline linking an ice input sphere to a matching jade metamorphic output sphere.",
          -21, 29, "gold"),
    669: ("doi:10.1145/3802053", "PREPARED CACHE",
          "Parallel blue generic-plan and jade custom-plan barrels sit inside a brass cache cradle pierced by a shared golden parameter shaft.",
          23, 33, "lapis"),
    670: ("doi:10.14778/3659437.3659445", "RAW METADATA",
          "Three brass-collared blue indexed slabs face an unadorned cream raw-table block across a golden differential comparison bridge.",
          -23, 31, "ice"),
    671: ("arxiv:2608.15709", "ORDER TIEBREAKER",
          "Descending blue rank columns meet two equal-height coral tied boundary pillars split by a tall gold primary-key tiebreaker pin.",
          25, 32, "coral"),
    672: ("arxiv:2406.08018", "FOL PREFLIGHT",
          "Opposed blue lower-bound and coral upper-bound blocks grip a silver rail around a central gold satisfiability ring and ember core.",
          -19, 34, "coral"),
    673: ("github:paolo7/shacl2fol", "SHAPE PROVER",
          "A hexagonal jade shape prism links via three brass struts to a four-tier ivory logic tower crowned by a golden proof halo.",
          21, 31, "jade"),
    674: ("arxiv:2508.00137", "UPDATE IMPACT",
          "A coral mutated center hexagon sends three golden impact spokes across a seven-tile honeycomb to illuminate only affected jade tiles.",
          -26, 38, "coral"),
    675: ("github:de-tu-dresden-inf-lat/evee", "MODULE ENTAILMENT",
          "A wide blue full-ontology ring encloses a concentric jade extracted module linked by six golden seed-signature entailment spokes.",
          20, 36, "jade"),
    676: ("github:rudof-project/rudof", "RUST VALIDATOR",
          "Five brass, blue, jade, cream and tall gold-ringed coral pillars orbit a silver central hub representing the fifth SHACL engine.",
          -22, 34, "gold"),
    677: ("url:https://www.postgresql.org/docs/18/functions-admin.html", "SNAPSHOT EXPORT",
          "A dark transaction drum arcs an ice snapshot orb along a golden export conduit into a sealed jade reader pedestal.",
          24, 30, "ice"),
    678: ("url:https://www.postgresql.org/docs/18/sql-set-transaction.html", "SNAPSHOT ISOLATION",
          "Three separated jade, blue and cream session chambers suspend from one unbroken golden horizontal MVCC snapshot bar.",
          -20, 31, "lapis"),
    679: ("arxiv:2506.00911", "ARBITRAGE QUOTA",
          "A tall blue primary column and a shorter jade guardian column stand on silver foot rings either side of a thin gold quota plate circled by a coral risk band, with one ember bead above it.",
          22, 31, "ice"),
    680: ("arxiv:2511.07396", "COST-CAPPED CASCADE",
          "Three shrinking jade, ice and lapis model cubes step down a silver rail inside one oversized brass cost-budget hoop, with two coral escalation beads held below it.",
          -23, 33, "gold"),
    681: ("arxiv:2612.06553", "BOUNDED BOOST",
          "Five flat jade candidate drums sit on a long silver rail while a sixth ice drum floats above them beside a capped gold post topped by an ember bead.",
          20, 30, "jade"),
    682: ("arxiv:2601.07782", "QUERY PLANNING",
          "One dark instruction block feeds three brass sub-task beads whose silver arcs converge on a tall blue retrieval drum bound by a gold ring.",
          -25, 34, "lapis"),
    683: ("arxiv:2608.16654", "NOVELTY RING",
          "Three nested jade, ice and silver density rings hold three crowded familiar beads while a single coral novel bead sits outside a wider gold threshold ring.",
          24, 32, "ice"),
    684: ("url:https://eprint.iacr.org/2025/2009", "SEED ENTROPY",
          "Four dark, jade, ice and lapis seed blocks feed a curling gold tube into a silver drum under a single ember bead between two coral pointer bars.",
          21, 31, "silver"),
    685: ("url:https://eprint.iacr.org/2025/214", "REJECTED CHALLENGE",
          "Six alternating brass and coral signature blocks circle a silver ring around a dark core whose ember bead leaks toward a mint bead across a jade bar.",
          -22, 33, "coral"),
    686: ("url:https://eprint.iacr.org/2026/1832", "HYBRID PAKE",
          "A brass column and a jade column stand side by side under a silver halo around a gold bridge and ice bead, each topped by an ember bead.",
          19, 29, "brass"),
    687: ("url:https://eprint.iacr.org/2026/013", "THRESHOLD SIGNERS",
          "Five jade and ice signer drums stand on silver spokes around a dark rose-ringed core crowned by one ember bead.",
          -24, 34, "jade"),
    688: ("arxiv:2601.20917", "SHAMIR NONCE",
          "A golden degree curve carries five jade, ice, lapis, brass and jade nonce beads on silver stems above a dark base, with one ember bead raised at the side.",
          23, 30, "gold"),
    689: ("url:https://www.npmjs.com/package/pg", "PATCH FLOOR",
          "Four carbon, ink, jade and ice version slabs step across a gold floor rail beside a brass drum topped by an ember bead.",
          -20, 32, "jade"),
    690: ("arxiv:2207.11171", "PROTOTYPE GADGET",
          "Three chained jade, ice and lapis prototype drums feed a silver link into a dark gadget box ringed in coral with an ember bead, over a carbon base.",
          18, 31, "ice"),
    691: ("url:https://now-next.nl/en/insights/pgbouncer-row-level-security-tenant-context", "TENANT CONTEXT",
          "Three jade, lapis and coral tenant drums hang from a silver pool rail while an ember tube leaks from the first to the last above a dark base.",
          -25, 33, "lapis"),
    692: ("github:gusitllc/fail-closed-dual-axis-tenant-rls-schema-firewall", "DUAL AXIS FENCE",
          "Five brass vertical bars cross four jade horizontal bars as a locked fence beside a dark gate box with an ember bead and a gold ring on the left.",
          22, 30, "jade"),
    693: ("url:https://securitylabs.datadoghq.com/articles/mcp-vulnerability-case-study-SQL-injection-in-the-postgresql-mcp-server", "STACKED QUERY",
          "Four descending jade, ice, brass and coral query slabs stack through a silver hoop beside a gold post with an ember bead.",
          -21, 32, "coral"),
    694: ("url:https://www.cve.org/CVERecord?id=CVE-2026-126837", "SRV VALIDATION",
          "A dark DNS server drum sends three silver spokes to jade, ice and coral host drums, one gold hook reaching an ember bead on the right.",
          20, 29, "jade"),
    695: ("url:https://url.spec.whatwg.org/", "AUTHORITY STATE",
          "A dark authority block connects by a silver bar to a jade host drum under a gold ring, three brass beads above and one ember bead on top.",
          -18, 30, "lapis"),
    696: ("url:https://www.cve.org/cverecord?id=CVE-2026-143941", "IN-FLIGHT READ",
          "A jade HTTP/2 stream drum holds three silver nested rings while a coral reset tube arcs toward a dark file block capped by an ember bead.",
          24, 31, "jade"),
    697: ("github:fakiolinho/pq-doctor", "PQ PROBE",
          "An open lapis ring cradles a dark hub and jade probe bead above two ice endpoint drums on silver stems, with a gold probe arm and an ember bead below.",
          -23, 32, "ice"),
    698: ("url:https://ref.gs1.org/standards/tds/2.3.0", "TAG DATA STANDARD",
          "A dark Gen 2 tag plate carries four jade, ice, brass and jade memory blocks beneath twin gold antenna loops and one ember bead.",
          22, 30, "gold"),
    699: ("url:https://ref.gs1.org/standards/digital-link", "DIGITAL LINK",
          "Four dark, jade, ice and gold URI drums climb a silver stair toward a brass ring framing one ember bead.",
          -24, 31, "ice"),
    700: ("github:openepcis/openepcis-epc-digitallink-translator", "LINK TRANSLATOR",
          "A lapis URN drum and a jade Digital Link drum face each other across two silver arrows and brass beads with a small gold curl and one ember bead below.",
          19, 29, "lapis"),
    701: ("url:https://untp.unece.org/docs/specification/traceability-event", "TRACEABILITY ENVELOPE",
          "A cream credential envelope opens over a dark inset holding three jade, ice and brass subject beads inside a gold ring with one ember bead.",
          -20, 30, "cream"),
    702: ("url:https://ref.gs1.org/docs/2022/GS1-WhitePaper-VerifiableCredentials-EPCIS-end-to-end-traceability", "HASHED IDENTITY",
          "Five jade, ice, coral, brass and lapis rotated identity blocks circle a silver ring around a dark masked disc crowned by a gold bead, with a gold bar below.",
          23, 33, "silver"),
    703: ("github:jchen7222/supply-chain-event-platform", "BITEMPORAL FOLD",
          "A jade event-time rail and an ice record-time rail are crossed by four silver fold bars and a gold as_of cut plate, with a dark drum and one ember bead.",
          -21, 30, "ice"),
    704: ("arxiv:2609.00340", "LIMITED DISCLOSURE",
          "A dark off-chain block with a silver ring feeds three jade, ice and lapis commitment drums on gold bars toward a coral verified drum topped by an ember bead.",
          20, 32, "gold"),
    705: ("doi:10.1109/rfid64926.2025.11015538", "PRODUCT PASSPORT",
          "Five jade, ice, brass, lapis and jade graph drums on silver spokes gather around a gold bead next to a dark passport box with a coral ring and ember bead.",
          -22, 33, "jade"),
    706: ("url:https://www.frontiersin.org/journals/sustainable-food-systems/articles/10.3389/fsufs.2026.2003270/full", "MASS BALANCE",
          "A brass balance post holds a gold beam with jade and ice scale pans and six brass weight beads, a coral fulcrum ring and one ember bead above.",
          24, 31, "brass"),
    707: ("doi:10.1016/j.softx.2023.101477", "FLEXIBLE SCHEMA",
          "A jade document box carries three ice, brass and cream nested blocks beside three lapis, jade and ice flexible field drums on silver spokes and a dark drum with an ember bead.",
          -19, 30, "lapis"),
    708: ("github:openepcis/openepcis-dpp-ready", "DPP VOCABULARY",
          "Four jade, ice, brass and lapis vocabulary drums on silver spokes stand around a gold ring over a dark disc with one ember bead.",
          21, 32, "jade"),
    709: ("github:saturnis-io/ephemeris", "PACKAGING LINE",
          "A silver conveyor rail carries five jade, ice, brass, jade and lapis serial boxes beneath ink rollers toward a dark engine drum held by a gold ring and an ember bead.",
          -23, 29, "gold"),
    710: ("url:https://ref.gs1.org/standards/cbv/2.0.0", "CORE VOCABULARY",
          "Eight rotated jade, ice, brass and lapis vocabulary blocks send silver spokes to a dark core inside a gold ring with one ember bead.",
          22, 34, "ink"),
    711: ("url:https://ref.gs1.org/standards/cbv/archive", "EDITION ARCHIVE",
          "Four stacked ink, jade, ice and brass archive slabs rest on a silver shelf beside a gold ringed ember bead and a small coral disc.",
          -20, 31, "brass"),
    712: ("url:https://ref.gs1.org/standards/epcis/2.0.1/epcis-context.jsonld", "CONTEXT TERMS",
          "A gold term ring holds six brass beads whose silver spokes fan toward a jade binding drum with three ice term beads and one ember bead.",
          24, 30, "gold"),
    713: ("url:https://ref.gs1.org/standards/epcis/2.0.1/cbv-ontology.ttl", "URI AND URN",
          "Twin jade and ice ontology rings on dark hubs are linked by four silver pair bars with brass endpoint beads and a gold disc crowned by an ember bead.",
          -22, 32, "silver"),
    714: ("url:https://semiceu.github.io/Core-Business-Vocabulary/releases/2.3.0", "LEGAL ENTITY",
          "A cream legal entity block with three silver registration lines sits inside a gold ring with an ink seal disc, a jade drum and one ember bead.",
          19, 30, "cream"),
    715: ("url:https://semiceu.github.io/Core-Business-Vocabulary/releases/2.3.0/context/core-business-ap.jsonld", "SEMIC CONTEXT",
          "A bone context disc bound by a brass ring carries four jade, ice, brass and lapis stamps under a silver bar and one ember bead.",
          -21, 31, "bone"),
    716: ("url:https://ref.gs1.org/standards/cbv/1.2.2", "PRIOR EDITION",
          "A brass prior-edition drum stands apart from two taller jade and ice current-edition drums inside a gold ring with a coral pin and one ember bead.",
          23, 32, "brass"),
    717: ("arxiv:2609.26779", "CLIFF COMPACTION",
          "Four jade, ice, brass and ink strata step down a cliff face cut by a gold blade, with two coral drops below and one ember bead.",
          -21, 30, "ink"),
    718: ("arxiv:2610.22984", "FAILURE GENERALIZATION",
          "Four coral failure blocks and a brass block sit left of a silver wall while three jade rule drums on the right reach a gold bridge and one ember bead.",
          22, 31, "coral"),
    719: ("arxiv:2608.10866", "BINARY CANDIDATE",
          "A jade star and an ice star orbit a dark hub inside a silver ring, beside four brass spectral bars, a gold tool arm and one ember bead.",
          -24, 33, "silver"),
    720: ("arxiv:2609.34603", "CORRECTED EXPERIENCE",
          "A silver post holds two pans, jade and ice, with cream weights and three gold transition beads under a coral ring and one ember bead.",
          19, 29, "jade"),
    721: ("arxiv:2611.17338", "RETENTION GATE",
          "A jade keep drum and a bored ink drop drum face a silver flap inside a gold ring, with four brass calibration beads and one ember bead.",
          -20, 31, "gold"),
    722: ("arxiv:2608.21230", "UTILITY UNDER ATTACK",
          "A silver screening grid is crossed by six coral and rust entry beads toward a jade drum in a gold ring with one ember bead.",
          23, 34, "rust"),
    723: ("arxiv:2606.22030", "PROVENANCE CEILING",
          "Four jade, ice, brass and lapis columns rise from an ink tray but stop under a gold ceiling plate on two silver posts beside one ember bead.",
          -22, 32, "cream"),
    724: ("arxiv:2503.18813", "CAPABILITY TAG",
          "A jade value cube carries a silver ring while a gold arc guides three brass beads to a cream tag plate and one ember bead.",
          21, 30, "lapis"),
    725: ("arxiv:2607.13071", "KILLED PROCESS",
          "A jade column is cut off above a brass cap, three coral fragments float beside it over an ink drum, a silver rail and a gold ring with one ember bead.",
          -23, 33, "brass"),
    726: ("arxiv:2611.18642", "HANDOFF LINEAGE",
          "Four jade, ice, brass and lapis generation drums chain along a silver line with three brass markers under a coral ring and one ember bead.",
          20, 29, "ice"),
    727: ("github:morph-kgc/morph-kgc", "RML MATERIALIZATION",
          "Three jade, ice and brass source trays feed silver spokes into a four-bead graph facing an ink drum with a gold ring and one ember bead.",
          -20, 32, "jade"),
    728: ("url:https://bitol.io/odcs", "DATA CONTRACT",
          "A tilted cream contract sheet carries four jade, ice, brass and lapis field bars under three ink rules beside a gold lint disc and one ember bead.",
          24, 31, "bone"),
    729: ("github:pickle-com/credential-enclave", "OFFLINE VERIFIER",
          "An ink enclave slab encircled by a silver boundary ring holds a jade pass disc, a tilted coral reject cube, and a brass no-verdict ring on gold posts under one ember bead.",
          -18, 30, "lapis"),
    730: ("doi:10.5281/zenodo.23927631", "READ-ONLY TIERS",
          "Three stepped jade, ice and brass gate plates stand in front of a dark database drum under a gold ring while a coral write cube sits beside one ember bead.",
          20, 30, "jade"),
    731: ("url:https://eprint.iacr.org/2026/1418", "CONSTANT-TIME GRADES",
          "Nine colored verdict beads on silver stems ring a dark disc behind a gold deny wall, with one ember bead raised above the gate.",
          -22, 32, "ice"),
    732: ("url:https://eprint.iacr.org/2025/181", "THREE-AXIS BLINDING",
          "A brass spiral tube, a jade ring and a silver ring cross three different axes around a dark core while two coral beads flank a single ember bead.",
          24, 33, "silver"),
    733: ("github:paulmillr/noble-post-quantum", "NOBLE PQC BASELINE",
          "An ice lattice cube turns on a lapis pedestal beneath a gold version ring beside three coral warning bars and one ember bead.",
          -19, 29, "lapis"),
    734: ("arxiv:2608.13784", "ACVP REPRODUCIBILITY",
          "Three jade, ice and brass implementation drums stand on a silver vector rail beneath a wide gold tray with four silver pins and one ember bead.",
          21, 31, "gold"),
    735: ("doi:10.5281/zenodo.21910571", "FROZEN ACVP ARTIFACT",
          "A sealed bone archive box strapped in silver holds three jade, ice and brass vector cards beside a jade hash disc in a gold ring and one ember bead.",
          -23, 30, "bone"),
    736: ("url:https://www.postgresql.org/support/security/CVE-2026-14666", "STALE ROLE CACHE",
          "A jade and a coral session drum face each other across a dark cached policy disc in a gold ring, joined by a silver return tube with one ember bead below.",
          19, 32, "coral"),
    737: ("url:https://www.postgresql.org/about/news/postgresql-186-1711-1615-1519-1424-and-19-beta-3-released-3365", "AUGUST PATCH SET",
          "Six jade, ice and silver patch slabs sit in two rows on a dark release tray beside a gold calendar ring and one ember bead.",
          -20, 30, "ink"),
    738: ("url:https://www.postgresql.org/support/security/CVE-2026-116311", "RESTRICTIVE POLICY DROP",
          "A tilted jade restrictive policy plate is lifted above three table drums by a brass hook beside a broken coral ring and one ember bead.",
          22, 31, "jade"),
    739: ("url:https://www.postgresql.org/support/security/CVE-2026-16237", "VIEW WHERE BYPASS",
          "A tilted ice view pane crossed by a gold WHERE bar is pierced by a coral upsert tube from a dark drum toward a coral ring and one ember bead.",
          -24, 33, "ice"),
    740: ("url:https://www.postgresql.org/support/security/CVE-2026-116330", "RESTORE SQL INJECTION",
          "A brass dump drum spills a tilted cream restore.sql sheet into a dark psql slit watched by two short silver key bars and one ember bead.",
          18, 30, "brass"),
    741: ("url:https://www.postgresql.org/about/news/postgresql-187-1712-1616-1520-1425-and-19-rc-2-released-3442", "NOVEMBER PATCH SET",
          "A silver release plate bearing a brass version ring holds four jade and ice patch tiles above a dark tray with a coral EOL bar and one ember bead.",
          -21, 31, "silver"),
    742: ("url:https://www.vldb.org/pvldb/vol15/p1697-paparrizos.pdf", "TSB-UAD BENCHMARK",
          "Seven jade, ice and brass series beads rise on silver stems above a dark calibration slab while one taller coral outlier sits inside a gold ring beside a single ember bead.",
          -20, 31, "lapis"),
    743: ("github:thedatumorg/tsb-uad", "BENCHMARK REPOSITORY",
          "An upright bone rack carries four vertical jade, ice and brass series strips with a coral spike bead pinned to one strip, a silver base rail below, a gold ring floating on the right and one ember bead.",
          22, 30, "bone"),
    744: ("url:https://papers.neurips.cc/paper_files/paper/2018/hash/8f468c873a32bb0619eaeb2050ba45d1-Abstract.html", "RANGE PRECISION RECALL",
          "A jade predicted range bar and a coral true range bar overlap above a silver time axis inside a gold ring, crossed by a brass bar and capped by two cream range beads and one ember bead.",
          -23, 32, "jade"),
    745: ("url:https://huggingface.co/perplexity-ai/pplx-decider-v1.3", "DECIDER TRIAD",
          "Three jade, ice and brass decision drums rise at unequal heights on silver stems above a dark base inside a gold ring, converging along spokes onto a cream consensus bead ringed in coral beside one ember bead.",
          21, 31, "lapis"),
    746: ("arxiv:2412.09721", "FELIS METADATA",
          "A cream key cube inside a mint halo branches over brass into jade and lapis measurement cubes on a dark plinth.",
          26, 26, "jade"),
    747: ("arxiv:1502.00996", "FITS LAYERS",
          "Three stacked file slabs carry header strips and front contacts while an ember bead hovers over the gap in a coral hoop.",
          -23, 33, "brass"),
    748: ("arxiv:2612.02792", "GAIA VALIDATION",
          "Two overlapping jade and ice observing circles frame a cream target against a lapis star field with a gold rim.",
          17, 16, "lapis"),
    749: ("arxiv:2609.08695", "DANTE WORKFLOW",
          "A rising brass chirp links five differently colored record blocks with matching cream sockets and a glowing endpoint.",
          14, 19, "coral"),
    750: ("arxiv:1609.03065", "CROWDED FIELD",
          "Colored assignment rods connect two ranks of sources with two competing links entering a highlighted right-hand node.",
          -19, 22, "ice"),
    751: ("arxiv:2206.15447", "FARO METRICS",
          "Three jewel drums rise to distinct levels under a suspended graduated brass aperture with a silver support.",
          30, 26, "jade"),
    752: ("github:lsst/felis", "FELIS DIFF",
          "Two hinged teal and blue schema plates show matching porcelain bars except for a longer coral field inside a golden lens.",
          -13, 19, "lapis"),
    753: ("github:lsst/faro", "FARO VISITS",
          "A round brass-edged focal plane carries twenty blue and jade detector tiles and a raised coral outlier marked with a brass ring.",
          32, 47, "ice"),
    754: ("github:pandas-dev/pandas", "MERGE VALIDATION",
          "Jade and ice key columns slide toward three hollow brass hinge pins with a lit center key above a dark rail.",
          15, 26, "jade"),
    755: ("github:argoproj/argo-rollouts", "ROLLOUT PAUSE",
          "An ascending rollout staircase holds two mint lights, twin gold pause bars inside a coral hoop and an empty final position.",
          -27, 24, "brass"),
    756: ("url:https://modelcontextprotocol.io/specification/2025-11-25", "DUAL ERA DOORWAY",
          "Two protocol-era doorways share one read-only passage, the legacy ring in silver and the stateless ring in gold under a mint beacon.",
          -21, 30, "lapis"),
    757: ("url:https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026", "QUARANTINED NOTE",
          "A tilted coral note is held outside a jade memory ring in a gold quarantine hoop while clean beads stay inside.",
          18, 34, "jade"),
    758: ("github:ekzhu/datasketch", "BANDED SIGNATURES",
          "Four colored signature slabs carry cream hash beads while gold and coral banding rings mark the near-duplicate pair.",
          -16, 40, "violet"),
    759: ("arxiv:2605.08538", "DEDUP STACK",
          "Four fanned duplicate slabs fold toward one cream consolidated stack circled in gold with a mint retention bead.",
          24, 26, "ice"),
    760: ("arxiv:2612.15556", "MERGE BALANCE",
          "A brass balance weighs a mint measured error rate against a dark threshold cube under a gold accountability ring.",
          -28, 22, "brass"),
    761: ("github:anthropics/via-align", "ALIGNED ROWS",
          "Two dark rails carry paired jade, ice, lapis and cream tiles. Four silver pins join the rows while a coral ring and amber light mark a single omitted tile.",
          19, 21, "jade"),
    762: ("url:https://r2cdn.perplexity.ai/research/perplexity-hydra-1.pdf", "GROUP MEAN REWARD",
          "Three jade, ice and brass receipt drums of unequal height stand on a dark disc inside a gold group ring, with a brass cost weight and coral ring on the tallest, a mint gate bead above and a coral-ringed excluded row on its own post.",
          -18, 26, "lapis"),
    763: ("github:perplexityai/hydra", "BUDGET MILESTONES",
          "Four rising jade, ice, lapis and brass milestone posts on silver stems sit on a dark gauge slab below a wide gold bar and coral ring, with three small ice, jade and cream tiles along the front and one ember bead.",
          20, 27, "brass"),
    764: ("github:blackcat-informatics/purrdf", "EXPRESSION GATE",
          "Three jade, ice and cream expression tiles rise on silver stems toward a gold rule ring holding a mint bead, with a coral ring on the middle tile and an ember bead at the corner.",
          -17, 25, "jade"),
    765: ("url:http://w3id.org/rml", "MAPPING BRIDGES",
          "Three silver mapping bridges join jade, ice and lapis row tiles to matching triple tiles between two dark rails, with a gold ring and mint bead at the end and an ember bead below.",
          22, 24, "lapis"),
    766: ("url:https://www.youtube.com/watch?v=PDHSgAsz_IE", "QUIET BELL",
          "A brass bell with a gold bead rests on a dark slab beside a coral cooldown ring on a silver stem, with jade and ice tiles and an ember bead marking a resolved issue kept silent.",
          -20, 24, "jade"),
    767: ("url:https://eprint.iacr.org/2026/1147", "HYBRID SPAN",
          "A lone brass pillar stands in a coral fault ring beside twin jade and ice columns joined by a gold span under a mint beacon.",
          -18, 25, "lapis"),
    768: ("url:https://eprint.iacr.org/2025/1956", "SHUFFLED LEAK",
          "Five out-of-order jade and ice tiles sit beneath a coral classifier hoop while three ember beads still line up on silver stems.",
          24, 22, "brass"),
    769: ("url:https://eprint.iacr.org/2024/1522", "ABORTED SPIRAL",
          "A silver sponge spiral around a lapis drum breaks mid-loop at a coral ring and ember bead, with two ice state blocks on a dark base.",
          -22, 30, "violet"),
    770: ("url:https://eprint.iacr.org/2025/2025", "SIX CHECKPOINTS",
          "A retiring brass drum stands past a broken coral bridge from a new lapis drum ringed by six cream checkpoint blocks and a mint gate bead.",
          16, 28, "jade"),
    771: ("url:https://www.postgresql.org/support/security/CVE-2026-19385", "OVERFULL STACK",
          "A tall stack of silver transform bars rises past a square brass buffer rim, spilling one ember bead over a coral ring to the side.",
          -26, 24, "coral"),
    772: ("doi:10.1145/1559845.1559901", "EMPTY RESULT",
          "A brass inspection lens isolates the empty socket between four occupied jade positions on a dark query rail.",
          -22, 30, "jade"),
    773: ("arxiv:2007.08615", "OBSERVATION RECORD",
          "A cobalt telescope on a tripod feeds three cream observation plates linked by an illuminated chain.",
          25, 24, "lapis"),
    774: ("doi:10.1016/j.eswa.2020.113287", "TEMPORAL ROUTE",
          "A notched clock face supports an ascending path of coloured containers, each at a different hour.",
          28, 41, "jade"),
    775: ("doi:10.1155/2014/535690", "RFID ECHOES",
          "A copper tag coil sits beside three radio arcs that divide into two differently weighted receiver beads.",
          -26, 26, "coral"),
    776: ("arxiv:1207.5578", "ADAPTIVE BLOCKS",
          "Variable width steps carry silver interval caps, with two illuminated change points above a row of individual samples.",
          -18, 22, "lapis"),
    777: ("arxiv:2510.19610", "INTERRUPTED JET",
          "A violet accretion disc ejects twin polar jets behind two disconnected sections of a bright wave.",
          20, 22, "violet"),
    778: ("doi:10.3233/sw-180310", "UNIT COMPARISON",
          "A laboratory balance holds a graduated cylinder and a banded cube on separate suspended pans.",
          -19, 18, "gold"),
    779: ("github:openlineage/openlineage", "ASSERTION STREAM",
          "Three brass data pipes feed a jade collection gate and a separate coral status lamp.",
          26, 28, "jade"),
    780: ("github:iitdbgroup/pug", "PROOF TREE",
          "An inverted fork of bronze proof links converges on a diamond-shaped target, with one open premise socket.",
          -18, 24, "coral"),
    781: ("github:ift-gftc/opentraceability", "PACKING EVENTS",
          "Three parcels rest on a slatted pallet while a fourth parcel is suspended over a scanner stripe.",
          31, 29, "gold"),
    782: ("github:dagrejs/graphlib", "DIRECTED CYCLE",
          "A triangular directed loop in three colours is joined by a single descending branch ending at a silver vertex.",
          20, 29, "violet"),
    783: ("github:lightkurve/lightkurve", "STELLAR TRANSIT",
          "A small dark planet crosses a luminous stellar disc above the corresponding dip in a mint brightness curve.",
          -14, 21, "ice"),
    784: ("url:https://ref.gs1.org/guidelines/epcis-cbv/2.0.0", "EVENT HANDBOOK",
          "An open handbook with a brass spine carries a sequence of raised event tabs across two facing pages.",
          20, 38, "gold"),
    785: ("url:https://service.unece.org/trade/uncefact/vocabulary/rec20", "MEASURE CODES",
          "A divided silver caliper closes around a small jade standard with a sliding copper jaw and fine graduation marks.",
          -24, 27, "ice"),
    786: ("github:mgh128/unitunity", "UNIT BRIDGE",
          "Three different plugs approach a central gold adapter from distinct radial sockets, representing aligned unit vocabularies.",
          24, 39, "jade"),
    787: ("github:qudt/qudt-public-repo", "DIMENSION FRAME",
          "Orthogonal axes carry a striped length bar, calibrated mass and a clock with a visible hand.",
          -28, 25, "violet"),
    788: ("url:https://qudt.org/vocab/unit/V.html", "VOLT READING",
          "A red pointer crosses a graduated ivory voltmeter dial above two round terminals with flexible test leads.",
          19, 17, "coral"),
    789: ("arxiv:2608.25185", "TAIL RECALL",
          "Five tall jade mean-recall pillars stand under a silver mean bar on a dark query slab while two coral tail pillars plunge through a gold threshold ring toward an ember drop bead.",
          -21, 26, "jade"),
    790: ("arxiv:2506.02617", "VECTOR FAULTS",
          "Three jade, ice and lapis index blocks wire via silver bars into a front brass filter gate where one tilted coral fault tile breaks alignment beneath a gold ring and ember beacon.",
          23, 25, "coral"),
    791: ("arxiv:2502.20812", "TEST ROADMAP",
          "Four ascending jade, ice, lapis and gold milestone arches rise along a curved bronze track over a dark base, threaded by a narrow coral selectivity ring beneath a mint oracle bead.",
          -19, 28, "lapis"),
    792: ("arxiv:2402.14480", "METAMORPHIC MATCH",
          "Twin brass plates mirror a jade query bead and an ice transformed bead across a silver symmetry plane, while a diverging coral false-match bead escapes past a gold equivalence ring.",
          21, 27, "ice"),
    793: ("github:security-pride/vdbfuzz", "BOUNDARY FUZZ",
          "A brass limit cage surrounds a lapis vector core as three coral boundary probes strike its frame, lifting an ember overflow bead past a silver rim beside an ice calibration cube.",
          -24, 24, "brass"),
    794: ("github:rivestack/pgvector-bench", "RECALL BENCH",
          "A gold exact-reference dial faces a jade HNSW index drum across four silver comparator rails carrying three mint matched beads and one missed coral bead.",
          22, 26, "gold"),
    795: ("arxiv:2601.11415", "ZERO NORM",
          "A banded lapis encoder tower connects through a brass provenance collar to a hollow carbon zero-norm drum ringed in coral, with a silver axis lifting an ember warning bead.",
          -20, 29, "violet"),
    796: ("arxiv:2611.05251", "BOUND COUNTS",
          "Two cream report tablets lock to two dark execution artifact drums across twin gold binding pins and a silver ledger rail, crowned by a mint verified bead and a coral unbound-claim ring.",
          18, 25, "jade"),
    797: ("github:astra-project/astra-spec", "SINGLE FAULT",
          "Nine aligned jade rule tiles stand in a brass frame while one coral tile tilts alone, marked by a gold pointer ring and an ivory error-code tablet.",
          -20, 28, "jade"),
    798: ("url:https://www.anthropic.com/research/progress-on-flashprove", "SEALED RULES",
          "A brass seal press closes over a folded ivory ruleset scroll inside a glass dome, with a mint verdict bead visible and the document text hidden.",
          22, 30, "gold"),
    799: ("github:cloudspannerecosystem/spannercg", "BLAST RADIUS",
          "Concentric brass rings spread from a serialised jade core across a dark graph slab, exact inner beads solid and estimated outer lot beads hollow.",
          -23, 26, "coral"),
    800: ("arxiv:2612.17605", "TRIAL SWING",
          "A brass pendulum swings from a dark laboratory stand, crossing a curved silver scale between two adjustable red stops.",
          19, 19, "ice"),
    801: ("url:https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner", "TOKEN TALLY",
          "Two horizontal abacus rails on a violet frame separate stacks of copper tokens from a short stack of silver counters and a gold setup ring.",
          -21, 25, "violet"),
    802: ("arxiv:2611.05731", "CUE WINDOW",
          "A silver timeline rail crosses a dark ink plinth past dark waiting beads and a tilted coral premature ring into a gold time-window arch housing twin jade condition discs beneath a luminous mint cue bead.",
          22, 26, "gold"),
    803: ("url:https://math.mit.edu/~drew/openai-bsd", "MUTATION PROBE",
          "Four stacked silver and brass verification rings surround a central jade axis on a dark carbon disc while a gold arm and tilted mint catch ring intercept an offset coral defect sphere.",
          -24, 27, "jade"),
    804: ("github:meta-models/muse-inference", "READBACK LOCK",
          "Twin brass and silver artifact columns stand on a dark ink plinth linked across an inspection gap by three luminous ice, star and mint readback beams under a gold provenance arch.",
          26, 24, "ice"),
    805: ("github:pytorch/executorch", "ODD KEY",
          "Four brass and gold keys hang from a silver rail on a dark rack while a coral key with round foreign teeth leans out of the empty place in front, circled by a gold ring below a mint signal bead.",
          -17, 20, "coral"),
    806: ("url:https://nodejs.org/api/crypto.html", "SPLIT SOCKET",
          "An upright brass socket encloses a jade core and fans out through three silver flex leads to differently shaped gold, mint and coral terminals.",
          -22, 21, "jade"),
    807: ("github:dsse-lf/dsse", "FOLDED SEAL",
          "Two diagonal brass folds cross an ivory upright envelope with a lapis flap and circular coral seal on the front.",
          19, 20, "gold"),
    808: ("github:secure-systems-lab/go-securesystemslib", "LENGTH FRAME",
          "Two parallel measuring rules with contrasting tick marks bracket a stepped train of blue and brass cylinders, split by silver spacers.",
          -24, 28, "ice"),
    809: ("github:sigstore/sigstore-js", "WITNESS LENS",
          "A tilted gold magnifier with a jade grip isolates a mint dot on an ink tile bearing a dotted signature trail.",
          23, 36, "jade"),
    810: ("url:https://www.usenix.org/conference/usenixsecurity19/presentation/torres-arias", "HANDOFF CHAIN",
          "A tapered brass conveyor carries three differently shaped sealed miniatures past a tall silver arch and two green inspection lights.",
          -23, 23, "gold"),
    811: ("github:in-toto/attestation", "SUBJECT TAG",
          "A rounded silver identity tag with a brass eyelet and jade stripes hangs from a curved golden wire beside a smaller blue tag.",
          25, 18, "ice"),
    812: ("url:https://pages.nist.gov/800-63-4/sp800-63b.html", "ONE TURN",
          "A three-armed brass turnstile on a ribbed jade pedestal admits a single luminous token from a descending rail while a coral stop holds the next token.",
          -32, 29, "jade"),
    813: ("url:https://theupdateframework.github.io/papers/survivable-key-compromise-ccs2010.pdf", "REPLACEMENT",
          "A balance pivots over a wedge of brass, lifting a bright jade key while a cut coral shaft rests on the opposite silver tray.",
          18, 21, "gold"),
    814: ("url:https://theupdateframework.io/docs/security", "TIME SHUTTER",
          "A deep blue clock housing with a gold minute hand sits between curved metallic shutters, one open and one marked by a coral stop.",
          -25, 17, "ice"),
    815: ("url:https://nodejs.org/api/sqlite.html", "PAGE STACK",
          "A short column of offset silver and jade database pages rises from a carbon square while a single page is extracted along brass guides.",
          24, 31, "jade"),
    816: ("url:https://www.sqlite.org/lang_transaction.html", "MERGE GATE",
          "Two sweeping parallel lanes of brass and silver converge at a narrow jade throat where a mint sphere leads and a coral sphere waits.",
          -15, 46, "gold"),
    817: ("url:https://www.sqlite.org/atomiccommit.html", "COMMIT PRESS",
          "A mechanical press with twin silver columns holds a gold punch directly above a jade record and a separate copper journal plate.",
          25, 22, "coral"),
    818: ("url:https://www.usenix.org/conference/usenixsecurity17/technical-sessions/presentation/nikitin", "SKIP BRIDGE",
          "Five alternating brass and lapis stations form a low chain beneath two overlapping gold and silver arches and a floating group of three luminous observer beads.",
          -20, 22, "ice"),
    819: ("url:https://www.anthropic.com/research/contextual-retrieval", "HEADING CONTEXT",
          "Three parallel cream passage slabs lie on a dark plinth under tall lapis, jade and brass section headers connected by vertical silver context pins, while a gold pointer ring selects the jade passage crowned by a luminous mint bead.",
          -22, 26, "jade"),
    820: ("github:bsafdi/axionmultiphysics", "PROVENANCE TAGS",
          "Three graduated brass, silver and lapis provenance columns rise from a dark verification slab linked by twin gold parity rails through a hollow jade diagnostic gate toward a luminous mint verdict bead and an upright coral skip stop.",
          23, 27, "gold"),
}

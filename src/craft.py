"""Hillside dwellings, wayfarers and river craft for the Yangtze handscroll.

The palette runs from warm paper to lampblack. All components are built in
local coordinates, preserving the caller's translation and heading. Units
are those of the miniature, with Y up, people facing +Z and prows to +X.
"""
from watercity import *

_SMOKE = 0x383831
_CHAR = 0x262826
_OAK = 0x645143
_TEA = 0x917558
_REED = 0xb39b71
_SILK = 0xe3d6b8
_PAPER = 0xf7ecd5
_CINNABAR = 0x9e452d
_EDGE = 0x514a40
_SIDES = (-1, 1)


def _shell(x,y,z,r,h,c,n=7):
    """Turned clay jar with a dark lip, a warm shoulder and a rounded foot."""
    profile=((.02,.62),(.43,1.),(.79,.84),(.9,.49),(1.,.58))
    for k in range(len(profile)-1):
        (u,a),(v,b)=profile[k:k+2]
        for i in range(n+1):
            t=i*2*pi/n
            p=(x+a*r*cos(t),y+h*u,z+a*r*sin(t))
            q0=(x+b*r*cos(t),y+h*v,z+b*r*sin(t))
            if i:
                q(P,p,q0,Q,tint(c,[.81,1.,1.14,.63][k]))
                if k==3:tri((x,y+h*.94,z),Q,q0,_CHAR)
            P,Q=p,q0


def _canopy(y,a,b,j,hip=False,straw=False,small=False):
    """Double curvature of the eave and ridge. Hip ends taper into the ridge."""
    rng=random.Random(3121+j*71+int(a*93))
    stone=[0x423f39,0x504f48,0x524d43,0x3a3d3b,0x565047][j]
    mash=[0x9a805d,0xab916f,0x8c795b,0x917c62,0x796950][j]
    hue=mash if straw else stone
    spine=.235 if hip else .85 if straw else .947
    rise=(.66 if hip else .583 if straw else .501)*b
    spring=.201 if hip else .044 if straw else .111
    N=8 if small else 12
    cuts=[0,.337,.662,1.] if not small else [0,.54,1.]
    def p(u,t,d,extra=0):
        bend=spring*u**4*(.384+.615*t)
        return (a*u*(spine+(1-spine)*t),y+rise*max(0.,1-t)**1.54+bend+extra,d*b*t)
    for d in _SIDES:
        for k in range(N):
            u=k*2/N-1;v=(k+1)*2/N-1
            t0=rng.uniform(.946,1.043)
            for n,(s,t) in enumerate(zip(cuts,cuts[1:])):
                q(p(u,s,d),p(v,s,d),p(v,t,d),p(u,t,d),
                  tint(hue,(1.14-n*.074)*t0))
            lip=.095+rng.uniform(.035,.116) if straw else .104
            q(p(u,1,d),p(v,1,d),p(v,1,d,-lip),p(u,1,d,-lip),
              tint(hue,.714) if straw else _CHAR)
        # Tapered tile ribs or loose, irregular strokes of the thatch.
        count=(34 if straw else 19) if not small else 12
        for k in range(count):
            u=(k+.37)*2/count-1
            w=.011 if straw else .008
            tone=tint(hue,rng.choice([.68,1.28,.75,1.46]) if straw else 1.36)
            low=rng.uniform(.07,.77) if straw else 0.
            for s,t in zip(cuts,cuts[1:]):
                if t<=low:continue
                s=max(s,low)
                q(p(u-w,s,d,.009),p(u+w,s,d,.009),
                  p(u+w,t,d,.009),p(u-w,t,d,.009),tone)
            if straw:
                tri(p(u-w,1,d),p(u+w,1,d),p(u,1.026,d,rng.uniform(-.27,-.104)),tone)
        # End-on gable or the closed hip, undercut dark soffit and corner poles.
        if not hip:
            x=1.57*d
            for s in _SIDES:
                for u,v in zip(cuts,cuts[1:]):
                    a0=(x,p(.75,u,s)[1]-.04,s*1.06*u)
                    a1=(x,p(.75,v,s)[1]-.04,s*1.06*v)
                    q(a0,a1,(x,y-.08,a1[2]),(x,y-.08,a0[2]),tint(hue,.817))
        for m,(s,t) in enumerate(zip(cuts,cuts[1:])):
            a0,a1=p(d,s,-1),p(d,t,-1)
            b0,b1=p(d,s,1),p(d,t,1)
            if m:q(a0,a1,b1,b0,tint(hue,.88))
            else:tri(a0,a1,b1,tint(hue,.98))
            for sign in _SIDES:
                beam(p(d,s,sign),p(d,t,sign),.034 if small else .043,
                     _SMOKE if not straw else _OAK,n=3)
        # A distinct, dark line beneath the eave.
        beam((-a,y-.098,d*b),(a,y-.098,d*b),.041,_CHAR,n=3)
        if hip:
            for sign in _SIDES:
                end=p(d,1,sign)
                beam(end,(end[0]+.042*d,end[1]+.138,end[2]+.049*sign),
                     .063,_SMOKE,.023,n=4)
    if hip:
        box(0,y-.144,0,1.94*a,.101,1.93*b,_EDGE)
    beam(p(-1,0,1),p(1,0,1),.088,_OAK if straw else _CHAR,n=5)
    for d in _SIDES:
        x0,y0,z0=p(d,0,1)
        beam((x0,y0,z0),(x0+d*.121,y0+(.095 if straw else .178),0),
             .082,_OAK if straw else _SMOKE,.042,n=4)
    return y+rise


def _lattice(x,y,z,r,h,d,j,front=True):
    """Set the lit paper behind the timber muntins on an exterior wall."""
    def xy(u,v,k=0):
        return (x+u,y+v,z+d*k) if front else (x+d*k,y+v,z+u)
    def panel(a,b,c,e,k,col,m=0):
        q(xy(a,b,k),xy(c,b,k),xy(c,e,k),xy(a,e,k),col,m)
    panel(-r-.035,-.041,r+.035,h+.035,0,_OAK)
    panel(-r,0,r,h,.014,0xccb790 if not j%2 else 0xe9d8b2,11 if j in (0,2,3,4) else 0)
    for i in range(1,4):
        u=r*(i-2)/2
        panel(u-.013,0,u+.013,h,.022,_EDGE)
    for v in (h*.337,h*.703):
        panel(-r,v-.012,r,v+.012,.031,_EDGE)
    beam(xy(-r-.094,-.023,.01),xy(r+.094,-.023,.01),.044,_EDGE,n=4)


def _bamboo(x,y,z,d,length,low=.32):
    for v in (low*.44,low*.97):
        beam((x,y+v,z),(x+d*length,y+v,z),.03,_OAK,n=3)
    n=max(3,round(length/.184))
    for k in range(n+1):
        u=x+length*k/n*d
        beam((u,y,z),(u+.028,y+low*(1.16+.13*sin(k*2.8)),z),.024,_TEA,n=3)


def _residence(j,hut):
    wall=[0xede4d0,0xddd1bb,0xe2cfaa,0xf6ecd7,0xe4d9c3][j]
    if hut:wall=tint(wall,.817)
    woodtone=_OAK if hut else _EDGE
    y=1.619 if hut else 1.845
    # A narrow recessed court and a turned screen wall face the landing.
    front=.611 if j==4 else .887 if j%2==0 else 1.024
    box(0,0,0,3.35,.109,2.35,0x948877)
    box(0,.109,(front-1.078)*.5,3.142,y-.153,front+1.078,wall)
    for d in _SIDES:
        z=front+.018 if d>0 else -1.095
        for p in (-1.571,-.445,.445,1.571):
            beam((p,.074,z),(p,y,z),.062,woodtone,n=4)
        box(0,y-.199,z,3.41,.147,.116,woodtone)
        box(0,.249,z,3.18,.071,.079,_OAK)
        # Dark doorway leaves a gap where the boards slide back.
        q((-.421,.106,z),(.421,.106,z),(.421,1.38,z),(-.421,1.38,z),_CHAR)
        for k in _SIDES:
            width=.194 if k==1 and d==1 and j%2==0 else .397
            x=k*(.417-width/2)
            box(x,.141,z+d*.014,width,1.185,.032,tint(_OAK,.92+.094*k))
            for h in [.481,1.148]:
                q((x-width*.435,h,z+d*.045),(x+width*.435,h,z+d*.045),
                  (x+width*.435,h+.057,z+d*.045),(x-width*.435,h+.057,z+d*.045),_SMOKE)
            _lattice(k*1.011,.647,z+.048*d,.367,.555,d,j if d>0 else 2)
        if d==1:
            box(0,.048,1.185,1.275,.081,.309,0x9e947e)
            if j in (0,2,4):
                # Two columns carry the deep eave beyond the doors.
                for k in _SIDES:
                    beam((k*1.501,.08,1.151),(k*1.501,y-.042,1.151),.065,woodtone)
                    beam((k*1.501,y-.392,1.151),(k*1.501,y-.11,1.432),.049,woodtone)
                box(0,y-.203,1.159,3.428,.087,.115,woodtone)
            if not hut and j==0:
                beam((1.311,y-.135,1.351),(1.311,y-.61,1.351),.014,_SMOKE)
                bulb(1.311,y-.447,1.351,.108,.155,0xce935d,6,12)
        box(d*1.58,y-.198,-.046,.098,.135,2.24,woodtone)
        box(d*1.58,.256,-.046,.081,.102,2.13,woodtone)
        _lattice(d*1.594,.647,-.12,.482,.491,d,j+1,False)
        if hut or j==3:
            for n in range(6):
                rm=-.88+.303*n
                q((d*1.585,.12,rm),(d*1.585,.12,rm+.019),
                  (d*1.585,y-.191,rm+.035),(d*1.585,y-.191,rm+.015),tint(wall,.741))
    _canopy(y,2.019 if hut else 2.058,1.519,j,straw=hut)
    if j==4:
        for d in _SIDES:_bamboo(d*1.55,.026,1.319,-d,.985,.462)
    if j in [1,3]:
        _shell(-1.404,.002,1.324,.21,.449,_TEA)
        _shell(-1.05,.002,1.311,.14,.328,_EDGE)
    if j==2:
        # A partly rolled slatted blind, with a pair of fine suspension cords.
        for n in range(7):box(-.965,y-.261-n*.054,1.128,1.007,.046,.027,_REED)
        for x in [-1.334,-.605]:
            beam((x,y-.186,1.154),(x,y-.868,1.154),.011,_CHAR,n=3)


def _lookout(j,tower):
    box(0,0,0,3.314,.135,2.3,0xa1967f)
    beamcol=[0x504439,0x403e36,0x67523c,0x60443a,0x483d34][j]
    for i in range(2 if tower else 1):
        y=(2.626 if i else .135)
        h=(1.319 if i else 1.62)
        a=1.172 if i else 1.458
        b=.792 if i else .987
        if i:
            box(0,y-.096,0,2*a+.327,.125,2*b+.215,_OAK)
        for d in _SIDES:
            z=b*d
            for k in _SIDES:
                x=a*k
                beam((x,y-.082,z),(x,y+h,z),.079,beamcol,.072,5)
                box(x,y,z,.175,.112,.175,0x867665)
                box(x,y+h-.246,z,.263,.101,.254,_OAK)
                beam((x,y+h-.295,z),(x-.264*k,y+h-.09,z),.048,beamcol,n=3)
                if not i:
                    beam((x,y+h-.365,z),(x+.226*k,y+h-.088,z+.258*d),.046,beamcol,n=3)
                if d==-1:
                    beam((x,y+.423,z),(x,y+.423,-z),.049,_OAK,n=4)
                    beam((x,y,z*.026),(x,y+.453,z*.026),.043,_OAK)
            if d<0 or i:
                for x in [-.482,.482]:
                    beam((x,y,z),(x,y+.442,z),.041,beamcol)
                beam((-a,y+.407,z),(a,y+.407,z),.053,beamcol)
                beam((-a,y+.192,z),(a,y+.192,z),.039,beamcol)
            box(0,y+h-.153,z,2*a+.41,.134,.142,beamcol)
            box(a*d,y+h-.15,0,.133,.138,b*2+.392,beamcol)
        if not i:
            # The scholar's desk with a loose sheet and a weighted brush.
            box(0,y+.344,0,1.278,.068,.671,0x674f39)
            for x in _SIDES:box(.479*x,y,0,.077,.349,.561,_EDGE)
            box(-.087,y+.414,.044,.582,.012,.437,_PAPER)
            box(.365,y+.414,-.126,.21,.031,.101,_CHAR)
            beam((-.244,y+.438,-.134),(.132,y+.438,.115),.012,_OAK,n=3)
        if not i and tower:
            box(0,y+h-.047,0,2.284,.907,1.541,0x80715d)
        p=_canopy(y+h,a+.528,b+.529,j,hip=True,small=tower)
    bulb(0,p+.131,0,.096,.163,_OAK,5)
    beam((0,p+.067,0),(0,p+.411,0),.061,_CHAR,.016,5)


def building(kind,style):
    """A single study, thatched cottage, open pavilion or double-eaved belvedere."""
    j=int(style)%5
    if kind in ('house','hut'):_residence(j,kind=='hut')
    elif kind in ('pavilion','tower'):_lookout(j,kind=='tower')
    else:raise ValueError(kind)


def _basket(x,y,z,r,h):
    for i in range(7):
        u=i*pi/3;c=cos(u);s=sin(u)
        a=(x+r*c*.74,y,z+r*s*.74)
        b=(x+r*c,y+h,z+r*s)
        if i:
            q(P,a,b,Q,_REED if i%2 else _TEA)
            tri(Q,b,(x,y+h*.81,z),_OAK)
            q(Q,b,(b[0],b[1]-.019,b[2]),(Q[0],Q[1]-.019,Q[2]),_OAK)
        P,Q=a,b


def _robe(c,short=False,drift=0.):
    a=.37 if short else .179
    prof=[(a,.294,.217,drift),(a+.057,.292,.213,drift),
          (.486,.247,.187,.52*drift),(.682,.178,.144,0),
          (.746,.175,.149,0),(.924,.206,.161,0),(1.018,.194,.111,0),(1.07,.089,.086,0)]
    for i in range(13):
        angle=(i+.5)*pi/6;u=cos(angle);v=sin(angle)
        k=1+.059*cos(5*angle+.52)
        strip=[(u*r*k+t,y,z*v*k) for y,r,z,t in prof]
        if i:
            for j in range(len(prof)-1):
                hue=(_EDGE if j==3 else tint(c,.77) if j==0 else tint(c,1.+.058*cos(5*angle)))
                q(last[j],strip[j],strip[j+1],last[j+1],hue)
            tri(last[0],strip[0],(0,a+.023,0),_SMOKE)
        last=strip
    # Layered collar, loose tie and two small running pleats.
    for side in _SIDES:
        w=(side*.103,1.066,.068)
        p=(-.006*side,.953,.166)
        beam(w,p,.028,_PAPER if c!=_PAPER else _EDGE,n=4)
        if side==1:beam(p,(-.136,.797,.114),.024,_PAPER,.014)
        q((-.106,.728,.126),(-.09,.715,.131),
          (-.081+side*.047,.462,.198),(-.098+side*.044,.468,.194),_OAK)
        tri((.044*side,.686,.147),(.128*side+drift,a+.08,.203),
            (.1*side+drift,a+.086,.207),tint(c,.696))


def _face(j,hat):
    hair=0x292825;skin=0xecc39f
    # The larger cranium and tapered chin are also readable at long distance.
    beam((0,1.028,0),(0,1.163,0),.083,skin,n=6)
    bulb(0,1.246,.019,.215,.226,skin,11,rz=.941)
    bulb(0,1.322,-.039,.233,.181,hair,10)
    for d in _SIDES:
        bulb(.198*d,1.239,.009,.039,.048,skin,4)
        bulb(.183*d,1.279,.083,.04,.115,hair,4)
        # Ink dots, eyebrows and a single warm touch on the cheeks.
        bulb(.08*d,1.244,.197,.016,.029,hair,5,rz=.61)
        beam((d*.053,1.299,.186),(d*.107,1.297,.156),.008,hair,.004,3)
        tri((d*.101,1.206,.191),(d*.125,1.198,.182),(d*.14,1.208,.173),0xd19273)
    beam((-.024,1.16,.18),(.023,1.16,.18),.006,0xaa654d,n=3)
    if j in (1,7,8):
        beam((0,1.129,.147),(.008,1.001,.22),.047,0x51483b,.005,5)
        for d in _SIDES:beam((0,1.169,.176),(.086*d,1.127,.166),.011,_SMOKE,.005,3)
    if hat:
        for i in range(11):
            u=i*pi/5
            a=(.357*cos(u),1.361+.032*cos(2*u),.357*sin(u))
            b=(a[0]*.49,1.521,a[2]*.49)
            if i:
                q(A,a,b,B,0xb99964 if i%2 else _REED)
                tri(B,b,(0,1.589,0),_TEA)
                beam(A,a,.016,_OAK,n=3)
            A,B=a,b
    elif j in (1,7,8):
        beam((0,1.383,-.057),(0,1.556,-.081),.207,_SMOKE,.147,7)
        bulb(0,1.555,-.081,.157,.036,hair,7)
        beam((.03,1.44,-.192),(-.083,1.145,-.263),.043,hair,.021)
    elif j==5:
        for d in _SIDES:bulb(.142*d,1.454,-.066,.097,.103,hair,5)
    else:
        bulb(0,1.491,-.059,.106,.131,hair,6)
        beam((-.155,1.508,-.061),(.142,1.469,-.061),.014,_REED,n=4)
        bulb(-.137,1.505,-.061,.036,.033,_CINNABAR,4)


def _figure(j,boat=False,fish=False):
    col=[0x827055,0xe8dcc3,0xc1b599,0x525d57,0x988364,
         0xaaa388,0x605c51,0x555954,0xb5a582,0xb38771][j]
    c=_CINNABAR if j==2 else _TEA
    walk=0 if boat or j in [1,4,5,7,9] else .074
    for d in _SIDES:
        u=d*(.119 if boat else .093)
        bulb(u,.051,walk*d+.037,.081,.051,_CHAR,5,rz=1.439)
        beam((u,.063,walk*d),(.082*d,.47,.004),.073,_EDGE,.09,5)
    _robe(col,boat or j in (0,3,5,6),-.036 if walk else .008)
    _face(j,boat or j in (0,3,6))
    for d in _SIDES:
        elbow=(.284*d,.827,.077)
        if boat:
            wrist=(d*.15,.961+.083*d,.29+.076*d) if fish else (.242+.109*d,.952-.064*d,.294+.188*d)
        elif j==0:wrist=(.196*d,.936-.067*d,.334)
        elif j==2 and d==1:wrist=(.288,1.044,.203)
        elif j==3:wrist=(.348*d,1.,.115)
        elif j==5:wrist=(.212*d,1.057-.028*d,.281)
        elif j==6:wrist=(.277*d,.873-.087*d,.213*d)
        elif j==8 and d==1:wrist=(.277,.915,.199)
        else:wrist=(d*.084,.807+.037*d,.251)
        beam((.157*d,.982,0),elbow,.102,col,.114,6)
        u,v,z=wrist
        near=tuple(.11*elbow[k]+.89*wrist[k] for k in range(3))
        beam(elbow,near,.112,col,.142,6)
        beam(near,wrist,.143,tint(col,.72),.129,6)
        bulb(u,v,z,.071,.077,0xdeb28a,5)
    if boat:
        # Woven rain cape with a stepped edge.
        beam((0,.746,-.069),(0,1.065,-.019),.323,0x9c865f,.133,8)
    elif j==0:
        beam((-.366,1.076,.319),(.372,.851,.336),.029,_TEA,.011,4)
    elif j==2:
        beam((.268,.824,.247),(.318,1.964,.014),.018,_OAK,n=5)
        top=(.318,1.939,.014)
        for i in range(10):
            t=i*pi/4.5
            p=(.318+.522*cos(t),1.768-.077*cos(t),.014+.522*sin(t))
            if i:
                tri(top,P,p,0xb56143 if i%2 else 0xb9694b)
                beam(P,p,.009,c,n=3)
                beam(top,p,.008,_OAK,n=3)
            P=p
        bulb(*top,.039,.049,_SMOKE,5)
    elif j==3:
        for d in _SIDES:
            beam((0,1.098,-.068),(.627*d,.974,.062),.038,_TEA,.024)
            for k in _SIDES:
                beam((.608*d,.983,.056),(.608*d,.486,.054+.178*k),.014,_OAK,n=3)
            _basket(.608*d,.239,.055,.193,.257)
    elif j in (1,4,7):
        frag=((-.19,.817,.276),(.185,.929,.27))
        beam(*frag,.069,_PAPER,n=8)
        for d in _SIDES:bulb(.194*d,.872+.056*d,.27,.038,.052,_OAK,4)
    elif j==5:
        beam((-.294,1.208,.233),(.461,.942,.307),.018,_TEA,n=4)
    elif j==6:
        box(0,.532,-.271,.414,.596,.217,_OAK)
        for i in range(3):beam((-.243,.582+.198*i,-.378),(.243,.582+.198*i,-.378),.019,_REED,n=3)
        beam((.282,.024,.39),(.263,1.45,.14),.023,_OAK,n=4)
    elif j==8:
        beam((.3,.017,.312),(.275,1.22,.17),.029,_OAK,n=4)
    elif j==9:
        _basket(0,.463,.299,.208,.219)
        for d in _SIDES:beam((.181*d,.687,.298),(0,.818,.242),.017,_OAK,n=3)


def actor(j):
    """Ten distinct silhouettes including scholar, peddler and umbrella carrier."""
    _figure(int(j)%10)


def _crew(x,y,fish):
    # Build in the boatman's local frame, then put the feet on the deck.
    # Only newly appended faces are transformed. The caller's space survives.
    import watercity as wc
    X,Z,C,S=wc.X,wc.Z,wc.C,wc.S
    mark=len(allFaces)
    try:
        space()
        _figure(0,True,fish)
    finally:
        wc.X,wc.Z,wc.C,wc.S=X,Z,C,S
    def position(u,v,z):
        return (x+.769*z,y+.769*v,-.769*u)
    for k in range(mark,len(allFaces)):
        f=allFaces[k]
        allFaces[k]=tuple(w(position(*p)) for p in f[:3])+f[3:]
    if fish:
        a=position(-.15,.878,.214)
        b=position(.15,1.044,.366)
        beam(a,b,.026,_OAK,n=4)
        c=(x+.845,1.593,-.45)
        d=(x+1.624,1.729,-.778)
        e=(x+2.507,1.505,-1.111)
        beam(b,c,.022,_TEA,.015,n=4)
        beam(c,d,.015,_TEA,.012,n=3)
        beam(d,e,.012,_TEA,.009,n=3)
        beam(e,(e[0]+.027,-.135,e[2]),.004,_EDGE,n=3)
    else:
        a=position(.133,1.016,.106)
        b=position(.351,.888,.482)
        start=tuple(1.547*u-.547*v for u,v in zip(a,b))
        end=tuple(3.162*v-2.162*u for u,v in zip(a,b))
        beam(start,end,.032,_OAK,.028,4)
        beam(end,(x+1.862,-.184,-1.073),.031,_TEA,.038,4)
        beam((x+1.59,.077,-.997),(x+1.862,-.184,-1.073),.066,_OAK,.087,4)


def _sail(j):
    shift=-.638 if j==0 else -.241
    height=[3.224,3.769,4.163,3.587][j]
    beam((shift,.256,0),(shift,height+.31,0),.069,_SMOKE,.028,6)
    for d in _SIDES:beam((shift,height+.124,0),(d*2.236,.378,d*.296),.012,_EDGE,n=3)
    def p(t,r):
        return (shift+(1.065-.252*t)*r-.148*t+.111*sin(t*2*pi),
                .963+(height-.963)*t+.076*r,
                (.57 if j%2 else .31)*r+.459*sin(t*pi)+.044*sin(t*2*pi*j))
    for i in range(8):
        u=i/8;v=(i+1)/8
        for s in _SIDES:
            q(p(u,s),p(v,s),p(v,0),p(u,0),tint([_SILK,_PAPER,0xc8b18d,0xd0ccb9][j],1.-.035*(i%2)))
        beam(p(u,-1.028),p(u,1.028),.018,_TEA,n=3)
    beam(p(1,-1.031),p(1,1.031),.021,_EDGE,n=4)
    if j in (1,3):
        q((shift,height+.25,0),(shift-.387,height+.258,.126),
          (shift-.399,height+.122,.123),(shift,height+.079,0),_CINNABAR)
        tri((shift-.387,height+.258,.126),(shift-.754,height+.144,.077),
            (shift-.399,height+.122,.123),0xb35e42)
    box(-1.241,.299,.052,.602,.321,.628,0xa38960)
    for d in _SIDES:
        box(-1.241+d*.176,.306,.051,.058,.337,.642,_OAK)


def _awning(j):
    def p(u,k):
        return (u,.33+.779*sin(k*pi/8),.542*cos(k*pi/8))
    reed=[0x99825f,0xba9a6a,0x736753,0x8d866f][j]
    for i in range(8):
        q(p(-1.689,i),p(-1.689,i+1),p(.394,i+1),p(.394,i),tint(reed,.914+.071*(i%2)))
        for j0 in [-1.695,-.649,.401]:
            beam(p(j0,i),p(j0,i+1),.029,_OAK,n=3)
    beam((.413,.356,.491),(.413,1.292,.491),.023,_OAK,n=3)
    if j==1:bulb(.414,1.211,.484,.086,.131,0xb27346,6,12)


def junk(sail,j):
    """Six-unit shallow-draft hull, +X prow and a single standing boatman."""
    j=int(j)%4
    def edge(t,d):
        return (3*t,.296+.277*t**4+.054*t**5,d*.568*(1-.871*t**4))
    def bottom(t,d):
        u,h,r=edge(t,d)
        return (u*.938,-.206+.134*t**4,r*.626)
    paint=[0x714e32,0x7b6449,0x5b5342,0x7f6748][j]
    for i in range(12):
        u=i/6-1;v=(i+1)/6-1
        q(edge(u,-1),edge(v,-1),edge(v,1),edge(u,1),tint(_REED,.974+.062*(i%2)))
        q(bottom(u,-1),bottom(v,-1),bottom(v,1),bottom(u,1),_CHAR)
        for d in _SIDES:
            a,b,c,e=edge(u,d),edge(v,d),bottom(v,d),bottom(u,d)
            q(a,b,c,e,tint(paint,1-.027*(i%2)))
            beam(a,b,.041,_SMOKE,n=4)
            q((a[0],a[1]-.061,a[2]+.004*d),(b[0],b[1]-.061,b[2]+.004*d),
              (b[0],b[1]-.094,b[2]),(a[0],a[1]-.094,a[2]),_REED)
    for d in _SIDES:
        q(edge(d,-1),edge(d,1),bottom(d,1),bottom(d,-1),_EDGE)
    if sail:_sail(j)
    elif j!=3:_awning(j)
    else:
        for u in [-1.387,-.718,-.037]:
            _basket(u,.326,-.037,.27,.41)
        box(-1.986,.381,.083,.392,.044,.751,_TEA)
    x=1.294
    y=.296+.277*(x/3)**4+.054*(x/3)**5
    _crew(x,y,not sail and j in (2,3))

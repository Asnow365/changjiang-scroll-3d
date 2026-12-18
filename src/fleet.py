"""Large craft of the Changjiang. Y up, prow +X and mean river level 0.

All passengers, rigging and sweeps belong to the moving hull. The three
families are merchant junks, roofed pleasure boats and river galleys.
"""
from watercity import *
import craft as _craft
import watercity as _wc

CREW = (2, 2, 2, 2, 2, 2, 2, 7, 9, 7)

_INK = 0x332f2b
_WALNUT = 0x664836
_OCHRE = 0x99714f
_HONEY = 0xc59559
_ECRU = 0xead7b5
_SILK = 0xf4e8cb
_LACQUER = 0x93432e
_RED = 0xb44e37
_INDIGO = 0x455859
_CORD = 0x544338
_SIDES = (-1,1)
_DECK = .49


def _wale(x,d):
    t = x / 4.5
    b = 1.172 * (1-.732*t**4-.109*t**5)
    s = max(0,abs(x)-3.45)
    return x, _DECK + (.281+.086*t)*s*s, d*b


def _hull(j):
    """Sheer at the stem, straight working deck and flared topsides."""
    plank = (0x70513d,0x634735,0x72523a,0x624739,0x704634,0x674132,
             0x5d473e,0x624938,0x5d4430,0x70573d)[j]
    stripe = (_LACQUER,_OCHRE,_INDIGO,_HONEY,_HONEY,_LACQUER,_RED,_INK,_INDIGO,_OCHRE)[j]
    def frame(x,d):
        _,y,b = _wale(x,d)
        t = (x/4.5)**4
        return [(x,y,b),(x,y-.103,b*.986),(x,y-.182,b*.974),
                (.984*x,.02,b*.91),(.943*x,-.384+.201*t,b*.687)]
    for i in range(17):
        x = (i-8)*.5625
        a,b = frame(x,-1),frame(x,1)
        if i:
            q(A[0],a[0],b[0],B[0],tint(0xba9468,.945+.055*(i%2)))
            q(A[4],a[4],b[4],B[4],_INK)
            for last,now in ((A,a),(B,b)):
                for k,c in enumerate((_INK,stripe,plank,tint(plank,.78))):
                    q(last[k],last[k+1],now[k+1],now[k],tint(c,1.-.028*(i%2)))
                beam(last[0],now[0],.066,_WALNUT,n=4)
        if i in (0,16):
            for k in range(4):q(a[k],a[k+1],b[k+1],b[k],plank)
            beam(a[0],b[0],.074,_INK,n=4)
        A,B = a,b
    # Low guard rails. Leave the rowing stations clear of top rails.
    for d in _SIDES:
        for lo,hi,n in ([(-2.83,-2.19,2),(2.16,4.23,3)] if j>=7 else [(-2.83,4.23,11)]):
            for k in range(n+1):
                p = _wale(lo+(hi-lo)*k/n,d)
                u,v,z = p
                b = (u,v+.291,z)
                beam(p,b,.041,_LACQUER if j in (4,5,6) else _WALNUT,n=4)
                if k:beam(A,b,.037,_OCHRE if j<4 else _WALNUT,n=4)
                A = b
        # A painted protective eye following the changing slope of the bow.
        p0,p1=frame(3.9375,d)[2:4]
        p3,p2=frame(4.5,d)[2:4]
        def dot(a,b):
            # Project the painted ring onto the two actual forward facets.
            x,y=4.187+.775*a,.276+.298*a+b
            for u,v in ((p1,p2),(p2,p3)):
                dx,dy=x-p0[0],y-p0[1]
                ux,uy=u[0]-p0[0],u[1]-p0[1]
                vx,vy=v[0]-p0[0],v[1]-p0[1]
                det=ux*vy-uy*vx
                k,l=(dx*vy-dy*vx)/det,(dy*ux-dx*uy)/det
                if min(k,l)>=0:break
            return x,y,p0[2]*(1-k-l)+u[2]*k+v[2]*l+d*dr
        for r,c,dr in ((.145,_INK,.006),(.122,_ECRU,.011),(.071,_INK,.016)):
            for k in range(9):
                a = k*pi/4
                p = dot(r*cos(a),r*sin(a))
                if k:tri(last,p,dot(0,0),c)
                last = p
        beam((4.31,.765,d*.275),(4.63,1.092,d*.314),.074,_WALNUT,.053,5)
        beam((4.57,1.028,d*.313),(4.659,1.114,d*.32),.066,_HONEY,.068,5)
    # An upright transom rudder and suspended tiller.
    beam((-4.53,-.367,0),(-4.288,1.035,0),.069,_INK,n=5)
    q((-4.53,-.367,0),(-4.422,.278,0),(-4.884,.217,0),(-4.817,-.348,0),plank)
    beam((-4.336,.923,0),(-3.438,1.025,.047),.048,_OCHRE,.034,4)


def _light(x,y,z,length=.327):
    """Silk lantern. The luminous material is confined to the paper shell."""
    beam((x,y+.144,z),(x,y+length,z),.016,_CORD,n=3)
    bulb(x,y,z,.126,.184,0xe09651,6,12)
    for d in _SIDES:
        beam((x,y+d*.126,z),(x,y+d*.158,z),.082,_LACQUER,n=5)
    beam((x,y-.154,z),(x,y-.278,z),.025,_RED,.013,4)


def _pennon(x,y,z,size,c=_RED):
    """A trailing forked pennon and a second, narrower streaming tail."""
    def p(t,r):
        return (x-size*t,y+size*(.052*sin(2*pi*t)-.134*t+(.169-.08*t)*r),
                z+size*.121*sin(2.4*pi*t))
    for i in range(8):
        t,u=i/8,(i+1)/8
        q(p(t,0),p(t,.83),p(u,.83),p(u,0),tint(c,.963+.037*(i%2)))
        q(p(t,.83),p(t,1),p(u,1),p(u,.83),_HONEY)
    tri(p(1,.42),p(1,1),p(1.28,1.14),c)
    tri(p(1,.42),p(1,0),p(1.18,-.19),c)
    for i in range(6):
        t,u=i/8,(i+1)/8
        q(p(t,-.33),p(t,-.14),p(u,-.14),p(u,-.33),_LACQUER)


def _passenger(j,x,z,angle):
    # Build once in model coordinates. Restore the upstream transform even
    # if an actor fails, then transform only this passenger into ship space.
    saved = _wc.X,_wc.Z,_wc.C,_wc.S
    n = len(allFaces)
    try:
        space()
        _craft.actor(j)
    finally:
        _wc.X,_wc.Z,_wc.C,_wc.S = saved
    c,s=.625*cos(angle),.625*sin(angle)
    def place(a,b,d):
        return w((x+c*a-s*d,_DECK+.625*b,z+s*a+c*d))
    for i in range(n,len(allFaces)):
        f=allFaces[i]
        allFaces[i]=tuple(place(*p) for p in f[:3])+f[3:]


def _blade(a,b):
    """Long loom, broadened shoulder and a dark immersed paddle blade."""
    u,v,z = b
    c = tuple(.249*e+.751*f for e,f in zip(a,b))
    beam(a,c,.028,_OCHRE,.042,5)
    beam(c,b,.061,_WALNUT,.083,5)
    q((c[0]-.056,c[1],c[2]),(c[0]+.056,c[1],c[2]),
      (u+.122,v,z),(u-.136,v,z),_OCHRE)


def _hands(x,z,d,sitting=False):
    """Boatman looking astern, with both hands on his sweep."""
    # d selects the port or starboard bench.
    y = _DECK
    k = -.194 if sitting else 0.
    col = (0x786c56 if d<0 else 0x526160) if sitting else _WALNUT
    if not sitting:
        for r in _SIDES:
            beam((x+r*.071,y,z+r*.093),(x,y+.321,z+r*.068),.05,_INK,.067)
    else:box(x,y+.068,z,.281,.073,.291,_OCHRE)
    beam((x,y+.174+k*.45,z),(x-.048,y+.438+k,z),.156,col,.086,6)
    beam((x,y+.35+k,z),(x-.046,y+.624+k,z),.103,col,.143,6)
    beam((x,y+.391+k,z),(x-.01,y+.443+k,z),.113,_INK,.127,6)
    bulb(x-.068,y+.735+k,z,.119,.137,0xdcb28c,6)
    bulb(x-.048,y+.795+k,z,.126,.095,_INK,6)
    beam((x-.059,y+.796+k,z),(x-.06,y+.918+k,z),.224,0xb49361,.024,8)
    a=(x-.209,y+.546+k,z-d*.123)
    b=(x-1.11,-.111,d*(2.427 if sitting else 2.046))
    _blade(a,b)
    for r,t in zip(_SIDES,(0.,.153)):
        hand=tuple(u*(1.-t)+v*t for u,v in zip(a,b))
        elbow=(x-.107,y+.429+k,z+r*d*.149)
        beam((x-.046,y+.566+k,z+r*d*.109),elbow,.074,col,.059,4)
        beam(elbow,hand,.065,col,.052,4)
        bulb(*hand,.044,.045,0xe1b792,4)


def _mast(x,h,reach,j,small=False):
    """Battened lug sail with a full belly, a rising yard and fan-shaped head."""
    beam((x,_DECK,0),(x,h+.696,0),.095 if not small else .074,_WALNUT,.034,7)
    for d in _SIDES:
        foot=_wale(x-d*reach*1.043,d)
        beam(foot,(x,h+.433,0),.017,_CORD,.011,3)
    # The leading edge stays forward of the mast. The trailing edge sags
    # below each batten. A shadow line is sewn into the horizontal joins.
    lo = 1.78 if not small else 1.538
    col = (0xe7cfaa,0xf0dcb2,0xdbc298,0xf2e2c3)[j%4]
    if small:col=tint(col,.906)
    n=10 if not small else 7
    def at(t,v):
        full=sin(t*pi)
        u=(v-.5)*2
        # The broad cargo sail, tall narrow lug and reefed head have
        # different cuts, even when seen as silhouettes from a distance.
        taper=(.209,.258,.358,.121)[j]
        a=x+reach*(u*(1-taper*t+.065*full)-.066*t-.045*full)
        pitch=(.181,.133,.249,.036)[j]
        b=lo+(h-lo)*t+reach*((.084+pitch*t)*u-.041*sin(v*pi))
        z=.036+reach*(u*(.266 if j%2 else .196)+full*(.063+.189*sin(pi*v))+
                     .018*sin(t*pi*n*.5)**2*sin(v*pi))
        return a,b,z
    for i in range(n+1):
        t=i/n
        for k in range(5):
            u,v=k/5,(k+1)/5
            a,b=at(t,u),at(t,v)
            if i<n:
                patch=(not small and ((j==2 and i in (4,5) and k==1) or
                                      (j==3 and i==2 and k in (2,3))))
                colour=tint(col,.986+.021*(i%2)-.012*cos(k*pi)-.048*sin(k*pi*.2)*sin(pi*t))
                q(a,b,at(t+1/n,v),at(t+1/n,u),tint(colour,1.115) if patch else colour)
            beam(a,b,.037 if i in (0,n) else .022,_OCHRE if i not in (0,n) else _WALNUT,n=3)
        for d in (0,1):
            if i:
                p,q0=at(t-1/n,d),at(t,d)
                beam(p,q0,.023 if not d else .016,_WALNUT if not d else _CORD,n=3)
    # Sheets, running lifts, tackle and rigging on the leeward side.
    for side in (0,1):
        d=side*2-1
        beam(at(0,side),_wale(x+d*1.26*reach,d),.015,_CORD,n=3)
        beam(at(1,side),(x,h+.517,0),.016,_CORD,n=3)
    for k in (0,.235,.447):
        beam(at(k,0),(x-reach*1.224,.716,-.92),.012,_CORD,n=3)
    _pennon(x,h+.486,0,reach*.839,_INDIGO if small else _RED)
    bulb(x,h+.699,0,.064,.082,_HONEY,5)


def _awning(lo,hi,width,bottom,depth,j):
    """Bent bamboo ribs under a woven reed cover, open at both ends."""
    def pt(x,t):
        return x,bottom+depth*sin(pi*t)**.83,width*cos(pi*t)
    colour=(0x9b805c,0xb4956d,0x837461,0x918069)[j%4]
    for i in range(10):
        a,b=i/10,(i+1)/10
        q(pt(lo,a),pt(lo,b),pt(hi,b),pt(hi,a),tint(colour,.96+.057*(i%2)))
        for x in (lo,(lo+hi)/2,hi):
            beam(pt(x,a),pt(x,b),.027,_WALNUT,n=3)
    for d in _SIDES:
        beam((lo,bottom,width*d),(hi,bottom,width*d),.049,_WALNUT)
        for x in (lo,hi):
            if bottom>_DECK+.06:
                beam((x,_DECK,width*d),(x,bottom,width*d),.041,_WALNUT)


def _cargo(x,z,h,j):
    box(x,_DECK,z,.612,h,.688,0xb38d64 if j%2 else 0x987a57)
    for dx in (-.21,.21):box(x+dx,_DECK+.003,z,.047,h+.019,.706,_WALNUT)


def _coil(x,z):
    # A flattened spiral of mooring line beside the forward bollard.
    for i in range(41):
        r=.051+.00425*i
        a=.182*pi*i
        p=(x+r*cos(a),_DECK+.022,z+r*sin(a))
        if i:beam(last,p,.017,_OCHRE,n=3)
        last=p
    beam(last,(x+.281,_DECK+.053,z+.169),.017,_OCHRE,n=3)
    beam((x+.281,_DECK,z+.169),(x+.281,_DECK+.199,z+.169),.049,_INK,n=5)
    beam((x+.211,_DECK+.168,z+.169),(x+.351,_DECK+.168,z+.169),.037,_WALNUT,n=4)


def _merchant(j):
    pair=j in (1,3)
    _coil(2.413,.543)
    x=-.779 if pair else (.206 if j==0 else .429)
    _mast(x,(6.434,7.063,6.971,6.236)[j],1.341 if pair else 1.943,j)
    if pair:
        _mast(1.789,4.397 if j==1 else 5.09,.929,j,True)
    _awning(-2.763,-1.348 if pair else -.301,.872,_DECK+.051,
            .867 if j!=2 else 1.006,j)
    for u in ([.041,.746] if pair else [1.125,1.872]):
        for d in _SIDES:_cargo(u,d*.398,.444+.083*d,j+(u>1))
    beam((-2.437,.493,.988),(-2.437,2.278,.988),.039,_WALNUT,.026,5)
    beam((-2.698,2.262,.988),(-1.967,2.262,.988),.027,_INK,n=4)
    _light(-2.062,1.943,.988)
    if not pair:
        _pennon(-2.437,2.071,.988,.827,_INDIGO if j==0 else _LACQUER)
        for d in _SIDES:
            beam((x,(6.434 if j==0 else 6.971)+.567,0),_wale(3.791*d,-d),.016,_CORD,.012,3)


def _roof(x,y,a,b,rise,colour):
    """Low swept hips. The ridge runs parallel to the keel."""
    def p(t,u,d):
        return (x+(a-.571*b*t)*u,
                y+rise*(.437*t+.563*t*t)+.199*abs(u)**5*(1-t)**2,
                d*b*(1-t))
    for d in _SIDES:
        for k in range(8):
            u=k/4-1
            for i in range(4):
                t=i/4
                p0,p1=p(t,u,d),p(t+.25,u,d)
                q(p0,p1,p(t+.25,u+.25,d),p(t,u+.25,d),tint(colour,1.-.046*(k%2)))
                if not i:
                    beam(p0,p(0,u+.25,d),.043,_INK,n=4)
                if k in (2,4,6):
                    beam(p0,p1,.017,tint(colour,1.28),n=3)
        for i in range(4):
            t=i/4
            if i==3:tri(p(t,d,-1),p(t,d,1),p(1,d,1),colour)
            else:q(p(t,d,-1),p(t,d,1),p(t+.25,d,1),p(t+.25,d,-1),colour)
            for s in _SIDES:
                beam(p(t,d,s),p(t+.25,d,s),.044,_INK,n=4)
        beam(p(0,d,1),p(0,d,-1),.047,_INK,n=4)
        u,v,z=p(1,d,1)
        beam((u,v,z),(u+d*.154,v+.162,z),.066,_INK,.033,5)
    beam(p(1,-1,1),p(1,1,1),.064,_INK,n=5)


def _salon(x,y,a,b,h,j,open_air=False):
    timber = _LACQUER if j!=6 else _WALNUT
    shade = (0x434644,0x41413b,0x454d4d)[j-4]
    box(x,y,0,2*a+.134,.115,2*b+.126,timber)
    box(x,y+h-.127,0,2*a+.126,.127,2*b+.123,_WALNUT)
    for d in _SIDES:
        for s in _SIDES:
            beam((x+a*s,y,b*d),(x+a*s,y+h,b*d),.072,timber,n=5)
        if not open_air:
            # Rice-paper lights under carved lintels, with a solid dado below.
            q((x-a,y+.102,b*d),(x+a,y+.102,b*d),
              (x+a,y+h-.099,b*d),(x-a,y+h-.099,b*d),_ECRU,11)
            q((x+a*d,y+.102,-b),(x+a*d,y+.102,b),
              (x+a*d,y+h-.099,b),(x+a*d,y+h-.099,-b),_OCHRE)
            box(x,y+.099,b*d,2*a,.232,.082,timber)
            for k in range(1,12):
                px=x+a*(k/6-1)
                beam((px,y+.29,b*d),(px,y+h-.088,b*d),
                     .023 if k%3 else .052,_WALNUT if k%3 else timber,n=4)
            for u in (y+.349,y+h*.617,y+h-.217):
                beam((x-a,u,b*d),(x+a,u,b*d),.027,_WALNUT,n=4)
            if j!=6:
                # Lozenge tracery under the lintel. The lattice sits on both
                # exterior walls, fractionally forward of the paper lights.
                z=(b+.015)*d
                for k in range(4):
                    mx=x+(k-1.5)*a*.5
                    top=y+h-.218
                    low=y+h*.617
                    for t in _SIDES:
                        p=(mx+t*.207*a,(top+low)/2,z)
                        beam((mx,top,z),p,.015,_OCHRE,n=3)
                        beam(p,(mx,low,z),.015,_OCHRE,n=3)
                    if j==4:
                        box(mx,y+.152,(b+.046)*d,.395*a,.136,.022,_WALNUT)
                        box(mx,y+.177,(b+.059)*d,.369*a,.084,.018,_LACQUER)
            box(x+(a+.015)*d,y+.143,0,.033,h-.257,.639,_INK)
            box(x+(a+.039)*d,y+.143,-.161,.026,h-.271,.284,timber)
            box(x+(a+.039)*d,y+.143,.161,.026,h-.271,.284,timber)
        else:
            beam((x-a,y+.384,b*d),(x+a,y+.384,b*d),.038,_WALNUT)
            beam((x+a*d,y+.384,-b),(x+a*d,y+.384,b),.038,_WALNUT)
            for k in range(-1,2):
                beam((x+k*a/2,y+.114,b*d),(x+k*a/2,y+.391,b*d),.022,timber)
        beam((x-a-.066,y+h-.063,(b+.066)*d),
             (x+a+.066,y+h-.063,(b+.066)*d),.022,_HONEY,n=3)
    _roof(x,y+h,a+.305,b+.267,.774 if not open_air else .621,shade)


def _barge(j):
    if j==4:
        _salon(-.154,_DECK,2.186,.922,1.463,j)
        mast=-2.799
        for d in _SIDES:
            _light(2.178,1.627,d*1.045,.599)
            _light(-2.463,1.627,d*1.045,.599)
    elif j==5:
        _salon(-.221,_DECK,2.188,.94,1.345,j)
        box(-.221,2.112,0,2.736,.439,1.449,_OCHRE)
        _salon(-.221,2.537,1.342,.729,1.113,j,True)
        mast=-2.882
        for d in _SIDES:_light(2.112,1.498,d*1.066,.599)
    else:
        _salon(-1.271,_DECK,1.073,.887,1.341,j)
        _salon(1.324,_DECK,.91,.833,1.146,j,True)
        mast=.112
        for d in _SIDES:
            _light(2.343,1.318,d*.954,.599)
            _light(-2.481,1.523,d*1.045,.599)
    top=(4.934,5.137,5.438)[j-4]
    beam((mast,_DECK,0),(mast,top,0),.057,_WALNUT,.025,6)
    _pennon(mast,top-.342,0,1.678,_INDIGO if j==6 else _RED)
    _pennon(mast,top-.699,0,1.052,_HONEY)
    bulb(mast,top,0,.058,.091,_HONEY,6)


def _galley(j):
    count=(CREW[j]-1)//2
    for i in range(count):
        x=.182+(i-(count-1)*.5)*.935
        box(x,_DECK+.063,0,.235,.077,1.93,_OCHRE)
        for d in _SIDES:_hands(x,.802*d,d,True)
    if j==7:
        _awning(-2.716,-1.548,.811,_DECK+.143,.881,j)
        _awning(1.613,2.891,.845,_DECK+.161,.726,j)
    elif j==8:
        _awning(-2.699,-1.889,.846,_DECK+.213,.797,j)
    else:
        _awning(-2.663,1.482,.845,1.664,.514,j)
        _coil(2.393,.548)
        _cargo(2.283,-.466,.346,1)
        for d in _SIDES:
            beam((-.35,_DECK,d*.838),(-.35,1.684,d*.838),.038,_WALNUT)
    x = 1.823 if j==9 else -.253
    h = (4.935,5.854,5.196)[j-7]
    beam((x,_DECK,0),(x,h,0),.071,_WALNUT,.029,6)
    bulb(x,h,0,.064,.095,_HONEY,6)
    _pennon(x,h-.363,0,1.778,_INDIGO if j==7 else _RED)
    for d in _SIDES:
        anchor=(-2.663,1.664,d*.845) if j==9 else _wale(-2.793,d)
        beam(anchor,(x,h-.435,0),.014,_CORD,n=3)
        beam(_wale(3.352,d),(x,h-.589,0),.014,_CORD,n=3)
    if j==8:
        # A furled sail lashed to the yard above the oarsmen.
        def at(t):
            return (x+t*1.82,3.558+t*.338,-.066+.343*t)
        beam(at(-1.044),at(1.044),.059,_WALNUT,n=6)
        for i in range(8):
            a,b=at(i/4-1),at(i/4-.75)
            middle=tuple((u+v)*.5 for u,v in zip(a,b))
            beam(a,middle,.09,_ECRU,.157,6)
            beam(middle,b,.157,_SILK,.09,6)
            beam(a,tuple(.922*u+.078*v for u,v in zip(a,b)),.103,_CORD,n=6)
        for d in _SIDES:beam(at(d),(x,h-.503,0),.014,_CORD,n=3)
    else:
        _pennon(x,h-.793,0,1.361,_HONEY if j==9 else _RED)
    beam((3.057,_DECK,0),(3.057,2.111,0),.044,_WALNUT,.024,5)
    beam((3.057,2.066,-.603),(3.057,2.066,.603),.029,_WALNUT,n=4)
    for d in _SIDES:_light(3.057,1.754,d*.557)


def ship(j):
    """Append one detailed vessel. CREW[j] includes the helmsman."""
    j=int(j)%10
    _hull(j)
    _hands(-3.179,.447,1)
    if j<7:
        _passenger((6,1,0,8,2,4,9)[j],3.101,-.061,-1.214)
        if j<4:_merchant(j)
        else:_barge(j)
    else:
        _galley(j)

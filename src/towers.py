"""Riverside landmarks for the ink-wash Yangtze handscroll.

Original miniature silhouettes inspired by Chinese timber-building traditions.
Each object appends faces in the caller's local frame. Front is +Z, ground Y=0.
"""
from watercity import *

_INK=0x292d2c
_ROOF=0x414745
_EDGE=0x585951
_BRONZE=0x968060
_GOLD=0xc1a268
_STONE=0x9e9889
_BASE=0x77766b
_PAPER=0xebe0c8
_LIME=0xd4c8ad
_OAK=0x695243
_RED=0x88452f
_POST=0x664237
_RAIL=0x714837
_PALE=0xc2af8d
_BOTH=(-1,1)


def _lantern(x,y,z,s=1):
    beam((x,y,z),(x,y-.18*s,z),.013*s,_INK)
    bulb(x,y-.286*s,z,.115*s,.162*s,0xb74b30,6,12)
    beam((x,y-.41*s,z),(x,y-.461*s,z),.062*s,_BRONZE,.054*s,5)
    beam((x,y-.454*s,z),(x,y-.554*s,z),.026*s,_RED,.007*s,4)


def _finial(x,y,z,s):
    beam((x,y-.04*s,z),(x,y+.698*s,z),.114*s,_BRONZE,.02*s,8)
    bulb(x,y+.164*s,z,.159*s,.131*s,_GOLD,8)
    bulb(x,y+.40*s,z,.071*s,.094*s,_GOLD,6)


def _base(a,b,h,count=4):
    """Stone terrace, dressed upper coping and a central stair at the front."""
    box(0,0,0,2*a,h-.094,2*b,_BASE)
    box(0,h-.157,0,2*a+.032,.068,2*b+.04,_STONE)
    box(0,h-.096,0,2*a+.19,.096,2*b+.19,_LIME)
    rise=h/count
    w=min(1.28,a*.47)
    for k in range(count):
        box(0,0,b+.118+.226*k,2*w,h-(k+1)*rise+.004,.234,_STONE)
    for side in _BOTH:
        x=side*(w+.067)
        beam((x,h+.045,b),(x,.102,b+.226*count),.101,_LIME)
        for i in range(-4,5):
            x0=i*a*.207
            if abs(x0)>w+.2:
                box(x0,h*.478,b+.018,.028,h*.448,.041,_BASE)
    return h


def _hip(y,a,b,h,ridge=.4,style='hip',quality=1):
    """Four slopes share the same corner curves.

    A pair of curved seams define the gable of the gate. On the lake tower,
    round shoulders narrow toward a short, raised helmet ridge.
    """
    k=min(.92,max(.064,ridge))
    lift=.338 if style=='helmet' else .299 if quality else .232
    n=12 if quality else 8
    steps=5 if style=='helmet' else 4 if quality else 3
    def curve(u,t,axis,d):
        # u runs along a face from corner to corner, t from ridge to eave.
        if style=='helmet':
            f=(1.-t**.59)**1.29
        elif style=='gate':
            f=(1.-t)**1.34
        else:
            f=(1.-t)**1.72
        width=k+(1-k)*t
        if style=='gate':width=k+(1-k)*max(0.,(t-.47)/.53)
        if axis:
            x,z=a*width*d,b*t*u
            spring=.32*(1-t)+u**4*t**1.68
        else:
            x,z=a*width*u,b*t*d
            spring=(.32*(1-t)+t**1.68)*u**4
        # Intermediate slopes disappear under the next balcony.
        return x,y+min(h*f+lift*spring,100 if quality else .594-.04*t),z
    def lower(p,dy):return p[0],p[1]+dy,p[2]
    for axis in (0,1):
        for side in _BOTH:
            def p(u,t):return curve(u,t,axis,side)
            for j in range(n):
                u=2*j/n-1;v=u+2/n
                shade=1.+.059*cos(1.631*j)
                for i in range(steps):
                    s,t=i/steps,(i+1)/steps
                    tone=tint(_ROOF,shade*(1.098-.109*s-.056*axis))
                    A,B,C,D=p(u,s),p(v,s),p(v,t),p(u,t)
                    if axis and i==0:tri(A,C,D,tone)
                    else:q(A,B,C,D,tone)
                    if i and (quality or (j%2==0)):
                        # Varying ink strokes follow the glaze on the tiled slopes.
                        w=(u+v)*.5
                        A,B=p(w-.007,s),p(w+.007,s)
                        E,F=p(w+.007,t),p(w-.007,t)
                        q(*[lower(g,.011) for g in (A,B,E,F)],_EDGE)
                u0=p(u,1);u1=p(v,1)
                q(u0,u1,lower(u1,-.101),lower(u0,-.101),_INK)
                q(lower(u0,-.101),lower(u1,-.101),
                  (u1[0]*.672,y-.094,u1[2]*.672),(u0[0]*.672,y-.094,u0[2]*.672),_OAK)
                if quality and not axis:
                    beam(u0,u1,.029,_EDGE,n=3)
            if not axis:
                for dx in _BOTH:
                    for i in range(steps):
                        beam(p(dx,i/steps),p(dx,(i+1)/steps),.059,_INK,n=4)
                    px,py,pz=p(dx,1)
                    beam((px,py,pz),(px+dx*.124,py+.141,pz+side*.111),.068,_INK,.027)
                    if quality:
                        bulb(px,py+.056,pz,.054,.069,_BRONZE,5)
    if not quality:return y+h
    # The ridge gradually climbs toward the two ceramic end ornaments.
    for j in range(8):
        beam(curve(j*.25-1,0,0,1),curve(j*.25-.75,0,0,1),.104,_INK,n=5)
    if quality:
        for d in _BOTH:
            x,y0,z=curve(1,0,1,d)
            v=(x+.097*d,y0+.227,z)
            beam((x,y0,z),v,.138,_INK,.093,n=6)
            beam(v,(x-.103*d,y0+.31,z),.089,_EDGE,.022,n=4)
    return y+h


def _screen(base,a,b,h,n,m,gate=False,style=0):
    """Two-sided latticed paper panels laid behind the perimeter colonnade."""
    for axis in (0,1):
        w=(b if axis else a);d=(a if axis else b)
        count=m if axis else n
        for s in _BOTH:
            def p(x,y,z):return ((d+z)*s,base+y,x) if axis else (x,base+y,(d+z)*s)
            def pane(x,y,u,v,z,c,mat=0):
                q(p(x,y,z),p(u,y,z),p(u,v,z),p(x,v,z),c,mat)
            for i in range(count):
                l=(2*i/count-1)*w;r=(2*(i+1)/count-1)*w
                centre=(l+r)/2
                door=not axis and i==count//2
                if gate and door:
                    pane(l,h*.81,r,h,0,_POST)
                    for u in (l,r):
                        beam(p(u,.007,0),p(u,.827*h,0),.098,_RED)
                    continue
                pane(l,0,r,h,0,_PAPER if style!=1 else _LIME)
                x=centre-(r-l)*.379;u=centre+(r-l)*.379
                y=.04 if door else h*.235;v=h*.76
                pane(x-.044,y-.028,u+.044,v+.045,.014,_POST)
                pane(x,y,u,v,.024,_OAK if door else 0xd8bf91,0 if door else 11)
                if not door:
                    for k in range(1,4):
                        t=x+(u-x)*k*.25
                        pane(t-.015,y,t+.015,v,.034,_INK)
                    for t in [y+(v-y)*f for f in (.24,.76)]:
                        pane(x,t-.014,u,t+.014,.041,_OAK)
                else:
                    pane(centre-.021,y,centre+.021,v,.039,_INK)
                    for k in _BOTH:
                        a0=centre+k*(r-l)*.08
                        pane(a0-.025,h*.388,a0+.025,h*.441,.048,_GOLD)
                pane(l-.029,0,l+.029,h,.053,_POST)
            if not (gate and not axis):pane(-w,.037,w,.144,.051,_POST)
            pane(-w,.813*h,w,.912*h,.048,_RED if style else _OAK)


def _rail(a,b,y,n,m,light=False):
    for axis in (0,1):
        w=b if axis else a
        d=a if axis else b
        count=m if axis else n
        for side in _BOTH:
            def p(x,h):return (side*d,y+h,x) if axis else (x,y+h,side*d)
            for height,radius in [(.16,.03),(.463,.04)]:
                beam(p(-w,height),p(w,height),radius,_RAIL)
            for i in range(count):
                u,v=w*(2*i/count-1),w*(2*(i+1)/count-1)
                for t in ([.5] if light else [.28,.72]):
                    x=u+t*(v-u)
                    beam(p(x,.137),p(x,.47),.028,_OAK,n=3)
            for i in range(int(axis),count+1-int(axis)):
                x=w*(2*i/count-1)
                beam(p(x,.0),p(x,.537),.057,_POST)
                if not light:bulb(*p(x,.529),.045,.043,_BRONZE,n=4)


def _floor(a,b,y,h,n=3,m=3,balk=True,gate=False,style=0,light=False):
    """Outward-facing post and bracket assemblies beneath a tier of eaves."""
    if balk:
        box(0,y-.245,0,2*a+.394,.155,b*2+.394,_POST)
        box(0,y-.104,0,2*a+.502,.107,b*2+.502,_PALE)
        _rail(a+.182,b+.182,y,n,m,light)
    _screen(y,a*.775,b*.75,h,n,m,gate,style)
    for axis in (0,1):
        w=b if axis else a
        d=a if axis else b
        count=m if axis else n
        for side in _BOTH:
            def p(x,h0,r=0):
                return ((d+r)*side,y+h0,x) if axis else (x,y+h0,(d+r)*side)
            beam(p(-w-.235,h-.154),p(w+.235,h-.154),.109,_POST,.102)
            beam(p(-w-.158,h-.261),p(w+.158,h-.261),.055,_RED)
            for i in range(int(axis),count+1-int(axis)):
                u=w*(2*i/count-1)
                beam(p(u,.012),p(u,h+.081),.098,_RED if not style else _POST,.081,6)
                # Low stone stylobate, paired transverse bracket arms.
                beam(p(u,0),p(u,.107),.132,_STONE,.105,6)
                beam(p(u-.20,h-.341),p(u+.20,h-.341),.076,_OAK)
                beam(p(u,h-.319),p(u,h-.029,.376),.076,_POST,.048)
                if not axis:
                    for j in _BOTH:
                        beam(p(u+j*.063,h-.287),p(u+j*.273,h-.16),.045,_OAK)
            if not axis:
                for j in _BOTH:
                    _lantern(*p(w*.78*j,h-.153,.09),.856 if balk else 1)
    # Blank dark signboard with old gilt edge.
    for s in _BOTH:
        box(0,y+h-.438,s*(b+.109),1.153,.342,.079,_GOLD)
        box(0,y+h-.408,s*(b+.152),1.084,.283,.053,0x313f3c)


def _yellow_crane():
    # Four bracketed storeys, receding over a broad pavilion terrace.
    y=_base(4.32,3.69,.567)
    for k,(a,b,h) in enumerate([(3.37,3.08,2.15),(2.92,2.78,1.92),
                                 (2.53,2.36,1.83),(2.17,2.09,1.783)]):
        _floor(a,b,y,h,3,3,k>0,False,0,True)
        top=k==3
        cap=_hip(y+h,a+1.018,b+1.052,1.912 if top else .968,
                 .126 if top else .262,'hip',int(top))
        if not top:
            # Solid drum linking balcony to the floor below, under the canopy.
            box(0,y+h-.031,0,a*1.39,.669,b*1.424,_LIME)
            y+=h+.733
    _finial(0,cap,0,1.103)


def _lake_tower():
    y=_base(4.12,2.98,.589)
    for k,(a,b,h) in enumerate([(3.61,2.68,2.13),(3.03,2.24,1.956),(2.58,1.941,1.78)]):
        _floor(a,b,y,h,5 if not k else 3,3,k>0,False,k!=0)
        cap=_hip(y+h,a+.987,b+.888,1.996 if k==2 else .916,
                 .347 if k==2 else .522,'helmet' if k==2 else 'hip',int(k==2))
        if k<2:
            box(0,y+h-.053,0,a*1.429,.629,b*1.31,_LIME)
            y+=h+.673


def _gatehouse():
    y=_base(5.83,2.529,.512)
    # Long roof with lifted gable ends and a through passage at the centre.
    _floor(4.94,2.395,y,2.324,5,3,False,True)
    cap=_hip(y+2.324,6.058,3.167,2.219,.772,'gate',1)
    for d in _BOTH:
        x=d*4.52
        # Inner jamb walls bound the open passage, clear of both side aisles.
        xj=d*.805
        box(xj,y,0,.093,2.31,3.60,_LIME)
        box(xj,y,0,.144,.195,3.61,_BASE)
        for z in (-1.73,-.603,.603,1.73):
            box(xj,y,z,.176,2.321,.145,_POST)
        for z in (-1.69,1.69):
            box(d*3.49,y,z,1.62,.094,.316,_BASE)
        for t in _BOTH:
            beam((x,y+2.167,t*2.147),(x,y+2.743,t*.656),.099,_POST)
            beam((x,y+2.26,t*1.589),(x,y+2.56,t*1.137),.073,_OAK)
        # Dressed gable lattice above the lower sweep of the hipped roof.
        x0=d*4.735
        base=y+3.421
        tri((x0,base,-1.15),(x0,base,1.15),(x0,y+4.483,0),_PALE)
        beam((x0,base,-1.15),(x0,base,1.15),.068,_POST)
        for j in range(-3,4):
            z=j*.257
            beam((x0,base,z),(x0,y+4.481-.236*abs(j),z),.044,_POST,n=5)
        for t in _BOTH:
            beam((x0,base,1.15*t),(x0,y+4.483,0),.057,_POST)
    box(0,y+1.901,0,1.58,.244,3.61,_OAK)
    _finial(0,cap,0,.543)


def _oct(x,y,z,r,h,c):
    def p(i,b):return (x+r*sin((i-.5)*pi/4),y+b,z+r*cos((i-.5)*pi/4))
    for i in range(8):
        q(p(i,0),p(i,h),p(i+1,h),p(i+1,0),c)
        tri((x,y+h,z),p(i,h),p(i+1,h),tint(c,1.11))


def _pagoda():
    _oct(0,0,0,2.63,.245,_BASE)
    _oct(0,.245,0,2.53,.201,_LIME)
    _oct(0,.446,0,2.339,.131,_STONE)
    for j in range(3):
        box(0,0,2.43+.182*j,1.96,.178*(3-j),.186,_STONE)
    y=.577
    for level in range(7):
        k=1-level*.068
        r=1.596*k
        h=(1.917 if not level else 1.566)*(.85+.15*k)
        b=y+h
        e=r+.918*k+.221
        _oct(0,y-.098,0,r+.617*k,.105,_OAK)
        _oct(0,y-.04,0,r+.644*k,.05,_PALE)
        _oct(0,y,0,r,h,_PAPER)
        for i in range(8):
            mid=i*pi*.25
            if not level and i%2==0:
                _lantern(2.06*sin(mid),b+.119,2.06*cos(mid),.837)
            def p(u,d,z=0):
                a=r*cos(pi/8)+z
                return (sin(mid)*a+u*cos(mid),y+d,cos(mid)*a-u*sin(mid))
            # Deep-set openings. The wood lattice is revealed only at close range.
            w=r*.194
            for j in (0,1):
                dx=w-.052*j
                v=.226+j*.059 if level else .055+j*.047
                q(p(-dx,v,.014+j*.02),p(dx,v,.014+j*.02),
                  p(dx,h*.752-.057*j,.014+j*.02),p(-dx,h*.752-.057*j,.014+j*.02),
                  _INK if not j else 0xccb98f,11 if j and (i+level)%3!=1 else 0)
            for j in (-1,1):
                x=j*w*.33
                q(p(x-.016,.21,.047),p(x+.016,.21,.047),p(x+.016,h*.75,.047),p(x-.016,h*.75,.047),_OAK)
            beam(p(-r*.38,.0),p(-r*.38,h),.068,_POST,.064)
            beam(p(-r*.45,h-.137),p(r*.45,h-.137),.066,_RED)
            if level:
                width=(r+.573*k)*sin(pi/8)
                z=.573*k*cos(pi/8)
                beam(p(-width,.024,z),p(-width,.477,z),.048,_POST)
                beam(p(-width,.402,z),p(width,.402,z),.042,_RAIL)
                beam(p(-width,.162,z),p(width,.162,z),.031,_OAK,n=3)
            # Concentric polygons form turned eaves. Shared hip tips carry bells.
            rise=.588 if level<6 else 1.226
            def pt(u,t,dy=0):
                m=mid+u*pi/8
                rad=(e*t+(.483*r if level<6 else .063)*(1-t))*cos(pi/8)/cos(u*pi/8)
                return (rad*sin(m),b+rise*(1-t)**1.419+.218*t*t*u**4+dy,rad*cos(m))
            for j in range(4):
                a=j*.5-1
                for m in range(3):
                    t=m/3
                    q(pt(a,t),pt(a+.5,t),pt(a+.5,t+1/3),pt(a,t+1/3),
                      tint(_ROOF,1.11-.075*m+.047*sin(j*4.2)))
                q(pt(a,1),pt(a+.5,1),pt(a+.5,1,-.074),pt(a,1,-.074),_INK)
                q(pt(a,1,-.074),pt(a+.5,1,-.074),pt(a+.5,.42,-.384),pt(a,.42,-.384),_POST)
            for j in range(3):
                beam(pt(-1,j/3),pt(-1,(j+1)/3),.033,_EDGE,n=3)
            x,py,z=pt(-1,1)
            beam((x,py-.057,z),(x,py-.229,z),.016,_INK,.028,3)
            bulb(x,py-.247,z,.05,.067,_BRONZE,4)
        if level<6:
            _oct(0,b-.13,0,r*.781,.673,_LIME)
            y=b+.525
        else:
            u=b+rise
            beam((0,u-.178,0),(0,u+1.56,0),.172,_BRONZE,.019,n=8)
            for j in range(6):
                bulb(0,u+.081+j*.177,0,.287-.03*j,.092,_GOLD if j%2 else _BRONZE,8)
            bulb(0,u+1.109,0,.11,.152,_GOLD,7)


def _walled_gate():
    # The sunlit passage is open through the full wall depth.
    W,D,H=8.745,2.161,3.521
    r=1.188
    spring=1.392
    for s in _BOTH:
        box(s*(W+r)*.5,.421,0,W-r,H-.421,D*2,_STONE)
        box(s*(W+r)*.5,0,0,W-r,.304,D*2+.26,_BASE)
        box(s*(W+r)*.5,.304,0,W-r,.117,D*2+.156,_LIME)
    for k in range(16):
        def arch(i):
            a=i*pi/16
            return -r*cos(a),spring+r*sin(a)
        x,y=arch(k);u,v=arch(k+1)
        q((x,y,-D),(x,y,D),(u,v,D),(u,v,-D),_BASE)
        for s in _BOTH:
            z=D*s
            q((x,y,z),(u,v,z),(u,H,z),(x,H,z),_STONE)
            def ring(i,rad):
                a=i*pi/16
                return -rad*cos(a),spring+rad*sin(a),z+.039*s
            q(ring(k,r),ring(k+1,r),ring(k+1,r+.254),ring(k,r+.254),
              tint(_BASE,1+.123*sin(k*2.12)))
    for s in _BOTH:
        z=D*s
        for dx in _BOTH:
            box(dx*(r+.127),0,z+.017*s,.254,spring,.055,_BASE)
        for k in range(7):
            y=.46+.409*k
            for side in _BOTH:
                for i in range(7):
                    x0=(1.563+i*.99+.436*(k%2))*side
                    shade=tint(_BASE,.995+.086*sin(i+k))
                    # Fine ink joints following the dressed ashlar courses.
                    for x1,y1,w,h in [(x0,y,.888,.024),(x0+.455*side,y+.181,.029,.347)]:
                        u=x1-w/2
                        v=u+w
                        d=z+s*.021
                        q((u,y1,d),(v,y1,d),(v,y1+h,d),(u,y1+h,d),shade)
        box(0,H-.62,z+.072*s,1.44,.407,.172,_BASE)
        box(0,H-.577,z+.114*s,1.265,.326,.14,_LIME)
        box(0,H-.131,z,.136+2*W,.17,.286,_LIME)
        for side in _BOTH:
            for i in range(6):
                box(side*(4.718+i*.69),H,z,.424,.469,.331,_STONE)
                box(side*(4.718+i*.69),H+.469,z,.472,.069,.372,_BASE)
    box(0,H-.06,0,W*2,.176,D*2+.106,_STONE)
    _floor(3.792,1.812,H+.116,1.849,5,3,False,False,True)
    _hip(H+1.965,4.736,2.644,.923,.641,'gate',0)
    box(0,H+1.963,0,5.849,.64,2.78,_PAPER)
    _floor(2.921,1.404,H+2.693,1.745,3,3,True,False,True)
    _hip(H+4.438,3.886,2.367,1.488,.636,'gate',1)


def landmark(j):
    """0 seven-tier pagoda, 1 Crane, 2 Yueyang, 3 monastery gate, 4 town gate."""
    (_pagoda,_yellow_crane,_lake_tower,_gatehouse,_walled_gate)[j]()

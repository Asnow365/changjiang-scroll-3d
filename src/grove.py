"""Small models for the riverbanks of Ten Thousand Li of the Yangtze.

A positive y points up. The base of each trunk extends below its origin.
The irregular facets, open sprays and hanging leaves are all geometry.
Only the foliage gets the renderer's lightly wind-swept material (4).
"""
from watercity import *
from random import Random

_BARK=(0x433B34,0x544737,0x383433,0x393735,0x645345)
_LEAVES=(0x4C5140,0x464840,0x525348,0x64644F,0x363E3B,0x454A42)
_TEA=(0x837F62,0x908465,0x787655,0x726E59,0x616652)


def _shift(p,a,length,up=0):
    return p[0]+length*cos(a),p[1]+up,p[2]+length*sin(a)


def _stem(p,v,r,color,r2):
    beam(p,v,r,color,r2,3)


def _twig(p,v,r,color,angle,leaf=0):
    # An ink flick with a triangular cross section, tapering to a point.
    x,y,z=p
    dx,dy,dz=v[0]-x,v[1]-y,v[2]-z
    azimuth=atan2(dz,dx)
    c0,s0=cos(azimuth),sin(azimuth)
    length=sqrt(dx*dx+dy*dy+dz*dz)
    def end(t):
        w=r*sin(t)/length
        return (x-s0*r*cos(t)+c0*dy*w,
                y-(dx*c0+dz*s0)*w,
                z+c0*r*cos(t)+s0*dy*w)
    a,b,c=(end(angle+i*2*pi/3) for i in range(3))
    tri(a,b,v,color,leaf)
    tri(b,c,v,color,leaf)
    tri(c,a,v,color,leaf)


def _trunk(nodes,radii,bark):
    # Slightly projecting root flares break up the foot of the trunk.
    for i in range(3):
        _twig((0,.33,0),_shift((0,-.16,0),i*2.094,.50),.112,bark,i)
    # A common section at each crook keeps the bark continuous as it bends.
    for i,(p,r) in enumerate(zip(nodes,radii)):
        b=nodes[min(i+1,len(nodes)-1)]
        a=nodes[max(0,i-1)]
        dx,dy,dz=(b[k]-a[k] for k in range(3))
        ring=[]
        for k in range(4):
            angle=.57+k*.5*pi+.12*sin(2.2*i)
            x,z=cos(angle)*r,sin(angle)*r
            y=-.65*(x*dx+z*dz)/dy
            ring.append((p[0]+x,p[1]+y,p[2]+z))
        if i:
            for k in range(4):
                c=tint(bark,(.82,1.08,1,.92)[k]+.023*i)
                q(prev[k-1],ring[k-1],ring[k],prev[k],c)
        prev=ring
    q(ring[3],ring[2],ring[1],ring[0],bark)


def _patch(g,p,r,h,col,a,n):
    # A broken shoulder, lifted on one side. The shift of the two rings
    # avoids both the circular outline and the radiating folds of a cone.
    turn=g.uniform(-.76,.76)
    peak=_shift(p,a+turn,r*g.uniform(.08,.26),.97*h)
    foot=_shift(p,a+2.2,r*.11,-.67*h)
    brim=[]
    shoulder=[]
    for i in range(n):
        t=a+i*2*pi/n+g.uniform(-.19,.19)
        k=g.uniform(.63,.94) if i%2 else g.uniform(.94,1.18)
        slope=.24*cos(t-a-turn)
        brim.append(_shift(p,t,r*k,h*(g.uniform(-.27,.14)+slope)))
        shoulder.append(_shift(p,t+.27,r*g.uniform(.39,.73),h*(g.uniform(.50,.85)+slope)))
    for i,v in enumerate(brim):
        u=brim[i-1]
        x,y=shoulder[i-1],shoulder[i]
        shade=tint(col,g.uniform(.81,1.12))
        tri(foot,u,v,tint(col,g.uniform(.58,.79)),4)
        tri(x,v,u,shade,4)
        tri(x,y,v,tint(shade,g.uniform(1.03,1.22)),4)
        tri(peak,y,x,tint(col,g.uniform(1.05,1.31)),4)
    return peak,brim


def _sprays(g,p,brim,r,col,needles):
    # Tapered clusters of brush dots, fastened at the outer silhouette.
    for v in brim[::2]:
        t=atan2(v[2]-p[2],v[0]-p[0])
        s=g.uniform(.20,.42)*r
        for i in (-1,0,1):
            d=t+i*.64+g.uniform(-.21,.21)
            pen=tint(col,g.uniform(.77,1.45))
            end=_shift(v,d,s*g.uniform(.48,1.01),s*g.uniform(-.23,1.04))
            heel=_shift(v,d+1.5,s*(.30 if needles else .54),s*.27)
            tri(v,heel,end,pen,4)


def _pine(g,j):
    # A low counterbalancing branch, a turning trunk and an exposed elbow.
    # The long, slanting gesture changes sides between neighbouring variants.
    bark=g.choice(_BARK)
    ink=g.choice((0x384237,0x444C3D,0x383F39,0x393F3C,0x2C3935))
    h=g.uniform(4.18,5.24)
    sign=-1 if j%2 else 1
    bend=g.uniform(.39,.91)*sign
    lean=g.uniform(.20,.48)*sign if j%3==1 else g.uniform(.63,.96)*sign
    z=g.uniform(-.21,.21)
    # Distribute the bends differently on an upright tree, a pine
    # stooping over the water, a windswept pine or a gnarled specimen.
    gestures=(
        ((-.06,.16),(.16,.34),(.21,.49),(-.16,.66),(.05,.77),(.32,.92),(.76,1)),
        ((.26,.15),(1,.29),(.90,.43),(.42,.61),(.26,.78),(.84,.93),(1.42,1)),
        ((.07,.14),(.57,.29),(.46,.47),(.97,.66),(.81,.72),(1.2,.88),(1.54,1)),
        ((-.28,.16),(.48,.34),(.56,.49),(-.22,.66),(.18,.71),(.43,.89),(1,1)),
        ((.13,.13),(-.56,.36),(-.49,.55),(-.06,.62),(.4,.78),(.19,.94),(-.59,1)))
    trunk=[(0,-.27,0)]
    for k,(x,y) in enumerate(gestures[j%5]):
        trunk.append((x*(bend if k<4 else lean),y*h,(-.04,z,.06,-z,-.08,.14,z)[k]))
    _trunk(trunk,[.182,.149,.137,.118,.097,.088,.056,.025],bark)
    for i in range(7):
        a=(.13,-2.46,1.78,3.34,-1.14,2.0,.16)[i]*sign+g.uniform(-.37,.37)
        if sign<0:a+=pi
        tip=trunk[-1]
        if i<6:
            p=trunk[(2,3,3,4,5,6)[i]]
            r=(1.08,1.12,1.05,1.09,.89,.67)[i]*g.uniform(.78,1.08)
            k=_shift(p,a+g.uniform(-.51,.39),.34*r,g.uniform(-.32,.15))
            u=_shift(k,a-.12,.52*r,g.uniform(.04,.24))
            tip=_shift(u,a+.23,.19*r,g.uniform(.17,.49))
            _stem(p,k,.083,bark,.062)
            _stem(k,u,.065,bark,.041)
            _stem(u,tip,.042,bark,.022)
            if i%2==0:
                spur=_shift(k,a+1.35,.27,.18)
                _stem(k,spur,.031,bark,.016)
                _twig(spur,_shift(spur,a+1.11,.21,.21),.016,bark,a)
        hue=tint(ink,g.uniform(.92,1.16))
        size=g.uniform(.44,.64)*(1.19 if i==6 else 1)
        _,edge=_patch(g,tip,size,size*g.uniform(.43,.61),hue,a,8)
        _sprays(g,tip,edge,size,hue,True)
        # Offset, overlapping puffs of needles. Leave occasional air gaps.
        for side in (-1,1):
            if side==1 and i in (1,5):continue
            r=size*g.uniform(.46,.77)
            v=_shift(tip,a+side*g.uniform(.81,2.29),size*.75,size*g.uniform(-.09,.32))
            _patch(g,v,r,.54*r,tint(hue,g.uniform(.91,1.31)),a-.28*side,6)


def _round(g,j):
    # Interlock leafy crowns of different sizes, with the occasional
    # warm russet wash at the edge of a stand of darker trees.
    h=g.uniform(3.96,4.96)
    bark=g.choice(_BARK)
    wash=g.choice(_LEAVES+_TEA[:2]) if j%10!=7 else 0x915537
    d=g.uniform(-.49,.49)
    nodes=[(0,-.27,0),(.12-d*.24,h*.265,.065),(d*.53,h*.52,-.097),
           (d-.132,h*.705,.18),(d,h,.055)]
    _trunk(nodes,[.169,.128,.105,.079,.023],bark)
    phase=g.uniform(-1,1)
    for i in range(7):
        a=2.40*i+phase+g.uniform(-.29,.29)
        if i<6:
            root=nodes[1+i//3]
            knee=_shift(root,a-.24,g.uniform(.41,.67),h*g.uniform(.18,.27))
            tip=_shift(knee,a,g.uniform(.32,.67),g.uniform(.40,.91))
            _stem(root,knee,.088,bark,.048)
            _stem(knee,tip,.05,bark,.026)
            if i%2==0:
                branch=_shift(tip,a-1.4,.50,.01)
                _stem(knee,branch,.032,bark,.016)
                _twig(branch,_shift(branch,a-1.3,.19,.23),.017,bark,a)
        else:tip=nodes[-1]
        r=g.uniform(.52,.72) if i!=6 else .76
        col=tint(wash,g.uniform(.78,1.07))
        _,edge=_patch(g,tip,r,g.uniform(.73,.98)*r,col,a,8)
        _sprays(g,tip,edge,r,col,False)
        for k in (-1,1):
            v=_shift(tip,a+k*1.69,.70*r,g.uniform(.01,.57)*r)
            radius=r*g.uniform(.49,.79)
            _patch(g,v,radius,.88*radius,tint(col,g.uniform(.82,1.24)),a-k*.34,6)


def _bare(g,j):
    # Deer-antler branches, bark rendered in angular strokes.
    bark=g.choice(_BARK)
    h=g.uniform(4.13,5.03)
    lean=g.uniform(-.61,.64)
    trunk=[(0,-.27,0),(.17,.245*h,-.11),(-.12,.45*h,.138),
           (lean*.52,.66*h,-.118),(lean,.86*h,.06)]
    _trunk(trunk,[.147,.121,.094,.063,.042],bark)
    for i in range(9):
        p=trunk[1+i//3] if i!=8 else trunk[-1]
        a=i*2.37+j*1.33+g.uniform(-.65,.65)
        r=g.uniform(.64,1.17) if i!=8 else .46
        v=_shift(p,a-.24,.5*r,g.uniform(.32,.71))
        u=_shift(v,a+.17,.50*r,g.uniform(.19,.66))
        hue=tint(bark,g.uniform(.82,1.28))
        _stem(p,v,.061,hue,.043)
        _stem(v,u,.044,hue,.023)
        for k in [-1,1]:
            b=a+g.uniform(.5,1.15)*k
            base=v if k<0 else u
            q0=_shift(base,b,g.uniform(.19,.36),g.uniform(.21,.46))
            _stem(base,q0,.031,hue,.017)
            # A fine hooked terminal and paired short shoots.
            nub=_shift(q0,b-.61,.21,g.uniform(.13,.42))
            _stem(q0,nub,.018,hue,.011)
            _twig(nub,_shift(nub,b-.14,.11,.132),.011,hue,b)
            _twig(nub,_shift(nub,b-1.46,.16,.06),.009,hue,b)
            _twig(q0,_shift(q0,b+.39,.11,g.uniform(.32,.46)),.016,hue,b)
            _twig(base,_shift(base,b+1.1,.28,.14),.021,hue,b)
        if i==0:_twig(u,_shift(u,a-.1,.35,.10),.025,hue,a)


def _bamboo(g,j):
    # Four jointed culms carrying tilted, double-sided blade sprays.
    wash=g.choice(_LEAVES)
    for i in range(4):
        a=i*2.4+j*.77
        h=g.uniform(3.37,5.22) if i!=0 else g.uniform(4.61,5.41)
        s=g.uniform(.31,.46)
        d=g.uniform(.23,.82)
        trunk=[]
        for k in range(4):
            v=k/3
            x,y,z=_shift((0,-.27+v*(h+.27),0),a,s+d*v**1.49)
            trunk.append((x+.18*v**2,y,z))
        for k in range(3):
            _stem(trunk[k],trunk[k+1],.061-.013*k,tint(wash,.68+.10*k),.054-.013*k)
        for k in range(5):
            p=trunk[1+k//2]
            b=a+k*2.28 if k<4 else a+g.uniform(-.49,.49)
            v=_shift(p,b,g.uniform(.23,.45) if k<4 else .118,g.uniform(.061,.37))
            _twig(p,v,.031,tint(wash,.73),b)
            for m in range(7):
                angle=b+(m-3)*.52
                length=g.uniform(.31,.67)
                start=_shift(v,angle,length*.46,g.uniform(-.04,.11))
                tip=_shift(start,angle,.53*length,-g.uniform(.12,.45))
                ridge=_shift(start,angle,.008,.033)
                left=_shift(start,angle+pi/2,.054)
                right=_shift(start,angle-pi/2,.032)
                leaf=tint(wash,g.uniform(.80,1.64))
                q(v,left,tip,ridge,leaf,4)
                q(v,ridge,tip,right,tint(leaf,.79),4)


def _willow(g,j):
    h=g.uniform(3.99,5.22)
    bark=g.choice(_BARK)
    lean=g.uniform(.16,.5)
    nodes=[(0,-.28,0),(-lean*.48,.31*h,-.16),(.51*lean,.59*h,-.042),(lean,h,.18)]
    _trunk(nodes,[.178,.135,.093,.035],bark)
    wash=g.choice(_TEA)
    for i in range(6):
        angle=2.4*i+j*.63
        if i<5:
            base=nodes[1+i//3]
            elbow=_shift(base,angle+.19,.38,h*.18)
            tip=_shift(elbow,angle-.13,g.uniform(.27,.69),g.uniform(.42,.98))
            _stem(base,elbow,.082,bark,.052)
            _stem(elbow,tip,.052,bark,.021)
        else:tip=nodes[-1]
        col=tint(wash,g.uniform(.77,1.06))
        _,brim=_patch(g,tip,.56,.316,col,angle,6)
        puff=_shift(tip,angle+.88,.31,.13)
        _patch(g,puff,.372,.245,tint(col,1.11),angle+.79,5)
        for k,v in enumerate(brim):
            a=angle+k*2*pi/6
            length=min(v[1]-.39,g.uniform(.87,3.24))
            knee=_shift(v,a,g.uniform(.09,.38),-length*.31)
            tail=(knee[0]+.098,knee[1]-.41*length,knee[2]+.077)
            pend=(tail[0]+.17,v[1]-length,tail[2]+.074)
            c=tint(col,g.uniform(.81,1.31))
            # Slim folded ribbons, with dabs of lighter wet ink at the knees.
            offset=a+1.18
            top=_shift(v,offset,.132,-.035)
            side=_shift(knee,offset,.119)
            bottom=_shift(tail,offset,.072)
            q(v,top,side,knee,c,4)
            q(knee,side,bottom,tail,tint(c,.91),4)
            tri(tail,bottom,pend,tint(c,.78),4)
            tri(tail,_shift(tail,offset+.66,.106,-.17),_shift(tail,a,.098,-.30),tint(c,.76),4)
            if k%2==0:
                tri(v,knee,_shift(knee,offset+2.116,.16,-.32*length),tint(c,1.24),4)


_KINDS={'pine':_pine,'round':_round,'bare':_bare,'bamboo':_bamboo,'willow':_willow}


def tree(kind,j):
    """Append one tree. Variant seeds never consume the scene's random stream."""
    _KINDS[kind](Random(431+(int(j)+1)*219+sum(map(ord,kind))),int(j))


def stone(j):
    g=Random(1627+int(j)*341)
    col=g.choice((0x797767,0x736D62,0x675E52,0x655F59,0x575651,0x727263))
    a=g.uniform(0,pi)
    for index,(r,h) in enumerate(((.51,g.uniform(.53,.89)),(.307,.369),(.226,.30))):
        b=a+index*2.28
        p=_shift((0,-.13,0),b,0 if not index else .417)
        top=_shift(p,b+.19,.37*r,h+.13)
        sides=6 if not index else 5
        prev=[]
        for i in range(sides):
            angle=b+i*2*pi/sides
            radius=g.uniform(.73,1.12)*r
            low=_shift(p,angle,radius)
            notch=_shift(low,angle,-radius*g.uniform(-.12,.28),g.uniform(.16,.68)*h+.114)
            upper=_shift(top,angle,radius*g.uniform(.30,.76),g.uniform(-.14,.04)*h)
            prev.append((low,notch,upper))
        for i,(low,mid,upper) in enumerate(prev):
            u,m,v=prev[i-1]
            grey=tint(col,g.uniform(.74,1.13))
            q(u,low,mid,m,grey)
            tri(m,mid,upper,tint(grey,1.11))
            tri(m,upper,v,tint(grey,1.28))
            tri(top,v,upper,tint(grey,1.52))


def reeds(j):
    g=Random(5719+int(j)*233)
    for k in range(7):
        a=k*2.4+.22*j
        p=_shift((0,-.14,0),a,.36*sqrt(k/6))
        col=g.choice(_TEA+_LEAVES)
        for m in range(3):
            angle=a+m*2.1
            h=g.uniform(.38,.85)
            mid=_shift(p,angle,.103,h*.79)
            v=_shift(mid,angle,.184,h*.21)
            q(p,_shift(mid,angle-1.57,.046),v,_shift(mid,angle+1.57,.033),col,4)
        if not k%2:
            b=_shift(p,a,.09,g.uniform(.74,.99))
            tip=_shift(b,a,.069,.163)
            _twig(p,b,.033,col,a)
            _twig(b,tip,.06,g.choice((0xB29973,0xAE9470,0x938666)),a,4)

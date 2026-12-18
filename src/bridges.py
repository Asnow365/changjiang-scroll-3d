"""Water crossings and fishing landings. Local +X runs out from the near bank.
All distances are miniature scene units. Deck height is measured from water.
"""
from watercity import *
from bisect import bisect_right

_INK, _RIB, _POST = 0x403a34, 0x5e5142, 0x655649
_BOARD, _SILK, _REED = 0xa59072, 0xc6b38b, 0x8e7753
_STONE, _GREY, _CAP = 0x999487, 0x746f63, 0xb9af98


def _surface(u, h0, h1, rise):
    return h0 + (h1-h0)*u + 4*rise*u*(1-u)


@lru_cache(maxsize=128)
def _profile(length, h0, h1, kind):
    if kind == 'wood':
        bays = max(3, round(length/2.43))
        xs = [i*length/bays for i in range(bays+1)]
        rise = min(.395, .028*length)
    elif kind == 'arch':
        rise = min(1.82, length*.153)
        n = int(length*.62)*2 + 9
        # These marks also locate the extrados of the fan of voussoirs.
        rm = .38*length + .247
        xs = [0., *[.5*length-rm*cos(i*pi/n) for i in range(n+1)], length]
    else:
        raise ValueError('kind should be wood or arch')
    ys = [_surface(x/length, h0, h1, rise) for x in xs]
    return xs, ys, rise


def deck(x, length, h0, h1, kind='wood'):
    """Exact height on the triangulated walkway, suitable for a traveller's feet."""
    xs, ys, _ = _profile(length, h0, h1, kind)
    x = min(length, max(0., x))
    i = min(len(xs)-2, bisect_right(xs, x)-1)
    return ys[i]+(ys[i+1]-ys[i])*(x-xs[i])/(xs[i+1]-xs[i])


def _course(x, y, u, v, radius, thick, hue, close_left, close_right):
    """Cut stone capping or one wooden board conforming to the humped deck."""
    r = radius
    a, b, c, d = (x,y,-r), (x,y,r), (u,v,r), (u,v,-r)
    e, f, g, h = (x,y-thick,-r), (x,y-thick,r), (u,v-thick,r), (u,v-thick,-r)
    q(a,b,c,d,hue)
    q(e,h,g,f,tint(hue,.61))
    q(a,d,h,e,tint(hue,.8))
    q(b,f,g,c,tint(hue,.76))
    if close_left:q(a,e,f,b,tint(hue,.75))
    if close_right:q(d,c,g,h,tint(hue,.74))


def _wood_bridge(xs,ys):
    n=len(xs)-1
    for i,(x,y) in enumerate(zip(xs,ys)):
        # A narrow crosshead bears on a pair of splayed, bound piles.
        z0=.531
        for side in (-1,1):
            z=side*z0
            beam((x,-.37,z*1.105),(x,y-.098,z),.102,_RIB,.084,5)
            if y>.47:
                box(x,y-.309,z,.168,.053,.168,_REED)
            if y>.70:
                for direction in (-1,1):
                    if 0 <= i+direction <= n:
                        u=x+direction*.47
                        h=y+.47*(ys[i+direction]-y)/abs(xs[i+direction]-x)
                        beam((x,max(.05,y-.724),z),(u,h-.15,z),.058,_POST,.049)
        box(x,y-.258,0,.144,.136,1.53,_POST)
        if not i:continue
        l,h=xs[i-1],ys[i-1]
        for side in (-1,1):
            z=side*z0
            beam((l,h-.127,z),(x,y-.127,z),.106,_INK)
        count=max(5,round((x-l)/.284))
        for j in range(count):
            t,u=j/count,(j+1)/count
            col=tint(_BOARD,.92+.12*sin(3.82*(i*count+j)))
            _course(l+(x-l)*t,h+(y-h)*t,l+(x-l)*u,h+(y-h)*u,
                    .725,.091,col,i==1 and j==0,i==n and j==count-1)
        # Timber handrails, with a lashing at each mortise.
        for side in (-1,1):
            z=.637*side
            beam((l,h+.526,z),(x,y+.526,z),.04,_INK)
            if i==1:box(l,h-.035,z,.091,.651,.091,_POST)
            box(x,y-.035,z,.091,.651,.091,_POST)
            box(x,y+.445,z,.098,.063,.101,_REED)
            m=(x+l)*.5
            box(m,(y+h)*.5-.029,z,.056,.572,.056,_POST)


def _stone_bridge(length,h0,h1,xs,ys,rise):
    n=len(xs)-3
    r=.38*length
    def rim(i,outer):
        x=xs[i+1] if outer else length*.5-r*cos(pi*i/n)
        h=h0+(h1-h0)*x/length
        y=(h+rise-(.235 if outer else .482))*sin(pi*i/n)-.047
        return x,y
    # The intrados runs across the full width. Each keystone tapers toward the
    # underside. Masonry grows directly out of the bank at each springing.
    for i in range(n):
        x,y=rim(i,False);u,v=rim(i+1,False)
        a,b=rim(i,True);c,d=rim(i+1,True)
        hue=tint(_STONE,1.187 if i==n//2 else .97+.14*sin(2.68*i))
        q((x,y,-.663),(u,v,-.663),(u,v,.663),(x,y,.663),tint(hue,.615))
        for side in (-1,1):
            z=.663*side
            q((x,y,z),(a,b,z),(c,d,z),(u,v,z),hue)
            q((a,b,z),(a,ys[i+1]-.119,z),(c,ys[i+2]-.119,z),(c,d,z),
              tint(_GREY,.973+.075*cos(i*1.71)))
            # Thin incised mortar strokes at the individual arch joints.
            if i%2==0:
                z+=.004*side
                beam((x,y,z),(a,b,z),.009,_RIB,n=3)
        if i==0 or i==n-1:
            # The opening springs just below water. A buried extension closes
            # the foot when the same model is inspected from below.
            m=x if i==0 else u
            l=a if i==0 else c
            box((m+l)*.5,-.31,0,abs(m-l),.263,1.326,_GREY)
    for i in (0,len(xs)-2):
        a,b=xs[i:i+2]
        for side in (-1,1):
            z=side*.663
            q((a,-.31,z),(a,ys[i]-.119,z),(b,ys[i+1]-.119,z),(b,-.31,z),_GREY)
        x=a if i==0 else b
        h=ys[0] if i==0 else ys[-1]
        q((x,-.31,-.663),(x,-.31,.663),(x,h-.119,.663),(x,h-.119,-.663),_GREY)
        q((a,-.31,.663),(a,-.31,-.663),(b,-.31,-.663),(b,-.31,.663),_GREY)
    for i in range(len(xs)-1):
        x,u=xs[i:i+2];y,v=ys[i:i+2]
        _course(x,y,u,v,.725,.119,tint(_CAP,1+.053*cos(3.53*i)),i==0,i==n+1)
        for s in (-1,1):
            z=s*.64
            beam((x,y+.057,z),(u,v+.057,z),.083,_STONE)
            beam((x,y+.458,z),(u,v+.458,z),.048,_GREY)
    for i in [0,*range(3,n+1,3),n+2]:
        if 0<i<n+2 and xs[-1]-xs[i]<.49:continue
        for side in (-1,1):
            x,y,z=xs[i],ys[i],.64*side
            box(x,y,z,.128,.511,.128,_STONE)
            box(x,y+.511,z,.159,.058,.159,_CAP)
            if i==0 or i==n+2:bulb(x,y+.606,z,.088,.096,_STONE,5)


def bridge(length,h0,h1,kind='wood'):
    """Append a clear 1.45-unit bridge. Set the local transform before calling."""
    xs,ys,rise=_profile(length,h0,h1,kind)
    if kind=='wood':_wood_bridge(xs,ys)
    else:_stone_bridge(length,h0,h1,xs,ys,rise)
    return lambda x:deck(x,length,h0,h1,kind)


def _creel(x,h,z,r):
    """Bottle-necked bamboo creel, bound at the shoulder and lip."""
    levels=[(0,.79),(.49,1.),(1.04,.85),(1.26,.47),(1.46,.55)]
    def point(i,k):
        a=pi*i*.25
        y,b=levels[k]
        return x+r*b*cos(a),h+y*r,z+r*b*sin(a)
    for i in range(8):
        for k in range(4):
            a,b=point(i,k),point(i+1,k)
            q(a,b,point(i+1,k+1),point(i,k+1),tint(_BOARD,.95-.095*((i+k)%2)))
        for k in (1,4):
            beam(point(i,k),point(i+1,k),.019,_RIB,n=3)
        tri(point(i,4),point(i+1,4),(x,h+1.4*r,z),_INK)


def _rack(x,h,z,span,net):
    """Drying frame, with a sagging diamond net or a row of small river fish."""
    for i in (0,1):
        u=x+i*span
        beam((u,h-.085,z),(u,h+1.68,z),.045,_POST,.032)
        beam((u,h+.11,z-.144),(u,h+.75,z),.024,_POST,n=3)
    beam((x-.101,h+1.53,z),(x+span+.101,h+1.53,z),.039,_RIB)
    if net:
        def knot(i,k):
            f=i/10
            return (x+span*f,h+1.54-.15*k-(.033*k)*sin(pi*f),z+.083*sin(k*.45+f*2))
        for k in range(6):
            for i in range(10):
                if (i+k)%2:continue
                for j in (0,1):
                    beam(knot(i+j,k),knot(i+1-j,k+1),.0088,_RIB,n=3)
        for i in range(10):
            beam(knot(i,6),knot(i+1,6),.011,_POST,n=3)
        for i in range(0,10,2):
            bulb(*knot(i,6),.038,.054,_STONE,n=4)
    else:
        for i in range(6):
            a=x+(i+.5)*span/6
            y=h+1.208+.043*sin(5*i)
            beam((a,y,z),(a,h+1.55,z),.008,_POST,n=3)
            bulb(a,y,z,.078,.182,tint(_CAP,.9+.1*sin(i)),5,rz=.56)
            tri((a,y-.125,z),(a-.082,y-.261,z),(a+.072,y-.235,z),_GREY)


def _rod(x,h,z,s):
    # A split bamboo rod in a forked prop, with its line dropping over the rail.
    beam((x+.36,h,z),(x+.36,h+.571,z+.077*s),.025,_POST)
    p=[(x,h+.34,z),(x+.69,h+.736,z+.148*s),(x+1.21,h+.978,z+.38*s),
       (x+1.804,h+1.04,z+.72*s),(x+2.05,h+.949,z+1.11*s)]
    for i in range(4):
        beam(p[i],p[i+1],.028-i*.005,_REED,.023-i*.005,4)
    a,y,b=p[-1]
    beam((a,y,b),(a+.135,.007,b+.038*s),.006,_INK,n=3)
    bulb(a+.135,.061,b+.038*s,.028,.072,0x9f5033,4)


def pier(length,h,j=0):
    """Append a 2.10-wide timber landing, open across the last 1.8 units."""
    steps=max(3,math.ceil(length/1.82))
    boards=round(length/.283)
    side=-1 if j%2 else 1
    for i in range(boards):
        box((i+.5)*length/boards,h-.095,0,length/boards-.009,.095,2.1,
            tint(_BOARD,.973+.08*cos(i*3.71+j)))
    for s in (-1,1):
        box(length*.5,h-.173,.766*s,length,.102,.121,_RIB)
        for k in range(steps+1):
            x=.103+(length-.206)*k/steps
            top=h-.055 if x>=length-1.8 else h+.173
            box(x,-.46,s*.954,.122,top+.46,.128,_POST)
            if top>h:box(x,top-.069,s*.954,.13,.038,.133,_SILK)
    for i in range(steps+1):
        x=.103+(length-.206)*i/steps
        box(x,h-.25,0,.139,.081,2.034,_RIB)
    size=min(2.24,length-2.82)
    if j==0 or j==2:
        _rack(.54,h,side*.836,size,j==0)
    if j==1 or j==3:
        _rod(.55,h,side*.747,side)
    _creel(.923,h,-side*.703,.25)
    if j in (0,3):
        _creel(1.514,h,-side*.712,.199)
    else:
        for i in range(2):
            x=1.685+i*.43
            box(x,h,-side*.738,.392,.316,.441,0x88725a)
            for k in (-1,1):box(x+k*.119,h-.004,-side*.738,.039,.328,.453,_RIB)

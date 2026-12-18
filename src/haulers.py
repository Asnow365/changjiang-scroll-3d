"""The towpath, mounted travellers and their animals.

All points in this file are local. Ground Y=0 and forward +X, with the
towline passing along the +Z side. Placement belongs to the scene builder.
"""
from watercity import *

_INK=0x292821
_BARK=0x564639
_REED=0xb89868
_RICE=0xe1cfad
_FACE=0xc89160
_SEAL=0x8b432d
_SIDES=(-1,1)


def _skin(rows,n=8,tilt=0):
    """Join oval sections along a sloping axis. Tilt is clockwise from +Y."""
    cs,sn=cos(tilt),-sin(tilt)
    for k,(x,y,z,a,b,col) in enumerate(rows):
        ring=[(x+a*cs*cos(i*2*pi/n),y+a*sn*cos(i*2*pi/n),z+b*sin(i*2*pi/n))
              for i in range(n)]
        for i,p in enumerate(ring):
            if k:
                q(last[i-1],ring[i-1],p,last[i],col)
            else:
                tri((x,y,z),ring[i-1],p,col)
            if k==len(rows)-1:
                tri((x,y,z),p,ring[i-1],col)
        last=ring


def _head(x,y,z,s,dip,hat):
    c,t=cos(dip),sin(dip)
    def p(u,v,w):return x+s*(u*c+v*t),y+s*(v*c-u*t),z+s*w
    _skin([(*p(u,v,0),a*s,b*s,col) for u,v,a,b,col in (
        (.036,-.139,.059,.059,_FACE),(.021,-.071,.119,.112,_FACE),
        (0,.041,.15,.13,0xdda778),(-.016,.097,.139,.128,_INK),
        (-.022,.144,.106,.106,_INK),(-.019,.163,.046,.047,_INK))],8,dip)
    for d in _SIDES:
        bulb(*p(.0,-.011,.118*d),s*.027,s*.038,_FACE,4)
        beam(p(.13,.015,.042*d),p(.11,.019,.086*d),s*.009,_INK,n=3)
        beam(p(.135,-.011,.041*d),p(.116,-.009,.073*d),s*.006,_INK,n=3)
    beam(p(.128,.002,0),p(.155,-.038,0),s*.012,_FACE,s*.019,4)
    beam(p(.136,-.077,-.026),p(.136,-.077,.026),s*.006,_BARK,n=3)
    if hat:
        # Shallow rain hat made of overlapping strips of split bamboo.
        for i in range(13):
            a=i*pi/6
            rim=p(.292*cos(a),.088+.018*cos(2*a),.316*sin(a))
            cap=p(.118*cos(a),.208,.12*sin(a))
            if i:
                q(lo,rim,cap,hi,_REED if i%3 else 0x9a805b)
                tri(hi,cap,p(0,.246,0),0x917650)
                beam(lo,rim,.009*s,_BARK,n=3)
            lo,hi=rim,cap
    else:
        bulb(*p(-.083,.163,0),s*.071,s*.078,_INK,6)
        for d in _SIDES:
            beam(p(.094,.101,.07*d),p(-.137,.057,.075*d),.035*s,_BARK,n=4)
        beam(p(-.128,.107,0),p(-.219,-.022,.08),.03*s,_SEAL,.013*s,4)


def _grasp(point,s):
    x,y,z=point
    bulb(x,y,z,.049*s,.057*s,_FACE,5)
    for i in (-1,0,1):
        u=x+i*.021*s
        beam((u,y+.036*s,z+.018*s),(u,y-.019*s,z+.05*s),.013*s,0xdba270,n=3)
    beam((x-.038*s,y+.019*s,z-.014*s),(x-.047*s,y+.044*s,z+.032*s),
         .018*s,_FACE,n=3)


def puller(j):
    """Return the grip midpoint of a bent tracker, as a local (x,y,z)."""
    j=int(j)%4
    shirt=(0x85735a,0xe0cba2,0xbca788,0x786c5b)[j]
    trousers=(0x857257,0x7e6b50,0x907758,0x97815e)[j]
    lean=(.91,.99,1.105,.84)[j]
    hip=(.511,.534,.508,.537)[j]
    stride=(.311,-.281,.37,-.334)[j]
    # One knee carries the weight. The rear heel is flexed above its sole.
    for d in _SIDES:
        back=d*stride<0
        a=stride*d-.085
        w=.103*d
        ankle=(a,.082 if back else .064,w)
        knee=(a+.202 if back else a+.055,.292 if back else .264,.126*d)
        middle=tuple(.67*k+.33*p for k,p in zip(knee,ankle))
        _skin([(a+.062,0,w,.117,.054,_INK),(a+.066,.025,w,.12,.058,_BARK),
               (a+.021,.063,w,.077,.046,_REED)],6)
        beam(ankle,knee,.046,_FACE,.063,6)
        beam((-.017,hip,w),knee,.115,trousers,.105,7)
        bulb(*knee,.095,.089,trousers,5)
        beam(knee,middle,.104,trousers,.078,6)
        beam(middle,tuple(.89*k+.11*p for k,p in zip(middle,ankle)),
             .081,tint(trousers,.65),.079,6)
        # Puttee tie and split rawhide sandal.
        beam((a+.083,.038,w-.042),(a+.046,.056,w+.04),.013,_BARK,n=3)
        beam((a,.054,w),(a,.099,w),.055,_BARK,n=5)
    c,t=cos(lean),sin(lean)
    def p(u,v,w):return u*c+v*t-.047,hip+v*c-u*t,w
    _skin([(*p(0,v,0),a,b,col) for v,a,b,col in (
        (-.126,.154,.19,_BARK),(-.09,.159,.189,shirt),(.072,.131,.153,shirt),
        (.123,.124,.149,_BARK),(.234,.148,.18,shirt),(.362,.159,.189,shirt),
        (.462,.13,.165,shirt),(.509,.092,.094,tint(shirt,.8)))],10,lean)
    # Knee-length flying sash and crossed lapels.
    for d in _SIDES:
        beam(p(.062,.488,.069*d),p(.16,.31,-.026*d),.018,_RICE,n=3)
        tri(p(.012,.091,d*.154),p(.057,.108,d*.143),p(-.017,-.173,d*.222),_BARK)
    chin=(.522*t+.061,hip+.524*c+.078,0)
    beam(p(0,.436,0),chin,.081,_FACE,.071,5)
    _head(*chin,1,(.38,.44,.54,.33)[j],j in (0,1))
    knot=(chin[0]+.011,hip+.379*c+.027,.272)
    for d in _SIDES:
        shoulder=p(.004,.399,.164*d)
        # Inside hand crosses underneath the collar to reach the same line.
        elbow=p(.226,.257,.252) if d>0 else p(.215,.53,-.109)
        hand=knot[0]-.084*d,knot[1],knot[2]
        cuff=tuple(.41*w+.59*e for w,e in zip(hand,elbow))
        beam(shoulder,elbow,.083,shirt,.091,6)
        bulb(*shoulder,.083,.079,shirt,5)
        bulb(*elbow,.087,.088,shirt,5)
        beam(elbow,cuff,.083,shirt,.087,6)
        beam(cuff,tuple(.89*e+.11*k for e,k in zip(cuff,hand)),.089,_BARK,.082,5)
        beam(cuff,hand,.062,_FACE,.035,6)
        _grasp(hand,1)
    # A dark hemp sling distributes the load across the shoulder.
    for d in _SIDES:
        a=p(-.132,.423,.099*d)
        b=p(-.148,.228,-.085*d)
        beam(a,b,.017,_BARK,n=4)
        beam(a,(knot[0]-.11,knot[1],knot[2]),.013,0x786041,n=4)
    return knot


def _mount(j,buffalo):
    run=not buffalo and j>1
    grazing=buffalo and j==2
    tone=(0x534b40,0x736754,0x514c42)[j] if buffalo else (0x695a45,0x85715a,0x7b6951,0x5a503f)[j]
    broad=1.13 if buffalo else 1.
    _skin([(x,y,0,h,r*broad,tint(tone,w)) for x,y,h,r,w in (
        (-.831,.831,.159,.112,.76),(-.689,.803,.301,.237,.93),
        (-.527,.793,.35,.273,1.),(-.334,.764,.326,.263,.918),
        (-.041,.753,.356,.296,1.),(.158,.782,.333,.284,1.04),
        (.363,.807,.335,.246,.96),(.519,.805,.254,.203,.88),
        (.564,.849,.141,.145,.89))],8,pi/2)
    for d in _SIDES:
        # The foreleg breaks forwards at the knee, the hind leg back at
        # the hock. The two sides carry the weight at opposite phases.
        phase=d*(-1 if j%2 else 1)
        for front in [False,True]:
            step=phase*(1 if front else -1)
            z=d*.174
            hip=(.36 if front else -.554,.801,z)
            knee=(.319+.039*step if front else -.468+.077*step,.539,z)
            ankle=(.35+.063*step if front else -.742+.121*step,.306,z)
            foot_x=.391+.116*step if front else -.68+.098*step
            foot_y=0
            if run:
                if front:
                    ankle=(.643,.349,z) if step>0 else (.393,.395,z)
                    foot_x,foot_y=(.928,0) if step>0 else (.155,.134)
                else:
                    ankle=(-.427,.311,z) if step>0 else (-.846,.294,z)
                    foot_x,foot_y=(-.172,.153) if step>0 else (-1.067,0)
            elif not grazing and step>0 and front:
                foot_y=.059
            foot=(foot_x,foot_y+.087,z)
            _skin([(*foot,.049,.045,_INK),(*ankle,.061,.053,tint(tone,.72)),
                   (*knee,.104,.09,tint(tone,.92)),(*hip,.149,.109,tone)],5)
            _skin([(foot_x+.032,foot_y,z,.089,.053,_INK),
                   (foot_x+.024,foot_y+.047,z,.073,.051,_INK),
                   (foot_x,foot_y+.112,z,.049,.048,_BARK)],5)
    # A narrow bell-shaped water buffalo tail, or a sweeping mule's brush.
    a=(-.759,1.004,0)
    b=(-.954,.872,.027)
    f=(-1.151 if run else -1.033,.571 if run else .452,.123 if j%2 else -.077)
    g=(-1.222 if run else -1.094,.399 if run else .273,f[2]+.021)
    beam(a,b,.032 if buffalo else .063,_INK,n=4)
    beam(b,f,.022 if buffalo else .076,_INK,.02 if buffalo else .051,4)
    beam(f,g,.044 if buffalo else .06,_INK,.009,4)
    if not buffalo:
        beam((b[0],b[1]-.034,b[2]),(-1.19,.365 if run else .208,f[2]),.049,_INK,.006,3)

    # Brisket, sloped neck and tapered bridge of the nose.
    crest=.992 if buffalo else 1.29
    if grazing:crest=.508
    jaw=crest-(.323 if buffalo else .248)
    _skin([(.282,.831,0,.286,.213,tone),(.534,.899 if not grazing else .684,0,.241,.197,tone),
           (.706,crest,0,.206,.166,tint(tone,1.08)),
           (.843,crest+.026,0,.161,.141,tone)],7,pi/2)
    _skin([(.7,crest,0,.151,.138,tone),(.863,crest,0,.186,.161,tone),
           (.979,crest-.082,0,.156,.136,tint(tone,1.16)),
           (1.077,jaw+.083,0,.123,.092,tone),
           (1.17,jaw,0,.111,.115,0xa58b6e if not buffalo else 0x82705b),
           (1.227,jaw-.006,0,.063,.088,_BARK)],7,pi/2)
    for d in _SIDES:
        bulb(.931,crest-.034,.143*d,.03,.026,_INK,4,rz=.63)
        bulb(1.212,jaw+.041,.069*d,.016,.016,_INK,3)
        base=(.799,crest+.095,d*.091)
        if buffalo:
            # First spread the horns sideways, then roll up their black tips.
            tip=(.728,crest+.204,.392*d)
            beam(base,tip,.067,0xbca67b,.043,5)
            beam(tip,(.642,crest+.344,.443*d),.046,_BARK,.012,5)
            beam((.803,crest,.113*d),(.717,crest-.021,.275*d),.071,tone,.026,4)
        else:
            tip=(.743+d*.068,crest+.402,.176*d)
            mid=(.791+d*.033,crest+.269,.137*d)
            beam(base,mid,.049,tone,.068,4)
            beam(mid,tip,.068,tone,.012,4)
            tri((mid[0]+.058,mid[1],mid[2]-.034),
                (mid[0]+.058,mid[1],mid[2]+.034),tip,_INK)
        if not grazing:
            beam((1.131,jaw+.064,.093*d),(.791,crest+.08,.151*d),.014,_BARK,n=3)
    if not buffalo:
        for dx in (0,.12,.23,.35):
            top=(.369+dx,1.126+.81*dx,0)
            beam(top,(top[0]+.137,top[1]+.101,0),.059,_INK,.045,4)
    if not grazing:
        beam((1.131,jaw+.064,-.109),(1.131,jaw+.064,.109),.014,_BARK,n=4)
    return jaw


def _mount_rider(j,buffalo,jaw):
    child=buffalo
    s=.763 if child else 1.
    robe=(_SEAL if j==0 else 0xbc965d) if child else (0x91765b if j==0 else 0xe4d2ad)
    def p(u,v,w=0):return (-.164+u*s,1.064+v*s,w*s)
    _skin([(*p(u,h),a*s,b*s,col) for u,h,a,b,col in (
        (0,.001,.188,.221,robe),(0,.135,.171,.204,robe),
        (0,.199,.143,.14,_BARK),(.022,.407,.132,.169,robe),
        (.071,.498,.1,.125,robe),(.088,.557,.074,.082,_FACE))],7)
    _head(*p(.129,.646),s,.15,not child or j==1)
    flute=child and j==0
    if flute:
        beam(p(.255,.566,-.201),p(.255,.566,.811),.014,_BARK,n=4)
        beam(p(.255,.566,.771),p(.255,.337,.791),.009,_SEAL,n=3)
    for d in _SIDES:
        knee=(.041 if child else .103,.982,.314*d)
        ankle=(.004 if child else -.021,.739 if child else .62,.342*d)
        beam(p(.041,.071,.142*d),knee,.12*s,robe,.104*s,5)
        beam(knee,ankle,.086*s,_FACE if child else _BARK,.055*s,5)
        bulb(ankle[0]+.029,ankle[1],ankle[2],.097*s,.048*s,
             _FACE if child else _INK,5,rz=.52)
        elbow=p(.171,.333,.271*d)
        hand=p(.255,.566,.169+.18*d) if flute else p(.41,.31,.119*d)
        beam(p(.038,.431,.133*d),elbow,.089*s,robe,.099*s,5)
        beam(elbow,hand,.088*s,robe,.073*s,5)
        bulb(*hand,.047*s,.049*s,_FACE,4)
        if not flute:
            beam(hand,(1.133,jaw+.042,.132*d),.01,_BARK,n=3)


def _pack():
    # Pale paired loads slung over the saddle, bound by dark lashings.
    for d in _SIDES:
        _skin([(-.481,1.023,.228*d,.151,.12,_RICE),
               (-.397,1.025,.235*d,.259,.184,_RICE),
               (-.104,1.026,.248*d,.286,.198,0xd2b88e),
               (.129,1.012,.224*d,.212,.133,0xe9d8b2)],7,pi/2)
        for x in (-.344,.007):
            beam((x,1.31,0),(x,1.219,.414*d),.014,_BARK,n=3)
            beam((x,1.219,.414*d),(x,.824,.411*d),.014,_BARK,n=3)
            beam((x,.824,.411*d),(x,.679,.205*d),.014,_BARK,n=3)


def calf(j):
    """A child with flute, a riding child with hat, or a grazing buffalo."""
    j=int(j)%3
    jaw=_mount(j,True)
    if j<2:_mount_rider(j,True,jaw)


def mule(j):
    """Two mounted travellers, a running pack animal or a light-footed mule."""
    j=int(j)%4
    jaw=_mount(j,False)
    if j<2:_mount_rider(j,False,jaw)
    elif j==2:_pack()

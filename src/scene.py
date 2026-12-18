from craft import *
import craft, shutil, towers, fleet, haulers
from ground import height,H,wet,sites
from ground import DT,route,detail
import bridges,grove
from collections import Counter
from scipy.spatial import cKDTree
folder=Path('demo/cache')
folder.mkdir(exist_ok=True,parents=True)
R.seed(609)
rng=np.random.default_rng(234)
library={};objects=[];cast=[];stops=[];anchors=[];foot=[];plants=[];docks=[]
def consume():
    space()
    fs=np.zeros(len(allFaces),DT)
    fs['p']=np.float32([f[:3] for f in allFaces])
    col=np.uint32([f[3] for f in allFaces])
    fs['color']=(col[:,None]>>[16,8,0])&255
    fs['id']=[f[4] for f in allFaces]
    allFaces.clear()
    a,b,c=fs['p'].transpose(1,0,2)
    return fs[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-7]
def define(key,f,*args):
    if key not in library:
        assert not allFaces
        space();f(*args);library[key]=consume()
def place(key,x,y,z,a=0,s=1,kind='set'):
    objects.append((key,x,y,z,a,s,kind))
def prepare():
    for kind in ['house','hut','pavilion','tower']:
        for j in range(5):define(kind+str(j),building,kind,j)
    for kind in ['willow','round','pine','bare','bamboo']:
        for j in range(10):define(kind+str(j),grove.tree,kind,j)
    for j in range(10):define('guest'+str(j),actor,j)
    for j in range(8):define('boat'+str(j),junk,j>=4,j%4)
    for j in range(6):
        define('stone'+str(j),grove.stone,j)
        define('reed'+str(j),grove.reeds,j)
    for j in range(3):define('duck'+str(j),teal,j)

def xy(x,z,a,i,j):return x+i*cos(a)-j*sin(a),z+i*sin(a)+j*cos(a)
def clear(x,z,r,ls):
    return all((x-u)**2+(z-v)**2>(rr+r)**2 for u,v,rr in ls)
def person_at(x,y,z,a,s,j=None):
    if j is None:j=R.randrange(8)
    place('guest'+str(j),x,y,z,a,s,'people')

def support(x,z,y,s,a):
    space(x,z,a)
    for k in [-1.55,0,1.55]:
        for m in [-1.11,1.11]:
            u,v=xy(x,z,a,k*s,m*s)
            h=height(u,v)-.24*s
            beam((k*s,h,m*s),(k*s,y,m*s),.128*s,wood,n=4)
        beam((k*s,y-.159*s,-1.31*s),(k*s,y-.159*s,1.31*s),.115*s,wood)
    space()
def lodge(number,x,z,s,a,kind):
    
    best=None;score=1e4
    def search(rad,count):
        nonlocal score,best
        for i in range(count):
            d=rad*sqrt(i/count)
            u,v=xy(x,z,i*2.39996,d,0)
            if not detail(u,v) or height(u,v)<.065 or not clear(u,v,2.18*s,foot) or not clear(u,v,2.17*s,stops):continue
            heights=[height(*xy(u,v,a,dx*s,dz*s)) for dx in [-1.76,-.9,0,.9,1.76] for dz in [-1.27,0,1.27]]
            lo,hi=min(heights),max(heights)
            if lo<.04 or hi-lo>s*1.24:continue
            effort=d*.146+(hi-lo)*.94
            if effort<score:
                score=effort;best=(u,v,lo,hi)
            if effort<d*.146+.02:break
    search(11,124)
    if not best:search(16,261)
    if best is None:raise ValueError((x,z))
    x,z,lo,hi=best
    foot.append((x,z,s*2.23));y=hi+.135*s
    place(kind+str(number%5),x,y,z,a,s,'building')
    if y-lo>.69*s:support(x,z,y,s,a)
    else:
        space(x,z,a)
        box(0,lo-.24*s,0,3.58*s,y-lo+.24*s,2.57*s,0x99876a)
        space()
    return x,z

def trail(points,r):
    last=None
    for (x,z),(u,v) in zip(points,points[1:]):
        d=math.dist((x,z),(u,v))
        a=atan2(v-z,u-x)
        for t in np.linspace(0,d,max(3,int(d*4))):
            pts=[xy(x,z,a,t,k*r) for k in [-.5,.5]]
            pts=[(i,height(i,j)+.025,j) for i,j in pts]
            if min(p[1] for p in pts)<.052:last=None;continue
            if last:q(*last,*reversed(pts),0xcab998)
            last=pts
def save():
    np.savez(folder/'library.npz',**library)
    ship=0;out=folder/'land.bin'
    shutil.copyfile(folder/'t.bin',out)
    with out.open('ab') as stream:
        for key,x,y,z,a,s,k in objects:
            f=library[key].copy()
            c=cos(a);b=sin(a)
            f['p']=(f['p']@np.float32([[c,0,b],[0,1,0],[-b,0,c]]))*s+np.float32([x,y,z])
            if k=='people':
                f['g']=3+len(cast);cast.append((x,y,z,0.))
            if k=='boat':
                f['g']=1;f['uv'][:,:4]=[ship,round(x*8),round(z*10),round(a*1000)];ship+=1
            f.tofile(stream)
    np.asarray(cast,'<f4').tofile(folder/'actors.bin')
    print(Counter(i[-1] for i in objects),out.stat().st_size//56,'faces')
    (folder/'objects.json').write_text(json.dumps(objects))
    (folder/'stops.json').write_text(json.dumps([anchors,docks]))

def teal(j):
    plumage=[0x685b49,0x493f32,0xe2daca][j]
    bulb(0,.084,0,.295,.154,plumage,7,rz=.52)
    for s in (-1,1):
        bulb(-.034,.12,.095*s,.189,.092,0x393833,5,rz=.41)
    beam((.15,.14,0),(.206,.26,0),.073,plumage)
    bulb(.212,.27,0,.092,.094,0x343832 if j!=2 else plumage,6)
    bulb(.317,.25,0,.066,.025,0xc7834b,6,rz=.65)
    for i in (-1,1):tri((-.38,.21,.037*i),(-.2,.084,-.09*i),(-.16,.2,.096*i),plumage)

def stand(x,z,a,w,d,base):
    space(x,z,a)
    low=min(height(*xy(x,z,a,u*w,v*d)) for u in (-.5,0,.5) for v in (-.5,0,.5))
    box(0,low-.11,0,w,base-low+.11,d,0x867764)
    box(0,base-.16,0,w+.19,.16,d+.15,0xbbaa8a)
    for side in [-1,1]:
        for i in np.arange(-w/2+.25,w/2,.53):
            if abs(i)<1.23:continue
            box(i,base-.529,side*d/2,.497,.338,.068,tint(0x887767,un(.87,1.18)))
        for j in range(4):
            box(0,base-.102*(j+1),side*(d*.5+.124+j*.22),2.23,.102,.25,0xa79880)
    space()
def monument(j,x,z,a,k):
    w,d=[(5,5),(8.15,8.15),(8.98,7),(11.72,6.22),(17.63,5.46)][j]
    w*=k;d*=k
    best=100
    for n in range(363):
        u,v=xy(x,z,n*2.39996,.91*sqrt(n),0)
        if not detail(u,v) or not clear(u,v,max(w,d)*.61,foot+stops):continue
        h=[height(*xy(u,v,a,b*w,c*d)) for b in [-.5,-.25,0,.25,.5] for c in [-.5,0,.5]]
        score=(max(h)-min(h))*.76+.101*sqrt(n)
        if min(h)<.05:continue
        if score<best:best=score;point=(u,v,max(h)+.224,min(h))
    assert best<100,(j,x,z)
    x,z,y,lo=point
    name='landmark'+str(j)
    stand(x,z,a,w,d,y)
    place(name,x,y,z,a,k,'building')
    foot.append((x,z,max(w,d)*.604))
    print('tower',j,round(x,1),round(z,1),round(y,2),round(y-lo,2))
def pier(j,x,z,a,L):
    # A short wharf extends from terra firma; march back to its first abutment.
    for i in np.arange(-10,10,.175):
        u,v=xy(x,z,a,i,0)
        if height(u,v)==0:break
    else:raise ValueError(x,z)
    x,z=xy(u,v,a,-1.24,0)
    h=max(height(x,z)+.124,.48)
    print('landing',j,round(x,1),round(z,1),round(h,2))
    assert height(x,z)>.01 and height(*xy(x,z,a,L-.45,0))==0 and h<1.3
    name='pier'+str(j)
    define(name,bridges.pier,L,h,j%4)
    place(name,x,0,z,a,1,'set')
    docks.append((x,z,a,L,h))
    for d in np.arange(-.3,L+.45,.5):stops.append((*xy(x,z,a,d,0),1.15))
    u,v=xy(x,z,a,L-1.12,.0)
    person_at(u,h,v,a-pi/2,.79,[1,9,3,7,5,0,4,8][j%8])
    if j%3:
        u,v=xy(x,z,a,L*.285,.04)
        person_at(u,h,v,a+pi/2,.75,3)
def towpath():
    # Three trackers on a narrow timber ledge. Connect one continuous rope
    # through their actual hand positions to a dedicated, stationary towboat.
    for i in range(24):
        x=-1426+i*.51
        y=1.067+.017*i
        box(x,y-.143,-363.88,.507,.143,1.64,tint(0x947657,un(.89,1.06)))
        if i%3==0:
            beam((x,y-.22,-364.7),(x,y-.22,-362.94),.107,wood)
            beam((x,y-.21,-363.23),(x,-.05,-364.87),.095,wood)
            beam((x,-.18,-363.35),(x,y-.21,-363.35),.098,wood)
        stops.append((x,-363.88,1.1))
    knots=[]
    # Heading upstream is -X. A figure is kept rigid to retain the contact points.
    for j,i in enumerate([6,11,16]):
        x=-1426+i*.51;z=-363.43;y=1.067+.017*i
        space(x,z,pi)
        start=len(allFaces)
        t=haulers.puller(j)
        for k in range(start,len(allFaces)):
            f=allFaces[k]
            allFaces[k]=tuple((u,h+y,v) for u,h,v in f[:3])+f[3:]
        knots.append(w((t[0],y+t[1],t[2])))
    space()
    knots.insert(0,(knots[0][0]-.34,knots[0][1],knots[0][2]))
    place('boat2',-1407,0,-358.4,pi,.9,'set')
    for u,v in zip(knots,knots[1:]):beam(u,v,.028,0x563a28,n=5)
    x,y,z=knots[-1]
    last=knots[-1]
    for t in np.linspace(0,1,24)[1:]:
        v=(x+(-1409.29-x)*t,y+(.62-y)*t-.85*t*(1-t),z+(-358.4-z)*t)
        beam(last,v,.027,0x593721,n=4);last=v
    beam((-1409.29,.093,-358.4),last,.049,0x38271f,n=5)
    stops.append((-1407,-358.4,3.82))
def inns():
    for x,z,a in [(1067,184,.08),(1085,181,-.22),(1040,191,-.37),(372,-141,2.1),(2343,-895,3.12)]:
        y=height(x,z)
        if y<.08 or not clear(x,z,.6,foot+stops):continue
        space(x,z,a)
        beam((0,y-.2,0),(0,y+3.6,0),.056,wood,n=5)
        beam((-.42,y+3.33,0),(1.34,y+3.33,0),.046,wood)
        # Forked silk banner, with a brush-stroked 酒.
        q((.19,y+3.3,0),(1.16,y+3.3,0),(1.25,y+1.71,0),(.27,y+1.71,0),0x9c3827)
        q((.263,y+3.2,.012),(1.1,y+3.2,.012),(1.16,y+1.83,.012),(.33,y+1.83,.012),0xe3c893)
        for i,b in enumerate([2.87,2.57,2.12]):beam((.415,y+b,.04),(.489,y+b-.078,.04),.032,0x352b27)
        for b in [2.06,2.31,2.77,2.97]:beam((.6,y+b,.04),(1.008,y+b,.04),.026,0x352b27)
        for u in [.609,1.0]:beam((u,y+2.06,.04),(u,y+2.77,.04),.026,0x352b27)
        for u in [.75,.89]:beam((u,y+2.97,.04),(u-.026,y+2.453,.04),.023,0x352b27)
        space();stops.append((x,z,.7))
def village():
    for args in [(4,-2593,292,-2.5,.67),(0,-1464,-388,.19,.65),(3,-1327,-399,.03,.65),
                 (3,-790,-229,1,.69),(2,-92,364,1.33,.81),(0,-86,373,1.22,.68),
                 (1,379,-154,2.06,.88),(4,385,-137,2.15,.76),(3,391,-153,2.35,.7),
                 (0,1031,220,-2.92,.81),(3,1041,216,2.89,.65),(4,1087,176,.01,.6),
                 (4,1440,-121,2.28,.69),(0,1924,-528,-.74,.81),(4,2093,-837,2.37,.77),
                 (0,2351,-889,3.06,.81),(3,2339,-888,3.07,.69),(0,2682,-794,.29,.72)]:
        monument(*args)
    inns()
    hamlets=[
    (-3351,646,2.88,'hHc'),(-2610,279,-1.27,'hHcH'),(-2589,261,1.4,'Hch'),
    (-1466,-385,.02,'hc'),(-1414,-371,0,'c'),(-1314,-399,-.35,'hH'),(-1234,-360,3.1,'h'),
    (-972,-333,.14,'hc'),(-800,-254,-1.28,'cH'),(-783,-212,2.35,'hHh'),(-418,-61,.12,'hhc'),
    (-93,370,1.27,'hc'),(-81,366,1.28,'HhcH'),(-73,343,2.41,'ch'),
    (373,-138,2.17,'HHcHhH'),(381,-165,2.29,'HhcH'),(354,-162,-.85,'hHHc'),(364,-183,-.94,'hh'),
    (667,-29,-.18,'Hhc'),(1025,192,-.31,'hHcHH'),(1037,185,-.32,'HhHhc'),
    (1064,185,.11,'chHh'),(1072,182,0,'HHh'),(1082,182,-.1,'HhHcH'),(1098,175,.1,'cHhh'),(1112,181,-.09,'hhc'),
    (1041,222,2.8,'HhHc'),(1064,207,3.24,'hhc'),(1431,-117,2.62,'Hhch'),
    (1916,-519,-1.13,'hchh'),(2097,-847,2.27,'HhcH'),(2075,-856,-.51,'cHhh'),
    (2350,-889,2.71,'HHc'),(2335,-888,3.13,'Hhhc'),(2370,-934,.15,'hH'),
    (2672,-769,2.98,'hHh'),(2884,-792,.36,'cHh'),(3146,-651,-.22,'hc')]
    for x,z,a,names in hamlets:
        rooms=[]
        for j,ch in enumerate(names):
            u,v=xy(x,z,a,[0,-3.95,3.97,-.4,4.14,-4.16][j],[0,-.49,-.77,-4.07,-4.47,-4.28][j])
            kind={'c':'pavilion','H':'house','h':'hut'}[ch]
            try:rooms.append(lodge(len(rooms)+len(foot),u,v,un(.71,.9),a+un(-.138,.138),kind))
            except ValueError:continue
        for u,v in rooms[1:]:trail([rooms[0],(u,v)],.62)
        for j in range(len(rooms)):
            for _ in range(28):
                p,q=xy(*rooms[j],a+un(-1,1),0,un(1.9,3.61))
                if height(p,q)>.091 and clear(p,q,.49,foot+stops) and detail(p,q):
                    person_at(p,height(p,q),q,a+un(-1,1),un(.66,.85),pick([7,8,9,5,4,1,3]))
                    stops.append((p,q,.52));break
    return hamlets
def launch():
    spots=[]
    # Shallow sampans, trackers, oared passenger boats, high-sided merchantmen.
    def sail(i,x,z,a,m,s,range2=14):
        big=m>=8
        name=('ship'+str(m-8)) if big else ('boat'+str(m))
        half=(4.64 if big else 3.46)*s+.6
        width=(2.65 if m>=15 else 1.34)*s+.38
        for k in range(223):
            u,v=xy(x,z,k*2.4,sqrt(k/222)*range2,0)
            if height(u,v)>0 or not clear(u,v,half*.79,stops+spots):continue
            if not detail(u,v):continue
            if all(height(*xy(u,v,a,p,q))==0 for p in np.linspace(-half,half,27) for q in [-width,0,width]):break
        else:return
        place(name,u,0,v,a,s,'boat')
        spots.append((u,v,half*.88))
    preferred=[
       (-1464,-373,-.09,16,.64),(-1443,-374,.06,9,.72),(-1423,-359,.02,15,.67),
       (-1388,-363,-.58,3,.72),(-1357,-376,-.07,1,.65),(-1326,-386,-.08,10,.81),
       (-1281,-366,0,17,.72),(-1261,-367,3.04,9,.79),(-1242,-375,-.26,8,.7),
       (-907,-298,.44,10,.77),(-855,-287,.07,9,.75),(-840,-268,1.54,13,.73),
       (-105,372,-.77,10,.76),(-111,387,1.75,9,.83),(-102,363,-.63,3,.65),(-75,328,-.37,13,.65),
       (366,-157,-1.093,9,.89),(380,-183,-.91,8,.73),(360,-146,1.98,11,.76),
       (373,-163,-1,5,.64),(356,-137,-.9,14,.67),(367,-169,-.99,1,.62),
       (1031,203,-.37,9,.87),(1042,196,-.39,8,.73),(1049,200,-.21,14,.78),
       (1017,211,-.11,17,.84),(1059,195,-.11,13,.73),(1068,196,.07,11,.77),
       (1084,192,.01,8,.78),(1099,192,-.14,10,.66),(1094,198,.13,3,.72),
       (1115,195,.16,1,.71),(1101,163,.04,3,.65),(1038,206,-.27,0,.74),
       (2079,-851,-.76,13,.83),(2088,-860,-.63,9,.91),(2348,-909,-.26,11,.87),
       (2357,-903,.17,8,.72),(2337,-906,-.27,6,.76),(2362,-921,.12,10,.61),
       (2679,-779,0,9,.78),(2883,-779,-.28,11,.87),(3138,-604,.49,8,.89),
       (3177,-540,.48,9,.81),(3225,-538,.48,11,.77),(3239,-512,.58,9,.89),
       (3263,-503,.41,8,.79),(3292,-467,.21,9,.87),(3340,-425,.1,10,.65)]
    for j,args in enumerate(preferred):sail(j,*args)
    for j in range(84,len(route)-40,209):
        x,z=route[j];u,v=route[j+4]-route[j-4]
        if clear(x,z,15,spots):sail(j,x,z,atan2(v,u),pick([0,1,2,3,4,5,8,10,15]),un(.57,.75),8)
    print('afloat',len(spots));stops.extend(spots)

def trees(villas):
    from collections import defaultdict
    cells=defaultdict(list)
    def add(x,z,r):
        cells[(int(x//7),int(z//7))].append((x,z,r))
    for p in stops+foot:add(*p)
    def free(x,z,r):
        i,j=int(x//7),int(z//7)
        return all(clear(x,z,r,cells.get((k,l),())) for k in range(i-2,i+3) for l in range(j-2,j+3))
    def plant(x,z,k,s):
        if not free(x,z,s*.74) or not detail(x,z):return
        y=height(x,z)
        if y<.093:return
        if 1050<x<1102 and z>181 and z<206:return
        if 1095<x<1116 and 162<z<175:return
        if 371<x<382 and -163<z<-149:return
        if 2330<x<2370 and -906<z<-891:return
        if -1427<x<-1401 and -368<z<-350:return
        place(k+str(R.randrange(10)),x,y,z,un(-3.14,3.14),s,'tree')
        add(x,z,s*.75)
    for x,z,a,c in villas:
        for i in range(49):
            u,v=xy(x,z,a,un(-13.8,13.8),un(-13,5))
            k=pick(['pine','pine','round','bamboo','bare','willow' if i%2 else 'round'])
            if abs(v-z)<2 and i%4:continue
            plant(u,v,k,un(.55,1.01))
    for x,z in [(-1412,-365),(-1464,-378),(-1271,-373),(-1279,-360),(-1324,-393),
                (-857,-296),(-841,-281),(1076,185),(1056,181),(1091,185),(1031,214),
                (2347,-896),(-95,373),(1105,165),(1029,193)]:
        for k in range(18):
            plant(x+un(-4,4),z+un(-3,3),'pine' if x<0 else pick(['willow','round','bare']),un(.79,1.09))
    for j in range(0,len(route),22):
        x,z=route[j]
        a=un(-3.14,3.14);r=un(6.8,12)
        k=pick(['pine','pine','round','bare','willow'])
        for _ in range(R.randint(2,6)):
            u,v=xy(x,z,a,r+un(-3,3),un(-4,4))
            plant(u,v,k,un(.47,.91))
    # Actual shoreline cells, with larger angular rocks in the gorge.
    edge=np.argwhere(wet[1:-1,1:-1]&~(wet[1:-1,:-2]&wet[1:-1,2:]&wet[2:,1:-1]&wet[:-2,1:-1]))[:,::-1]-[3903,1279]
    from ground import tree
    edge=edge[tree.query(edge,distance_upper_bound=14)[0]<14]
    for i in rng.permutation(len(edge))[:3640]:
        x,z=map(float,edge[i])
        if not free(x,z,.37):continue
        if -1470<x<-820 and z<-230:k='stone';s=un(.63,1.44)
        else:k=pick(['stone','reed']);s=un(.47,1.01)
        place(k+str(R.randrange(6)),x,-.019,z,un(-3,3),s,'bank')
        add(x,z,.38)
    for x,z in [(1079,190),(-97,357),(2350,-905),(1112,166)]:
        for j in range(12):
            u,v=x+un(-5,5),z+un(-3,3)
            if free(u,v,.45) and all(height(u+k,v+t)==0 for k in (-.5,.5) for t in (-.5,.5)):
                place('duck'+str(j%3),u,0,v,-.77+un(-.41,.43),un(.6,.87),'bank')
                add(u,v,.53)

def mount():
    for i,(x,z,k,a) in enumerate([(1076,184,'mule2',.17),(1078,184,'mule3',.09),(1067,183,'mule0',.09),
              (1098,173,'calf0',.13),(1101,172,'calf2',3.1),(1110,171,'calf1',-.2),
              (1047,188,'mule1',.39),(-83,367,'calf2',1.59),(377,-143,'mule0',1.1),(-1260,-360,'mule2',-.25),(-1263,-360,'mule3',.01)]):
        for n in range(206):
            p,q=xy(x,z,n*2.39996,.51*sqrt(n),0)
            if not clear(p,q,.99,foot+stops) or not detail(p,q):continue
            H=[height(*xy(p,q,a,i,j)) for i in (-.74,0,.74) for j in (-.19,.19)]
            if min(H)<.083 or max(H)-min(H)>.113:continue
            place(k,p,height(p,q),q,a,.78,'set');stops.append((p,q,.99));break

def main():
    prepare()
    for j in range(5):define('landmark'+str(j),towers.landmark,j)
    for j in range(10):define('ship'+str(j),fleet.ship,j)
    for j in range(4):define('mule'+str(j),haulers.mule,j)
    for j in range(3):define('calf'+str(j),haulers.calf,j)
    # Short projecting timber jetties. No bridge spans the main stream.
    for j,args in enumerate([(1030,197,1.24,6.4),(1040,193,1.21,6.1),(1061,202,-1.6,5.9),(1073,188,1.46,5.6),(1091,186,1.47,6.3),(1105,187,1.72,5.4),(2350,-898,-1.58,6.5),(367,-146,-2.64,5.6),(-98,370,3.1,6.1),(2092,-850,-2.62,5.9),(1037,208,-1.87,6.3),(2367,-895,-1.38,6.9)]):
        pier(j,*args)
    towpath();villas=village();mount()
    library['shore']=consume();place('shore',0,0,0)
    launch();trees(villas);save()
if __name__=='__main__':main()

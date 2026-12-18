"""《江行万里》 · 36-second instrumental for the Yangtze handscroll.

Eighteen bars in G gong, 120 bpm. Plucked silk, pipa, xiao, bowed
strings, a hide drum, bronze and the river are synthesized at 48 kHz.
Every event is generated here. No loops or recorded samples are used.
"""
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
N = SR * 36
TAU = 2 * np.pi
rng = np.random.default_rng(1189)
clock = np.arange(N) / SR
score = np.zeros((N, 2))


def axis(sec):
    return np.arange(round(sec * SR)) / SR


def rise(x):
    a = np.clip(x, 0., 1.)
    return a * a * (3 - 2*a)


def gate(t, attack, release):
    return rise(t/attack) * rise((t[-1]-t)/release)


def tone(n):
    """0 = G3. The lower fourth supplies the suspended fifth at the cadence."""
    octave, i = divmod(n, 5)
    return 196 * 2.**octave * (1., 9/8, 5/4, 3/2, 5/3)[i]


def wind(t, lo, hi):
    filt = butter(2, [lo, hi], btype='bandpass', fs=SR, output='sos')
    data = sosfilt(filt, rng.normal(size=t.size))
    return data / max(1e-8, np.std(data))


def place(start, audio, pan):
    i = round(start*SR)
    n = min(len(audio), N-i)
    a = (pan+1.) * np.pi / 4
    score[i:i+n, 0] += audio[:n] * np.cos(a)
    score[i:i+n, 1] += audio[:n] * np.sin(a)


def pluck(start, key, gain, bend=0., fan=False):
    """Low silk strings, including a light finger stop or a natural harmonic."""
    freq = tone(key)
    t = axis(4.25 if freq < 200 else 3.3)
    motion = rise((t-.196)/.342)
    yin = np.sin(TAU*(3.4*t+.23*t*t)) * rise((t-.49)/.52)
    cents = 6.7*np.exp(-32*t) + 100*bend*motion + bool(bend)*11.4*yin
    phi = TAU * freq * np.cumsum(2**(cents/1200)) / SR
    y = np.zeros_like(t)
    touch = rng.uniform(.126, .189)
    for h in range(1, 6 if fan else 15):
        ratio = h*np.sqrt(1+.000121*(h*h-1))
        a = np.sin(h*np.pi*touch)/(np.sin(np.pi*touch)*h**1.54)
        a *= 1+.31*np.exp(-((freq*h-403)/124)**2)
        decay = .61+.00184*freq+.133*h+.011*h*h
        if fan:
            decay *= .57
            if h > 1:
                a *= .14
        y += a * np.sin(ratio*phi + h*.18) * np.exp(-t*decay)
    y += .052*wind(t,1207,5020)*np.exp(-t*117)
    if bend:
        y += .009*wind(t,419,1881)*np.sin(motion*np.pi)
    place(start, gain*y*gate(t,.0031,.31), .187 if fan else -.287)


def pipa(start, key, gain, reverse=False):
    """Short fretted notes. Consecutive fingers strike at different points."""
    freq = tone(key)*2**rng.uniform(-.0019,.0019)
    t = axis(.94)
    ph = TAU*freq*(t+.000224*(1-np.exp(-48*t)))
    point = (.119 if reverse else .082) + rng.uniform(-.017,.014)
    y = np.zeros_like(ph)
    for h in range(1,13):
        partial = h*(1+.000093*(h*h-1))
        body = .81 + .62*np.exp(-((freq*h-1185)/569)**2)
        a = body*np.sin(h*np.pi*point)/(np.sin(np.pi*point)*h**1.37)
        y += a*np.sin(ph*partial+.094*h) * np.exp(-t*(4.8+.41*h+.068*h*h))
    y += .089*wind(t,1850,6890)*np.exp(-t*144)
    y += .163*np.cos(TAU*460*t)*np.exp(-t*49)
    place(start, gain*y*gate(t,.0017,.115), .318 if reverse else .232)


def roll(start, key, count, gain):
    for i in range(count):
        a = (.97,.74,.85,.63,1.03)[i%5]
        pipa(start+i*.056+rng.uniform(-.004,.004), key, a*gain, i%2)


def pipe(start, line, gain):
    """One continuous breath. The durations include the slides between notes."""
    t = axis(sum(d for _,d in line))
    expr = gate(t,.159,.263)
    freq = np.full_like(t, tone(line[0][0]))
    begin = 0
    for i, (key, span) in enumerate(line):
        if i:
            lag = min(.082, span*.25)
            freq += (tone(key)-tone(line[i-1][0]))*rise((t-begin+.014)/lag)
            expr *= 1-.195*np.exp(-((t-begin)/.024)**2)
        begin += span
    pressure = wind(t,1.44,7.69)
    trill = np.sin(TAU*(4.44*t-.041*t*t) + .113*pressure)
    mod = 10.5*trill*rise((t-.27)/.41)+1.73*pressure-23*np.exp(-t*22)
    mod -= 21*rise((t-t[-1]+.163)/.163)
    ph = TAU*np.cumsum(freq*2**(mod/1200.))/SR
    pure = np.sin(ph)+.173*np.sin(2*ph+.37)+.102*np.sin(3*ph+.18)
    pure += .036*np.sin(4*ph+.72)+.013*np.sin(5*ph)
    air = wind(t,791,2802) * (.052+.044*(1-expr)+.013*np.sin(ph))
    y = (.88+.12*np.sin(np.pi*t/t[-1])+.031*pressure)*pure*expr
    place(start, gain*(y+air*gate(t,.067,.136)), -.059)


def riverbed(start, key, dur, gain):
    t = axis(dur)
    envelope = gate(t,.52,min(1.,dur*.5))
    for ch, detune in [(-.6,-.0024),(.61,.0021)]:
        a = TAU*tone(key)*t*(1+detune) + .021*np.sin(t*25+ch)
        y = np.sin(a)+.36*np.sin(2*a+.3)+.194*np.sin(3*a)+.085*np.sin(4*a+.19)
        place(start, gain*envelope*y*(.88+.12*np.sin(np.pi*t/dur)),ch)


def drum(start, gain, side=0.):
    t = axis(1.5)
    phase = TAU*((67.7+6*side)*t + 1.42*(1-np.exp(-24*t)))
    y = np.sin(phase)*np.exp(-t*5.9)
    for ratio, decay, amp in [(1.582,8.,.52),(2.19,11.,.32),(2.69,13.,.27),(3.35,16.,.13)]:
        y += amp*np.sin(ratio*phase)*np.exp(-t*decay)
    y += (.16*wind(t,143,510)+.064*wind(t,1150,4913))*np.exp(-t*82)
    place(start,gain*y*gate(t,.0019,.214),side*.23)


def bronze(start, key, gain):
    t = axis(6.)
    y = np.zeros_like(t)
    for ratio,amp in [(1.,1.),(1.505,.28),(2.008,.55),(2.85,.23),(4.17,.134),(5.11,.071)]:
        ph = TAU*tone(key)*ratio*t
        y += amp*np.sin(ph)*np.exp(-t*(.349+.154*ratio))
    place(start,gain*y*gate(t,.009,.78),.36)


def landscape():
    # Water and high wind in the narrows. Let them sound through the final rest.
    for ch in (0, 1):
        wave = 1 + .181*wind(clock,.33,1.93)
        current = .00159*wind(clock,125,517)+.00091*wind(clock,742,2590)
        wash = (.44+.38*rise((clock-6)/2)+.45*rise((clock-29)/4))
        score[:,ch] += wave*current*wash
    for start, strength in [(3.83,.0058), (7.35,.009), (12.92,.0078), (17.49,.012),
                            (23.37,.009), (27.29,.015), (31.52,.008)]:
        t = axis(1.43)
        env = gate(t,.57,.83)
        foam = .5*wind(t,96,351)+.16*wind(t,826,3678)
        for ch in [-1,1]:
            place(start, strength*env*foam*rise(.75+ch*(t-.58)), ch*.72)
    # Far bird answered by a second, lower voice.
    for s, k, pan in [(.29,1.,.68),(1.13,.81,-.54),(29.73,.76,.56)]:
        for delay, duration, turn in [(0,.29,1.),(.39,.2,.91)]:
            t = axis(duration)
            f = k*turn*np.interp(t/duration,[0,.26,.51,.83,1],[1810,2130,2460,2120,1720])
            ph = TAU/SR*np.cumsum(f+27*np.sin(t*176))
            place(s+delay,.0075*gate(t,.06,.09)*np.sin(ph),pan)


def compose():
    # Bars 1–4. A question on the low strings; a fourth answered from the bank.
    bronze(.037,-2,.022)
    for e in [(.23,-5,.131),(.61,-2,.063), (1.39,0,.079,2), (2.85,3,.046),
              (3.42,2,.073), (4.09,-1,.108), (4.41,1,.052), (5.59,4,.061,-2),
              (6.54,-2,.095), (7.17,1,.058), (7.51,2,.069), (7.76,3,.064)]:
        pluck(*e)
    pipe(1.62,[(3,.52),(5,1.19),(6,.38),(5,.52),(3,1.18)],.057)
    pipe(5.76,[(4,.46),(5,.62),(6,.18),(5,.62)],.045)
    # Bars 5–9. A measured pattern of three, three, two under the pipa.
    for i, (bass, high) in enumerate([(-5,2),(-1,4),(-4,3),(-2,6),(-5,3)]):
        s = 8 + 2*i
        pluck(s,bass,.112)
        pluck(s+.72,high-5,.065)
        pluck(s+1.48,high,.069)
        drum(s,.051+.009*i,-.31)
        if i > 1:
            drum(s+1.51,.039+.005*i,.56)
        keys = [[3,5,6,5],[4,5,7,6],[6,5,4,3],[3,6,8,7],[5,6,7,8]][i]
        for j, offset in enumerate([.255,.506,1.012,1.249]):
            pipa(s+offset,keys[j],[.033,.024,.043,.028][j],j%2)
    pipe(8.46,[(5,.51),(6,.48),(8,1.03),(7,.22),(6,.27),(5,.71)],.063)
    pipe(12.37,[(4,.28),(5,.43),(6,.59),(8,.24),(9,.94),(8,1.28)],.066)
    roll(16.61,8,8,.022)
    for j, key in enumerate([3,5,6,8]):
        pipa(17.48+.126*j,key,.048,j%2)
    # Bars 10–14. The first five-note arc returns in augmentation above sails.
    bronze(18,-2,.022)
    for i, (bass, notes) in enumerate([
            (-5,[0,3,5,7,8,7]), (-1,[4,5,6,8,9,8]), (-4,[1,4,6,8,9,6]),
            (-2,[3,6,8,9,8,6]), (-5,[0,3,5,7,8,10])]):
        s = 18+2*i
        pluck(s,bass,.114)
        pluck(s+.971,bass+5,.081)
        for j, beat in enumerate([.019,.238,.486,.754,1.25,1.53]):
            pipa(s+beat,notes[j],[.044,.03,.048,.038,.036,.043][j],j%2)
        for j,(delay,amp) in enumerate([(0,.127),(.744,.069),(1.,.098),(1.478,.079)]):
            drum(s+delay,amp*(-.058*i+1.11),(-1)**j*.75)
        if i in [0,2,3]:
            roll(s+1.61,notes[-1],6,.021)
        if i==4:
            drum(s+1.74,.067,.7)
    pipe(17.95,[(5,.50),(7,.49),(8,.76),(9,.24),(10,1.09),(9,.22),(8,.62)],.081)
    pipe(22.29,[(6,.47),(8,.51),(9,.69),(8,.26),(6,.25),(8,.43),
                (10,.27),(11,.25),(10,1.29)],.084)
    # Bars 15–18. Slow down off the grid. Let the last fifth decay on water.
    drum(28,.096,-.1)
    bronze(28.035,0,.018)
    for e in [(28.072,-5,.106),(28.24,-2,.062),(28.54,2,.07),(29.36,4,.064,-2),
              (30.75,1,.061),(31.37,-2,.086),(32.18,0,.071,2),(33.23,-5,.112),
              (33.52,-2,.059),(33.94,0,.063)]:
        pluck(*e)
    pipe(29.17,[(8,.93),(7,.47),(6,.86),(5,2.31)],.054)
    for start, note in [(2.18,8),(5.07,7),(7.96,10),(12.17,9),(16.38,10),
                        (23.08,11),(28.47,10),(31.98,8),(34.37,5)]:
        pluck(start,note,.031,fan=True)
    for s,key,d,g in [
            (.06,-5,4.45,.019),(3.78,-1,2.98,.018),(6.24,-2,2.35,.018),
            (7.61,-5,2.98,.022),(9.62,-1,2.9,.019),(11.73,-4,2.94,.02),
            (13.73,-2,2.7,.019),(15.73,-5,2.64,.019),(17.67,-5,3.04,.028),
            (19.7,-1,2.87,.022),(21.67,-4,2.96,.025),(23.67,-2,2.82,.026),
            (25.58,-5,4.97,.029),(27.51,0,2.77,.014),(30.34,-2,3.01,.016),
            (32.81,-5,3.19,.016)]:
        riverbed(s,key,d,g)


def render():
    compose()
    dry = score.copy()
    for c in [0,1]:
        for dt,g in [(.041,.106),(.098,.081),(.205,.062),(.337,.041)]:
            delay = round(SR*(dt+c*.008))
            score[delay:,c] += dry[:-delay,1-c]*g
        t = axis(3.43)
        tail = (.74*wind(t,138,1960)*np.exp(-2.34*t)+wind(t,630,4600)*np.exp(-3.88*t))
        tail *= rise((t-.043)/.076)
        tail *= .136 / np.linalg.norm(tail)
        score[:,c] += fftconvolve(dry.mean(axis=1),tail)[:N]
    landscape()
    out = np.tanh(3.3 * score * gate(clock,.31,1.31)[:,None])
    # Balance the different modal responses of the two riverbanks.
    out /= out.std(axis=0)
    out *= .76 / np.max(np.abs(out))
    Path('demo').mkdir(exist_ok=True)
    write('demo/river.wav',SR,np.rint(out*32767).astype('<i2'))


if __name__ == '__main__':
    render()

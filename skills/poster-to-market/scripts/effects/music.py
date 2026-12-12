"""Two short scores • Python 3, NumPy, SciPy. No sample banks or downloads.
Run python music.py [dusk | flow] in a fresh work directory. A deterministic render.
"""
from pathlib import Path
import sys
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 48000
N = SR * 10
P = np.pi * 2
BASE = Path.cwd()

def time(s):
    return np.arange(round(SR*s)) / SR

def osc(f, t, offset=0):
    return np.sin(P*f*t+offset)

def pitch(n):
    return 440 * 2 ** ((n-69)/12)

def low(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, fs=SR, btype='low', output='sos'), x, axis=0)

def high(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, fs=SR, btype='high', output='sos'), x, axis=0)

def bp(x, a, b):
    return high(low(x,b),a)

def norm(x):
    return x / (1e-9 + np.mean(x*x)**.5)

def decay(t, tau):
    return np.exp(-t/tau)

def onset(t, a):
    return -np.expm1(-t/a)

def smooth(t):
    return 0.5 - 0.5*np.cos(np.pi*np.clip(t, 0, 1))

def release(t, d, tail):
    return decay(np.maximum(0,t-d),tail)**1.3

def noise(t, a, b):
    return norm(bp(rng.standard_normal(t.shape),a,b))

def init(seed):
    global rng, dry, send, echo, keys, bed, beats
    rng = np.random.default_rng(seed)
    dry,send,echo,keys,bed = [np.zeros((N,2)) for i in range(5)]
    beats = []

def place(dest, at, x):
    idx = round(SR*at)
    n = min(len(x), N-idx)
    start = max(0,-idx)
    if n>start:
        dest[idx+start:idx+n] += x[start:n]

def note(at, sig, gain=1, pan=0, wet=.15, delays=0, out=None):
    f = min(480, len(sig)//5)
    sig = sig.copy()
    sig[-f:] *= smooth(np.arange(f)[::-1]/f)
    sig[:9] *= smooth(np.arange(9)/9)
    y = gain*sig[:,None]*np.sqrt(np.array([1-pan,1+pan])[None,:])
    place(dry if out is None else out,at,y)
    if wet: place(send,at,y*wet)
    if delays: place(echo,at,y*delays)

def room(length,pre,warm):
    # Independent diffuse tails and a few early wall reflections.
    global dry
    t = time(length*1.25+pre)
    tail_t = np.maximum(0,t-pre)
    for side in (0,1):
        diffuse = rng.standard_normal(len(t))
        diffuse = (.74*norm(bp(diffuse,220,3300))*decay(tail_t,length/6.3)
                   + .23*norm(bp(diffuse,1500,7300))*decay(tail_t,length/10))
        diffuse *= onset(tail_t,.012)
        diffuse *= .81/np.linalg.norm(diffuse)
        for k,a in enumerate([.26,-.17,.22,.16,-.14,.18,-.11,.09,-.06]):
            diffuse[int(SR*(pre + (k + rng.random())*.006))] += a
        feed = .7*send[:,side]+.3*send[:,1-side]
        dry[:,side] += bp(signal.oaconvolve(feed,diffuse)[:N],170,5100 if warm else 6700)

def returns(eighth,ratio):
    global dry, send
    for i in range(1,4):
        aux = bp(echo[:,::-1] if i%2 else echo,360,4500-350*i)*ratio**(i-1)
        place(dry,eighth*i,aux)
        place(send,eighth*i,aux*.45)

def finish(song, tail):
    # Slow program compression, saturation and five millisecond lookahead.
    x = low(high(dry,29,3),16100,3)
    x = x / np.sqrt(np.mean(x**2))
    env = np.sqrt(np.maximum(0,uniform_filter1d(np.mean(x*x,axis=1),3100)))
    x *= (1+(env/.90)**3)[:,None]**(-.145)
    x = 2.9*np.tanh(x/2.9)
    x *= (.145 if song=='dusk' else .153)/np.sqrt(np.mean(x*x))
    peak = maximum_filter1d(abs(x).max(axis=1),size=2420)
    x *= uniform_filter1d(np.minimum(1,.776/(peak+1e-7)),size=520)[:,None]
    x *= smooth((10-time(10))/tail)[:,None]
    # 16-bit stereo, triangular dither, no offset at the edit points.
    z = np.rint(x*32767 + rng.random(x.shape) - rng.random(x.shape)).astype(np.int16)
    z[0] = z[-1] = 0
    write(str(BASE / (song+'.wav')),SR,z)
    print(song, 'peak / RMS', np.round(20*np.log10([np.max(abs(x)), np.sqrt(np.mean(x*x))]),2),
          'L/R corr',np.round(np.corrcoef(x.T)[0,1],3),flush=True)

# Dusklet • 90 BPM. Soft mallet, tuned tine, resonator bar, magnetic pickup.
def tine(at, n, d, vel, pan, lead=False, bend=0):
    t = time(d+.65)
    f = pitch(n+rng.normal(0,.014))
    tau = 1.68*(300/f)**.38
    phi = P*f*(t+.000046*onset(t,.009) + bend*.0023*onset(t,.04) +
               .000021*osc(5.15,t)*onset(t,.34))
    amp = (.68*decay(t,tau)+.32*decay(t,tau*.19))*onset(t,.0016)*release(t,d,.114)
    strength= .6+vel
    bar= np.sin(phi*(1+rng.uniform(.0006,.0019))-.8)*decay(t,1.4)
    strike= np.sin(phi*(5.2+.6*min(f/700,1))+.1)*decay(t,.092+.09*vel)
    tine = .86*np.sin(phi+.24*vel*strike) + .21*bar
    tone= (tine + (.14+.18*vel)*np.sin(phi*2-.75)*decay(t,.44)
          +.04*np.sin(phi*3-.25)*decay(t,.28)
          +.165*vel*strike + .05*vel*np.sin(phi*2.018+.1)*decay(t,.19))
    x = np.tanh(.96*strength*tone*amp+.1)-np.tanh(.1)
    x += .035*noise(t,520,4200)*decay(t,.008)*onset(t,.0006)
    x += .08*osc(175,t)*decay(t,.015)
    x += .014*noise(t,180,1200)*decay(np.maximum(0,t-d),.025)*onset(np.maximum(0,t-d),.004)
    x = high(low(x,4600),75)
    note(at, x, (.168 if lead else .114)*vel, pan,.275, .075 if lead else 0, out=keys)

def upright(at, n, d, v=1):
    # Sum inharmonic string modes with a finger-position notch, then couple
    # the bridge to air and wood resonances. Each pluck settles in pitch.
    t=time(d+.34)
    f=pitch(n+rng.normal(0,.026))
    q=P*f*(t+.00055*onset(t,.028)+.000067*osc(4.72,t)*onset(t,.30))
    x=np.zeros_like(t)
    point=rng.uniform(.166,.244)
    for h in range(1, min(45,int(4400/f))):
        body = .74+ .50*np.exp(-((h*f-104)/28)**2)+.35*np.exp(-((h*f-182)/40)**2)
        strength=np.sin(h*np.pi*point)*np.cos(h*.094)*body/(h**1.32)
        x += strength*np.sin(q*h*(1+.000015*h*h)+rng.uniform(-.22,.22))*decay(t,.93/(1+.145*h**1.25))
    x = np.tanh(1.35*x)*onset(t,.0033)*release(t,d,.060)
    x += .11*noise(t,72,230)*decay(t,.025)*onset(t,.001)
    x += .033*noise(t,410,2650)*decay(t,.042)*onset(t,.001)
    if d<.48:
        z = np.maximum(t-d+.023,0)
        x += .018*noise(t,660,1740)*decay(z,.027)*onset(z,.009)
    note(at,x,.335*v,-.036,.087)

def kick(at,v,modern=False):
    t=time(.52)
    root=50 if modern else 57
    ph=P*(root*t+1.46*onset(t,.023)+.16*onset(t,.0027))
    body=np.sin(ph)*decay(t,.107 if modern else .084)*onset(t,.0016)
    skin=.18*osc(155,t)*decay(t,.022)+(.12 if modern else .05)*noise(t,470,3220)*decay(t,.008)
    y=np.tanh(1.36*(body+skin))
    note(at,y,v*(.312 if modern else .204),0,.038)
    if modern: beats.append((at,v))

def brush(at,v,pan,wide=False):
    t=time(.52 if wide else .26)
    duration=.128 if wide else .054
    m=noise(t,1750,7600)*.49+noise(t,460,3150)*.54
    m*=np.clip(1+.19*noise(t,18,78),0,2)
    hit = (.45*osc(188,t)+.21*osc(353,t))*decay(t,.036)
    y= m*decay(t,duration)*onset(t,.021 if wide else .0017)+hit*(.1 if wide else 1.3)
    note(at,y,.051*v,pan,.17)

def hat(at,v,pan,openhat=False):
    t=time(.60 if openhat else .20)
    metallic = sum(osc(f,t,rng.random()*P) for f in (4158,5630,6943,7737,8498,9132))*.49
    x = (.82*noise(t,5920,12100)+.18*metallic+.15*noise(t,2740,6100))
    y = x*onset(t,.0007)*(.36*decay(t,.008)+.64*decay(t,.115 if openhat else .030))
    note(at,y,.039*v,pan,.126)

def china(at,f,v,pan):
    t=time(.62)
    z=np.zeros_like(t)
    for ratio,a,d in ((1,.77,.101),(1.009,.31,.116),(1.78,.32,.065),(2.58,.135,.035),(3.82,.14,.027),(4.24,.074,.022)):
        z+=a*osc(f*ratio,t)*decay(t,d)
    z+=noise(t,1920,8200)*decay(t,.006)*.54
    z+=noise(t,440,2700)*decay(t,.015)*.33
    note(at,z*onset(t,.00066),.067*v,pan,.42)

def dusk():
    global dry
    init(830141)
    b=2/3
    # Fmaj9 | D7b9 | Gm9 | C13 | Am9 D9 | Gm9 C13 | F6/9
    for beat,notes,d,v in [
        (.011,[57,64,67,72],1.68,.85),
        (1.636,[57,64,67],.24,.40),
        (2.021,[54,60,63,69],1.32,.82),
        (3.62,[55,62,65],.27,.41),
        (4.026,[58,62,65,69],1.42,.86),
        (5.60,[58,64,69],.32,.54),
        (6.04,[52,58,62,69],1.38,.80),
        (7.62,[55,60,64],.24,.42),
        (8.01,[55,60,64,71],.74,.72),
        (9.024,[54,60,64,69],.76,.78),
        (10.025,[53,58,62,69],.78,.82),
        (11.01,[52,58,62,69],.70,.72),
        (12.015,[53,57,62,67,72],2.26,.81)
    ]:
        for j,n in enumerate(notes):
            tine(beat*b+.011*j+rng.uniform(0,.006),n,d*b,v*rng.uniform(.83,1.05),-.31+.126*j)
    for beat,n,d,v in [
        (.016,69,.49,.94),(.606,72,.34,.84),(1.023,76,.87,.97),
        (2.012,75,.52,.84),(2.63,74,.65,.79),(3.481,69,.35,.67),
        (4.043,70,.465,.92),(4.64,74,.33,.81),(5.02,77,.68,.95),
        (5.965,76,.47,.78),(6.56,74,.29,.66),(6.988,72,.40,.86),(7.51,69,.24,.57),
        (7.965,76,.83,.91),(9.014,74,.43,.83),(9.59,72,.32,.71),
        (10.045,70,.69,.82),(11.011,67,.68,.74),
        (11.952,68,.09,.39),(12.059,69,1.91,.95),
        (12.644,77,1.22,.49)
    ]:
        tine(beat*b,n,d*b,v,.11+(n-72)*.014,True,-.16 if n==70 else 0)
    for beat,n,d,v in [
        (.008,41,1.29,1),(1.56,36,.32,.68),(2.01,38,.95,.96),
        (3.013,33,.5,.67),(3.626,37,.27,.63),(4.006,43,1.32,.99),
        (5.59,38,.29,.68),(6.006,36,1.29,.95),(7.512,35,.31,.58),
        (7.977,33,.86,.98),(8.99,38,.82,.93),(9.982,31,.87,.94),
        (11.005,36,.68,.88),(11.624,40,.29,.55),(12.00,41,2.05,1.08)
    ]:
        upright(beat*b,n,d*b,v)
    for k in range(12):
        base=k*b
        brush(base+[.011,.018,.024,.016,.006,.009,.024,.021,.013,.026,.014,.035][k],[.30,.79,.26,.72,.39,.92,.27,.63,.34,.75,.30,.85][k],-.23)
        brush(base+.171+.035*osc(.45,k),[.32,.35,.28,.33][k%4],-.32,True)
        if k in (1,3,5,6,9,10): brush(base+.404,.32,-.21)
        hat(base+.005,[.51,.72,.38,.56][k%4],.32,k in (0,4,8))
        if k in (1,3,5,7,9,10): hat(base+.409,.47,.33)
    for beat,v in [(0,1),(1.626,.5),(2,.65),(4,.95),(5.61,.56),(6,.59),(7.63,.3),(8,.88),(9,.55),(10,.67),(11,.52),(12,.81)]:
        kick(beat*b+.002,v)
    brush(7.905,.52,-.23,True)
    hat(7.995,.67,.24,True)
    # Two small sync points: spoon on porcelain, then a cup settling.
    for at,f,v,pan in [(.116,1820,.29,.35), (2.584,1890,.84,.49),(2.646,1873,.49,.44),
                       (2.82,2670,.165,.46),(5.192,1348,.73,-.34),(5.268,2027,.34,-.37),(5.398,1372,.18,-.32)]:
        china(at,f,v,pan)
    t=time(.28)
    note(5.184,noise(t,145,627)*decay(t,.031)*onset(t,.0018),.05,-.31,.21)
    for at,pan in [(2.32,.45),(5.0,-.27)]:
        note(at,noise(t,870,5200)*np.sin(np.pi*t/.28)**2,.0047,pan,.21)
    # Mild antiphase suitcase amp tremolo, free-running tape pitch drift.
    t=time(10)
    for j in range(2):
        dry[:,j]+= np.interp(t+.00015*osc(.93,t)+.000023*osc(5.04,t,j*.63),t,keys[:,j]) * (1+.089*osc(4.12,t,j*np.pi))
        dry[:,j]+= noise(t,340,8900)*.00072
    returns(.395,.38)
    room(1.035,.013,True)
    dry = dry+.044*bp(dry,230,1450)
    finish('dusk',.49)

# Flowkin • 75 BPM, subdivisions played in double time. Pitched soft mallets,
# subtractive keys, staggered bass accents and dry hand percussion.
def bass(at,n,d,v,before=None):
    t=time(d+.31)
    f=pitch(n)
    slide = (pitch(before)-f)*.032*onset(t,.032) if before else 0
    q=P*(f*(t+.00074*onset(t,.008))+slide)
    core=(np.sin(q)+.40*np.sin(2*q-.1)*decay(t,.42)+.17*np.sin(3*q-.3)*decay(t,.14))
    x= np.tanh(core*1.11)*(.55+.46*decay(t,.18))*onset(t,.0038)*release(t,d,.055)
    note(at,x,.254*v,0,.025,out=bed)

def silk(at,n,d,v,pan,held=False):
    t=time(d+.72)
    q=P*pitch(n+rng.normal(0,.018))*t
    firm= (.80*np.sin(q)+.46*np.sin(q*1.0039-.26)+.33*np.sin(q*.9956+.306))/1.55
    soft= (.18*np.sin(2*q+.2)+.133*np.sin(2.997*q-.3)+.18*np.sin(2.004*q))*decay(t,.25 if held else .11)
    x= np.tanh(firm+soft)*onset(t,.071 if held else .006)*release(t,d,.133 if held else .077)
    x*= (.58+.56*decay(t,.13)) if held else (.29+.76*decay(t,.167))
    note(at,x, .09*v,pan,.24,.045,out=bed)

def wood(at,n,d,v,pan,logo=False):
    t=time(d+.54)
    f=pitch(n)
    q=P*f*(t+.000076*onset(t,.004))
    bright=.21*np.sin(q*3.979)*decay(t,.021)+.12*np.sin(q*2.005)*decay(t,.107)
    core= np.sin(q+.36*decay(t,.056)*np.sin(q*2.006)) + bright
    y=(.79*core+.21*np.sin(.998*q-.5))*decay(t,.33 if logo else .235)
    y+= .14*noise(t,660,2950)*decay(t,.006)
    x= np.tanh(y*1.18)*onset(t,.00176)*release(t,d,.068)
    note(at,x,.171*v,pan,.252,.172 if logo else .096,out=keys)

def snap(at,v,pan,ghost=False):
    t=time(.25)
    x = np.zeros_like(t)
    for delay, amp in [(0,.66),(.011,.55),(.019,.89)]:
        z=np.maximum(t-delay,0)
        x+= noise(t,780,6210)*decay(z,.019 if delay else .009)*onset(z,.00044)*amp
    x+= .48*noise(t,1500,7950)*decay(t,.061)*onset(t,.013)
    y= (osc(226,t,1.31*onset(t,.007))+.25*osc(417,t))*decay(t,.039)*onset(t,.001)
    if ghost: x*=.5
    note(at,np.tanh(.83*x + y*1.04),v*.135,pan,.161)

def rim(at,v,pan,p):
    t=time(.126)
    wood=(np.sin(P*p*t+.689*onset(t,.004))+.37*osc(p*1.49,t)+.19*osc(p*3.1,t))
    x=(wood+.6*noise(t,530,3300))*decay(t,.016)*onset(t,.00079)
    note(at,x,.093*v,pan,.14,.063)

def seed(at,v,pan):
    t=time(.112)
    grains=rng.random(len(t))**9
    x=norm(bp(grains,3860,9170))*onset(t,.006)*decay(t,.023)
    note(at,x,.034*v,pan,.066)

def air(at,d,v,pan):
    t=time(d+.24)
    x=.45*noise(t,1100,5400)+.7*noise(t,360,2010)
    env=smooth(t/d)**3*release(t,d,.041)
    note(at,x*env,v*.031,pan,.31)

def flow():
    global dry
    init(780468)
    # Chord changes, compact voicings, with muted syncopated upper notes.
    ds=[57,61,64,66]
    fs=[57,61,64,71]
    bs=[57,61,62,66]
    gs=[55,59,62,69]
    es=[55,59,62,66]
    aa=[55,59,61,66]
    end=[54,57,59,64,69]
    for at,tones,length,v,held in [
        (.004,ds,.43,1,False),(.704,ds,.18,.59,False),(1.047,ds,.34,.74,False),
        (1.611,fs,1.13,.77,True),(2.118,fs,.17,.69,False),(2.72,fs,.24,.71,False),
        (3.207,bs,.69,.95,False),(3.925,bs,.15,.62,False),(4.234,bs,.29,.78,False),
        (4.814,gs,1.26,.89,True),(5.427,gs,.17,.72,False),(5.921,gs,.266,.83,False),
        (6.407,es,.48,.89,False),(6.926,es,.135,.51,False),(7.197,aa,.38,.95,False),
        (7.815,end,1.58,1.02,True),(7.824,end,.62,.67,False)
    ]:
        for j,n in enumerate(tones):
            silk(at+.006*j,n,length,v*rng.uniform(.89,1.04),[-.35,.36,-.22,.24,.14][j],held)
    for at,n,d,v,glide in [
        (.013,38,.271,.99,None),(.329,45,.114,.65,None),(.602,38,.28,.94,None),
        (1.017,37,.21,.77,38),(1.336,40,.17,.74,None),
        (1.612,42,.31,.94,None),(2.107,37,.13,.62,None),(2.319,42,.275,.88,None),
        (2.625,45,.14,.68,None),(2.919,42,.183,.78,None),
        (3.215,35,.29,1,None),(3.524,47,.124,.60,None),(3.811,35,.239,.96,None),
        (4.217,38,.171,.79,None),(4.536,42,.136,.71,None),
        (4.811,43,.36,.93,42),(5.3,38,.117,.67,None),(5.518,43,.215,.77,None),
        (5.823,31,.247,.96,None),(6.125,35,.137,.69,None),
        (6.41,40,.29,.93,None),(6.736,47,.101,.58,None),(6.929,40,.164,.78,None),
        (7.206,33,.251,.96,None),(7.512,37,.13,.56,None),
        (7.805,38,1.29,1,None)
    ]: bass(at,n,d,v,glide)
    # Short, syncopated lead fragments leave a pocket at each interface cue.
    for at,n,d,v,pan in [
        (.026,69,.218,.82,-.17),(.228,74,.265,.90,.04),(.52,73,.136,.54,.18),
        (.813,69,.32,.73,-.07),(1.121,66,.245,.67,.10),
        (2.14,76,.16,.61,.12),(2.41,73,.26,.66,-.21),(2.73,69,.208,.62,.11),
        (3.727,66,.177,.70,.17),(4.014,69,.26,.76,-.11),(4.326,73,.118,.52,.03),
        (4.535,69,.131,.60,-.16),(5.528,71,.173,.55,.13),(5.824,69,.213,.67,-.14),
        (6.113,66,.147,.62,.13),(6.43,67,.244,.75,-.06),(6.738,71,.112,.53,.12),
        (6.929,74,.213,.72,-.12),(7.226,73,.22,.72,.16)
    ]: wood(at,n,d,v,pan)
    # Status cues: ascending fourth, a soft descending pair, an answer.
    for at,n,d,v,pan in [
        (1.700,76,.152,.94,-.23),(1.835,81,.236,.78,.24),
        (3.200,81,.12,.82,.19),(3.344,78,.241,.80,-.17),
        (4.800,74,.125,.84,-.18),(4.928,76,.132,.76,.00),(5.071,81,.26,.81,.24),
        (7.8,69,.24,.80,-.12),(8.010,74,.284,.91,.10),(8.315,78,.69,.79,.017)
    ]: wood(at,n,d,v,pan,True)
    for at,d,v,pan in [(1.4,.279,.48,-.27),(2.96,.216,.52,.33),(4.51,.279,.48,-.31),
                       (6.095,.28,.57,.12),(7.195,.575,.728,-.05),(7.634,.17,.39,.23)]:
        air(at,d,v,pan)
    for bar in range(5):
        at=bar*1.6
        pulses=[(0,1),(.315,.54),(.608,.82),(1.014,.80),(1.331,.52)] if bar%2==0 else [
            (0,1),(.516,.56),(.704,.78),(1.009,.77),(1.31,.62)]
        if bar==4: pulses=[(0,.99),(.316,.53),(.53,.64),(.8,.77)]
        for when,v in pulses: kick(at+when,v,True)
        snap(at+.402,.96,-.10)
        if bar<4:
            snap(at+1.204,1,.11)
            snap(at+.924,.36,.22,True)
            if bar%2: snap(at+1.508,.31,-.12,True)
        for j in range(8 if bar<4 else 5):
            pos=at+j*.2+(j%2)*.011
            v=[.42,.69,.41,.54,.49,.67,.38,.61][j]*rng.uniform(.92,1.03)
            hat(pos,v,-.29 if j%2 else -.16, j in (5,7) and bar in (2,3))
            if (j+bar)%3!=0: seed(pos+.109,v*.83,.39)
        for when,v,p,pan in [(.12,.54,735,.3),(.51,.77,541,-.32),(.756,.45,1013,.31),
                             (1.1,.67,704,.22),(1.41,.62,530,-.39)]:
            if bar==4 and when>.8: continue
            if bar%2 and when==.51: continue
            rim(at+when,v,pan,p*(1.26 if bar%2 else 1.0))
    kick(7.8,.98,True)
    hat(7.802,.57,.28,True)
    seed(8.009,.41,-.14)
    # Keep the attacks of kick, bass, mallets and chords separated.
    g=np.ones(N)
    for at,v in beats:
        t=time(.24)
        start=round(at*SR)
        g[start:start+len(t)]-=v*.39*onset(t,.002)*decay(t,.061)
    dry+= bed*g[:,None]+keys*(.65+.35*g[:,None])
    returns(.303,.39)
    room(.89,.015,False)
    finish('flow',.474)

if __name__=='__main__':
    for song in (sys.argv[1:] or ('dusk','flow')):
        {'dusk':dusk,'flow':flow}[song]()

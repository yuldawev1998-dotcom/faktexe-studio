import numpy as np, subprocess, wave
SR=48000; D=57.0
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","../voice/voice_final.mp3","-af",
  "highpass=f=75,lowpass=f=15000,acompressor=threshold=-21dB:ratio=3:attack=4:release=90:makeup=2.2,equalizer=f=180:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2.2,equalizer=f=8500:t=q:w=1:g=1",
  "-ar",str(SR),"-ac","1","-f","f32le","voice.raw"],check=True)
vv=np.fromfile("voice.raw",dtype=np.float32).astype(np.float64)
n=int(SR*D); t=np.arange(n)/SR; fx=np.zeros(n); rng=np.random.default_rng(7)
def tt(L): return np.arange(int(L*SR))/SR
def add(sig,at,g=1.0):
    i=int(at*SR)
    if i>=n: return
    if i<0: sig=sig[-i:]; i=0
    j=min(n,i+len(sig)); fx[i:j]+=g*sig[:j-i]
def lp(x,k):
    k=max(1,int(k));
    if k==1: return x.copy()
    c=np.cumsum(np.r_[np.zeros(k//2+1),x,np.zeros(k)]); y=(c[k:]-c[:-k])/k; return y[:len(x)]
def hp(x,k): return x-lp(x,k)
def bp(x,lo,hi): return lp(hp(x,SR/lo),SR/hi)
def env(L,a=.005,r=None):
    x=tt(L); r=r or L*.5; e=np.minimum(1,x/a)*np.exp(-np.maximum(0,x-a)/r); return e
def whoosh(L=.7,lo=300,hi=4000,peak=.6):
    x=tt(L); s=bp(rng.standard_normal(len(x)),lo,hi); e=np.where(x<L*peak,(x/(L*peak))**2,((L-x)/(L*(1-peak)))**1.5); return s*e*3
def boom(f=45,L=1.3,dec=.45):
    x=tt(L); fr=f*(1+2.2*np.exp(-x/.03)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-x/dec)*np.minimum(1,x/.002)
def ping(f=1320,L=.6,d=.15): x=tt(L); return (np.sin(2*np.pi*f*x)+.25*np.sin(2*np.pi*2.01*f*x))*np.exp(-x/d)*np.minimum(1,x/.002)
def blip(f=1800,L=.06): x=tt(L); return np.sin(2*np.pi*f*x)*np.minimum(1,np.minimum(x,L-x)/.004)
def tick(L=.012,f=6000): x=tt(L); return (rng.standard_normal(len(x))*.7+np.sin(2*np.pi*f*x))*np.exp(-x/.0018)
def crack(L=.25): x=tt(L); s=rng.standard_normal(len(x)); return (s*np.exp(-x/.006)*1.4+hp(s,8)*np.exp(-x/.05)*.5)
def hiss(L,lo=1500,hi=9000,shape=None):
    s=bp(rng.standard_normal(int(L*SR)),lo,hi); x=tt(L); e=shape(x/L) if shape else np.sin(np.pi*x/L); return s*e*2.2
def metal(L=1.0):
    x=tt(L); s=np.zeros(len(x))
    for f,d,g in [(410,.5,.5),(617,.42,.4),(893,.35,.35),(1327,.3,.3),(2110,.22,.22),(3170,.15,.15)]: s+=g*np.sin(2*np.pi*f*x+rng.uniform(0,6))*np.exp(-x/d)
    return s*np.minimum(1,x/.001)
def sweep(f0,f1,L,g=1.0,saw=False):
    x=tt(L); fr=np.geomspace(f0,f1,len(x)); ph=2*np.pi*np.cumsum(fr)/SR; s=np.sin(ph) if not saw else (2*((ph/(2*np.pi))%1)-1)
    return s*np.sin(np.pi*x/L)*g

# ================= MUSIC (original, synthesized) =================
mus=np.zeros(n)
def madd(sig,at,g=1.0):
    i=int(at*SR)
    if i>=n or i+len(sig)<=0: return
    if i<0: sig=sig[-i:]; i=0
    j=min(n,i+len(sig)); mus[i:j]+=g*sig[:j-i]
BEAT=0.6; BAR=4*BEAT
CH=[(55.0,[220,261.6,329.6]),(43.65,[174.6,220,261.6]),(65.41,[261.6,329.6,392.0]),(49.0,[196.0,246.9,293.7])]
def kick(): x=tt(.4); fr=48*(1+3*np.exp(-x/.025)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-x/.12)
def hat(): x=tt(.06); return hp(rng.standard_normal(len(x)),6)*np.exp(-x/.012)
def snare(): x=tt(.25); return (bp(rng.standard_normal(len(x)),1200,7000)*1.5*np.exp(-x/.06)+np.sin(2*np.pi*190*x)*np.exp(-x/.05)*.6)
def bassn(f,L): x=tt(L); ph=(f*x)%1; s=(2*ph-1); s=lp(s,SR/700); return s*np.minimum(1,x/.005)*np.exp(-x/(L*.9))
def padc(fr,L):
    x=tt(L); s=np.zeros(len(x))
    for f in fr:
        for d in (-.4,0,.4): s+=np.sin(2*np.pi*(f+d)*x+rng.uniform(0,6))
    e=np.minimum(1,x/.4)*np.minimum(1,np.maximum(0,L-x)/.5); return s*e/9
def pluck(f,L=.3): x=tt(L); return (np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*2*f*x))*np.exp(-x/.07)
nb=int(D/BEAT)+1
for b in range(nb):
    t0=b*BEAT; bar=int(t0//BAR); root,fr=CH[bar%4]
    if t0>=51.8: break
    sparse = 34.8<=t0<38.5
    madd(kick(),t0,.55 if not sparse else .3)
    if b%2==1 and not sparse: madd(snare(),t0,.16)
    madd(hat(),t0+BEAT/2,.07)
    for k in range(2): madd(bassn(root*(2 if k==1 else 1),BEAT/2*.95),t0+k*BEAT/2,.11)
    if b%4==0: madd(padc(fr,BAR+.3),t0,.10)
    if (10.9<=t0<14.8) or (29.8<=t0<32.6) or (44.3<=t0<51.8):
        for k in range(4): madd(pluck(fr[(b*4+k)%3]*2,.25),t0+k*BEAT/4,.035)
# outro sting
madd(padc([220,261.6,329.6,440],3.5),51.8,.13); madd(kick(),51.8,.7)
mus*=np.minimum(1,t/.05)*np.minimum(1,np.maximum(0,(D-t))/1.2)
fx+=0  # placeholder
def W(at,g=.4,L=.55): add(whoosh(L,300,6000,.75),at-L*.75,g)
def WHIP(at,g=.5): add(whoosh(.35,600,9000,.6),at-.2,g)
def HIT(at,g=.5,f=50): add(boom(f,1.0,.3),at,g)
def CLICK(at,g=.12): add(blip(2600,.025),at,g); add(tick(.01,7000),at,g*.6)
def POP(at,g=.15): add(ping(1568,.25,.05),at,g)
def DING(at,g=.13): add(ping(1760,.9,.25),at,g); add(ping(2637,.7,.18),at+.02,g*.5)
def TICKS(a,b,g=.05,f=6000,step=.05):
    k=0
    while a+k*step<b: add(tick(.008,f),a+k*step,g); k+=1
def PENCIL(a,b,g=.12):
    L=b-a; x=tt(L); s=bp(rng.standard_normal(len(x)),2500,7000)*(.6+.4*np.abs(np.sin(2*np.pi*7*x)))*np.minimum(1,x/.1)*np.minimum(1,(L-x)/.1); add(s,a,g)
def TYPE(a,b,g=.05):
    k=0
    while a+k*.055<b: add(tick(.006,4000+800*rng.random()),a+k*.055,g); k+=1
# hook
add(crack(.5),0.03,.8); add(boom(36,1.6,.5),0.03,.9); add(metal(1.2),0.05,.22); HIT(0.18,.4,44)
W(0.3,.3,.4); HIT(0.55,.45,50); add(crack(.3),0.55,.3)
TICKS(2.58,2.82,.07,5000,.025); add(crack(.6),3.0,.35); W(3.1,.3,.6)
WHIP(3.6,.55); PENCIL(3.62,4.85,.11); TYPE(4.1,5.0,.045)
for c in (4.35,4.6,4.85,5.05): CLICK(c)
W(5.72,.35,.5); add(boom(70,.4,.12),6.2,.3); DING(6.25,.12); TYPE(6.4,7.4,.04)
W(8.07,.35,.5); TICKS(8.3,9.6,.05,5200,.08); DING(9.62,.12); POP(9.92)
WHIP(10.9,.55); TYPE(11.0,11.5,.04); add(sweep(200,900,.9,.05),11.7); HIT(12.94,.45,52); DING(12.98,.12)
add(sweep(200,900,.8,.05),13.25); HIT(14.0,.45,52); DING(14.04,.12)
W(14.87,.4,.7); HIT(15.2,.5,46); POP(16.95); add(sweep(400,1200,.6,.05),17.1); CLICK(17.8)
TICKS(18.1,18.6,.04,6000,.06); TICKS(18.5,19.0,.04,6000,.06)
add(boom(42,1.2,.35),18.6,.55); add(ping(1046,.8,.3),18.62,.08); add(boom(42,1.2,.35),19.0,.55); add(ping(988,.8,.3),19.02,.08)
CLICK(18.8); CLICK(19.2); W(20.0,.35,.5); add(crack(.35),20.41,.45); HIT(20.42,.4,48)
WHIP(21.45,.55); PENCIL(21.5,22.9,.11); TYPE(21.8,22.7,.045)
for c in (22.6,23.0,23.3,23.9): CLICK(c)
x=tt(1.3); add(lp(rng.standard_normal(len(x)),18)*np.minimum(1,x/.4)*(1-x/1.4)*6,23.6,.1)
W(24.87,.35,.5); POP(25.22)
W(26.32,.35,.6)
for k in range(6):
    t0=26.5+k*.62; add(hiss(.5,300,3000,lambda u:np.sin(np.pi*u)),t0,.12); add(tick(.01,3000),t0+.3,.08)
add(sweep(60,62,3.4,.05),26.4)
WHIP(29.85,.55); TICKS(29.95,31.95,.05,5600,.035); POP(30.05); POP(31.05)
add(crack(.6),32.05,.85); add(boom(34,1.6,.5),32.05,.85); add(metal(1.2),32.07,.25); HIT(32.12,.45,56)
W(32.67,.35,.5); add(sweep(500,1500,.5,.05),33.4); CLICK(33.65); POP(33.25)
W(34.87,.35,.6)
x=tt(1.3); add(lp(rng.standard_normal(len(x)),40)*(x/1.3)*5,35.1,.08); x=tt(.9); add(lp(rng.standard_normal(len(x)),40)*(1-x/.9)*5,37.35,.08)
CLICK(35.3); CLICK(36.0); POP(35.62)
add(whoosh(.9,200,7000,.9),38.5,.45); HIT(39.35,.45,48); add(sweep(55,110,1.2,.07,saw=True),39.4)
for k in range(7):
    t0=40.6+k*.55; add(boom(60,.5,.15),t0+.27,.22); add(metal(.5),t0+.27,.05)
    if t0>42.2: add(crack(.18),t0+.27,.22)
CLICK(39.7); CLICK(43.0)
WHIP(44.35,.55); add(sweep(300,900,.6,.04),45.3)
add(sweep(140,120,.35,.12,saw=True),46.5); DING(46.55,.14)
W(47.82,.35,.6); add(sweep(800,3000,1.0,.03),48.6); HIT(50.45,.45,50); DING(50.5,.14)
add(whoosh(.8,300,6000,.8),51.8-.25,.45); add(boom(46,1.8,.6),51.8,.5)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),51.8+.2+k*.07,.09)
# --- mix
vvv=np.zeros(n); vvv[:min(n,len(vv))]=vv[:n]
e=np.sqrt(lp(vvv**2,int(.06*SR))); e/=e.max()+1e-9; duck=1-.45*np.clip(e*4,0,1); duck=lp(duck,int(.05*SR))
rev=np.zeros(n);
for dly,g in [(.031,.25),(.047,.2),(.071,.15),(.11,.1),(.16,.06)]: k=int(dly*SR); rev[k:]+=fx[:-k]*g
fxm=(fx+rev)*duck*.5
md=1-.55*np.clip(e*4,0,1); md=lp(md,int(.08*SR))
mix=vvv*1.0+fxm+mus*md*.55; mix/=np.max(np.abs(mix))*1.05
st=(np.stack([mix,mix],1)*32767).astype(np.int16)
w=wave.open("mix_raw.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","mix_raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-c:a","aac","-b:a","192k","mix.m4a"],check=True)
print("ok")

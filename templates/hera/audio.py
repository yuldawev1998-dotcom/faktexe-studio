import numpy as np, subprocess, wave
SR=48000; D=50.0
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","/home/claude/hera/voice/voice_final.mp3","-af",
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
CH=[(65.41,[261.6,329.6,392.0]),(49.0,[246.9,293.7,392.0]),(55.0,[261.6,329.6,440.0]),(43.65,[261.6,349.2,440.0])]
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
    if t0>=45.75: break
    sparse = 19.65<=t0<22.65 or 12.56<=t0<13.4
    madd(kick(),t0,.5 if not sparse else .22)
    if b%2==1 and not sparse: madd(snare(),t0,.14)
    madd(hat(),t0+BEAT/2,.065)
    for k in range(2): madd(bassn(root*(2 if k==1 else 1),BEAT/2*.95),t0+k*BEAT/2,.11)
    if b%4==0: madd(padc(fr,BAR+.3),t0,.10)
    if (6.25<=t0<8.25) or (16.55<=t0<19.65) or (26.05<=t0<45.75):
        for k in range(4): madd(pluck(fr[(b*4+k)%3]*2,.25),t0+k*BEAT/4,.035)
mus*=np.minimum(1,t/.02)*np.minimum(1,np.maximum(0,(D-t))/1.0)
def W(at,g=.4,L=.55): add(whoosh(L,300,6000,.75),at-L*.75,g)
def WHIP(at,g=.5): add(whoosh(.35,600,9000,.6),at-.2,g)
def HIT(at,g=.5,f=50): add(boom(f,1.0,.3),at,g)
def CLICK(at,g=.12): add(blip(2600,.025),at,g); add(tick(.01,7000),at,g*.6)
def POP(at,g=.15): add(ping(1568,.25,.05),at,g)
def DING(at,g=.13): add(ping(1760,.9,.25),at,g); add(ping(2637,.7,.18),at+.02,g*.5)
def TICKS(a,b,g=.05,f=6000,step=.05):
    k=0
    while a+k*step<b: add(tick(.008,f),a+k*step,g); k+=1
def TYPE(a,b,g=.05):
    k=0
    while a+k*.055<b: add(tick(.006,4000+800*rng.random()),a+k*.055,g); k+=1
# hook
HIT(0.0,.55,44); add(sweep(200,900,.4,.04),0.02); for_ = [add(blip(1800,.03),0.25+k*.12,.05) for k in range(4)]
add(ping(1200,.4,.1),1.6,.08); HIT(2.87,.6,40); add(boom(34,1.3,.5),2.87,.4); add(metal(1.0),2.9,.1)
WHIP(3.7,.5); W(4.2,.3,.35); CLICK(4.9); DING(4.95,.08)
WHIP(6.25,.5); TICKS(6.3,6.95,.06,5200,.03); HIT(6.95,.4,50); POP(7.0)
WHIP(8.25,.5); CLICK(8.4); TICKS(8.8,10.3,.04,5200,.03)
add(sweep(150,1200,2.3,.06,True),10.3); add(hiss(2.2,800,6000,lambda u:u**2),10.35,.06)
HIT(12.56,.8,36); add(boom(30,2.0,.75),12.56,.6); add(crack(.8),12.58,.4); add(hiss(1.6,200,3000,lambda u:(1-u)**2),12.6,.12)
WHIP(12.95,.5); CLICK(13.9); W(14.1,.3,.3); CLICK(14.9)
WHIP(16.55,.5); CLICK(16.95); HIT(18.11,.45,46); POP(18.45)
WHIP(19.65,.5); add(ping(660,1.2,.15),20.0,.06); POP(22.1,.14)
W(22.65,.35,.4); add(ping(900,.6,.1),22.75,.07); add(ping(700,.6,.1),24.55,.07)
WHIP(26.05,.5); add(sweep(300,800,3.9,.03),27.3); DING(28.95,.08); HIT(31.36,.4,52); DING(31.4,.12)
WHIP(31.95,.5); POP(32.43); POP(32.85)
for k in range(5): add(blip(2600+300*k,.03),33.9+k*.06,.05)
for k in range(4): add(ping(1400,.4,.1),36.2+k*.4,.06)
WHIP(38.15,.5); add(metal(.6),38.6,.06); HIT(40.0,.4,50); DING(40.05,.1)
WHIP(41.95,.5); add(sweep(120,420,2.8,.05,True),42.0); HIT(44.83,.55,44); add(boom(40,1.2,.4),44.83,.3); DING(45.15,.12)
add(whoosh(.8,300,6000,.8),45.75-.25,.45); add(boom(46,1.8,.6),45.75,.5)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),45.95+k*.07,.09)
madd(padc([261.6,329.6,392.0,523.3],3.5),45.75,.13)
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

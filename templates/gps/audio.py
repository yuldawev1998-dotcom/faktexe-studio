import numpy as np, subprocess, wave
SR=48000; D=58.0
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
CH=[(73.42,[293.7,349.2,440.0]),(58.27,[233.1,293.7,349.2]),(43.65,[220.0,261.6,349.2]),(65.41,[261.6,329.6,392.0])]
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
    if t0>=D: break
    sparse = 33.7<=t0<35.9
    madd(kick(),t0,.5 if not sparse else .22)
    if b%2==1 and not sparse: madd(snare(),t0,.14)
    madd(hat(),t0+BEAT/2,.065)
    for k in range(2): madd(bassn(root*(2 if k==1 else 1),BEAT/2*.95),t0+k*BEAT/2,.11)
    if b%4==0: madd(padc(fr,BAR+.3),t0,.10)
    if (11.1<=t0<17.6) or (38.3<=t0<45.1) or (47.9<=t0<53.8):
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
HIT(0.0,.55,44); add(sweep(300,1200,.5,.04),0.05); POP(0.9,.12)
TICKS(0.6,4.8,.035,4200,.18)
HIT(3.32,.5,48); DING(3.34,.11)
WHIP(5.1,.55); add(sweep(200,800,.9,.05),5.6); TICKS(6.9,8.2,.045,6000,.04); DING(8.2,.1)
W(9.1,.38,.5); CLICK(9.9)
WHIP(11.1,.55)
for i in range(4): POP(11.3+i*.15,.13); CLICK(11.9+i*.18,.1)
add(sweep(300,1400,1.0,.04),12.9); TYPE(14.2,15.0,.04); add(sweep(500,1500,.8,.04),15.6); DING(16.4,.14)
W(17.6,.4,.6); HIT(18.7,.5,46); POP(19.9)
WHIP(20.5,.55); add(sweep(120,900,1.4,.06,saw=True),21.6); CLICK(23.0); CLICK(23.6); TICKS(23.6,27.3,.03,5200,.5); HIT(25.4,.5,50); POP(25.45,.12)
WHIP(27.4,.55); x=tt(1.6); add(lp(rng.standard_normal(len(x)),30)*np.minimum(1,x/.5)*(1-x/1.7)*5,27.5,.08)
POP(29.0); CLICK(29.5); CLICK(30.0); CLICK(31.0); TICKS(31.0,33.6,.03,5200,.35); HIT(32.1,.5,52); POP(32.15,.12)
W(33.7,.35,.5); POP(33.9,.14); POP(34.5,.14); add(sweep(400,1600,.6,.04),35.2); HIT(35.9,.6,44); DING(35.95,.14); CLICK(36.4); W(37.3,.3,.5)
WHIP(38.3,.55)
for k in range(5): add(whoosh(.45,1500,9000,.5),38.6+k*1.2,.18)
CLICK(40.5); POP(41.9); W(42.4,.35,.5); CLICK(43.0); TICKS(43.2,44.6,.04,5600,.06); DING(44.6,.12)
W(45.1,.4,.6); x=tt(2.8); add(lp(rng.standard_normal(len(x)),60)*np.minimum(1,x/.6)*np.minimum(1,(2.8-x)/.6)*6,45.1,.12); HIT(45.7,.35,40); POP(47.2)
WHIP(47.9,.55); CLICK(48.2); TICKS(48.7,49.6,.05,6400,.03); DING(49.6,.13)
W(50.2,.38,.5); HIT(52.6,.5,50); DING(52.65,.14)
W(53.8,.4,.6); HIT(54.1,.45,46)
for k,f in enumerate([880,1320,1760]): add(ping(f,1.2,.3),54.2+k*.07,.08)
POP(55.1,.15); W(57.35,.35,.5)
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

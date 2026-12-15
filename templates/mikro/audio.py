import numpy as np, subprocess, wave
SR=48000; D=55.5
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","/home/claude/mikro/voice/voice_final.mp3","-af",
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
    if t0>=50.75: break
    sparse = 22.4<=t0<24.3 or 32.8<=t0<34.6
    madd(kick(),t0,.5 if not sparse else .22)
    if b%2==1 and not sparse: madd(snare(),t0,.14)
    madd(hat(),t0+BEAT/2,.065)
    for k in range(2): madd(bassn(root*(2 if k==1 else 1),BEAT/2*.95),t0+k*BEAT/2,.11)
    if b%4==0: madd(padc(fr,BAR+.3),t0,.10)
    if (12.1<=t0<22.4) or (34.6<=t0<42.4) or (42.4<=t0<50.75):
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
HIT(0.0,.55,44); add(sweep(200,900,.4,.04),0.02)
HIT(1.74,.6,40); add(boom(34,1.4,.45),1.74,.5)
W(3.15,.38,.5); for_t=[4.95,5.25,5.6,5.9]
for x in for_t: add(ping(520,.35,.08),x,.06)
WHIP(6.2,.55); TICKS(6.25,6.95,.05,5200,.03); CLICK(6.95,.14)
W(8.4,.35,.6)
for k in range(4): add(ping(1250,.5,.12),9.0+k*0.75,.07)
CLICK(9.95)
WHIP(12.1,.55); x=tt(3.8); add(lp(rng.standard_normal(len(x)),30)*np.minimum(1,x/.6)*np.minimum(1,(3.8-x)/.4)*4,12.3,.06)
for c in (13.6,14.0,14.45,14.9): CLICK(c)
W(16.2,.35,.5); add(sweep(150,600,4.0,.035),17.0); add(sweep(300,1100,1.2,.05),19.9)
HIT(21.15,.5,46); add(ping(330,.6,.2),21.2,.08); POP(19.25)
WHIP(22.4,.5)
W(24.3,.38,.5); POP(24.45)
for k,tt0 in enumerate([26.6,26.9,27.1,27.35,27.5,27.62,27.76,27.9,28.05,28.25,28.5]): add(ping(1800+200*(k%3),.15,.03),tt0,.12)
HIT(27.76,.4,60)
WHIP(28.9,.55); POP(29.05)
add(crack(.5),31.91,.8); add(boom(38,1.4,.45),31.91,.8); HIT(31.95,.45,52)
WHIP(32.8,.5); HIT(33.36,.35,50)
W(34.6,.38,.5); x=tt(5.6); add(np.sin(2*np.pi*120*x)*np.minimum(1,x/.6)*np.minimum(1,(5.6-x)/.5),34.8,.03)
POP(35.6); TICKS(36.7,38.6,.04,6000,.03); DING(38.6,.12); add(sweep(400,1600,.7,.05),40.6); HIT(41.1,.4,48)
WHIP(42.4,.55); HIT(42.67,.45,46); TYPE(42.9,44.6,.035); POP(45.4); CLICK(47.4); HIT(49.5,.55,44); DING(49.55,.14)
add(whoosh(.8,300,6000,.8),50.75-.25,.45); add(boom(46,1.8,.6),50.75,.5)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),50.95+k*.07,.09)
madd(padc([261.6,329.6,392.0,523.3],3.5),50.75,.13)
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

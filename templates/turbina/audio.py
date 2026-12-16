import numpy as np, subprocess, wave
SR=48000; D=58.3
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","/home/claude/turbina/voice/voice_final.mp3","-af",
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
    if t0>=53.25: break
    sparse = 13.15<=t0<14.5 or 37.1<=t0<38.6
    madd(kick(),t0,.5 if not sparse else .22)
    if b%2==1 and not sparse: madd(snare(),t0,.14)
    madd(hat(),t0+BEAT/2,.065)
    for k in range(2): madd(bassn(root*(2 if k==1 else 1),BEAT/2*.95),t0+k*BEAT/2,.11)
    if b%4==0: madd(padc(fr,BAR+.3),t0,.10)
    if (8.05<=t0<13.15) or (20.4<=t0<28.8) or (30.55<=t0<37.1) or (43.9<=t0<47.65):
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
HIT(0.0,.55,44); add(sweep(200,900,.4,.04),0.02); add(hiss(4.6,300,2500,lambda u:np.minimum(1,u*4)*np.minimum(1,(1-u)*6)),0.1,.05)
POP(0.2); W(1.5,.3,.4); HIT(2.75,.5,42); add(boom(34,1.3,.45),2.75,.35)
HIT(4.25,.6,40); add(metal(1.0),4.27,.12); DING(4.3,.1)
WHIP(5.15,.5); TYPE(5.25,5.8,.03)
WHIP(6.75,.5); CLICK(6.9); CLICK(7.2); W(7.6,.3,.35)
WHIP(8.05,.55); HIT(8.11,.35,52); TICKS(9.5,10.4,.04,5200,.03); CLICK(10.4,.14); CLICK(10.6); HIT(11.6,.45,46); POP(12.3)
W(13.15,.35,.6); x=tt(4.0); add(lp(rng.standard_normal(len(x)),40)*np.minimum(1,x/.5)*np.minimum(1,(4.0-x)/.5)*4,13.2,.06); DING(14.57,.12); POP(15.3)
WHIP(17.25,.5); POP(17.34,.16); add(sweep(900,300,.3,.05),18.9); HIT(19.4,.45,48)
WHIP(20.4,.5); add(sweep(150,500,4.5,.03),20.5); 
for k in range(6): add(ping(2200+300*k,.5,.12),22.8+k*.35,.04)
DING(24.5,.14); HIT(24.5,.3,56)
W(25.8,.35,.5); add(crack(.6),27.25,.45); add(ping(1500,.5,.1),27.6,.08); DING(27.65,.1)
WHIP(28.8,.5); POP(28.85,.16); HIT(30.2,.4,48)
W(30.55,.35,.5); add(hiss(5.5,1200,7000,lambda u:np.minimum(1,u*3)*np.minimum(1,(1-u)*5)),31.0,.05)
for k in range(9): add(blip(2400+200*(k%3),.03),32.9+k*.07,.06)
add(hiss(2.0,2500,9000),33.5,.06); add(sweep(500,1400,.8,.04),35.2); POP(35.9)
WHIP(37.1,.5); TICKS(39.75,41.2,.04,6000,.03); add(sweep(400,1600,.7,.05),40.6); HIT(41.18,.45,46); POP(41.45)
WHIP(42.1,.5); POP(42.12,.16); TYPE(43.0,43.5,.03)
W(43.9,.3,.5); CLICK(43.95,.14); CLICK(44.35,.14); CLICK(44.75,.14); add(lp(rng.standard_normal(int(2.0*SR)),30)*4,45.0,.04); HIT(46.6,.4,52); POP(46.0)
WHIP(47.65,.5); POP(48.6); add(sweep(120,420,1.2,.05,True),49.3)
WHIP(50.4,.55); TICKS(50.7,51.5,.05,5200,.03); HIT(51.5,.55,44); DING(51.55,.12)
add(whoosh(.8,300,6000,.8),53.25-.25,.45); add(boom(46,1.8,.6),53.25,.5)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),53.45+k*.07,.09)
madd(padc([261.6,329.6,392.0,523.3],3.5),53.25,.13)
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

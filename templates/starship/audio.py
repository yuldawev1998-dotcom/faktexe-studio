import numpy as np, subprocess, wave
SR=48000; D=68.4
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
# --- bed
bed=lp(rng.standard_normal(n),700)*14; bed+= .25*np.sin(2*np.pi*49*t)*(.6+.4*np.sin(2*np.pi*.07*t)); bed+=.10*np.sin(2*np.pi*73.5*t)+.06*np.sin(2*np.pi*98*t)*(.5+.5*np.sin(2*np.pi*.11*t))
air=bp(rng.standard_normal(n),3000,9000)*.6
bedenv=np.minimum(1,t/1.0)*np.minimum(1,np.maximum(0,(D-t))/1.5)
fx+=(bed*.11+air*.022)*bedenv
for k in range(int(62/0.5)):
    tt0=0.5+k*0.5
    if 0<tt0<4.2 or 6.0<tt0<8.9 or 50.4<tt0<57.6 or tt0>62.4: continue
    add(ping([392,587,494,784][k%4],.18,.04),tt0,.03)
def W(at,g=.4,L=.6): add(whoosh(L,300,6000,.75),at-L*.75,g)
def HIT(at,g=.5,f=50): add(boom(f,1.0,.3),at,g)
def TICKS(a,b,g=.05,f=6000):
    k=0
    while a+k*.05<b: add(tick(.008,f),a+k*.05,g); k+=1
# A hook: real explosion
add(boom(34,2.4,.9),0.12,.9); add(crack(.4),0.12,.4); add(hiss(2.0,300,4000,lambda u:(1-u)**2),0.15,.25)
W(2.05,.35); HIT(2.15,.55,48); add(ping(1760,.7,.2),2.2,.14); W(3.05,.3); W(4.05,.45)
# B launch
add(ping(1320,.5,.14),4.4); for_=None
for i in range(5): add(blip(1300+i*180,.05),4.5+i*.12,.08)
add(boom(30,3.2,1.4),6.13,.75); add(hiss(2.7,80,1800,lambda u:np.minimum(1,u*6)*(1-u)**.5),6.13,.5); W(8.85,.4)
# C height / engines
TICKS(9.0,10.6,.04); add(ping(1568,.4,.12),10.6,.12); add(ping(1318,.4,.12),11.0,.1)
HIT(13.25,.5,50); for_=None
for i in range(8): add(blip(1500+i*90,.03),13.4+i*.08,.06)
W(15.35,.4)
# D engine out
add(ping(2093,.6,.18),15.55,.1)
for i in range(6): add(blip(880,.12),17.9+i*.25,.14)
HIT(17.9,.5,60)
for i,t0 in enumerate((20.0,20.5,21.3)): add(ping(1568+i*200,.35,.1),t0,.12)
HIT(21.9,.55,44); add(ping(2349,.7,.2),21.95,.12); W(23.05,.45)
# E orbit
add(sweep(200,1200,1.2,.08),23.1); HIT(24.9,.6,40); add(metal(1.2),24.95,.14)
add(sweep(300,1400,2.0,.06),26.6); add(sweep(300,1000,1.4,.06),29.2)
for i in range(26): add(blip(2400,.025),30.9+i*.11,.06)
W(34.7,.4)
# F plan vs reality
TICKS(35.4,37.4,.04); for_=None
for i in range(6): add(ping(988+i*60,.3,.08),35.6+i*.4,.08)
HIT(40.6,.6,46); add(crack(.25),40.6,.3); add(sweep(900,200,.8,.08),40.7); W(42.4,.4)
# G tiles / heat
add(sweep(100,500,1.6,.06),42.8); add(ping(1760,.5,.14),43.7)
add(sweep(150,1200,2.4,.08,saw=True),46.2); HIT(47.4,.6,40)
add(hiss(3.2,500,7000,lambda u:np.minimum(1,u*4)*(1-u*.5)),47.4,.35); W(50.6,.4)
# H real landing + explosion
add(hiss(1.8,200,5000,lambda u:np.sin(np.pi*u)),50.6,.3); add(boom(40,1.2,.5),52.4,.45)
add(boom(28,3.4,1.3),53.3,1.0); add(crack(.5),53.3,.55); add(hiss(2.6,200,3500,lambda u:(1-u)**1.5),53.32,.35)
# I
HIT(54.4,.55,52); add(ping(1760,.8,.2),54.45,.12); W(56.3,.3); W(57.6,.4)
HIT(57.9,.55,46); add(ping(1318,.6,.18),58.0,.12)
for i in range(4): add(ping(1046+i*200,.35,.1),60.2+i*.3,.1)
HIT(61.4,.4,50)
# outro
add(whoosh(.8,300,6000,.8),62.3,.45); add(boom(46,1.8,.6),62.55,.5)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),62.75+k*.07,.09)
# --- mix
vvv=np.zeros(n); vvv[:min(n,len(vv))]=vv[:n]
e=np.sqrt(lp(vvv**2,int(.06*SR))); e/=e.max()+1e-9; duck=1-.45*np.clip(e*4,0,1); duck=lp(duck,int(.05*SR))
rev=np.zeros(n);
for dly,g in [(.031,.25),(.047,.2),(.071,.15),(.11,.1),(.16,.06)]: k=int(dly*SR); rev[k:]+=fx[:-k]*g
fxm=(fx+rev)*duck*.8
mix=vvv*1.0+fxm; mix/=np.max(np.abs(mix))*1.05
st=(np.stack([mix,mix],1)*32767).astype(np.int16)
w=wave.open("mix_raw.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","mix_raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-c:a","aac","-b:a","192k","mix.m4a"],check=True)
print("ok")

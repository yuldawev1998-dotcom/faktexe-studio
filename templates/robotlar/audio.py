import numpy as np, subprocess, wave
SR=48000; D=57.6
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","../voice_final.mp3","-af",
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
for k in range(int(53/0.5)):
    tt0=0.5+k*0.5
    if 29.2<tt0<30.6 or 37.5<tt0<38.0 or tt0>52.6: continue
    add(ping([392,587,494,784][k%4],.18,.04),tt0,.03)
def W(at,g=.4,L=.6): add(whoosh(L,300,6000,.75),at-L*.75,g)
def HIT(at,g=.5,f=50): add(boom(f,1.0,.3),at,g)
def TICKS(a,b,g=.05,f=6000):
    k=0
    while a+k*.05<b: add(tick(.008,f),a+k*.05,g); k+=1
# A hook
add(sweep(120,700,1.2,.10),0.0); add(hiss(1.2,800,6000,lambda u:u**2.5),0.0,.12)
HIT(1.25,.7,42); add(crack(.3),1.25,.35); add(metal(1.0),1.27,.12); W(2.4,.45)
# B
add(ping(1320,.5,.14),2.6)
for i in range(5): add(blip(1300+i*180,.05),3.2+i*.12,.1)
add(ping(1760,.5,.14),4.45); W(8.15,.4)
# C
for t0 in (8.6,10.1,12.1): add(ping(1568,.4,.12),t0,.12); TICKS(t0+.05,t0+1.1,.04)
W(13.85,.4)
# D
add(blip(2200,.06),14.4,.12); HIT(15.9,.55,48); add(ping(2093,.7,.2),15.95,.13); W(17.2,.4)
# E
for t0 in (19.4,20.0,20.6): HIT(t0,.3,70)
add(sweep(300,900,.5,.08),21.9)
for t0 in (22.9,23.3,23.7): add(ping(1318,.4,.12),t0,.12)
add(metal(1.2),23.9,.14); W(24.55,.4)
# F
for t0,g in ((24.8,.6),(26.15,.6)): HIT(t0,g,55); add(crack(.25),t0,.3)
HIT(27.05,.75,38); add(metal(1.4),27.05,.2); add(sweep(150,600,.7,.1),28.0)
W(29.3,.4)
# G
HIT(29.5,.6,40); add(boom(32,2.0,.8),29.5,.25)
add(blip(900,.08),30.7,.12)
for i in range(6): add(blip(2400,.04),32.1+i*.18,.08)
W(33.7,.35)
# H
add(ping(988,.4,.1),33.9,.12); add(ping(1318,.4,.1),35.45,.12); W(37.6,.4)
# I
TICKS(39.6,42.0,.05,5000)
for k in range(5): add(blip(1000+k*150,.08),39.6+k*.48,.14)
add(sweep(200,1600,2.4,.1,saw=True),39.6); HIT(41.2,.65,44); add(crack(.3),41.2,.3); W(42.5,.4)
# J
add(crack(.15),44.3,.35); add(whoosh(2.6,300,6000,.9),44.3,.3)
HIT(46.95,.45,60); add(ping(2093,.6,.18),47.2,.13); HIT(47.2,.5,46); W(49.3,.4)
# K
add(boom(36,2.0,.8),49.4,.3); HIT(50.6,.35,60); HIT(51.0,.35,60); add(ping(1760,.7,.2),51.7,.14); add(sweep(200,900,1.0,.08),51.7)
# outro
add(whoosh(.8,300,6000,.8),52.4,.45); add(boom(46,1.8,.6),53.05,.6)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),53.25+k*.07,.09)
add(ping(1760,.8,.2),54.6,.12)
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

import numpy as np, subprocess, wave
SR=48000; D=59.4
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
for k in range(int(54/0.5)):
    tt0=0.5+k*0.5
    if 20.6<tt0<22.3 or 41.0<tt0<42.8 or tt0>54.5: continue
    add(ping([392,587,494,784][k%4],.18,.04),tt0,.03)
def W(at,g=.4,L=.6): add(whoosh(L,300,6000,.75),at-L*.75,g)
def HIT(at,g=.5,f=50): add(boom(f,1.0,.3),at,g)
def TICKS(a,b,g=.05,f=6000):
    k=0
    while a+k*.05<b: add(tick(.008,f),a+k*.05,g); k+=1
# A
add(sweep(120,700,1.7,.10),0.0); add(hiss(1.7,800,6000,lambda u:u**2.5),0.0,.14)
add(blip(1500,.06),0.45,.1); HIT(1.72,.65,42); add(crack(.25),1.72,.28); add(ping(1760,.7,.2),1.75,.12)
add(sweep(200,3000,.6,.12,saw=True),2.85); W(3.4,.45)
# B
add(ping(1320,.5,.14),3.92,.14)
for i in range(5): add(blip(1500+i*160,.05),4.3+i*.2,.1)
add(ping(1760,.5,.14),4.92,.12)
# C
W(6.0,.4); HIT(6.02,.4,58); TICKS(7.2,8.6,.045); add(ping(1568,.5,.14),8.62,.13)
W(8.9,.35,.5); add(sweep(500,150,.9,.12,saw=True),9.0); TICKS(9.9,11.0,.05,5200); HIT(11.0,.45,46)
# D
W(11.3,.35); add(blip(2200,.06),11.5,.12)
for i in range(7): add(tick(.02,3000),12.6+i*.05,.25)
add(sweep(80,240,.8,.15),13.6); add(ping(990,.4,.1),14.3,.1)
add(sweep(150,2600,2.4,.16,saw=True),15.0); add(hiss(2.4,1500,9000,lambda u:u**2),15.0,.25)
HIT(17.05,.6,44); add(crack(.25),17.05,.25); add(ping(2093,.7,.2),17.1,.14)
# E
W(17.65,.4)
for i in range(3): add(blip(1200+i*400,.07),18.0+i*.45,.14)
HIT(19.62,.55,46); add(ping(1760,.6,.18),19.65,.14)
# F
W(20.65,.4); HIT(20.82,.5,40)
add(boom(32,2.5,1.0),23.1,.35); add(hiss(2.4,200,1200,lambda u:np.sin(np.pi*u)),23.1,.2)
add(sweep(400,90,1.4,.12),24.15); HIT(25.6,.55,60); add(crack(.3),25.6,.3); add(ping(2637,.6,.2),25.62,.12)
W(26.0,.3,.5); add(blip(600,.08),26.7,.14); add(sweep(200,1800,1.5,.12,saw=True),27.5)
# G
W(29.75,.4); add(ping(990,.5,.12),30.6,.1)
for sgn in (0,1): add(whoosh(2.5,200,5000,.95),31.75,.32)
add(sweep(300,1200,2.5,.08),31.8)
HIT(34.3,.8,38); add(crack(.35),34.3,.4); add(ping(3136,.8,.2),34.32,.12)
add(boom(55,2.2,.9),35.7,.3); add(sweep(60,140,2.0,.18,saw=True),35.7)
add(ping(1568,.4,.1),38.15,.12); TICKS(38.5,40.6,.05,5800); HIT(40.22,.45,56)
# H
W(41.05,.4); HIT(41.2,.4,50); HIT(42.86,.6,44); add(ping(1318,.5,.14),42.9,.13)
add(ping(1760,.5,.14),44.05,.12); add(sweep(110,220,1.8,.1),44.9); add(hiss(1.8,300,2000),44.9,.12)
# I
W(47.05,.4); add(ping(880,.5,.14),47.4,.1); add(whoosh(.4,500,5000,.6),48.5,.25)
HIT(49.15,.45,60); add(ping(1760,.5,.14),49.2,.12)
HIT(50.92,.6,42); add(ping(2093,.7,.2),50.95,.14)
add(blip(1400,.06),52.45,.12); add(whoosh(.4,500,5000,.6),52.9,.25); add(sweep(300,900,.8,.08),53.0)
# outro
add(whoosh(.8,300,6000,.8),54.4,.45); add(boom(46,1.8,.6),55.1,.6)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),55.3+k*.07,.09)
add(ping(1760,.8,.2),57.15,.12)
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

import numpy as np, subprocess, wave
SR=48000; D=60.0
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","../voice_raw.mp3","-af",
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
bed=lp(rng.standard_normal(n),900)*14; bed+= .25*np.sin(2*np.pi*55*t)*(.6+.4*np.sin(2*np.pi*.07*t)); bed+=.10*np.sin(2*np.pi*82.5*t)+.06*np.sin(2*np.pi*110*t)*(.5+.5*np.sin(2*np.pi*.11*t))
air=bp(rng.standard_normal(n),3000,9000)*.6
bedenv=np.minimum(1,t/1.0)*np.minimum(1,np.maximum(0,(D-t))/1.5)
fx+=(bed*.11+air*.022)*bedenv
# pulse arp (tech feel)
for k in range(int(55/0.5)):
    tt0=0.5+k*0.5
    if 27.0<tt0<28.6 or tt0>55.5: continue
    add(ping([440,660,550,880][k%4],.18,.04),tt0,.035)
def W(at,g=.4,L=.6): add(whoosh(L,300,6000,.75),at-L*.75,g)
def HIT(at,g=.5,f=50): add(boom(f,1.0,.3),at,g)
# A
add(sweep(150,900,1.9,.10),0.0); add(hiss(1.9,800,6000,lambda u:u**2.5),0.0,.15)
for k in range(18): add(tick(),0.1+k*.1,.04)
HIT(1.93,.6,55); add(crack(.2),1.93,.25); add(ping(1760,.6,.18),1.95,.12)
add(sweep(200,4000,1.25,.14,saw=True),3.2); add(hiss(1.25,1000,10000,lambda u:u**2),3.2,.3)
# B
W(4.45,.45); HIT(4.47,.5,45); add(blip(2400,.06),5.0,.12); add(ping(1320,.5,.14),5.45,.14); W(7.2,.35,.5)
# C
HIT(7.22,.45,60)
for k in range(20): add(tick(.008,6000),7.6+k*.05,.05)
HIT(8.52,.35,70); add(ping(1568,.5,.14),8.55,.12)
# D
W(9.85,.4)
for i in range(4): add(blip(1600+i*300,.06),10.15+i*.5,.14); add(ping(880+i*220,.3,.08),10.17+i*.5,.07)
HIT(11.02,.5,48); W(12.8,.3,.5); add(ping(1318,.5,.14),12.95,.12); W(14.8,.3,.5); add(ping(1976,.5,.14),14.95,.12)
# E
W(16.55,.4); HIT(16.75,.55,42); HIT(18.27,.5,52); add(crack(.25),18.27,.2)
add(hiss(.35,2000,9000,lambda u:np.sin(np.pi*u)),19.68,.4); add(sweep(400,90,.5,.18,saw=True),19.75)
HIT(21.47,.6,40); add(tick(.03,2500),21.47,.5)
# F
W(22.85,.35)
for i in range(7): add(blip(2000+i*120,.04),23.0+i*.1,.07)
for k in range(18): add(tick(.008,6200),25.4+k*.05,.05)
add(ping(1568,.6,.16),26.32,.14)
# G
W(27.05,.35); HIT(27.2,.5,46); add(whoosh(.5,500,6000,.5),28.4,.3)
add(sweep(80,300,.6,.15),29.35); add(tick(.02,3000),30.55,.5); add(boom(120,.15,.04),30.55,.3)
add(tick(.02,2400),31.42,.5); add(sweep(300,70,.3,.15),31.42)
# H
W(32.3,.35); HIT(32.32,.4,55)
for i in range(3): add(blip(1200+i*400,.08),33.95+i*.5,.16)
add(hiss(.9,300,2000),35.0,.2)
# I
W(35.95,.4); HIT(35.97,.55,50)
for i in range(4): add(blip(1400+i*350,.07),36.65+i*.2,.15)
add(ping(2093,.5,.14),38.25,.12); add(sweep(200,1800,.8,.12),41.86); HIT(41.9,.35,70)
# J
W(43.1,.35); HIT(43.22,.5,48)
for i in range(2): add(sweep(500+i*200,1100+i*300,.8,.08),44.3+i*.6)
add(ping(1760,.6,.18),45.95,.16); add(ping(2637,.5,.14),46.0,.1)
for i in range(5): add(blip(900+i*180,.06),47.45+i*.27,.13)
# K
W(49.1,.4); add(ping(1320,.4,.1),49.45,.12)
for k in range(45): add(tick(.007,5600),50.9+1.7*(k/45)**1.5,.05)
add(ping(2093,.7,.2),52.62,.16); W(53.0,.3,.5)
for i in range(2): add(sweep(500+i*300,1000+i*500,.7,.08),53.3+i*.5)
HIT(54.32,.55,46); add(ping(1568,.8,.2),54.35,.14)
# outro
add(whoosh(.8,300,6000,.8),55.1,.45); add(boom(46,1.8,.6),55.75,.6)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),55.95+k*.07,.09)
add(ping(1760,.8,.2),57.7,.12)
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

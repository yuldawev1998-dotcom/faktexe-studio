import numpy as np, subprocess, wave
SR=48000; D=52.75
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","../voice_fixed.mp3","-af",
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
bed=lp(rng.standard_normal(n),900)*14; bed+= .25*np.sin(2*np.pi*55*t)*(.6+.4*np.sin(2*np.pi*.07*t)); bed+=.12*np.sin(2*np.pi*82.5*t)
air=bp(rng.standard_normal(n),3000,9000)*.6
bedenv=np.minimum(1,t/1.2)*np.minimum(1,np.maximum(0,(D-t))/1.5); bedenv*=np.where((t>10.45)&(t<18.05),1.25,1.0)
fx+=(bed*.11+air*.025)*bedenv
# --- A hook
add(sweep(180,900,2.2,.12),0.05); add(hiss(2.2,800,6000,lambda u:u**2.5),0.05,.18)
for k in range(21): add(tick(),0.1+k*.1,.05)
add(crack(),2.26,.55); add(boom(70,.6,.18),2.26,.55); add(whoosh(.45,400,5000,.25),2.24,.5)
# --- B1 impact
add(whoosh(.8,200,3500,.75),3.25,.45)
add(boom(40,1.6,.55),4.95,.95); add(crack(.6),4.95,.7); add(lp(rng.standard_normal(int(.7*SR)),12)*env(.7,.002,.16)*3,4.95,.6); add(metal(1.2),4.97,.35)
for k in range(40): add(tick(.02,rng.uniform(2500,7000)),4.98+rng.exponential(.25),.12*rng.uniform(.3,1))
for k in range(25): add(ping(rng.uniform(3500,7500),.12,.03),5.0+rng.uniform(0,.7),.05)
# --- B2 sensor / signal
add(blip(2200,.05),5.22,.14); add(blip(1500,.05),5.3,.1)
add(ping(1760,.3,.08),5.65,.14); add(ping(2350,.3,.06),5.75,.1)
add(blip(2600,.07),6.55,.2); add(blip(2600,.07),6.68,.2)
add(sweep(900,55,.45,.25),7.42); add(boom(55,.5,.15),7.45,.25)
add(sweep(300,2600,.9,.10,saw=True),7.75);
for k in range(3): add(blip(3000-k*300,.04),7.9+k*.33,.08)
add(ping(1320,.6,.18),8.45,.18); add(ping(1980,.5,.12),8.5,.1)
# --- C blueprint
add(sweep(500,3200,.3,.12,saw=True),10.28); add(whoosh(.35,800,8000,.6),10.2,.35)
add(crack(.3),10.57,.75); add(boom(60,.7,.2),10.57,.55)
cr=np.zeros(int(1.8*SR));
for k in range(160): j=int(rng.uniform(0,1.75)*SR); m=int(.004*SR); cr[j:j+m]+=rng.standard_normal(m)*np.exp(-np.arange(m)/SR/.0008)
add(cr*np.linspace(1,.2,len(cr)),10.75,.22); add(hiss(1.6,300,3000),10.7,.25)
add(hiss(3.6,1200,10000,lambda u:np.minimum(1,u*5)*np.exp(-u*1.6)),11.62,.32)
for k in range(10): add(tick(.01,4000),12.45+k*.08,.06)
add(whoosh(.5,500,6000,.5),15.05,.3)
for k in range(28): add(tick(.01,5000),16.4+1.3*(k/28)**1.6,.06)
add(ping(1046,.7,.2),17.7,.16)
# --- D1
add(whoosh(.5,300,5000,.7),17.7,.4); add(crack(.2),18.06,.3); add(boom(80,.4,.12),18.06,.3)
add(sweep(400,1200,1.4,.06),20.74); add(ping(1568,.5,.14),22.15,.16); add(ping(2093,.5,.12),22.22,.12)
# --- D2 frame steps
add(whoosh(.45,600,7000,.8),22.85,.35)
for s in [23.15,23.8,24.45,25.1]: add(tick(.015,3000),s,.35); add(boom(140,.12,.03),s,.25)
add(sweep(300,1500,.9,.08),24.5)
for k in range(15): add(tick(.008,6500),24.5+k*.06,.05)
add(ping(2637,.4,.1),25.4,.12)
# --- E
add(boom(48,1.0,.35),26.55,.4); add(whoosh(.9,200,2500,.85),25.75,.3)
add(hiss(4.2,600,5000,lambda u:np.minimum(1,u*8)*(1-u)**1.2),28.4,.3)
add(blip(1400,.05),31.4,.1); add(blip(1900,.05),31.5,.08)
x=tt(2.4); pad=sum(np.sin(2*np.pi*f*x) for f in [220,277.2,329.6,440])*np.sin(np.pi*x/2.4)**2*.25; add(pad,32.7,.35)
# --- F
add(boom(42,1.5,.5),34.6,.45); add(whoosh(.7,200,3000,.8),34.0,.3)
for k in range(46): add(tick(.008,5200),34.9+3.3*(k/46)**1.8,.05)
add(ping(1318,.9,.25),38.2,.18); add(ping(1976,.8,.2),38.26,.12)
# --- G
add(whoosh(.7,300,5000,.75),39.3,.35); add(hiss(.6,1500,8000,lambda u:u*(1-u)*4),41.3,.22)
for i,s in enumerate([42.9,43.35,43.8]): add(sweep(500+i*200,900+i*300,.5,.08),s); add(ping(988+i*330,.4,.1),s+.5,.12)
# buckle click
c1=tick(.02,4800); add(c1,46.52,.7); add(metal(.25)*.8,46.53,.4); add(tick(.015,6200),46.6,.6); add(boom(60,.8,.22),46.53,.55)
# --- outro
add(whoosh(.8,300,6000,.8),47.0,.45); add(boom(46,1.8,.6),47.6,.6)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),47.8+k*.07,.09)
add(ping(1760,.8,.2),49.75,.12)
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

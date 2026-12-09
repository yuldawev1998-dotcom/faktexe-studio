import numpy as np, subprocess, wave
SR=48000; D=163.6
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
# --- bed: ambient space pad
def pad(freqs,gain):
    s=np.zeros(n)
    for f in freqs:
        for det in (-.15,0,.15): s+=np.sin(2*np.pi*(f+det)*t+rng.uniform(0,6))
    return s*gain/len(freqs)/3
prog_=[(0,[110,164.8,220,261.6]),(12.2,[98,146.8,196,233.1]),(42.7,[87.3,130.8,174.6,220]),(68.6,[82.4,123.5,164.8,196]),(90.5,[92.5,138.6,185,220]),(113.1,[73.4,110,146.8,174.6]),(139,[65.4,98,130.8,155.6])]
bed=np.zeros(n)
for i,(st,fr) in enumerate(prog_):
    en=prog_[i+1][0] if i+1<len(prog_) else D
    e=np.clip((t-st+1.5)/3,0,1)*np.clip((en+1.5-t)/3,0,1)
    bed+=pad(fr,1.0)*e
bed*= .6+.4*np.sin(2*np.pi*.05*t)**2
sub=lp(rng.standard_normal(n),600)*10
air=bp(rng.standard_normal(n),3000,9000)*.5
bedenv=np.minimum(1,t/2.0)*np.minimum(1,np.maximum(0,(D-t))/3)
fx+=(bed*.09+sub*.05+air*.015)*bedenv
def W(at,g=.4,L=.7): add(whoosh(L,300,6000,.75),at-L*.75,g)
def HIT(at,g=.5,f=50): add(boom(f,1.2,.35),at,g)
def TICKS(a,b,g=.04,f=6000,step=.05):
    k=0
    while a+k*step<b: add(tick(.008,f),a+k*step,g); k+=1
def CARD(at):
    W(at,.5,.9); HIT(at+.05,.7,42); add(crack(.25),at+.05,.2)
    for k,f in enumerate([660,990,1320]): add(ping(f,1.0,.25),at+.4+k*.08,.08)
# intro
add(sweep(60,220,2.0,.12),0.0)
for k in range(4): add(boom(55,.6,.18),1.9+k*.95,.45); add(boom(60,.5,.15),2.15+k*.95,.3)
add(blip(1200,.08),4.2,.15); add(sweep(900,120,1.2,.1),4.9)
for i in range(5): add(ping(880+i*110,.5,.15),6.1+i*.35,.12); add(whoosh(.4,800,6000,.6),5.95+i*.35,.12)
HIT(9.3,.6,45); add(ping(1760,1.0,.3),9.55,.1); add(sweep(150,2500,1.6,.12,saw=True),10.6)
# chapters
for c in [12.25,42.75,68.85,90.7,113.35]: CARD(c)
# venus
W(14.6,.3); TICKS(19.8,21.4,.045); add(ping(1568,.5,.15),21.45,.12); add(ping(1318,.6,.18),21.95,.1)
TICKS(24.6,26.4,.04,5200); HIT(26.4,.35,60); add(hiss(2.5,200,1500),27.9,.12)
add(blip(1800,.07),30.9,.12); add(blip(1400,.07),36.8,.12); add(blip(1600,.07),37.7,.12); HIT(38.0,.35,55)
for k in range(8): add(blip(2000,.05),39.6+k*.27,.09)
for k in range(5): add(blip(700,.15),41.75+k*.18,.16)
# neptune
add(hiss(4.3,600,5000,lambda u:np.sin(np.pi*u)**.6),47.0,.25); TICKS(47.3,49.6,.035,4800); add(ping(1318,.5,.14),49.85,.12)
add(sweep(400,60,2.0,.15),51.3); add(boom(35,3.0,1.2),53.7,.4); TICKS(53.8,57.8,.03,3000,.08)
for k in range(24): add(ping(2600+rng.uniform(-400,600),.4,.08),56.0+k*.25,.05)
HIT(62.0,.5,46); add(ping(2093,.9,.25),62.05,.12)
add(sweep(200,3000,.8,.1,saw=True),65.0); add(sweep(300,2600,.8,.06),65.4); HIT(66.2,.6,60); add(crack(.3),66.2,.3)
# wasp
add(whoosh(1.2,200,3000,.5),71.3,.25); add(sweep(80,200,1.5,.1),73.8); TICKS(77.0,79.0,.04)
add(hiss(3.0,1500,9000,lambda u:np.sin(np.pi*u)),79.4,.12)
add(hiss(2.8,300,3000,lambda u:np.sin(np.pi*u)**.5),81.5,.25)
add(hiss(5.8,2000,10000,lambda u:np.minimum(1,u*4)*np.minimum(1,(1-u)*6)),84.3,.22)
HIT(88.45,.6,44); add(crack(.25),88.45,.25)
# hd
W(97.3,.35); HIT(100.35,.55,52); add(crack(.2),100.35,.2); TICKS(105.6,107.0,.04)
add(hiss(4.9,1000,10000,lambda u:np.minimum(1,u*3)*np.minimum(1,(1-u)*4)),108.0,.3)
for k in range(10): add(tick(.02,7000),108.2+k*.45,.15)
# magnetar
mh=np.zeros(n); seg=(t>115)&(t<139); mh[seg]=(np.sin(2*np.pi*55*t[seg])+.5*np.sin(2*np.pi*110.5*t[seg]))*(.5+.5*np.sin(2*np.pi*1.2*t[seg]))
fx+=mh*.05*np.clip((t-115)/1.5,0,1)*np.clip((139-t)/1.0,0,1)
add(blip(1200,.08),118.3,.12); add(sweep(400,800,.6,.1),121.8); add(boom(40,.8,.25),122.5,.35)
TICKS(124.6,125.6,.05,5000,.04); HIT(125.6,.45,50)
for i in range(4): add(blip(900+i*350,.07),126.6+i*.5,.13)
HIT(128.4,.5,40)
for k in range(6): add(sweep(700,500,.35,.12,saw=True),129.6+k*.5)
add(hiss(1.6,2000,10000,lambda u:np.sin(np.pi*u)),137.2,.3); add(crack(.6),137.3,.25)
# black hole / outro
add(boom(28,6.0,2.5),139.2,.55); add(sweep(120,40,6,.12),139.2)
HIT(148.1,.55,46); add(ping(1760,.9,.25),148.15,.12)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4,.3),150.2+k*.07,.08)
add(ping(1318,.8,.2),151.9,.1)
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

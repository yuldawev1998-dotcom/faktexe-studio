import numpy as np, subprocess, wave
SR=44100
v,_=None,None
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","voice.wav","-af","highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,equalizer=f=3500:t=q:w=1:g=2","-ar",str(SR),"-ac","1","-f","f32le","voice.raw"],check=True)
vv=np.fromfile("voice.raw",dtype=np.float32).astype(np.float64)
CAP=[0.0,2.91,6.78,9.32,12.56,16.20,19.24,22.13,27.19,28.69,33.32,36.15,38.25,41.72,43.88,46.83,49.06,51.26,53.94,57.09]
E19=59.54; OUT0=E19+.25; D=OUT0+3.1
n=int(SR*D); t=np.arange(n)/SR; fx=np.zeros(n); rng=np.random.default_rng(3)
def add(sig,at,g=1.0):
    i=int(at*SR)
    if i>=n or i<0: return
    j=min(n,i+len(sig)); fx[i:j]+=g*sig[:j-i]
def tt(L): return np.arange(int(L*SR))/SR
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
def whoosh(L=.8,b=20): x=lp(rng.standard_normal(int(L*SR)),b); return x*np.sin(np.linspace(0,np.pi,len(x)))**2*2.5
def boom(f=45,L=1.4): x=tt(L); fr=f*(1+2.5*np.exp(-x/.025)); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-x/.45)
def ping(f=1320,L=.5): x=tt(L); return (np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2*f*x))*np.exp(-x/.12)
def beep(f=1800,L=.08): x=tt(L); return np.sin(2*np.pi*f*x)*np.minimum(1,np.minimum(x,L-x)/.005)
def click(f=5200,L=.015): x=tt(L); return (np.sin(2*np.pi*f*x)+.6*rng.standard_normal(len(x)))*np.exp(-x/.002)
def glitch(L=.2):
    m=int(L*SR); f=np.repeat(rng.uniform(150,1800,m//300+1),300)[:m]; return np.sign(np.sin(2*np.pi*f*np.arange(m)/SR))*.35*np.exp(-np.arange(m)/SR/.08)
# space rumble bed (very low)
bed=lp(rng.standard_normal(n),400)*8; bed*=np.minimum(1,t/1.5)*np.minimum(1,(D-t)/1.0); fx+=bed*.12
add(glitch(),0,.3); add(boom(48,1.6),0.05,.4)
for k in range(10): add(beep(1900 if k%2 else 1400,.07),0.3+k*.22,.10)   # telemetry beeps
for c in [CAP[1],CAP[3],CAP[4],CAP[6],CAP[12],CAP[14],CAP[18]]: add(whoosh(.9),c-.45,.45); add(glitch(.15),c-.05,.18)
add(boom(60,.9),CAP[1],.3); add(ping(880,.9),CAP[2],.18)
add(ping(660,1.2),CAP[4]+.6,.12); add(ping(990,1.2),CAP[4]+.7,.08)
for i in range(3): add(ping(1320+i*220,.4),CAP[5]+i*.75,.12)
add(whoosh(1.2,12),CAP[7]+.2,.35); add(boom(40,1.6),CAP[7]+.3,.35)
add(ping(1760,.6),CAP[9]-.2,.15)
for k in range(60): add(click(),CAP[10]-.2+k*.04,.08)
add(ping(880,.8),CAP[10]+2.3,.2); add(ping(1320,.5),CAP[11],.15)
for k in range(8): add(beep(1600,.06),CAP[12]+.6+k*.36,.08)
for k in range(5): add(beep(2100,.06),CAP[13]+k*.36,.08)
add(ping(1046,.6),CAP[13]+1.4,.15)
x=tt(1.8); add(lp(rng.standard_normal(len(x)),6)*(x/1.8)**2*1.2,CAP[14]-.2,.25)
for k in range(8): add(beep(900-k*60,.12),CAP[17]+.3+k*.16,.12)
add(boom(55,1.0),CAP[18]+.8,.4)
add(whoosh(.9,12),OUT0-.3,.4); add(glitch(.2),OUT0,.3); add(boom(48,1.8),OUT0+.15,.6)
for k,f in enumerate([880,1320,1760,2640]): add(ping(f,1.4),OUT0+.2+k*.07,.1)
def shutter():
    x=tt(.12); return (rng.standard_normal(len(x))*np.exp(-x/.01)+.5*np.sin(2*np.pi*240*x)*np.exp(-x/.03))
for at in [CAP[2]-.35,CAP[3]-.3,CAP[3]+1.2,CAP[4]+1.05,CAP[19]-.55]: add(shutter(),at,.35); add(ping(2400,.25),at+.05,.05)
vvv=np.zeros(n); vvv[:min(n,len(vv))]=vv[:n]
env=np.sqrt(lp(vvv**2,int(.05*SR))); env/= env.max()+1e-9; duck=1-.5*np.clip(env*4,0,1)
fx=np.convolve(fx,np.r_[1,np.zeros(int(.05*SR)),.3,np.zeros(int(.08*SR)),.15],'full')[:n]
mix=vvv+fx*duck*.85; mix/=np.max(np.abs(mix))*1.05
st=(np.stack([mix,mix],1)*32767).astype(np.int16)
w=wave.open("mix_raw.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","mix_raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-c:a","aac","-b:a","192k","mix.m4a"],check=True)
print(D)

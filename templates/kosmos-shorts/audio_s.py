import numpy as np, subprocess, wave, sys
SR=48000
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","/home/claude/kosmos/final/mix.m4a","-ac","2","-ar",str(SR),"-f","f32le","mix.raw"],check=True)
m=np.fromfile("mix.raw",dtype=np.float32).reshape(-1,2).astype(np.float64)
rng=np.random.default_rng(3)
def tt(L): return np.arange(int(L*SR))/SR
def lp(x,k):
    k=max(1,int(k)); c=np.cumsum(np.r_[np.zeros(k//2+1),x,np.zeros(k)]); y=(c[k:]-c[:-k])/k; return y[:len(x)]
def seg(a,b):
    return m[int(a*SR):int(b*SR)].copy()
def fade(x,fi=.04,fo=.06):
    n=len(x); a=np.ones(n); i=int(fi*SR); o=int(fo*SR); a[:i]=np.linspace(0,1,i); a[n-o:]=np.linspace(1,0,o); return x*a[:,None]
def hook(L=1.2):
    x=tt(L); f=45*(1+2.5*np.exp(-x/.03)); b=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x/.5)*.9
    n=rng.standard_normal(len(x)); w=lp(n,6)-lp(n,60); w*=np.exp(-x/.25)*1.2
    r=np.sin(2*np.pi*55*x)*.25*np.minimum(1,x/.2)
    s=b+w*.6+r; return np.stack([s,s],1)*.5
CFG={1:(114.55,138.65),2:(44.5,68.45),3:(93.45,112.95)}
sid=int(sys.argv[1]); g0,g1=CFG[sid]
parts=[hook(1.2),fade(seg(g0,g1)),fade(seg(150.0,153.5)),np.zeros((int(.25*SR),2))]
y=np.concatenate(parts); y/=max(1e-9,np.abs(y).max())*1.05
w=wave.open(f"a{sid}.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"a{sid}.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","48000","-c:a","aac","-b:a","192k",f"a{sid}.m4a"],check=True)
print(sid,len(y)/SR)

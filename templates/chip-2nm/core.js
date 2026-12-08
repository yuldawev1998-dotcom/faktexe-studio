/* ================= core ================= */
const W=1080,H=1920;const cv=document.getElementById('c');let ctx=cv.getContext('2d');
const CYAN='#22e3ff',AMBER='#ffb020',RED='#ff4d5e',MUTE='#8fa3b6';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,prog=(t,a,b)=>clamp((t-a)/(b-a));
const eo=x=>1-Math.pow(1-x,3),eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,ss=x=>x*x*(3-2*x);
const back=x=>{const c1=1.7,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const rnd=s=>{let v=Math.sin(s*12.9898+78.233)*43758.5453;return v-Math.floor(v)};
const TAU=Math.PI*2;
function mk(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c;}
function pw(t,K){if(t<=K[0][0])return K[0][1];for(let i=1;i<K.length;i++){if(t<=K[i][0]){const p=(t-K[i-1][0])/(K[i][0]-K[i-1][0]);return lerp(K[i-1][1],K[i][1],p);}}return K[K.length-1][1];}
function vis(t,a,b,fi=.25,fo=.25){return clamp(prog(t,a-fi,a))*(1-clamp(prog(t,b,b+fo)));}
const FD='file:///home/claude/export/fonts/';
async function loadFonts(){const L=[];for(const w of[500,600,700,800,900])L.push(new FontFace('MX',`url(${FD}fontsource-montserrat-5.3.0/files/montserrat-latin-${w}-normal.woff2)`,{weight:String(w)}));
  for(const w of[500,700,800])L.push(new FontFace('JB',`url(${FD}fontsource-jetbrains-mono-5.3.0/files/jetbrains-mono-latin-${w}-normal.woff2)`,{weight:String(w)}));
  for(const f of L){await f.load();document.fonts.add(f);}}
function txt(s,x,y,o={}){if((o.a??1)<=0)return;ctx.save();ctx.font=o.f||'800 40px MX';ctx.textAlign=o.al||'left';ctx.textBaseline=o.bl||'alphabetic';ctx.globalAlpha*=(o.a??1);
  if(o.ls)ctx.letterSpacing=o.ls+'px';if(o.glow){ctx.shadowColor=o.glow;ctx.shadowBlur=o.gb||20;}
  if(o.st){ctx.lineWidth=o.st;ctx.lineJoin='round';ctx.strokeStyle=o.sc||'rgba(0,0,0,.8)';ctx.strokeText(s,x,y);}
  ctx.fillStyle=o.c||'#fff';ctx.fillText(s,x,y);ctx.restore();}
function tw(s,f,ls=0){ctx.save();ctx.font=f;if(ls)ctx.letterSpacing=ls+'px';const w=ctx.measureText(s).width;ctx.restore();return w;}
function typed(s,p){return s.slice(0,Math.round(s.length*clamp(p)));}
function rrect(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();}
const fmtN=n=>Math.round(n).toLocaleString('en').replace(/,/g,' ');

/* ================= HUD primitives ================= */
function panel(x,y,w,h,a=1,acc=CYAN){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;
  ctx.fillStyle='rgba(3,9,16,.80)';ctx.fillRect(x,y,w,h);
  ctx.strokeStyle='rgba(140,210,235,.20)';ctx.lineWidth=1.5;ctx.strokeRect(x+.75,y+.75,w-1.5,h-1.5);
  ctx.strokeStyle=acc;ctx.lineWidth=3;const L=20;
  for(const[px,py,sx,sy]of[[x,y,1,1],[x+w,y,-1,1],[x,y+h,1,-1],[x+w,y+h,-1,-1]]){ctx.beginPath();ctx.moveTo(px,py+sy*L);ctx.lineTo(px,py);ctx.lineTo(px+sx*L,py);ctx.stroke();}
  ctx.restore();}
function phead(s,x,y,a=1,c=CYAN,al='left'){txt(s,x,y,{f:'700 21px JB',c,a,ls:2.5,al});}
function reticle(x,y,r,a,c=CYAN,spin=0){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;ctx.translate(x,y);ctx.rotate(spin);ctx.strokeStyle=c;ctx.lineWidth=2.5;ctx.shadowColor=c;ctx.shadowBlur=10;
  const L=r*.45;for(const[sx,sy]of[[1,1],[-1,1],[1,-1],[-1,-1]]){ctx.beginPath();ctx.moveTo(sx*r,sy*(r-L));ctx.lineTo(sx*r,sy*r);ctx.lineTo(sx*(r-L),sy*r);ctx.stroke();}
  ctx.fillStyle=c;ctx.beginPath();ctx.arc(0,0,3.5,0,TAU);ctx.fill();ctx.restore();}
function leader(x,y,ex,ey,l1,l2,p,c=CYAN,side=1){if(p<=0)return;const a=eo(clamp(p*2)),b=eo(prog(p,.3,1));ctx.save();ctx.strokeStyle=c;ctx.lineWidth=2;ctx.shadowColor='rgba(0,0,0,.8)';ctx.shadowBlur=6;
  ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(lerp(x,ex,a),lerp(y,ey,a));if(a>=1)ctx.lineTo(ex+side*170*b,ey);ctx.stroke();
  ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,4,0,TAU);ctx.fill();ctx.restore();
  const al=side>0?'left':'right';txt(typed(l1,b),ex+side*4,ey-12,{f:'800 25px MX',al,st:5,sc:'rgba(0,0,0,.65)'});
  if(l2)txt(typed(l2,prog(p,.5,1)),ex+side*4,ey+30,{f:'500 20px JB',c,al,st:4,sc:'rgba(0,0,0,.65)'});}
function chem(parts,x,y,sz,c='#fff',a=1,al='center'){ // parts: [text, sub?]
  ctx.save();ctx.globalAlpha*=a;const F=`800 ${sz}px MX`,Fs=`700 ${Math.round(sz*.58)}px MX`;let wsum=0;
  for(const p of parts){ctx.font=p[1]?Fs:F;wsum+=ctx.measureText(p[0]).width+(p[2]||0);}
  let cx=al==='center'?x-wsum/2:x;ctx.fillStyle=c;ctx.shadowColor='rgba(34,227,255,.35)';ctx.shadowBlur=14;
  for(const p of parts){ctx.font=p[1]?Fs:F;ctx.fillText(p[0],cx,y+(p[1]?sz*.22:0));cx+=ctx.measureText(p[0]).width+(p[2]||0);}ctx.restore();}

function captions(t){
  let idx=-1;for(let i=0;i<CAP.length;i++){const end=i<CAP.length-1?Math.min(CAP[i+1][0]-.04,CAP[i][1]+.55):CAP[i][1]+.3;if(t>=CAP[i][0]-.06&&t<end)idx=i;}
  if(idx<0)return;const[a,b,s]=CAP[idx];const words=s.split(' ');ctx.save();ctx.font='800 58px MX';
  const lines=[];let cur=[];for(const w of words){const test=[...cur,w].join(' ');if(ctx.measureText(test).width>920&&cur.length){lines.push(cur);cur=[w];}else cur.push(w);}lines.push(cur);
  const total=s.replace(/ /g,'').length;let acc=0;const lh=74,y0=1575-(lines.length-1)*lh/2;const pin=eo(prog(t,a-.06,a+.14));
  lines.forEach((ln,li)=>{const lw=ctx.measureText(ln.join(' ')).width;let x=540-lw/2;const y=y0+li*lh+(1-pin)*26;
    ln.forEach(w=>{const ws=a+(b-a)*acc/total;acc+=w.length;const we=a+(b-a)*acc/total;const on=t>=ws,act=t>=ws&&t<we+.08;
      const sc=act?1+.035*Math.sin(Math.PI*clamp((t-ws)/Math.max(.12,we-ws))):1;const ww=ctx.measureText(w).width;
      ctx.save();ctx.translate(x+ww/2,y);ctx.scale(sc,sc);ctx.globalAlpha=pin*(on?1:.45);ctx.lineWidth=11;ctx.lineJoin='round';ctx.strokeStyle='rgba(0,0,0,.86)';ctx.textAlign='center';ctx.strokeText(w,0,0);
      ctx.fillStyle=KEY.test(w)?AMBER:(act?CYAN:'#eef3f8');ctx.fillText(w,0,0);ctx.restore();x+=ww+ctx.measureText(' ').width+3;});});
  ctx.restore();}

/* ================= global HUD / outro ================= */
function brand(t,a){if(a<=0)return;ctx.save();ctx.globalAlpha=a;txt('Fakt',62,128,{f:'800 38px MX'});txt('.exe',62+tw('Fakt','800 38px MX'),128,{f:'800 38px MX',c:CYAN});
  if(Math.floor(t*2)%2===0){ctx.fillStyle=CYAN;ctx.fillRect(62+tw('Fakt.exe','800 38px MX')+6,98,16,34);}
  txt(BR1,W-62,112,{f:'700 22px JB',c:AMBER,al:'right',ls:1.5});txt(BR2,W-62,142,{f:'500 19px JB',c:MUTE,al:'right',ls:1});ctx.restore();}
function corners(a){if(a<=0)return;ctx.save();ctx.globalAlpha=a;ctx.strokeStyle='rgba(34,227,255,.5)';ctx.lineWidth=3;const m=40,L=64;
  for(const[x,y,sx,sy]of[[m,m+150,1,1],[W-m,m+150,-1,1],[m,H-m-230,1,-1],[W-m,H-m-230,-1,-1]]){ctx.beginPath();ctx.moveTo(x,y+sy*L);ctx.lineTo(x,y);ctx.lineTo(x+sx*L,y);ctx.stroke();}ctx.restore();}
function camTag(t,s,T,a){if(a<=0)return;const C=CAM[s.cam];if(!C)return;ctx.save();ctx.globalAlpha=a;
  if(Math.floor(t*2.2)%2===0){ctx.fillStyle=RED;ctx.shadowColor=RED;ctx.shadowBlur=10;ctx.beginPath();ctx.arc(74,214,8,0,TAU);ctx.fill();ctx.shadowBlur=0;}
  txt('REC',92,222,{f:'800 22px JB',c:'#fff'});txt(C.tag,152,222,{f:'600 21px JB',c:'#dbe6ef',ls:1,st:4,sc:'rgba(0,0,0,.5)'});
  if(!C.rt){const s2=(T>=0?'+':'−')+Math.abs(T).toFixed(2).padStart(6,'0');txt('T '+s2+' ms',W-62,226,{f:'800 40px JB',c:'#fff',al:'right',st:5,sc:'rgba(0,0,0,.55)'});txt('ZARBADAN BERI',W-62,258,{f:'600 16px JB',c:MUTE,al:'right',ls:2,st:3});}
  else{txt('0.27× SEKIN',W-62,222,{f:'800 26px JB',c:'#fff',al:'right',st:4});}
  ctx.restore();}
function outro(t){const t0=OUT0;const k=prog(t,t0,t0+.55);if(k<=0)return;
  ctx.save();ctx.fillStyle=`rgba(2,4,8,${.9*eo(k)})`;ctx.fillRect(0,0,W,H);
  const a=eo(prog(t,t0+.25,t0+.95));ctx.translate(540,840);ctx.globalAlpha=a;
  for(let i=0;i<60;i++){ctx.save();ctx.rotate(i*TAU/60+t*.3);ctx.fillStyle=i%5?'rgba(34,227,255,.35)':CYAN;ctx.fillRect(-2,-300,4,i%5?16:30);ctx.restore();}
  ctx.beginPath();ctx.arc(0,0,250,-Math.PI/2,-Math.PI/2+TAU*eo(prog(t,t0+.25,t0+1.45)));ctx.strokeStyle=CYAN;ctx.lineWidth=6;ctx.shadowColor=CYAN;ctx.shadowBlur=30;ctx.stroke();ctx.shadowBlur=0;
  const ls=back(clamp(prog(t,t0+.35,t0+.95)));ctx.save();ctx.scale(ls,ls);ctx.font='900 230px MX';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#fff';ctx.fillText('F',-40,10);
  if(Math.floor(t*2.4)%2===0||t<t0+1.05){ctx.fillStyle=CYAN;ctx.shadowColor=CYAN;ctx.shadowBlur=30;ctx.fillRect(48,-70,62,150);}ctx.restore();ctx.restore();
  const b=eo(prog(t,t0+.65,t0+1.25));const fw=tw('Fakt.exe','900 92px MX');ctx.save();ctx.globalAlpha=b;txt('Fakt',540-fw/2,1250+(1-b)*30,{f:'900 92px MX'});txt('.exe',540-fw/2+tw('Fakt','900 92px MX'),1250+(1-b)*30,{f:'900 92px MX',c:CYAN});ctx.restore();
  const c=eo(prog(t,t0+1.05,t0+1.55));ctx.save();ctx.globalAlpha=c;rrect(290,1330,500,104,52);ctx.fillStyle=CYAN;ctx.shadowColor=CYAN;ctx.shadowBlur=30*(1+Math.sin(t*6))/2;ctx.fill();ctx.shadowBlur=0;
  txt("OBUNA BO'LING",540,1398,{f:'900 44px MX',c:'#031018',al:'center'});txt('@faktexe_uz',540,1510,{f:'700 38px JB',c:'#cfe3f2',al:'center'});
  const d=eo(prog(t,OUTD,OUTD+.5));txt('Har kuni — yangi fakt',540,1572,{f:'700 36px MX',c:d>0?'#fff':'#8ea4b8',al:'center',a:Math.max(.55,d)});ctx.restore();
  if(t>DUR-.45){ctx.fillStyle=`rgba(0,0,0,${prog(t,DUR-.45,DUR-.05)})`;ctx.fillRect(0,0,W,H);}}


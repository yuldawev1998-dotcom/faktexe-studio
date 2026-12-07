const W=1080,H=1920;
const cv=document.getElementById("c");let ctx=cv.getContext("2d");
const CYAN='#22e3ff',AMBER='#ffb020',BG0='#05070b';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t;
const prog=(t,a,b)=>clamp((t-a)/(b-a));
const eo=x=>1-Math.pow(1-x,3),ei=x=>x*x*x,eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const back=x=>{const c1=1.7,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const rnd=s=>{let v=Math.sin(s*12.9898+78.233)*43758.5453;return v-Math.floor(v)};
const TAU=Math.PI*2, S=3; // sprite scale
function mk(w,h){const c=document.createElement('canvas');c.width=Math.ceil(w);c.height=Math.ceil(h);return c;}

/* ================= fonts ================= */
const FD='file:///home/claude/export/fonts/';
async function loadFonts(){
  const L=[];
  for(const w of [500,600,700,800,900]) L.push(new FontFace('MX',`url(${FD}fontsource-montserrat-5.3.0/files/montserrat-latin-${w}-normal.woff2)`,{weight:String(w)}));
  for(const w of [500,700,800]) L.push(new FontFace('JB',`url(${FD}fontsource-jetbrains-mono-5.3.0/files/jetbrains-mono-latin-${w}-normal.woff2)`,{weight:String(w)}));
  for(const f of L){await f.load();document.fonts.add(f);}
}

/* ================= HUD helpers ================= */
function txt(s,x,y,o={}){
  ctx.save();ctx.font=o.f||'800 40px MX';ctx.textAlign=o.al||'left';ctx.textBaseline=o.bl||'alphabetic';ctx.globalAlpha*=(o.a??1);
  if(o.glow){ctx.shadowColor=o.glow;ctx.shadowBlur=o.gb||24;}
  ctx.fillStyle=o.c||'#fff';
  if(o.ls){ctx.letterSpacing=o.ls+'px';}
  ctx.fillText(s,x,y);ctx.restore();
}
function typed(s,p){return s.slice(0,Math.floor(s.length*clamp(p)));}
function label(wx,wy,l1,l2,p,side=1,dy=-120,len=170){
  if(p<=0)return;const [x,y]=w2s(wx,wy);
  {ctx.save();ctx.font='800 34px MX';const tw=Math.max(ctx.measureText(l1).width,ctx.measureText(l2||'').width*0.75)+60;ctx.restore();
   if(side>0&&x+60+tw>W-30)side=-1;else if(side<0&&x-60-tw<30)side=1;}const a=eo(clamp(p*2.2)),b=eo(prog(p,.25,1));
  ctx.save();ctx.strokeStyle=CYAN;ctx.fillStyle=CYAN;ctx.lineWidth=2.5;ctx.shadowColor=CYAN;ctx.shadowBlur=12;
  ctx.beginPath();ctx.arc(x,y,9*a,0,TAU);ctx.stroke();ctx.beginPath();ctx.arc(x,y,3.5*a,0,TAU);ctx.fill();
  const ex=x+side*60,ey=y+dy;const fx=ex+side*len;
  ctx.beginPath();ctx.moveTo(x+side*9,y+(dy<0?-9:9)*.7);ctx.lineTo(lerp(x,ex,a),lerp(y,ey,a));if(a>=1)ctx.lineTo(lerp(ex,fx,b),ey);ctx.stroke();ctx.restore();
  const tx=side>0?ex+8:fx;
  txt(typed(l1,b),side>0?ex+6:ex-6,ey-14,{f:'800 34px MX',al:side>0?'left':'right',glow:'rgba(0,0,0,.9)',gb:14});
  if(l2)txt(typed(l2,prog(p,.45,1)),side>0?ex+6:ex-6,ey+36,{f:'700 24px JB',c:CYAN,al:side>0?'left':'right',glow:'rgba(0,0,0,.9)',gb:10});
}
function corners(a){
  if(a<=0)return;ctx.save();ctx.globalAlpha=a;ctx.strokeStyle='rgba(34,227,255,.55)';ctx.lineWidth=3;const m=46,L=70;
  for(const[x,y,sx,sy]of[[m,m+120,1,1],[W-m,m+120,-1,1],[m,H-m-260,1,-1],[W-m,H-m-260,-1,-1]]){ctx.beginPath();ctx.moveTo(x,y+sy*L);ctx.lineTo(x,y);ctx.lineTo(x+sx*L,y);ctx.stroke();}
  ctx.restore();
}
function rrect(x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();}

/* ================= captions ================= */

function captions(t){
  let idx=-1;for(let i=0;i<CAP.length;i++){const end=i<CAP.length-1?Math.min(CAP[i+1][0]-.04,CAP[i][1]+.6):CAP[i][1]+.5;if(t>=CAP[i][0]-.06&&t<end)idx=i;}
  if(idx<0)return;const [a,b,s]=CAP[idx];const words=s.split(' ');
  ctx.save();ctx.font='800 58px MX';
  const lines=[];let cur=[];for(const w of words){const test=[...cur,w].join(' ');if(ctx.measureText(test).width>900&&cur.length){lines.push(cur);cur=[w];}else cur.push(w);}lines.push(cur);
  const total=s.replace(/ /g,'').length;let acc=0;const lh=74,y0=1560-(lines.length-1)*lh/2;
  const pin=eo(prog(t,a-.06,a+.14));
  lines.forEach((ln,li)=>{const lw=ctx.measureText(ln.join(' ')).width;let x=540-lw/2;const y=y0+li*lh+(1-pin)*30;
    ln.forEach(w=>{const ws=a+(b-a)*acc/total;acc+=w.length;const we=a+(b-a)*acc/total;
      const on=t>=ws, act=t>=ws&&t<we+.08, sc=act?1+.08*Math.sin(Math.PI*clamp((t-ws)/Math.max(.12,we-ws))):1;
      const ww=ctx.measureText(w).width;
      ctx.save();ctx.translate(x+ww/2,y);ctx.scale(sc,sc);ctx.globalAlpha=pin*(on?1:.42);
      ctx.lineWidth=12;ctx.lineJoin='round';ctx.strokeStyle='rgba(0,0,0,.85)';ctx.textAlign='center';ctx.strokeText(w,0,0);
      ctx.fillStyle=KEY.test(w)?AMBER:(act?'#ffffff':'#e8eef5');if(act&&!KEY.test(w))ctx.fillStyle=CYAN;
      ctx.fillText(w,0,0);ctx.restore();
      x+=ww+ctx.measureText(' ').width;});
  });
  ctx.restore();
}

function glitch(k){
  if(k<=0)return;for(let i=0;i<10;i++){const y=rnd(i*13+Math.floor(k*40))*H,h=10+rnd(i*7)*70,dx=(rnd(i*3+k*9)-.5)*120*k;
    ctx.drawImage(cv,0,y,W,h,dx,y,W,h);}
  ctx.save();ctx.globalCompositeOperation='lighter';ctx.globalAlpha=.25*k;ctx.drawImage(cv,8*k,0);ctx.restore();
}

function ctxW(s,f){ctx.save();ctx.font=f;const w=ctx.measureText(s).width;ctx.restore();return w;}
/* ================= outro ================= */
function outro(t){
  t=t-(window.OUT0||35.95)+35.95;
  const k=prog(t,35.95,36.6);if(k<=0)return;
  ctx.save();ctx.fillStyle=`rgba(3,5,9,${.88*eo(k)})`;ctx.fillRect(0,0,W,H);
  const a=eo(prog(t,36.2,36.9));
  // ring
  ctx.translate(540,840);ctx.globalAlpha=a;
  for(let i=0;i<60;i++){ctx.save();ctx.rotate(i*TAU/60+t*.3);ctx.fillStyle=i%5?'rgba(34,227,255,.35)':CYAN;ctx.fillRect(-2,-300,4,i%5?16:30);ctx.restore();}
  ctx.beginPath();ctx.arc(0,0,250,-Math.PI/2,-Math.PI/2+TAU*eo(prog(t,36.2,37.4)));ctx.strokeStyle=CYAN;ctx.lineWidth=6;ctx.shadowColor=CYAN;ctx.shadowBlur=30;ctx.stroke();ctx.shadowBlur=0;
  // logo mark F▮
  const ls=back(clamp(prog(t,36.3,36.9)));ctx.save();ctx.scale(ls,ls);
  ctx.font='900 230px MX';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#fff';ctx.fillText('F',-40,10);
  if(Math.floor(t*2.4)%2===0||t<37){ctx.fillStyle=CYAN;ctx.shadowColor=CYAN;ctx.shadowBlur=30;ctx.fillRect(48,-70,62,150);}ctx.restore();
  ctx.restore();
  const b=eo(prog(t,36.6,37.2));ctx.save();ctx.globalAlpha=b;
  const fw=ctxW('Fakt.exe','900 92px MX');txt('Fakt',540-fw/2,1250+(1-b)*30,{f:'900 92px MX'});txt('.exe',540-fw/2+ctxW('Fakt','900 92px MX'),1250+(1-b)*30,{f:'900 92px MX',c:CYAN});
  ctx.restore();
  const c=eo(prog(t,37.0,37.5));ctx.save();ctx.globalAlpha=c;
  rrect(290,1330,500,104,52);ctx.fillStyle=CYAN;ctx.shadowColor=CYAN;ctx.shadowBlur=30*(1+Math.sin(t*6))/2;ctx.fill();ctx.shadowBlur=0;
  txt("OBUNA BO'LING",540,1398,{f:'900 44px MX',c:'#031018',al:'center'});
  txt('@faktexe_uz',540,1510,{f:'700 38px JB',c:'#cfe3f2',al:'center'});
  txt('Har kuni — yangi fakt',540,1572,{f:'600 32px MX',c:'#8ea4b8',al:'center'});
  ctx.restore();
  if(t>38.6){ctx.fillStyle=`rgba(0,0,0,${prog(t,38.6,39)})`;ctx.fillRect(0,0,W,H);}
}
/* ===== core (16:9) ===== */
const W=1080,H=1920;const cv=document.getElementById('c');let ctx=cv.getContext('2d');
const CYAN='#22e3ff',AMBER='#ffb020',RED='#ff4d5e',MUTE='#8fa3b6',GREEN='#3dffa8',VIOLET='#9b7bff',ORANGE='#ff7a1a',PINK='#ff5fd2';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,prog=(t,a,b)=>clamp((t-a)/(b-a));
const eo=x=>1-Math.pow(1-x,3),eio=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,ss=x=>x*x*(3-2*x);
const back=x=>{const c1=1.7,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
const rnd=s=>{let v=Math.sin(s*12.9898+78.233)*43758.5453;return v-Math.floor(v)};
const TAU=Math.PI*2;
function mk(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c;}
function vis(t,a,b,fi=.3,fo=.3){return clamp(prog(t,a-fi,a))*(1-clamp(prog(t,b,b+fo)));}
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
function panel(x,y,w,h,a=1,acc=CYAN){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;
  ctx.fillStyle='rgba(4,8,16,.78)';ctx.fillRect(x,y,w,h);ctx.strokeStyle='rgba(140,210,235,.18)';ctx.lineWidth=1.5;ctx.strokeRect(x+.75,y+.75,w-1.5,h-1.5);
  ctx.strokeStyle=acc;ctx.lineWidth=3;const L=18;for(const[px,py,sx,sy]of[[x,y,1,1],[x+w,y,-1,1],[x,y+h,1,-1],[x+w,y+h,-1,-1]]){ctx.beginPath();ctx.moveTo(px,py+sy*L);ctx.lineTo(px,py);ctx.lineTo(px+sx*L,py);ctx.stroke();}ctx.restore();}
function phead(s,x,y,a=1,c=CYAN,al='left'){txt(s,x,y,{f:'700 20px JB',c,a,ls:2.5,al});}
function tagChip(s,x,y,a,c=CYAN,al='center'){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;ctx.font='700 21px JB';ctx.letterSpacing='3px';const w=ctx.measureText(s).width+40;const x0=al==='center'?x-w/2:(al==='right'?x-w:x);
  rrect(x0,y-33,w,46,23);ctx.fillStyle='rgba(6,8,16,.78)';ctx.fill();ctx.strokeStyle=c;ctx.lineWidth=2;ctx.stroke();ctx.fillStyle=c;ctx.textAlign='left';ctx.fillText(s,x0+20,y-3);ctx.restore();}
function kinetic(s,x,y,sz,t0,t,c='#fff',stagger=.035,al='center'){ctx.save();ctx.font=`900 ${sz}px MX`;const w=ctx.measureText(s).width;let cx=al==='center'?x-w/2:x;
  for(let i=0;i<s.length;i++){const ch=s[i];const cw=ctx.measureText(ch).width;const p=eo(prog(t,t0+i*stagger,t0+i*stagger+.35));if(p>0){ctx.save();ctx.globalAlpha*=p;ctx.translate(cx,y+(1-p)*sz*.5);ctx.lineWidth=sz/14;ctx.strokeStyle='rgba(0,0,0,.5)';ctx.strokeText(ch,0,0);ctx.fillStyle=c;ctx.fillText(ch,0,0);ctx.restore();}cx+=cw;}ctx.restore();}
function bigNum(s,x,y,sz,c='#fff',a=1,glow,al='center'){txt(s,x,y,{f:`900 ${sz}px MX`,al,c,a,glow,gb:40,st:Math.round(sz/14),sc:'rgba(0,0,0,.55)'});}
function glow(x,y,r,c,a=1){if(a<=0||r<=0)return;ctx.save();ctx.globalCompositeOperation='lighter';const g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${c},${a})`);g.addColorStop(.35,`rgba(${c},${a*.35})`);g.addColorStop(1,`rgba(${c},0)`);ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2);ctx.restore();}
function arrow(x1,y1,x2,y2,c,w=6,a=1,head=22){if(a<=0)return;const ang=Math.atan2(y2-y1,x2-x1);ctx.save();ctx.globalAlpha*=a;ctx.strokeStyle=c;ctx.fillStyle=c;ctx.lineWidth=w;ctx.lineCap='round';ctx.shadowColor=c;ctx.shadowBlur=14;
  ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2-Math.cos(ang)*head*.6,y2-Math.sin(ang)*head*.6);ctx.stroke();ctx.translate(x2,y2);ctx.rotate(ang);ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-head,-head*.55);ctx.lineTo(-head,head*.55);ctx.closePath();ctx.fill();ctx.restore();}

/* captions with per-word timings: CAPS=[[start,end,[[word,s,e],...]],...] */
function captions(t){
  let idx=-1;for(let i=0;i<CAPS.length;i++){const end=i<CAPS.length-1?Math.min(CAPS[i+1][0]-.03,CAPS[i][1]+.6):CAPS[i][1]+.5;if(t>=CAPS[i][0]-.08&&t<end)idx=i;}
  if(idx<0)return;const[a,b,ws]=CAPS[idx];ctx.save();ctx.font='800 58px MX';const sp=ctx.measureText(' ').width+3;
  const lines=[];let cur=[],cw=0;for(const w of ws){const ww=ctx.measureText(w[0]).width;if(cw+ww>940&&cur.length){lines.push(cur);cur=[w];cw=ww+sp;}else{cur.push(w);cw+=ww+sp;}}lines.push(cur);
  const lh=74,y0=1640-(lines.length-1)*lh/2;const pin=eo(prog(t,a-.08,a+.12));
  lines.forEach((ln,li)=>{const lw=ln.reduce((s,w)=>s+ctx.measureText(w[0]).width+sp,0)-sp;let x=540-lw/2;const y=y0+li*lh+(1-pin)*20;
    ln.forEach(w=>{const ww=ctx.measureText(w[0]).width;const on=t>=w[1]-.03,act=t>=w[1]-.03&&t<w[2]+.06;const sc=act?1+.04*Math.sin(Math.PI*clamp((t-w[1])/Math.max(.15,w[2]-w[1]))):1;
      ctx.save();ctx.translate(x+ww/2,y);ctx.scale(sc,sc);ctx.globalAlpha=pin*(on?1:.5);ctx.lineWidth=12;ctx.lineJoin='round';ctx.strokeStyle='rgba(0,0,0,.88)';ctx.textAlign='center';ctx.strokeText(w[0],0,0);
      ctx.fillStyle=KEY.test(w[0])?AMBER:(act?CYAN:'#eef3f8');ctx.fillText(w[0],0,0);ctx.restore();x+=ww+sp;});});
  ctx.restore();}
function brand(t,a){if(a<=0)return;ctx.save();ctx.globalAlpha=a;txt('Fakt',62,128,{f:'800 38px MX'});txt('.exe',62+tw('Fakt','800 38px MX'),128,{f:'800 38px MX',c:CYAN});
  if(Math.floor(t*2)%2===0){ctx.fillStyle=CYAN;ctx.fillRect(62+tw('Fakt.exe','800 38px MX')+6,98,16,34);}ctx.restore();}

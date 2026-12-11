
/* ===== assets ===== */
const IMG={};const SRC='../src/';
function loadImg(k,f){return new Promise(r=>{const i=new Image();i.onload=()=>{IMG[k]=i;r();};i.onerror=()=>r();i.src=SRC+f;});}
function cover(im,o={}){if(!im)return;const z=o.z||1;const iw=im.width,ih=im.height;const s=Math.max(W/iw,H/ih)*z;
  const fx=o.fx??.5,fy=o.fy??.5;ctx.save();if(o.filter)ctx.filter=o.filter;ctx.globalAlpha*=(o.a??1);
  let x=W/2-fx*iw*s,y=H/2-fy*ih*s;x=Math.min(0,Math.max(W-iw*s,x));y=Math.min(0,Math.max(H-ih*s,y));
  ctx.drawImage(im,x,y,iw*s,ih*s);ctx.restore();return{x,y,s};}
function zoomBlur(t0,amt){if(amt<=0)return;const c=SP.Z;const g=c.getContext('2d');g.clearRect(0,0,W,H);g.drawImage(cv,0,0);
  ctx.save();ctx.globalCompositeOperation='lighter';for(let i=1;i<=6;i++){const s=1+amt*i*.045;ctx.globalAlpha=.12;ctx.drawImage(c,540-540*s,960-960*s,W*s,H*s);}ctx.restore();}
function darkBg(t,c0='#1a0f12',c1='#050407'){const g=ctx.createRadialGradient(540,820,60,540,960,1300);g.addColorStop(0,c0);g.addColorStop(1,c1);ctx.fillStyle=g;ctx.fillRect(0,0,W,H);}
function gridBg(a=.05,step=54,ox=0,oy=0,c='34,227,255'){ctx.save();ctx.strokeStyle=`rgba(${c},${a})`;ctx.lineWidth=1;ctx.beginPath();for(let x=(((ox%step)+step)%step);x<=W;x+=step){ctx.moveTo(x+.5,0);ctx.lineTo(x+.5,H);}for(let y=(((oy%step)+step)%step);y<=H;y+=step){ctx.moveTo(0,y+.5);ctx.lineTo(W,y+.5);}ctx.stroke();ctx.restore();}
function motes(t,n=60,a=.5,c='255,190,120'){ctx.save();ctx.globalCompositeOperation='lighter';for(let i=0;i<n;i++){const x=(rnd(i)*W+t*(10+rnd(i+3)*30))%W,y=(rnd(i+7)*H-t*(15+rnd(i+9)*40)+H*4)%H,r=1+rnd(i+11)*2.6,al=a*(.3+.7*Math.abs(Math.sin(t*.8+i)));const g=ctx.createRadialGradient(x,y,0,x,y,r*5);g.addColorStop(0,`rgba(${c},${al})`);g.addColorStop(1,`rgba(${c},0)`);ctx.fillStyle=g;ctx.fillRect(x-r*5,y-r*5,r*10,r*10);}ctx.restore();}
function scanSweep(t,a,b,c='34,227,255'){const p=prog(t,a,b);if(p<=0||p>=1)return;const y=lerp(-80,H+80,eio(p));const g=ctx.createLinearGradient(0,y-90,0,y);g.addColorStop(0,`rgba(${c},0)`);g.addColorStop(1,`rgba(${c},.18)`);ctx.fillStyle=g;ctx.fillRect(0,y-90,W,90);ctx.fillStyle=`rgba(${c},.55)`;ctx.fillRect(0,y,W,2);}
function bigNum(s,x,y,sz,c='#fff',a=1,glow){txt(s,x,y,{f:`900 ${sz}px MX`,al:'center',c,a,glow,gb:40,st:Math.round(sz/14),sc:'rgba(0,0,0,.55)'});}
function tagChip(s,x,y,a,c=CYAN,al='center'){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;ctx.font='700 22px JB';ctx.letterSpacing='3px';const w=ctx.measureText(s).width+40;const x0=al==='center'?x-w/2:x;
  rrect(x0,y-34,w,48,24);ctx.fillStyle='rgba(10,8,12,.78)';ctx.fill();ctx.strokeStyle=c;ctx.lineWidth=2;ctx.stroke();ctx.fillStyle=c;ctx.textAlign='left';ctx.fillText(s,x0+20,y-2);ctx.restore();}
function kinetic(s,x,y,sz,t0,t,c='#fff',stagger=.035){ctx.save();ctx.font=`900 ${sz}px MX`;const w=ctx.measureText(s).width;let cx=x-w/2;
  for(let i=0;i<s.length;i++){const ch=s[i];const cw=ctx.measureText(ch).width;const p=eo(prog(t,t0+i*stagger,t0+i*stagger+.35));if(p>0){ctx.save();ctx.globalAlpha*=p;ctx.translate(cx,y+(1-p)*sz*.5);ctx.lineWidth=sz/14;ctx.strokeStyle='rgba(0,0,0,.5)';ctx.strokeText(ch,0,0);ctx.fillStyle=c;ctx.fillText(ch,0,0);ctx.restore();}cx+=cw;}ctx.restore();}
function glow(x,y,r,c,a=1){if(a<=0)return;ctx.save();ctx.globalCompositeOperation='lighter';const g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,`rgba(${c},${a})`);g.addColorStop(.35,`rgba(${c},${a*.35})`);g.addColorStop(1,`rgba(${c},0)`);ctx.fillStyle=g;ctx.fillRect(x-r,y-r,r*2,r*2);ctx.restore();}
const fmtT=v=>fmtN(v)+' °C';
function arrow(x1,y1,x2,y2,c,w=6,a=1,head=22){if(a<=0)return;const ang=Math.atan2(y2-y1,x2-x1);ctx.save();ctx.globalAlpha*=a;ctx.strokeStyle=c;ctx.fillStyle=c;ctx.lineWidth=w;ctx.lineCap='round';ctx.shadowColor=c;ctx.shadowBlur=14;
  ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2-Math.cos(ang)*head*.6,y2-Math.sin(ang)*head*.6);ctx.stroke();ctx.translate(x2,y2);ctx.rotate(ang);ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-head,-head*.55);ctx.lineTo(-head,head*.55);ctx.closePath();ctx.fill();ctx.restore();}
function thermo(x,y,h,v,a,c=ORANGE,label=''){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;rrect(x-22,y-h,44,h,22);ctx.fillStyle='rgba(255,255,255,.07)';ctx.fill();ctx.strokeStyle='rgba(255,255,255,.5)';ctx.lineWidth=3;ctx.stroke();
  ctx.beginPath();ctx.arc(x,y+18,38,0,TAU);ctx.fillStyle=c;ctx.shadowColor=c;ctx.shadowBlur=30;ctx.fill();const fh=(h-30)*clamp(v);ctx.fillRect(x-11,y-fh,22,fh+10);ctx.restore();}


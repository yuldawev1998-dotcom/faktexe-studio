function bpBg(t,a=1){ctx.save();ctx.globalAlpha*=a;ctx.fillStyle=BG;ctx.fillRect(0,0,W,H);
  const ox=(t*7)%200,oy=(t*4)%200;ctx.lineWidth=1;
  ctx.strokeStyle='rgba(41,120,153,.11)';ctx.beginPath();for(let x=ox%40;x<W;x+=40){ctx.moveTo(x+.5,0);ctx.lineTo(x+.5,H);}for(let y=oy%40;y<H;y+=40){ctx.moveTo(0,y+.5);ctx.lineTo(W,y+.5);}ctx.stroke();
  ctx.strokeStyle='rgba(41,120,153,.24)';ctx.beginPath();for(let x=ox;x<W;x+=200){ctx.moveTo(x+.5,0);ctx.lineTo(x+.5,H);}for(let y=oy;y<H;y+=200){ctx.moveTo(0,y+.5);ctx.lineTo(W,y+.5);}ctx.stroke();
  const g=ctx.createRadialGradient(540,860,200,540,960,1200);g.addColorStop(0,'rgba(30,90,130,.18)');g.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);ctx.restore();}
// camera: image point (px,py) drawn at screen (SX,SY) with scale s
function callout(x,y,tx,ty,text,p,col=YEL,size=30){if(p<=0)return;const p0=eo(prog(p,0,.25)),p1=eo(prog(p,.15,.55)),p2=prog(p,.45,1);
  ctx.save();ctx.strokeStyle=col;ctx.fillStyle=col;ctx.lineWidth=3;ctx.shadowColor='rgba(0,0,0,.9)';ctx.shadowBlur=8;
  ctx.beginPath();ctx.arc(x,y,13*p0,0,TAU);ctx.stroke();ctx.beginPath();ctx.arc(x,y,4*p0,0,TAU);ctx.fill();
  const ex=lerp(x,tx,p1),ey=lerp(y,ty,p1);ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(ex,ey);ctx.stroke();
  ctx.font=`700 ${size}px JB`;const s=typed(text,p2);const w=ctx.measureText(text).width;const dir=tx>=x?1:-1;
  if(p1>=1){const uw=(w+24)*eo(prog(p,.45,.7));ctx.beginPath();ctx.moveTo(tx,ty);ctx.lineTo(tx+dir*uw,ty);ctx.stroke();}
  ctx.shadowBlur=0;ctx.lineWidth=6;ctx.strokeStyle='rgba(2,10,18,.9)';ctx.lineJoin='round';const xx=dir>0?tx+12:tx-12-ctx.measureText(s).width;ctx.textAlign='left';ctx.strokeText(s,xx,ty-12);ctx.fillText(s,xx,ty-12);ctx.restore();}
function photoCard(im,x,y,w,h,o={}){if(!im)return;const a=o.a??1;if(a<=0)return;ctx.save();ctx.globalAlpha*=a;ctx.translate(x,y);ctx.rotate(o.rot||0);const sc=o.sc||1;ctx.scale(sc,sc);
  ctx.shadowColor='rgba(0,0,0,.7)';ctx.shadowBlur=40;ctx.fillStyle='#0b2233';ctx.fillRect(-w/2-10,-h/2-10,w+20,h+20);ctx.shadowBlur=0;
  ctx.save();ctx.beginPath();ctx.rect(-w/2,-h/2,w,h);ctx.clip();const z=o.z||1;const s=Math.max(w/im.width,h/im.height)*z;const fx=o.fx??.5,fy=o.fy??.5;
  if(o.filter)ctx.filter=o.filter;ctx.drawImage(im,-w/2-(im.width*s-w)*fx,-h/2-(im.height*s-h)*fy,im.width*s,im.height*s);ctx.filter='none';
  if(o.mask!=null&&o.mask<1){const m=o.mask;ctx.fillStyle=BG;for(let i=0;i<24;i++){const yy=-h/2+i*h/24;const k=clamp(m*1.6-i/24*.6);ctx.fillRect(-w/2+w*k,yy,w*(1-k),h/24+1);}}
  ctx.restore();ctx.strokeStyle=o.col||BPC;ctx.lineWidth=3;ctx.strokeRect(-w/2-10,-h/2-10,w+20,h+20);
  const L=34;ctx.lineWidth=5;for(const[sx,sy]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const cx=sx*(w/2+10),cy=sy*(h/2+10);ctx.beginPath();ctx.moveTo(cx,cy-sy*L);ctx.lineTo(cx,cy);ctx.lineTo(cx-sx*L,cy);ctx.stroke();}
  if(o.tag){ctx.font='700 22px JB';const tw2=ctx.measureText(o.tag).width+30;ctx.fillStyle=o.col||BPC;ctx.fillRect(-w/2-10,h/2+10,tw2,40);ctx.fillStyle='#031018';ctx.fillText(o.tag,-w/2+5,h/2+38);}
  ctx.restore();}
function chip(s,x,y,a,c=BPC,sz=24){tagChip(s,x,y,a,c);}
function shk(t,t0,amp=16,d=.22){if(t<t0)return;const k=Math.exp(-(t-t0)/d);ctx.translate(Math.sin(t*95)*amp*k,Math.cos(t*81)*amp*k);}
function redFlash(t,t0,a=.35){if(t<t0)return;const k=a*Math.exp(-(t-t0)/.12);if(k<.01)return;ctx.save();ctx.fillStyle=`rgba(255,40,60,${k})`;ctx.fillRect(0,0,W,H);ctx.restore();}
function bigText(s,x,y,sz,c,a=1,sc=1){if(a<=0)return;ctx.save();ctx.translate(x,y);ctx.scale(sc,sc);txt(s,0,0,{f:`900 ${sz}px MX`,al:'center',c,a,st:Math.round(sz/9),sc:'rgba(2,8,14,.85)',glow:c==RED?'rgba(255,60,80,.6)':null,gb:30});ctx.restore();}
function gauge(x,y,h,v,a,label,colHi=RED){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;ctx.fillStyle='rgba(4,16,28,.85)';ctx.fillRect(x-30,y-h,60,h);ctx.strokeStyle=BPC;ctx.lineWidth=2;ctx.strokeRect(x-30,y-h,60,h);
  const g=ctx.createLinearGradient(0,y,0,y-h);g.addColorStop(0,GREEN);g.addColorStop(.55,YEL);g.addColorStop(1,RED);ctx.fillStyle=g;const fh=(h-10)*clamp(v);ctx.fillRect(x-22,y-5-fh,44,fh);
  for(let i=1;i<10;i++){ctx.fillStyle='rgba(61,230,255,.5)';ctx.fillRect(x+30,y-h*i/10,i%5?8:14,2);}txt(label,x,y+40,{f:'700 20px JB',c:'#9ad8ea',al:'center',ls:2});ctx.restore();}

function stamp(s,x,y,k,c=RED,rot=-.06,sz=120){if(k<=0)return;const sc=back(clamp(k));ctx.save();ctx.translate(x,y);ctx.rotate(rot);ctx.scale(sc,sc);ctx.font=`900 ${sz}px MX`;const w=ctx.measureText(s).width+80;
  rrect(-w/2,-sz*.95,w,sz*1.3,26);ctx.fillStyle='rgba(4,10,16,.7)';ctx.fill();ctx.strokeStyle=c;ctx.lineWidth=9;ctx.shadowColor=c;ctx.shadowBlur=30;ctx.stroke();ctx.shadowBlur=0;
  txt(s,0,sz*.08,{f:`900 ${sz}px MX`,c,al:'center',glow:c,gb:30,st:10,sc:'rgba(0,0,0,.5)'});ctx.restore();}
function grade(a=.35){const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,`rgba(0,6,14,${a})`);g.addColorStop(.5,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(0,4,10,${a})`);ctx.fillStyle=g;ctx.fillRect(0,0,W,H);}
function rrPath(x,y,w,h,r){r=Math.min(r,w/2,h/2);ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();}

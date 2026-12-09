/* ---------- environment ---------- */
const SP={};
function build(){
  SP.L=mk(W,H);SP.Z=mk(W,H);
  SP.stars=[];for(let l=0;l<3;l++){const a=[];for(let i=0;i<[420,180,60][l];i++)a.push([rnd(i*7+l*991)*W*1.2,rnd(i*13+l*577)*H*1.2,[.6,1.1,1.8][l]*(.5+rnd(i+l*33)),rnd(i*3+l)]);SP.stars.push(a);}
  SP.neb={};const tints={blue:[[40,90,200],[110,60,200],[20,140,180]],gold:[[200,120,40],[160,60,30],[220,170,80]],deep:[[20,50,170],[60,30,150],[10,90,160]],red:[[190,50,20],[120,20,10],[220,110,30]],teal:[[30,120,200],[40,190,210],[80,60,190]],violet:[[130,60,230],[60,40,170],[200,80,220]],black:[[60,40,90],[30,30,60],[90,50,40]]};
  for(const k in tints){const c=mk(960,540),g=c.getContext('2d');g.fillStyle='#000';g.fillRect(0,0,960,540);g.globalCompositeOperation='lighter';
    for(let i=0;i<46;i++){const col=tints[k][i%3];const x=rnd(i*5+k.length)*960,y=rnd(i*9+k.length*3)*540,r=60+rnd(i*11)*260;const gr=g.createRadialGradient(x,y,0,x,y,r);gr.addColorStop(0,`rgba(${col},${.05+rnd(i)*.06})`);gr.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=gr;g.fillRect(x-r,y-r,r*2,r*2);}
    SP.neb[k]=c;}
  SP.grain=[];for(let k=0;k<4;k++){const c=mk(960,540),g=c.getContext('2d'),id=g.createImageData(960,540);for(let i=0;i<id.data.length;i+=4){const v=128+(Math.random()-.5)*80;id.data[i]=id.data[i+1]=id.data[i+2]=v;id.data[i+3]=255;}g.putImageData(id,0,0);SP.grain.push(c);}
}
function space(t,tint='blue',drift=1,warp=0){ctx.fillStyle='#020206';ctx.fillRect(0,0,W,H);
  const n=SP.neb[tint];if(n){ctx.save();const s=1.15+.03*Math.sin(t*.1);ctx.globalAlpha=.9;ctx.drawImage(n,-W*(s-1)/2-t*4*drift%40,-H*(s-1)/2,W*s,H*s);ctx.restore();}
  ctx.save();ctx.globalCompositeOperation='lighter';
  SP.stars.forEach((L,li)=>{const v=[6,14,30][li]*drift;L.forEach(([x,y,r,ph])=>{let X=((x-t*v)%(W*1.2)+W*1.2)%(W*1.2)-W*.1,Y=y-H*.1;const tw_=.55+.45*Math.sin(t*(1+ph*3)+ph*20);
    if(warp>0){const dx=X-960,dy=Y-540;const k=1+warp*((t*.8+ph)%1)*2;X=960+dx*k;Y=540+dy*k;ctx.strokeStyle=`rgba(200,220,255,${.5*tw_})`;ctx.lineWidth=r;ctx.beginPath();ctx.moveTo(X,Y);ctx.lineTo(960+dx*(k-.08*warp),540+dy*(k-.08*warp));ctx.stroke();}
    else{ctx.fillStyle=`rgba(220,230,255,${.35+.65*tw_*(li==2?1:.7)})`;ctx.beginPath();ctx.arc(X,Y,r,0,TAU);ctx.fill();}});});ctx.restore();}
function planet(k,x,y,r,rot=0,a=1,filt){const im=IMG[k];if(!im||a<=0)return;ctx.save();ctx.globalAlpha*=a;ctx.translate(x,y);ctx.rotate(rot);const s=r/478;if(filt)ctx.filter=filt;ctx.drawImage(im,-700*s,-700*s,1400*s,1400*s);ctx.restore();}
function photoDisk(k,x,y,r,cx,cy,cr,a=1){const im=IMG[k];if(!im||a<=0)return;ctx.save();ctx.globalAlpha*=a;ctx.beginPath();ctx.arc(x,y,r,0,TAU);ctx.clip();const s=r/cr;ctx.drawImage(im,x-cx*s,y-cy*s,im.width*s,im.height*s);ctx.restore();}
function starGlow(x,y,r,c='255,220,170',a=1){glow(x,y,r*6,c,.5*a);glow(x,y,r*2.2,c,.9*a);ctx.save();ctx.globalAlpha*=a;ctx.fillStyle='#fffaf0';ctx.beginPath();ctx.arc(x,y,r,0,TAU);ctx.fill();ctx.restore();}
/* ---------- infographic widgets ---------- */
function dataCard(x,y,w,rows,a,acc,title){if(a<=0)return;const h=72+rows.length*84;panel(x,y,w,h,a,acc);phead(title,x+28,y+44,a,acc);
  rows.forEach(([lab,val,k],i)=>{const ky=y+100+i*84;const p=clamp(k);txt(lab,x+28,ky,{f:'700 22px JB',c:MUTE,a:a*p,ls:1.5});txt(val,x+w-28,ky+8,{f:'900 40px MX',c:'#fff',al:'right',a:a*p});
    ctx.save();ctx.globalAlpha=a*p;ctx.fillStyle='rgba(255,255,255,.08)';ctx.fillRect(x+28,ky+26,w-56,2);ctx.restore();});}
function thermo(x,y,h,v,a,c=ORANGE,marks=[]){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;rrect(x-24,y-h,48,h,24);ctx.fillStyle='rgba(255,255,255,.06)';ctx.fill();ctx.strokeStyle='rgba(255,255,255,.55)';ctx.lineWidth=3;ctx.stroke();
  ctx.beginPath();ctx.arc(x,y+20,42,0,TAU);ctx.fillStyle=c;ctx.shadowColor=c;ctx.shadowBlur=30;ctx.fill();const fh=(h-34)*clamp(v);ctx.fillRect(x-12,y-fh,24,fh+12);ctx.shadowBlur=0;
  marks.forEach(([fr,l,cc])=>{const yy=y-(h-34)*fr;ctx.strokeStyle=cc||'rgba(255,255,255,.6)';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x+30,yy);ctx.lineTo(x+60,yy);ctx.stroke();txt(l,x+70,yy+8,{f:'700 22px JB',c:cc||'#dfe7ee'});});ctx.restore();}
function gauge(x,y,r,v,a,c,label,maxLabel){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;const a0=Math.PI*.75,a1=Math.PI*2.25;ctx.lineCap='round';
  ctx.strokeStyle='rgba(255,255,255,.1)';ctx.lineWidth=22;ctx.beginPath();ctx.arc(x,y,r,a0,a1);ctx.stroke();
  ctx.strokeStyle=c;ctx.shadowColor=c;ctx.shadowBlur=24;ctx.beginPath();ctx.arc(x,y,r,a0,a0+(a1-a0)*clamp(v));ctx.stroke();ctx.shadowBlur=0;
  for(let i=0;i<=20;i++){const an=a0+(a1-a0)*i/20;ctx.strokeStyle='rgba(255,255,255,.35)';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(x+Math.cos(an)*(r-26),y+Math.sin(an)*(r-26));ctx.lineTo(x+Math.cos(an)*(r-(i%5?34:44)),y+Math.sin(an)*(r-(i%5?34:44)));ctx.stroke();}
  const an=a0+(a1-a0)*clamp(v);ctx.strokeStyle='#fff';ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+Math.cos(an)*(r-50),y+Math.sin(an)*(r-50));ctx.stroke();ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(x,y,10,0,TAU);ctx.fill();
  ctx.restore();if(label)txt(label,x,y-r*.3,{f:'700 22px JB',c:MUTE,al:'center',a,ls:2});}
function bars(x,y,w,rows,a,acc,title,unit=''){if(a<=0)return;const h=80+rows.length*96;panel(x,y,w,h,a,acc);if(title)phead(title,x+28,y+44,a,acc);
  const mx=Math.max(...rows.map(r=>r[1]));rows.forEach(([n,v,c,k,lab],i)=>{const g=eo(clamp(k));const yy=y+92+i*96;txt(n,x+28,yy,{f:'800 26px MX',c:'#fff',a});
    ctx.save();ctx.globalAlpha=a;ctx.fillStyle='rgba(255,255,255,.07)';ctx.fillRect(x+28,yy+16,w-56,40);ctx.fillStyle=c;ctx.shadowColor=c;ctx.shadowBlur=i==rows.length-1?20:0;ctx.fillRect(x+28,yy+16,Math.max(4,(w-56)*v/mx*g),40);ctx.restore();
    txt(lab||(fmtN(v*g)+unit),x+28+Math.max(4,(w-56)*v/mx*g)+(v/mx>.6?-14:14),yy+46,{f:'900 26px MX',c:v/mx>.6?'#08080e':'#fff',al:v/mx>.6?'right':'left',a:a*clamp(g*3)});});}
function chapter(t,t0,num,name,sub,c,dist){const p=prog(t,t0,t0+.5),q=1-prog(t,t0+1.9,t0+2.3);const a=p*q;if(a<=0)return;
  ctx.save();ctx.fillStyle=`rgba(0,0,0,${.55*a})`;ctx.fillRect(0,0,W,H);ctx.restore();
  const s=back(clamp(prog(t,t0,t0+.45)));ctx.save();ctx.translate(560,520);ctx.scale(s,s);ctx.globalAlpha=a;
  ctx.strokeStyle=c;ctx.lineWidth=6;ctx.shadowColor=c;ctx.shadowBlur=30;ctx.beginPath();ctx.arc(0,0,170,-Math.PI/2,-Math.PI/2+TAU*eo(prog(t,t0+.1,t0+1.1)));ctx.stroke();ctx.shadowBlur=0;
  for(let i=0;i<48;i++){ctx.save();ctx.rotate(i*TAU/48+t*.25);ctx.fillStyle=i%4?'rgba(255,255,255,.25)':c;ctx.fillRect(-2,-205,4,i%4?10:20);ctx.restore();}
  txt(String(num),0,90,{f:'900 250px MX',c:'#fff',al:'center',glow:c,gb:40});ctx.restore();
  ctx.save();ctx.globalAlpha=a;txt("O'RIN",560,770,{f:'800 30px JB',c,al:'center',ls:10});ctx.restore();
  kinetic(name,820,520,118,t0+.35,t,'#fff',.035,'left');ctx.save();ctx.globalAlpha=a;
  txt(sub,824,590,{f:'700 40px MX',c,a:prog(t,t0+.7,t0+1.1)});if(dist)txt(dist,824,650,{f:'700 26px JB',c:MUTE,a:prog(t,t0+.9,t0+1.3),ls:2});ctx.restore();}
function danger(t,lvl,a){if(a<=0)return;const x=56,y=150;ctx.save();ctx.globalAlpha=a;txt('XAVF DARAJASI',x,y,{f:'700 18px JB',c:MUTE,ls:2.5});
  for(let i=0;i<10;i++){const on=i<lvl*10-.01;const c=i<4?'#ffd24a':(i<7?ORANGE:RED);ctx.fillStyle=on?c:'rgba(255,255,255,.1)';if(on&&i==Math.ceil(lvl*10)-1){ctx.shadowColor=c;ctx.shadowBlur=12+8*Math.sin(t*8);}rrect(x+i*24,y+14,18,28,4);ctx.fill();ctx.shadowBlur=0;}ctx.restore();}
function counterChip(t,t0,s,a){tagChip(s,1864,84,a,MUTE,'right');}

function magnetar(x,y,r,t,a=1,small=false){if(a<=0)return;ctx.save();ctx.globalAlpha*=a;
  // field loops
  ctx.globalCompositeOperation='lighter';for(let i=0;i<12;i++){const ang=i*Math.PI/6+t*.4;const L=r*(small?4:5)*(1+.15*Math.sin(t*2+i));ctx.save();ctx.translate(x,y);ctx.rotate(ang);ctx.strokeStyle=`rgba(${i%2?'155,123,255':'80,200,255'},${.35+.25*Math.sin(t*3+i)})`;ctx.lineWidth=small?1.5:2.5;
    ctx.beginPath();ctx.ellipse(0,-L/2,L*.28,L/2,0,0,TAU);ctx.stroke();ctx.beginPath();ctx.ellipse(0,L/2,L*.28,L/2,0,0,TAU);ctx.stroke();ctx.restore();}
  glow(x,y,r*7,'140,110,255',.55);glow(x,y,r*2.6,'200,230,255',.9);ctx.globalCompositeOperation='source-over';
  const g=ctx.createRadialGradient(x-r*.3,y-r*.3,r*.1,x,y,r);g.addColorStop(0,'#fff');g.addColorStop(.6,'#cfe2ff');g.addColorStop(1,'#7a8cff');ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,r,0,TAU);ctx.fill();
  // beams
  ctx.globalCompositeOperation='lighter';const ba=t*1.2;const BL=small?r*4.5:r*14;for(const sgn of[1,-1]){ctx.save();ctx.translate(x,y);ctx.rotate(ba+(sgn>0?0:Math.PI));const lg=ctx.createLinearGradient(0,0,0,-BL);lg.addColorStop(0,'rgba(200,220,255,.7)');lg.addColorStop(1,'rgba(120,100,255,0)');ctx.fillStyle=lg;ctx.beginPath();ctx.moveTo(-r*.3,0);ctx.lineTo(-r*1.6,-BL);ctx.lineTo(r*1.6,-BL);ctx.lineTo(r*.3,0);ctx.fill();ctx.restore();}
  ctx.restore();}

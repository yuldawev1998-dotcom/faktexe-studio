from playwright.sync_api import sync_playwright
js="""
(()=>{ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle='#030104';ctx.fillRect(0,0,W,H);motes(3,50,.3);
sunDisk(540,640,430,1,.2,'brightness(1.05) saturate(1.15)');
hourglass(540,1040,1.0,1,5,{rings:11,squeeze:1});plasma(540,1040,95,62,5,1,3,1);glow(540,1040,300,'255,120,220',.5);
const vg=ctx.createRadialGradient(540,900,420,540,960,1250);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.7)');ctx.fillStyle=vg;ctx.fillRect(0,0,W,H);
let g=ctx.createLinearGradient(0,1150,0,1920);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.45,'rgba(0,0,0,.85)');g.addColorStop(1,'rgba(0,0,0,.95)');ctx.fillStyle=g;ctx.fillRect(0,1150,W,770);
brand(0.1,1);corners(1);
ctx.save();ctx.translate(540,560);ctx.rotate(-.05);rrect(-300,-150,600,260,40);ctx.fillStyle='rgba(20,6,2,.55)';ctx.fill();ctx.strokeStyle=AMBER;ctx.lineWidth=8;ctx.shadowColor=AMBER;ctx.shadowBlur=30;ctx.stroke();ctx.shadowBlur=0;
txt('×10',0,60,{f:'900 230px MX',c:AMBER,al:'center',glow:'rgba(255,176,32,.7)',gb:50,st:14,sc:'rgba(0,0,0,.5)'});ctx.restore();
txt('QUYOSHDAN',540,1420,{f:'900 104px MX',al:'center'});
txt('ISSIQ JOY',540,1540,{f:'900 120px MX',al:'center',c:PINK,glow:'rgba(255,95,210,.55)',gb:40});
txt('Yerda · 150 000 000 °C',540,1630,{f:'700 42px MX',al:'center',c:'#f2e6ee'});
return 1;})()
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file:///home/claude/fusion/final/scene.html"); pg.evaluate("window.ready"); pg.evaluate(js)
    pg.locator("canvas").screenshot(path="Muqova.jpg",type="jpeg",quality=94); b.close()

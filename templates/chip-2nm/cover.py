from playwright.sync_api import sync_playwright
js="""
(()=>{ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);
cover(IMG.g71,{fx:.52,fy:.47,z:1.15,filter:'brightness(.62) contrast(1.15) saturate(1.1)'});
ctx.fillStyle='rgba(2,10,18,.3)';ctx.fillRect(0,0,W,H);gridBg(.06,60);
const vg=ctx.createRadialGradient(540,900,420,540,960,1250);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.75)');ctx.fillStyle=vg;ctx.fillRect(0,0,W,H);
let g=ctx.createLinearGradient(0,1150,0,1920);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.5,'rgba(0,0,0,.8)');g.addColorStop(1,'rgba(0,0,0,.92)');ctx.fillStyle=g;ctx.fillRect(0,1150,W,770);
brand(0.1,1);corners(1);
txt('2',380,1000,{f:'900 420px MX',al:'center',glow:'rgba(34,227,255,.6)',gb:60,st:20,sc:'rgba(0,0,0,.5)'});
txt('nm',690,1000,{f:'900 200px MX',al:'center',c:CYAN,glow:'rgba(34,227,255,.6)',gb:50,st:12,sc:'rgba(0,0,0,.5)'});
ctx.save();ctx.strokeStyle=RED;ctx.lineWidth=20;ctx.lineCap='round';ctx.shadowColor=RED;ctx.shadowBlur=30;ctx.beginPath();ctx.moveTo(190,1010);ctx.lineTo(880,760);ctx.stroke();ctx.restore();
txt("CHIP ICHIDA",540,1420,{f:'900 96px MX',al:'center'});
txt("2 nm YO'Q?!",540,1550,{f:'900 120px MX',al:'center',c:AMBER,glow:'rgba(255,176,32,.5)',gb:40});
txt('Telefoningizdagi protsessor siri',540,1640,{f:'700 40px MX',al:'center',c:'#e6eef5'});
return 1;})()
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file:///home/claude/chip/final/scene.html"); pg.evaluate("window.ready"); pg.evaluate(js)
    pg.locator("canvas").screenshot(path="Muqova.jpg",type="jpeg",quality=94); b.close()

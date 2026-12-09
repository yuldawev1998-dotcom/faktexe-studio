from playwright.sync_api import sync_playwright
js="""
(()=>{ctx.setTransform(1,0,0,1,0,0);space(3,'violet',1);
glow(1350,560,700,'255,110,60',.25);
planet('wasp',1430,640,430,-.12,1);
planet('hd',1010,250,150,0,1);
magnetar(1780,170,26,2.4,1,true);
planet('neptune',880,900,120,0,.95);
const vg=ctx.createLinearGradient(0,0,1100,0);vg.addColorStop(0,'rgba(0,0,0,.85)');vg.addColorStop(.6,'rgba(0,0,0,.45)');vg.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=vg;ctx.fillRect(0,0,1100,1080);
txt('KOSMOSDAGI ENG',80,330,{f:'900 92px MX',c:'#fff',st:12,sc:'rgba(0,0,0,.6)'});
txt('DAHSHATLI',80,500,{f:'900 190px MX',c:AMBER,glow:'rgba(255,140,30,.6)',gb:40,st:16,sc:'rgba(0,0,0,.6)'});
ctx.save();ctx.translate(80,560);rrect(0,0,520,190,28);ctx.fillStyle=RED;ctx.shadowColor=RED;ctx.shadowBlur=40;ctx.fill();ctx.restore();
txt('5 JOY',110,710,{f:'900 170px MX',c:'#fff'});
txt('Bir soniya ham yashay olmaysiz',84,850,{f:'800 46px MX',c:'#e8eef5',st:8,sc:'rgba(0,0,0,.7)'});
const fw=tw('Fakt.exe','900 44px MX');txt('Fakt',84,980,{f:'900 44px MX'});txt('.exe',84+tw('Fakt','900 44px MX'),980,{f:'900 44px MX',c:CYAN});
return 1;})()
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1920,"height":1080})
    pg.goto("file:///home/claude/kosmos/final/scene.html"); pg.evaluate("window.ready"); pg.evaluate(js)
    pg.locator("canvas").screenshot(path="Muqova_raw.png"); b.close()
from PIL import Image
im=Image.open("Muqova_raw.png").convert("RGB").resize((1280,720),Image.LANCZOS); im.save("Muqova 16x9.jpg",quality=92)

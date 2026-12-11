from playwright.sync_api import sync_playwright
js="""
(()=>{ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);
cover(IMG.lboom,{z:1.08,fx:.5,fy:.42,filter:'contrast(1.12) saturate(1.2) brightness(.9)'});
const vg=ctx.createRadialGradient(540,760,420,540,960,1250);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.7)');ctx.fillStyle=vg;ctx.fillRect(0,0,W,H);
let g=ctx.createLinearGradient(0,1050,0,1920);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.4,'rgba(0,0,0,.85)');g.addColorStop(1,'rgba(0,0,0,.95)');ctx.fillStyle=g;ctx.fillRect(0,1050,W,870);
brand(0.1,1);corners(1);
stamp('PORTLADI',540,1170,1,RED,-.06,104);
txt('STARSHIP',540,1440,{f:'900 130px MX',al:'center'});
txt('MUVAFFAQIYAT?',540,1565,{f:'900 104px MX',al:'center',c:GREEN,glow:'rgba(61,255,168,.5)',gb:40});
txt('Eng katta raketa okeanga tushdi',540,1650,{f:'700 40px MX',al:'center',c:'#e6eef4'});
return 1;})()
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file:///home/claude/starship/final/scene.html"); pg.evaluate("window.ready"); pg.evaluate(js)
    pg.locator("canvas").screenshot(path="Muqova.jpg",type="jpeg",quality=94); b.close()

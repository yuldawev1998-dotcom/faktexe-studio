from playwright.sync_api import sync_playwright
js="""
(()=>{ctx.setTransform(1,0,0,1,0,0);const m=boxShot(1.1,.55,.40,'contrast(1.15) saturate(1.15) brightness(.85)',0);
ctx.fillStyle='rgba(10,0,4,.2)';ctx.fillRect(0,0,W,H);
const [ax,ay]=m(215,470),[bx,by]=m(805,440);reticle(ax,ay,110,1,RED,.3);reticle(bx,by,100,1,RED,-.3);
const vg=ctx.createRadialGradient(540,800,420,540,960,1250);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.7)');ctx.fillStyle=vg;ctx.fillRect(0,0,W,H);
let g=ctx.createLinearGradient(0,1100,0,1920);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.4,'rgba(0,0,0,.85)');g.addColorStop(1,'rgba(0,0,0,.95)');ctx.fillStyle=g;ctx.fillRect(0,1100,W,820);
brand(0.1,1);corners(1);
stamp('INSON EMAS',540,1180,1,RED,-.06,104);
txt('ROBOTLAR',540,1440,{f:'900 120px MX',al:'center'});
txt('RINGDA',540,1565,{f:'900 130px MX',al:'center',c:CYAN,glow:'rgba(34,227,255,.55)',gb:40});
txt('Gumanoid robotlar · kikboksing',540,1650,{f:'700 40px MX',al:'center',c:'#e6eef4'});
return 1;})()
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file:///home/claude/robot/final/scene.html"); pg.evaluate("window.ready"); pg.evaluate(js)
    pg.locator("canvas").screenshot(path="Muqova.jpg",type="jpeg",quality=94); b.close()

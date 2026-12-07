from playwright.sync_api import sync_playwright
js="""
(()=>{space(3,0,0,1.05);
const e=SP.earth;ctx.drawImage(e.cn,540-e.half*1.25,1560-e.half*1.25,e.half*2.5,e.half*2.5);
ctx.save();ctx.globalCompositeOperation='lighter';const sg=ctx.createRadialGradient(-80,300,0,-80,300,800);sg.addColorStop(0,'rgba(255,240,210,.5)');sg.addColorStop(1,'rgba(255,180,120,0)');ctx.fillStyle=sg;ctx.fillRect(0,0,W,H);ctx.restore();
for(let i=0;i<3;i++)pulse(560,640,540,1250,.35+i*.22,CYAN,6);
probe(600,560,1.25,-.2,2,{roll:-.25,tx:.9});
bloom(.6);})()
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file:///home/claude/voyager/scene.html"); pg.evaluate("window.ready"); pg.evaluate(js)
    pg.locator("canvas").screenshot(path="cv.png"); b.close()

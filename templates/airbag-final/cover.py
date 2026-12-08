from playwright.sync_api import sync_playwright
js="""
(async()=>{const s=SHOTS.find(x=>x.id==='A');const f=68.2;const refs=frameRefs('driver',f);await Promise.all(refs.map(r=>getImg(r[0]).pr));
ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle='#000';ctx.fillRect(0,0,W,H);
const m=srcRect({cx:1000,cy:560,z:2.35});ctx.save();ctx.filter='brightness(.95) contrast(1.12) saturate(.92)';drawFrames(ctx,refs,m);ctx.restore();
ctx.save();ctx.globalCompositeOperation='soft-light';ctx.fillStyle='rgba(20,70,90,.35)';ctx.fillRect(0,0,W,H);ctx.restore();
let g=ctx.createLinearGradient(0,0,0,700);g.addColorStop(0,'rgba(0,0,0,.85)');g.addColorStop(1,'rgba(0,0,0,0)');ctx.fillStyle=g;ctx.fillRect(0,0,W,700);
g=ctx.createLinearGradient(0,1150,0,1920);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.5,'rgba(0,0,0,.8)');g.addColorStop(1,'rgba(0,0,0,.92)');ctx.fillStyle=g;ctx.fillRect(0,1150,W,770);
const vg=ctx.createRadialGradient(540,900,480,540,960,1250);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.6)');ctx.fillStyle=vg;ctx.fillRect(0,0,W,H);
brand(0.1,1);corners(1);
txt('● 1000 KADR/S · NHTSA KRASH-TESTI',540,300,{f:'700 26px JB',c:RED,al:'center',ls:2});
txt('YOSTIQ',540,1440,{f:'900 120px MX',al:'center'});
txt('25 ms',540,1610,{f:'900 190px MX',al:'center',c:CYAN,glow:'rgba(34,227,255,.55)',gb:40});
txt("da ochiladi — ko'z qisishdan 5× tez",540,1700,{f:'800 40px MX',al:'center',c:'#e6eef5'});
reticle(275,910,190,1,CYAN);
return 1;})()
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file:///home/claude/airbag/final/scene.html"); pg.evaluate("window.ready"); pg.evaluate(js)
    pg.locator("canvas").screenshot(path="Muqova.jpg",type="jpeg",quality=94); b.close()

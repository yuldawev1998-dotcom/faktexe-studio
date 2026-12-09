from playwright.sync_api import sync_playwright
G={1:116.5,2:62.0,3:109.6}
NAMES={1:"Muqova 1 - Magnetar.jpg",2:"Muqova 2 - Olmos yomgiri.jpg",3:"Muqova 3 - Shisha yomgiri.jpg"}
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"])
    for sid in (1,2,3):
        pg=b.new_page(viewport={"width":1080,"height":1920}); pg.goto(f"file:///home/claude/kosmos/shorts/shorts.html#{sid}"); pg.evaluate("window.ready")
        pg.evaluate(f"""(()=>{{ctx.setTransform(1,0,0,1,0,0);({{1:vMagnetar,2:vNeptune,3:vHD}})[SID]({G[sid]});
          const g=ctx.createLinearGradient(0,1050,0,1920);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.35,'rgba(0,0,0,.85)');g.addColorStop(1,'rgba(0,0,0,.95)');ctx.fillStyle=g;ctx.fillRect(0,1050,W,870);
          brand(0.1,1);const L=CFG.hook;L.forEach((s,i)=>{{let sz=i==1?150:90;while(tw(s,`900 ${{sz}}px MX`)>980&&sz>40)sz-=4;txt(s,540,1300+i*150,{{f:`900 ${{sz}}px MX`,c:i==1?CFG.hc:'#fff',al:'center',glow:i==1?CFG.hc:null,gb:40,st:12,sc:'rgba(0,0,0,.7)'}});}});
          tagChip('KOSMOSDAGI ENG DAHSHATLI JOYLAR',540,1720,1,AMBER);return 1;}})()""")
        pg.locator("canvas").screenshot(path=f"/mnt/user-data/outputs/Kosmos/Shorts/{NAMES[sid]}",type="jpeg",quality=92); pg.close()
    b.close()

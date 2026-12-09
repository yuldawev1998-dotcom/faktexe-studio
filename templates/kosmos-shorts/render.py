import subprocess, os, sys, time
from playwright.sync_api import sync_playwright
FPS=int(sys.argv[1]); OUT=sys.argv[2]; I0=int(sys.argv[3]); I1=int(sys.argv[4]); SID=sys.argv[5]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("file:///home/claude/kosmos/shorts/shorts.html#"+SID); pg.evaluate("window.ready")
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-r",str(FPS),"tmp_"+OUT],stdin=subprocess.PIPE)
    cv=pg.locator("canvas"); t0=time.time()
    for i in range(I0,I1):
        pg.evaluate(f"renderAt({i/FPS})"); ff.stdin.write(cv.screenshot(type="jpeg",quality=93))
        if (i-I0)%240==0: print(OUT,i,I1,round(time.time()-t0),flush=True)
    b.close()
    if errs: print("ERRS",errs[:3])
ff.stdin.close(); assert ff.wait()==0; os.rename("tmp_"+OUT,OUT)

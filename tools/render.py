import subprocess, os, sys
from playwright.sync_api import sync_playwright
FPS=int(sys.argv[1]); OUT=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file:///home/claude/voyager/scene.html"); pg.evaluate("window.ready")
    if len(sys.argv)>3: pg.evaluate(open(sys.argv[3]).read())
    D=pg.evaluate("DUR"); N=int(D*FPS)
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate",str(FPS),"-c:v","mjpeg","-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","tmp_"+OUT],stdin=subprocess.PIPE)
    cv=pg.locator("canvas")
    for i in range(N):
        pg.evaluate(f"renderAt({i/FPS})"); ff.stdin.write(cv.screenshot(type="jpeg",quality=92))
        if i%300==0: print(i,N,flush=True)
    b.close()
ff.stdin.close(); assert ff.wait()==0; os.rename("tmp_"+OUT,OUT)

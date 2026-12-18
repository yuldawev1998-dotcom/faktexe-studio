from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.goto("file:///home/claude/ev/final/scene.html"); pg.evaluate("window.ready"); pg.evaluate("window.NOCAP=1")
    pg.evaluate("renderAt(3.4)"); pg.locator("canvas").screenshot(path="cov_raw.png"); b.close()
from PIL import Image,ImageDraw,ImageFont
im=Image.open('cov_raw.png').convert('RGB'); W,H=im.size
g=Image.new('L',(1,H)); 
for y in range(H): g.putpixel((0,y),int(255*min(1,max(0,(y-1180)/420))**1.2*0.92))
dark=Image.new('RGB',(W,H),(2,6,12)); im=Image.composite(dark,im,g.resize((W,H)))
F='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
def font(sz,w=900):
    f=ImageFont.truetype(F,sz); f.set_variation_by_axes([w]); return f
d=ImageDraw.Draw(im)
def ctext(s,y,f,fill,stroke=8):
    w=d.textlength(s,font=f); d.text(((W-w)/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=(2,8,14))
ctext("BIR ZARYADDA",1440,font(104),(255,255,255))
ctext("QATTIQ BATAREYA SIRI",1580,font(76),(255,176,32))
ctext("Toshkent–Nukus va yana zaxira",1690,font(40,700),(190,225,240),5)
im.save('Muqova.jpg',quality=92)

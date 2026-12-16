import sys,glob
from PIL import Image, ImageDraw
fs=sorted(glob.glob('s_*.jpg'));n=len(fs);cols=min(5,n);rows=(n+cols-1)//cols
c=Image.new('RGB',(270*cols,480*rows),'black');d=ImageDraw.Draw(c)
for i,f in enumerate(fs):
    im=Image.open(f).resize((270,480));c.paste(im,((i%cols)*270,(i//cols)*480));d.text(((i%cols)*270+5,(i//cols)*480+5),f[2:7],fill=(255,255,0))
c.save(sys.argv[1] if len(sys.argv)>1 else '/tmp/contact.jpg',quality=85)

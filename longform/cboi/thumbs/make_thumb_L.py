from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
F="/home/claude/financehubw/longform/fonts/"
W,H=1280,720; CREAM=(240,228,204); RED=(196,30,36)
src=Image.open("fs3.png").convert("RGB")
s=src.resize((int(src.width*720/src.height*1.15),int(720*1.15)))
bg=Image.new("RGB",(W,H),(18,12,12))
cx=int(s.width*0.5)  # tower centre approx
m=np.tile(np.clip(np.arange(s.width)/300,0,1),(s.height,1))
bg.paste(s,(int(W*0.72)-cx,-int(s.height*0.08)),Image.fromarray((m*255).astype("uint8")))
bg=ImageEnhance.Brightness(bg).enhance(1.25)
sh=np.tile(np.clip(1-np.arange(W)/760,0,1)**1.2,(H,1))[...,None]*0.7
bg=Image.fromarray((np.asarray(bg).astype(float)*(1-sh)).astype("uint8"))
def osw(sz): f=ImageFont.truetype(F+"Oswald[wght].ttf",sz); f.set_variation_by_axes([700]); return f
def shadow(xy,t,f):
    global bg
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).text((xy[0]+6,xy[1]+7),t,font=f,fill=200)
    bg.paste((0,0,0),(0,0),m.filter(ImageFilter.GaussianBlur(8)))
d=ImageDraw.Draw(bg)
d.text((60,70),"CENTRAL BANK OF INDIA",font=ImageFont.truetype(F+"CourierPrime-Bold.ttf",34),fill=CREAM)
d.rectangle((60,118,430,122),fill=RED)
shadow((54,160),"WHO",osw(170)); shadow((54,345),"PAID?",osw(170))
d=ImageDraw.Draw(bg)
d.text((54,160),"WHO",font=osw(170),fill=CREAM,stroke_width=4,stroke_fill=(15,8,8))
d.text((54,345),"PAID?",font=osw(170),fill=CREAM,stroke_width=4,stroke_fill=(15,8,8))
d.text((60,565),"₹6,430 CR LOSS",font=osw(68),fill=RED,stroke_width=3,stroke_fill=(15,8,8))
bg.save("thumb_B_whopaid.jpg",quality=92)
bg.resize((320,180)).save("smallB.jpg")

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import numpy as np
F="/home/claude/financehubw/longform/fonts/"
W,H=1280,720; CREAM=(240,228,204); RED=(196,30,36)
bg=Image.open("f827074341.png").convert("RGB").resize((W,H))
bg=ImageEnhance.Brightness(bg).enhance(1.6).filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.SHARPEN)
# warm cream-paper tint
bg=Image.blend(bg, Image.new("RGB",(W,H),(60,40,25)),0.35)
face=Image.open("/home/claude/financehubw/longform/cboi/thumb.jpg").convert("RGB").crop((600,0,1280,720))
face=ImageEnhance.Color(face).enhance(0.55); face=ImageEnhance.Contrast(face).enhance(1.08)
m=Image.new("L",face.size,0); g=np.tile(np.clip((np.arange(face.size[0])-20)/170,0,1),(H,1))
m=Image.fromarray((g*255).astype("uint8"))
bg.paste(face,(W-face.size[0],0),m)
# left darkening for text
sh=np.tile(np.clip(1-np.arange(W)/820,0,1)**1.3,(H,1))[...,None]*0.6
a=np.asarray(bg).astype(float)*(1-sh); bg=Image.fromarray(a.astype("uint8"))
d=ImageDraw.Draw(bg)
def osw(s,w): f=ImageFont.truetype(F+"Oswald[wght].ttf",s); f.set_variation_by_axes([w]); return f
d.text((60,70),"CENTRAL BANK OF INDIA",font=ImageFont.truetype(F+"CourierPrime-Bold.ttf",34),fill=CREAM)
d.rectangle((60,118,430,122),fill=RED)
sl=Image.new("L",(W,H),0);ImageDraw.Draw(sl).text((60,172),"₹6,430 CR",font=osw(140,700),fill=200);bg.paste((0,0,0),(0,0),sl.filter(ImageFilter.GaussianBlur(8)));d=ImageDraw.Draw(bg)
d.text((54,165),"₹6,430 CR",font=osw(140,700),fill=RED,stroke_width=4,stroke_fill=(20,8,8))
d.text((58,385),"WHERE DID",font=osw(94,700),fill=CREAM,stroke_width=2,stroke_fill=(15,10,8))
d.text((58,495),"IT GO?",font=osw(94,700),fill=CREAM,stroke_width=2,stroke_fill=(15,10,8))
bg.save("thumb_v2.jpg",quality=92)

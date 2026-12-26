"""Probe faces for app ids from 50 up: one tappable cell per id. Usage: build_probe2.py FIRST_ID"""
import io, os, sys, tempfile, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/hwt_format")
import hwface, pb, simulate
from PIL import Image, ImageDraw, ImageFont
S, K = 466, 4; OR = (247,147,26,255)
W, HH, Y0, NR = 49, 47, 64, 7; FIRST = int(sys.argv[1])
hc = lambda y: (218**2-(y-S/2)**2)**.5
ROWS = [int(2*min(hc(Y0+r*HH+4), hc(Y0+(r+1)*HH-4))//W) for r in range(NR)]; ids = list(range(FIRST, FIRST+sum(ROWS)))
T = f"Do ma {ids[0]}-{ids[-1]}"; NAME = f"Do_Ma_App_{ids[0]}_{ids[-1]}"
F = lambda s, w="ExtraBold": ImageFont.truetype(f"/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-{w}.ttf", s*K)
cells, k = [], 0
for r, n in enumerate(ROWS):
    for c in range(n): cells.append((ids[k], round(S/2-n*W/2+c*W)+2, Y0+r*HH+2)); k += 1
assert k == len(ids), (k, len(ids))
def cell(i):
    im = Image.new("RGBA",((W-4)*K,(HH-4)*K),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,im.width-1,im.height-1], 12*K, fill=(30,20,8,255), outline=OR, width=2*K)
    d.text((im.width/2,im.height/2), str(i), font=F(22), fill=(255,255,255,255), anchor="mm"); return im.resize((W-4,HH-4), Image.LANCZOS)
title = Image.new("RGBA",(200*K,30*K),(0,0,0,0)); ImageDraw.Draw(title).text((100*K,15*K),f"{ids[0]} - {ids[-1]}",font=F(20,"Bold"),fill=OR,anchor="mm"); title = title.resize((200,30),Image.LANCZOS)
def build(path, full):
    imgs = []
    def add(im): imgs.append(im); return f"{len(imgs):03d}"
    image = lambda i, n, p: [(1,i),(2,1),(4,[(1,n),(2,[(1,p[0]),(2,p[1])]),(5,0)])]
    add(full.resize((274,274))); black = add(Image.new("RGBA",(1,1),(0,0,0,255))); prev = add(full); tt = add(title)
    wid = [(8,[(1,j),(2,0),(5,[(1,x),(2,y),(3,W-4),(4,HH-4)]),(6,image(0,add(cell(i)),(x,y))),(8,i)]) for j,(i,x,y) in enumerate(cells)]
    layer = lambda i, pv, es: (1,[(1,i),(2,0),(4,pv)]+es)
    hwface.write(path, pb.enc([layer(0,prev,[(5,image(0,black,(0,0))),(5,image(1,tt,(133,30)))]),layer(3,b"",wid),(2,T),(3,"Unnamed")]), [hwface.encode(*hwface.from_pil(i)) for i in imgs])
def jpg(im, n): b = io.BytesIO(); im.convert("RGB").resize((n,n)).save(b,"JPEG",quality=92); return b.getvalue()
XML = f'''<?xml version="1.0" encoding="UTF-8"?>
<HwTheme>
  <title>{T}</title>
  <title-cn>{T}</title-cn>
  <author>satoshi</author>
  <designer>satoshi</designer>
  <screen>HWHD09</screen>
  <version>2.7.1</version>
  <font>Default</font>
  <font-cn>默认</font-cn>
  <briefinfo>{{"en_US":"{T}"}}</briefinfo>
</HwTheme>
'''
with tempfile.TemporaryDirectory() as tmp:
    f, full = tmp+"/com.huawei.watchface", Image.new("RGBA",(S,S),(0,0,0,255))
    for _ in range(2): build(f, full); simulate.main(f, tmp+"/n.png"); full = Image.open(tmp+"/n.png").convert("RGBA")
    out = H+f"/{NAME}.hwt"
    with zipfile.ZipFile(out,"w") as z:
        for n, data in (("com.huawei.watchface",open(f,"rb").read()),("description.xml",XML.encode()),("preview/",b""),
                        ("preview/aod.jpg",jpg(Image.new("RGB",(S,S)),932)),("preview/cover.jpg",jpg(full,932)),("preview/icon_small.jpg",jpg(full,380))):
            zi = zipfile.ZipInfo(n,(2026,12,26,0,0,0)); zi.create_system = 0; dr = n.endswith("/")
            zi.external_attr = 0x41ED0010 if dr else 0x01A40000; zi.compress_type = 0 if dr else 8; z.writestr(zi,data)
    for r in hwface.read(f)[2]: w,h,px = hwface.decode(r); assert w*h == len(px)
    m = Image.new("L",(S,S)); ImageDraw.Draw(m).ellipse([0,0,S-1,S-1],fill=255); p = Image.new("RGB",(S,S),(40,40,44)); p.paste(full.convert("RGB"),(0,0),m); p.save(H+f"/preview_{NAME}.png")
    print(NAME, len(cells), "cells", os.path.getsize(out))

"""Bitcoin face v8: cleaner, bigger metrics, red ring on low battery, bitcoin sign on the always-on view (466x466, HWHD09): draws, packs Bitcoin_Digital_v8.hwt, reads it back, renders previews."""
import io, math, os, random, sys, tempfile, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H+"/hwt_format"]
import hwface, pb, simulate
from coins import coin
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S, K, T = 466, 4, "Bitcoin Digital 8"
OR, WH, GR, BK = (247,147,26,255), (255,255,255,255), (165,165,172,255), (0,0,0,255)
JB = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-%s.ttf"; IN = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
F = lambda p, s: ImageFont.truetype(p, int(s*K))
new = lambda w, h, c=(0,0,0,0): Image.new("RGBA", (int(w*K), int(h*K)), c)
down = lambda im: im.resize((im.width//K, im.height//K), Image.LANCZOS)
def glyph(s, w, h, f, col, outline=0):
    im = new(w, h); ImageDraw.Draw(im).text((w*K/2, h*K/2), s, font=f, fill=BK if outline else col, anchor="mm",
        stroke_width=int(outline*K), stroke_fill=col); return down(im)
digits = lambda w, h, size, col, wt="ExtraBold", o=0: [glyph(str(n), w, h, F(JB % wt, size), col, o) for n in range(10)]

# ---------- icons, drawn on a 24x24 grid at (x, y) with scale s
class Pen:
    def __init__(s, d, x, y, k): s.d, s.x, s.y, s.k = d, x, y, k*K
    def p(s, v): return [(s.x*K+v[i]*s.k, s.y*K+v[i+1]*s.k) for i in range(0, len(v), 2)]
    def poly(s, c, *v): s.d.polygon(s.p(v), fill=c)
    def line(s, c, w, *v): s.d.line(s.p(v), fill=c, width=int(w*s.k), joint="curve")
    def circ(s, x, y, r, c=None, o=None, w=2): s.d.ellipse(s.p([x-r,y-r,x+r,y+r]), fill=c, outline=o, width=int(w*s.k))
    def arc(s, x, y, r, a, b, c, w=2): s.d.arc(s.p([x-r,y-r,x+r,y+r]), a, b, fill=c, width=int(w*s.k))
def heart(q, c):
    v = []
    for i in range(120):
        t = i*math.pi/60; v += [12+.68*16*math.sin(t)**3, 11.5-.68*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))]
    q.poly(c, *v)
def flame(q, c):
    q.poly(c, 13,1, 18,8, 20,14, 18,20, 12,23, 6,20, 4,14, 6,9, 9,12, 10,6); q.poly((20,12,4,255), 12,13, 15,17, 14,21, 10,21, 9,17)
def dumbbell(q, c): q.line(c,3,5,12,19,12); q.line(c,3.4,6,6,6,18); q.line(c,3.4,18,6,18,18); q.line(c,2.4,2.5,9,2.5,15); q.line(c,2.4,21.5,9,21.5,15)
def wave(q, c): q.line(c,2.4,1,13,6,13,9,5,13,20,16,11,18,13,23,13)
def shoe(q, c): q.poly(c, 2,6, 7,6, 11,11, 20,13, 23,16, 23,18, 2,18); q.line(c,1.8,2,21,23,21)
def bolt(q, c): q.poly(c, 14,1, 4,14, 11,14, 9,23, 20,9, 13,9)
def note(q, c): q.line(c,2.2,9,18,9,5,19,3,19,16); q.circ(6.5,18,3.2,c); q.circ(16.5,16,3.2,c)
def alarm(q, c): q.circ(12,13,8,None,c,2.2); q.line(c,2,12,8.5,12,13,15.5,15); q.line(c,2.6,3,6.5,6.5,3.5); q.line(c,2.6,21,6.5,17.5,3.5)
def stopw(q, c): q.circ(12,14,8,None,c,2.2); q.line(c,2.4,9,2.2,15,2.2); q.line(c,2,12,3,12,6); q.line(c,2,12,14,15.5,10)
def moon(q, c):
    v = []
    for a in range(-20, 251, 5): t = math.radians(a+20); v += [11+9.5*math.cos(t), 12+9.5*math.sin(t)]
    for a in range(250, 9, -5): t = math.radians(a-10); v += [15+7.6*math.cos(t), 9+7.6*math.sin(t)]
    q.poly(c, *v)
def sun(q, c, up=True):
    q.d.pieslice(q.p([6,9,18,21]), 180, 360, fill=c); q.line(c,2,2,18.5,22,18.5)
    for a in (200,235,305,340): t=math.radians(a); q.line(c,1.8,12+8*math.cos(t),15+8*math.sin(t),12+11*math.cos(t),15+11*math.sin(t))
    q.poly(c, *( (12,0,8.5,4.5,15.5,4.5) if up else (12,4.5,8.5,0,15.5,0) ))

# ---------- static background: mesh, ghost sign, cards, labels, icons, shortcut buttons
def background():
    random.seed(21); bg = new(S, S, BK); m = new(S, S); d = ImageDraw.Draw(m); r = 21
    for row in range(-1, 17):
        for c in range(-1, 15):
            cx = c*r*math.sqrt(3)+(row%2)*r*math.sqrt(3)/2; cy = row*r*1.5; a = int(max(0, math.hypot(cx-S/2, cy-S/2)/(S/2)-.35)*24)
            pts = [((cx+(r-1.5)*math.sin(i*math.pi/3))*K, (cy+(r-1.5)*math.cos(i*math.pi/3))*K) for i in range(6)]
            d.polygon(pts, outline=OR[:3]+(a,), width=K)
    bg.alpha_composite(m)
    def sign(col):
        g = new(S, S); ImageDraw.Draw(g).text((S*K/2, S*K/2), "\u20bf", font=F(IN % "Bold", 370), fill=col, anchor="mm"); return g.rotate(-14, Image.BICUBIC)
    bg.alpha_composite(sign(OR[:3]+(70,)).filter(ImageFilter.GaussianBlur(20*K))); bg.alpha_composite(sign((62,35,6,255)))
    ov = new(S, S); o = ImageDraw.Draw(ov)                     # see-through cards
    for b in CARDS: o.rounded_rectangle([v*K for v in b], 15*K, fill=(0,0,0,105), outline=OR[:3]+(170,), width=int(1.5*K))
    bg.alpha_composite(ov); d = ImageDraw.Draw(bg)
    txt = lambda x, y, s, size, col, f=IN % "Bold", a="mm": d.text((x*K, y*K), s, font=F(f, size), fill=col, anchor=a)
    d.ellipse([6*K,6*K,(S-6)*K,(S-6)*K], outline=(42,28,12,255), width=6*K)
    for y in (144, 180): d.rounded_rectangle([227*K,y*K,239*K,(y+12)*K], 3*K, fill=WH)
    txt(253,94,"/",24,GR,JB % "Bold")
    for (x, y, _, _), fn, col in zip(CARDS, (heart, shoe, flame, moon), ((255,69,58,255), OR, OR, OR)): fn(Pen(d,x+8,y+13.5,1.12), col)
    txt(359,326.5,"giờ",18,GR,a="mm"); txt(243,373,"%",21,OR,JB % "Bold","lm")
    out = down(bg)
    for name, x, y in COINS: out.alpha_composite(coin(name, 36), (x-18, y-18))
    big = new(S, S); ImageDraw.Draw(big).ellipse([214*K,389*K,252*K,427*K], outline=(153,69,255,255), width=int(1.8*K)); out.alpha_composite(down(big))
    return out
CARDS = [(74,236,228,290),(238,236,392,290),(74,298,228,352),(238,298,392,352)]   # heart, steps, kcal, sleep
COINS = [("BTC",233,52),("ETH",425,240),("SOL",233,408),("BNB",41,240)]
def ring_frames(size, w, col, pad=0):
    out = []
    for lv in range(11):
        im = new(size, size)
        if lv: ImageDraw.Draw(im).arc([pad*K,pad*K,(size-pad)*K,(size-pad)*K], -90, -90+36*lv, fill=(255,59,48,255) if lv <= 2 else col, width=w*K)
        out.append(down(im))
    return out
def aod_sign():                                           # dim outline of the big sign for the always-on view
    g = new(S, S); ImageDraw.Draw(g).text((S*K/2,S*K/2), "\u20bf", font=F(IN % "Bold",165), fill=BK, anchor="mm", stroke_width=int(1.5*K), stroke_fill=(200,118,20,255))
    im = g.rotate(-14, Image.BICUBIC, translate=(0, 115*K)); a = im.getchannel("A"); lum = im.getchannel("R"); out = Image.new("RGBA", im.size, (200,118,20,0)); out.putalpha(lum.point(lambda v: min(255, v*255//200))); return down(out)
def build(path, full):
    imgs = []
    def add(im): imgs.append(im); return f"{len(imgs):03d}"
    many = lambda ims: [add(i) for i in ims]
    xy = lambda p: [(1,p[0]),(2,p[1])]
    image = lambda n, p, aod=0: [(2,1),(4,[(1,n),(2,xy(p)),(5,aod)])]
    lst = lambda ns, p, src, aod=0: [(2,2),(5,[*[(1,n) for n in ns],(2,xy(p)),(3,src),(6,aod)])]
    num = lambda ns, p, al, src, aod=0: [(2,3),(6,[*[(1,n) for n in ns],(2,b""),(3,xy(p)),(4,al),(5,src),(6,b""),(7,0),(8,0),(13,aod)])]
    els = lambda es: [(5,[(1,i)]+e) for i, e in enumerate(es)]
    add(full.resize((274,274), Image.LANCZOS)); black = add(Image.new("RGBA",(1,1),BK)); prev = add(full)
    B = add(background()); ring = many(ring_frames(S,6,OR,6)); 
    hw, mo = many(digits(82,112,134,WH)), many(digits(82,112,134,OR))
    dt = many(digits(15,28,25,WH,"Bold"))
    val = many(digits(21,40,36,WH)); pc = many(digits(14,26,23,WH,"Bold"))
    wk = many([glyph(w,40,28,F(JB % "ExtraBold",25),OR) for w in ("CN","T2","T3","T4","T5","T6","T7","CN")])
    A, dim = digits(82,112,126,OR,"Bold",1.6), (175,104,18,255); ab = many(A)
    ad = many(digits(15,28,24,dim,"Medium")); awk = many([glyph(w,40,28,F(JB % "Medium",24),dim) for w in ("CN","T2","T3","T4","T5","T6","T7","CN")])
    colon = new(22,112); d = ImageDraw.Draw(colon)
    for y in (38,74): d.rounded_rectangle([5*K,(y-6)*K,17*K,(y+6)*K], 3*K, fill=OR)
    colon = add(down(colon)); asl = add(glyph("/",15,28,F(JB % "Medium",24),dim)); apc = add(glyph("%",18,28,F(JB % "Medium",24),dim))
    AY = 113
    asg = add(aod_sign())
    bg = els([image(black,(0,0)), image(asg,(0,0),1), image(B,(0,0)), lst(ring,(0,0),54), image(colon,(222,AY),1), image(asl,(240,AY+124),1), image(apc,(242,AY-44),1)])
    clock = lambda h, m, xs, y, a=0: [lst(h[:3],(xs[0],y),59,a), lst(h,(xs[1],y),60,a), lst(m[:6],(xs[2],y),61,a), lst(m,(xs[3],y),62,a)]
    t = els(clock(hw,mo,(52,134,250,332),AY)+clock(ab,ab,(52,134,250,332),AY,1))
    def date(w, g, x, y, a=0): return [lst(w,(x,y),52,a), lst(g[:4],(x+44,y),70,a), lst(g,(x+59,y),71,a), lst(g[:2],(x+89,y),41,a), lst(g,(x+104,y),42,a)]
    dd = els(date(wk,dt,171,80)+date(awk,ad,166,AY+124,1))
    wid = []
    def widget(box, app, *es): wid.append((8,[(1,len(wid)),(2,0),(5,[(i+1,v) for i,v in enumerate(box)]),*[(6,[(1,i)]+e) for i,e in enumerate(es)],(8,app)]))
    for (x0,y0,x1,y1), app, es in zip(CARDS, (11,10,12,25), (
        [num(val,(166,263),1,2)], [num(val,(334,263),1,0)], [num(val,(166,325),1,1)], [num(val,(339,305),2,357)])): widget((x0,y0,x1-x0,y1-y0),app,*es)
    widget((195,358,76,28),17,num(pc,(241,360),2,9),num(ad,(242,AY-44),2,9,1))
    layer = lambda i, pv, es: (1,[(1,i),(2,0),(4,pv)]+es)
    hwface.write(path, pb.enc([layer(0,prev,bg),layer(3,b"",wid),layer(2,b"",dd),layer(1,b"",t),(2,T),(3,"Unnamed")]), [hwface.encode(*hwface.from_pil(i)) for i in imgs])
def jpg(im, n): b = io.BytesIO(); im.convert("RGB").resize((n,n), Image.LANCZOS).save(b,"JPEG",quality=92); return b.getvalue()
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
simulate.SAMPLE.update({119:0,135:0,136:6,137:0,138:8,238:6,3:35,26:32,52:6,70:2,71:6,41:1,42:2,4:27,357:7})
def disc(im):
    m = Image.new("L",(S*K,S*K)); ImageDraw.Draw(m).ellipse([0,0,S*K-1,S*K-1], fill=255); im = im.copy(); im.putalpha(m.resize((S,S),Image.LANCZOS)); return im
with tempfile.TemporaryDirectory() as tmp:
    f, full = tmp+"/com.huawei.watchface", Image.new("RGBA",(S,S),BK)
    for _ in range(2): build(f, full); simulate.main(f, tmp+"/n.png"); full = Image.open(tmp+"/n.png").convert("RGBA")
    simulate.main(f, tmp+"/a.png", aod=True); aod = Image.open(tmp+"/a.png").convert("RGBA"); out = H+"/Bitcoin_Digital_v8.hwt"
    with zipfile.ZipFile(out,"w") as z:
        for n, data in (("com.huawei.watchface",open(f,"rb").read()),("description.xml",XML.encode()),("preview/",b""),
                        ("preview/aod.jpg",jpg(aod,932)),("preview/cover.jpg",jpg(full,932)),("preview/icon_small.jpg",jpg(full,380))):
            zi = zipfile.ZipInfo(n,(2026,12,26,0,0,0)); zi.create_system = 0; dr = n.endswith("/")
            zi.external_attr = 0x41ED0010 if dr else 0x01A40000; zi.compress_type = 0 if dr else 8; z.writestr(zi,data)
    print("AOD average light %.1f%%" % (sum(aod.convert("L").tobytes())/255/S/S*100))
    shots = [disc(full)]
    simulate.SAMPLE.update({9:18, 54:2, 0:12850}); simulate.main(f, tmp+"/l.png"); shots.append(disc(Image.open(tmp+"/l.png").convert("RGBA")))
    z = zipfile.ZipFile(out); assert z.testzip() is None; z.extract("com.huawei.watchface", tmp+"/x")
    ver, lay, recs = hwface.read(tmp+"/x/com.huawei.watchface")
    for r in recs: w,h,px = hwface.decode(r); assert w*h == len(px)
    sheet = Image.new("RGBA",(1498,526),(40,40,44,255)); sheet.alpha_composite(disc(full),(30,30)); sheet.alpha_composite(shots[1],(516,30)); sheet.alpha_composite(disc(aod),(1002,30)); sheet.save(H+"/preview_v8.png")
    print("ok", len(recs), "images, hwt", os.path.getsize(out), "raw", z.getinfo("com.huawei.watchface").file_size)

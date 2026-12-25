"""Bitcoin dashboard face v2 (466x466, HWHD09): draws, packs Bitcoin_Digital_v2.hwt, reads it back, renders previews."""
import io, math, os, random, sys, tempfile, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/hwt_format")
import hwface, pb, simulate
from PIL import Image, ImageDraw, ImageFont
S, K, T = 466, 4, "Bitcoin Digital 2"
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
def moon(q, c, bg=(26,18,8,255)): q.circ(11,12,9.5,c); q.circ(15.5,8.5,8,bg)
def sun(q, c, up=True):
    q.d.pieslice(q.p([6,9,18,21]), 180, 360, fill=c); q.line(c,2,2,18.5,22,18.5)
    for a in (200,235,305,340): t=math.radians(a); q.line(c,1.8,12+8*math.cos(t),15+8*math.sin(t),12+11*math.cos(t),15+11*math.sin(t))
    q.poly(c, *( (12,0,8.5,4.5,15.5,4.5) if up else (12,4.5,8.5,0,15.5,0) ))

# ---------- static background: mesh, ghost sign, cards, labels, icons, shortcut buttons
def background():
    random.seed(21); bg = new(S, S, BK); m = new(S, S); d = ImageDraw.Draw(m); r = 21
    for row in range(-1, 17):
        for c in range(-1, 15):
            cx = c*r*math.sqrt(3)+(row%2)*r*math.sqrt(3)/2; cy = row*r*1.5; a = int(max(0, math.hypot(cx-S/2, cy-S/2)/(S/2)-.35)*50)
            pts = [((cx+(r-1.5)*math.sin(i*math.pi/3))*K, (cy+(r-1.5)*math.cos(i*math.pi/3))*K) for i in range(6)]
            d.polygon(pts, outline=OR[:3]+(a,), width=K)
    bg.alpha_composite(m); d = ImageDraw.Draw(bg); card = lambda b, fill, o=None: d.rounded_rectangle([v*K for v in b], 14*K, fill=fill, outline=o, width=int(1.5*K))
    d.ellipse([6*K,6*K,(S-6)*K,(S-6)*K], outline=(38,24,8,255), width=6*K)
    txt = lambda x, y, s, size, col, f=IN % "Bold", a="mm": d.text((x*K, y*K), s, font=F(f, size), fill=col, anchor=a)
    # top: coin + battery
    d.ellipse([172*K,24*K,204*K,56*K], fill=OR); g = new(32,32)
    ImageDraw.Draw(g).text((16*K,16*K), "\u20bf", font=F(IN % "Bold", 24), fill=WH, anchor="mm"); bg.alpha_composite(g.rotate(-14, Image.BICUBIC), (172*K,24*K))
    bolt(Pen(d,212,29,.92), OR); txt(283,41,"%",22,WH,JB % "Bold","lm")
    for y in (92, 122): d.rounded_rectangle([223*K-20*K,y*K,232*K-20*K,(y+9)*K], 2*K, fill=WH)
    txt(207,169,"/",24,GR,JB % "Bold"); txt(321,169,"°C",22,OR,JB % "Bold","lm")
    # cards
    dark, edge = (20,14,7,255), (120,72,14,255)
    for b in ((36,190,158,257),(36,263,158,330),(308,190,430,257),(308,263,430,330)): card(b, dark, edge)
    card((164,190,302,330), OR)
    for x, y, fn, lab, col in ((44,196,flame,"KCAL",OR),(44,269,dumbbell,"PHÚT TẬP",OR),(316,196,heart,"NHỊP TIM",(255,69,58,255)),(316,269,wave,"STRESS",OR)):
        fn(Pen(d,x,y,.92), col); txt(x+28,y+11.5,lab,14,GR,a="lm")
    shoe(Pen(d,174,198,1.0), BK); txt(204,211,"BƯỚC",16,BK,a="lm"); txt(240,312,"KM",15,BK,a="lm")
    # shortcuts
    for (x, _), fn in zip(APPS, (note, alarm, stopw, moon)):
        d.ellipse([x*K,337*K,(x+48)*K,385*K], fill=(26,18,8,255), outline=OR, width=2*K); fn(Pen(d,x+12,349,1.0), OR)
    txt(253,407,":",22,WH,JB % "Bold")
    return down(bg)
APPS = [(119,36),(179,28),(239,30),(299,25)]           # x, app id: music, alarm, stopwatch, sleep
def ring_frames(size, w, col, pad=0):
    out = []
    for lv in range(11):
        im = new(size, size)
        if lv: ImageDraw.Draw(im).arc([pad*K,pad*K,(size-pad)*K,(size-pad)*K], -90, -90+36*lv, fill=col, width=w*K)
        out.append(down(im))
    return out
def prog_frames():                                        # step goal: bar inside the orange card
    out = []
    for lv in range(11):
        im = new(114, 10); d = ImageDraw.Draw(im); d.rounded_rectangle([0,0,114*K-1,10*K-1], 5*K, fill=(150,82,6,255))
        if lv: d.rounded_rectangle([0,0,max(10,11.4*lv)*K-1,10*K-1], 5*K, fill=BK)
        out.append(down(im))
    return out
def sun_icon(up): im = new(26,26); sun(Pen(ImageDraw.Draw(im),1,1,1), OR, up); return down(im)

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
    B = add(background()); ring = many(ring_frames(S,6,OR,6)); bar = many(prog_frames())
    hw, mo = many(digits(66,92,106,WH)), many(digits(66,92,106,OR)); sec = many(digits(20,32,32,OR,"Bold"))
    sm, dt = many(digits(14,26,23,WH,"Bold")), many(digits(15,28,25,WH,"Bold"))
    val = many(digits(19,32,31,WH)); step = many(digits(24,42,40,BK)); km = many(digits(14,24,23,BK))
    wk = many([glyph(w,40,28,F(JB % "ExtraBold",25),OR) for w in ("CN","T2","T3","T4","T5","T6","T7","CN")])
    suns = many([sun_icon(True), sun_icon(False)])
    A, dim = digits(82,112,126,OR,"Bold",1.6), (175,104,18,255); ab = many(A)
    ad = many(digits(15,28,24,dim,"Medium")); awk = many([glyph(w,40,28,F(JB % "Medium",24),dim) for w in ("CN","T2","T3","T4","T5","T6","T7","CN")])
    colon = new(22,112); d = ImageDraw.Draw(colon)
    for y in (38,74): d.rounded_rectangle([5*K,(y-6)*K,17*K,(y+6)*K], 3*K, fill=OR)
    colon = add(down(colon)); asl = add(glyph("/",15,28,F(JB % "Medium",24),dim)); apc = add(glyph("%",18,28,F(JB % "Medium",24),dim))
    AY = 160
    bg = els([image(black,(0,0)), image(B,(0,0)), lst(ring,(0,0),54), lst(bar,(176,286),68), image(colon,(222,AY),1), image(asl,(240,AY+124),1), image(apc,(242,AY-44),1)])
    clock = lambda h, m, xs, y, a=0: [lst(h[:3],(xs[0],y),59,a), lst(h,(xs[1],y),60,a), lst(m[:6],(xs[2],y),61,a), lst(m,(xs[3],y),62,a)]
    t = els(clock(hw,mo,(66,132,216,282),65)+[lst(sec[:6],(352,116),63), lst(sec,(372,116),64)]+clock(ab,ab,(52,134,250,332),AY,1))
    def date(w, g, x, y, a=0): return [lst(w,(x,y),52,a), lst(g[:4],(x+44,y),70,a), lst(g,(x+59,y),71,a), lst(g[:2],(x+89,y),41,a), lst(g,(x+104,y),42,a)]
    dd = els(date(wk,dt,126,155)+date(awk,ad,166,AY+124,1)+[lst(suns,(180,394),119)]+
             [lst(sm,(x,394),c) for x, c in ((218,135),(232,136),(260,137),(274,138))])
    wid = []
    def widget(box, app, *es): wid.append((8,[(1,len(wid)),(2,0),(5,[(i+1,v) for i,v in enumerate(box)]),*[(6,[(1,i)]+e) for i,e in enumerate(es)],(8,app)]))
    widget((165,20,140,40),17,num(sm,(281,28),2,9),num(ad,(242,AY-44),2,9,1))
    widget((275,152,90,34),21,num(dt,(319,155),2,4))
    widget((36,190,122,67),12,num(val,(97,237),1,1)); widget((36,263,122,67),10,num(val,(97,310),1,3))
    widget((164,190,138,140),10,num(step,(233,250),1,0),num(km,(235,300),2,238))
    widget((308,190,122,67),11,num(val,(369,237),1,2)); widget((308,263,122,67),26,num(val,(369,310),1,26))
    for x, app in APPS: widget((x,337,48,48),app)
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
simulate.SAMPLE.update({119:0,135:0,136:6,137:0,138:8,238:6,3:35,26:32,52:6,70:2,71:6,41:1,42:2,4:27})
def disc(im):
    m = Image.new("L",(S*K,S*K)); ImageDraw.Draw(m).ellipse([0,0,S*K-1,S*K-1], fill=255); im = im.copy(); im.putalpha(m.resize((S,S),Image.LANCZOS)); return im
with tempfile.TemporaryDirectory() as tmp:
    f, full = tmp+"/com.huawei.watchface", Image.new("RGBA",(S,S),BK)
    for _ in range(2): build(f, full); simulate.main(f, tmp+"/n.png"); full = Image.open(tmp+"/n.png").convert("RGBA")
    simulate.main(f, tmp+"/a.png", aod=True); aod = Image.open(tmp+"/a.png").convert("RGBA"); out = H+"/Bitcoin_Digital_v2.hwt"
    with zipfile.ZipFile(out,"w") as z:
        for n, data in (("com.huawei.watchface",open(f,"rb").read()),("description.xml",XML.encode()),("preview/",b""),
                        ("preview/aod.jpg",jpg(aod,932)),("preview/cover.jpg",jpg(full,932)),("preview/icon_small.jpg",jpg(full,380))):
            zi = zipfile.ZipInfo(n,(2026,12,26,0,0,0)); zi.create_system = 0; dr = n.endswith("/")
            zi.external_attr = 0x41ED0010 if dr else 0x01A40000; zi.compress_type = 0 if dr else 8; z.writestr(zi,data)
    z = zipfile.ZipFile(out); assert z.testzip() is None; z.extract("com.huawei.watchface", tmp+"/x")
    ver, lay, recs = hwface.read(tmp+"/x/com.huawei.watchface")
    for r in recs: w,h,px = hwface.decode(r); assert w*h == len(px)
    sheet = Image.new("RGBA",(1012,526),(40,40,44,255)); sheet.alpha_composite(disc(full),(30,30)); sheet.alpha_composite(disc(aod),(516,30)); sheet.save(H+"/preview_v2.png")
    print("ok", len(recs), "images, hwt", os.path.getsize(out), "raw", z.getinfo("com.huawei.watchface").file_size)

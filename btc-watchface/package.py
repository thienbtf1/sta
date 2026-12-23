"""Pack assets/ + layout.json into Bitcoin_Digital.hwt (HWHD09, 466x466), then read it back and render it."""
import io, json, os, sys, tempfile, zipfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/hwt_format")
import hwface, pb, simulate
from PIL import Image, ImageChops, ImageDraw
L = json.load(open(H+"/layout.json")); T = "Bitcoin Digital"; S = 466
A = lambda n: Image.open(f"{H}/assets/{n}.png").convert("RGBA")
def build(path, full):
    imgs, names = [], {}
    def add(im): imgs.append(im); return f"{len(imgs):03d}"
    def a(n):
        if n not in names: names[n] = add(A(n))
        return names[n]
    xy = lambda p: [(1,p[0]),(2,p[1])]
    def image(name, p, aod=0): return [(2,1),(4,[(1,name),(2,xy(p)),(5,aod)])]
    def lst(ns, p, src, aod=0): return [(2,2),(5,[*[(1,n) for n in ns],(2,xy(p)),(3,src),(6,aod)])]
    def num(p, align, src): return [(2,3),(6,[*[(1,a(f"small_{i}")) for i in range(10)],(2,b""),(3,xy(p)),(4,align),(5,src),(6,b""),(7,0),(8,0),(13,0)])]
    dig = lambda pre, n: [a(f"{pre}_{i}") for i in range(n)]
    els = lambda field, es: [(field, [(1,i)]+e) for i, e in enumerate(es)]
    add(full.resize((274,274), Image.LANCZOS)); black = add(Image.new("RGBA",(1,1),(0,0,0,255))); prev = add(full)
    rings = []
    for lv in range(11):                        # battery ring, one frame per 10%
        r, m = A("battery_ring"), Image.new("L",(S*2,S*2))
        if lv: ImageDraw.Draw(m).pieslice([0,0,S*2,S*2], -90, -90+36*lv, fill=255)
        r.putalpha(ImageChops.multiply(r.getchannel("A"), m.resize((S,S), Image.LANCZOS))); rings.append(add(r))
    D, B, HR, ST = L["date"], L["battery"], L["heart"], L["steps"]
    bg = els(5, [image(black,(0,0)), image(a("background"),(0,0)), lst(rings,(0,0),54), image(a("logo"),L["logo"]),
        image(a("colon"),L["colon"]), image(a("slash"),D["slash"]), image(a("icon_heart"),HR["icon"]), image(a("icon_steps"),ST["icon"]),
        image(a("icon_battery"),B["icon"]), image(a("percent"),(B["value"][0]+42,B["value"][1])), image(a("aod_colon"),L["colon"],1)])
    t = []
    for aod, hp, mp in ((0,"hour","minute"),(1,"aod","aod")):
        for pre, n, p, src in ((hp,3,L["hour"][0],59),(hp,10,L["hour"][1],60),(mp,6,L["minute"][0],61),(mp,10,L["minute"][1],62)):
            t.append(lst(dig(pre,n), p, src, aod))
    t += [lst(dig("sec",6),L["second"][0],63), lst(dig("sec",10),L["second"][1],64)]
    plus = lambda p: (p[0]+14, p[1])
    d = [lst([a(f"week_{i%7}") for i in range(8)],D["week"],52),          # 1 = Monday ... 7 = Sunday
         lst(dig("small",4),D["day"],70), lst(dig("small",10),plus(D["day"]),71),
         lst(dig("small",2),D["month"],41), lst(dig("small",10),plus(D["month"]),42)]
    def widget(i, box, e, app): return (8,[(1,i),(2,0),(5,[(k+1,v) for k,v in enumerate(box)]),(6,[(1,0)]+e),(8,app)])
    w = [widget(0,(*HR["icon"],100,30),num(HR["value"],0,2),11), widget(1,(*ST["icon"],110,30),num(ST["value"],0,0),10),
         widget(2,(*B["icon"],100,30),num((B["value"][0]+42,B["value"][1]),2,9),17)]
    layer = lambda i, pv, es: (1,[(1,i),(2,0),(4,pv)]+es)
    hwface.write(path, pb.enc([layer(0,prev,bg),layer(3,b"",w),layer(2,b"",els(5,d)),layer(1,b"",els(5,t)),(2,T),(3,"Unnamed")]),
                 [hwface.encode(*hwface.from_pil(i)) for i in imgs])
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
with tempfile.TemporaryDirectory() as tmp:
    f = tmp+"/com.huawei.watchface"; full = Image.new("RGBA",(S,S),(0,0,0,255))
    for _ in range(2): build(f, full); simulate.main(f, tmp+"/n.png"); full = Image.open(tmp+"/n.png").convert("RGBA")
    simulate.main(f, tmp+"/a.png", aod=True); aod = Image.open(tmp+"/a.png")
    out = H+"/Bitcoin_Digital.hwt"
    with zipfile.ZipFile(out,"w") as z:
        for n, data in (("com.huawei.watchface",open(f,"rb").read()),("description.xml",XML.encode()),("preview/",b""),
                        ("preview/aod.jpg",jpg(aod,932)),("preview/cover.jpg",jpg(full,932)),("preview/icon_small.jpg",jpg(full,380))):
            zi = zipfile.ZipInfo(n,(2026,12,24,0,0,0)); zi.create_system = 0; dr = n.endswith("/")
            zi.external_attr = 0x41ED0010 if dr else 0x01A40000; zi.compress_type = 0 if dr else 8; z.writestr(zi,data)
    z = zipfile.ZipFile(out); assert z.testzip() is None; z.extract("com.huawei.watchface", tmp+"/x")   # round trip
    ver, lay, recs = hwface.read(tmp+"/x/com.huawei.watchface")
    for r in recs: w,h,px = hwface.decode(r); assert w*h == len(px)
    sheet = Image.new("RGBA",(1012,526),(40,40,44,255)); sheet.paste(full,(30,30)); sheet.paste(aod,(516,30)); sheet.save(H+"/preview_hwt.png")
    print("ok", len(recs), "images, layout", len(lay), "bytes, hwt", os.path.getsize(out), "raw", z.getinfo("com.huawei.watchface").file_size)

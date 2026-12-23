"""Bitcoin digital watch face, 466x466 (Huawei Watch GT Runner 2).
Draws every layer as PNG, writes layout.json, composes previews from those layers."""
import json, math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
S, K = 466, 4
OUT = os.path.dirname(os.path.abspath(__file__)); A = OUT + "/assets"; os.makedirs(A, exist_ok=True)
OR, WH, GR = (247,147,26), (255,255,255), (150,150,158)
JB = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-%s.ttf"
IN = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
font = lambda p, s: ImageFont.truetype(p, int(s*K))
new = lambda w, h, c=(0,0,0,0): Image.new("RGBA", (int(w*K), int(h*K)), c)
def save(im, name):
    im = im.resize((im.width//K, im.height//K), Image.LANCZOS); im.save(f"{A}/{name}.png"); return im
def text(name, s, w, h, f, col, stroke=0):
    im = new(w, h); d = ImageDraw.Draw(im)
    if stroke: d.text((w*K/2, h*K/2), s, font=f, fill=(0,0,0,255), stroke_width=int(stroke*K), stroke_fill=col, anchor="mm")
    else: d.text((w*K/2, h*K/2), s, font=f, fill=col, anchor="mm")
    save(im, name)
def coin_glyph(size, col):
    im = new(S, S); ImageDraw.Draw(im).text((S*K/2, S*K/2), "\u20bf", font=font(IN % "Bold", size), fill=col, anchor="mm")
    return im.rotate(-14, Image.BICUBIC)

# --- background: black, hex "blockchain" mesh fading to the rim, ghost bitcoin sign
random.seed(21)
bg = new(S, S, (0,0,0,255)); mesh = new(S, S); d = ImageDraw.Draw(mesh); r = 21
for row in range(-1, 17):
    for c in range(-1, 15):
        cx = c*r*math.sqrt(3) + (row % 2)*r*math.sqrt(3)/2; cy = row*r*1.5
        dist = math.hypot(cx-S/2, cy-S/2)/(S/2)
        a = int(max(0, dist-.35)*85)
        pts = [((cx+(r-1.5)*math.sin(i*math.pi/3))*K, (cy+(r-1.5)*math.cos(i*math.pi/3))*K) for i in range(6)]
        lit = random.random() < .10 and dist > .5
        d.polygon(pts, fill=OR+((38 if lit else 0),), outline=OR+(min(255, a*2 if lit else a),), width=K)
bg.alpha_composite(mesh)
glow = coin_glyph(330, OR+(70,)).filter(ImageFilter.GaussianBlur(22*K)); bg.alpha_composite(glow)
bg.alpha_composite(coin_glyph(330, (58,33,6,255)))
d = ImageDraw.Draw(bg)
d.ellipse([8*K, 8*K, (S-8)*K, (S-8)*K], outline=(42,30,16,255), width=7*K)   # battery track
for i in range(60):
    t = math.radians(i*6); a, b = (S/2-24, S/2-(33 if i % 5 == 0 else 28))
    d.line([(S/2+a*math.sin(t))*K, (S/2-a*math.cos(t))*K, (S/2+b*math.sin(t))*K, (S/2-b*math.cos(t))*K],
           fill=OR+(255,) if i % 5 == 0 else (85,70,52,255), width=int((2.4 if i % 5 == 0 else 1.2)*K))
save(bg, "background")
ring = new(S, S); ImageDraw.Draw(ring).ellipse([8*K, 8*K, (S-8)*K, (S-8)*K], outline=OR+(255,), width=7*K); save(ring, "battery_ring")
logo = new(46, 46); d = ImageDraw.Draw(logo); d.ellipse([0, 0, 46*K-1, 46*K-1], fill=OR+(255,))
g = new(46, 46); ImageDraw.Draw(g).text((23*K, 23*K), "\u20bf", font=font(IN % "Bold", 34), fill=WH, anchor="mm")
logo.alpha_composite(g.rotate(-14, Image.BICUBIC)); save(logo, "logo")
save(new(S, S, (0,0,0,255)), "aod_background")

# --- glyph sets
big = font(JB % "ExtraBold", 134)
for n in range(10):
    text(f"hour_{n}", str(n), 82, 112, big, WH); text(f"minute_{n}", str(n), 82, 112, big, OR)
    text(f"aod_{n}", str(n), 82, 112, font(JB % "Bold", 126), OR, 1.6)
    text(f"sec_{n}", str(n), 18, 28, font(JB % "Bold", 28), OR); text(f"small_{n}", str(n), 14, 24, font(JB % "Bold", 22), WH)
for nm, col in (("colon", WH), ("aod_colon", OR)):
    im = new(22, 112); d = ImageDraw.Draw(im)
    for y in (38, 74): d.rounded_rectangle([5*K, (y-6)*K, 17*K, (y+6)*K], 3*K, fill=col+(255,))
    save(im, nm)
text("slash", "/", 14, 24, font(JB % "Bold", 22), GR); text("percent", "%", 16, 24, font(JB % "Bold", 22), WH)
for i, w in enumerate(["CN","T2","T3","T4","T5","T6","T7"]): text(f"week_{i}", w, 36, 24, font(JB % "ExtraBold", 22), OR)

# --- icons 26x26
def icon(name, fn): im = new(26, 26); fn(ImageDraw.Draw(im)); save(im, name)
P = lambda *v: [x*K for x in v]
def heart(d): 
    pts = [(13+.72*16*math.sin(t)**3, 12-.72*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in [i*math.pi/60 for i in range(120)]]
    d.polygon([(x*K, y*K) for x, y in pts], fill=(255,69,58,255))
def shoe(d):
    d.polygon(P(2,7, 8,7, 12,12, 21,14, 24,17, 24,19, 2,19), fill=OR); d.rounded_rectangle(P(2,20.5,24,23), K, fill=WH)
def bolt(d): d.polygon(P(15,1, 5,15, 12,15, 10,25, 21,10, 14,10), fill=OR)
icon("icon_heart", heart); icon("icon_steps", shoe); icon("icon_battery", bolt)

# --- layout (x, y = top-left), shared by previews and any later packaging
L = {"canvas":[S,S], "logo":[210,42], "date":{"week":[170,102],"day":[216,102],"slash":[244,102],"month":[258,102]},
     "hour":[[52,146],[134,146]], "colon":[222,146], "minute":[[250,146],[332,146]], "second":[[215,266],[233,266]],
     "heart":{"icon":[108,310],"value":[140,311],"digits":3}, "steps":{"icon":[256,310],"value":[288,311],"digits":5},
     "battery":{"icon":[180,358],"value":[210,359],"ring":[0,0]}}
json.dump(L, open(OUT+"/layout.json","w"), indent=1)
def put(im, n, p): im.alpha_composite(Image.open(f"{A}/{n}.png").convert("RGBA"), tuple(p))
def num(im, s, p, pre="small", w=14):
    for i, c in enumerate(s): put(im, f"{pre}_{c}", (p[0]+i*w, p[1]))
def circle(im):
    m = Image.new("L", (S*K, S*K)); ImageDraw.Draw(m).ellipse([0,0,S*K-1,S*K-1], fill=255); im.putalpha(m.resize((S,S), Image.LANCZOS)); return im
def compose(h="10", m="21", s="36", wk=0, dd="03", mm="01", hr="128", st="21000", bat=79):
    im = Image.open(f"{A}/background.png").convert("RGBA")
    ringim = Image.open(f"{A}/battery_ring.png"); pm = Image.new("L", (S*K,S*K)); ImageDraw.Draw(pm).pieslice([0,0,S*K,S*K], -90, -90+3.6*bat, fill=255)
    ringim.putalpha(ImageChops.multiply(ringim.getchannel("A"), pm.resize((S,S), Image.LANCZOS))); im.alpha_composite(ringim)
    put(im,"logo",L["logo"]); D=L["date"]; put(im,f"week_{wk}",D["week"]); num(im,dd,D["day"]); put(im,"slash",D["slash"]); num(im,mm,D["month"])
    for i in (0,1): put(im,f"hour_{h[i]}",L["hour"][i]); put(im,f"minute_{m[i]}",L["minute"][i]); put(im,f"sec_{s[i]}",L["second"][i])
    put(im,"colon",L["colon"])
    for k, v in (("heart",hr),("steps",st),("battery",str(bat))): put(im,f"icon_{k}",L[k]["icon"]); num(im,v,(L[k]["value"][0]+(14*(3-len(v)) if k=="battery" else 0),L[k]["value"][1]))
    put(im,"percent",(L["battery"]["value"][0]+42, L["battery"]["value"][1])); return circle(im)
def aod(h="10", m="21"):
    im = Image.open(f"{A}/aod_background.png").convert("RGBA")
    for i in (0,1): put(im,f"aod_{h[i]}",L["hour"][i]); put(im,f"aod_{m[i]}",L["minute"][i])
    put(im,"aod_colon",L["colon"]); return circle(im)
p, q = compose(), aod(); p.save(OUT+"/preview.png"); q.save(OUT+"/preview_aod.png")
sheet = Image.new("RGBA", (1012, 526), (40,40,44,255)); sheet.alpha_composite(p,(30,30)); sheet.alpha_composite(q,(516,30)); sheet.save(OUT+"/preview_both.png")
print(len(os.listdir(A)), "assets; AOD lit px %.1f%%" % (100*sum(q.convert("L").histogram()[30:])/S/S))

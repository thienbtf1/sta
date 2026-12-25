"""Twelve small coin badges, drawn from simple shapes (100x100 grid)."""
import math
from PIL import Image, ImageDraw, ImageFont
IN = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
ORDER = ["BTC","ETH","BNB","SOL","ZEC","HYPE","NEAR","LINK","SUI","UNI","PUMP","PEPE"]
W, B = (255,255,255,255), (0,0,0,255)
def coin(name, px, k=8):
    n = px*k; im = Image.new("RGBA",(n,n),(0,0,0,0)); d = ImageDraw.Draw(im); s = n/100
    P = lambda *v: [(v[i]*s, v[i+1]*s) for i in range(0,len(v),2)]
    disc = lambda c: d.ellipse([0,0,n-1,n-1], fill=c)
    line = lambda c, w, *v: d.line(P(*v), fill=c, width=int(w*s), joint="curve")
    def ell(x, y, a, b, c): d.ellipse([(x-a)*s,(y-b)*s,(x+a)*s,(y+b)*s], fill=c)
    if name == "BTC":
        disc((247,147,26,255)); g = Image.new("RGBA",(n,n),(0,0,0,0))
        ImageDraw.Draw(g).text((n/2,n/2),"\u20bf",font=ImageFont.truetype(IN % "Bold",int(74*s)),fill=W,anchor="mm"); im.alpha_composite(g.rotate(-14,Image.BICUBIC))
    elif name == "ETH":
        disc((98,126,234,255)); d.polygon(P(50,12,50,40,26,51),fill=(235,238,255,255)); d.polygon(P(50,12,74,51,50,40),fill=(195,205,250,255))
        d.polygon(P(26,51,50,40,50,65),fill=(200,210,250,255)); d.polygon(P(74,51,50,40,50,65),fill=(150,168,240,255))
        d.polygon(P(26,57,50,71,50,89),fill=(235,238,255,255)); d.polygon(P(74,57,50,71,50,89),fill=(195,205,250,255))
    elif name == "BNB":
        disc((243,186,47,255)); q = lambda x,y,r: d.polygon(P(x,y-r,x+r,y,x,y+r,x-r,y),fill=W)
        for x,y in ((50,50),(22,50),(78,50)): q(x,y,9.5)
        for f in (1,-1): line(W,12,30,50-f*12,50,50-f*32,70,50-f*12)
    elif name == "SOL":
        disc((18,14,30,255)); c = ((20,241,149,255),(100,150,220,255),(153,69,255,255))
        for i,y in enumerate((26,43,60)): f = 9 if i != 1 else -9; d.polygon(P(27+f/2+4,y,77+f/2-4+4,y,73-f/2-0,y+13,23-f/2,y+13),fill=c[i])
    elif name == "ZEC":
        disc((244,183,40,255)); ell(50,50,39,39,(35,31,32,255)); y=(244,183,40,255); line(y,9,33,34,66,34,35,66,68,66); line(y,8,50,21,50,34); line(y,8,50,66,50,79)
    elif name == "HYPE":
        disc((7,39,35,255)); c=(151,252,228,255); ell(32,50,17,25,c); ell(68,50,17,25,c); d.polygon(P(30,40,50,47,70,40,70,60,50,53,30,60),fill=c)
    elif name == "NEAR":
        disc((0,236,151,255)); line(B,10,31,74,31,26,69,74,69,26)
    elif name == "LINK":
        disc((42,90,218,255)); h=[]
        for i in range(7): h += [50+28*math.sin(i*math.pi/3),50-28*math.cos(i*math.pi/3)]
        line(W,12,*h,*h[2:4])
    elif name == "SUI":
        disc((77,162,255,255)); v=[50,14]
        for a in range(-30,211,10): t=math.radians(a); v += [50+25*math.cos(t),60+25*math.sin(t)]
        d.polygon(P(*v),fill=W); d.arc([36*s,46*s,64*s,74*s],20,150,fill=(77,162,255,255),width=int(7*s))
    elif name == "UNI":
        disc((255,0,122,255)); d.polygon(P(20,12,46,34,38,40),fill=W); d.polygon(P(38,34,58,30,74,42,80,62,74,86,42,86,50,70,44,62,30,66,22,58,34,46),fill=W); ell(46,47,4,4,(255,0,122,255))
        line((255,150,200,255),6,62,38,68,52,66,70)
    elif name == "PUMP":
        disc((24,60,44,255)); g=Image.new("RGBA",(n,n),(0,0,0,0)); e=ImageDraw.Draw(g)
        e.rounded_rectangle([14*s,33*s,86*s,67*s],17*s,fill=W); e.rounded_rectangle([14*s,33*s,60*s,67*s],17*s,fill=(86,211,140,255)); e.rectangle([50*s,33*s,62*s,67*s],fill=W)
        im.alpha_composite(g.rotate(45,Image.BICUBIC))
    elif name == "PEPE":
        disc((60,130,60,255)); g=(110,180,85,255); ell(50,58,36,30,g); ell(34,36,18,16,g); ell(68,36,18,16,g)
        for x in (35,69): ell(x,40,14,9,W); ell(x+4,40,6,7,B)
        line((165,70,45,255),9,22,68,45,74,78,67)
    m = Image.new("L",(n,n),0); ImageDraw.Draw(m).ellipse([0,0,n-1,n-1],fill=255); a = Image.new("RGBA",(n,n),(0,0,0,0)); a.paste(im,(0,0),m)
    return a.resize((px,px),Image.LANCZOS)

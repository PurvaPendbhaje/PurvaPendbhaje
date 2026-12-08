from pathlib import Path
from math import sin, cos, pi, hypot
from random import Random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
W, H = 1000, 360
FRAMES = 40

# The agent's official face icon is a reliable close-up crop.
portrait = Image.open(ASSETS / 'reyna-face.png').convert('RGBA')
portrait = portrait.crop(portrait.getbbox())
portrait = ImageOps.contain(portrait, (430, 405), Image.Resampling.LANCZOS)
px, py = 800 - portrait.width // 2, H - portrait.height + 22


def font(size, bold=False, mono=False):
    candidates = ([r'C:\Windows\Fonts\consola.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'] if mono else
                  [r'C:\Windows\Fonts\bahnschrift.ttf', r'C:\Windows\Fonts\segoeuib.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if bold else
                  [r'C:\Windows\Fonts\segoeui.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'])
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)

f_tag = font(13, mono=True)
f_name = font(54, bold=True)
f_role = font(20, bold=True)
f_small = font(15)
f_mono = font(13, mono=True)

# Static tactical background with a violet energy field.
base = Image.new('RGB', (W, H))
pixels = base.load()
for y in range(H):
    for x in range(W):
        glow = max(0, 1 - hypot((x - 820) / 440, (y - 170) / 265)) ** 1.7
        pixels[x, y] = (int(10 + 66*glow), int(10 + 9*glow), int(23 + 90*glow))
base = base.convert('RGBA')
d = ImageDraw.Draw(base)
for x in range(0, W, 40):
    d.line((x, 0, x, H), fill=(30, 23, 48, 255))
for y in range(0, H, 40):
    d.line((0, y, W, y), fill=(30, 23, 48, 255))
# Angular tactical panels.
d.polygon([(0,0),(620,0),(570,360),(0,360)], fill='#100d1d')
d.line([(620,0),(570,360)], fill='#67319a', width=2)
d.line([(20,56),(20,20),(190,20)], fill='#b65af5', width=2)
d.line([(810,20),(980,20),(980,56)], fill='#b65af5', width=2)
d.line([(20,304),(20,340),(190,340)], fill='#b65af5', width=2)
d.line([(810,340),(980,340),(980,304)], fill='#b65af5', width=2)

rng = Random(11)
particles = [(rng.uniform(610, 980), rng.uniform(15, 350), rng.uniform(8, 32), rng.uniform(0, 2*pi), rng.uniform(1.0, 3.1)) for _ in range(40)]
frames = []
for i in range(FRAMES):
    t = 2*pi*i/FRAMES
    frame = base.copy()
    energy = Image.new('RGBA', (W,H))
    ed = ImageDraw.Draw(energy)
    # Pulsing soul orb and elliptical energy rings behind Reyna.
    pulse = (1 + sin(t))/2
    for r in (94, 123, 152):
        r2 = r + 7*sin(t+r/50)
        ed.ellipse((800-r2, 175-r2, 800+r2, 175+r2), outline=(171,65,250,int(72+75*pulse)), width=3)
    for x,y,a,p,r in particles:
        xx = x + a*sin(t+p)
        yy = y + a*cos(t+p)
        ed.ellipse((xx-r,yy-r,xx+r,yy+r), fill=(224,132,255, int(120+100*(1+sin(t+p))/2)))
    frame = Image.alpha_composite(frame, energy.filter(ImageFilter.GaussianBlur(7)))
    frame = Image.alpha_composite(frame, energy)
    # Purple outline around the unmodified character art.
    silhouette = Image.new('RGBA', (W,H))
    silhouette.paste((166,55,255,255), (px,py,px+portrait.width,py+portrait.height), portrait.getchannel('A'))
    frame = Image.alpha_composite(frame, silhouette.filter(ImageFilter.GaussianBlur(12)))
    frame.alpha_composite(portrait, (px,py))
    d = ImageDraw.Draw(frame)
    # Foreground text, kept separate from the artwork.
    d.text((47,43),'VALORANT // AGENT DOSSIER',font=f_tag,fill='#ff6479')
    d.text((44,85),'PURVA',font=f_name,fill='#f8f0ff')
    d.text((44,141),'PENDBHAJE',font=f_name,fill='#f8f0ff')
    d.line((47,215,505,215),fill='#6d329c',width=2)
    scan = int(47+458*(1+sin(t))/2)
    d.line((max(47,scan-60),215,scan,215),fill='#f0a5ff',width=3)
    d.text((47,232),'AI / ML ENGINEERING  |  DATA SCIENCE',font=f_role,fill='#d8b4fe')
    d.text((47,266),'Agentic AI / Machine Learning / Generative AI',font=f_small,fill='#b8a9d2')
    d.rectangle((47,301,329,327),outline='#9b4dd0',width=1,fill='#221134')
    d.ellipse((56,310,64,318),fill=(int(170+70*pulse),int(75+75*pulse),255))
    d.text((74,307),'EMPRESS PROTOCOL // ONLINE',font=f_mono,fill='#f2cbff')
    d.rectangle((878,303,974,333),fill='#171024',outline='#8549b2')
    d.text((890,311),'REYNA // 11',font=f_mono,fill='#e8c3ff')
    frames.append(frame.convert('RGB').quantize(colors=128))

out = ASSETS / 'empress-banner.gif'
frames[0].save(out, save_all=True, append_images=frames[1:], duration=85, loop=0, optimize=True, disposal=2)
print(f'Created {out} ({out.stat().st_size / 1024:.0f} KB)')

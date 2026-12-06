"""Ziviro v2 – cleanes Editorial-Design: Schriften, Logo, App-Screens, Deko, Klang, Video."""
import math, os, wave, subprocess, shutil
import numpy as np
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from playwright.sync_api import sync_playwright

ROOT = "/home/claude/wegstern/routinio4"
A = f"{ROOT}/assets"; IMG, MEDIA, FONTS = f"{A}/img", f"{A}/media", f"{A}/fonts"
TMP = "/home/claude/wegstern/build/ztmp"
for d in (IMG, MEDIA, FONTS, TMP, f"{A}/css", f"{A}/js"): os.makedirs(d, exist_ok=True)

INK, INDIGO, LIME, CORAL, PAPER = "#111111", "#4B3FE0", "#C8F560", "#FF6A4D", "#F5F4F0"
IF = "/usr/share/fonts/opentype/inter"

# ---------- Schriften: Inter + Inter Display (OFL 1.1), selbst gehostet ----------
U = "U+0020-007E,U+00A0-00FF,U+0131,U+0152-0153,U+2009,U+2013-2014,U+2018-201E,U+2022,U+2026,U+20AC,U+2190-2193,U+2197,U+2212,U+2713,U+00A7"
for src, out in (("Inter-Regular", "inter-400"), ("Inter-Medium", "inter-500"), ("Inter-SemiBold", "inter-600"),
                 ("InterDisplay-Medium", "interdisplay-500"), ("InterDisplay-SemiBold", "interdisplay-600")):
    subprocess.run(["pyftsubset", f"{IF}/{src}.otf", f"--unicodes={U}", "--flavor=woff", "--layout-features=kern,liga,calt,tnum,ss01,cv11",
                    f"--output-file={FONTS}/{out}.woff"], check=True)
lic = open("/usr/share/doc/fonts-inter/copyright").read()
open(f"{FONTS}/OFL-Inter.txt", "w").write("Copyright (c) 2016-2023 The Inter Project Authors (https://github.com/rsms/inter)\n\n" + lic[lic.index("License: OFL-1.1"):])

# ---------- Text als Pfad ----------
DISP = TTFont(f"{IF}/InterDisplay-Bold.otf")
def text_path(font, text, size, x0=0, base=0, track=0.0):
    gs, cmap = font.getGlyphSet(), font.getBestCmap(); s = size / font["head"].unitsPerEm
    x, d, pos = x0, [], []
    for ch in text:
        g = cmap[ord(ch)]; pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x, base)))
        d.append(pen.getCommands()); pos.append((ch, x)); x += gs[g].width * s + track
    return " ".join(d), x - track, pos

def i_dot(font, size):
    gs, cmap = font.getGlyphSet(), font.getBestCmap(); s = size / font["head"].unitsPerEm
    rec = DecomposingRecordingPen(gs); gs[cmap[ord("i")]].draw(rec)
    cons, cur = [], []
    for op, args in rec.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"): cons.append(cur); cur = []
    def bb(c):
        pts = [p for _, a in c for p in a if isinstance(p, tuple)]
        return min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)
    b = max((bb(c) for c in cons), key=lambda q: q[1])
    return (b[0] + b[2]) / 2 * s, -(b[1] + b[3]) / 2 * s, (b[2] - b[0]) / 2 * s

def wordmark(size, base, x0, col, dots):
    d, w, pos = text_path(DISP, "zıvıro", size, x0, base, track=-size * 0.02)
    cx, cy, r = i_dot(DISP, size); out, k = f'<path d="{d}" fill="{col}"/>', 0
    for ch, x in pos:
        if ch == "ı":
            out += f'<circle cx="{x + cx:.2f}" cy="{base + cy:.2f}" r="{r * 1.18:.2f}" fill="{dots[k]}"/>'; k += 1
    return out, w

# ---------- Bildmarke ----------
def arc(cx, cy, r, a0, a1):
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    return f"M{x0:.2f} {y0:.2f} A{r} {r} 0 0 1 {x1:.2f} {y1:.2f}"
def ring(cx=32, cy=32, r=19, w=6.5, done=LIME, today=CORAL, gap=8):
    seg = 360 / 7
    return "".join(f'<path d="{arc(cx, cy, r, -90 + i*seg + gap/2, -90 + (i+1)*seg - gap/2)}" fill="none" stroke="{today if i == 6 else done}" stroke-width="{w}"/>' for i in range(7))
def bildmarke(pid="bm"):
    return (f'<defs><linearGradient id="{pid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5B4FF0"/><stop offset="1" stop-color="#3527B8"/></linearGradient></defs>'
            f'<rect x="2" y="2" width="60" height="60" rx="18" fill="url(#{pid})"/>{ring()}'
            '<path d="M24.5 32.5 L30 38 L40.5 26.5" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
def svg(path, vb, inner, title=None):
    t = f'<title id="t">{title}</title>' if title else ""
    r = ' role="img" aria-labelledby="t"' if title else ""
    open(path, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{r}>{t}{inner}</svg>')

svg(f"{IMG}/bildmarke.svg", "0 0 64 64", bildmarke(), "Bildmarke von Ziviro: Ring aus sieben Segmenten mit Haken in der Mitte")
shutil.copy(f"{IMG}/bildmarke.svg", f"{ROOT}/favicon.svg")
wm, ww = wordmark(56, 52, 0, INK, [INDIGO, CORAL])
svg(f"{IMG}/wortmarke.svg", f"-2 0 {ww + 4:.0f} 66", wm, "Wortmarke ZIVIRO")
wm2, ww2 = wordmark(56, 52, 0, "#FFFFFF", [LIME, CORAL])
svg(f"{IMG}/wortmarke-hell.svg", f"-2 0 {ww2 + 4:.0f} 66", wm2)
for name, col, dots in (("logo.svg", INK, [INDIGO, CORAL]), ("logo-hell.svg", "#FFFFFF", [LIME, CORAL])):
    w, wl = wordmark(38, 44, 74, col, dots)
    svg(f"{IMG}/{name}", f"0 0 {wl + 4:.0f} 64", bildmarke(name[:6]) + w)
# Deko-Ring (ohne Hintergrund) für die Bühnenflächen
svg(f"{IMG}/ring-deko.svg", "0 0 64 64", ring(r=24, w=8, done="#FFFFFF", today=LIME))

# ---------- App-Screens (helles, cleanes UI) ----------
CSS = f"""@font-face{{font-family:I;font-weight:400;src:url({FONTS}/inter-400.woff)}}@font-face{{font-family:I;font-weight:500;src:url({FONTS}/inter-500.woff)}}
@font-face{{font-family:I;font-weight:600;src:url({FONTS}/inter-600.woff)}}@font-face{{font-family:D;font-weight:600;src:url({FONTS}/interdisplay-600.woff)}}
body{{margin:0;background:transparent;font-family:I;color:{INK}}}
.ph{{width:360px;height:760px;border-radius:56px;background:#0B0B0D;padding:10px;box-sizing:border-box}}
.s{{background:#fff;border-radius:46px;height:100%;overflow:hidden;padding:22px 22px;box-sizing:border-box;position:relative}}
.top{{display:flex;justify-content:space-between;font-size:12.5px;font-weight:600;margin:2px 6px 22px}}
h1{{font-family:D;font-weight:600;font-size:32px;letter-spacing:-.03em;margin:0}}.sub{{color:#6B6B6B;font-size:13.5px;margin:4px 0 18px}}
.row{{display:flex;align-items:center;gap:12px;background:#F4F4F6;border-radius:20px;padding:13px 14px;margin-bottom:9px}}
.n{{flex:1;font-weight:600;font-size:15px}}.n small{{display:block;font-weight:400;color:#6B6B6B;font-size:12.5px;margin-top:1px}}
.c{{width:30px;height:30px;border-radius:50%;border:2px solid #CFCFD6;box-sizing:border-box;position:relative;flex:none}}
.c.on{{background:{INDIGO};border-color:{INDIGO}}}.c.on::after{{content:"";position:absolute;left:9px;top:5px;width:6px;height:11px;border:solid #fff;border-width:0 2.5px 2.5px 0;transform:rotate(45deg)}}
.st{{font-size:12.5px;font-weight:600;color:#6B6B6B}}
.week{{display:flex;justify-content:space-between;margin-bottom:18px}}.d{{text-align:center;font-size:11px;color:#6B6B6B;width:36px}}
.d b{{display:block;margin:6px auto 0;width:32px;height:32px;line-height:32px;border-radius:50%;background:#F4F4F6;color:{INK};font-size:12.5px}}
.d.ok b{{background:{INK};color:#fff}}.d.now b{{background:#fff;border:2px solid {CORAL};line-height:28px}}
.tab{{position:absolute;left:22px;right:22px;bottom:20px;display:flex;justify-content:space-around;font-size:11.5px;color:#8A8A8A;font-weight:500}}.tab b{{color:{INK}}}
.big{{font-family:D;font-weight:600;font-size:64px;letter-spacing:-.04em;line-height:1}}
.grid{{display:grid;grid-template-columns:repeat(15,1fr);gap:4px;margin:14px 0 18px}}.grid i{{aspect-ratio:1;border-radius:4px;background:#EEEEF2}}
.kpis{{display:grid;grid-template-columns:1fr 1fr;gap:9px}}.kpi{{background:#F4F4F6;border-radius:18px;padding:14px}}.kpi b{{display:block;font-family:D;font-size:26px;letter-spacing:-.03em}}.kpi span{{font-size:12px;color:#6B6B6B}}
.days{{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin:16px 0 18px}}.days i{{aspect-ratio:1;border-radius:50%;background:#F4F4F6;font-style:normal;font-size:11.5px;display:grid;place-items:center;color:#6B6B6B;font-weight:500}}
.days i.ok{{background:{LIME};color:{INK}}}.days i.now{{background:#fff;border:2px solid {CORAL};color:{INK}}}
.task{{background:{INK};color:#fff;border-radius:22px;padding:16px}}.task small{{color:#BDBDBD;font-size:12px}}.task p{{margin:6px 0 0;font-weight:600;font-size:16px;line-height:1.35}}
.bar{{height:8px;border-radius:8px;background:#EEEEF2;margin-top:8px}}.bar i{{display:block;height:100%;width:60%;border-radius:8px;background:{INDIGO}}}
"""
top = '<div class="top"><span>9:41</span><span>●●● 100 %</span></div>'
tab = lambda act: '<div class="tab">' + "".join(f"<b>{t}</b>" if t == act else f"<span>{t}</span>" for t in ["Heute", "Statistik", "Challenges", "Profil"]) + "</div>"
rows = [("Wasser trinken", "2 Liter", "12", 1), ("10 Minuten lesen", "Vor dem Schlafen", "42", 1), ("Vokabeln", "15 Minuten", "18", 1),
        ("Laufen", "3× pro Woche", "5", 0), ("Kein Handy nach 22 Uhr", "Täglich", "3", 0)]
s_heute = (top + '<h1>Heute</h1><div class="sub">Mittwoch · 3 von 5 erledigt</div><div class="week">'
  + "".join(f'<div class="d {c}">{d}<b>{n}</b></div>' for d, n, c in [("Mo",1,"ok"),("Di",2,"ok"),("Mi",3,"now"),("Do",4,""),("Fr",5,""),("Sa",6,""),("So",7,"")]) + "</div>"
  + "".join(f'<div class="row"><div class="n">{a}<small>{b}</small></div><span class="st">{st} T</span><div class="c {"on" if on else ""}"></div></div>' for a, b, st, on in rows) + tab("Heute"))
import random; rnd = random.Random(3)
cells = ""
for i in range(105):
    v = rnd.random() + (i % 15) / 25
    col = "#EEEEF2" if v < .35 else "#C9C4FA" if v < .6 else "#8E84F3" if v < .85 else INDIGO
    cells += f'<i style="background:{col}"></i>'
s_stat = (top + '<h1>Laufen</h1><div class="sub">3× pro Woche · seit März</div><div class="big">42</div><div class="sub" style="margin-top:6px">Tage aktuelle Serie</div>'
  + f'<div class="grid">{cells}</div><div class="kpis"><div class="kpi"><b>86 %</b><span>Quote, 90 Tage</span></div><div class="kpi"><b>58</b><span>Längste Serie</span></div>'
  + '<div class="kpi"><b>Di</b><span>Bester Tag</span></div><div class="kpi"><b>2</b><span>Joker übrig</span></div></div>' + tab("Statistik"))
days = "".join(f'<i class="{"ok" if n < 18 else "now" if n == 18 else ""}">{n}</i>' for n in range(1, 31))
s_chal = (top + '<h1>30 Tage Fokus</h1><div class="sub">Challenge · Tag 18 von 30</div><div class="bar"><i></i></div>'
  + f'<div class="days">{days}</div><div class="task"><small>Heutige Aufgabe</small><p>Handy um 21:30 in die Lade – und 10 Minuten lesen.</p></div>' + tab("Challenges"))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 380, "height": 780}, device_scale_factor=2)
    for name, body in (("screen-heute", s_heute), ("screen-statistik", s_stat), ("screen-challenge", s_chal)):
        open(f"{TMP}/{name}.html", "w").write(f'<!doctype html><html lang="de"><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="ph"><div class="s">{body}</div></div></body></html>')
        pg.goto(f"file://{TMP}/{name}.html"); pg.wait_for_timeout(400)
        pg.locator(".ph").screenshot(path=f"{TMP}/{name}.png", omit_background=True)
        im = Image.open(f"{TMP}/{name}.png")
        im.save(f"{IMG}/{name}.webp", quality=90)
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(f"{IMG}/{name}-360.webp", quality=90)
    for size, out in ((180, f"{ROOT}/apple-touch-icon.png"), (512, f"{IMG}/bildmarke-512.png")):
        pg2 = b.new_page(viewport={"width": size, "height": size}); pg2.goto(f"file://{IMG}/bildmarke.svg"); pg2.wait_for_timeout(200)
        pg2.screenshot(path=out, omit_background=True); pg2.close()
    b.close()

# ---------- Klang ----------
SR = 44100
def marimba(f, dur, amp, dec=6.0):
    t = np.arange(int(SR * dur)) / SR
    s = (np.sin(2*np.pi*f*t)*np.exp(-dec*t) + .35*np.sin(2*np.pi*f*4*t)*np.exp(-dec*3*t) + .12*np.sin(2*np.pi*f*9.9*t)*np.exp(-dec*6*t) + .2*np.sin(2*np.pi*f*2*t)*np.exp(-dec*1.5*t))
    return amp * s * np.minimum(1, t / .003)
def place(buf, s, at): i = int(at*SR); buf[i:i+len(s)] += s[:len(buf)-i]
def wav(path, buf):
    buf = buf / np.max(np.abs(buf)) * .85; f = int(.04*SR); buf[-f:] *= np.linspace(1, 0, f)
    with wave.open(path, "w") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf*32767).astype("<i2").tobytes())
def jingle(buf, t0):
    place(buf, marimba(392.0, .9, .55, 7), t0); place(buf, marimba(523.25, .9, .55, 7), t0 + .17)
    place(buf, marimba(783.99, 1.8, .7, 2.6), t0 + .34); place(buf, marimba(783.99*1.26, 1.6, .18, 3.0), t0 + .36)
kb = np.zeros(int(SR*2.4)); jingle(kb, .03); wav(f"{TMP}/klangmarke.wav", kb)
fx = np.zeros(int(SR*.6)); place(fx, marimba(1046.5, .5, .6, 9), 0); place(fx, marimba(1568, .45, .35, 10), .06); wav(f"{TMP}/check.wav", fx)
for n in ("klangmarke", "check"):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{TMP}/{n}.wav", "-b:a", "128k", f"{MEDIA}/{n}.mp3"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{TMP}/{n}.wav", "-c:a", "libopus", "-b:a", "96k", f"{MEDIA}/{n}.ogg"], check=True)

# ---------- Video: Logo-Animation mit Ton (clean, hell) ----------
seg = 360 / 7
segs = "".join(f'<path class="sg" d="{arc(32, 32, 19, -90 + i*seg + 4, -90 + (i+1)*seg - 4)}" fill="none" stroke="{CORAL if i == 6 else LIME}" stroke-width="6.5"/>' for i in range(7))
wv, wvw = wordmark(130, 118, 0, INK, [INDIGO, CORAL])
anim = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:I;font-weight:500;src:url({FONTS}/inter-500.woff)}}
html,body{{margin:0;width:1280px;height:720px;overflow:hidden;background:{PAPER};font-family:I}}
#mark{{position:absolute;width:280px;height:280px;left:500px;top:200px}}
#word{{position:absolute;left:520px;top:262px;width:{wvw:.0f}px;opacity:0}}
#slog{{position:absolute;left:526px;top:420px;color:#555;font-size:32px;font-weight:500;letter-spacing:-.01em;opacity:0}}
</style></head><body>
<svg id="mark" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5B4FF0"/><stop offset="1" stop-color="#3527B8"/></linearGradient></defs>
<rect x="2" y="2" width="60" height="60" rx="18" fill="url(#g)"/>{segs}
<path id="chk" d="M24.5 32.5 L30 38 L40.5 26.5" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>
<svg id="word" viewBox="-2 0 {wvw + 4:.0f} 150">{wv}</svg>
<div id="slog">Jeden Tag ein Häkchen.</div>
<script>
const e=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),3);
const pop=(t,t0,d=.3)=>{{const x=(t-t0)/d;if(x<=0)return 0;if(x>=1)return 1;return e(x)*(1+.18*Math.sin(Math.PI*x));}};
function render(t){{
 const m=document.getElementById('mark'); const b=pop(t,.2,.5);
 m.style.transform=`translateX(${{-330*e((t-2.2)/.7)}}px) scale(${{.3+.7*b}})`; m.style.opacity=Math.min(1,b*1.5);
 document.querySelectorAll('.sg').forEach((s,i)=>{{const p=pop(t,.55+i*.12,.25);s.style.opacity=p;}});
 document.getElementById('chk').style.strokeDashoffset=1-e((t-1.4)/.45);
 const w=document.getElementById('word'); const a=e((t-2.4)/.6); w.style.opacity=a; w.style.transform=`translateX(${{(1-a)*50}}px)`;
 const s=document.getElementById('slog'); const a2=e((t-3.1)/.6); s.style.opacity=a2; s.style.transform=`translateY(${{(1-a2)*14}}px)`;
}}
</script></body></html>"""
open(f"{TMP}/anim.html", "w").write(anim)
fr = f"{TMP}/frames"; shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
FPS, DUR = 30, 6.0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1280, "height": 720}); pg.goto(f"file://{TMP}/anim.html"); pg.wait_for_timeout(500)
    for i in range(int(FPS*DUR)): pg.evaluate(f"render({i/FPS})"); pg.screenshot(path=f"{fr}/f{i:04d}.png")
    b.close()
vb = np.zeros(int(SR*DUR)); jingle(vb, 1.40)
for i in range(7): place(vb, marimba(1800, .08, .05, 40), .55 + i*.12)
wav(f"{TMP}/video.wav", vb)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{fr}/f%04d.png", "-i", f"{TMP}/video.wav", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", "-shortest", f"{MEDIA}/logo-animation.mp4"], check=True)
Image.open(f"{fr}/f{int(FPS*5):04d}.png").convert("RGB").save(f"{MEDIA}/logo-animation-poster.jpg", quality=88)
open(f"{MEDIA}/logo-animation.de.vtt", "w", encoding="utf-8").write("WEBVTT\n\n1\n00:00:00.500 --> 00:00:01.350\n[Sieben leise Klicks]\n\n2\n00:00:01.400 --> 00:00:03.000\n[Klangmarke: drei aufsteigende, helle Marimba-Töne]\n\n3\n00:00:03.000 --> 00:00:06.000\n[Ton klingt aus, Stille]\n")
print("Medien v2 fertig")

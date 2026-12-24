"""Modern bathroom transformation v2 — Art Deco style adapted from
Lemo-Opuscar (lemomo-ai/lemo-opuscar, styles/art-deco/STYLE.md):
warm black lacquer, engraved gold line, emerald accent, sunburst,
stepped arch frame, symmetric split-door transitions, counted bulbs.
1080x1920, 30fps. Voice: ElevenLabs Allan (75JSsQU5gqeYrT6IVFDv),
sped 1.38x, timings from faster-whisper word timestamps / 1.38.
"""
import subprocess, os, math, random, wave, struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BASE = os.path.expanduser("~/workspace/video-projects/series-reno/ep-modern-v2")
OUT = os.path.expanduser("~/workspace/your_files/reno-series/modern-transformation-v2.mp4")
COVER = os.path.expanduser("~/workspace/your_files/reno-series/modern-transformation-v2-cover.jpg")
FB = "/usr/share/fonts/truetype/noto/NotoKufiArabic-ExtraBold.ttf"
FM = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Medium.ttf"
FL = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BLACK = (18, 15, 11); EMERALD = (11, 61, 46); EMERALD2 = (16, 92, 70)
GOLD = (201, 162, 75); GOLD_L = (240, 214, 140); GOLD_D = (122, 94, 38)
IVORY = (245, 238, 220); NAVY = (0, 51, 102); COPPER = (217, 119, 54)

A = os.path.join(BASE, "assets")
F = ["media-generation-brand-new-unique-vertical-9-16-0-6a2c3e5d-5b78-4b31-81da-13eee7978198.webp",  # old
     "media-generation-brand-new-unique-vertical-9-16-0-6c46cca4-01c4-4a9d-9a26-faf678ff5234.webp",  # demolition
     "media-generation-brand-new-unique-vertical-9-16-0-9979eaf9-04ce-4b27-8fe7-e751d72ddc2f.webp",  # plumbing
     "media-generation-brand-new-unique-vertical-9-16-0-1ef2578b-93d6-45a6-a549-c4b0aae67f65.webp",  # waterproofing
     "tiling.jpg",   # porcelain installation (landscape, panned crop)
     "after.jpg"]    # modern result (landscape, panned crop)
imgs = [Image.open(os.path.join(A, f)).convert("RGB") for f in F]

# scene starts: whisper word times / 1.38
starts = [0, 3.72, 7.83, 11.78, 15.51, 20.17, 24.97, 29.33]
end = 42.39
segs = [starts[i + 1] - starts[i] for i in range(len(starts) - 1)] + [end - starts[-1]]
total = end

def clamp(v): return max(0.0, min(1.0, v))
def ease(v): v = clamp(v); return 1 - (1 - v) ** 3
def easeio(v): v = clamp(v); return v * v * (3 - 2 * v)

_cache = {}
def T(text, size, color, font=FB, rtl=True):
    k = (text, size, color, font)
    if k in _cache: return _cache[k]
    f = ImageFont.truetype(font, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    kw = dict(direction="rtl", language="ar") if rtl else {}
    w = int(tmp.textlength(text, font=f, **kw)) + 90; h = int(size * 2.1)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((w / 2, h / 2), text, font=f, fill=color + (255,), anchor="mm", **kw)
    _cache[k] = im; return im

def paste(base, layer, cx, cy, alpha=1, dx=0, dy=0, scale=1, rot=0):
    if alpha <= 0: return
    im = layer
    if scale != 1: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(im, (int(cx - im.width / 2 + dx), int(cy - im.height / 2 + dy)))

FX0, FY0, FX1, FY1 = 96, 330, 984, 1106  # stepped-arch photo window

def img_frame(img, t, dur, panx, pany, box=(FX0, FY0, FX1, FY1), zoom0=1.06, cxfrac=0.5):
    x0, y0, x1, y1 = box; fw, fh = x1 - x0, y1 - y0
    p = t / max(dur, 0.01); scale = zoom0 + 0.10 * p
    sw, sh = img.size; ar = fw / fh
    cw = min(sw, int(sh * ar)); ch = int(cw / ar)
    cw = int(cw / scale); ch = int(ch / scale)
    cx = sw * cxfrac + panx * (p - 0.5) * sw * 0.16
    cy = sh * 0.46 + pany * (p - 0.5) * sh * 0.12
    a = int(max(0, min(sw - cw, cx - cw / 2))); b = int(max(0, min(sh - ch, cy - ch / 2)))
    return img.crop((a, b, a + cw, b + ch)).resize((fw, fh), Image.LANCZOS).convert("RGBA")

# pre-rendered rotating sunburst (independent background layer)
def make_sunburst():
    S = 1500; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = cy = S // 2
    for i in range(36):
        a0 = math.radians(i * 10); a1 = math.radians(i * 10 + 4.5)
        col = EMERALD + (64,) if i % 2 else GOLD_D + (38,)
        d.polygon([(cx, cy), (cx + S * math.cos(a0), cy + S * math.sin(a0)),
                   (cx + S * math.cos(a1), cy + S * math.sin(a1))], fill=col)
    return im.filter(ImageFilter.GaussianBlur(2))
SUN = make_sunburst()

def gold_line(d, x0, y0, x1, y1, wdt=4):
    d.line([(x0, y0 + 2), (x1, y1 + 2)], fill=(0, 0, 0, 200), width=wdt + 3)
    d.line([(x0, y0), (x1, y1)], fill=GOLD + (255,), width=wdt)
    d.line([(x0, y0 - 2), (x1, y1 - 2)], fill=GOLD_L + (160,), width=1)

def stepped_frame(d, grow=1.0):
    # stepped arch / ziggurat frame around photo window, gold keylines
    for k, (off, wdt) in enumerate([(0, 5), (16, 2), (34, 3)]):
        x0, y0, x1, y1 = FX0 - off, FY0 - off, FX1 + off, FY1 + off
        step = 46 - k * 10
        pts = [(x0, y1), (x0, y0 + step), (x0 + step, y0 + step), (x0 + step, y0),
               (x1 - step, y0), (x1 - step, y0 + step), (x1, y0 + step), (x1, y1)]
        d.line(pts + [pts[0]], fill=(GOLD if k != 1 else GOLD_D) + (255,), width=wdt, joint="curve")
    # corner chevrons
    for sx in (-1, 1):
        cx = W // 2 + sx * (FX1 - FX0) // 2
        for j in range(3):
            y = FY1 + 52 + j * 20
            d.line([(cx - 34, y), (cx, y + 14), (cx + 34, y)], fill=GOLD + (220 - j * 60,), width=4)

def bulbs(img, gt, seg):
    # counted bulbs along top arch, igniting one by one then chasing
    d = ImageDraw.Draw(img); n = 11
    for i in range(n):
        x = 150 + i * (W - 300) / (n - 1)
        y = 196 - 46 * math.sin(math.pi * i / (n - 1))
        lit = gt * 6 > i + seg * 2 or (int(gt * 3) + i) % 11 < 8
        r = 11 if lit else 8
        if lit:
            d.ellipse([x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2], fill=GOLD + (46,))
            d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD_L + (255,), outline=GOLD_D + (255,), width=2)
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(60, 52, 36, 255), outline=GOLD_D + (255,), width=2)

def logo(img):
    d = ImageDraw.Draw(img); cx, cy, r = W // 2, 1648, 66
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=GOLD + (255,), width=4)
    navy = NAVY + (255,)
    d.rectangle([cx - 31, cy - 36, cx - 16, cy + 38], fill=navy)
    d.rectangle([cx + 16, cy - 36, cx + 31, cy + 38], fill=navy)
    d.rectangle([cx - 31, cy - 5, cx + 31, cy + 9], fill=navy)
    d.arc([cx - 25, cy - 64, cx + 25, cy - 19], start=180, end=360, fill=navy, width=7)
    for dx in (-16, 0, 16):
        d.line([(cx + dx, cy - 48), (cx + dx, cy - 38)], fill=COPPER + (255,), width=4)
    paste(img, T("حمزة الربيعي للتشطيب والترميم", 38, IVORY, FM), cx, cy + r + 42)

# idx(-1 split before/after), panx, pany, cxfrac, label, lines(text,size,color,offset)
SCENES = [
 (-1, 0, 0, .5, "BEFORE / AFTER", [("ما كبّرنا الحمام...", 78, IVORY, 0), ("بس بدّلنا كل شي", 84, GOLD_L, 1.39), ("جوّه الحيطان!", 96, GOLD_L, 2.62)]),
 (0, -1, 0, .5, "THE OLD BATHROOM", [("جان تعبان", 92, IVORY, 0), ("رطوبة وبواري قديمة", 72, IVORY, 0.91), ("وتشطيب يضيّق الخاطر", 72, GOLD_L, 2.75)]),
 (1, 1, -1, .5, "DEMOLITION", [("أول شي كسّرنا", 88, GOLD_L, 0), ("وطلّعنا القديم كله", 76, IVORY, 1.05), ("حتى نشوف المشكلة على حقيقتها", 58, IVORY, 2.09)]),
 (2, -1, 0, .5, "NEW PLUMBING", [("أسّسنا الماي والمجاري", 76, IVORY, 0.4), ("من جديد", 92, GOLD_L, 1.76), ("وكل بوري بمكانه الصح", 72, IVORY, 2.19)]),
 (3, 1, 0, .5, "WATERPROOFING TEST", [("عزلنا الأرضية والزوايا", 74, IVORY, 0), ("داير مداير البواري", 76, GOLD_L, 1.70), ("وفحصنا العزل بالماي قبل التبليط", 56, IVORY, 2.74)]),
 (4, 1, 0, .62, "PORCELAIN & FINISHING", [("يلا إجا البورسلان الكبير", 70, GOLD_L, 0), ("وخلاطات الدفن وقاطع الجام", 64, IVORY, 1.57), ("والمرحاض المعلّق", 80, IVORY, 3.62)]),
 (5, -1, 0, .46, "THE RESULT", [("وهسه شوفوا النتيجة", 80, GOLD_L, 0), ("نفس الحمام...", 84, IVORY, 1.28), ("واسع ونظيف ويفتح النفس", 68, IVORY, 2.75)]),
 (5, 1, 0, .54, "HAMZA ALRUBAIIE", [("بغداد  •  كربلاء  •  الناصرية", 66, IVORY, 2.32), ("واتساب 07772373665", 72, GOLD_L, 4.20), ("ارسل لي صور حمامك وقياسه", 64, IVORY, 9.59), ("وخلّي الباقي علينا", 78, GOLD_L, 11.39)]),
]

def kinetic(img, text, size, color, cy, t, start):
    p = ease((t - start) / 0.34)
    if p <= 0: return
    # unfolds from centre: scale up + rise, gold underline draws on
    paste(img, T(text, size, color), W / 2, cy, alpha=p, scale=0.82 + 0.18 * p, dy=(1 - p) * 46)
    d = ImageDraw.Draw(img)
    wline = min(760, int(T(text, size, color).width * 0.62))
    x0 = W / 2 - wline / 2 * p; x1 = W / 2 + wline / 2 * p
    gold_line(d, x0, cy + size * 0.78, x1, cy + size * 0.78, 3)

def scene_frame(seg, t, gt):
    idx, panx, pany, cxf, label, lines = SCENES[seg]; dur = segs[seg]
    img = Image.new("RGBA", (W, H), BLACK + (255,))
    # emerald horizon glow + rotating sunburst (parallax background layers)
    d = ImageDraw.Draw(img)
    for i in range(28):
        y = 900 + i * 36
        d.rectangle([0, y, W, y + 36], fill=EMERALD + (int(52 * i / 28),))
    sun = SUN.rotate(gt * 4.5, resample=Image.BICUBIC)
    img.alpha_composite(sun, (W // 2 - sun.width // 2, 700 - sun.height // 2))
    d = ImageDraw.Draw(img)
    # sparkles (four-point deco stars) drifting up
    random.seed(seg * 7 + 3)
    for i in range(16):
        sx = random.randint(50, W - 50); sy = (random.randint(0, H) - int(gt * 26)) % H
        r = random.randint(5, 11); a = 90 + int(70 * math.sin(gt * 3 + i))
        d.polygon([(sx, sy - r), (sx + r // 3, sy - r // 3), (sx + r, sy), (sx + r // 3, sy + r // 3),
                   (sx, sy + r), (sx - r // 3, sy + r // 3), (sx - r, sy), (sx - r // 3, sy - r // 3)],
                  fill=GOLD_L + (max(0, a),))
    bulbs(img, gt, seg)
    p = ease(t / 0.4)
    paste(img, T(label, 38, GOLD, FL, rtl=False), W / 2, 96, alpha=p, dy=-(1 - p) * 40)
    paste(img, T("ترميم حمام قديم إلى مودرن", 44, IVORY), W / 2, 262, alpha=p, scale=0.9 + 0.1 * p)
    if idx == -1:
        left = img_frame(imgs[0], t, dur, -1, 0)
        right = img_frame(imgs[5], t, dur, 1, 0, cxfrac=0.46)
        img.alpha_composite(left, (FX0, FY0))
        seam = int(FX0 + (FX1 - FX0) * (0.82 - 0.34 * ease(t / dur)))
        mask = Image.new("L", (FX1 - FX0, FY1 - FY0), 0); md = ImageDraw.Draw(mask)
        md.polygon([(seam - FX0, 0), (FX1 - FX0, 0), (FX1 - FX0, FY1 - FY0), (seam - FX0, FY1 - FY0)], fill=255)
        img.paste(right, (FX0, FY0), mask)
        d = ImageDraw.Draw(img)
        gold_line(d, seam, FY0, seam, FY1, 6)
        paste(img, T("قبل", 56, IVORY), FX0 + 105, FY0 + 72)
        paste(img, T("بعد", 56, GOLD_L), FX1 - 105, FY1 - 72)
    else:
        pic = img_frame(imgs[idx], t, dur, panx, pany, cxfrac=cxf)
        img.alpha_composite(pic, (FX0, FY0))
        # sheen sweep across photo at scene start
        sp = clamp(t / 0.9)
        if sp < 1:
            sheen = Image.new("RGBA", (FX1 - FX0, FY1 - FY0), (0, 0, 0, 0)); sd = ImageDraw.Draw(sheen)
            sx = int((FX1 - FX0 + 500) * sp) - 250
            sd.polygon([(sx, 0), (sx + 170, 0), (sx + 40, FY1 - FY0), (sx - 130, FY1 - FY0)], fill=(255, 240, 200, 52))
            img.alpha_composite(sheen, (FX0, FY0))
    d = ImageDraw.Draw(img); stepped_frame(d)
    # scene progress dial bar under frame
    d.rectangle([FX0, FY1 + 96, FX1, FY1 + 104], fill=GOLD_D + (120,))
    d.rectangle([FX0, FY1 + 96, FX0 + int((FX1 - FX0) * clamp(t / dur)), FY1 + 104], fill=GOLD_L + (255,))
    py0, py1 = 1236, 1520; n = len(lines)
    ys = [py0 + i * ((py1 - py0) / max(n - 1, 1)) for i in range(n)] if n > 1 else [(py0 + py1) / 2]
    for (txt, size, col, off), y in zip(lines, ys):
        kinetic(img, txt, size, col, y, t, off)
    logo(img)
    d = ImageDraw.Draw(img)
    d.rectangle([90, H - 62, W - 90, H - 50], fill=GOLD_D + (110,))
    d.rectangle([90, H - 62, 90 + int((W - 180) * gt / total), H - 50], fill=GOLD_L + (255,))
    return img

def frame(gt):
    seg = len(segs) - 1; t = segs[-1] - 0.01
    for i, dur in enumerate(segs):
        if gt < starts[i] + dur: seg = i; t = gt - starts[i]; break
    img = scene_frame(seg, t, gt)
    # symmetric split-door transition: lacquer doors open from centre seam
    if seg > 0 and t < 0.38:
        k = easeio(t / 0.38)
        door_w = int(W / 2 * (1 - k))
        if door_w > 0:
            d = ImageDraw.Draw(img)
            for side in (0, 1):
                x0 = 0 if side == 0 else W - door_w
                d.rectangle([x0, 0, x0 + door_w, H], fill=BLACK + (255,))
                # deco fan lines on door + gold edge
                ex = door_w if side == 0 else W - door_w
                for j in range(6):
                    yy = 240 + j * 260
                    d.line([(x0 + 30, yy), (ex - 30 if side == 0 else ex + 30, yy)], fill=GOLD_D + (150,), width=3)
                gold_line(d, ex, 0, ex, H, 6)
    return img.convert("RGB")

if __name__ == "__main__":
    # cover: result scene with big deco title
    cov = scene_frame(6, 3.4, 28.4)
    panel = Image.new("RGBA", (W - 150, 380), BLACK + (255,))
    cov.alpha_composite(panel, (75, 1160))
    d = ImageDraw.Draw(cov)
    d.rectangle([75, 1160, W - 75, 1540], outline=GOLD + (255,), width=4)
    d.rectangle([91, 1176, W - 91, 1524], outline=GOLD_D + (255,), width=2)
    paste(cov, T("من حمام تعبان", 84, IVORY), W / 2, 1270)
    paste(cov, T("إلى مودرن", 116, GOLD_L), W / 2, 1400)
    paste(cov, T("نفس المساحة... شغل ثاني", 46, IVORY, FM), W / 2, 1492)
    cov.convert("RGB").save(COVER, quality=92)
    print("cover", COVER)

    # --- audio: deco jazz bed (walking bass + soft chords + brushes) + SFX ---
    sr = 48000; n = int(total * sr); samples = [0.0] * n
    chords = [(110, 164.8, 220, 261.6), (98, 146.8, 196, 246.9),
              (87.3, 130.8, 174.6, 220), (130.8, 164.8, 196, 261.6)]
    bassline = [55, 65.4, 73.4, 82.4, 49, 61.7, 73.4, 82.4]
    for i in range(n):
        tt = i / sr; ch = chords[int(tt // 4) % 4]
        env = 0.55 + 0.45 * math.sin(2 * math.pi * tt / 8)
        v = sum(math.sin(2 * math.pi * f * tt) for f in ch) * 0.011 * env
        beat = tt * 2.2  # ~132bpm walking feel
        bf = bassline[int(beat) % 8]
        v += math.sin(2 * math.pi * bf * tt) * 0.020 * (1 - (beat % 1)) ** 1.5
        samples[i] += v
    random.seed(23); last = 0
    for i in range(n):  # brush noise, very low
        last = last * 0.94 + random.uniform(-1, 1) * 0.06
        samples[i] += last * 0.012 * (0.5 + 0.5 * math.sin(2 * math.pi * i / sr * 2.2))
    # door whoosh+chunk at each scene change
    for s in starts[1:]:
        last = 0
        for i in range(int(0.38 * sr)):
            j = int((s - 0.05) * sr) + i
            if 0 <= j < n:
                env = math.sin(math.pi * i / (0.38 * sr)) ** 2
                last = last * 0.8 + random.uniform(-1, 1) * 0.2
                samples[j] += last * env * 0.10
        for i in range(int(0.18 * sr)):
            j = int(s * sr) + i
            if 0 <= j < n:
                samples[j] += math.sin(2 * math.pi * 82 * i / sr) * 0.10 * math.exp(-i / (0.05 * sr))
    # demolition thuds, reveal chime, CTA chime
    for s, amp in [(starts[2] + 0.15, 0.15), (starts[2] + 0.95, 0.12), (starts[6], 0.16)]:
        for i in range(int(0.35 * sr)):
            j = int(s * sr) + i
            if 0 <= j < n:
                samples[j] += math.sin(2 * math.pi * 68 * i / sr) * amp * math.exp(-i / (0.09 * sr))
    for s in [starts[6] + 0.05, starts[7] + 4.2]:
        for f in (1318.5, 1760):
            for i in range(int(0.7 * sr)):
                j = int(s * sr) + i
                if 0 <= j < n:
                    samples[j] += math.sin(2 * math.pi * f * i / sr) * 0.028 * math.exp(-i / (0.22 * sr))
    # bulb clicks at hook
    for k in range(6):
        s = 0.12 + k * 0.16
        for i in range(int(0.04 * sr)):
            j = int(s * sr) + i
            if 0 <= j < n:
                samples[j] += math.sin(2 * math.pi * 2200 * i / sr) * 0.03 * (1 - i / (0.04 * sr))
    fade = int(1.2 * sr)
    for i in range(fade): samples[n - 1 - i] *= i / fade
    sfx = os.path.join(BASE, "music-sfx.wav")
    with wave.open(sfx, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 32767)) for v in samples))
    voice = os.path.join(BASE, "voice-fast.mp3")
    filt = f"[1:a]volume=0.94,apad[v];[2:a]volume=0.9[s];[v][s]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.3f}[a]"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", voice, "-i", sfx,
           "-filter_complex", filt, "-map", "0:v", "-map", "[a]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-vf", "unsharp=5:5:0.5:5:5:0.0,eq=saturation=1.05:contrast=1.03",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.3f}", OUT]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        proc.stdin.write(frame(i / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    print(OUT, proc.returncode, round(total, 2))

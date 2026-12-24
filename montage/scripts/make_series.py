import subprocess, os, math, random, wave, struct, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W,H,FPS=1080,1920,24
BASE=os.path.expanduser("~/workspace/video-projects/series-reno")
OLD=os.path.expanduser("~/workspace/video-projects/53eea9fd-0ed1-549f-adf4-14ee96040edc/refs")
A=os.path.join(BASE,"assets")
FB="/usr/share/fonts/truetype/noto/NotoKufiArabic-ExtraBold.ttf"; FM="/usr/share/fonts/truetype/noto/NotoKufiArabic-Medium.ttf"; FL="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
INK=(24,28,34); ORANGE=(232,116,38); BEIGE=(238,234,226); WHITE=(250,248,243)
IMG={
 "leak":f"{A}/media-generation-vertical-9-16-photorealistic-c-0-40b72e60-5ba4-40e4-8b11-bb65d46b6c52.webp",
 "cornerWP":f"{A}/media-generation-vertical-9-16-photorealistic-c-0-dde1930f-6d14-4c87-b445-bad907fda0eb.webp",
 "pipeCollar":f"{A}/media-generation-vertical-9-16-photorealistic-c-0-67a1ee2c-b833-418c-9916-4b33f97a6922.webp",
 "flood":f"{A}/media-generation-vertical-9-16-photorealistic-p-0-3211e7ac-4b6a-4bfc-990a-ff873da074e6.webp",
 "pool":f"{A}/media-generation-vertical-9-16-photorealistic-c-0-2952b3ff-25a6-4855-bda8-698ae990fccb.webp",
 "screed":f"{A}/media-generation-vertical-9-16-photorealistic-d-0-161c8d87-9825-4f0e-bda1-6c8082e06456.webp",
 "level":f"{A}/media-generation-vertical-9-16-photorealistic-c-0-f9cc0c87-fe40-46d2-9ea5-699465285a4b.webp",
 "linear":f"{A}/media-generation-vertical-9-16-photorealistic-p-0-5cc79486-ea93-4b31-a90f-36e00f8bccc9.webp",
 "demo":f"{A}/media-generation-vertical-9-16-photorealistic-d-0-34254725-74d8-4c95-aa0a-147c6990f898.webp",
 "adhesive":f"{A}/media-generation-vertical-9-16-photorealistic-d-0-03cea4c5-7213-46ee-bf64-5d64fdfd307e.webp",
 "pipes":f"{A}/media-generation-vertical-9-16-photorealistic-d-0-81111541-a5b8-445d-8e3d-21a66a6fa6d2.webp",
 "silicone":f"{A}/media-generation-vertical-9-16-photorealistic-c-0-079f5983-ecb4-497d-962d-398bb307fd6d.webp",
 "finished":f"{OLD}/media-generation-photorealistic-vertical-9-16-s-0-15ace0df-8947-4fd3-8866-f1341b7fd2d4.webp",
 "unfinished":f"{OLD}/media-generation-photorealistic-vertical-9-16-s-0-ed0cfe92-2a18-420a-a22b-7c90d73b9a94.webp",
 "drainClose":f"{OLD}/media-generation-photorealistic-vertical-9-16-c-0-459be4ed-0a76-403d-bb1a-ad4f8fb2a970.webp",
 "wpClose":f"{OLD}/media-generation-photorealistic-vertical-9-16-c-0-e4038015-b28a-4225-b1dc-8e38a0212b55.webp",
}
_cache={}; _imgs={}
def load(name):
    if name not in _imgs:
        im=Image.open(IMG[name]).convert("RGB")
        im=ImageOps.fit(im,(1242,2208))
        _imgs[name]=im
    return _imgs[name]
def clamp(x): return max(0,min(1,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def T(text,size,color,font=FB,rtl=True):
    k=(text,size,color,font)
    if k in _cache: return _cache[k]
    f=ImageFont.truetype(font,size); tmp=ImageDraw.Draw(Image.new("RGBA",(10,10)))
    kw=dict(direction="rtl",language="ar") if rtl else {}
    w=int(tmp.textlength(text,font=f,**kw))+70; h=int(size*2.0)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((w/2,h/2),text,font=f,fill=color+(255,),anchor="mm",**kw); _cache[k]=im; return im
def paste(base,layer,cx,cy,alpha=1,dy=0,scale=1,blur=0):
    if alpha<=0: return
    im=layer
    if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
    if blur>0.5: im=im.filter(ImageFilter.GaussianBlur(blur))
    if alpha<1:
        im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2+dy)))
def reveal(base,text,size,color,cx,cy,t,start,font=FB):
    p=ease((t-start)/0.55); paste(base,T(text,size,color,font),cx,cy,alpha=p,dy=(1-p)*38,scale=0.93+0.07*p,blur=(1-p)*10)
def cover(name,t,dur,zoom_in=True,pan=0):
    im=load(name); p=t/dur
    cw=int(W*(1.14-0.10*(p if zoom_in else 1-p))); ch=int(cw*H/W)
    x=int((im.width-cw)/2+pan*(p-0.5)*90); y=int((im.height-ch)/2)
    x=max(0,min(im.width-cw,x)); y=max(0,min(im.height-ch,y))
    return im.crop((x,y,x+cw,y+ch)).resize((W,H),Image.LANCZOS).convert("RGBA")
def _grad(top):
    g=Image.new("RGBA",(1,H),(0,0,0,0)); px=g.load()
    for y in range(H):
        a=int(170*max(0,1-y/520)) if top else int(215*max(0,(y-1050)/870)**1.4)
        px[0,y]=(8,10,14,a)
    return g.resize((W,H))
GRAD_TOP=_grad(True); GRAD_BOT=_grad(False)
_beige={}
def beige(word):
    if word in _beige: return _beige[word].copy()
    img=Image.new("RGBA",(W,H),BEIGE+(255,)); stripes=Image.new("RGBA",(W*2,H*2),(0,0,0,0)); sd=ImageDraw.Draw(stripes)
    for x in range(-H,W*2,360): sd.polygon([(x,0),(x+150,0),(x+150-H,H*2),(x-H,H*2)],fill=(205,200,190,100))
    img.alpha_composite(stripes.crop((0,0,W,H)).filter(ImageFilter.GaussianBlur(28)))
    paste(img,T(word,190,(190,186,178),FL,rtl=False),W/2,720,alpha=0.55)
    d=ImageDraw.Draw(img)
    for i in range(3):
        x,y=850+i*55,150; d.line([(x-12,y),(x+12,y)],fill=INK+(255,),width=3); d.line([(x,y-12),(x,y+12)],fill=INK+(255,),width=3)
    d.arc([620,-260,1250,360],start=55,end=145,fill=INK+(220,),width=3)
    _beige[word]=img; return img.copy()
EP=None
def header(img,dark=False):
    c=WHITE if dark else INK; d=ImageDraw.Draw(img)
    paste(img,T("حمزة الربيعي",38,c,FM),880,92)
    d.rounded_rectangle([70,58,300,126],radius=34,outline=(ORANGE if dark else INK)+(255,),width=3)
    paste(img,T(f"الحلقة {EP}",36,ORANGE,FM),185,92)
def chip(img,text,t,start,y=250):
    p=ease((t-start)/0.45); d=ImageDraw.Draw(img)
    if p<=0: return
    w=max(520, T(text,46,WHITE,FM).width+60)*p
    d.rounded_rectangle([W/2-w/2,y-52,W/2+w/2,y+52],radius=52,fill=ORANGE+(255,))
    reveal(img,text,46,WHITE,W/2,y,t,start+0.15,FM)
# scene tuple: (kind, img/word, chip, [(text,size,color,start,medium?)...], weight)
def render(ep,slug,scenes,outro_big,outro_next):
    global EP; EP=ep
    voice=os.path.join(BASE,f"audio/ep0{ep}-voice.mp3")
    dur_v=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",voice]))
    weights=[s[4] for s in scenes]+[1.15]; total_w=sum(weights)
    segs=[dur_v*w/total_w for w in weights]; total=dur_v
    speed=max(1.0,min(1.25,dur_v/44.0))
    def frame(gt):
        acc=0; seg=len(segs)-1; t=segs[-1]-0.01
        for i,dur in enumerate(segs):
            if gt<acc+dur: seg=i; t=gt-acc; break
            acc+=dur
        dur=segs[seg]
        if seg<len(scenes):
            kind,imgname,chiptext,lines,_w=scenes[seg]
            if kind=="beige":
                img=beige(imgname); header(img)
                reveal(img,lines[0][0],56,INK,W/2,560,t,0.3,FM)
                reveal(img,lines[1][0],104,INK,W/2,720,t,0.95)
                reveal(img,lines[2][0],104,ORANGE,W/2,875,t,1.6)
                im=ImageOps.fit(load(lines[3][0]),(820,720)).convert("RGBA")
                mask=Image.new("L",(820,720),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,820,720],radius=300,fill=255); im.putalpha(mask)
                p=ease((t-0.5)/0.8); paste(img,im,W/2,1450,alpha=p,dy=(1-p)*110,scale=0.95+0.05*p)
            else:
                img=cover(imgname,t,dur,seg%2==0,1 if seg%3==0 else -1)
                img.alpha_composite(GRAD_BOT); img.alpha_composite(GRAD_TOP); header(img,True)
                if chiptext: chip(img,chiptext,t,0.3)
                ys=[1430,1580,1720] if len(lines)==3 else [1320,1480,1630,1760]
                for (text,size,color,start),y in zip(lines,ys):
                    reveal(img,text,size,color,W/2,y,t,start,FM if size<=56 else FB)
        else:
            img=beige("DONE"); header(img)
            reveal(img,outro_big[0],76,INK,W/2,500,t,0.25)
            reveal(img,outro_big[1],92,ORANGE,W/2,640,t,0.9)
            reveal(img,"حمزة الربيعي للترميم والتشطيب",54,INK,W/2,900,t,1.7,FM)
            reveal(img,"بغداد كربلاء الناصرية",50,INK,W/2,1010,t,2.3,FM)
            d=ImageDraw.Draw(img); p=ease((t-2.8)/0.5)
            if p>0:
                w=640*p; d.rounded_rectangle([W/2-w/2,1120,W/2+w/2,1235],radius=57,outline=INK+(255,),width=4)
                reveal(img,"واتساب 07772373665",44,ORANGE,W/2,1178,t,3.1,FM)
            reveal(img,outro_next,50,INK,W/2,1400,t,3.8,FM)
            reveal(img,"تابعنا حتى ما يفوتك الصح",46,ORANGE,W/2,1510,t,4.4,FM)
        d=ImageDraw.Draw(img); d.rectangle([0,H-12,W,H],fill=(0,0,0,70)); d.rectangle([W-int(W*gt/total),H-12,W,H],fill=ORANGE+(255,))
        rem=dur-t
        if rem<0.32 and seg<len(segs)-1: img=img.filter(ImageFilter.GaussianBlur((0.32-rem)*26))
        return img.convert("RGB")
    random.seed(11+ep); sr=48000; n=int(total*sr); samples=[0.0]*n; starts=[]; a=0
    for dur in segs: starts.append(a); a+=dur
    def whoosh(at):
        last=0
        for i in range(int(0.45*sr)):
            idx=int(at*sr)+i
            if 0<=idx<n:
                env=math.sin(math.pi*i/(0.45*sr))**2; last=last*0.82+random.uniform(-1,1)*0.18; samples[idx]+=last*env*0.20
    def pop(at,amp=0.15):
        for i in range(int(0.16*sr)):
            idx=int(at*sr)+i
            if idx<n: samples[idx]+=math.sin(2*math.pi*(760-2600*i/sr)*i/sr)*math.exp(-i/(sr*0.045))*amp
    for s in starts: whoosh(max(0,s-0.08)); pop(s+0.95); pop(s+1.65,0.10)
    sfx=os.path.join(BASE,f"audio/ep0{ep}-sfx.wav")
    with wave.open(sfx,"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,x))*32767)) for x in samples))
    out=os.path.expanduser(f"~/workspace/your_files/reno-series/ep0{ep}-{slug}.mp4")
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
     "-i",voice,"-i",sfx,
     "-filter_complex",f"[0:v]setpts=PTS/{speed:.4f}[v];[1:a]atempo={speed:.4f},volume=1.0[vo];[2:a]atempo={speed:.4f},volume=0.8[s];[vo][s]amix=inputs=2:duration=first:normalize=0[a]",
     "-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-shortest",out]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(total*FPS)): proc.stdin.write(frame(i/FPS).tobytes())
    proc.stdin.close(); proc.wait()
    print(out,proc.returncode,"voice",round(dur_v,2),"speed",round(speed,3),flush=True)
    return out

W_=WHITE; O=ORANGE
EPISODES={
3:("corner-leaks",[
 ("full","leak",None,[("ليش التسرب يطلع",100,W_,0.25),("من الزاوية؟",110,O,0.95),("أضعف نقطة بالحمام",52,W_,1.7)],1.0),
 ("beige","CORNER",None,[("الزاوية التقاء سطحين",0,0,0),("حركة بسيطة",0,0,0),("تفتح شق شعري",0,0,0),("cornerWP",0,0,0)],1.0),
 ("full","cornerWP","الحل الصح",[("عزل مستمر يصعد",92,W_,0.8),("على الحايط",100,O,1.6),("شريط تقوية داخل الزاوية",52,W_,2.5)],1.1),
 ("full","silicone","فاصل حركة",[("سيليكون صحي مرن",92,W_,0.9),("مو شربت قاسي",96,O,1.6),("يتشقق مع الحركة",52,W_,2.5)],1.0),
 ("full","wpClose","انتبه",[("السيليكون تشطيب",96,W_,0.9),("مو بديل عن العزل",100,O,1.6)],0.85),
 ("full","flood",None,[("قبل الإغلاق اختبر",54,W_,0.3),("وافحص الزوايا",104,W_,1.0),("وحدة وحدة",96,O,2.0),("حتى تحمي حمامك",50,W_,3.0)],1.0),
],("احمِ الزاوية","من الأساس"),"الحلقة الجاية أخطاء السيراميك"),
4:("tile-mistakes",[
 ("full","adhesive",None,[("بلاطة شكلها مضبوط",96,W_,0.25),("بس مجوفة؟",110,O,0.95),("فراغات خلف البلاطة",52,W_,1.7)],1.0),
 ("beige","TILES",None,[("السبب غالباً",0,0,0),("لاصق قليل",0,0,0),("أو توزيع غلط",0,0,0),("adhesive",0,0,0)],0.9),
 ("full","adhesive","الحل الصح",[("لاصق مناسب ومالج مسنن",76,W_,0.8),("باتجاه واحد",96,O,1.6),("ودهّن ظهر البلاطة الكبيرة",52,W_,2.5)],1.15),
 ("full","level","فواصل وقص",[("فواصل منتظمة",96,W_,0.9),("وقص زوايا نظيف",92,O,1.6),("بدون كسر الحواف",52,W_,2.5)],1.0),
 ("full","level","الفحص",[("ميزان على السطح",92,W_,0.9),("وطرق خفيف بيدك",96,O,1.6)],0.85),
 ("full","finished",None,[("بلاطة مجوفة اليوم",54,W_,0.3),("تتشقق أو تفك",104,W_,1.0),("باجر",104,O,2.0),("التغطية الكاملة تحميك",50,W_,3.0)],1.0),
],("تغطية كاملة","بدون فراغات"),"الحلقة الجاية فحص الصرف"),
5:("drainage-check",[
 ("full","pipes",None,[("الصرف منفذ صح؟",104,W_,0.25),("افحص قبل الإغلاق",96,O,0.95),("وهو مكشوف",52,W_,1.7)],1.0),
 ("beige","DRAIN",None,[("أولاً الميول غالباً",0,0,0),("سنتيمتر لكل متر",0,0,0),("بدون ميل عكسي",0,0,0),("pipes",0,0,0)],1.1),
 ("full","pipes","التثبيت",[("دعامات تمنع الحركة",84,W_,0.8),("ووصلات محكمة",96,O,1.6),("بدون اهتزاز",52,W_,2.5)],1.0),
 ("full","pipeCollar","الاختبار",[("صب ماي وراقب",96,W_,0.9),("الجريان والتسرب",96,O,1.6),("من كل وصلة",52,W_,2.5)],1.0),
 ("full","flood","التوثيق",[("صوّر المسارات",96,W_,0.9),("ونقاط التفتيش",96,O,1.6)],0.9),
 ("full","screed",None,[("صيانة بعدين",54,W_,0.3),("بدون تكسير",104,W_,1.0),("عشوائي",104,O,2.0),("الفحص قبل التبليط",50,W_,3.0)],1.0),
],("افحص وهو مكشوف","مو بعد التبليط"),"الحلقة الجاية الصحيح والتجميلي"),
6:("real-vs-cosmetic",[
 ("full","finished",None,[("نفس الشكل بالصور",92,W_,0.25),("بس عمر مختلف",104,O,0.95),("الفرق تحت السيراميك",52,W_,1.7)],1.0),
 ("beige","REAL",None,[("التجميلي يبدل الشكل",0,0,0),("بلاط وخلاطات",0,0,0),("ويترك الأساس تعبان",0,0,0),("leak",0,0,0)],1.1),
 ("full","unfinished","الترميم الصحيح",[("يبدي من الأساس",96,W_,0.8),("فحص ومعالجة سطح",84,O,1.6),("سباكة وصرف مضبوط",52,W_,2.5)],1.1),
 ("full","cornerWP","قبل الشكل",[("عزل واختبار",100,W_,0.9),("وميول محسوبة",96,O,1.6),("بعدها التبليط والتشطيب",52,W_,2.5)],1.0),
 ("full","pool","علامات تحذير",[("رطوبة تنغطى",96,W_,0.9),("وإنجاز بدون فحص",88,O,1.6)],0.95),
 ("full","finished",None,[("لا تشتري الشكل بس",54,W_,0.3),("اسأل شنو",104,W_,1.0),("تحت البلاط؟",104,O,2.0),("هذا يحدد عمر الحمام",50,W_,3.0)],1.0),
],("اسأل عن الأساس","مو الشكل بس"),"الحلقة الجاية تفاصيل التشطيب"),
7:("finishing-details",[
 ("full","silicone",None,[("تشطيب احترافي؟",104,W_,0.25),("يبين بالتفاصيل",100,O,0.95),("الصغيرة",52,W_,1.7)],0.95),
 ("beige","DETAILS",None,[("أول تفصيلة",0,0,0),("سيليكون نظيف",0,0,0),("بخط مستقيم",0,0,0),("silicone",0,0,0)],1.0),
 ("full","finished","الزوايا والفواصل",[("قص دقيق أو بروفايل",84,W_,0.8),("وفواصل متساوية",92,O,1.6),("من أول الحايط لآخره",52,W_,2.5)],1.1),
 ("full","linear","المحاذاة",[("المصرف وخطوط البلاط",80,W_,0.9),("والخلاطات والمغسلة",84,O,1.6),("محاذاة مدروسة",52,W_,2.5)],1.05),
 ("full","finished","إضاءة ومرآة",[("توزيع يخدم الاستعمال",84,W_,0.9),("مو بس الشكل",96,O,1.6)],0.9),
 ("full","drainClose",None,[("ما تكلف هواي",54,W_,0.3),("بس تحتاج",104,W_,1.0),("يد صبورة",104,O,2.0),("وعين تلاحظ",50,W_,3.0)],1.0),
],("التفاصيل الصغيرة","تصنع الفرق"),"الحلقة الأخيرة قبل وبعد"),
8:("before-after",[
 ("full","demo",None,[("حمام تعبان؟",110,W_,0.25),("هيج يتحول",104,O,0.95),("مرحلة بعد مرحلة",52,W_,1.7)],0.95),
 ("beige","BEFORE",None,[("نبدي بالتكسير",0,0,0),("إزالة القديم",0,0,0),("ومعالجة الأسطح",0,0,0),("demo",0,0,0)],1.05),
 ("full","pipes","سباكة وصرف",[("ميول وفحص",100,W_,0.8),("قبل الإغلاق",96,O,1.6),("مسارات موثقة بالصور",52,W_,2.5)],1.0),
 ("full","flood","عزل واختبار",[("اختبار غمر",104,W_,0.9),("قبل أي بلاطة",96,O,1.6),("حتى نبلط بثقة",52,W_,2.5)],1.0),
 ("full","adhesive","تبليط وتركيبات",[("تغطية لاصق كاملة",84,W_,0.9),("ومحاذاة دقيقة",96,O,1.6)],1.0),
 ("full","finished",None,[("سيليكون وتشطيبات",54,W_,0.3),("فحص نهائي",104,W_,1.0),("قبل التسليم",104,O,2.0),("حمام يخدمك سنين",50,W_,3.0)],1.05),
],("ترميم بمراحل مرتبة","وكل مرحلة تنفحص"),"تواصل ويانا لترميم حمامك"),
}
if __name__=="__main__":
    eps=[int(x) for x in sys.argv[1:]] or [3,4,5,6,7,8]
    for ep in eps:
        slug,scenes,big,nxt=EPISODES[ep]
        render(ep,slug,scenes,big,nxt)

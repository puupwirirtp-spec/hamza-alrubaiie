import subprocess, os, math, random, wave, struct, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W,H,FPS=1080,1920,25
BASE=os.path.expanduser("~/workspace/video-projects/series-reno/master")
OUT=os.path.expanduser("~/workspace/your_files/reno-series/ep-hollow-tiles.mp4")
FB="/usr/share/fonts/truetype/noto/NotoKufiArabic-ExtraBold.ttf"; FM="/usr/share/fonts/truetype/noto/NotoKufiArabic-Medium.ttf"; FL="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
INK=(24,28,34); ORANGE=(217,119,54); BEIGE=(237,234,227); WHITE=(250,248,243); COPPER=(176,105,55)
A=os.path.expanduser("~/workspace/video-projects/series-reno/ep-hollow/assets2")
tile=Image.open(os.path.join(A,"media-generation-vertical-9-16-photorealistic-c-0-79e48e8f-bc96-4b66-86d2-edf8114347d2.webp")).convert("RGB")
stain=Image.open(os.path.join(A,"media-generation-vertical-9-16-photorealistic-c-0-86e713c7-4b80-4d43-b694-e099e55e7081.webp")).convert("RGB")
flood=Image.open(os.path.join(A,"media-generation-vertical-9-16-photorealistic-c-0-ea328c67-d514-46fe-b43c-d48e0d377a01.webp")).convert("RGB")
fin=Image.open(os.path.join(A,"media-generation-vertical-9-16-photorealistic-c-0-bbb0a8e4-c050-45f5-b035-9d0125736d64.webp")).convert("RGB")
_starts=[0,4.9,9.5,13.8,22.0,26.7,30.8]; _end=36.2
segs=[_starts[i+1]-_starts[i] for i in range(6)]+[_end-_starts[6]]; total=sum(segs); starts=[]; x=0
for d in segs: starts.append(x); x+=d
def clamp(v): return max(0,min(1,v))
def ease(v): v=clamp(v); return 1-(1-v)**3
_cache={}
def T(text,size,color,font=FB,rtl=True):
    k=(text,size,color,font)
    if k in _cache: return _cache[k]
    f=ImageFont.truetype(font,size); tmp=ImageDraw.Draw(Image.new("RGBA",(10,10)))
    kw=dict(direction="rtl",language="ar") if rtl else {}
    w=int(tmp.textlength(text,font=f,**kw))+70; h=int(size*2)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); ImageDraw.Draw(im).text((w/2,h/2),text,font=f,fill=color+(255,),anchor="mm",**kw)
    _cache[k]=im; return im
def paste(base,layer,cx,cy,alpha=1,dy=0,scale=1,blur=0):
    if alpha<=0: return
    im=layer
    if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
    if blur>0.5: im=im.filter(ImageFilter.GaussianBlur(blur))
    if alpha<1:
        im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2+dy)))
def reveal(base,text,size,color,cx,cy,t,start,font=FB):
    p=ease((t-start)/0.35); paste(base,T(text,size,color,font),cx,cy,alpha=p,dy=(1-p)*26,scale=0.96+0.04*p,blur=(1-p)*8)
def cover(img,t,dur,pan=0,h=H):
    p=t/dur; scale=1.03+0.08*p; nw,nh=int(W*scale),int(h*scale)
    im=ImageOps.fit(img,(nw,nh),method=Image.LANCZOS); x=int((nw-W)/2+pan*(p-0.5)*100); y=int((nh-h)/2)
    return im.crop((x,y,x+W,y+h)).convert("RGBA")
def _grad(top):
    g=Image.new("RGBA",(1,H),(0,0,0,0)); px=g.load()
    for y in range(H):
        a=int(150*max(0,1-y/460)) if top else int(225*max(0,(y-980)/940)**1.35)
        px[0,y]=(6,8,12,a)
    return g.resize((W,H))
GT,GB=_grad(True),_grad(False)
def header(img,dark=True):
    c=WHITE if dark else INK; d=ImageDraw.Draw(img)
    paste(img,T("حمزة الربيعي",38,c,FM),875,92)
    d.rounded_rectangle([60,58,440,126],radius=34,outline=ORANGE+(255,),width=3)
    paste(img,T("فراغات البورسلان",36,ORANGE,FM),250,92)
def beige(gt,word):
    img=Image.new("RGBA",(W,H),BEIGE+(255,)); st=Image.new("RGBA",(W*2,H*2),(0,0,0,0)); sd=ImageDraw.Draw(st)
    off=int((gt*16)%360)
    for xx in range(-H,W*2,360): sd.polygon([(xx+off,0),(xx+150+off,0),(xx+150-H,H*2),(xx-H,H*2)],fill=(205,200,190,100))
    img.alpha_composite(st.crop((0,0,W,H)).filter(ImageFilter.GaussianBlur(28)))
    paste(img,T(word,200,(190,186,178),FL,rtl=False),W/2,640,alpha=0.55)
    d=ImageDraw.Draw(img)
    for i in range(3):
        xx,y=850+i*55,150; d.line([(xx-12,y),(xx+12,y)],fill=INK+(255,),width=3); d.line([(xx,y-12),(xx,y+12)],fill=INK+(255,),width=3)
    return img
def lines(img,items,t,dur):
    ys=[1120,1270,1420][:len(items)]; ats=[0.05,dur*0.42,dur*0.7][:len(items)]
    for (txt,size,col),y,a in zip(items,ys,ats): reveal(img,txt,size,col,W/2,y,t,a)
def frame(gt):
    seg=6; t=segs[6]-0.01
    for i,d in enumerate(segs):
        if gt<starts[i]+d: seg=i; t=gt-starts[i]; break
    dur=segs[seg]
    if seg==0:
        img=cover(tile,t,dur,-1); img.alpha_composite(GB); img.alpha_composite(GT); header(img)
        lines(img,[("صوت فراغ بالبورسلان؟",80,WHITE),("مو ملاحظة بسيطة",72,ORANGE),("أكو فراغات جوه القطعة",64,WHITE)],t,dur)
    elif seg==1:
        img=cover(stain,t,dur,0); img.alpha_composite(GB); img.alpha_composite(GT); header(img)
        lines(img,[("القطعة ما لازگة عدل",80,WHITE),("تتحرك وتتشقق",84,ORANGE),("وتنكسر من أخف ضربة",64,WHITE)],t,dur)
    elif seg==2:
        img=beige(gt,"LAYERS"); header(img,False)
        reveal(img,"ليش تصير الفراغات؟",80,INK,W/2,430,t,0.05)
        layers=[("لاصق قليل",(214,205,192)),("توزيع غلط",(190,180,165)),("سطح مو مستوي",ORANGE),("فراغ تحت البورسلان",(120,118,112))]
        d=ImageDraw.Draw(img)
        for i,(lab,col) in enumerate(layers):
            p=ease((t-0.4-i*0.55)/0.45); y=760+i*190; w=760*p
            if p>0.08:
                d.rounded_rectangle([W/2-w/2,y-70,W/2+w/2,y+70],radius=24,fill=col+(255,))
                reveal(img,lab,54,WHITE if col==ORANGE else INK,W/2,y,t,0.55+i*0.55,FM)
        reveal(img,"السبب غالباً من التنفيذ",52,INK,W/2,1620,t,dur*0.72,FM)
    elif seg==3:
        img=cover(flood,t,dur,1); img.alpha_composite(GB); img.alpha_composite(GT); header(img)
        d=ImageDraw.Draw(img); p=ease((t-dur*0.45)/0.4)
        if p>0.08:
            d.line([(880,760),(660,760+150*p)],fill=ORANGE+(255,),width=10)
            d.polygon([(650,925),(640,855),(705,880)],fill=ORANGE+(255,))
            d.ellipse([500,840,700,1040],outline=ORANGE+(255,),width=8)
        lines(img,[("لاصق بمشط مسنن",84,WHITE),("وظهر البورسلان يندهن",72,ORANGE),("حتى يطلع الهوا",72,WHITE)],t,dur)
    elif seg==4:
        top=cover(flood,t,dur,0,h=960); bot=cover(stain,t,dur,0,h=960)
        img=Image.new("RGBA",(W,H),(0,0,0,255)); img.alpha_composite(top,(0,0)); img.alpha_composite(bot,(0,960))
        img.alpha_composite(GB); img.alpha_composite(GT); header(img)
        d=ImageDraw.Draw(img); d.rectangle([0,952,W,968],fill=ORANGE+(255,))
        paste(img,T("الفحص",52,WHITE),150,300); paste(img,T("النتيجة",52,ORANGE),150,1250)
        lines(img,[("بعد التركيب دگ عليها",80,WHITE),("كل قطعة وحدة وحدة",72,ORANGE),("الصوت لازم متماسك",72,WHITE)],t,dur)
    elif seg==5:
        img=cover(fin,t,dur,-1); img.alpha_composite(GB); img.alpha_composite(GT); header(img)
        lines(img,[("بورسلان صوته فارغ اليوم",68,WHITE),("تصليحه مكلف باجر",80,ORANGE),("افحصها من هسه",80,WHITE)],t,dur)
    else:
        img=beige(gt,"DONE"); header(img,False)
        reveal(img,"حمزة الربيعي",104,INK,W/2,560,t,0.05)
        reveal(img,"للترميم والتشطيب",72,ORANGE,W/2,720,t,dur*0.35)
        reveal(img,"بغداد كربلاء الناصرية",54,INK,W/2,980,t,dur*0.58,FM)
        d=ImageDraw.Draw(img); p=ease((t-dur*0.72)/0.4)
        if p>0.08:
            w=640*p; d.rounded_rectangle([W/2-w/2,1120,W/2+w/2,1235],radius=57,fill=(20,42,68,255),outline=ORANGE+(255,),width=4)
            reveal(img,"واتساب 07772373665",44,(245,242,236),W/2,1178,t,dur*0.78,FM)
        reveal(img,"احفظ الفيديو وتابعنا للمزيد",44,INK,W/2,1420,t,dur*0.88,FM)
    # dust particles on dark/photo scenes
    if seg in (0,1,3,4,5):
        dd=ImageDraw.Draw(img); random.seed(7)
        for _ in range(45):
            px=random.uniform(0,W); py=(random.uniform(0,H)-gt*22)%H; r=random.uniform(1.5,4.2); a=random.randint(14,40)
            dd.ellipse([px-r,py-r,px+r,py+r],fill=(245,242,236,a))
    # engineering accents
    d=ImageDraw.Draw(img)
    d.arc([W-230,-90,W+90,230],start=90,end=270,fill=(217,119,54,160),width=3)
    d.ellipse([-190,H-330,190,H+50],outline=(217,119,54,120),width=3)
    # logo: H + shower head in white circle, bottom center
    dark = seg not in (2,6)
    cx,cy,r=W//2,H-171,57
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,255),outline=((217,119,54,255) if dark else (0,51,102,255)),width=3)
    navy=(0,51,102,255)
    d.rectangle([cx-26,cy-30,cx-13,cy+32],fill=navy); d.rectangle([cx+13,cy-30,cx+26,cy+32],fill=navy)
    d.rectangle([cx-26,cy-4,cx+26,cy+7],fill=navy)
    d.arc([cx-20,cy-52,cx+20,cy-16],start=180,end=360,fill=navy,width=6)
    for dx in (-14,0,14): d.line([(cx+dx,cy-40),(cx+dx,cy-32)],fill=(217,119,54,255),width=3)
    paste(img,T("حمزة الربيعي للتشطيب والترميم",30,(245,242,236) if dark else (26,26,26),FM),cx,cy+r+34)
    d=ImageDraw.Draw(img); d.rectangle([0,H-12,W,H],fill=(0,0,0,70)); d.rectangle([W-int(W*gt/total),H-12,W,H],fill=ORANGE+(255,))
    rem=dur-t
    if rem<0.28 and seg<6: img=img.filter(ImageFilter.GaussianBlur((0.28-rem)*24))
    return img.convert("RGB")
# music pad + sfx
sr=48000; n=int(total*sr); samples=[0.0]*n
chords=[(220,261.6,329.6),(174.6,220,261.6),(196,246.9,293.7),(164.8,196,246.9)]
for i in range(n):
    tt=i/sr; ch=chords[int(tt//4)%4]; env=0.5+0.5*math.sin(2*math.pi*tt/8)
    samples[i]+=sum(math.sin(2*math.pi*f*tt) for f in ch)*0.018*env
    samples[i]+=math.sin(2*math.pi*ch[0]/2*tt)*0.02
random.seed(9)
for s in starts[1:]:
    last=0
    for i in range(int(0.4*sr)):
        idx=int((s-0.06)*sr)+i
        if 0<=idx<n:
            env=math.sin(math.pi*i/(0.4*sr))**2; last=last*0.85+random.uniform(-1,1)*0.15; samples[idx]+=last*env*0.10
fade=int(1.2*sr)
for i in range(fade): samples[n-1-i]*=i/fade
sfx=os.path.join(BASE,"audio/master-music-sfx.wav")
with wave.open(sfx,"wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,v))*32767)) for v in samples))
inputs=["-i",os.path.expanduser("~/workspace/video-projects/series-reno/ep-hollow/voice4-fast.mp3")]
filt=[f"[2:a]volume=0.9[s];[1:a][s]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.3f}[a]"]
cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-"]+inputs+["-i",sfx,
 "-filter_complex",";".join(filt),"-map","0:v","-map","[a]","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-vf","unsharp=5:5:0.6:5:5:0.0,eq=saturation=1.08:contrast=1.03","-c:a","aac","-b:a","160k","-movflags","+faststart","-t",f"{total:.3f}",OUT]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(int(total*FPS)): proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait(); print(OUT,proc.returncode,round(total,2))

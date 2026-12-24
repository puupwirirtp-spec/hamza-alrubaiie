import subprocess, os, math, random, wave, struct, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W,H,FPS=1080,1920,25
OUT=os.path.expanduser("~/workspace/your_files/reno-series/hud-flood-test-v2.mp4")
FB="/usr/share/fonts/truetype/noto/NotoKufiArabic-ExtraBold.ttf"; FM="/usr/share/fonts/truetype/noto/NotoKufiArabic-Medium.ttf"; FL="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CYAN=(0,229,255); BLUE=(64,156,255); WHITE=(240,250,255); DARK=(4,10,20); ORANGE=(217,119,54)
A=os.path.expanduser("~/workspace/video-projects/series-reno/ep-hud/assets2")
imgs=[Image.open(os.path.join(A,f)).convert("RGB") for f in ["scene1-porcelain-tile-install.webp","scene2-ceiling-stain-drip.webp","scene3-waterproofing-membrane-mesh.webp","scene4-drain-plugged-flood-test.webp","scene5-flood-test-ruler.webp","scene6-worker-checking-level.webp","scene7-finished-luxury-bathroom.webp"]]
flood=imgs[4]; fin=imgs[6]
starts=[float(x) for x in sys.argv[1].split(",")]; end=float(sys.argv[2])
segs=[starts[i+1]-starts[i] for i in range(len(starts)-1)]+[end-starts[-1]]; total=end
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
    p=ease((t-start)/0.32); paste(base,T(text,size,color,font),cx,cy,alpha=p,dy=(1-p)*24,scale=0.97+0.03*p,blur=(1-p)*7)
def cover(img,t,dur,pan=0):
    p=t/dur; scale=1.04+0.07*p; nw,nh=int(W*scale),int(H*scale)
    im=ImageOps.fit(img,(nw,nh),method=Image.LANCZOS); x=int((nw-W)/2+pan*(p-0.5)*90); y=int((nh-H)/2)
    return im.crop((x,y,x+W,y+H)).convert("RGBA")
def hud(img,gt,seg):
    d=ImageDraw.Draw(img)
    # dark blue tint + scanlines
    tint=Image.new("RGBA",(W,H),(2,16,34,45)); img.alpha_composite(tint)
    d=ImageDraw.Draw(img)
    for y in range(0,H,14): d.line([(0,y),(W,y)],fill=(0,229,255,5),width=1)
    # frame corners
    m=44; L=120
    for (x,y,sx,sy) in [(m,m,1,1),(W-m,m,-1,1),(m,H-m,1,-1),(W-m,H-m,-1,-1)]:
        d.line([(x,y),(x+sx*L,y)],fill=CYAN+(230,),width=5); d.line([(x,y),(x,y+sy*L)],fill=CYAN+(230,),width=5)
    # top readout bar
    d.rounded_rectangle([70,64,1010,150],radius=18,fill=(2,24,48,170),outline=CYAN+(220,),width=3)
    paste(img,T("اختبار غمر العزل",40,CYAN,FM),800,107)
    paste(img,T(f"SYS 0{seg+1}/07",34,CYAN,FL,rtl=False),205,107)
    # scanning ring right side
    cx,cy=880,430; r=105+10*math.sin(gt*2.2)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=CYAN+(200,),width=4)
    d.ellipse([cx-r*0.62,cy-r*0.62,cx+r*0.62,cy+r*0.62],outline=BLUE+(170,),width=3)
    ang=gt*1.6; d.line([(cx,cy),(cx+r*math.cos(ang),cy+r*math.sin(ang))],fill=CYAN+(230,),width=5)
    d.ellipse([cx-9,cy-9,cx+9,cy+9],fill=CYAN+(255,))
    # background dot grid (slow parallax)
    off=int(gt*6)%54
    for gx in range(54,54,54):
        for gy in range(190+off,1000,54): d.ellipse([gx-2,gy-2,gx+2,gy+2],fill=CYAN+(46,))
    # projector pad rings bottom of subject area
    pcx,pcy=540,965
    for rr,aa in [(330,150),(255,110),(180,80)]:
        d.ellipse([pcx-rr,pcy-rr*0.30,pcx+rr,pcy+rr*0.30],outline=CYAN+(aa,),width=3)
    for k in range(24):
        a=k*math.pi/12+gt*0.15; x1=pcx+330*math.cos(a); y1=pcy+99*math.sin(a); x2=pcx+356*math.cos(a); y2=pcy+107*math.sin(a)
        d.line([(x1,y1),(x2,y2)],fill=CYAN+(120,),width=3)
    # target lock box centre subject
    lp=ease((gt%6)/0.22); bs=int(430-(1-lp)*130); bx,by=540,600
    for (x,y,sx,sy) in [(bx-bs//2,by-bs//2,1,1),(bx+bs//2,by-bs//2,-1,1),(bx-bs//2,by+bs//2,1,-1),(bx+bs//2,by+bs//2,-1,-1)]:
        d.line([(x,y),(x+sx*64,y)],fill=CYAN+(235,),width=6); d.line([(x,y),(x,y+sy*64)],fill=CYAN+(235,),width=6)
    # left data panel bars
    for i in range(0):
        y=300+i*56; w=70+((i*37+int(gt*40))%110)
        d.rectangle([86,y,86+w,y+16],fill=CYAN+(150,))
    # bottom gradient for text
    grad=Image.new("RGBA",(1,H),(0,0,0,0)); px=grad.load()
    for y in range(H): px[0,y]=(2,8,18,int(215*max(0,(y-900)/1020)**1.3))
    img.alpha_composite(grad.resize((W,H)))
def panel(img,items,t,dur):
    d=ImageDraw.Draw(img); p=ease(t/0.35)
    x0=int(90-(1-p)*60); d.rounded_rectangle([x0,1050,W-90,1510],radius=28,fill=(2,24,48,185),outline=CYAN+(235,),width=4)
    # corner ticks
    for (x,y) in [(x0,1050),(W-90,1050),(x0,1510),(W-90,1510)]: d.ellipse([x-10,y-10,x+10,y+10],fill=CYAN+(255,))
    ys=[1145,1280,1415][:len(items)]; ats=[0.05,dur*0.4,dur*0.68][:len(items)]
    for (txt,size,col),y,a in zip(items,ys,ats): reveal(img,txt,size,col,W/2,y,t,a)
def logo(img):
    d=ImageDraw.Draw(img); cx,cy,r=W//2,H-250,78
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,255),outline=ORANGE+(255,),width=3)
    navy=(0,51,102,255)
    d.rectangle([cx-36,cy-42,cx-18,cy+44],fill=navy); d.rectangle([cx+18,cy-42,cx+36,cy+44],fill=navy)
    d.rectangle([cx-36,cy-6,cx+36,cy+10],fill=navy)
    d.arc([cx-28,cy-72,cx+28,cy-22],start=180,end=360,fill=navy,width=8)
    for dx in (-19,0,19): d.line([(cx+dx,cy-55),(cx+dx,cy-44)],fill=ORANGE+(255,),width=4)
    paste(img,T("حمزة الربيعي للتشطيب والترميم",38,(245,242,236),FM),cx,cy+r+42)
SCENES=[
 (imgs[0],[("ركّبت البورسلان قبل العزل؟",62,WHITE),("تره غطّيت المشكلة",76,CYAN),("ما حلّيتها",80,WHITE)]),
 (imgs[1],[("ثقب صغير بالعزل",80,WHITE),("يمرّر الماي للسقف",76,CYAN),("والتصليح تكسير من جديد",62,WHITE)]),
 (imgs[2],[("العزل الصح يصعد عالحيطان",58,WHITE),("الزوايا والبواري تتقوى",72,CYAN),("بشريط شبك مرن",72,WHITE)]),
 (imgs[3],[("سدّ المصرف",84,WHITE),("خمسة سنتيمتر ماي",80,CYAN),("أربعة وعشرين ساعة",80,WHITE)]),
 (imgs[4],[("راقب مستوى الماي والسقف",58,WHITE),("نزل المستوى؟ صلّح هسه",64,CYAN),("مو بعد التركيب",76,WHITE)]),
 (imgs[5],[("نجح الاختبار؟",84,WHITE),("صوّر العزل",80,CYAN),("وركّب وإنت مطمئن",76,WHITE)]),
 (imgs[6],[("بغداد كربلاء الناصرية",64,WHITE),("واتساب 07772373665",56,CYAN),("احفظ الفيديو وتابعنا",72,WHITE)]),
]
def frame(gt):
    seg=len(segs)-1; t=segs[-1]-0.01
    for i,d in enumerate(segs):
        if gt<starts[i]+d: seg=i; t=gt-starts[i]; break
    dur=segs[seg]; img=cover(SCENES[seg][0],t,dur,[-1,0,1,0,-1,1,0][seg])
    hud(img,gt,seg); panel(img,SCENES[seg][1],t,dur)
    if seg==4:
        d=ImageDraw.Draw(img); p=ease((t-dur*0.35)/0.4)
        if p>0.08:
            d.ellipse([430,560,650,880],outline=CYAN+(255,),width=7)
            d.line([(800,480),(640,620)],fill=CYAN+(255,),width=9)
            d.polygon([(630,640),(620,565),(685,600)],fill=CYAN+(255,))
            paste(img,T("5 CM / 24H",84,ORANGE,FL,rtl=False),540,930,alpha=p)
    logo(img)
    d=ImageDraw.Draw(img); d.rounded_rectangle([90,H-78,W-90,H-62],radius=8,fill=(0,0,0,110)); d.rounded_rectangle([90,H-78,90+int((W-180)*gt/total),H-62],radius=8,fill=CYAN+(255,))
    rem=dur-t
    if rem<0.3 and seg<len(segs)-1: img=img.filter(ImageFilter.GaussianBlur((0.3-rem)*22))
    return img.convert("RGB")
# cover
cov=cover(flood,1,4,0); hud(cov,1.2,3)
d=ImageDraw.Draw(cov); d.rounded_rectangle([90,980,W-90,1500],radius=28,fill=(2,24,48,200),outline=CYAN+(255,),width=5)
paste(cov,T("اختبار غمر العزل",96,WHITE),W/2,1140); paste(cov,T("قبل التبليط",96,CYAN),W/2,1290); paste(cov,T("5 CM / 24H",52,CYAN,FL,rtl=False),W/2,1410)
logo(cov); cov.convert("RGB").save(os.path.expanduser("~/workspace/your_files/reno-series/hud-flood-test-cover-v2.jpg"),quality=92)
# music/sfx: low synth pad + whoosh/click/chime-ish
sr=48000; n=int(total*sr); samples=[0.0]*n
chords=[(110,164.8,220),(98,146.8,196),(87.3,130.8,174.6),(98,164.8,246.9)]
for i in range(n):
    tt=i/sr; ch=chords[int(tt//4)%4]; env=0.5+0.5*math.sin(2*math.pi*tt/8)
    samples[i]+=sum(math.sin(2*math.pi*f*tt) for f in ch)*0.016*env
random.seed(11)
for s in starts[1:]:
    last=0
    for i in range(int(0.36*sr)):
        idx=int((s-0.12)*sr)+i
        if 0<=idx<n:
            env=math.sin(math.pi*i/(0.36*sr))**2; last=last*0.82+random.uniform(-1,1)*0.18; samples[idx]+=last*env*0.12
for s in starts:
    for i in range(int(0.05*sr)):
        idx=int(s*sr)+i
        if 0<=idx<n: samples[idx]+=math.sin(2*math.pi*1800*i/sr)*0.04*(1-i/(0.05*sr))
s0=starts[-1]
for i in range(int(0.6*sr)):
    idx=int(s0*sr)+i
    if 0<=idx<n: samples[idx]+=math.sin(2*math.pi*1320*i/sr)*0.05*math.exp(-i/(0.18*sr))
fade=int(1.2*sr)
for i in range(fade): samples[n-1-i]*=i/fade
sfx=os.path.expanduser("~/workspace/video-projects/series-reno/ep-hud/music-sfx.wav")
with wave.open(sfx,"wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
    wf.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,v))*32767)) for v in samples))
voice=os.path.expanduser("~/workspace/video-projects/series-reno/ep-hud/voice-v2-fast.mp3")
filt=f"[1:a]volume=0.94[v];[2:a]volume=0.9[s];[v][s]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.3f}[a]"
cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",voice,"-i",sfx,
 "-filter_complex",filt,"-map","0:v","-map","[a]","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-vf","unsharp=5:5:0.6:5:5:0.0,eq=saturation=1.08:contrast=1.03","-c:a","aac","-b:a","160k","-movflags","+faststart","-t",f"{total:.3f}",OUT]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(int(total*FPS)): proc.stdin.write(frame(i/FPS).tobytes())
proc.stdin.close(); proc.wait(); print(OUT,proc.returncode,round(total,2))

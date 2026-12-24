import subprocess, os, math, random, wave, struct, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,25
BASE=os.path.expanduser("~/workspace/video-projects/series-reno/ep-swiss")
OUT=os.path.expanduser("~/workspace/your_files/reno-series/motion-new-style-2.mp4")
FB="/usr/share/fonts/truetype/noto/NotoKufiArabic-ExtraBold.ttf"; FM="/usr/share/fonts/truetype/noto/NotoKufiArabic-Medium.ttf"; FL="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PAPER=(242,240,234); INK=(20,20,20); SIGNAL=(255,90,0); GREY=(150,148,142); NAVY=(0,51,102); ORANGE=(217,119,54)
A=os.path.join(BASE,"assets")
F=["media-generation-vertical-9-16-photorealistic-c-0-79926dc2-6b12-42d2-8194-7878ff546799.webp",
   "media-generation-vertical-9-16-photorealistic-c-0-fb2d32b4-9bcf-40b2-8661-fd6d7d1c3015.webp",
   "media-generation-vertical-9-16-photorealistic-b-0-03221747-40d4-47ae-b76b-6ef6028937a3.webp",
   "media-generation-vertical-9-16-photorealistic-f-0-86559794-0bd4-4351-84cf-33a919186d0a.webp"]
imgs=[Image.open(os.path.join(A,f)).convert("RGB") for f in F]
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
    w=int(tmp.textlength(text,font=f,**kw))+80; h=int(size*2.1)
    im=Image.new("RGBA",(w,h),(0,0,0,0)); ImageDraw.Draw(im).text((w/2,h/2),text,font=f,fill=color+(255,),anchor="mm",**kw)
    _cache[k]=im; return im
def paste(base,layer,cx,cy,alpha=1,dx=0,dy=0,scale=1):
    if alpha<=0: return
    im=layer
    if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
    if alpha<1:
        im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    base.alpha_composite(im,(int(cx-im.width/2+dx),int(cy-im.height/2+dy)))
def reveal_r(base,text,size,color,right_x,cy,t,start,font=FB):
    # Swiss snap: slide in from right (RTL flush-right), clip feel, no bounce
    p=ease((t-start)/0.32); lay=T(text,size,color,font)
    paste(base,lay,right_x-lay.width/2,cy,alpha=p,dx=(1-p)*90)
    if p>0:
        d=ImageDraw.Draw(base); bw=int(14*p)
        d.rectangle([right_x+18,cy-size*0.62,right_x+18+bw,cy+size*0.62],fill=SIGNAL+(255,))
FX0,FY0,FX1,FY1=90,330,990,1030
def img_in_frame(img,t,dur,panx,pany,zoom0=1.06):
    fw,fh=FX1-FX0,FY1-FY0; p=t/max(dur,0.01); scale=zoom0+0.10*p
    sw,sh=img.size; ar=fw/fh
    cw=min(sw,int(sh*ar)); ch=int(cw/ar); cw=int(cw/scale); ch=int(ch/scale)
    cx=sw/2+panx*(p-0.5)*sw*0.16; cy=sh*0.44+pany*(p-0.5)*sh*0.14
    x0=int(max(0,min(sw-cw,cx-cw/2))); y0=int(max(0,min(sh-ch,cy-ch/2)))
    return img.crop((x0,y0,x0+cw,y0+ch)).resize((fw,fh),Image.LANCZOS).convert("RGBA")
def logo(img):
    # user's account picture/logo kept exactly as previous videos
    d=ImageDraw.Draw(img); cx,cy,r=W//2,1615,72
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,255),outline=INK+(255,),width=3)
    navy=NAVY+(255,)
    d.rectangle([cx-34,cy-40,cx-17,cy+42],fill=navy); d.rectangle([cx+17,cy-40,cx+34,cy+42],fill=navy)
    d.rectangle([cx-34,cy-6,cx+34,cy+10],fill=navy)
    d.arc([cx-27,cy-70,cx+27,cy-21],start=180,end=360,fill=navy,width=8)
    for dx in (-18,0,18): d.line([(cx+dx,cy-53),(cx+dx,cy-42)],fill=ORANGE+(255,),width=4)
    paste(img,T("حمزة الربيعي للتشطيب والترميم",40,INK,FM),cx,cy+r+44)
# (img,panx,pany,giant num,label,[(text,size,color,offset)])
SCENES=[
 (0,-1,0,"01","LAYOUT / BEFORE PIPES",[("مكان المرحاض والمغسلة",72,INK,0.0),("ما يتقرر بعد التبليط",76,INK,2.10),("يتقرر قبل أول بوري",76,SIGNAL,4.18)]),
 (1,1,0,"02","TOO TIGHT",[("إذا المرحاض لزك بالباب",70,INK,0.0),("والمغسلة ضيّقت الحركة",72,INK,1.94),("الحمام يبين أصغر",80,SIGNAL,4.60),("كل يوم",84,INK,6.00)]),
 (0,1,-1,"03","TOILET FIRST",[("قبل التمديدات",84,SIGNAL,0.0),("حدّد مكان المرحاض",76,INK,1.58),("مسافة مريحة للحركة",72,INK,3.32),("گدامه",84,INK,5.00)]),
 (2,-1,0,"04","BASIN CLEAR",[("ثبّت المغسلة بمكان",76,INK,0.0),("ما يعارض الباب",80,SIGNAL,2.50),("ولا يزاحم الدوش",76,INK,4.34)]),
 (0,0,1,"05","DRAW IT FIRST",[("ارسم التوزيع على الأرض",70,INK,0.0),("قبل الشغل",84,SIGNAL,2.24),("وشوفه بعينك",80,INK,2.90)]),
 (3,1,0,"06","NO REWORK",[("التوزيع الصح",88,SIGNAL,0.0),("يوفّر عليك تكسير",76,INK,1.28),("ونقل بواري بعدين",76,INK,3.04)]),
 (3,0,0,"07","HAMZA ALRUBAIIE",[("بغداد  كربلاء  الناصرية",72,INK,3.68),("واتساب 07772373665",64,SIGNAL,5.96),("احفظ الفيديو وتابعنا",76,INK,12.38)]),
]
def scene_frame(seg,t,gt):
    idx,panx,pany,num,label,lines=SCENES[seg]; dur=segs[seg]
    img=Image.new("RGBA",(W,H),PAPER+(255,)); d=ImageDraw.Draw(img)
    # modular grid
    for x in range(90,W-89,90): d.line([(x,0),(x,H)],fill=GREY+(46,),width=1)
    for y in range(0,H,90): d.line([(0,y),(W,y)],fill=GREY+(46,),width=1)
    # header: giant numeral + label + signal bar snapping in
    p=ease(t/0.35)
    paste(img,T(num,150,INK,FL,rtl=False),200,185,alpha=p,dx=-(1-p)*70)
    paste(img,T(label,34,GREY,FL,rtl=False),640,130,alpha=p)
    paste(img,T("توزيع المرحاض والمغسلة",40,INK),640,205,alpha=p)
    d=ImageDraw.Draw(img); d.rectangle([90,285,90+int(900*p),299],fill=SIGNAL+(255,))
    # image block on grid with ink frame, realistic camera move
    pic=img_in_frame(imgs[idx],t,dur,panx,pany); img.alpha_composite(pic,(FX0,FY0))
    d=ImageDraw.Draw(img); d.rectangle([FX0,FY0,FX1,FY1],outline=INK+(255,),width=6)
    d.rectangle([FX0,FY1,FX0+int((FX1-FX0)*clamp(t/dur)),FY1+14],fill=SIGNAL+(255,))
    # text block flush-right on grid
    py0,py1=1100,1490
    d.line([(90,py0-24),(W-90,py0-24)],fill=INK+(255,),width=3)
    n=len(lines); ys=[py0+72+i*((py1-py0-130)/max(n-1,1)) for i in range(n)] if n>1 else [(py0+py1)/2]
    for (txt,size,col,off),y in zip(lines,ys): reveal_r(img,txt,size,col,940,y,t,off)
    logo(img)
    d=ImageDraw.Draw(img)
    d.rectangle([90,H-84,W-90,H-70],fill=GREY+(90,))
    d.rectangle([90,H-84,90+int((W-180)*gt/total),H-70],fill=SIGNAL+(255,))
    return img
def frame(gt):
    seg=len(segs)-1; t=segs[-1]-0.01
    for i,dur in enumerate(segs):
        if gt<starts[i]+dur: seg=i; t=gt-starts[i]; break
    img=scene_frame(seg,t,gt); rem=segs[seg]-t
    if rem<0.28 and seg<len(segs)-1:
        nxt=scene_frame(seg+1,0.28-rem,gt); img=Image.blend(img,nxt,ease(1-rem/0.28))
    return img.convert("RGB")
if __name__=="__main__":
    cov=scene_frame(0,2.8,2.8); d=ImageDraw.Draw(cov)
    cov.alpha_composite(Image.new("RGBA",(W-180,400),PAPER+(255,)),(90,1080))
    d=ImageDraw.Draw(cov); d.rectangle([90,1080,990,1094],fill=SIGNAL+(255,))
    paste(cov,T("مكان المرحاض والمغسلة",76,INK),W/2,1190)
    paste(cov,T("قبل أول بوري",104,SIGNAL),W/2,1330)
    paste(cov,T("التوزيع يتقرر قبل التمديدات",44,INK,FM),W/2,1430)
    cov.convert("RGB").save(os.path.expanduser("~/workspace/your_files/reno-series/motion-new-style-2-cover.jpg"),quality=92)
    sr=48000; n=int(total*sr); samples=[0.0]*n
    chords=[(110,164.8,220),(98,146.8,196),(87.3,130.8,174.6),(98,164.8,246.9)]
    for i in range(n):
        tt=i/sr; ch=chords[int(tt//4)%4]; env=0.5+0.5*math.sin(2*math.pi*tt/8)
        samples[i]+=sum(math.sin(2*math.pi*f*tt) for f in ch)*0.016*env
    random.seed(7)
    for s in starts[1:]:
        last=0
        for i in range(int(0.36*sr)):
            j=int((s-0.12)*sr)+i
            if 0<=j<n:
                env=math.sin(math.pi*i/(0.36*sr))**2; last=last*0.82+random.uniform(-1,1)*0.18; samples[j]+=last*env*0.12
    for s in starts:
        for i in range(int(0.05*sr)):
            j=int(s*sr)+i
            if 0<=j<n: samples[j]+=math.sin(2*math.pi*1800*i/sr)*0.04*(1-i/(0.05*sr))
    for i in range(int(0.6*sr)):
        j=int(starts[-1]*sr)+i
        if 0<=j<n: samples[j]+=math.sin(2*math.pi*1320*i/sr)*0.05*math.exp(-i/(0.18*sr))
    fade=int(1.2*sr)
    for i in range(fade): samples[n-1-i]*=i/fade
    sfx=os.path.join(BASE,"music-sfx.wav")
    with wave.open(sfx,"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,v))*32767)) for v in samples))
    voice=os.path.join(BASE,"voice-fast.mp3")
    filt=f"[1:a]volume=0.94,apad[v];[2:a]volume=0.9[s];[v][s]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.3f}[a]"
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",voice,"-i",sfx,
     "-filter_complex",filt,"-map","0:v","-map","[a]","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-vf","unsharp=5:5:0.5:5:5:0.0,eq=saturation=1.06:contrast=1.03","-c:a","aac","-b:a","160k","-movflags","+faststart","-t",f"{total:.3f}",OUT]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(total*FPS)): proc.stdin.write(frame(i/FPS).tobytes())
    proc.stdin.close(); proc.wait(); print(OUT,proc.returncode,round(total,2))

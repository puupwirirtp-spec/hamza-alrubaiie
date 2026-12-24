import subprocess, os, math, random, wave, struct, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W,H,FPS=1080,1920,25
BASE=os.path.expanduser("~/workspace/video-projects/series-reno/ep-blueprint")
OUT=os.path.expanduser("~/workspace/your_files/reno-series/motion-new-style.mp4")
FB="/usr/share/fonts/truetype/noto/NotoKufiArabic-ExtraBold.ttf"; FM="/usr/share/fonts/truetype/noto/NotoKufiArabic-Medium.ttf"; FL="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
WHITE=(245,248,255); CYAN=(140,200,255); RED=(220,40,40); NAVY=(0,51,102); ORANGE=(217,119,54)
A=os.path.join(BASE,"assets")
F=["media-generation-vertical-9-16-photorealistic-c-0-9175de2f-cd2f-4a5a-9734-912c27f5f9b9.webp",
   "media-generation-vertical-9-16-photorealistic-c-0-d370d8c8-61b7-4caf-8999-d7618b52e5d7.webp",
   "media-generation-vertical-9-16-photorealistic-c-0-d84a546e-f8bc-4b4f-ab46-89a64bec94e3.webp",
   "media-generation-vertical-9-16-photorealistic-f-0-20fb8e4e-3347-4861-8778-987037070cbc.webp"]
imgs=[Image.open(os.path.join(A,f)).convert("RGB") for f in F]
# scene image index: hook=pipes wall, pressure=manifold, slope=drain, photo=pipes wall(alt crop), recap=manifold alt, cta=finished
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
def paste(base,layer,cx,cy,alpha=1,dy=0,scale=1,blur=0):
    if alpha<=0: return
    im=layer
    if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
    if blur>0.5: im=im.filter(ImageFilter.GaussianBlur(blur))
    if alpha<1:
        im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    base.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2+dy)))
def reveal(base,text,size,color,cx,cy,t,start,font=FB):
    p=ease((t-start)/0.30); paste(base,T(text,size,color,font),cx,cy,alpha=p,dy=(1-p)*26,scale=0.96+0.04*p,blur=(1-p)*6)
# blueprint paper background (precomputed, grid parallax via offset crop)
def make_bg():
    bg=Image.new("RGBA",(W+80,H+80),(10,61,145,255)); d=ImageDraw.Draw(bg)
    for y in range(0,H+80,4):
        c=(10+int(14*y/(H+80)),61+int(10*y/(H+80)),145-int(25*y/(H+80)),255)
        d.line([(0,y),(W+80,y)],fill=c,width=4)
    for x in range(0,W+80,45): d.line([(x,0),(x,H+80)],fill=(255,255,255,26),width=1)
    for y in range(0,H+80,45): d.line([(0,y),(W+80,y)],fill=(255,255,255,26),width=1)
    for x in range(0,W+80,225): d.line([(x,0),(x,H+80)],fill=(255,255,255,55),width=2)
    for y in range(0,H+80,225): d.line([(0,y),(W+80,y)],fill=(255,255,255,55),width=2)
    return bg
BG=make_bg()
FX0,FY0,FX1,FY1=90,300,990,1030  # image frame
def img_in_frame(img,t,dur,panx,pany,zoom0=1.06):
    fw,fh=FX1-FX0,FY1-FY0; p=t/max(dur,0.01)
    scale=zoom0+0.10*p
    # crop window in source coords with aspect fw/fh
    sw,sh=img.size; ar=fw/fh
    cw=min(sw,int(sh*ar)); ch=int(cw/ar)
    cw=int(cw/scale); ch=int(ch/scale)
    cx=sw/2+panx*(p-0.5)*sw*0.16; cy=sh*0.44+pany*(p-0.5)*sh*0.14
    x0=int(max(0,min(sw-cw,cx-cw/2))); y0=int(max(0,min(sh-ch,cy-ch/2)))
    return img.crop((x0,y0,x0+cw,y0+ch)).resize((fw,fh),Image.LANCZOS).convert("RGBA")
def dim_h(d,x0,x1,y,label=None):
    d.line([(x0,y),(x1,y)],fill=WHITE+(220,),width=3)
    for x,s in [(x0,1),(x1,-1)]:
        d.polygon([(x,y),(x+s*22,y-8),(x+s*22,y+8)],fill=WHITE+(255,))
        d.line([(x,y-16),(x,y+16)],fill=WHITE+(220,),width=3)
def dim_v(d,x,y0,y1):
    d.line([(x,y0),(x,y1)],fill=WHITE+(220,),width=3)
    for y,s in [(y0,1),(y1,-1)]:
        d.polygon([(x,y),(x-8,y+s*22),(x+8,y+s*22)],fill=WHITE+(255,))
        d.line([(x-16,y),(x+16,y)],fill=WHITE+(220,),width=3)
def balloon(img,cx,cy,num,t,start=0.15):
    p=ease((t-start)/0.35)
    if p<=0: return
    d=ImageDraw.Draw(img); r=int(46*(0.6+0.4*p))
    d.line([(cx+r*0.7,cy+r*0.7),(cx+120,cy+110)],fill=WHITE+(230,),width=4)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(10,61,145,255),outline=WHITE+(255,),width=5)
    paste(img,T(str(num),52,WHITE,FL,rtl=False),cx,cy,alpha=p)
def stamp(img,cx,cy,text,t,start):
    p=clamp((t-start)/0.28)
    if p<=0: return
    sc=1.7-0.7*ease(p); alpha=min(1,p*2)
    lay=Image.new("RGBA",(500,210),(0,0,0,0)); d=ImageDraw.Draw(lay)
    d.rounded_rectangle([12,12,488,198],radius=24,fill=(255,255,255,70),outline=RED+(255,),width=11)
    d.rounded_rectangle([32,32,468,178],radius=16,outline=RED+(210,),width=4)
    paste(lay,T(text,88,RED),250,105)
    lay=lay.rotate(9,expand=True,resample=Image.BICUBIC)
    paste(img,lay,cx,cy,alpha=alpha*0.92,scale=sc)
def logo(img):
    d=ImageDraw.Draw(img); cx,cy,r=W//2,1615,72
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,255),outline=WHITE+(255,),width=3)
    navy=NAVY+(255,)
    d.rectangle([cx-34,cy-40,cx-17,cy+42],fill=navy); d.rectangle([cx+17,cy-40,cx+34,cy+42],fill=navy)
    d.rectangle([cx-34,cy-6,cx+34,cy+10],fill=navy)
    d.arc([cx-27,cy-70,cx+27,cy-21],start=180,end=360,fill=navy,width=8)
    for dx in (-18,0,18): d.line([(cx+dx,cy-53),(cx+dx,cy-42)],fill=ORANGE+(255,),width=4)
    paste(img,T("حمزة الربيعي للتشطيب والترميم",40,WHITE,FM),cx,cy+r+44)
# (img idx, panx, pany, balloon num or None, latin label, [(text,size,color,offset)...])
SCENES=[
 (0,-1,0,None,"PLUMBING / BEFORE CLOSING",[("قبل لا تسدّ الحايط",76,WHITE,0.0),("على البواري، وقّف",80,CYAN,1.0),("ثلاث فحوصات إذا فاتتك",68,WHITE,2.34),("التكسير يرجع من جديد",72,WHITE,4.14)]),
 (1,1,0,1,"PRESSURE TEST",[("أولا فحص الضغط",80,CYAN,0.0),("اضغط وراقب العداد",74,WHITE,0.64),("نزل المؤشر؟ أكو تسريب",72,WHITE,2.78),("صلّحه وهو مكشوف گدامك",66,WHITE,4.88)]),
 (2,0,1,2,"DRAINAGE SLOPE",[("ثانيا ميول التصريف",76,CYAN,0.0),("الماي باتجاه المصرف",74,WHITE,1.94),("مو يركد بنص البوري",74,WHITE,4.0),("ريحة وانسداد",80,WHITE,6.0)]),
 (0,1,-1,3,"PHOTOGRAPH PIPES",[("ثالثا صوّر البواري",80,CYAN,0.0),("قبل الإغلاق",84,WHITE,2.16),("الصورة باجر توفّر عليك",68,WHITE,3.10),("حفر وتخمين",84,WHITE,4.76)]),
 (1,-1,1,None,"CHECK / SLOPE / PHOTO",[("فحص، ميول، تصوير",80,CYAN,0.0),("وبعدها سدّ وإنت مطمئن",68,WHITE,2.14),("الشغل الصح يبين",80,WHITE,3.98),("قبل ما يختفي",84,WHITE,5.84)]),
 (3,0,0,None,"FINISHED BATHROOM",[("بغداد  كربلاء  الناصرية",72,WHITE,2.16),("واتساب 07772373665",64,CYAN,4.16),("احفظ الفيديو وتابعنا",76,WHITE,9.86)]),
]
def scene_frame(seg,t,gt):
    idx,panx,pany,num,label,lines=SCENES[seg]; dur=segs[seg]
    ox=int(20+14*math.sin(gt*0.25)); oy=int(20+14*math.cos(gt*0.2))
    img=BG.crop((ox,oy,ox+W,oy+H)).copy()
    d=ImageDraw.Draw(img)
    # outer sheet border + title block
    d.rectangle([36,36,W-36,H-36],outline=WHITE+(200,),width=3)
    d.rectangle([36,36,W-36,196],outline=WHITE+(200,),width=3)
    d.line([(560,36),(560,196)],fill=WHITE+(160,),width=2)
    paste(img,T("أخطاء التمديدات قبل الإغلاق",38,WHITE),802,90)
    paste(img,T("حمزة الربيعي للتشطيب والترميم",30,CYAN,FM),802,150)
    paste(img,T("DWG: BP-PLUMB-01",30,WHITE,FL,rtl=False),298,80)
    paste(img,T("SHEET 01 / BLUEPRINT",28,CYAN,FL,rtl=False),298,128)
    paste(img,T(label,28,WHITE,FL,rtl=False),298,168)
    # dimension lines around image frame
    dim_h(d,FX0,FX1,FY0-42); dim_v(d,FX0-42,FY0,FY1)
    paste(img,T("CHECK BEFORE CLOSING",26,CYAN,FL,rtl=False),W//2,FY0-74)
    # image with white frame (draw-in)
    pic=img_in_frame(imgs[idx],t,dur,panx,pany)
    img.alpha_composite(pic,(FX0,FY0))
    d=ImageDraw.Draw(img)
    d.rectangle([FX0,FY0,FX1,FY1],outline=WHITE+(255,),width=6)
    # corner registration marks
    for (x,y,sx,sy) in [(FX0,FY0,1,1),(FX1,FY0,-1,1),(FX0,FY1,1,-1),(FX1,FY1,-1,-1)]:
        d.line([(x-sx*26,y),(x+sx*26,y)],fill=WHITE+(220,),width=3)
        d.line([(x,y-sy*26),(x,y+sy*26)],fill=WHITE+(220,),width=3)
    if num: balloon(img,150,380,num,t)
    if seg==4: stamp(img,760,880,"مفحوص",t,2.3)
    if seg==0: stamp(img,760,880,"وقّف",t,1.05)
    # text panel: dashed white border on darker blue
    py0,py1=1080,1490
    panel=Image.new("RGBA",(W-180,py1-py0),(6,38,92,215)); img.alpha_composite(panel,(90,py0))
    d=ImageDraw.Draw(img)
    dash=26
    for x in range(90,W-90,dash*2):
        d.line([(x,py0),(min(x+dash,W-90),py0)],fill=WHITE+(235,),width=4)
        d.line([(x,py1),(min(x+dash,W-90),py1)],fill=WHITE+(235,),width=4)
    for y in range(py0,py1,dash*2):
        d.line([(90,y),(90,min(y+dash,py1))],fill=WHITE+(235,),width=4)
        d.line([(W-90,y),(W-90,min(y+dash,py1))],fill=WHITE+(235,),width=4)
    n=len(lines); ys=[py0+78+i*((py1-py0-140)/max(n-1,1)) for i in range(n)] if n>1 else [(py0+py1)/2]
    for (txt,size,col,off),y in zip(lines,ys): reveal(img,txt,size,col,W/2,y,t,off)
    logo(img)
    d=ImageDraw.Draw(img)
    d.rounded_rectangle([90,H-84,W-90,H-68],radius=8,fill=(0,0,0,90))
    d.rounded_rectangle([90,H-84,90+int((W-180)*gt/total),H-68],radius=8,fill=WHITE+(255,))
    return img
def frame(gt):
    seg=len(segs)-1; t=segs[-1]-0.01
    for i,dur in enumerate(segs):
        if gt<starts[i]+dur: seg=i; t=gt-starts[i]; break
    img=scene_frame(seg,t,gt)
    # 0.28s crossfade into next scene at boundary
    rem=segs[seg]-t
    if rem<0.28 and seg<len(segs)-1:
        nxt=scene_frame(seg+1,0.28-rem,gt)
        img=Image.blend(img,nxt,ease(1-rem/0.28))
    return img.convert("RGB")
if __name__=="__main__":
    # cover: hook scene with big title
    cov=scene_frame(0,2.6,2.6)
    d=ImageDraw.Draw(cov)
    cov2=cov.copy(); panel=Image.new("RGBA",(W-180,430),(6,38,92,225)); cov2.alpha_composite(panel,(90,1060))
    d=ImageDraw.Draw(cov2); d.rectangle([90,1060,W-90,1490],outline=WHITE+(255,),width=5)
    paste(cov2,T("أخطاء التمديدات",96,WHITE),W/2,1180)
    paste(cov2,T("قبل الإغلاق",110,CYAN),W/2,1320)
    paste(cov2,T("فحص الضغط • الميول • التصوير",44,WHITE,FM),W/2,1435)
    cov2.convert("RGB").save(os.path.expanduser("~/workspace/your_files/reno-series/motion-new-style-cover.jpg"),quality=92)
    # music/sfx synth (low pad + whoosh/click/chime per guide levels)
    sr=48000; n=int(total*sr); samples=[0.0]*n
    chords=[(110,164.8,220),(98,146.8,196),(87.3,130.8,174.6),(98,164.8,246.9)]
    for i in range(n):
        tt=i/sr; ch=chords[int(tt//4)%4]; env=0.5+0.5*math.sin(2*math.pi*tt/8)
        samples[i]+=sum(math.sin(2*math.pi*f*tt) for f in ch)*0.016*env
    random.seed(7)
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
    for i in range(int(0.6*sr)):
        idx=int(starts[-1]*sr)+i
        if 0<=idx<n: samples[idx]+=math.sin(2*math.pi*1320*i/sr)*0.05*math.exp(-i/(0.18*sr))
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

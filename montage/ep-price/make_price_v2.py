"""Why bathroom price differs v1 — Bauhaus Shapes style adapted from
lemo-opuscar (lemomo-ai/lemo-opuscar): cream ground, primary red/blue/yellow
geometry, black bars, circle/triangle/square motifs, offset photo window.
1080x1920 30fps. Free alternative voice (system TTS, deep warm male),
timings from faster-whisper transcript of voice-v2-deep.mp3."""
import subprocess, os, math, random, wave, struct
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=1080,1920,30
BASE=os.path.expanduser("~/workspace/video-projects/series-reno/ep-price")
OUT=os.path.expanduser("~/workspace/your_files/reno-series/why-price-differs-v2.mp4")
FB="/usr/share/fonts/truetype/noto/NotoKufiArabic-ExtraBold.ttf"
FM="/usr/share/fonts/truetype/noto/NotoKufiArabic-Medium.ttf"
FL="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CREAM=(243,238,226); INK=(24,24,24); RED=(196,44,36); BLUE=(30,74,140); YEL=(238,184,32); NAVY=(20,42,68); COPPER=(217,119,54)
A=os.path.join(BASE,"assets")
F=["media-generation-brand-new-unique-vertical-9-16-0-c29d035a-a9bb-426e-9779-7d7840b61918.webp", # two bathrooms
   "media-generation-brand-new-unique-vertical-9-16-0-7c835987-021a-4a51-9576-052cf8a7e90a.webp", # demolition pipes
   "media-generation-brand-new-unique-vertical-9-16-0-5c68cb97-593e-437e-be4f-9dedfcd776f0.webp", # waterproofing
   "media-generation-brand-new-unique-vertical-9-16-0-a0b19ce8-b6a3-4e02-9207-29d26e3bdd04.webp", # porcelain fixtures
   "media-generation-photorealistic-vertical-9-16-w-0-6c321ce0-5e4d-40a2-a171-04cc0e0542ab.webp", # stairs transport
   "media-generation-photorealistic-vertical-9-16-c-0-7d563088-3efa-4280-bfaa-86001f250b84.webp", # tiling work
   "media-generation-photorealistic-vertical-9-16-s-0-7e76f84e-f2b8-4c3c-9073-95a7384a1623.webp"] # split before/after
imgs=[Image.open(os.path.join(A,f)).convert("RGB") for f in F]
starts=[0,6.48,11.44,17.04,23.28,27.12,32.00]
end=42.20
segs=[starts[i+1]-starts[i] for i in range(len(starts)-1)]+[end-starts[-1]]
total=end
def clamp(v): return max(0.0,min(1.0,v))
def ease(v): v=clamp(v); return 1-(1-v)**3
_cache={}
def T(text,size,color,font=FB,rtl=True):
    k=(text,size,color,font)
    if k in _cache: return _cache[k]
    f=ImageFont.truetype(font,size); tmp=ImageDraw.Draw(Image.new("RGBA",(10,10)))
    kw=dict(direction="rtl",language="ar") if rtl else {}
    w=int(tmp.textlength(text,font=f,**kw))+90; h=int(size*2.1)
    im=Image.new("RGBA",(w,h),(0,0,0,0))
    ImageDraw.Draw(im).text((w/2,h/2),text,font=f,fill=color+(255,),anchor="mm",**kw)
    _cache[k]=im; return im
def paste(base,layer,cx,cy,alpha=1,dx=0,dy=0,scale=1,rot=0):
    if alpha<=0: return
    im=layer
    if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
    if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    if alpha<1:
        im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
    base.alpha_composite(im,(int(cx-im.width/2+dx),int(cy-im.height/2+dy)))
FX0,FY0,FX1,FY1=110,360,970,1130
def img_frame(img,t,dur,panx,pany,zoom0=1.05):
    fw,fh=FX1-FX0,FY1-FY0; p=t/max(dur,.01); scale=zoom0+0.09*p
    sw,sh=img.size; ar=fw/fh; cw=min(sw,int(sh*ar)); ch=int(cw/ar)
    cw=int(cw/scale); ch=int(ch/scale)
    cx=sw*.5+panx*(p-.5)*sw*.14; cy=sh*.46+pany*(p-.5)*sh*.10
    a=int(max(0,min(sw-cw,cx-cw/2))); b=int(max(0,min(sh-ch,cy-ch/2)))
    return img.crop((a,b,a+cw,b+ch)).resize((fw,fh),Image.LANCZOS).convert("RGBA")
def logo(img):
    d=ImageDraw.Draw(img); cx,cy,r=W//2,1655,64
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,255),outline=INK+(255,),width=4)
    navy=NAVY+(255,)
    d.rectangle([cx-30,cy-34,cx-15,cy+36],fill=navy); d.rectangle([cx+15,cy-34,cx+30,cy+36],fill=navy)
    d.rectangle([cx-30,cy-5,cx+30,cy+9],fill=navy)
    d.arc([cx-24,cy-62,cx+24,cy-18],start=180,end=360,fill=navy,width=7)
    for dx in (-16,0,16): d.line([(cx+dx,cy-46),(cx+dx,cy-36)],fill=COPPER+(255,),width=4)
    paste(img,T("حمزة الربيعي للترميم والتشطيب",38,INK,FM),cx,cy+r+44)
SCENES=[
 (0,-1,0,"SAME SIZE / DIFFERENT PRICE",[("نفس القياس",96,INK,0),("سعر مختلف",104,RED,1.76),("مو بس بورسلان وخلاطات",66,BLUE,4.56)]),
 (1,1,-1,"DEMOLITION & PIPES",[("تفليش كامل",92,RED,1.06),("وتبديل بواري ومجاري",66,INK,1.9),("والثاني شغله أخف",70,BLUE,3.64)]),
 (2,-1,0,"WATERPROOFING",[("عزل تعبان",92,BLUE,0.74),("يحتاج شغل من الأساس",62,INK,1.74),("والثاني جاهز أكثر",70,RED,2.92)]),
 (3,1,0,"MATERIALS & FIXTURES",[("المواد والتجهيزات تفرق",74,INK,0),("شرقي لو غربي معلّق",76,RED,3.3),("دش لو بانيو",80,BLUE,5.26)]),
 (4,-1,-1,"FLOOR & CITY",[("حتى الطابق والمدينة",78,INK,0),("يأثرون على النقل والتنظيم",64,RED,1.64)]),
 (5,1,0,"COMPARE THE ITEMS",[("لا تقارن الرقم بس",84,RED,1.78),("قارن شنو داخل بيه",84,BLUE,3.46)]),
 (6,-1,0,"SEND MEASUREMENT",[("ارسل القياس والفيديو والمدينة",52,INK,0),("ونحسبه إلك بند بند",84,RED,3.38),("بغداد وكربلاء والناصرية",72,BLUE,7.34)]),
]
def kinetic(img,text,size,color,cy,t,start):
    p=ease((t-start)/0.32)
    if p<=0: return
    paste(img,T(text,size,color),W/2,cy,alpha=p,scale=.84+.16*p,dx=(1-p)*-70)
    d=ImageDraw.Draw(img); wl=min(720,int(T(text,size,color).width*.6))
    d.rectangle([W/2-wl/2*p,cy+size*.72,W/2+wl/2*p,cy+size*.72+10],fill=YEL+(255,))
def scene_frame(seg,t,gt):
    idx,panx,pany,label,lines=SCENES[seg]; dur=segs[seg]
    img=Image.new("RGBA",(W,H),CREAM+(255,)); d=ImageDraw.Draw(img)
    # Bauhaus geometry layers, independently moving
    d.rectangle([0,0,W,54],fill=INK+(255,))
    for i,c in enumerate([RED,YEL,BLUE]):
        x=56+i*76+int(8*math.sin(gt*1.4+i))
        d.ellipse([x,72,x+44,116],fill=c+(255,))
    # rotating triangle top-left, sliding semicircle right, square bottom-left
    tri=Image.new("RGBA",(220,220),(0,0,0,0)); td=ImageDraw.Draw(tri)
    td.polygon([(110,16),(204,196),(16,196)],fill=YEL+(255,),outline=INK+(255,))
    paste(img,tri.resize((130,130)),86,300,rot=gt*22)
    sx=int(1030+24*math.sin(gt*1.1))
    d.pieslice([sx-90,190,sx+90,370],start=90,end=270,fill=BLUE+(255,))
    sq=Image.new("RGBA",(150,150),(0,0,0,0)); sd=ImageDraw.Draw(sq)
    sd.rectangle([8,8,142,142],fill=RED+(255,),outline=INK+(255,),width=5)
    paste(img,sq.resize((96,96)),76,1510,rot=-gt*16)
    d.rectangle([W-150,1420,W-40,1452],fill=INK+(255,))
    d.rectangle([W-150,1472,W-80,1504],fill=YEL+(255,))
    p=ease(t/.4)
    paste(img,T(label,36,INK,FL,rtl=False),W/2,118,alpha=p,dy=-(1-p)*36)
    paste(img,T("ليش سعر الحمام يختلف؟",52,INK),W/2,262,alpha=p,scale=.9+.1*p)
    # offset shadow block + photo with slide-in mask feel
    off=int((1-ease(t/.45))*90)
    d.rectangle([FX0+26,FY0+26,FX1+26,FY1+26],fill=BLUE+(255,))
    pic=img_frame(imgs[idx],t,dur,panx,pany)
    img.alpha_composite(pic,(FX0+off,FY0))
    d=ImageDraw.Draw(img); d.rectangle([FX0+off,FY0,FX1+off,FY1],outline=INK+(255,),width=6)
    # price tag chip on hook/final
    if seg in (0,5):
        chip=Image.new("RGBA",(300,120),(0,0,0,0)); cd=ImageDraw.Draw(chip)
        cd.rounded_rectangle([4,4,296,116],radius=26,fill=RED+(255,),outline=INK+(255,),width=4)
        paste(img,chip,800,430,rot=-8+3*math.sin(gt*2))
        paste(img,T("السعر؟",62,(255,255,255)),800,430,rot=-8+3*math.sin(gt*2))
    py0,py1=1245,1525; n=len(lines)
    ys=[py0+i*((py1-py0)/max(n-1,1)) for i in range(n)] if n>1 else [(py0+py1)/2]
    for (txt,size,col,off2),y in zip(lines,ys): kinetic(img,txt,size,col,y,t,off2)
    logo(img)
    d=ImageDraw.Draw(img)
    d.rectangle([90,H-62,W-90,H-50],fill=(0,0,0,70))
    d.rectangle([90,H-62,90+int((W-180)*gt/total),H-50],fill=RED+(255,))
    return img
def frame(gt):
    seg=len(segs)-1; t=segs[-1]-.01
    for i,dur in enumerate(segs):
        if gt<starts[i]+dur: seg=i; t=gt-starts[i]; break
    img=scene_frame(seg,t,gt)
    if seg>0 and t<0.28:  # bauhaus bars wipe
        k=ease(t/.28); d=ImageDraw.Draw(img)
        for i,c in enumerate([RED,YEL,BLUE,INK]):
            bw=int(W*(1-k)); y0=i*(H//4)
            d.rectangle([0,y0,bw,y0+H//4],fill=c+(255,))
    return img.convert("RGB")
if __name__=="__main__":
    sr=48000; n=int(total*sr); samples=[0.0]*n
    chords=[(220,261.6,329.6),(196,246.9,293.7),(174.6,220,261.6),(261.6,329.6,392)]
    for i in range(n):
        tt=i/sr; ch=chords[int(tt//3.6)%4]
        env=.5+.5*math.sin(2*math.pi*tt/7.2)
        samples[i]+=sum(math.sin(2*math.pi*f*tt) for f in ch)*0.008*env
        beat=tt*2.0
        samples[i]+=math.sin(2*math.pi*82.4*tt)*0.016*(1-(beat%1))**1.5
    random.seed(31); last=0
    for s in starts[1:]:
        last=0
        for i in range(int(.34*sr)):
            j=int((s-.04)*sr)+i
            if 0<=j<n:
                env=math.sin(math.pi*i/(.34*sr))**2
                last=last*.8+random.uniform(-1,1)*.2
                samples[j]+=last*env*.09
    for s in [starts[5]+3.46,starts[6]+3.38]:
        for f in (1318.5,1760):
            for i in range(int(.6*sr)):
                j=int(s*sr)+i
                if 0<=j<n: samples[j]+=math.sin(2*math.pi*f*i/sr)*.024*math.exp(-i/(.2*sr))
    fade=int(1.1*sr)
    for i in range(fade): samples[n-1-i]*=i/fade
    sfx=os.path.join(BASE,"music-sfx.wav")
    with wave.open(sfx,"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes(b"".join(struct.pack("<h",int(max(-1,min(1,v))*32767)) for v in samples))
    voice=os.path.join(BASE,"voice-v2-deep.mp3")
    filt=f"[1:a]volume=0.94,apad[v];[2:a]volume=0.9[s];[v][s]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.3f}[a]"
    cmd=["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",voice,"-i",sfx,
         "-filter_complex",filt,"-map","0:v","-map","[a]","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",
         "-vf","unsharp=5:5:0.5:5:5:0.0,eq=saturation=1.05:contrast=1.03","-c:a","aac","-b:a","160k","-movflags","+faststart","-t",f"{total:.3f}",OUT]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(total*FPS)): proc.stdin.write(frame(i/FPS).tobytes())
    proc.stdin.close(); proc.wait(); print(OUT,proc.returncode,round(total,2))

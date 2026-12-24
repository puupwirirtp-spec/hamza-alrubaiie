import subprocess,os,math,random,wave,struct,sys
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
BASE=os.path.expanduser("~/workspace/video-projects/series-reno/ep-modern")
OUT=os.path.expanduser("~/workspace/your_files/reno-series/modern-transformation.mp4")
FB="/usr/share/fonts/truetype/noto/NotoKufiArabic-ExtraBold.ttf"; FM="/usr/share/fonts/truetype/noto/NotoKufiArabic-Medium.ttf"; FL="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CREAM=(243,236,220); INK=(18,18,18); RED=(205,32,28); NAVY=(0,51,102); ORANGE=(217,119,54)
A=os.path.join(BASE,"assets")
F=["media-generation-vertical-9-16-photorealistic-p-0-2a96a0b4-a530-4d03-b0a3-51a8a2335111.webp",
"media-generation-vertical-9-16-photorealistic-c-0-479a58a0-ff18-4b9b-af3d-413be86743c3.webp",
"media-generation-vertical-9-16-photorealistic-c-0-301811fa-055c-4f4e-ae90-8738e800c01d.webp",
"media-generation-brand-new-vertical-9-16-photor-0-852c0872-e242-493f-be03-a0b8a76ad245.webp",
"media-generation-vertical-9-16-photorealistic-c-0-be84f40f-1b56-46ea-9c76-259433a8628e.webp",
"media-generation-brand-new-vertical-9-16-photor-0-099cf57b-49d3-499c-946e-c83844a1056b.webp"]
imgs=[Image.open(os.path.join(A,f)).convert("RGB") for f in F]
starts=[0,3.39,11.95,14.70,17.55,23.16,30.76,35.23]; end=47.77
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
def paste(base,layer,cx,cy,alpha=1,dx=0,dy=0,scale=1,rot=0):
 if alpha<=0: return
 im=layer
 if scale!=1: im=im.resize((max(1,int(im.width*scale)),max(1,int(im.height*scale))),Image.LANCZOS)
 if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
 if alpha<1:
  im=im.copy(); im.putalpha(im.getchannel("A").point(lambda v:int(v*alpha)))
 base.alpha_composite(im,(int(cx-im.width/2+dx),int(cy-im.height/2+dy)))
FX0,FY0,FX1,FY1=80,320,1000,1040
def img_frame(img,t,dur,panx,pany,box=(FX0,FY0,FX1,FY1),zoom0=1.05):
 x0,y0,x1,y1=box; fw,fh=x1-x0,y1-y0; p=t/max(dur,0.01); scale=zoom0+0.11*p
 sw,sh=img.size; ar=fw/fh; cw=min(sw,int(sh*ar)); ch=int(cw/ar); cw=int(cw/scale); ch=int(ch/scale)
 cx=sw/2+panx*(p-0.5)*sw*0.15; cy=sh*0.44+pany*(p-0.5)*sh*0.13
 a=int(max(0,min(sw-cw,cx-cw/2))); b=int(max(0,min(sh-ch,cy-ch/2)))
 return img.crop((a,b,a+cw,b+ch)).resize((fw,fh),Image.LANCZOS).convert("RGBA")
def logo(img):
 d=ImageDraw.Draw(img); cx,cy,r=W//2,1615,72
 d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(255,255,255,255),outline=INK+(255,),width=3)
 navy=NAVY+(255,)
 d.rectangle([cx-34,cy-40,cx-17,cy+42],fill=navy); d.rectangle([cx+17,cy-40,cx+34,cy+42],fill=navy)
 d.rectangle([cx-34,cy-6,cx+34,cy+10],fill=navy)
 d.arc([cx-27,cy-70,cx+27,cy-21],start=180,end=360,fill=navy,width=8)
 for dx in (-18,0,18): d.line([(cx+dx,cy-53),(cx+dx,cy-42)],fill=ORANGE+(255,),width=4)
 paste(img,T("حمزة الربيعي للتشطيب والترميم",40,INK,FM),cx,cy+r+44)
# idx(-1 split),panx,pany,label,lines(text,size,color,offset)
SCENES=[
(-1,0,0,"BEFORE / AFTER",[("شوفوا شلون قلبنا هالحمام",66,INK,0),("من حال إلى حال!",92,RED,1.7)]),
(0,-1,0,"THE PROBLEM",[("الزبون گال حمامي تعبان",68,INK,0),("بس ما أريد أهدّ البيت",72,INK,3.4),("الشغل الصح يبدي من الجذر",74,RED,6.2)]),
(1,1,-1,"DEMOLITION",[("كسّرنا القديم",88,RED,0),("وشلنا البواري التعبانة",72,INK,1.3)]),
(2,-1,0,"NEW PLUMBING",[("مدّينا تأسيس جديد",78,INK,0),("للماي والمجاري",84,RED,1.4)]),
(3,1,0,"WATERPROOFING",[("عزلنا الأرضية والزوايا",74,INK,0),("واختبرناها قبل لا نبلّط",74,RED,2.4),("حتى ما يرجع التسريب",70,INK,4.2)]),
(4,-1,-1,"PORCELAIN",[("بورسلان كبير",84,RED,0),("خلاطات دفن وقاطع جام",70,INK,2.2),("ومرحاض معلّق",80,INK,5.2)]),
(5,0,1,"THE RESULT",[("وهاي النتيجة گدامكم",78,RED,0),("نفس المساحة",84,INK,2.0),("أوسع وأنظف وأفخم",78,INK,3.2)]),
(5,1,0,"HAMZA ALRUBAIIE",[("بغداد  كربلاء  الناصرية",72,INK,4.7),("واتساب 07772373665",64,RED,7.0),("احفظ الفيديو وتابعنا",76,INK,10.6)]),
]
def slam(img,text,size,color,cy,t,start):
 p=ease((t-start)/0.30)
 if p<=0: return
 paste(img,T(text,size,color),W/2,cy,alpha=p,scale=1.25-0.25*p,dy=(1-p)*40)
def scene_frame(seg,t,gt):
 idx,panx,pany,label,lines=SCENES[seg]; dur=segs[seg]
 img=Image.new("RGBA",(W,H),CREAM+(255,)); d=ImageDraw.Draw(img)
 # constructivist diagonal bars + halftone dots (independent layers, parallax drift)
 drift=int(30*math.sin(gt*0.7))
 d.polygon([(0,0),(W,0),(W,150),(0,260)],fill=INK+(255,))
 d.polygon([(0,190+drift),(620,90+drift),(620,150+drift),(0,250+drift)],fill=RED+(255,))
 for gx in range(60,W,54):
  for gy in range(1080,1500,54):
   r=5 if (gx//54+gy//54)%2 else 3; d.ellipse([gx-r,gy-r,gx+r,gy+r],fill=INK+(36,))
 p=ease(t/0.35)
 paste(img,T(label,40,CREAM,FL,rtl=False),W/2,92,alpha=p,dx=-(1-p)*80)
 paste(img,T("ترميم حمام قديم",42,RED),W/2,238,alpha=p,dx=(1-p)*80)
 if idx==-1:
  # split before/after with diagonal seam sweeping
  left=img_frame(imgs[0],t,dur,-1,0); right=img_frame(imgs[5],t,dur,1,0)
  img.alpha_composite(left,(FX0,FY0))
  seam=int(FX0+(FX1-FX0)*(0.85-0.35*ease(t/dur)))
  mask=Image.new("L",(FX1-FX0,FY1-FY0),0); md=ImageDraw.Draw(mask)
  md.polygon([(seam-FX0+120,0),(FX1-FX0,0),(FX1-FX0,FY1-FY0),(seam-FX0-120,FY1-FY0)],fill=255)
  img.paste(right,(FX0,FY0),mask)
  d=ImageDraw.Draw(img); d.line([(seam+120,FY0),(seam-120,FY1)],fill=RED+(255,),width=14)
  paste(img,T("قبل",54,CREAM),FX0+110,FY0+70); paste(img,T("بعد",54,CREAM),FX1-110,FY1-70)
 else:
  pic=img_frame(imgs[idx],t,dur,panx,pany); img.alpha_composite(pic,(FX0,FY0))
 d=ImageDraw.Draw(img); d.rectangle([FX0,FY0,FX1,FY1],outline=INK+(255,),width=8)
 d.rectangle([FX0,FY1,FX0+int((FX1-FX0)*clamp(t/dur)),FY1+16],fill=RED+(255,))
 # rotated side label
 paste(img,T(label,30,RED,FL,rtl=False),52,680,alpha=p,rot=90)
 py0,py1=1120,1480; n=len(lines)
 ys=[py0+70+i*((py1-py0-120)/max(n-1,1)) for i in range(n)] if n>1 else [(py0+py1)/2]
 for (txt,size,col,off),y in zip(lines,ys): slam(img,txt,size,col,y,t,off)
 logo(img); d=ImageDraw.Draw(img)
 d.rectangle([80,H-84,W-80,H-68],fill=INK+(70,))
 d.rectangle([80,H-84,80+int((W-160)*gt/total),H-68],fill=RED+(255,))
 return img
def frame(gt):
 seg=len(segs)-1; t=segs[-1]-0.01
 for i,dur in enumerate(segs):
  if gt<starts[i]+dur: seg=i; t=gt-starts[i]; break
 img=scene_frame(seg,t,gt); rem=segs[seg]-t
 if rem<0.25 and seg<len(segs)-1:
  nxt=scene_frame(seg+1,0.25-rem,gt)
  # whip-pan feel: shift current left, next in from right
  k=ease(1-rem/0.25); canvas=Image.new("RGBA",(W,H),CREAM+(255,))
  canvas.alpha_composite(img,(-int(W*0.35*k),0)); canvas.alpha_composite(nxt,(int(W*(1-k)*0.65),0))
  img=Image.blend(img,canvas,0.85)
 return img.convert("RGB")
if __name__=="__main__":
 cov=scene_frame(0,2.6,2.6)
 cov.alpha_composite(Image.new("RGBA",(W-160,400),CREAM+(255,)),(80,1080))
 d=ImageDraw.Draw(cov); d.rectangle([80,1080,1000,1096],fill=RED+(255,))
 paste(cov,T("من حمام تعبان",80,INK),W/2,1200); paste(cov,T("إلى مودرن",110,RED),W/2,1340)
 paste(cov,T("نفس المساحة... نتيجة ثانية",46,INK,FM),W/2,1450)
 cov.convert("RGB").save(os.path.expanduser("~/workspace/your_files/reno-series/modern-transformation-cover.jpg"),quality=92)
 sr=48000; n=int(total*sr); samples=[0.0]*n
 chords=[(110,164.8,220),(98,146.8,196),(87.3,130.8,174.6),(130.8,196,261.6)]
 for i in range(n):
  tt=i/sr; ch=chords[int(tt//4)%4]; env=0.5+0.5*math.sin(2*math.pi*tt/8)
  samples[i]+=sum(math.sin(2*math.pi*f*tt) for f in ch)*0.015*env
 random.seed(11)
 for s in starts[1:]:
  last=0
  for i in range(int(0.36*sr)):
   j=int((s-0.12)*sr)+i
   if 0<=j<n:
    env=math.sin(math.pi*i/(0.36*sr))**2; last=last*0.82+random.uniform(-1,1)*0.18; samples[j]+=last*env*0.11
 # demolition thuds + reveal impact
 for s,amp in [(starts[2]+0.1,0.16),(starts[2]+0.9,0.13),(starts[6],0.18)]:
  for i in range(int(0.35*sr)):
   j=int(s*sr)+i
   if 0<=j<n: samples[j]+=math.sin(2*math.pi*70*i/sr)*amp*math.exp(-i/(0.09*sr))
 for s in starts:
  for i in range(int(0.05*sr)):
   j=int(s*sr)+i
   if 0<=j<n: samples[j]+=math.sin(2*math.pi*1800*i/sr)*0.035*(1-i/(0.05*sr))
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

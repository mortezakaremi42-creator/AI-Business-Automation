"""Original animated hospital short. Generated painted plates + genuinely animated
skeletal actors, props, rain and camera. Speech is real generated Persian audio.
No promise of virality. Caption timings estimated at sentence/phrase level.
"""
import math,json,re,wave,bisect,subprocess,random,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageEnhance
import imageio_ffmpeg,arabic_reshaper
from bidi.algorithm import get_display
R=Path(__file__).resolve().parent;C=R.parent/'.cache'/'hospital-render';C.mkdir(parents=True,exist_ok=True)
FF=imageio_ffmpeg.get_ffmpeg_exe();W,H=1920,1080;S=2;FPS=24;SR=24000
story=json.loads((R/'story.json').read_text());font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';fonts={n:ImageFont.truetype(font,n*S)for n in [12,14,16,18,20,24,28,34,40]}
def fa(s):return get_display(arabic_reshaper.reshape(s))
def P(b):return tuple(round(x*S)for x in b)
def line(d,pts,col,w=1):d.line([P(p)for p in pts],fill=col,width=max(1,round(w*S)),joint='curve')
def rect(d,b,col,outline=None,w=1):d.rectangle(P(b),fill=col,outline=outline,width=max(1,round(w*S)))
def ell(d,b,col,outline=None,w=1):d.ellipse(P(b),fill=col,outline=outline,width=max(1,round(w*S)))
def rounded(d,b,col,rad=5,outline=None):d.rounded_rectangle(P(b),radius=round(rad*S),fill=col,outline=outline,width=2*S)
def poly(d,pts,col):d.polygon([P(p)for p in pts],fill=col)
def text(d,p,s,size=18,col='#e3e6df',anchor='mm',rtl=True):d.text(P(p),fa(s)if rtl else s,font=fonts[size],fill=col,anchor=anchor)
# Correct audio resampling via FFmpeg; raw PCM intermediates stay in excluded cache.
segments=[];shots=[];caps=[];cursor=0
for j,st in enumerate(story):
 data=subprocess.check_output([FF,'-v','error','-i',str(R/'audio'/f'{j+1:02}.wav'),'-f','f32le','-ac','1','-ar',str(SR),'pipe:1']);a=np.frombuffer(data,dtype='<f4').copy();dur=len(a)/SR
 hop=480;rms=np.sqrt((np.pad(a,(0,(-len(a))%hop)).reshape(-1,hop)**2).mean(axis=1));quiet=rms<max(.007,float(rms.max())*.025);pauses=[];q=None
 for i,off in enumerate(quiet):
  if off and q is None:q=i
  elif not off and q is not None:
   if i-q>6:pauses.append((i+q)*hop/SR/2)
   q=None
 matches=list(re.finditer(r'[^.؟؛]+[.؟؛]?',st['text']));b=[0.]
 for m in matches[:-1]:
  target=dur*m.end()/len(st['text']);near=[x for x in pauses if abs(x-target)<1.25 and x>b[-1]+.4 and x<dur-.5];b.append(min(near,key=lambda x:abs(x-target))if near else max(b[-1]+.3,target))
 b.append(dur)
 def char_time(c):
  for k,m in enumerate(matches):
   if c<m.end():return b[k]+(b[k+1]-b[k])*max(0,c-m.start())/max(1,m.end()-m.start())
  return dur
 for k,m in enumerate(matches):
  # Split long sentences into readable caption phrases (maximum approximately 85 characters).
  words=m.group().strip().split();pieces=[];buf=''
  for word in words:
   if len(buf+' '+word)>85 and buf:pieces.append(buf);buf=word
   else:buf=(buf+' '+word).strip()
  if buf:pieces.append(buf)
  den=sum(len(p)for p in pieces);t=b[k]
  for p in pieces:
   end=t+(b[k+1]-b[k])*len(p)/den;caps.append({'start':cursor+t,'end':cursor+end,'text':p});t=end
 starts=[char_time(st['text'].index(s[0]))for s in st['shots']]+[dur+1.6]
 for k,((mark,bg,act),lo,hi)in enumerate(zip(st['shots'],starts,starts[1:])):shots.append({'start':cursor+lo,'end':cursor+hi,'part':j,'bg':bg,'action':act,'index':len(shots)})
 segments.append({'start':cursor,'audio':a,'duration':dur});cursor+=dur+1.6
DURATION=cursor;print('Duration:',DURATION,'shots:',len(shots),flush=True)
timeline={'duration':DURATION,'fps':FPS,'shots':shots,'captions':caps,'alignment':'Estimated phrase-level from text, snapped to audio pauses. Not forced word alignment.'};(R/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2))
def ts(t):
 m=round(t*1000);return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}'
(R/'SUBTITLES-FA.srt').write_text('\n\n'.join(f'{i+1}\n{ts(c["start"])} --> {ts(c["end"])}\n{c["text"]}'for i,c in enumerate(caps))+'\n')
# Original suspense score and designed effects, not licensed tracks or recorded location Foley.
N=math.ceil(DURATION*SR);mix=np.zeros((N,2),np.float32);voice=np.zeros(N,np.float32);rng=np.random.default_rng(33)
for seg in segments:
 p=round(seg['start']*SR);voice[p:p+len(seg['audio'])]=seg['audio']*.83

def add(t,s,gain=1,pan=0):
 p=round(t*SR);n=min(len(s),N-p)
 if n>0:mix[p:p+n,0]+=s[:n]*gain*math.sqrt((1-pan)/2);mix[p:p+n,1]+=s[:n]*gain*math.sqrt((1+pan)/2)
def fx(t,kind,gain=.15,pan=0):
 dur={'step':.18,'door':1.1,'whisper':1.4,'hit':1.5,'beep':.18,'static':1.4,'unplug':.45,'buzz':.7,'breath':1.0}[kind];q=np.arange(round(dur*SR),dtype=np.float32)/SR;n=rng.standard_normal(len(q)).astype(np.float32)
 if kind=='step':x=(np.sin(2*np.pi*95*q)+n*.28)*np.exp(-q*30)
 elif kind=='door':x=(np.sin(2*np.pi*189*q)*.7+np.sin(2*np.pi*387*q)*.3+n*.25)*np.sin(np.pi*q/dur)**2*np.exp(-q*1.3)
 elif kind=='whisper':x=np.convolve(n,np.array([1,-.8]),mode='same')*.13*np.sin(np.pi*q/dur)**2
 elif kind=='hit':x=(np.sin(2*np.pi*(57*q-9*q*q))+n*.1)*np.exp(-q*4)
 elif kind=='beep':x=np.sin(2*np.pi*760*q)*np.sin(np.pi*q/dur)**2
 elif kind=='static':x=n*.25*(.6+.4*np.sin(q*83))*np.sin(np.pi*q/dur)**2
 elif kind=='unplug':x=(n*.35+np.sin(2*np.pi*110*q))*np.exp(-q*20)
 elif kind=='buzz':x=(np.sin(2*np.pi*110*q)+np.sin(2*np.pi*220*q)*.3)*np.sin(np.pi*q/dur)**2
 else:x=np.convolve(n,np.ones(15)/15,mode='same')*.6*np.sin(np.pi*q/dur)**2
 add(t,x.astype(np.float32),gain,pan)
for i,seg in enumerate(segments):
 dur=seg['duration']+1.6;q=np.arange(round(dur*SR),dtype=np.float32)/SR
 pad=np.zeros(len(q),np.float32)
 for f in [55,65.406,82.407,110]:pad+=np.sin(2*np.pi*f*q+np.sin(q*.3)*.1)*.009
 pad*=np.minimum(1,q)*np.minimum(1,(dur-q)/2);add(seg['start'],pad,1,-.2)
 # Slow original high piano-like notes, with the last section becoming harmonically unstable.
 for j,t in enumerate(np.arange(1,dur,4.7)):
  x=np.arange(SR*2,dtype=np.float32)/SR;f=[261.626,311.127,391.995,293.665 if i==2 else 349.228][j%4];note=(np.sin(2*np.pi*f*x)+.23*np.sin(2*np.pi*f*2*x))*np.exp(-x*3)*.045;add(seg['start']+t,note,1,.35)
 air=rng.standard_normal(len(q)).astype(np.float32);air=np.convolve(air,np.ones(21)/21,mode='same')*.025;add(seg['start'],air)
for sh in shots:
 a,b,act=sh['start'],sh['end'],sh['action'];dur=b-a
 if act in ['enter','tracks','cable','run','exit']:
  for t in np.arange(a+.2,b-.1,.27 if act=='run'else .52):fx(t,'step',.13 if act=='run'else .085,math.sin(t)*.25)
 if act in ['name','voice','mother','playback']:fx(a+.3,'static',.14,-.4);fx(a+dur*.5,'whisper',.15,.5)
 if act in ['elevator','empty']:fx(a+.4,'door',.2);fx(a+.2,'beep',.1)
 if act in ['warning','no-shadow']:fx(a+.15,'hit',.24 if act=='warning'else .40);fx(a+dur*.55,'breath',.1)
 if act in ['phone','new-message']:fx(a+dur*.25,'buzz',.13);fx(a+dur*.55,'beep',.11)
 if act=='unplug':fx(a+dur*.5,'unplug',.24)
 if act=='stop':fx(a+dur*.4,'hit',.12)
 if sh['bg']=='entrance':
  q=np.arange(round(dur*SR),dtype=np.float32)/SR;rain=rng.standard_normal(len(q)).astype(np.float32)*.012;add(a,rain,1,.1)
# Duck soundtrack underneath the actual generated narrator, then combine.
hop=480;env=np.sqrt((np.pad(voice,(0,(-N)%hop)).reshape(-1,hop)**2).mean(axis=1));duck=np.interp(np.arange(N)/hop,np.arange(len(env)),np.clip(1-env*4,.35,1));mix*=duck[:,None];mix+=voice[:,None]*.95
mix*=min(1,.92/max(1e-9,float(abs(mix).max())))
with wave.open(str(C/'mix.wav'),'wb')as w:w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
del mix,voice,duck
BG={k:ImageOps.fit(Image.open(R/'assets'/f'{k}.jpg').convert('RGB'),(W,H),method=Image.Resampling.LANCZOS)for k in ['entrance','corridor','control-room']}
# Articulated two-bone arms and legs. White head/black body remain consistent in every shot.
def bone(d,a,b,w=7):
 line(d,[a,b],'#20343c',w+2);line(d,[a,b],'#070d15',w)
 for p in [a,b]:ell(d,(p[0]-w/2,p[1]-w/2,p[0]+w/2,p[1]+w/2),'#080e15')
def limb(d,a,b,L1,L2,bend,w=7):
 dx,dy=b[0]-a[0],b[1]-a[1];dist=max(.01,min(math.hypot(dx,dy),L1+L2-.1));angle=math.atan2(dy,dx);off=math.acos(max(-1,min(1,(dist*dist+L1*L1-L2*L2)/(2*dist*L1))))
 elbow=(a[0]+L1*math.cos(angle+bend*off),a[1]+L1*math.sin(angle+bend*off));end=(a[0]+dist*math.cos(angle),a[1]+dist*math.sin(angle));bone(d,a,elbow,w);bone(d,elbow,end,w);return elbow,end

def actor(im,x,y,t,kind='arman',pose='stand',look=1,scale=1,target=None,shadow=True,fear=.2,tilt=0):
 d=ImageDraw.Draw(im);s=scale;moving=pose in ['walk','run','sneak'];speed=13 if pose=='run'else 6;phase=t*speed;bob=(abs(math.sin(phase))*2 if moving else math.sin(t*2.2)*.6)*s;crouch=35*s if pose in ['crouch','sit']else 0
 hip=(x,y-76*s+crouch*.45+bob);head=(x+(10*s if pose=='run'else 0),y-143*s+crouch+bob);shoulder=(head[0],head[1]+35*s)
 if shadow:ell(d,(x-46*s,y-4,x+45*s,y+11),'#14252c');ell(d,(x-33*s,y-2,x+32*s,y+7),'#0c1a21')
 if kind=='arman':
  rounded(d,(shoulder[0]-30*s,shoulder[1]-3*s,shoulder[0]-7*s,hip[1]+5*s),'#6a7775',6,'#182b32');line(d,[(shoulder[0]-20*s,shoulder[1]+10*s),(shoulder[0]+4*s,shoulder[1]+33*s)],'#9daaa3',2*s)
 stride=(28 if pose=='run'else 18)*s if moving else 7*s
 for side in [-1,1]:
  if pose=='sit':foot=(x+side*28*s,y)
  else:foot=(x+side*(math.sin(phase)*stride if moving else stride),y-(max(0,math.cos(phase+side*math.pi/2))*12*s if moving else 0))
  limb(d,hip,foot,39*s,39*s,-look,8*s);bone(d,(foot[0]-6*s,foot[1]),(foot[0]+8*s,foot[1]),6*s)
 bone(d,hip,shoulder,11*s);bone(d,(head[0],head[1]+16*s),shoulder,8*s)
 handpos={}
 for side in [-1,1]:
  origin=(shoulder[0]+side*5*s,shoulder[1]+4*s)
  if target is not None and side==look:hand=target
  elif pose=='shush'and side==1:hand=(head[0]+9*s,head[1]+13*s)
  elif pose=='reach'and side==1:hand=(origin[0]+48*s,origin[1]-8*s)
  elif pose=='stop'and side==-1:hand=(origin[0]-47*s,origin[1]+4*s)
  elif pose in ['sit','crouch']:hand=(origin[0]+side*22*s,origin[1]+38*s)
  else:hand=(origin[0]+side*14*s+(math.sin(phase+side)*stride*.65 if moving else math.sin(t*1.8)*2*s),origin[1]+48*s-(12*s if pose=='run'else 0))
  elbow,hand=limb(d,origin,hand,30*s,31*s,side,6.5*s);handpos[side]=hand
  if kind=='raha'and side==-1:line(d,[(origin[0]*.65+elbow[0]*.35,origin[1]*.65+elbow[1]*.35),(origin[0]*.4+elbow[0]*.6,origin[1]*.4+elbow[1]*.6)],'#e7e8d9',10*s)
 # Head on a separate alpha layer allows expressive lean and turn without changing design.
 sz=round(100*s*S);hl=Image.new('RGBA',(sz,sz));hd=ImageDraw.Draw(hl);c=sz/2;r=round(21*s*S)
 hd.ellipse((c-r,c-r,c+r,c+r),fill='#e8e9da',outline='#11232d',width=max(2,round(2.4*s*S)))
 if kind=='raha':hd.polygon([(c-r,c),(c-r,c-r*.65),(c-r*.25,c-r*1.1),(c+r*.8,c-r*.75),(c+r,c+r*.1),(c+r*.5,c-r*.45),(c-r*.4,c-r*.65)],fill='#0b1620')
 blink=(t%4.9)<.12
 for dx in [-7,7]:
  xx=c+(dx+look*2)*s*S;yy=c-1*s*S
  if blink:hd.line([(xx-3*s*S,yy),(xx+3*s*S,yy)],fill='#10212a',width=max(2,round(2*s*S)))
  else:hd.ellipse((xx-2.3*s*S,yy-(3.6+fear*2)*s*S,xx+2.3*s*S,yy+3.3*s*S),fill='#101e28')
  hd.line([(xx-4*s*S,yy-9*s*S),(xx+3*s*S,yy-(8-fear*4)*s*S)],fill='#334650',width=max(1,round(s*S)))
 if fear>.65:hd.ellipse((c-3*s*S,c+9*s*S,c+3*s*S,c+16*s*S),fill='#23323a')
 else:hd.line([(c-5*s*S,c+11*s*S),(c+5*s*S,c+10*s*S)],fill='#41504e',width=max(1,round(s*S)))
 hl=hl.rotate(tilt,resample=Image.Resampling.BICUBIC,expand=False);im.paste(hl,(round(head[0]*S-sz/2),round(head[1]*S-sz/2)),hl)
 return handpos

def lamp(im,origin,angle=0,strength=22):
 # Animated translucent flashlight beam over the painted plate and in-world props.
 layer=Image.new('RGBA',(W,H));d=ImageDraw.Draw(layer);x,y=origin;L=210;dx,dy=math.cos(angle),math.sin(angle)
 poly(d,[(x,y),(x+L*dx-55*dy,y+L*dy+55*dx),(x+L*dx+55*dy,y+L*dy-55*dx)],(205,232,206,strength));im.alpha_composite(layer)
def phone(d,x,y,t,message=False):
 rounded(d,(x-20,y-40,x+20,y+30),'#172b36',5,'#8bada9');rect(d,(x-15,y-32,x+15,y+20),'#315361');ell(d,(x-3,y+23,x+3,y+27),'#9ab8b2')
 for j in range(9):h=3+abs(math.sin(t*5+j))*(10 if message else 5);line(d,[(x-12+j*3,y-h),(x-12+j*3,y+h)],'#b1d7c4',1)
def speaker(d,x,y,t):
 rounded(d,(x,y,x+74,y+98),'#273b43',5,'#85918a');ell(d,(x+18,y+38,x+57,y+78),'#0b1c27','#596963',2);ell(d,(x+31,y+50,x+44,y+63),'#283f49');ell(d,(x+9,y+9,x+18,y+18),'#ed6757'if math.sin(t*7)>0 else'#733d38')
def desk(d):
 rounded(d,(200,360,660,379),'#324954',4,'#8b9b8c');poly(d,[(218,379),(641,379),(645,484),(210,484)],'#213642');line(d,[(220,382),(640,382)],'#4e666b',3)
def note(d,x,y,message):
 poly(d,[(x,y),(x+230,y-5),(x+220,y+95),(x+6,y+89)],'#c8c4a5');text(d,(x+116,y+31),message,16,'#263936');text(d,(x+116,y+65),'ساکت بمان',14,'#4d5b4b')
def tape(d,x,y,t,spinning=True,close=False):
 rounded(d,(x,y,x+250,y+175),'#344c50',8,'#8e9d91')
 for cx in [x+65,x+185]:
  ell(d,(cx-44,y+12,cx+44,y+100),'#a5afa1','#263b43',3);ell(d,(cx-9,y+47,cx+9,y+65),'#172d37')
  for j in range(3):
   a=j*2*math.pi/3+(t*2.2 if spinning else 0);xx=cx+math.cos(a)*26;yy=y+56+math.sin(a)*26;ell(d,(xx-8,yy-8,xx+8,yy+8),'#354a4b')
 line(d,[(x+65,y+104),(x+118,y+122),(x+185,y+104)],'#111e28',2)
 for j in range(10):rect(d,(x+20+j*21,y+140,x+31+j*21,y+151),'#958e6c'if j%3 else'#a77c65')
 if close:rounded(d,(x+74,y+115,x+179,y+137),'#d0c3a4',2);text(d,(x+126,y+126),'آرمان',16,'#344439')

# Readable captions rendered once, with genuine Persian shaping.
capimages=[]
for c in caps:
 words=c['text'].split();lines=[];buf=''
 for word in words:
  candidate=(buf+' '+word).strip()
  if ImageDraw.Draw(Image.new('RGB',(1,1))).textlength(fa(candidate),font=fonts[20])>W-190 and buf:lines.append(buf);buf=word
  else:buf=candidate
 if buf:lines.append(buf)
 h=32+len(lines)*55;lay=Image.new('RGBA',(W,h));ld=ImageDraw.Draw(lay);ld.rounded_rectangle((55,0,W-55,h),radius=14,fill=(3,13,22,224))
 for j,l in enumerate(lines):ld.text((W/2,15+j*55),fa(l),font=fonts[20],fill='#f0eee0',anchor='mt')
 capimages.append(lay)
shotstarts=[s['start']for s in shots];capstarts=[c['start']for c in caps]

def render(t):
 sh=shots[max(0,min(len(shots)-1,bisect.bisect_right(shotstarts,t)-1))];act=sh['action'];u=min(1,max(0,(t-sh['start'])/(sh['end']-sh['start'])));lt=t-sh['start'];im=BG[sh['bg']].copy().convert('RGBA');d=ImageDraw.Draw(im)
 hx,hy=400,466;rx,ry=615,468;pose='stand';look=1;raha=sh['part']>0;rp='stand';target=None;fear=.25;shadow=True
 # Every shot changes physical action, not just a still-image pan.
 if act in ['warning','name','phone']:
  hx=390+u*75;hy=475;pose='walk'if act!='phone'else'stand'
  rounded(d,(580,125,860,218),'#192d35',5,'#889887');text(d,(720,152),'طبقهٔ سوم',24,'#dfceb2');text(d,(720,190),'صدای خودت را جواب نده',16,'#e9e6d5')
  if act=='name':speaker(d,245,190,t);fear=.85;pose='stand';look=-1
  if act=='phone':target=(hx+45,hy-98);phone(d,hx+45,hy-98,t,True);rounded(d,(475,160,865,264),'#112b38',8,'#799b99');text(d,(670,190),'آخرین پیام رها',18,'#8cb4b5');text(d,(670,235),'طبقهٔ سوم، بایگانی',24)
 elif act=='enter':hx=220+u*245;pose='walk';target=(hx+49,hy-85);lamp(im,(hx+45,hy-90),-.15+math.sin(t)*.04)
 elif act in ['elevator','empty']:
  hx=335;look=1;fear=.75;rect(d,(520,96,760,444),'#31464d','#97aaa3',5);rect(d,(535,123,745,438),'#071620');text(d,(640,80),'۳',24,'#cf9b77')
  opening=0 if act=='elevator'else min(1,u*1.8)
  rect(d,(535,123,640-105*opening,438),'#65797b');rect(d,(640+105*opening,123,745,438),'#53696e');line(d,[(640-105*opening,123),(640-105*opening,438)],'#acb7aa',2)
  if act=='empty':
   rounded(d,(595,307,671,326),'#78908b',5);line(d,[(604,324),(597,402)],'#a7b3a6',5);line(d,[(662,324),(675,402)],'#a7b3a6',5);rect(d,(598,251,668,309),'#4b676b','#a1afa2',3)
 elif act=='voice':hx=430;fear=.95;look=-1;target=(hx+14,hy-118);speaker(d,194,160,t)
 elif act=='tracks':
  hx=490-u*160;pose='sneak';look=-1;target=(hx-45,hy-75);lamp(im,(hx-45,hy-75),2.9,33)
  for j in range(7):ell(d,(270+j*24,450-j*8,281+j*24,472-j*8),'#182f39')
 elif act=='raha':hx=510-u*70;rx=290;ry=475;rp='shush';raha=True;pose='walk';fear=.7
 elif act=='speaker':hx=480;rx=300;rp='sit';speaker(d,560,135,t);look=1;fear=.65
 elif act=='note':
  hx=425;rx=645;raha=True;target=(hx+43,hy-80);note(d,448,260,'هر جواب، یک صدای تازه')
 elif act in ['hide','mother','stop','cable']:
  hx=395;rx=535;hy=475;ry=475;pose='crouch';rp='crouch';raha=True
  if act=='hide':hx=440-u*45;rx=hx+125;target=(hx+49,hy-90)
  if act=='mother':speaker(d,722,149,t);look=1;fear=.95
  if act=='stop':pose='reach';rp='stop';hx=470;rx=570;target=(hx+52,hy-105);fear=.8
  if act=='cable':
   hx=440+u*110;pose='sneak';rx=hx-125;rp='walk';line(d,[(120,475),(265,480),(500,469),(760,485),(940,420)],'#0b1d26',5);lamp(im,(hx+45,hy-85),.45,25)
 elif act in ['reels','source','label','unplug']:
  hx=350;rx=665;hy=476;ry=476;raha=True;fear=.6
  # A foreground tape machine makes reel movement and the explicit unplug action visible.
  tape(d,465,240,t,spinning=not(act=='unplug'and u>.5),close=act in ['label','unplug'])
  rounded(d,(735,348,808,395),'#536b66',6,'#a0b2a1');rect(d,(750,337,764,348),'#c8bf9e');rect(d,(782,337,794,348),'#c8bf9e')
  disconnected=act=='unplug'and u>.5
  line(d,[(735,365),(700,390),(690,347),(660 if not disconnected else 705,320 if not disconnected else 415)],'#8e7769',3)
  if act=='label':rp='stop';text(d,(595,208),'این صدا مال توست',20,'#e2ccb0');fear=.95
  if act=='unplug':hx=420;pose='reach';target=(hx+55,hy-102);rp='stop'
 elif act=='run':hx=590-u*250;rx=hx-155;pose=rp='run';look=-1;hy=480;ry=480;fear=.9
 elif act=='exit':hx=470+u*45;rx=660+u*75;pose=rp='walk';hy=480;ry=480;fear=.3
 elif act in ['new-message','playback','no-shadow']:
  hx=450;rx=700;hy=480;ry=480;raha=True;target=(hx+45,hy-95);fear=.7 if act!='no-shadow'else 1
  phone(d,hx+44+math.sin(t*35)*(2 if act=='new-message'else 0),hy-95,t,True)
  if act in ['new-message','playback']:rounded(d,(215,110,600,218),'#102d39',8,'#759b99');text(d,(408,139),'فرستنده: خودت',18,'#aac8ba');text(d,(408,181),'رها هنوز طبقهٔ سوم است',20)
  if act=='no-shadow':target=None;look=1;pose='stand';hy=445;ry=445
 # Render actors with grounded shadows, expressive eyes, weighted limbs and consistent silhouettes.
 actor(im,hx,hy,t,'arman',pose,look,target=target,fear=fear)
 if raha:actor(im,rx,ry,t+.31,'raha',rp,-1 if act in ['note','stop','label','raha']else 1,scale=.96,shadow=act!='no-shadow',fear=.5 if act!='no-shadow'else 0,tilt=-(u*16)if act=='no-shadow'else 0)
 d=ImageDraw.Draw(im)
 if act in ['hide','mother','stop']:desk(d)
 if act=='no-shadow':
  # Deliberate reveal: Arman's long shadow stays visible; the impostor has none.
  poly(d,[(hx-18,hy+3),(hx+20,hy+3),(hx-65,510),(hx-145,510)],'#10232d')
  if u>.62:rounded(d,(270,100,690,174),'#102732',8,'#9bb3a3');text(d,(480,137),'به رها اعتماد می‌کنی؟',28,'#f1e3c5')
 # Moving rain, dust, lighting and camera: the background plates are NOT the whole video.
 if sh['bg']=='entrance':
  for j in range(110):
   x=(j*91+t*27)%1000-20;y=(j*53+t*(140+j%5*20))%560-10;line(d,[(x,y),(x-3,y+14)],'#69929d',.5)
 else:
  for j in range(17):x=(j*69+t*(2+j%3))%960;y=95+(j*41)%320+math.sin(t+j)*6;ell(d,(x,y,x+.9,y+.9),'#7f9d98')
 # Camera eases into each shot. Characters, their shadows and props move with the same camera.
 zoom=(1.04+.055*u)if act not in ['reels','label','new-message']else(1.12+.07*u);focusx=480+(hx-480)*.15;focusy=270
 left=max(0,min(960-960/zoom,focusx-480/zoom));top=max(0,min(540-540/zoom,focusy-270/zoom))
 im=im.crop(P((left,top,left+960/zoom,top+540/zoom))).resize((W,H),Image.Resampling.BILINEAR).convert('RGB')
 # Brief 4-frame cuts; no long title cards or silent intro.
 fade=min(1,lt/.14,(sh['end']-t)/.14)
 if fade<1:im=ImageEnhance.Brightness(im).enhance(max(.18,fade))
 d=ImageDraw.Draw(im)
 # Discreet episode branding; never claim it is true footage.
 text(d,(931,24),'داستان خیالی • طبقهٔ سوم',12,'#b9cbc3',anchor='rm')
 ci=bisect.bisect_right(capstarts,t)-1
 if ci>=0 and t<caps[ci]['end']:
  lay=capimages[ci];im.paste(lay,(0,H-lay.height-18),lay)
 return im
if '--preview'in sys.argv:
 for j,t in enumerate([3,27,65,100,135,DURATION-3]):render(t).save(C/f'preview-{j+1}.jpg',quality=90)
 print('Previews ready',flush=True);sys.exit(0)
out=R/'THIRD-FLOOR-FA.mp4'
cmd=[FF,'-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(C/'mix.wav'),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','veryfast','-tune','animation','-b:v','1600k','-maxrate','2100k','-bufsize','4000k','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-ar',str(SR),'-movflags','+faststart','-shortest',str(out)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
try:
 for i in range(math.ceil(DURATION*FPS)):
  p.stdin.write(render(i/FPS).tobytes())
  if i%(FPS*15)==0:print(f'Render {i/FPS:.0f}/{DURATION:.1f}s',flush=True)
finally:p.stdin.close()
if p.wait():raise SystemExit(1)
print('EXPORT COMPLETE',out,flush=True)

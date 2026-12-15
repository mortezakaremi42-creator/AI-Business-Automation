from pathlib import Path
import subprocess,json,re,hashlib
import imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
R=Path(__file__).resolve().parent;C=R.parent/'.cache'/'hospital-render';FF=imageio_ffmpeg.get_ffmpeg_exe();movie=R/'THIRD-FLOOR-FA.mp4'
# Measure then normalize the ACTUAL mixed soundtrack, not just the narration source.
a=subprocess.run([FF,'-hide_banner','-nostats','-i',str(C/'mix.wav'),'-af','loudnorm=I=-16:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
m=re.search(r'\{\s*"input_i"[\s\S]*?\}',a.stderr);assert m
l=json.loads(m.group());af=f"loudnorm=I=-16:TP=-1.5:LRA=9:measured_I={l['input_i']}:measured_TP={l['input_tp']}:measured_LRA={l['input_lra']}:measured_thresh={l['input_thresh']}:offset={l['target_offset']}:linear=false:print_format=json"
r=subprocess.run([FF,'-y','-hide_banner','-nostats','-i',str(movie),'-i',str(C/'mix.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',af,'-c:a','aac','-b:a','128k','-ar','24000','-metadata','title=طبقه سوم — صدای خودت را جواب نده','-movflags','+faststart','-shortest',str(C/'finished.mp4')],capture_output=True,text=True,check=True)
(C/'finished.mp4').replace(movie)
# Fully decode exported video AND audio to check for corrupt/truncated packets.
check=subprocess.run([FF,'-v','error','-i',str(movie),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True,text=True);assert check.returncode==0 and not check.stderr,check.stderr
reader=imageio_ffmpeg.read_frames(str(movie));info=next(reader);reader.close();assert info['size']==(1920,1080) and info['fps']==24 and 150<info['duration']<190,info
subprocess.run([FF,'-y','-v','error','-ss','9','-i',str(movie),'-frames:v','1',str(C/'cover-frame.jpg')],check=True)
im=Image.open(C/'cover-frame.jpg').convert('RGBA');shade=Image.new('RGBA',im.size);d=ImageDraw.Draw(shade);d.rounded_rectangle((65,125,880,520),radius=35,fill=(4,15,23,235),outline=(129,170,172,255),width=3);im=Image.alpha_composite(im,shade);d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';f=ImageFont.truetype(font,120);small=ImageFont.truetype(font,45)
def fa(t):return get_display(arabic_reshaper.reshape(t))
d.text((465,245),fa('جواب نده!'),font=f,fill='#f0ca87',anchor='mm');d.text((465,410),fa('راز طبقهٔ سوم'),font=small,fill='#d8e5dc',anchor='mm');im.convert('RGB').resize((1280,720),Image.Resampling.LANCZOS).save(R/'THUMBNAIL.jpg',quality=93)
lout=re.findall(r'\{\s*"input_i"[\s\S]*?\}',r.stderr)
report={'durationSeconds':info['duration'],'resolution':[1920,1080],'fps':24,'videoCodec':info['codec'],'audioCodec':info.get('audio_codec'),'fullVideoAndAudioDecodePassed':True,'narration':'3 actual generated Persian male voice clips, selected voice','audio':'Narration plus original synthesized music and effects actually muxed into MP4','backgrounds':'3 AI-generated painted background plates, scaled to delivery canvas','animation':'Procedural articulated 2D actors, facial gestures, props, rain and camera; not studio hand-drawn character animation','shotCount':24,'subtitleTiming':'Approximate phrase-level timings, not forced word alignment','viralPerformance':'Not guaranteed or measured','loudness':json.loads(lout[-1])if lout else None,'bytes':movie.stat().st_size,'sha256':hashlib.sha256(movie.read_bytes()).hexdigest()}
(R/'EXPORT-CHECK.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=False,indent=2))

#!/usr/bin/env python3
"""python3 reel.py [slug|number]  -> output/<slug>.mp4 + caption .txt"""
import sys, json, os, subprocess, numpy as np, soundfile as sf
from datetime import date
from PIL import Image, ImageDraw, ImageFont
from kokoro_onnx import Kokoro
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); os.makedirs('output',exist_ok=True)
W,H,FPS,SR=1080,1920,30,24000
BG=(14,11,18);TEXT=(246,241,248);MUTED=(166,156,176);PINK=(255,61,127);ORANGE=(255,138,61)
GOOD=(79,209,165);BAD=(255,90,106);CARD=(37,29,46)
eps=json.load(open('episodes.json'))
a=sys.argv[1] if len(sys.argv)>1 else str(date.today().toordinal()%len(eps)+1)
ep=eps[int(a)-1] if a.isdigit() else next((e for e in eps if e['slug']==a),None)
if ep is None:  # any topic: ask Claude Code to write the episode
    ask=('Reply with only a JSON object with the same keys as this one, a new warm, respectful flirting scene between adults about: '+a+'. '+json.dumps(eps[0]))
    r=subprocess.run(['claude','-p',ask],capture_output=True,text=True,check=True).stdout
    ep=json.loads(r[r.find('{'):r.rfind('}')+1]); ep['slug']=''.join(c if c.isalnum() else '-' for c in a.lower())[:40]
def font(sz,w=800):
    f=ImageFont.truetype('font.ttf',sz); f.set_variation_by_axes([min(96,max(12,sz)),w,100]); return f
def wrap(t,f,mw):
    out=[''];
    for word in t.split():
        c=(out[-1]+' '+word).strip()
        if f.getlength(c)<=mw or not out[-1]: out[-1]=c
        else: out.append(word)
    return out
def grad(w,h):
    t=np.linspace(0,1,w)[None,:,None]; row=np.array(PINK)*(1-t)+np.array(ORANGE)*t
    return Image.fromarray(np.repeat(row,h,0).astype(np.uint8)).convert('RGBA')
def text(t,sz,color=TEXT,mw=920,w=800,grad_fill=False):
    f=font(sz,w); ls=wrap(t,f,mw); lh=int(sz*1.18)
    m=Image.new('L',(W,lh*len(ls)+20),0); d=ImageDraw.Draw(m)
    for i,l in enumerate(ls): d.text((W/2,i*lh),l,font=f,fill=255,anchor='ma')
    s=grad(*m.size) if grad_fill else Image.new('RGBA',m.size,color+(255,)); s.putalpha(m); return s
def bubble(t,mine,label):
    f=font(52,600); ls=wrap(t,f,680); bw=int(max(f.getlength(l) for l in ls))+80; bh=len(ls)*66+60
    s=Image.new('RGBA',(W,bh+56),(0,0,0,0)); x=W-90-bw if mine else 90
    big=grad(bw*2,bh*2) if mine else Image.new('RGBA',(bw*2,bh*2),CARD+(255,))
    m=Image.new('L',(bw*2,bh*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,bw*2-1,bh*2-1),76,fill=255)
    big.putalpha(m); s.alpha_composite(big.resize((bw,bh),Image.LANCZOS),(x,56))
    d=ImageDraw.Draw(s); d.text((x+bw-10 if mine else x+10,8),label,font=font(32,600),fill=MUTED,anchor='ra' if mine else 'la')
    for i,l in enumerate(ls): d.text((x+40,56+30+i*66),l,font=f,fill=(20,8,16) if mine else TEXT)
    return s
# script: (voice, spoken line, scene sprites as (sprite,y))
NAR='af_sarah'; who=ep['who']
head=[(text('RIZZ CHECK',44,grad_fill=True),210),(text(ep['place'],36,MUTED,w=600),270)]
them=(bubble(ep['them'],False,who),390)
weak=(bubble(ep['weak'],True,'You: attempt 1'),650)
good=(bubble(ep['good'],True,'You: attempt 2'),650)
def verdict(k):
    p=ep[k+'_pts']; y=650+(weak if k=='weak' else good)[0].height+30
    return [(text(f"{p:+d}",140,GOOD if p>0 else BAD),y),(text(ep[k+'_note'],46,w=600,mw=860),y+180),(text('example score',30,MUTED,w=600),y+310)]
y_reply=650+good[0].height+10
shots=[
 (NAR, ep['hook'], head+[(text(ep['hook'],108,mw=900),650)]),
 (ep['them_voice'], ep['them'], head+[them]),
 (ep['player_voice'], ep['weak'], head+[them,weak]),
 (NAR, ep['weak_note'], head+[them,weak]+verdict('weak')),
 (ep['player_voice'], ep['good'], head+[them,good]),
 (NAR, ep['good_note'], head+[them,good]+verdict('good')),
 (None, '', head+[them,good]),
 (ep['them_voice'], ep['reply'], head+[them,good,(bubble(ep['reply'],False,who),y_reply)]),
 (NAR, "Your turn. Send this to someone with rizz. Link in bio.", [(text('Rizz.com',170,grad_fill=True),560),(text('The chess.com for rizz.',60),790),(text('Girls have rizz too.',56,PINK),890),(text('rizz-com.vercel.app',52,w=600),1090),(text('18+  |  Keep it respectful',34,MUTED,w=600),1190)]),
]
tts=Kokoro('models/kokoro-v1.0.onnx','models/voices-v1.0.bin')
audio=[]; timed=[]
for i,(v,line,sc) in enumerate(shots):
    if v: s,sr=tts.create(line,voice=v,speed=1.08,lang='en-us'); assert sr==SR
    else: s=np.zeros(int(1.3*SR),np.float32)
    pad={3:0.7,5:0.7,6:0,7:0.9}.get(i,0.25)
    n=int(np.ceil((len(s)/SR+pad)*FPS)); buf=np.zeros(n*SR//FPS,np.float32); buf[:len(s)]=s
    audio.append(buf); timed.append((n,len(s)/SR,line,sc,i))
mix=np.concatenate(audio); N=len(mix); t=np.arange(N)/SR
# original synthesized music: soft chords + pulse, plus score sounds
chords=[(220,261.6,329.6),(174.6,220,261.6),(261.6,329.6,392),(196,246.9,293.7)]
music=np.zeros(N); bar=int(2.4*SR)
for b in range(N//bar+1):
    seg=t[b*bar:(b+1)*bar]-b*2.4
    env=np.minimum(1,seg/0.3)*np.minimum(1,(2.4-seg)/0.3)
    music[b*bar:b*bar+len(seg)]+=env*sum(np.sin(2*np.pi*f*seg) for f in chords[b%4])*0.018
    for k in range(4):
        st=b*bar+int(k*0.6*SR); x=np.arange(min(int(.25*SR),max(0,N-st)))/SR
        music[st:st+len(x)]+=np.sin(2*np.pi*(55*x+1.5*(1-np.exp(-x*30))))*np.exp(-x*18)*0.09
def fx(at,freqs,gap):
    for k,f in enumerate(freqs):
        st=int((at+k*gap)*SR); x=np.arange(min(int(.5*SR),max(0,N-st)))/SR
        music[st:st+len(x)]+=np.sin(2*np.pi*f*x)*np.exp(-x*7)*0.12
starts=np.cumsum([0]+[len(x) for x in audio])/SR
fx(starts[3],(233,185),0.14); fx(starts[5],(523,659,784,1047),0.09); fx(starts[7],(784,1047),0.1)
sf.write('output/voice.wav',(mix+music).astype(np.float32),SR)
base=Image.new('RGB',(W,H),BG)
glow=Image.new('L',(270,480),0); g=np.array(np.meshgrid(np.arange(270),np.arange(480)))
al=np.clip(1-np.hypot((g[0]-240)/220,(g[1]-20)/170),0,1)*55
base.paste(Image.new('RGB',(W,H),PINK),(0,0),Image.fromarray(al.astype(np.uint8)).resize((W,H)))
out=f"output/{ep['slug']}.mp4"
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','output/voice.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-af','loudnorm=I=-15:TP=-1.5','-ar','48000','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
def heart(sz,al):
    m=Image.new('L',(sz*4,sz*4),0); d=ImageDraw.Draw(m); u=sz*4
    d.ellipse((0,0,u*.56,u*.56),fill=al); d.ellipse((u*.44,0,u,u*.56),fill=al); d.polygon([(u*.04,u*.39),(u*.96,u*.39),(u*.5,u*.95)],fill=al)
    h=Image.new('RGBA',(sz,sz),PINK+(0,)); h.putalpha(m.resize((sz,sz),Image.LANCZOS)); return h
rng=np.random.default_rng(1)
hearts=[(heart(int(rng.integers(28,70)),int(rng.integers(30,70))),int(rng.integers(20,1000)),int(rng.integers(0,1920)),int(rng.integers(60,160))) for _ in range(14)]
cache={}; prev=[]; frame=0
for n,dur,line,sc,i in timed:
    words=line.split(); chunks=[' '.join(words[j:j+4]) for j in range(0,len(words),4)]
    total=sum(len(c) for c in chunks); ends=np.cumsum([len(c) for c in chunks])/total*dur
    fresh=[id(s) for s,_ in sc if id(s) not in prev]
    for k in range(n):
        t=k/FPS; fr=base.copy(); e=1-(1-min(1,t/0.25))**3; frame+=1; T=frame/FPS
        for h,hx,hy,v in hearts: fr.paste(h,(int(hx+25*np.sin(T+hy)),int((hy-v*T)%1980)-60),h)
        for s,y in sc:
            if id(s) in fresh and e<1:
                al=s.getchannel('A').point(lambda v:int(v*e)); fr.paste(s,(0,y+int(60*(1-e))),al)
            else: fr.paste(s,(0,y+int(5*np.sin(T*2.2+y))),s)
        if i in (3,5) and t<0.6:
            p_=ep['weak_pts' if i==3 else 'good_pts']; num=text(f"{int(round(p_*t/0.6)):+d}",140,GOOD if p_>0 else BAD); ny=verdict('weak' if i==3 else 'good')[0][1]
            fr.paste(base.crop((250,ny,830,ny+160)),(250,ny)); fr.paste(num,(0,ny),num)
        if i==6:
            d=ImageDraw.Draw(fr); d.rounded_rectangle((90,y_reply+56,310,y_reply+156),40,fill=CARD)
            for q in range(3):
                cy=y_reply+106-int(14*max(0,np.sin(T*8-q))); d.ellipse((140+q*48,cy-12,164+q*48,cy+12),fill=MUTED)
        if i not in (0,6,8):   # captions, kept above the Reels UI
            c=chunks[min(len(chunks)-1,int(np.searchsorted(ends,t)))]
            if c not in cache: cache[c]=text(c.upper(),64,(255,194,71),mw=900)
            fr.paste(cache[c],(0,1360),cache[c])
        p.stdin.write(fr.tobytes())
    prev=[id(s) for s,_ in sc]
p.stdin.close(); assert p.wait()==0
open(f"output/{ep['slug']}.txt",'w').write(ep['caption']+'\n')
os.remove('output/voice.wav'); print(out)

import asyncio, math, subprocess, shutil, argparse, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'; OUT.mkdir(exist_ok=True)
VOICE='fil-PH-AngeloNeural'
FPS=30
SCENES=[
('PAANO GUMAGANA|ANG KURYENTE?', 'Naisip mo na ba kung paano umiilaw ang bombilya sa isang pindot lamang?'),
('ELECTRIC CHARGE','Nagsisimula ito sa mga particle na may electric charge, tulad ng mga electron.'),
('ELECTRIC CURRENT','Ang tuloy-tuloy na pagdaloy ng electric charge ay tinatawag na electric current.'),
('VOLTAGE','Ang baterya ay nagbibigay ng voltage na nagtutulak sa mga electron na gumalaw sa kawad.'),
('CLOSED CIRCUIT','Kapag sarado ang circuit, may kumpletong daanan ang kuryente.'),
('ENERHIYA','Ginagawang liwanag at init ng bombilya ang enerhiyang elektrikal.'),
('OPEN CIRCUIT','Kapag binuksan ang circuit, humihinto ang daloy ng kuryente at namamatay ang ilaw.'),
('KURYENTE: IPINALIWANAG','Ganyan gumagana ang isang simpleng electric circuit!')]
BG='#0B1120'; TEAL='#5EEAD4'; GOLD='#FACC15'; WHITE='#F8FAFC'; MUTED='#94A3B8'; RED='#FB7185'
W,H=1080,1920

def run(args): subprocess.run(args,check=True)
def duration(path):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(path)],text=True).strip())

def font(size,bold=False):
    for p in [Path('C:/Windows/Fonts')/('arialbd.ttf' if bold else 'arial.ttf'),Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')]:
        if p.exists(): return ImageFont.truetype(str(p),size)
    return ImageFont.load_default(size=size)
F={n:font(n,b) for n,b in [(28,False),(36,False),(42,False),(44,True),(52,True),(62,True),(72,True),(86,True)]}
def txt(d,s,x,y,n=44,c=WHITE): d.text((x,y),s,font=F[n],fill=c,anchor='mm')
def circle(d,x,y,r,fill,outline=None,width=4): d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=width)
def line(d,pts,c=TEAL,w=12): d.line(pts,fill=c,width=w,joint='curve')
def bulb(d,x,y,on=True,r=105):
    if on:
        circle(d,x,y,r+75,'#24251B'); circle(d,x,y,r+38,'#45401C')
        for k in range(8):
            a=k*math.pi/4; line(d,[(x+(r+48)*math.cos(a),y+(r+48)*math.sin(a)),(x+(r+78)*math.cos(a),y+(r+78)*math.sin(a))],GOLD,8)
    circle(d,x,y,r,GOLD if on else '#334155',MUTED)
    line(d,[(x-r*.3,y+r*.8),(x,y-r*.2),(x+r*.3,y+r*.8)],BG if on else MUTED,8)
    d.rounded_rectangle((x-45,y+r*.82,x+45,y+r+52),radius=12,fill=MUTED)
def battery(d,x,y):
    d.rounded_rectangle((x-82,y-140,x+82,y+140),radius=22,fill='#164E63',outline=TEAL,width=6)
    d.rectangle((x-30,y-156,x+30,y-140),fill=TEAL)
    txt(d,'+',x,y-90,62); txt(d,'−',x,y+90,62)
    txt(d,'DC',x,y,44,GOLD)
def circuit(d,t,on):
    # External electron direction: negative (bottom battery terminal) to positive (top).
    x1,x2,y1,y2=230,790,570,1120
    col=TEAL if on else MUTED
    line(d,[(x1,690),(x1,y1),(465,y1)],col)
    line(d,[(585,y1),(x2,y1),(x2,755)],col)
    line(d,[(x2,945),(x2,y2),(x1,y2),(x1,1000)],col)
    line(d,[(465,y1),(585,y1 if on else y1-100)],col if on else RED)
    circle(d,465,y1,12,WHITE); circle(d,585,y1,12,WHITE)
    battery(d,x1,845); bulb(d,x2,845,on,93)
    if on:
        pts=[(x1,1000),(x1,y2),(x2,y2),(x2,945),(x2,755),(x2,y1),(x1,y1),(x1,690)]
        lens=[math.dist(a,b) for a,b in zip(pts,pts[1:])]; total=sum(lens)
        for j in range(12):
            s=(t*150+j*total/12)%total
            for k,L in enumerate(lens):
                if s<=L:
                    a,b=pts[k:k+2]; f=s/L; x=a[0]+(b[0]-a[0])*f;y=a[1]+(b[1]-a[1])*f
                    if not (abs(x-x2)<5 and 705<y<990): circle(d,x,y,10,GOLD)
                    break
                s-=L
    txt(d,'Electron flow (− to +)' if on else 'Walang tuloy-tuloy na current',510,1250,36,TEAL if on else RED)

def wrap(d,s,maxwidth,n):
    lines=[]; cur=''
    for word in s.split():
        trial=(cur+' '+word).strip()
        if cur and d.textlength(trial,font=F[n])>maxwidth: lines.append(cur);cur=word
        else: cur=trial
    return lines+[cur]

def frame(i,t,dur,elapsed,total):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    txt(d,'AGHAM SA ISANG MINUTO',510,180,36,TEAL)
    for j,s in enumerate(SCENES[i][0].split('|')):
        n=62 if d.textlength(s,font=F[62])<920 else 44
        txt(d,s,510,310+j*80,n,GOLD if j else WHITE)
    if i==0:
        bulb(d,510,840,t>.65,180);txt(d,'Mula sa enerhiya tungo sa liwanag',510,1230,42,TEAL)
    elif i==1:
        # Electron cloud-style schematic, not literal planetary orbits.
        for r in [150,230,310]: d.ellipse((510-r,850-r,510+r,850+r),outline='#234457',width=4)
        circle(d,510,850,70,'#FB7185');txt(d,'+',510,850,72)
        for j in range(6):
            a=j*2*math.pi/6+t*.25;r=210+45*math.sin(j*2)
            x=510+r*math.cos(a);y=850+r*math.sin(a);circle(d,x,y,30,GOLD);txt(d,'−',x,y,44,BG)
        txt(d,'Electron: negatibong charge',510,1250,44,TEAL)
    elif i==2:
        d.rounded_rectangle((95,690,925,1000),radius=55,fill='#164E63',outline=TEAL,width=6)
        for j in range(15):
            x=130+(j*57+t*135)%760; y=755+(j%3)*85;circle(d,x,y,20,GOLD);txt(d,'−',x,y,28,BG)
        line(d,[(180,1090),(850,1090)],TEAL);line(d,[(815,1065),(850,1090),(815,1115)],TEAL)
        txt(d,'Pagdaloy ng electric charge',510,1235,44,TEAL)
    elif i==3:
        battery(d,510,850);txt(d,'Potential difference',510,1120,52,TEAL);txt(d,'Enerhiya bawat unit ng charge',510,1220,36,MUTED)
    elif i in (4,5,6):
        circuit(d,t,i!=6)
        if i==5: txt(d,'LIWANAG + INIT',510,1340,44,GOLD)
    else:
        for y,s,c in [(650,'VOLTAGE',TEAL),(850,'CURRENT',GOLD),(1050,'CIRCUIT',TEAL)]:
            d.rounded_rectangle((135,y-65,885,y+65),radius=25,fill='#172337',outline=c,width=3);txt(d,s,510,y,52,c)
        txt(d,'Agham sa araw-araw',510,1250,44,WHITE)
    d.rounded_rectangle((75,1410,945,1605),radius=24,fill='#172337')
    ls=wrap(d,SCENES[i][1],800,42)
    for j,s in enumerate(ls): txt(d,s,510,1507+(j-(len(ls)-1)/2)*47,42)
    d.rounded_rectangle((90,1680,930,1690),radius=5,fill='#334155'); d.rounded_rectangle((90,1680,90+840*min(1,elapsed/total),1690),radius=5,fill=TEAL)
    txt(d,f'{i+1:02d} / {len(SCENES):02d}',510,1740,28,MUTED)
    fade=min(1,t/.18,max(0,(dur-t)/.18)); return Image.blend(Image.new('RGB',(W,H),BG),im,fade)

def stamp(s):
    ms=round(s*1000); h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);sec,ms=divmod(ms,1000)
    return f'{h:02}:{m:02}:{sec:02},{ms:03}'

async def speech():
    for i,(_,s) in enumerate(SCENES):
        p=OUT/f'voice_{i:02d}.mp3'
        if not p.exists() or p.stat().st_size==0:
            await edge_tts.Communicate(s,VOICE,rate='+5%').save(str(p))

async def main():
    ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');args=ap.parse_args()
    for exe in ['ffmpeg','ffprobe']:
        if not shutil.which(exe): raise SystemExit(f'{exe} not found in PATH')
    await speech()
    lengths=[math.ceil((duration(OUT/f'voice_{i:02d}.mp3')+.35)*FPS)/FPS for i in range(len(SCENES))]
    total=sum(lengths); elapsed=0; subs=[]; names=[]
    for i,seconds in enumerate(lengths):
        print(f'Rendering scene {i+1}/{len(SCENES)}',flush=True)
        target=OUT/f'scene_{i:02d}.mp4'; names.append(target.name)
        w,h=(540,960) if args.preview else (1080,1920)
        cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-i',str(OUT/f'voice_{i:02d}.mp3'),'-af','apad','-t',str(seconds),'-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-ac','2',str(target)]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for k in range(round(seconds*FPS)):
                im=frame(i,k/FPS,seconds,elapsed+k/FPS,total)
                if args.preview: im=im.resize((w,h),Image.Resampling.LANCZOS)
                p.stdin.write(im.tobytes())
        finally:
            p.stdin.close(); rc=p.wait()
        if rc: raise RuntimeError('FFmpeg failed')
        subs.append(f'{i+1}\n{stamp(elapsed)} --> {stamp(elapsed+seconds-.18)}\n{SCENES[i][1]}\n'); elapsed+=seconds
    (OUT/'subtitles.srt').write_text('\n'.join(subs),encoding='utf-8')
    (OUT/'concat.txt').write_text('\n'.join(f"file '{n}'" for n in names),encoding='utf-8')
    final=OUT/('electricity_preview.mp4' if args.preview else 'electricity_shorts.mp4')
    run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(OUT/'concat.txt'),'-c','copy','-movflags','+faststart',str(final)])
    print(f'Done: {final}\nDuration: {duration(final):.1f} seconds')
    if not 30<=duration(final)<=60: print('Duration outside target; adjust narration rate or script and delete cached voice files before rerendering.')
if __name__=='__main__': asyncio.run(main())

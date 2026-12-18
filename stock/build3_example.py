import subprocess, os, sys, html
from playwright.sync_api import sync_playwright
S="/home/claude/preemie-promise-posts._/stock/"; W="/home/claude/rl/r3/"; M="/home/claude/rl/r2/"
CF="/mnt/skills/examples/canvas-design/canvas-fonts/"; GF="/usr/share/fonts/truetype/google-fonts/ofl/"
import glob
anton=glob.glob(GF+'anton/*.ttf')[0]
CSS=f"""@font-face{{font-family:DMS;src:url('file://{GF}dmsans/DMSans[opsz,wght].ttf');font-weight:100 1000}}
@font-face{{font-family:Gloock;src:url('file://{CF}Gloock-Regular.ttf')}}
@font-face{{font-family:Anton;src:url('file://{anton}')}}
@font-face{{font-family:RHM;src:url('file://{CF}RedHatMono-Regular.ttf')}}
@font-face{{font-family:ISR;src:url('file://{CF}InstrumentSerif-Regular.ttf')}}
@font-face{{font-family:ISI;src:url('file://{CF}InstrumentSerif-Italic.ttf')}}
@font-face{{font-family:Outfit;src:url('file://{CF}Outfit-Bold.ttf')}}
html,body{{margin:0;background:transparent}}"""
CREAM="#FEF7CF"
def wrap(inner,extra=""):
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div style="position:relative;width:1080px;height:1920px;{extra}">{inner}</div></body></html>'
# ---- styles: each returns list of (html, dur)
def LIST(title,lines,end=None,step=1.4,hold=4):
    out=[]
    def body(n,showend):
        h=f'<div style="margin-bottom:47px">{title}</div>'+''.join(f'<div>{l}</div>' for l in lines[:n])
        if showend: h+=f'<div style="margin-top:47px">{end}</div>'
        return wrap(f'<div style="position:absolute;left:143px;right:110px;top:375px;font-size:43px;line-height:1.09;">{h}</div>',f"font-family:DMS;font-variation-settings:'opsz' 14,'wght' 500;color:{CREAM};text-shadow:0 1px 3px rgba(0,0,0,.35);")
    out.append((body(0,False),1.6))
    for n in range(1,len(lines)+1): out.append((body(n,False),step))
    if end: out.append((body(len(lines),True),hold))
    else: out[-1]=(out[-1][0],hold)
    return out
def KIN(words,step=0.3,hold=2.5,top=None):
    # words: list of (text,size) size L/M/S
    sz={'L':150,'M':100,'S':68}
    out=[]
    for n in range(1,len(words)+1):
        inner=''.join(f'<div style="font-size:{sz[s]}px;line-height:{0.86 if s=="L" else 0.95};visibility:{"visible" if i<n else "hidden"}">{html.escape(t)}</div>' for i,(t,s) in enumerate(words))
        out.append((wrap(f'<div style="position:absolute;left:60px;right:60px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;letter-spacing:-1px">{inner}</div>',f"font-family:Gloock;color:{CREAM};text-shadow:0 2px 10px rgba(0,0,0,.35);"),step))
    out[-1]=(out[-1][0],hold); return out
def BIG(text,dur,sub=None):
    s=f'<div style="font-family:DMS;font-weight:600;font-size:58px;margin-top:30px;text-transform:none;letter-spacing:0">{sub}</div>' if sub else ''
    return [(wrap(f'<div style="position:absolute;left:70px;right:70px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center"><div>{text}</div>{s}</div>',"font-family:Anton;font-size:150px;line-height:1;color:#fff;text-transform:uppercase;text-shadow:0 3px 14px rgba(0,0,0,.45);"),dur)]
def MONO(text,dur):
    return [(wrap(f'<div style="position:absolute;left:100px;right:100px;top:0;bottom:0;display:flex;justify-content:center;align-items:center;text-align:center">{text}</div>',"font-family:RHM;font-size:56px;color:#fff;letter-spacing:2px;text-shadow:0 2px 8px rgba(0,0,0,.6);"),dur)]
def SUB(lines,dur):
    inner=''.join(f'<div>{l}</div>' for l in lines)
    return [(wrap(f'<div style="position:absolute;left:110px;right:110px;top:1080px;text-align:center;line-height:1.08">{inner}</div>',"font-family:ISI;font-size:76px;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.55);"),dur)]
def POV(text,dur,lines=()):
    inner=f'<div style="font-family:Outfit;font-size:76px;line-height:1.05">{text}</div>'+''.join(f'<div style="font-family:DMS;font-weight:600;font-size:54px;margin-top:40px;line-height:1.1">{l}</div>' for l in lines)
    return [(wrap(f'<div style="position:absolute;left:90px;right:90px;top:300px;text-align:center">{inner}</div>',"color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.6);"),dur)]
def sh(c): subprocess.run(c,shell=True,check=True)
def build(k,bg,ov,music,dark=-0.15,slow=False):
    tot=sum(d for _,d in ov)
    # bg
    parts=[]
    for i,(c,st,ln) in enumerate(bg):
        o=f'{W}seg/{k}_bg{i}.mp4'; pts='setpts=2*PTS,' if slow else ''
        if c.startswith('FILE:'):
            sh(f'ffmpeg -loglevel error -y -ss {st} -t {ln} -i {c[5:]} -vf "fps=30,format=yuv420p" -an -c:v libx264 -preset veryfast -crf 18 {o}'); parts.append(o); continue
        if c.startswith('SPLIT:'):
            a,bb=c[6:].split(',')
            sh(f'ffmpeg -loglevel error -y -ss {st} -t {ln} -i {S}{a} -ss {st} -t {ln} -i {S}{bb} -filter_complex "[0:v]crop=1080:960,eq=brightness={dark}:saturation=0.8[t];[1:v]crop=1080:960,eq=brightness={dark}:saturation=0.8[b];[t][b]vstack,fps=30,format=yuv420p" -an -t {ln} -c:v libx264 -preset veryfast -crf 18 {o}'); parts.append(o); continue
        if c.startswith('COLOR:'):
            sh(f'ffmpeg -loglevel error -y -f lavfi -i color=c={c[6:]}:s=1080x1920:r=30:d={ln} -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p {o}'); parts.append(o); continue
        sh(f'ffmpeg -loglevel error -y -ss {st} -t {ln/2 if slow else ln} -i {S}{c} -vf "{pts}eq=brightness={dark}:saturation=0.8,fps=30,format=yuv420p" -t {ln} -an -c:v libx264 -preset veryfast -crf 18 {o}')
        parts.append(o)
    open(f'{W}seg/{k}_bg.txt','w').write(''.join(f"file '{x}'\n" for x in parts))
    sh(f'ffmpeg -loglevel error -y -f concat -safe 0 -i {W}seg/{k}_bg.txt -c copy {W}seg/{k}_bg.mp4')
    # overlays
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
        lst=''
        for i,(h,d) in enumerate(ov):
            f=f'{W}ov/{k}_{i}.html'; open(f,'w').write(h); pg.goto('file://'+f); pg.wait_for_timeout(150)
            png=f'{W}ov/{k}_{i}.png'; pg.screenshot(path=png,omit_background=True)
            lst+=f"file '{png}'\nduration {d}\n"
        lst+=f"file '{png}'\n"; b.close()
    open(f'{W}seg/{k}_ov.txt','w').write(lst)
    sh(f'ffmpeg -loglevel error -y -i {W}seg/{k}_bg.mp4 -f concat -safe 0 -i {W}seg/{k}_ov.txt -i {M}{music} -filter_complex "[1:v]fps=30,format=rgba[o];[0:v][o]overlay=0:0:shortest=0,format=yuv420p[v];[2:a]afade=t=in:d=0.3,afade=t=out:st={tot-1.5}:d=1.5[a]" -map "[v]" -map "[a]" -t {tot} -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 192k {W}out/{k}.mp4')
    print(k,round(tot,1),flush=True)

PV="POV: the NICU calls at 6am and your heart stops"
REELS={
'R004':lambda: build('R004',[('parent-night-phone.mp4',0,6),('parent-night-phone.mp4',8,6),('tiny-hand.mp4',0,5)],
    POV(PV,6)+POV(PV,7,["…it's the nurse asking if you're bringing more milk 🥲"])+POV("Best phone call of the week. 😮‍💨",4),'pov.wav',-0.2),
'R005':lambda: build('R005',[('parent-night-phone.mp4',2,3.5),('monitor.mp4',1,3),('nicu-equipment.mp4',2,3),('parent-kiss.mp4',3,3),('hospital-hallway.mp4',1,3),('holding-hand.mp4',2,3)],
    KIN([('NICU parent,','S'),('you did','M'),('NOT','L'),('do','S'),('nothing','L'),('this year.','M')],0.35,1.4)+
    KIN([('You learned','S'),('40','L'),('medical words','M')],0.3,1.9)+KIN([('You pumped','S'),('every','S'),('3 hours','L')],0.3,2.1)+
    KIN([('You held them','M'),('for the','S'),('first time','L')],0.3,2.1)+KIN([('You drove','S'),('to the hospital','M'),('every day','L')],0.3,2.1)+
    KIN([('You','M'),('kept','L'),('going.','L')],0.35,2.2),'calm.mp3',-0.2),
'R006':lambda: build('R006',[('hospital-hallway.mp4',2,3.2),('parent-night-phone.mp4',1,3.2),('nicu-equipment.mp4',3,3.2),('parent-night-phone.mp4',10,3.2),('holding-hand.mp4',2,3.6)],
    MONO('Day 47.',3.2)+MONO('3:00 AM.',3.2)+MONO('The pump is ready.',3.2)+MONO('She has not slept since Tuesday.',3.2)+MONO('Tonight, she labels syringe number 312.',3.6),'drama.wav',-0.28),
'R007':lambda: build('R007',[('newborn-bw.mp4',0,8),('holding-hand.mp4',2,8)],
    KIN([('Some','S'),('heroes','L'),('spend','S'),('Christmas','L'),('in the','S'),('NICU.','L')],0.35,4.5)+
    KIN([('To every','S'),('NICU nurse','L'),('working','S'),('tonight:','M'),('thank you','L'),('🎄','M')],0.35,7.5),'calm.mp3',-0.3),
'R008':lambda: build('R008',[('couple-hospital-room.mp4',1,17)],
    LIST('Please stop saying this to preemie parents 🙃',['- "At least you got to sleep while the baby was in the hospital"','- "She\'s so tiny!"','- "When can she come home?"','- "Lucky you, you skipped the third trimester"','- "Don\'t worry, they all catch up"'],'Which one have you heard the most?',1.9,4),'upbeat.wav',-0.22),
'R009':lambda: build('R009',[('nicu-equipment.mp4',0,2.6),('nicu-equipment.mp4',5,2.6),('monitor.mp4',0,2.6),('baby-incubator.mp4',0,2.6),('handwashing.mp4',3,2.6),('parent-night-phone.mp4',12,5)],
    BIG('Rank these NICU sounds',2.6,"from 'fine' to 'heart attack'")+BIG('Fine',2.6,'pump whirring')+BIG('Mild panic',2.6,'IV pump beep')+BIG('Sweating',2.6,'the feeding alarm')+BIG('Heart attack 😱',2.6,'the oxygen alarm')+BIG('Agree?',5,'Rank yours in the comments 👇'),'rank.wav',-0.22),
'R010':lambda: build('R010',[('hospital-hallway.mp4',0,5),('parent-night-phone.mp4',2,5),('parent-night-phone.mp4',8,6)],
    SUB(["If you're crying in the hospital","parking lot tonight, read this."],5)+SUB(["You're not the only one"],5)+SUB(["We're with you. 💜"],6),'calm.mp3',-0.2,True),
'R011':lambda: build('R011',[('monitor.mp4',0,5),('baby-incubator.mp4',0,4.2),('nicu-equipment.mp4',4,6.4)],
    SUB(['Turn your sound on.'],3)+SUB(['No trending audio.'],3)+SUB(['Just what a NICU','sounds like at 3am.'],9.6),'nicu3am.wav',-0.25),
'R012':lambda: build('R012',[('monitor.mp4',0,2.5),('couple-hospital-room.mp4',3,13.5)],
    POV('A study I just made up:',2.5)+POV('A study I just made up:',13.5,['100% of NICU parents can hear a monitor alarm from 3 rooms away 📊']),'upbeat.wav',-0.2),
'R013':lambda: build('R013',[('nicu-equipment.mp4',0,8.5),('parent-night-phone.mp4',10,8.5)],
    LIST('Packing for the NICU? Nobody tells you these 5:',['- 10-foot charger','- water bottle','- button-up shirt for skin-to-skin','- notebook for questions','- snacks you can eat with one hand'],'Save this for a parent packing right now.',1.8,6),'calm.mp3',-0.25),
'R014':lambda: build('R014',[(c,s,1.5) for c,s in [('nicu-equipment.mp4',1),('monitor.mp4',1),('handwashing.mp4',3),('nicu-equipment.mp4',8),('hospital-hallway.mp4',2),('parent-night-phone.mp4',4),('parent-kiss.mp4',3),('holding-hand.mp4',2)]]+[('tiny-hand.mp4',0,3.75)],
    sum([BIG(w,1.5) for w in ['Wires.','Beeps.','Scrubbing in.','Pumping.','Waiting.','Hoping.','Holding.','Home.']],[])+BIG('Every NICU journey.',3.75,'What word would you add?'),'beat.wav',-0.25),
'R015':lambda: build('R015',[('parent-night-phone.mp4',0,5),('parent-night-phone.mp4',5,5),('parent-night-phone.mp4',10,6)],
    KIN([('Text','L'),('the NICU parent','M'),('you know.','M'),('Right now.','L')],0.4,3.4)+KIN([('Not','S'),("'how's the baby.'",'L')],0.4,4.2)+KIN([('Just:','S'),("'Thinking of you.",'M'),("No need","L"),("to reply.'",'L')],0.4,4.4),'calm.mp3',-0.22),
}

def SANTA(n,dur):
    parts=['<div style="font-family:ISI;font-size:110px;line-height:1">Dear Santa,</div>',
     '<div style="font-family:DMS;font-weight:500;font-size:58px;line-height:1.2;margin-top:50px">All I want this year is one full night without an alarm.</div>',
     '<div style="font-family:DMS;font-weight:500;font-size:58px;line-height:1.2;margin-top:40px">Okay, and maybe a discharge date. 🎄</div>',
     '<div style="font-family:ISI;font-size:62px;text-align:right;margin-top:90px">love, every NICU parent</div>']
    inner=''.join(p if i<n else p.replace('<div style="','<div style="visibility:hidden;') for i,p in enumerate(parts))
    return [(wrap(f'<div style="position:absolute;left:110px;right:110px;top:380px">{inner}</div>',"color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.55);"),dur)]
def WRAPS(label,stat,dur,big=150):
    return [(wrap(f'<div style="position:absolute;left:100px;right:100px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center">'
      f'<div style="font-family:DMS;font-weight:600;font-size:46px;letter-spacing:4px;text-transform:uppercase;color:#E8DCF2">{label}</div>'
      f'<div style="font-family:DMS;font-weight:800;font-size:{big}px;line-height:1.02;color:#fff;margin-top:36px">{stat}</div></div>'
      '<div style="position:absolute;left:100px;bottom:170px;font-family:DMS;font-weight:600;font-size:34px;letter-spacing:3px;color:#8A56F0">NICU PARENT WRAPPED</div>'),dur)]
def BATT(pct,label,dur):
    return [(wrap(f'<div style="position:absolute;left:0;right:0;top:330px;display:flex;flex-direction:column;align-items:center;font-family:DMS;color:#fff;text-shadow:0 2px 10px rgba(0,0,0,.55)">'
      '<div style="font-weight:600;font-size:64px">A NICU parent\'s battery</div>'
      f'<div style="margin-top:150px;width:560px;height:240px;border:12px solid #fff;border-radius:40px;padding:18px;box-sizing:border-box;position:relative;box-shadow:0 2px 12px rgba(0,0,0,.4)"><div style="width:{max(pct,3)}%;height:100%;background:{"#E8DCF2" if pct<30 else "#8A56F0"};border-radius:18px"></div><div style="position:absolute;right:-44px;top:70px;width:26px;height:76px;background:#fff;border-radius:0 12px 12px 0"></div></div>'
      f'<div style="font-weight:800;font-size:150px;margin-top:60px">{pct}%</div>'
      f'<div style="font-weight:500;font-size:58px;margin-top:10px;text-align:center;padding:0 90px">{label}</div></div>'),dur)]
def STAGE(n,label,dur):
    top='<div style="font-family:DMS;font-weight:700;font-size:70px;line-height:1.1">5 stages of your first NICU week</div>'
    low=f'<div style="position:absolute;left:90px;right:90px;top:1180px;text-align:center"><div style="font-family:DMS;font-weight:600;font-size:40px;letter-spacing:8px">STAGE {n}</div><div style="font-family:Outfit;font-size:84px;line-height:1.05;margin-top:24px">{label}</div></div>' if n else ''
    return [(wrap(f'<div style="position:absolute;left:90px;right:90px;top:300px;text-align:center">{top}</div>{low}',"color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.6);"),dur)]
REELS.update({
'SANTA':lambda: build('SANTA',[('parent-night-phone.mp4',0,8),('newborn-bw.mp4',0,8)],SANTA(1,2.5)+SANTA(2,4.5)+SANTA(3,4)+SANTA(4,5),'calm.mp3',-0.25),
'ANGELS':lambda: build('ANGELS',[('newborn-bw.mp4',0,6),('nurse-mother-bed.mp4',2,5),('holding-hand.mp4',2,5)],
    KIN([('Not all','S'),('angels','L'),('are in','S'),('heaven.','L')],0.4,3.4)+KIN([('Some work','M'),('the NICU','L'),('night shift.','L')],0.4,4.4)+KIN([('Thank you,','M'),('NICU nurses.','L'),('🎄','M')],0.4,3.6),'calm.mp3',-0.32),
'WRAP':lambda: build('WRAP',[('COLOR:0x2A1B4A',0,15.6)],
    WRAPS('Your year in the NICU','NICU Parent Wrapped 2026',2.6,130)+WRAPS('Top word of the year','"Stable"',2.2)+WRAPS('Most-played sound','Monitor beeps',2.2,130)+WRAPS('Most-used item','10-foot charger',2.2,130)+WRAPS('Top late-night activity','3am pump sessions',2.2,120)+WRAPS('Biggest win','Every single gram',2.2,130)+WRAPS('And most of all','You made it through 2026. 💜',2.0,110),'upbeat.wav',0),
'BATTERY':lambda: build('BATTERY',[('parent-night-phone.mp4',0,3),('nicu-equipment.mp4',2,3),('monitor.mp4',1,3),('parent-kiss.mp4',3,3),('holding-hand.mp4',2,3.5)],
    BATT(1,'Day 47, 3am pump',3)+BATT(12,'Vending machine coffee',3)+BATT(45,"Nurse says 'she had a great night'",3)+BATT(80,'Holding her for the first time',3)+BATT(100,'Going home day 💜',3.5),'calm.mp3',-0.3),
'STAGES':lambda: build('STAGES',[('hospital-hallway.mp4',0,2.5),('monitor.mp4',0,3),('nicu-equipment.mp4',1,3),('parent-night-phone.mp4',4,3),('handwashing.mp4',3,3),('holding-hand.mp4',2,3)],
    STAGE(0,'',2.5)+STAGE(1,'Shock',3)+STAGE(2,'Learning every alarm',3)+STAGE(3,'Googling everything at 3am',3)+STAGE(4,"Knowing your nurse's schedule by heart",3)+STAGE(5,'Calling your baby a fighter and meaning it',3),'upbeat.wav',-0.3),
})

def BUB(n,dur):
    msgs=['Room air.','Off the monitors.','Took a full bottle.','You get to take your baby home today.']
    b=''.join(f'<div style="visibility:{"visible" if i<n else "hidden"};align-self:flex-start;max-width:760px;background:{"#8A56F0" if i==3 else "#fff"};color:{"#fff" if i==3 else "#2A1B4A"};font-family:DMS;font-weight:600;font-size:58px;line-height:1.15;padding:30px 42px;border-radius:48px 48px 48px 12px">{m}</div>' for i,m in enumerate(msgs))
    return [(wrap(f'<div style="position:absolute;left:90px;right:90px;top:300px"><div style="font-family:DMS;font-weight:700;font-size:72px;line-height:1.08;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.6)">Words NICU parents wait months to hear</div><div style="display:flex;flex-direction:column;gap:34px;margin-top:90px">{b}</div></div>'),dur)]
def LET(line,dur):
    return [(wrap(f'<div style="position:absolute;left:110px;right:110px;top:420px;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.6)"><div style="font-family:ISR;font-size:100px;line-height:1">To the NICU nurse who…</div>'+(f'<div style="font-family:ISI;font-size:84px;line-height:1.08;margin-top:70px;color:{CREAM}">{line}</div>' if line else '')+'</div>'),dur)]
def XMAS(lbl,line,dur,hook=False):
    if hook: inner=f'<div style="font-family:ISR;font-size:120px;line-height:1">{line}</div>'
    else: inner=f'<div style="font-family:DMS;font-weight:600;font-size:46px;letter-spacing:8px;text-transform:uppercase;color:#E8DCF2">{lbl}</div><div style="font-family:ISR;font-size:104px;line-height:1.02;margin-top:30px">{line}</div>'
    return [(wrap(f'<div style="position:absolute;left:100px;right:100px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;color:#fff;text-shadow:0 2px 14px rgba(0,0,0,.6)">{inner}</div>'),dur)]
def SPL(top,dos,dur,title=None,endline=None):
    if title or endline:
        t=title or endline
        return [(wrap(f'<div style="position:absolute;inset:0;background:rgba(42,27,74,.82)"></div><div style="position:absolute;left:100px;right:100px;top:0;bottom:0;display:flex;align-items:center;justify-content:center;text-align:center;font-family:Outfit;font-size:90px;line-height:1.05;color:#fff">{t}</div>'),dur)]
    L=lambda s:f'<div style="font-family:DMS;font-weight:700;font-size:44px;letter-spacing:8px;color:#E8DCF2">{s}</div>'
    tp=f'<div style="position:absolute;left:90px;right:90px;top:0;height:960px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">{L("DON&#39;T ASK")}<div style="font-family:Outfit;font-size:80px;line-height:1.05;margin-top:24px">{top}</div></div>'
    bt=f'<div style="position:absolute;left:90px;right:90px;top:960px;height:960px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">'+(L("DO")+''.join(f'<div style="font-family:Outfit;font-size:80px;line-height:1.1;margin-top:18px">{d}</div>' for d in dos) if dos else '')+'</div>'
    return [(wrap(f'{tp}<div style="position:absolute;left:0;right:0;top:956px;height:8px;background:#fff"></div>{bt}',"color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.6);"),dur)]
REELS.update({
'WORDS':lambda: build('WORDS',[('tiny-hand.mp4',0,7),('holding-hand.mp4',1,9)],BUB(0,2)+BUB(1,2.5)+BUB(2,2.5)+BUB(3,2.5)+BUB(4,6.5),'calm.mp3',-0.3),
'XMASHOME':lambda: build('XMASHOME',[('baby-incubator.mp4',0,4.2),('monitor.mp4',0,3.3),('FILE:/home/claude/rl/r3/seg/lights.mp4',0,8)],XMAS('','POV: your first Christmas home after the NICU',3,True)+XMAS('Last year','wires, beeps and a plastic box',4.5)+XMAS('This year','tree lights and finally home 🎄',8),'silentnight.wav',-0.4),
'NURSE':lambda: build('NURSE',[('nurse-mother-bed.mp4',0,5),('holding-hand.mp4',2,5),('newborn-bw.mp4',0,6)],LET('',2)+LET('taught me to change a diaper through porthole doors',5)+LET('called my baby by name',4)+LET('remembered my coffee order',5),'calm.mp3',-0.42),
'SUPPORT':lambda: build('SUPPORT',[('SPLIT:hospital-hallway.mp4,holding-hand.mp4',0,9.5),('SPLIT:parent-night-phone.mp4,tiny-hand.mp4',4,6.5)],SPL(0,0,2.8,title='How to support a friend with a baby in the NICU')+SPL("“When’s the baby coming home?”",[],3)+SPL("“When’s the baby coming home?”",['Drop off meals'],2)+SPL("“When’s the baby coming home?”",['Drop off meals','Gas cards'],2)+SPL("“When’s the baby coming home?”",['Drop off meals','Gas cards','Parking money'],3.2)+SPL(0,0,3,endline='Send this to their friends. 💜'),'calm.mp3',-0.3),
})

def THX(name,line,dur,first=False):
    top='<div style="font-family:DMS;font-weight:600;font-size:40px;letter-spacing:8px;color:#E8DCF2">THIS CHRISTMAS, THANK YOU TO</div>'
    body=(f'<div style="font-family:Gloock;font-size:128px;line-height:1.0;color:{CREAM};margin-top:60px">{name}</div>'+
          (f'<div style="font-family:DMS;font-weight:500;font-size:50px;line-height:1.2;color:#fff;margin-top:44px">{line}</div>' if line else ''))
    return [(wrap(f'<div style="position:absolute;left:100px;right:100px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;text-shadow:0 2px 14px rgba(0,0,0,.6)">{top}{body}</div>'),dur)]
REELS.update({
'THANKS':lambda: build('THANKS',[('FILE:/home/claude/rl/r3/seg/lights.mp4',0,4.4),('nurse-mother-bed.mp4',1,2.4),('holding-hand.mp4',2,2.4),('monitor.mp4',1,2.4),('hospital-hallway.mp4',1,2.4),('parent-night-phone.mp4',3,2.4),('FILE:/home/claude/rl/r3/seg/lights.mp4',4,3.6)],
    THX('',None,0.01)[:0]+[(wrap('<div style="position:absolute;left:100px;right:100px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;text-shadow:0 2px 14px rgba(0,0,0,.6)"><div style="font-family:Gloock;font-size:120px;line-height:1.02;color:'+CREAM+'">To everyone who carried a NICU family this year</div><div style="font-family:DMS;font-weight:500;font-size:50px;color:#fff;margin-top:50px">thank you 🎄</div></div>'),2.2)]+
    THX('NICU families','spending Christmas at the bedside',2.2)+THX('NICU nurses','working the holiday shift',2.4)+THX('Doctors and therapists','who never stop watching',2.4)+
    THX('Social workers and lactation consultants','who answer every question',2.4)+THX('Volunteers and donors','who show up for families they\'ve never met',2.4)+THX('You','for caring about NICU families',2.4)+
    [(wrap('<div style="position:absolute;left:100px;right:100px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;text-shadow:0 2px 14px rgba(0,0,0,.6)"><div style="font-family:Gloock;font-size:130px;line-height:1.02;color:'+CREAM+'">Merry Christmas</div><div style="font-family:DMS;font-weight:500;font-size:46px;color:#fff;margin-top:40px">from all of us at @preemie.promise 💜</div></div>'),3.2)],'silentnight.wav',-0.38),
})
for k in (sys.argv[1:] or REELS): REELS[k]()

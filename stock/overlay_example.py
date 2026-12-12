import sys
from playwright.sync_api import sync_playwright
CSS="@font-face{font-family:DMS;src:url('file:///usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf');font-weight:100 1000}html,body{margin:0;background:transparent}"
def render(body,out,top=375):
    html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div style="position:relative;width:1080px;height:1920px;font-family:DMS;font-weight:500;font-variation-settings:'opsz' 14,'wght' 500;color:#FEF7CF;text-shadow:0 1px 3px rgba(0,0,0,.35);">
<div style="position:absolute;left:143px;right:110px;top:{top}px;font-size:43px;line-height:1.09;">{body}</div></div></body></html>'''
    with sync_playwright() as p:
        b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
        open('/home/claude/rl/ov/p.html','w').write(html); pg.goto('file:///home/claude/rl/ov/p.html'); pg.wait_for_timeout(500)
        pg.screenshot(path=out,omit_background=True); b.close()
dads=['Driving to the NICU before work and again after','Learning every alarm on the monitor by heart','Holding it together in the hallway','Doing skin-to-skin so mom can rest','Going back to work while their heart stays at the bedside']
render('<div style="margin-bottom:47px">Things NICU dads do that nobody sees</div>'+''.join(f'<div>- {d}</div>' for d in dads)+'<div style="margin-top:47px">Tag a NICU dad.</div>','ov/dads.png')
letter=['If beeping sounds still make your heart race,','read this.','','You are not overreacting.','A lot of NICU parents carry it home with them.','The alarms, the waiting, the what-ifs.','','It doesn\'t mean you\'re failing.','It means you went through something hard.','','You deserve support too.','Talk to your doctor, or reach out to','Postpartum Support International.']
render(''.join(f'<div>{l or "&nbsp;"}</div>' for l in letter),'ov/letter.png')

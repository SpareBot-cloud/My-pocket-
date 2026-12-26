#!/usr/bin/env python3
"""labelled preview of chosen moments: jet_loop_sheet.py <sheet.jpg from jet_sheet.sh (4 cols)> <out.jpg> (labels below)"""
import sys
from PIL import Image, ImageDraw, ImageFont
L=[("0:03","He slides something wrapped into the belly"),("0:05","Doors shut. What was it? (gap opens)"),("0:07","Rival points at the empty spot"),("0:12","The torn plan still shows the ?"),
   ("0:20","New cockpit, rival grins"),("0:25","His screens go black"),("0:26","Taped plan with the ? behind him"),("0:27","Whirr: first time we SEE it (answer 1)"),
   ("0:33","New question: why does it keep spinning?"),("0:37","The missing piece comes in"),("0:38","Click! The gap is closed (answer 2)"),("0:48","Last loop: the 1983 jet runs out of fuel")]
s=Image.open(sys.argv[1]); w,h=s.width//4,s.height//3; H=Image.new("RGB",(s.width+60,3*(h+86)+150),"#12141a"); d=ImageDraw.Draw(H)
f=lambda z,b=True: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"%("-Bold" if b else ""),z)
d.text((20,18),"Curiosity loop: the changed frames",font=f(40),fill="#fff"); d.text((20,76),"A hole with a ? opens at 0:05 and is only closed at 0:38. Preview quality, final is sharper and moves.",font=f(23,False),fill="#ffd21f")
for i,(t,x) in enumerate(L):
    c,r=i%4,i//4; X,Y=12+c*(w+12),130+r*(h+86); H.paste(s.crop((c*w,r*h,c*w+w,r*h+h)),(X,Y)); d.text((X+2,Y+h+6),f"{i+1}   {t}",font=f(21),fill="#ffd21f")
    ln=[""]
    for q in x.split():
        if d.textlength(ln[-1]+" "+q,font=f(17,False))>w-6: ln.append(q)
        else: ln[-1]=(ln[-1]+" "+q).strip()
    d.text((X+2,Y+h+34),"\n".join(ln),font=f(17,False),fill="#e8ecf2")
H.save(sys.argv[2],quality=88); print(H.size)

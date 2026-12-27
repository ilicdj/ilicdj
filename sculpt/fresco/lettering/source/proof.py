"""A portable vector specimen using these outlines and actual measured advances."""
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
root=Path(__file__).resolve().parent.parent
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 762" width="1500" height="762"><title>Living Fresco | Incisa and Mano</title><rect width="1500" height="762" fill="#f7f2e7"/>']
red='#953b22';dark='#282820'
def draw(n,txt,x,y,size,color,spacing=0):
 f=TTFont(root/'fonts'/('Fresco'+n+'.ttf'));gs=f.getGlyphSet();cm=f.getBestCmap();prev=None
 parts.append(f'<g transform="translate({x} {y}) scale({size/1000} {-size/1000})" fill="{color}">')
 pos=0
 for c in txt:
  g=cm[ord(c)];p=SVGPathPen(gs);gs[g].draw(p)
  pos+=f['kern'].kernTables[0].kernTable.get((prev,g),0)
  parts.append(f'<path transform="translate({pos})" d="{p.getCommands()}"/>')
  pos+=gs[g].width+spacing;prev=g
 parts.append('</g>')
 print(txt,pos*size/1000+x)
parts.append(f'<path d="M72 85H134 M80 93H126 M90 101H116 M85 85a18 18 0 0 1 36 0 M103 48V60 M75 57L85 67 M131 57L121 67 M89 52L94 62 M117 52L112 62 M70 70L81 75 M136 70L125 75" stroke="{red}" stroke-width="2" fill="none"/>')
draw('Incisa','LIVING FRESCO',163,86,28,dark,150)
draw('Incisa','TYPE STUDY   /   01',1178,86,22,dark,115)
for y in (137,400,665):
 parts.append(f'<path d="M74 {y}H1426" stroke="#c5b9a8" stroke-width="1.5"/>')
for i,n in enumerate(['Incisa','Mano']):
 y=i*263;co=[dark,red][i]
 draw('Incisa','0'+str(i+1)+'    /    FRESCO '+n.upper(),78,y+59+137,21,red,135)
 draw(n,'The Hours We Keep',70,326+y,129,co)
 parts.append(f'<path d="M1223 {232+y}v124" stroke="#c5b9a8" stroke-width="1.5"/>')
 draw(n,'ag',1252,326+y,127,co)
draw('Incisa','Čč  Ćć  Đđ  Šš  Žž     ·     0123456789',77,726,35,dark)
draw('Mano','Čč  Ćć  Đđ  Šš  Žž     ·     0123456789',880,726,35,red)
parts.append('</svg>')
(root/'Fresco-Proof.svg').write_text(''.join(parts))

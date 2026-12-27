"""Compare font, compressed font and atlas metrics. Check real shaped text in HarfBuzz."""
from pathlib import Path
import json
from fontTools.ttLib import TTFont
import uharfbuzz as hb
root=Path(__file__).resolve().parent.parent
samples=['Đorđe Ilić · Čačak','Žuti prozor, tiha noć i šum lišća.', 'Đđ Čč Ćć Šš Žž', '707 · 19:07', 'AV To WA fi fl ff', 'The Hours We Keep','Living Fresco','Frontend Developer', 'A few quiet things.']
for n in ['FrescoIncisa','FrescoMano']:
 fn=root/'fonts'/(n+'.ttf')
 a=TTFont(fn);b=TTFont(fn.with_suffix('.woff2'))
 assert a.getBestCmap()==b.getBestCmap()
 assert a['hmtx'].metrics==b['hmtx'].metrics
 data=json.loads((root/'atlas'/(n+'.json')).read_text())
 advances={g['unicode']:round(g['advance']*1000) for g in data['glyphs']}
 kern={(k['unicode1'],k['unicode2']):round(k['advance']*1000) for k in data['kerning']}
 assert set(advances)==set(a.getBestCmap())
 assert all(advances[i] for i in range(32,127))
 f=hb.Font(hb.Face(fn.read_bytes()))
 def check(s):
  buf=hb.Buffer();buf.add_str(s);buf.guess_segment_properties()
  hb.shape(f,buf,{'kern':True})
  assert all(g.codepoint for g in buf.glyph_infos)
  ids=list(map(ord,s))
  assert sum(p.x_advance for p in buf.glyph_positions)==sum(advances[k] for k in ids)+sum(kern.get(pair,0) for pair in zip(ids,ids[1:])),s
 for s in samples:check(s)
 for i,j in kern:check(chr(i)+chr(j))
 print(n,len(kern),'kerned pairs and',len(samples),'test strings agree.')

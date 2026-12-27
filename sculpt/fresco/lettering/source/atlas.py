"""Generate the four-channel distance textures, verify metrics and retain pair spacing."""
from pathlib import Path
import subprocess,sys,json
from fontTools.ttLib import TTFont
from PIL import Image
here=Path(__file__).resolve().parent
base=here.parent
for name in ['FrescoIncisa','FrescoMano']:
 font=base/'fonts'/f'{name}.ttf'
 tt=TTFont(font);cm=tt.getBestCmap()
 chars=here/'charset.txt';chars.write_text(' '.join(str(i) for i in sorted(cm)))
 out=base/'atlas'/name
 subprocess.run([sys.argv[1],'-font',str(font),'-charset',str(chars),'-type','mtsdf','-size','96','-pxrange','12','-yorigin','bottom','-square4','-threads','4','-imageout',str(out.with_suffix('.png')),'-json',str(out.with_suffix('.json'))],check=True)
 img=Image.open(out.with_suffix('.png'))
 dat=json.loads(out.with_suffix('.json').read_text())
 print(dat['atlas'],dat['metrics'],len(dat['glyphs']),len(dat['kerning']))
 assert img.mode=='RGBA' and img.size==(dat['atlas']['width'],dat['atlas']['height'])
 assert set(cm)=={g['unicode'] for g in dat['glyphs']}
 for g in dat['glyphs']:
  assert abs(g['advance']-tt['hmtx'][cm[g['unicode']]][0]/1000)<1e-5
  if chr(g['unicode']).isspace(): continue
  b=g['atlasBounds']
  assert 0<=b['left']<b['right']<=img.width and 0<=b['bottom']<b['top']<=img.height
 lookup={v:k for k,v in cm.items()}
 dat['kerning']=[{'unicode1':lookup[l],'unicode2':lookup[r],'advance':w/1000} for (l,r),w in tt['kern'].kernTables[0].kernTable.items()]
 out.with_suffix('.json').write_text(json.dumps(dat,separators=(',',':'))+'\n')

from pathlib import Path
import json,gzip,base64
from PIL import Image
src=Path(__file__).resolve().parent
root=src.parent
def b64(b):return base64.b64encode(b).decode()
html=(src/'tester.html').read_text()
css=(root/'web/fresco.css').read_text()
data=[]
for n in ['FrescoIncisa','FrescoMano']:
 css=css.replace('../fonts/'+n+'.woff2','data:font/woff2;base64,'+b64((root/'fonts'/(n+'.woff2')).read_bytes()))
 f=json.loads((root/'atlas'/(n+'.json')).read_text())
 data.append([f,b64(gzip.compress(Image.open(root/'atlas'/(n+'.png')).tobytes(),compresslevel=4))])
html=html.replace('{{FONTS}}',css).replace('{{DATA}}',json.dumps(data,separators=(',',':'))).replace('{{LAYOUT}}',(root/'web/layout.mjs').read_text().replace('export function','function'))
(root/'Fresco-Studio.html').write_text(html)

/** Latin, NFC, one line, local units in em, +Y up, baseline at y=0.
 * UV = (0,0) at image bottom left. Adjust v once for top-down sampling.
 * Throws on missing characters so callers can fall back to a full DOM line.
 */
export function makeLayout(font){
 const glyphs=new Map(font.glyphs.map(g=>[g.unicode,g]))
 const pairs=new Map(font.kerning.map(p=>[p.unicode1*65536+p.unicode2,p.advance]))
 const {width,height,yOrigin}=font.atlas
 if(yOrigin!=='bottom')throw new Error('Expected a bottom-origin atlas')
 return function layout(line,tracking=0){
  const quads=[]
  let x=0,prev=null
  for(const char of line.normalize('NFC')){
   const cp=char.codePointAt(0),g=glyphs.get(cp)
   if(!g)throw new RangeError('Unsupported character '+char)
   if(prev!==null)x+=(pairs.get(prev*65536+cp)??0)+tracking
   const a=g.atlasBounds,b=g.planeBounds
   if(a&&b)quads.push({char,x0:x+b.left,x1:x+b.right,y0:b.bottom,y1:b.top,u0:a.left/width,u1:a.right/width,v0:a.bottom/height,v1:a.top/height})
   x+=g.advance
   prev=cp
  }
  return {quads,advance:x}
 }
}

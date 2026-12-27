"""Living Fresco. Original outline construction in 1000-unit design coordinates.
Run with Python 3 from any directory. See README for dependencies."""
from pathlib import Path
import math,unicodedata,string
import pathops as po
from fontTools.svgLib.path import parse_path
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.fontBuilder import FontBuilder
from fontTools.agl import UV2AGL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import newTable,TTFont
from fontTools.ttLib.tables._k_e_r_n import KernTable_format_0
root=Path(__file__).resolve().parent.parent
def P(s):
 p=po.Path();parse_path(s,p.getPen());return po.simplify(p)
def poly(*xy):
 return P('M'+' '.join(str(n) for n in xy)+'Z')
def rect(x,y,r,t):return poly(x,y,r,y,r,t,x,t)
def move(p,x=0,y=0,sx=1,sy=1,k=0):return p.transform(sx,0,k,sy,x,y)
def flip(p,x=0,y=0):return move(p,x,y,-1,-1)
def union(*pp):
 items=[P(p) if isinstance(p,str) else p for p in pp if p is not None]
 a=items.pop(0)
 for b in items:a=po.op(a,b,po.PathOp.UNION)
 return a
def sub(a,b):return po.op(a,b,po.PathOp.DIFFERENCE)
def dot(x,y,r,ry=None):
 return move(P('M-100 0 C-100 55 -55 100 0 100 C55 100 100 55 100 0 C100 -55 55 -100 0 -100 C-55 -100 -100 -55 -100 0Z'),x,y,r/100,(ry or r)/100)
def glyphname(c):return UV2AGL.get(ord(c),'uni%04X'%ord(c))
def design(hand):
 G={}
 def put(c,w,*pp):
  G[c]=w,union(*pp)
 def ink(c):return G[c][1]
 def foot(x,y=0,w=88,sg=1,l=1,r=1):
  a=w/2
  L=(70 if not hand else 49)*l; R=(71 if not hand else 38)*r
  if hand:
   q=P(f'M{-a-L} 0 L{-a-L+4} 23 Q{-a} 33 {-a} 82 H{a} Q{a} 36 {a+R} 28 L{a+R-4} 9 Q0 12 {-a-L} 0Z')
  else:
   q=P(f'M{-a-L} 0 V25 Q{-a} 34 {-a} 91 H{a} Q{a} 34 {a+R} 25 V0 Z')
  return move(q,x,y,sg,sg)
 def wedge(x,w,lean,top=True,spread=56,hi=700):
  # Left and right flares tangent to the oblique stem.
  a=w/2; h=47 if hand else 56; b=lean*h
  l=-a-spread*(.78 if hand else 1)
  r=a+spread*(.69 if hand else 1)
  e=18 if hand else 24
  d=P(f'M{l} 0 L{l} {e} Q{-a+lean*28} {27 if hand else 31} {b-a+2} {h} H{b+a-2} Q{a+lean*28} {30 if hand else 31} {r} {e+3 if hand else e} L{r} {5 if hand else 0}Z')
  return move(d,x,hi if top else 0,1,-1 if top else 1)
 def stem(x,lo=0,hi=700,w=88,b=True,t=True):
  return union(rect(x-w/2,lo+int(hand and b)*10,x+w/2,hi-int(hand and t)*10),foot(x,lo,w) if b else None,foot(x,hi,w,-1) if t else None)
 def bar(x,r,y,h=43):return rect(x,y-h/2,r,y+h/2)
 def flag(x,y,h=127,flipY=1):
  return move(P('M-123 0H0L14 -137H-11Q-36 -43 -108 -43Z'),x,y,1,h*flipY/137)
 def diag(x1,y1,x2,y2,w):return poly(x1-w/2,y1,x1+w/2,y1,x2+w/2,y2,x2-w/2,y2)
 # Monumental capitals
 O=P('M372 -12 C156 -12 35 151 35 341 C35 554 181 712 390 712 C584 712 723 575 723 361 C723 142 573 -12 372 -12Z M398 33 C540 33 624 160 624 330 C624 528 515 668 361 668 C215 668 134 541 134 371 C134 181 242 33 398 33Z')
 put('O',758,O)
 put('Q',758,O,('M313 75 C439 103 552 -129 750 -65 L757 -85 C582 -213 445 -2 313 32Z' if hand else 'M310 78 C427 102 539 -89 718 -86 L718 -111 C483 -146 409 19 310 34Z'))
 put('A',690,poly(69,0,332,706,369,714,632,0,530,0,328,574,122,0),bar(184,502,249,47),wedge(95.5,53,.366,False,58),wedge(581,102,-.36,False,55))
 put('H',764,stem(144),stem(620),bar(145,615,369,47))
 put('I',314,stem(157,w=90))
 put('J',369,stem(226,117,700,88,False),('M270 157 C270 -76 94 -197 -53 -108 L-16 -48 C113 -121 182 -18 182 135Z' if hand else 'M270 152 C270 -31 174 -126 7 -123 L4 -93 C127 -81 182 -28 182 141Z'))
 put('B',633,stem(144),P('M148 700H306 C475 700 557 642 557 538 C557 455 494 400 409 376 C540 358 598 299 598 202 C598 63 472 0 307 0 H148 V45H299 C425 45 501 86 501 194 C501 303 423 349 277 349 H148V393H268 C388 393 465 424 465 527 C465 618 408 657 293 657 H148Z'))
 put('D',759,stem(144),P('M141 700H317 C553 700 721 607 721 371 C721 127 562 0 305 0H141V47H316 C521 47 620 150 620 345 C620 540 519 654 304 654 H141Z'))
 put('Đ',759,ink('D'),bar(13,327,357,43))
 put('E',604,stem(144),bar(150,532,678),flag(532,700),bar(150,448,370),bar(150,544,22),move(flag(0,0,142),546,0,1,-1),poly(404,389,438,450,461,450,461,292,438,292,404,352))
 put('F',573,stem(144),bar(145,536,678),flag(536,700),bar(142,437,344),poly(399,363,434,425,459,425,459,263,434,263,399,324))
 put('L',577,stem(144),bar(143,501,22),P('M359 44 Q482 38 524 164 H551L520 0H368Z'))
 C=P('M636 531H606 C569 627 510 666 393 666 C237 666 136 552 136 366 C136 163 242 35 408 35 C514 35 578 78 623 187 L652 180 L615 32 C540 3 469 -12 384 -12 C170 -12 35 124 35 338 C35 559 186 712 403 712 C513 712 568 686 622 680Z')
 put('C',686,C)
 put('G',745,sub(C,rect(479,63,675,224)),stem(603,49,307,85,False),P('M427 36 Q507 34 561 72L603 53L645 73V36 Q528 -14 413 -11Z'),bar(456,696,293,28))
 put('K',716,stem(144),diag(166,302,552,700,71),P('M430 700H654V675 Q559 661 482 592 L471 629 Q512 667 430 675Z'),('M255 379L327 439 C462 289 554 62 733 -3 L725 -28 C533 -32 406 175 255 379Z' if hand else 'M260 375L322 442L590 114 Q649 39 706 26V0H548Z'))
 put('M',906,diag(120,0,145,700,51),foot(126,0,54),foot(147,700,64,-1),poly(136,700,213,700,475,136,728,700,782,700,463,-6,431,-6),diag(767,0,751,700,88),foot(767),foot(747,700,74,-1))
 # Open inward serifs at the N diagonal.
 put('N',779,stem(132,w=52,t=False),foot(129,700,50,-1,.5,1),stem(647,w=52,b=False),poly(105,699,201,699,671,120,673,-9,639,-9,114,633))
 bowl=P('M159 700H333 C506 700 586 627 586 509 C586 372 482 289 314 289H157V334H301 C431 334 489 393 489 495 C489 603 423 655 309 655H159Z')
 put('P',606,stem(144),bowl)
 put('R',703,stem(144),bowl,('M273 313L372 322 C453 215 564 0 742 4 L735 -19 C524 -63 437 90 273 313Z' if hand else 'M265 314L368 324 C526 126 580 31 691 23 L691 -2 Q560 -26 484 41Z'))
 put('S',558,P('M469 532 C444 619 393 668 300 668 C217 668 156 623 156 545 C156 460 234 424 327 375 C434 319 514 274 514 178 C514 56 410 -12 268 -12 C179 -12 101 12 59 41 L44 199H72 C108 83 179 32 276 32 C365 32 429 79 429 154 C429 229 358 272 254 324 C155 374 73 420 73 525 C73 628 168 712 310 712 C380 712 436 695 482 677 L497 532Z'))
 put('T',643,stem(322,0,681,88,True,False),bar(48,596,678),flag(596,700,135),move(flag(0,0,135),48,700,-1,1))
 put('U',744,stem(138,284,700,89,False),stem(621,290,700,53,False),P('M93.5 299 H182.5 V273 Q182 52 389 52 Q594 52 594.5 295 V311H647.5V287 Q648 -12 367 -12 Q93 -12 93.5 269 Z'))
 put('V',686,flip(poly(69,0,332,706,369,714,632,0,530,0,328,574,122,0),690,700),wedge(109,102,.36),wedge(594.5,53,-.366,True,60))
 put('W',984,poly(51,700,153,700,320,148,452,543,406,700,505,700,692,151,851,700,912,700,693,-8,659,-8,475,485,310,-8,277,-8),wedge(102,102,.298,True,55),wedge(881.5,61,-.29),wedge(455.5,99,.31,True,54))
 put('X',670,diag(112,700,562,0,110),diag(83,0,565,700,67),wedge(112,110,.643),wedge(562,110,-.643,False),wedge(83,67,.689,False,46),wedge(565,67,-.689))
 put('Y',665,poly(50,700,161,700,352,368,547,700,611,700,365,293,288,293),stem(326,0,325,86,True,False),wedge(105.5,111,.58,True,50),wedge(579,64,-.59,True,52))
 put('Z',633,bar(80,586,678),move(flag(0,0),80,700,-1,1),poly(38,29,488,664,590,700,590,668,146,40,38,0),bar(38,568,22),move(flag(0,0,140),566,0,1,-1))

 # Lowercase pen entries and finishes
 def entry(x,h=504):
  if hand: return move(P('M-112 -100 Q-72 -7 3 0 Q46 2 43 -81 L40 -149 H-40 L-40 -66 Q-42 -23 -94 -112Z'),x,h)
  return move(P('M-111 -66 L30 0H40V-103H-40 Q-37 -73 -111 -88Z'),x,h)
 def loft(x,h=733):
  return move(P('M-110 -55 L37 0H40V-104H-40 Q-38 -79 -110 -78Z') if hand else P('M-117 -50L31 0H40V-125H-40 Q-38 -67 -117 -75Z'),x,h)
 def end(x):
  if hand:return move(P('M-40 161 H40 V84 Q36 9 108 108L127 91 C70 -14 -35 -65 -40 62 Z'),x)
  return foot(x,0,80,1,.76,.76)
 def down(x,h=504,asc=False,ending=True):
  return union(loft(x,h) if asc else entry(x,h),rect(x-40,76 if hand and ending else 0,x+40,h-82),end(x) if ending else None)
 def leg(x,h=330):return union(rect(x-40,76 if hand else 0,x+40,h),end(x))
 def arch(x):
  return move(P('M-7 284 C60 447 170 505 242 505 C332 505 342 446 340 325 H260 Q268 443 197 439 C131 433 57 313 24 191Z') if hand else P('M-4 369 Q86 504 203 504 C313 504 336 425 336 296H256 Q256 439 161 439 Q79 439 16 332Z'),x)
 def ball(x,y,r=49):
  return move(P('M-48 -5 Q-40 38 8 56 Q46 44 49 3 Q42 -38 -8 -55 Q-48 -36 -48 -5Z'),x,y,r/50,r/50) if hand else dot(x,y,r)
 o=P('M263 -11 C127 -11 32 88 32 238 C32 399 145 504 281 504 C425 504 510 396 510 255 C510 102 402 -11 263 -11Z M286 29 C379 29 423 118 423 233 C423 368 361 464 254 464 C165 464 119 374 119 265 C119 123 180 29 286 29Z')
 if hand:o=P('M217 -12 C103 -12 34 80 34 207 C34 366 148 506 291 506 C419 506 479 405 479 293 C479 124 363 -12 217 -12Z M240 29 C342 29 397 156 397 278 C397 386 354 465 274 465 C175 465 116 326 116 216 C116 112 158 29 240 29Z')
 put('o',515 if hand else 542,o)
 put('c',456,P('M448 123 Q374 -11 238 -11 C109 -11 33 88 33 222 C33 401 156 505 292 505 Q427 505 430 429 Q427 393 391 383 C335 383 346 464 261 464 C174 464 118 378 118 260 C118 145 173 56 270 56 Q358 54 424 142Z'))
 put('e',484,(P('M116 209 C122 94 175 47 239 47 Q318 45 404 139 L426 118 Q338 -12 212 -12 C107 -12 34 68 34 211 C34 356 150 507 305 507 C395 507 442 453 442 395 C442 294 338 244 116 209Z M116 250 C291 284 362 327 362 400 Q361 467 293 467 C203 467 127 358 116 250Z') if hand else P('M119 268 C115 142 171 52 284 52 Q368 49 432 142 L455 126 Q390 -12 246 -12 C116 -12 33 85 33 227 C33 396 133 504 257 504 C384 504 454 409 451 281 L442 268Z M121 311 L366 315 Q359 464 246 464 Q143 464 121 311Z')))
 n=130;step=300 if hand else 296
 put('n',563 if hand else 551,down(n),arch(n),leg(n+step))
 put('m',563+step if hand else 551+step,down(n),arch(n),leg(n+step),arch(n+step),leg(n+step*2))
 put('h',563 if hand else 551,down(n,733,True),arch(n),leg(n+step))
 # a rounded pen bowl used with different joins
 bowlR=P('M21 364 Q93 504 211 504 C327 504 384 396 384 279 C384 101 275 -11 127 -11 Q38 -11 -35 29L-14 112 Q47 34 142 34 C232 34 297 123 297 247 C297 371 246 442 161 442 Q88 442 22 315Z')
 if hand:bowlR=P('M3 245 Q88 510 232 508 C323 508 381 438 381 320 C381 153 252 -12 105 -12 Q27 -12 -28 35 L-14 123 Q45 33 117 33 C214 33 298 164 298 309 C298 398 260 452 209 452 C131 452 56 315 20 165Z')
 bowlL=P('M-20 141 Q-92 -11 -208 -11 C-312 -11 -386 72 -386 217 C-386 384 -272 504 -122 504 Q-22 504 31 449 L12 357 Q-43 462 -132 462 C-231 462 -299 375 -299 247 C-299 129 -243 53 -165 53 Q-87 53 -22 190Z')
 if hand:bowlL=P('M-4 217 Q-104 -12 -238 -12 C-338 -12 -377 80 -377 173 C-377 353 -242 507 -99 507 Q-34 507 35 457 L12 383 Q-30 462 -105 462 C-206 462 -294 312 -294 178 C-294 96 -262 46 -207 46 C-139 46 -49 165 -15 289Z')
 put('b',548,union(loft(130),rect(90,34,170,656)),move(bowlR,130))
 desc=union(rect(90,-158,170,427),foot(130,-210,80))
 put('p',548,entry(130),desc,move(bowlR,130))
 put('q',551,move(bowlL,418),rect(378,-140,458,469),foot(418,-210,80),poly(378,451,446,508,458,505,458,413,378,413))
 side=union(rect(378,64,458,660),loft(418),end(418) if hand else P('M378 121 H458 Q457 51 523 66 V41 L390 -10H378Z'))
 put('d',554,move(bowlL,418),side)
 put('đ',554,ink('d'),bar(246,540,596,43))
 if hand:
  put('a',550,move(bowlL,412),leg(412,461),poly(372,425,430,502,458,497,452,406))
  put('g',510,move(bowlL,412),poly(372,425,430,502,458,497,452,406),P('M372 448H452 V40 C452 -149 339 -227 181 -227 Q45 -227 33 -167 Q27 -127 80 -121 C134 -132 120 -188 217 -186 C317 -185 372 -111 372 21Z'))
 else:
  put('a',476,P('M308 298V336 Q308 461 211 461 Q149 461 137 393 Q133 350 88 350 Q49 355 54 392 C63 450 153 504 238 504 C358 504 388 435 388 341 V116 Q388 11 453 71 L470 54 Q434 -11 380 -11 Q320 -11 310 59 Q227 -11 151 -11 C76 -11 34 42 34 108 C34 200 122 234 308 298Z M308 255 C158 205 117 170 117 123 Q118 51 184 51 Q248 53 308 104Z'))
  put('g',511,P('M226 504 Q283 504 328 484 H492 L484 434 H394 Q428 399 428 333 C428 234 347 160 229 160 L183 162 Q126 132 138 108 Q146 84 253 84 H307 Q480 83 480 -44 C480 -145 366 -227 218 -227 Q27 -227 27 -117 Q27 -54 125 9 Q57 30 57 79 Q57 122 139 173 Q48 214 48 322 C48 424 130 504 226 504Z M250 198 Q346 198 346 317 Q346 465 225 465 Q129 465 129 344 Q129 198 250 198Z M178 2 Q100 -42 100 -96 Q100 -186 244 -186 C336 -186 406 -136 406 -81 Q406 -4 291 -4Z'))
 put('i',269,down(125),ball(125,645,52))
 put('l',267,down(125,733,True))
 put('j',263,entry(132),ball(132,645,52),P('M92 430 H172 V14 C172 -160 74 -228 -16 -228 Q-78 -228 -72 -181 Q-61 -138 -17 -160 Q94 -224 92 5Z'))
 put('r',394,down(129),P('M135 309 Q220 504 308 504 Q383 504 377 444 Q369 393 330 396 C295 396 287 430 261 422 Q204 405 150 235Z'))
 put('u',556,(union(entry(125),leg(421,479),poly(381,472,461,507,461,447,381,438),P('M85 420 H165 V164 C165 -43 325 72 395 313 L409 225 C309 -97 85 -64 85 118Z')) if hand else union(flip(arch(0),421,492),rect(85,172,165,468),rect(381,50,461,468),poly(20,470,165,503,165,422,20,446),poly(315,470,461,503,461,422,315,446),P('M381 123H461V104Q461 54 526 67V42 L390 -10 H381Z'))))
 put('s',410,P('M341 363 C323 430 283 466 222 466 Q126 466 126 391 C126 336 186 314 255 281 Q378 225 378 133 C378 46 295 -12 188 -12 Q103 -12 45 22 L33 153H60 Q101 28 193 28 Q298 28 298 111 C298 160 240 189 167 224 C107 252 51 283 51 361 C51 446 126 505 228 505 Q303 505 359 478 L367 363Z'))
 put('t',337,P('M16 459 Q103 529 150 623 H173 V491H312 L303 440H173V149 Q173 0 306 95L323 71 Q270 -10 186 -10 Q93 -10 93 111 V440H16Z'))
 put('f',339,P('M88 0V436H18V475L88 494V518 C88 649 146 745 245 745 Q314 745 312 693 Q306 642 266 659 C250 666 248 707 220 698 Q165 677 168 510V491 H309L300 436H168V0Z'),foot(128,0,80,1,.86,1.13) if not hand else P('M88 22 H168 Q169 -219 8 -222 L1 -193 Q93 -170 88 22Z'))
 put('k',535,down(126,733,True),diag(152,205,416,491,65),P('M310 491H505V467 Q447 461 377 396 L359 413 Q393 460 310 467Z'),('M213 254 L270 308 Q427 28 533 62L539 42 Q442 -58 374 19Z' if hand else 'M211 246L266 316L452 79 Q495 21 531 23V0H386Z'))
 put('v',501,poly(45,489,135,489,268,121,408,489,463,489,262,-9,229,-9),wedge(90,90,.36,True,44,489),wedge(435.5,55,-.39,True,44,489))
 put('w',750,poly(42,489,129,489,240,131,337,411,310,491,398,491,526,128,640,489,699,489,527,-9,496,-9,369,324,241,-9,209,-9),wedge(85.5,87,.30,True,43,489),wedge(669.5,59,-.32,True,47,489),wedge(354,88,.34,True,40,491))
 put('x',511,diag(89,491,425,0,98),diag(81,0,423,491,61),wedge(89,98,.68,True,40,491),wedge(425,98,-.68,False,40),wedge(81,61,.70,False,39),wedge(423,61,-.7,True,40,491))
 put('y',504,poly(45,490,138,490,277,104,235,0),wedge(91.5,93,.38,True,43,490),wedge(434.5,55,-.4,True,45,491),P('M407 491H462L246 -51 Q181 -225 77 -225 Q18 -224 26 -172 Q34 -130 82 -141 Q144 -166 195 -41Z'))
 put('z',465,bar(56,421,471,41),move(flag(0,0,114),56,491,-1,1),poly(28,32,335,487,421,491,421,459,116,8,28,0),bar(28,413,21,42),move(flag(0,0,108),413,0,1,-1))

 # Mano alternates. Directional pen turns instead of stationary wedge feet.
 if hand:
  put('v',475,P('M14 403 Q57 505 116 505 Q164 505 172 428 L220 61 C305 130 403 299 342 445 L406 506 C500 380 369 131 218 -5 L169 -15 L94 402 Q84 463 33 388Z'))
  put('w',700,P('M10 408 Q54 506 112 506 Q167 506 173 418 L202 80 Q296 210 350 476 L417 501 L455 68 C566 181 612 362 558 448 L625 506 C712 354 591 130 449 -2 L400 -13 L365 338 Q304 147 199 -1 L149 -12 L96 405 Q89 457 29 390Z'))
  put('x',485,P('M16 399 Q92 556 166 480 C216 420 308 191 356 87 Q383 31 443 115 L458 97 Q383 -57 312 8 Q280 38 129 395 Q106 465 31 381Z'),P('M4 34 Q139 161 309 422 Q363 511 418 503 Q471 492 439 434 Q358 441 281 313 Q148 108 72 6Z'))
  put('z',445,P('M25 371Q72 491 113 491 Q272 462 408 499 L414 466 L93 53 Q162 70 305 49 Q348 50 393 124L413 107 Q358 -19 289 -9 Q151 16 34 -11 L14 18 L333 430 Q239 408 139 424 Q88 436 45 355Z'))
  put('y',490,P('M6 392Q67 542 131 486 Q179 457 223 90 Q398 363 340 460 L416 509 C479 412 397 267 249 39 C139 -147 49 -246 -49 -219 Q-110 -194 -53 -139 Q38 -196 162 -3 Q127 244 85 390 Q75 457 25 379Z'))
  put('T',645,P('M6 565Q34 702 130 702 C241 702 479 638 649 730 Q618 627 385 632 L354 158 Q338 44 425 32 L420 9 L167 -1 L171 27 Q251 35 260 161 L298 639 Q251 644 143 646 Q79 646 30 554Z'))
  put('L',568,P('M37 614 Q146 690 301 735 L304 708 Q201 669 197 531 L188 56 C384 54 490 -16 566 97 L587 87 C533 -81 378 -7 191 1 Q128 4 38 -11 L38 14 Q103 41 103 123 L110 612 L47 590Z'))
  put('E',595,P('M563 664 Q545 605 482 605 C441 677 304 690 240 605 C194 543 196 389 397 396 L448 396 L427 343 C261 355 130 300 130 171 C130 3 355 1 518 155 L537 131 C391 -71 34 -65 34 146 Q34 296 268 365 C111 396 79 520 175 629 Q313 774 563 664Z'))
  put('M',888,P('M0 10 Q100 72 111 355 L126 621 L41 603 L37 628 L208 725 L459 145 L690 669 L805 725 L804 701 Q748 649 754 570 L768 157 Q773 4 866 31 L870 8 Q678 -65 676 143 L663 493 L441 -5 L412 -13 L173 541 L160 294 Q147 44 20 -11Z'))
  put('r',391,down(118),P('M129 251 Q209 481 306 503 Q358 517 375 460 L323 399 Q283 459 220 362 Q152 255 142 140Z'))
  put('E',589,P('M36 641 C188 736 335 666 565 713 L526 566 L503 567 Q504 681 188 638 L183 394 L467 411 L447 350 L180 345 L174 53 Q483 32 520 158 L550 155 L518 0 Q241 8 32 -9 L31 16 Q90 34 90 121 L98 626 L42 616Z'))
 # Numbers, lining with a slight overshoot
 put('0',561,P('M272 -12 C111 -12 44 143 44 340 C44 551 125 698 288 698 C450 698 517 539 517 349 C517 143 438 -12 272 -12Z M290 32 C386 32 428 149 428 316 C428 528 383 654 272 654 C175 654 133 531 133 372 C133 167 178 32 290 32Z'))
 put('1',481,P('M85 568 L275 697 H303 V114 Q303 35 425 30V0H78V30 Q219 35 219 109 V585 L102 536Z'))
 put('2',536,P('M34 18 C128 147 393 383 372 522 C361 675 165 688 71 515 L42 531 C121 793 470 728 462 528 C458 390 332 295 125 74 H364 Q431 74 459 162 H485L462 0H35Z'))
 put('3',521,P('M48 554 C132 753 439 744 439 568 Q439 455 287 389 C536 398 552 121 337 22 C233 -25 40 -27 35 53 Q38 100 89 101 Q237 -20 342 79 C444 179 386 391 148 328 L140 362 C273 408 353 465 353 542 C353 673 156 666 75 535Z'))
 put('4',558,P('M35 231L366 693H409V249H522V186H409V0H326V186H35Z M112 249H326V547Z'))
 put('5',516,P('M113 686H441L423 609H153L128 421 C308 444 475 390 475 221 C475 86 359 -12 198 -12 Q29 -12 36 56Q43 98 90 102 C229 -26 389 49 389 195 C389 312 278 374 72 354Z'))
 put('6',542,P('M455 676 C277 641 171 522 139 335 C247 465 499 429 499 216 C499 72 388 -12 267 -12 C-62 -12 -38 654 449 706Z M136 275 C123 151 178 29 278 29 C451 29 453 350 282 350 Q196 350 136 275Z'))
 put('7',519,P('M61 686H485V650 Q268 244 230 2 L127 -10 Q208 253 410 608 H163 Q89 608 63 530H34Z'))
 put('8',534,P('M185 345 Q51 419 61 526 C63 745 475 760 468 538 Q469 439 334 367 Q496 288 489 169 C483 -74 44 -67 44 157 Q44 269 185 345Z M294 387 Q391 453 391 544 C390 695 129 685 138 545 Q144 461 294 387Z M225 323 Q126 253 125 160 C122 -16 412 -13 409 154 Q413 232 225 323Z'))
 put('9',542,flip(ink('6'),542,686))
 # Punctuation
 put('.',240,ball(120,48,55))
 comma=P('M51 -108 Q141 -43 134 -5 Q56 2 59 60 C63 129 179 126 176 30 Q176 -61 70 -132Z')
 put(',',232,comma)
 put(':',245,ball(122,55),ball(122,398))
 put(';',249,comma,ball(122,398))
 put('!',287,ball(142,49,54),P('M125 204 L92 642 Q89 699 143 699 Q197 699 194 642L159 204Z'))
 put('?',439,P('M185 203 Q162 294 260 421 C326 504 313 658 201 658 Q127 658 120 586 Q115 524 64 542 Q15 560 45 613 C100 736 395 735 395 551 C395 400 203 345 221 203Z'),ball(200,48,54))
 for c,w in [('-',340),('–',520),('—',972),('−',592)]:put(c,w,bar(36,w-36,265 if c!='−' else 285,48))
 put('…',720,*[move(ink('.'),i*240) for i in range(3)])
 put('·',236,ball(118,292,48))
 put('•',412,dot(206,273,112))
 for c,x in [('’',comma),('‘',flip(comma,224,-30))]:
  put(c,225,move(x,0,600))
 put('“',413,ink('‘'),move(ink('‘'),184))
 put('”',413,ink('’'),move(ink('’'),184))
 put("'",208,poly(85,483,66,701,148,701,125,483))
 put('"',388,ink("'"),move(ink("'"),173))
 put('`',291,poly(181,507,39,696,134,696,221,507))
 put('(',326,P('M290 756L308 734 C45 531 55 39 310 -179 L291 -201 C-55 31 -61 529 290 756Z'))
 put(')',326,move(ink('('),326,0,-1))
 put('[',335,rect(92,-165,160,743),rect(93,705,294,743),rect(93,-165,294,-127))
 put(']',335,move(ink('['),335,0,-1))
 put('{',377,P('M343 744V711 Q214 712 237 502 Q257 326 128 291 Q258 260 237 63 Q215 -121 343 -128 V-162 Q140 -163 162 47 Q188 272 43 272V311 Q186 316 162 498 Q138 749 343 744Z'))
 put('}',377,move(ink('{'),377,0,-1))
 put('/',357,diag(30,-123,326,737,51))
 put(chr(92),357,move(ink('/'),357,0,-1))
 put('|',260,rect(106,-160,154,750))
 put('_',531,rect(0,-137,531,-94))
 put('+',592,ink('−'),rect(271,36,321,534))
 put('=',592,move(ink('−'),0,87),move(ink('−'),0,-87))
 put('<',592,poly(56,267,56,306,513,518,513,462,136,287,513,110,513,55))
 put('>',592,move(ink('<'),592,0,-1))
 put('×',592,ink('+').transform(.707,.707,-.707,.707,288,-126))
 put('^',560,poly(52,315,255,696,305,696,510,315,450,315,280,625,112,315))
 put('~',616,P('M55 247 Q99 428 314 325 Q495 239 531 358L557 351 Q510 165 306 267 Q122 352 81 239Z'))
 put('*',441,*[poly(203,518,185,706,255,706,237,518).transform(math.cos(a),math.sin(a),-math.sin(a),math.cos(a),220-220*math.cos(a)+518*math.sin(a),518-220*math.sin(a)-518*math.cos(a)) for a in [i*math.pi/3 for i in range(6)]])
 put('#',599,diag(113,0,222,687,48),diag(359,0,468,687,48),bar(61,583,466,49),bar(18,539,218,49))
 put('%',798,move(ink('0'),22,356,.52,.49),move(ink('0'),487,-5,.52,.49),diag(160,0,644,690,56))
 put('$',557,move(ink('S'),7,46,.96,.85),diag(244,-77,314,771,41))
 put('€',640,move(ink('C'),54,0,.86,.979),bar(29,487,413,43),bar(19,449,288,43))
 put('&',735,P('M153 408 C38 563 150 699 277 699 C447 699 476 510 259 392 Q361 247 472 143 Q530 213 558 336 L463 359V385H703V360L620 332 Q566 192 506 114 Q626 24 705 56L716 31 Q597 -58 451 55 C284 -75 35 -8 35 150 Q35 266 183 362Z M231 429 C379 521 365 659 276 659 C188 659 166 548 231 429Z M209 326 C3 149 220 -43 411 88 Q277 219 209 326Z'))
 put('@',882,P('M720 26 C506 -156 49 -80 49 303 C49 539 240 716 474 716 C689 716 842 589 842 390 C842 139 552 37 520 196 C392 23 205 156 279 366 Q344 559 550 506 L619 521 L566 260 C535 112 785 157 785 387 C785 558 676 673 478 673 C275 673 112 520 112 306 C112 -22 491 -114 704 58Z M542 454 C460 525 328 403 335 252 C342 137 473 152 515 311Z'))
 put('©',812,sub(dot(406,345,358),dot(406,345,316)),move(ink('C'),213,154,.556,.55))
 for c,xx in [('→',1),('←',-1)]:
  a=poly(40,250,620,250,450,84,484,51,717,275,484,499,450,465,620,300,40,300)
  put(c,758,move(a,0 if xx==1 else 758,0,xx))
 put('°',363,sub(dot(181,553,140),dot(181,553,94)))
 put('±',592,move(ink('+'),0,100),bar(36,556,45,48))
 put('≈',616,move(ink('~'),0,93),move(ink('~'),0,-93))
 put('÷',592,ink('−'),dot(294,457,54),dot(294,112,54))
 put('↗',760,ink('→').transform(.707,.707,-.707,.707,306,-100))
 put('™',800,move(ink('T'),30,372,.47,.46),move(ink('M'),330,372,.475,.46))
 put('®',510,sub(dot(255,495,220),dot(255,495,183)),move(ink('R'),152,380,.314,.337))
 # Latin accents, centered optically on the body before slant
 def accent(mark,cx,y):
  if mark=='\u0301':a=poly(-68,0,-34,0,98,132,12,143)
  if mark=='\u0300':a=poly(68,0,34,0,-98,132,-12,143)
  if mark=='\u030c':a=poly(-149,137,-103,137,0,63,103,137,149,137,26,0,-26,0)
  if mark=='\u0302':a=flip(accent('\u030c',0,0),0,137)
  if mark=='\u0308':a=union(ball(-90,61,41),ball(90,61,41))
  if mark=='\u0303':a=move(ink('~'),-178,-146,.58,.68)
  if mark=='\u030a':a=sub(dot(0,68,81),dot(0,68,44))
  if mark=='\u0327':a=P('M-19 15H25L5 -45 Q103 -39 84 -116 Q52 -194 -81 -158 L-70 -127 Q25 -147 23 -107 Q20 -81 -39 -84Z')
  return move(a,cx,y)
 for c in 'ČĆŠŽčćšžÀÁÂÃÄÅÇÈÉÊËÌÍÎÏÑÒÓÔÕÖÙÚÛÜÝŸàáâãäåçèéêëìíîïñòóôõöùúûüýÿ':
  base,mark=unicodedata.normalize('NFD',c)
  w,p=G[base]
  if base=='i':p=down(125)
  y=759 if base.isupper() else 560
  put(c,w,p,accent(mark,w/2,(0 if mark=='\u0327' else y)))
 
 for c,base in [('Ø','O'),('ø','o')]:
  w,p=G[base];put(c,w,p,diag(.14*w,-48,.86*w,(739 if c=='Ø' else 532),48))
 put('ß',553,sub(ink('f'),rect(193,360,422,770)),P('M165 607 C225 770 486 652 287 417 C213 331 428 270 428 154 Q428 24 272 74L243 23 C384 -69 572 55 490 227 C434 331 302 338 361 410 C628 717 241 842 150 664Z'))


 return G
def build(hand):
 G=design(hand)
 G[' ']=(247,None)
 G['\u00a0']=(247,None)
 family='Fresco Mano' if hand else 'Fresco Incisa'
 tag=family.replace(' ','')
 glyphs={};mtx={};cm={}
 # upright letters reach the baseline. Mano uses a gently varied pen axis.
 def put(name,width,outline,skew=0,sx=1,dy=0,dx=0):
  pen=TTGlyphPen(None)
  if outline is not None:
   path=move(outline,dx,dy,sx,1,skew)
   path=po.simplify(path,clockwise=True)
   path.draw(Cu2QuPen(pen,0.8,reverse_direction=False))
  gg=pen.glyph()
  gg.recalcBounds(None)
  mtx[name]=(round(width),gg.xMin if gg.numberOfContours else 0)
  glyphs[name]=gg
 put('.notdef',550,sub(rect(72,0,478,700),rect(119,48,431,652)))
 for c,(width,path) in G.items():
  name=glyphname(c);cm[ord(c)]=name
  sx=1; skew=0;dx=dy=0
  if hand:
   skew=.176
   if c.isupper():sx=.94
   if c in 'ijf':dx=4
  ch=unicodedata.normalize('NFD',c)[0]
  left=right=0
  if ch in 'AVWXY' and not hand:left=right=20
  if ch in 'vwxy' and not hand:left=right=18
  if ch in 'Kra':right=8
  if ch=='j':left=8
  if ch in 'Jk':right=10
  if ch=='l':left=8
  if ch in 'kt':left+=8
  if ch in 'nmaduhkLRT' and hand:right+=14
  if ch in 'xwM' and hand:left+=8
  if c in '()[]{}':right+=14;left+=14
  if c=='_':skew=0
  put(name,sx*width+left+right,path,skew,sx,dy,dx+left)
 fb=FontBuilder(1000,isTTF=True)
 fb.setupGlyphOrder(list(glyphs));fb.setupCharacterMap(cm);fb.setupGlyf(glyphs);fb.setupHorizontalMetrics(mtx)
 fb.setupHorizontalHeader(ascent=960,descent=-260,lineGap=0,caretSlopeRise=1000,caretSlopeRun=176 if hand else 0)
 fb.setupNameTable(dict(familyName=family,styleName='Regular',fullName=family+' Regular',psName=tag+'-Regular',uniqueFontIdentifier='LF 0.91 '+tag,version='Version 0.91',designer='Living Fresco project',description='Roman lettering for Living Fresco. '+('Broad pen, unjoined.' if hand else 'Incised serif, upright.')))
 fb.setupOS2(version=4,sTypoAscender=960,sTypoDescender=-260,sTypoLineGap=0,usWinAscent=990,usWinDescent=270,sxHeight=492,sCapHeight=700,usWeightClass=400,fsSelection=192)
 fb.setupPost(underlinePosition=-102,underlineThickness=43,italicAngle=-10 if hand else 0);fb.setupMaxp()
 fb.font['head'].fontRevision=.91
 # Kerning. Optical targets with a minimum outline clearance for slanted pairs.
 import numpy as np
 from fontTools.pens.basePen import BasePen
 class Profile(BasePen):
  def __init__(self):
   super().__init__(None);self.l=np.full(260,2000.);self.r=-self.l
  def _moveTo(self,a):self.last=self.start=np.array(a)
  def _lineTo(self,a):self._qCurveToOne((self.last+np.array(a))*.5,a)
  def _qCurveToOne(self,b,c):
   t=np.linspace(0,1,1+max(4,int((abs(self.last-b).sum()+abs(np.array(b)-c).sum())/3)))[:,None]
   x,y=((1-t)**2*self.last+2*t*(1-t)*b+t*t*c).T
   self.last=np.array(c); row=((y+275)/5).astype(int)
   for off in [-2,-1,0,1,2]:
    np.minimum.at(self.l,row+off,x);np.maximum.at(self.r,row+off,x)
  def _closePath(self):self._lineTo(self.start)
 profiles={}
 for c in G:
  if c.isspace():continue
  pr=Profile();glyphs[glyphname(c)].draw(pr,fb.font['glyf'])
  profiles[c]=pr
 opt={}
 def k(left,right,value):
  for u in left:
   for v in right:opt[u,v]=value
 k('A','VYW',-91);k('A','T',-75);k('A','OGCQ',-34);k('A','vwyt',-38)
 k('VYW','A',-92);k('VYW','aeocqs',-66);k('VYW','uygi',-33);k('VYW','OQCG',-30)
 k('T','A',-68);k('T','acdeoqgrsuywvz',-64);k('T','OGCQ',-26)
 k('F','Aa',-38);k('F','eor',-26);k('P','A',-59);k('P','aeo',-35)
 k('LPFTVWY','.,',-55);k('L','TVWY',-85);k('L','QGO',-32);k('L','vwy',-31)
 k('KX','COQG',-35);k('KX','aeou',-26);k('BRDGO','A',-19);k('DO','VYX',-29)
 k('VYWT','-–—',-48);k('“‘','A',-63);k('A','”’',-59)
 k('vwy','.,',-42);k('vwy','aeoc',-16);k('oec','vwyx',-11)
 k('r','acdegoq',-17);k('r','.,',-32);k('R','VYW',-20)
 k('f','eoac',-13);k('oa','g',-4);k('7','04',-18);k('7','.,',-60)
 k('T','e',-66);k('0','7',-14);k('1','1',-13)
 kern={}
 for a,l in profiles.items():
  for b,r in profiles.items():
   if '_' in (a,b):continue
   left,right=glyphname(a),glyphname(b)
   x,y=[unicodedata.normalize('NFD',c)[0] for c in (a,b)]
   goal=opt.get((x,y),0)
   gap=mtx[left][0]+(r.l-l.r).min()
   v=int(max(goal,math.ceil(33-gap)))
   if v:kern[left,right]=v
 fea='languagesystem DFLT dflt; languagesystem latn dflt; feature kern { '+' '.join('pos %s %s %d;'%(a,b,v) for (a,b),v in kern.items())+' } kern;'
 addOpenTypeFeaturesFromString(fb.font,fea)
 table=newTable('kern');table.version=0;kt=KernTable_format_0();kt.version=0;kt.coverage=1;kt.kernTable=kern;table.kernTables=[kt];fb.font['kern']=table
 print('pairs',len(kern),max(kern.values()),min(kern.values()))


 fb.save(root/'fonts'/(tag+'.ttf'))
 fb.font.flavor='woff2';fb.save(root/'fonts'/(tag+'.woff2'))
 print(tag,len(cm))
if __name__=='__main__':
 for hand in [False,True]: build(hand)


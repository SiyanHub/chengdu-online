"""OFL Noto SC subsets shipped with viewer/fonts. Build actual stroked metal letter
profiles, not textures. All reported widths and heights describe the ink box."""
from placekit import *
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from shapely import affinity
import re
ROOT=Path('viewer/fonts')
@lru_cache(maxsize=2)
def fontmap(family):
 css=(ROOT/(family+'.css')).read_text('utf8')
 parts=re.findall(r'src:\s*url\(([^)]+)\).*?unicode-range:\s*([^;]+);',css,re.S)
 mapping={}
 for part,ranges in parts:
  for token in ranges.split(','):
   low,*high=token.strip()[2:].split('-')
   if not low:continue
   a,b=int(low,16),int(high[0],16) if high else int(low,16)
   for k in range(a,b+1):mapping[k]=part
 return mapping
@lru_cache(maxsize=23)
def get_font(file):
 return TTFont(ROOT/file,lazy=True)
class Outline(BasePen):
 def __init__(self,glyphSet):
  super().__init__(glyphSet);self.points=[];self.shapes=[];self.signs=[]
 def _moveTo(self,p):
  self.points=[p]
 def _lineTo(self,p):self.points.append(p)
 def _curveToOne(self,q,r,s):
  p=self.points[-1]
  for u in [.25,.5,.75,1]:
   t=1-u
   self.points.append(tuple(t*t*t*a+3*t*t*u*b+3*t*u*u*c+u*u*u*d for a,b,c,d in zip(p,q,r,s)))
 def _qCurveToOne(self,q,r):
  p=self.points[-1]
  for u in [.25,.5,.75,1]:
   t=1-u
   self.points.append(tuple(t*t*a+2*t*u*b+u*u*c for a,b,c in zip(p,q,r)))
 def _closePath(self):
  if len(self.points)>=3:
   poly=sh.Polygon(self.points).buffer(0)
   if poly.area>0:
    self.shapes.append(poly)
    self.signs.append(1 if sh.is_ccw(sh.LinearRing(self.points)) else -1)
  self.points=[]
 _endPath=_closePath
def nonzero(pen):
 # Variable fonts can contain overlapping contours. XOR creates holes where
 # stems meet a crossbar. Polygonize once and use the typeface's winding rule.
 if len(pen.shapes)<2:return pen.shapes[0] if pen.shapes else sh.Polygon()
 rings=sh.union_all([s.boundary for s in pen.shapes])
 cells=sh.get_parts(sh.polygonize([rings]))
 if not len(cells):return sh.Polygon()
 inside=sh.contains(np.asarray(pen.shapes),sh.point_on_surface(cells)[:,None])
 return sh.union_all(cells[inside@np.asarray(pen.signs)!=0])
@lru_cache(maxsize=300)
def character(c,style,weight):
 if c==' ':return sh.Polygon(),.335
 name=fontmap(style).get(ord(c));font=get_font(name) if name else None
 if not font or ord(c) not in font.getBestCmap():
  for path in (ROOT/'files').glob(f'noto-{style}-sc-*.woff2'):
   if ord(c) in get_font(path.relative_to(ROOT)).getBestCmap():
    font=get_font(path.relative_to(ROOT));break
  else:
   companion=Path('raw/NotoSansCJKsc-Bold.otf').resolve()
   if not companion.is_file() or ord(c) not in get_font(companion).getBestCmap():raise ValueError('missing glyph '+c)
   font=get_font(companion)
 glyphs=font.getGlyphSet(location={'wght':weight} if 'fvar' in font else None)
 glyph=glyphs[font.getBestCmap()[ord(c)]]
 pen=Outline(glyphs);glyph.draw(pen);unit=font['head'].unitsPerEm
 shape=nonzero(pen)
 g=affinity.scale(shape,1/unit,1/unit,origin=(0,0))
 return g,glyph.width/unit
@lru_cache(maxsize=100)
def lettering(text,width=None,height=1,spacing=.08,style='sans',weight=700,tol=.0032):
 x=0.;seq=[]
 for c in text:
  f,dx=character(c,style,weight)
  if not f.is_empty:seq.append(affinity.translate(f,xoff=x))
  x+=dx+spacing
 g=sh.unary_union(seq).simplify(tol)
 a,b,c,d=g.bounds
 g=affinity.translate(g,-(a+c)*.5,-(b+d)*.5)
 return sh.orient_polygons(affinity.scale(g,(width/(c-a) if width else height/(d-b)),height/(d-b),origin=(0,0)))
def letters(p,text,x,y,z,width,height,col,lit=BLANK,m=METAL,a=0,thick=.12,style='sans',weight=700,spacing=.072,floor=False,tol=.0032):
 g=lettering(text,width,height,spacing,style,weight,tol)
 co,si=cos(a),sin(a)
 def convert(u,v,w):
  if floor:return (x+u*co-si*v,y+u*si+co*v,z+w)
  return (x+u*co+w*si,y+u*si-w*co,z+v)
 p.extrude(g,0,thick,col,lit,m,fn=convert)

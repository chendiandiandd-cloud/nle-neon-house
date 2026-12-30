from functools import lru_cache
import io
import json
from PIL import Image, ImageOps, ImageFont,ImageDraw

@lru_cache(maxsize=1)
def timing(assets):
    return json.loads((assets/'plan.json').read_text(encoding='utf8'))

@lru_cache(maxsize=12)
def layer(assets,offset,count):
    with (assets/'layers.dat').open('rb') as f:
        f.seek(offset)
        return Image.open(io.BytesIO(f.read(count))).convert('RGBA')

def stamp(canvas,assets,ref):
    if ref:
        o,n,x,y=ref
        pix=layer(assets,o,n)
        canvas.paste(pix,(x,y),pix)

def title(canvas,assets,t,x,y,size,limit,color,angle=0):
    if not t.strip():return
    font=ImageFont.truetype(str(assets/'font.ttf'),size*3)
    l,b,r,h=font.getbbox(t)
    alpha=Image.new('L',(max(1,r-l),max(1,h-b)))
    ImageDraw.Draw(alpha).text((-l,-b),t,255,font=font)
    sc=min(1/3,limit/alpha.width)
    alpha=alpha.resize((max(1,round(alpha.width*sc)),max(1,round(alpha.height*sc))),Image.Resampling.LANCZOS)
    if angle:alpha=alpha.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    l=round(x-alpha.width/2);b=round(y-alpha.height/2)
    canvas.paste(color,(l,b,l+alpha.width,b+alpha.height),alpha)

_cache={}
def render(f,images,cfg,assets):
    out=Image.new('RGB',(540,960),'white')
    i=0 if f<59 else 1 if f<140 else 2
    if f<(43,124,216)[i]:
        t=min(1,f/9)
        dx=round(540*.21*(1-t*t*(3-2*t))) if i==0 else 0
        if i not in _cache:_cache[i]=ImageOps.fit(images[i],out.size)
        out.paste(_cache[i],(dx,0))
    if f<264 or cfg['words'][0]=='house':
        stamp(out,assets,timing(assets)[f]['art'])
    else:
        title(out,assets,cfg['words'][0],270,483,93,386,'#1844fd')
    return out

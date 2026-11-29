#!/usr/bin/env python3
"""Extract decoration-only 2024 Beamer assets from the four original PPTX files.

Requires python-pptx and Pillow. Run from any directory with --root REPOSITORY.
Never renders slide text: cover uses layout pictures; section/end use only
pictures and empty filled shapes; body uses the slide-7 header group/ellipse.
Original raster pictures, crop, alpha, colors and geometry come from OOXML.
Gradients are sampled from OOXML stops (including alpha). Shadows are omitted.
"""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw
from pptx import Presentation

W, H = 1920, 1080
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
VARIANTS = {'red': ('红', '901F2A', 'D9C0B4'), 'green': ('绿', '56796D', 'ABBB9A'),
            'blue': ('蓝', '515983', 'A6B1C6'), 'yellow': ('黄', '7E6F52', 'D4BB6E')}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def color(el, palette):
    tag = el.tag.split('}')[-1]
    val = el.get('val', 'FFFFFF')
    if tag == 'schemeClr':
        val = palette.get(val, 'FFFFFF')
    elif tag == 'sysClr':
        val = el.get('lastClr', 'FFFFFF')
    elif tag == 'prstClr':
        val = {'black': '000000', 'white': 'FFFFFF'}.get(val, 'FFFFFF')
    rgb = [int(val[i:i+2], 16) for i in (0, 2, 4)]
    alpha = 255
    for c in el:
        name = c.tag.split('}')[-1]; v = int(c.get('val', 100000))/100000
        if name == 'alpha': alpha = round(255*v)
        elif name == 'lumMod': rgb = [round(x*v) for x in rgb]
        elif name == 'lumOff': rgb = [min(255, round(x+255*v)) for x in rgb]
    return tuple(rgb)+(alpha,)

def fill_image(props, size, palette):
    solid = props.find(A+'solidFill')
    if solid is not None:
        return Image.new('RGBA', size, color(solid[0], palette))
    grad = props.find(A+'gradFill')
    if grad is None: return None
    stops = sorted((int(s.get('pos'))/100000, color(s[0], palette)) for s in grad.find(A+'gsLst'))
    lin = grad.find(A+'lin'); angle = int(lin.get('ang', 0))/60000 if lin is not None else 0
    # DrawingML linear gradients use the shape's normalized bounding rectangle.
    dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    lo = min(0, dx)+min(0, dy); span = abs(dx)+abs(dy)
    table=[]
    for i in range(1024):
        t=i/1023
        left=stops[0]; right=stops[-1]
        for j in range(len(stops)-1):
            if stops[j][0] <= t <= stops[j+1][0]: left,right=stops[j:j+2]; break
        if t<=stops[0][0]: rgba=stops[0][1]
        elif t>=stops[-1][0]: rgba=stops[-1][1]
        else:
            q=(t-left[0])/(right[0]-left[0]);rgba=tuple(round(a+(b-a)*q) for a,b in zip(left[1],right[1]))
        table.append(rgba)
    width,height=size
    data=[table[max(0,min(1023,round(((x/max(1,width-1)*dx+y/max(1,height-1)*dy-lo)/span)*1023)))] for y in range(height) for x in range(width)]
    im=Image.new('RGBA',size);im.putdata(data);return im

class Extractor:
    def __init__(self, prs, output, root):
        self.prs, self.output, self.root = prs, output, root
        self.sources = {}
        theme = next(rel.target_part for rel in prs.slide_masters[0].part.rels.values() if rel.reltype.endswith('/theme'))
        self.record(theme)
        from lxml import etree
        cs=etree.fromstring(theme.blob).find('.//'+A+'clrScheme')
        self.palette={c.tag.split('}')[-1]:c[0].get('lastClr',c[0].get('val')) for c in cs}
        self.palette.update(bg1=self.palette['lt1'],bg2=self.palette['lt2'],tx1=self.palette['dk1'],tx2=self.palette['dk2'])
    def record(self, part):
        self.sources[str(part.partname).lstrip('/')] = sha(part.blob)
    def draw(self, canvas, sh, transform=None):
        if sh.has_text_frame and sh.text.strip(): return
        self.record(sh.part)
        x,y,w,h=map(float,(sh.left,sh.top,sh.width,sh.height))
        if transform:
            ox,oy,sx,sy=transform;x=ox+x*sx;y=oy+y*sy;w*=sx;h*=sy
        sx=W/self.prs.slide_width;sy=H/self.prs.slide_height
        box=(round(x*sx),round(y*sy));size=(max(1,round(w*sx)),max(1,round(h*sy)))
        if sh.shape_type == 6:
            xf=sh._element.grpSpPr.xfrm
            tr=(x-int(xf.chOff.x)*w/int(xf.chExt.cx), y-int(xf.chOff.y)*h/int(xf.chExt.cy), w/int(xf.chExt.cx),h/int(xf.chExt.cy))
            for child in sh.shapes:self.draw(canvas,child,tr)
            return
        if sh.shape_type == 13:
            part=sh.part.related_part(sh._element.blipFill.blip.rEmbed);self.record(part)
            im=Image.open(io.BytesIO(part.blob)).convert('RGBA')
            iw,ih=im.size
            im=im.crop((round(sh.crop_left*iw),round(sh.crop_top*ih),round((1-sh.crop_right)*iw),round((1-sh.crop_bottom)*ih))).resize(size,Image.Resampling.LANCZOS)
            alpha=sh._element.blipFill.blip.find(A+'alphaModFix')
            if alpha is not None:
                amount=int(alpha.get('amt'))/100000;im.putalpha(im.getchannel('A').point(lambda p:round(p*amount)))
        else:
            props=sh._element.find('{*}spPr')
            if props is None:return
            im=fill_image(props,size,self.palette)
            if im is None:return
            geom=props.find(A+'prstGeom');kind=geom.get('prst') if geom is not None else 'rect'
            mask=Image.new('L',size,0);d=ImageDraw.Draw(mask);iw,ih=size
            if kind=='ellipse':d.ellipse((0,0,iw,ih),fill=255)
            elif kind=='parallelogram':
                gd=geom.find('.//'+A+'gd');adj=float(gd.get('fmla').split()[-1])/100000 if gd is not None else .25
                inset=min(iw/2,min(iw,ih)*adj);d.polygon([(inset,0),(iw,0),(iw-inset,ih),(0,ih)],fill=255)
            else:d.rectangle((0,0,iw,ih),fill=255)
            from PIL import ImageChops
            im.putalpha(ImageChops.multiply(im.getchannel('A'),mask))
        if sh.rotation:
            im=im.rotate(-sh.rotation,resample=Image.Resampling.BICUBIC,expand=True)
            box=(round(box[0]+(size[0]-im.width)/2),round(box[1]+(size[1]-im.height)/2))
        canvas.alpha_composite(im,box)
    def save(self, name, shapes, base='white', jpeg=False):
        canvas=Image.new('RGBA',(W,H),base)
        for shape in shapes:self.draw(canvas,shape)
        image=canvas.convert('RGB')
        path=self.output/name
        if jpeg:
            # Full-page photographic decoration: 1600px is above 200 dpi at the
            # 16 cm slide width, and JPEG keeps the repository small.
            image=image.resize((1600,900),Image.Resampling.LANCZOS)
            image.save(path,quality=88,optimize=True,progressive=True)
        else:
            image.save(path,optimize=True)
        return {'file':str(path.relative_to(self.root)), 'sha256':sha(path.read_bytes()),'size':list(image.size)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    args=parser.parse_args();root=args.root.resolve()
    manifest={'schema_version':1,'description':'Decoration-only 2024 PPTX assets; slide text excluded; no slide screenshots.','reference_slides':{'cover':1,'section':6,'body':7,'end':26},'renderer':{'canvas':[W,H],'dependencies':['python-pptx','Pillow'],'notes':'OOXML images, alpha/crop, filled rectangles and header vector shapes; text remains native LaTeX. Minor source shadows omitted. Body example content is excluded.'},'variants':{}}
    for key,(zh,primary,soft) in VARIANTS.items():
        paths=sorted(root.glob(f'*2024*{zh}*.pptx'))
        if len(paths)!=1:raise SystemExit(f'Expected exactly one {zh} 2024 PPTX, got {paths}')
        path=paths[0];prs=Presentation(path);out=root/'shared-assets/pptx/2024'/key;out.mkdir(parents=True,exist_ok=True)
        ex=Extractor(prs,out,root);assets=[]
        cover=prs.slides[0];assets.append(ex.save('cover.jpg',list(cover.slide_layout.shapes)+list(cover.shapes),jpeg=True))
        assets.append(ex.save('section.jpg',prs.slides[5].shapes,jpeg=True))
        body=prs.slides[6]
        header=[s for s in body.shapes if (s.top < .09*prs.slide_width and not(s.has_text_frame and s.text.strip()))]
        assets.append(ex.save('body.png',header))
        assets.append(ex.save('end.jpg',prs.slides[25].shapes,'#'+primary,jpeg=True))
        manifest['variants'][key]={'source_file':path.name,'source_sha256':sha(path.read_bytes()),'primary':primary,'soft':soft,'assets':assets,'source_parts':[{'path':p,'sha256':h} for p,h in sorted(ex.sources.items())]}
    target=root/'assets-src/pptx-2024.json';target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'Extracted {len(VARIANTS)*4} decoration assets; manifest: {target}')

if __name__=='__main__':main()

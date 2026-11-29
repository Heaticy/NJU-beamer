#!/usr/bin/env python3
"""Extract anniversary artwork; requires Pillow only, never rasterizes slide text.

Run from any directory: python scripts/extract-pptx-120.py [--source-dir DIR]
Source PPTX files are local inputs; generated runtime assets are committed.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PREFIX = '南京大学120周年校庆专属ppt模板-'
SOURCES = {
    'zhu': PREFIX + '朱紫耀金·朱.pptx',
    'zi': PREFIX + '朱紫耀金·紫.pptx',
    'tian': PREFIX + '海阔天高·天.pptx',
    'hai': PREFIX + '海阔天高·海 (1).pptx',
    'teng': PREFIX + '青藤脉脉·藤.pptx',
    'qing': PREFIX + '青藤脉脉·青.pptx',
}
# Reused images are extracted once. These are decorative pictures, not slides.
ARTWORK = [
    ('zhu', 'image4.png', 'anniversary-lockup.png', True),
    ('zhu', 'image5.png', 'ginkgo-single.png', True),
    ('zhu', 'image6.png', 'ginkgo-pair.png', True),
    ('zhu', 'image7.png', 'campus-skyline.png', True),
    ('zi', 'image9.png', 'anniversary-mark.png', True),
    ('tian', 'image2.png', 'campus-night.jpg', False),
    ('teng', 'image3.jpg', 'campus-library.jpg', False),
    ('qing', 'image5.png', 'campus-autumn-band.jpg', False),
]
# The paper-style cover needs a wide, undistorted campus strip. Crop the
# extracted photograph to the band's 7.4:1 aspect instead of stretching it.
BAND_RATIO = 7.4
BAND_SOURCE = 'campus-autumn-band.jpg'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path, default=ROOT)
    args = parser.parse_args()
    dest = ROOT / 'shared-assets/pptx/120'
    dest.mkdir(parents=True, exist_ok=True)
    sources = []
    for theme, filename in SOURCES.items():
        data = (args.source_dir / filename).read_bytes()
        sources.append({'theme': f'nju-120-{theme}', 'source': filename,
                        'sha256': hashlib.sha256(data).hexdigest()})
    assets = []
    for theme, member, filename, trim in ARTWORK:
        with zipfile.ZipFile(args.source_dir / SOURCES[theme]) as archive:
            raw = archive.read('ppt/media/' + member)
        image = Image.open(io.BytesIO(raw))
        crop = None
        if trim and image.mode == 'RGBA':
            crop = image.getchannel('A').getbbox()
            image = image.crop(crop)
        image.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
        if filename == BAND_SOURCE:
            height = round(image.width / BAND_RATIO)
            top = max(0, (image.height - height) // 2)
            image = image.crop((0, top, image.width, top + height))
        target = dest / filename
        if target.suffix == '.jpg':
            image.convert('RGB').save(target, quality=92, optimize=True)
        else:
            image.save(target, optimize=True)
        assets.append({'output': str(target.relative_to(ROOT)), 'source': SOURCES[theme],
                       'member': 'ppt/media/' + member, 'source_image_sha256': hashlib.sha256(raw).hexdigest(),
                       'alpha_crop': crop, 'pixels': list(image.size),
                       'sha256': hashlib.sha256(target.read_bytes()).hexdigest()})
    manifest = {'description': 'NJU 120 anniversary PPT artwork; source rights retained. Layouts rebuilt in TikZ; photographs remain raster images.',
                'sources': sources, 'assets': assets}
    (ROOT / 'assets-src/pptx-120.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    print(f'Extracted {len(assets)} assets from {len(sources)} source presentations.')

if __name__ == '__main__':
    main()

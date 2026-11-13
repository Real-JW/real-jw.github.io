#!/usr/bin/env python3
"""Create responsive WebP/JPEG variants of the large page images (requires Pillow).

Run after replacing assets/images/ProfilePic.png or assets/images/Banna.jpg.
The originals are kept for social previews and as download fallbacks.
"""
from pathlib import Path

from PIL import Image, ImageOps

IMAGES = Path(__file__).resolve().parents[1] / 'assets' / 'images'
VARIANTS = {
    # The profile photo renders at most 250 CSS px wide; 500 px covers 2x screens.
    'ProfilePic.png': ('profile', (250, 500)),
    # The banner spans the 1080 px content column.
    'Banna.jpg': ('banner', (720, 1080, 1620, 2160)),
}


def main():
    for source, (stem, widths) in VARIANTS.items():
        with Image.open(IMAGES / source) as original:
            image = ImageOps.exif_transpose(original)
            # Keep transparency (WebP + PNG fallback); otherwise use WebP + JPEG.
            image = image.convert('RGBA' if 'A' in image.getbands() else 'RGB')
        for width in widths:
            height = round(image.height * width / image.width)
            resized = image.resize((width, height), Image.LANCZOS)
            resized.save(IMAGES / f'{stem}-{width}.webp', 'WEBP', quality=80, method=6)
            if resized.mode == 'RGBA':
                fallback = f'{stem}-{width}.png'
                resized.save(IMAGES / fallback, 'PNG', optimize=True)
            else:
                fallback = f'{stem}-{width}.jpg'
                resized.save(IMAGES / fallback, 'JPEG', quality=82, optimize=True, progressive=True)
            print(f'Wrote {stem}-{width}.webp and {fallback} ({width}x{height})')


if __name__ == '__main__':
    main()

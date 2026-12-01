"""生成 PWA 图标组与社交分享封面。

用法：py -3 scripts/make-share-assets.py
素材来自 src/assets/p3r/favicon.ico 与 src/assets/global-bg.jpg，输出：
- src/assets/icons/icon-192.png / icon-512.png / icon-maskable-512.png
- src/assets/og-cover.jpg（1200x630）
"""
import pathlib

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'src/assets'
FAVICON = ASSETS / 'p3r/favicon.ico'
BACKGROUND = ASSETS / 'global-bg.jpg'
ICONS = ASSETS / 'icons'
COVER = ASSETS / 'og-cover.jpg'


def make_icons():
    ICONS.mkdir(parents=True, exist_ok=True)
    logo = Image.open(FAVICON).convert('RGBA')
    for name, size, ratio in [
        ('icon-192.png', 192, 0.82),
        ('icon-512.png', 512, 0.82),
        ('icon-maskable-512.png', 512, 0.66),
    ]:
        canvas = Image.new('RGBA', (size, size), (7, 13, 27, 255))
        width = round(size * ratio)
        height = round(width * logo.height / logo.width)
        mark = logo.resize((width, height), Image.LANCZOS)
        canvas.alpha_composite(mark, ((size - width) // 2, (size - height) // 2))
        canvas.convert('RGB').save(ICONS / name, 'PNG', optimize=True)
        print(f'{name}: {(ICONS / name).stat().st_size / 1024:.1f} KiB')


def make_cover():
    base = ImageOps.fit(Image.open(BACKGROUND).convert('RGB'), (1200, 630), Image.LANCZOS, centering=(0.5, 0.42))
    image = base.convert('RGBA')
    shade = Image.new('RGBA', image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(shade)
    for x in range(image.width):
        alpha = round(196 - 96 * x / image.width)
        draw.rectangle([x, 0, x, image.height], fill=(4, 9, 21, alpha))
    image = Image.alpha_composite(image, shade)
    draw = ImageDraw.Draw(image)

    draw.rectangle([72, 176, 77, 452], fill=(127, 212, 255, 255))
    title = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 92)
    sub = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 38)
    small = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 25)
    draw.text((104, 180), 'TURBO SPARK', font=title, fill=(240, 248, 255, 255))
    draw.text((106, 318), '项目档案 · 技术知识库', font=sub, fill=(127, 212, 255, 255))
    draw.text((106, 374), '游戏百科 · 电竞观察 · 生活记录', font=sub, fill=(198, 218, 241, 255))
    draw.text((106, 520), 'turbocalhj  /  XUZHOU', font=small, fill=(154, 184, 218, 255))

    image.convert('RGB').save(COVER, 'JPEG', quality=88, optimize=True)
    print(f'og-cover.jpg: {COVER.stat().st_size / 1024:.1f} KiB')


if __name__ == '__main__':
    make_icons()
    make_cover()

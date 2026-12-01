"""把 Noto Sans SC 子集拆成核心字库 + 扩展字库，减少首屏字体下载。

用法：py -3 scripts/split-font.py
- 从 dist/ 的 HTML 统计汉字频率，前 CORE_LIMIT 个进核心字库；
- 其余字形进扩展字库，并把它的 unicode-range 写入 noto-ext-range.txt；
- 两个字体合起来必须完整覆盖原子集的全部字符。
"""
import collections
import glob
import html
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / 'src/assets/fonts'
SOURCE = FONTS / 'NotoSansSC-subset.woff2'
CORE = FONTS / 'NotoSansSC-core.woff2'
EXT = FONTS / 'NotoSansSC-ext.woff2'
RANGE_FILE = FONTS / 'noto-ext-range.txt'
CORE_LIMIT = 1000


def font_chars(path):
    from fontTools.ttLib import TTFont
    font = TTFont(str(path))
    chars = set()
    for table in font['cmap'].tables:
        chars.update(table.cmap.keys())
    return chars


def build(text_file, out):
    subprocess.run([
        sys.executable, '-m', 'fontTools.subset', str(SOURCE),
        f'--text-file={text_file}', '--flavor=woff2',
        '--layout-features=*', '--no-hinting', '--desubroutinize',
        f'--output-file={out}',
    ], check=True)


def range_css(cps):
    cps = sorted(cps)
    out = []
    start = prev = cps[0]
    for cp in cps[1:]:
        if cp == prev + 1:
            prev = cp
        else:
            out.append((start, prev))
            start = prev = cp
    out.append((start, prev))
    return ', '.join(
        f'U+{a:04X}' if a == b else f'U+{a:04X}-{b:04X}' for a, b in out
    )


def main():
    if not SOURCE.exists():
        raise SystemExit(f'缺少字体源文件：{SOURCE}')

    chars = font_chars(SOURCE)
    counter = collections.Counter()
    for p in glob.glob(str(ROOT / 'dist/**/*.html'), recursive=True):
        text = pathlib.Path(p).read_text(encoding='utf-8')
        text = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', ' ', text)
        counter.update(html.unescape(text))

    # ASCII、标点与非汉字一律进核心库；汉字按使用频率取前 CORE_LIMIT 个
    core = {cp for cp in chars if not (0x3400 <= cp <= 0x9FFF)}
    han = sorted((cp for cp in chars if 0x3400 <= cp <= 0x9FFF), key=lambda cp: (-counter[chr(cp)], cp))
    core.update(han[:CORE_LIMIT])
    ext = chars - core

    core_file = ROOT / '.font-core.txt'
    ext_file = ROOT / '.font-ext.txt'
    core_file.write_text(''.join(chr(cp) for cp in sorted(core)), encoding='utf-8')
    ext_file.write_text(''.join(chr(cp) for cp in sorted(ext)), encoding='utf-8')
    try:
        build(core_file, CORE)
        build(ext_file, EXT)
    finally:
        core_file.unlink(missing_ok=True)
        ext_file.unlink(missing_ok=True)

    covered = font_chars(CORE) | font_chars(EXT)
    if covered != chars:
        raise SystemExit(f'字符覆盖不完整：缺失 {len(chars - covered)} 个')

    RANGE_FILE.write_text(range_css(ext), encoding='utf-8')
    print(
        f'核心 {CORE.stat().st_size / 1024:.1f} KiB / '
        f'扩展 {EXT.stat().st_size / 1024:.1f} KiB / '
        f'原 {SOURCE.stat().st_size / 1024:.1f} KiB；'
        f'覆盖 {len(core)} + {len(ext)} = {len(chars)} 字符'
    )


if __name__ == '__main__':
    main()

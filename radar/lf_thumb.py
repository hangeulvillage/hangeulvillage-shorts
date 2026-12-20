"""High-click long-form thumbnails (owner 2026-12-20: "썸네일은 따로 클릭률이 높고 자극적인걸로 글을 넣어서 이미지를 따로").

python3 radar/lf_thumb.py CARD OUT_DIR   -> OUT_DIR/thumb_1.jpg … one per card.packages entry (1280x720), thumb.jpg = the pick,
                                            and thumbs_sheet.jpg (all variants at feed size, to compare)
card.packages: [{"title": "...", "thumb": {"line1": "집 있으면", "line2": "기초연금 못 받는다?", "hi": "못 받는다?",
                 "badge": "모르면 손해", "number": "35만", "number_label": "월", "style": "dark|yellow|split",
                 "photo": {"shard": 4, "id": 33786} | "path/to.jpg", "foot": "2026년 기준"}}]
card.package_pick: index of the chosen package (the thumbnail-critic agent decides; all variants go to YouTube Test & Compare).
Photos: Pexels License via tools/pexels_pick.py — objects, hands, houses; never a stranger's face standing in for the persona.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from longform import F  # noqa: E402  (same Noto CJK fonts)

W, H = 1280, 720
YEL, RED, WHITE, INK = (255, 225, 64), (232, 38, 38), (255, 255, 255), (16, 14, 18)
_m = ImageDraw.Draw(Image.new('RGB', (8, 8)))


def size_for(t, maxw, start, low=56):
    s = start
    while s > low and _m.textlength(t, font=F('B', s)) > maxw: s -= 4
    return s


def photo(spec, cache='/tmp/pex/thumbs'):
    if not spec: return None
    if isinstance(spec, str): return Image.open(spec).convert('RGB')
    os.makedirs(cache, exist_ok=True); p = f'{cache}/{spec["shard"]}_{spec["id"]}.jpg'
    if not os.path.exists(p):
        import pexels_pick; pexels_pick.get(spec['shard'], spec['id'], p)
    return Image.open(p).convert('RGB')


def cover(im, w, h):
    r = max(w / im.width, h / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2; return im.crop((x, y, x + w, y + h))


def text_line(d, xy, t, size, fill, hi=None, anchor='lm', stroke=10):
    """Draw t; the part equal to hi gets a red box behind it (white text)."""
    x, y = xy; f = F('B', size)
    if hi and hi in t:
        a, b = t.split(hi, 1); xa = x + _m.textlength(a, font=f); xb = xa + _m.textlength(hi, font=f)
        d.rounded_rectangle([xa - 10, y - size * 0.62, xb + 10, y + size * 0.62], 14, fill=RED)
        d.text((x, y), a, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)
        d.text((xa, y), hi, font=f, fill=WHITE, anchor=anchor)
        d.text((xb, y), b, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)
    else:
        d.text((x, y), t, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)


def render(th):
    style = th.get('style', 'dark'); ph = photo(th.get('photo'))
    if style == 'yellow':
        im = Image.new('RGB', (W, H), YEL)
        if ph: im.paste(cover(ph, 520, H), (W - 520, 0))
        d = ImageDraw.Draw(im); tw = W - 520 - 80; fg1, fg2, st = INK, INK, 0
    elif style == 'split':
        im = cover(ph, W, H) if ph else Image.new('RGB', (W, H), (40, 44, 52))
        im = Image.blend(im, Image.new('RGB', (W, H), INK), 0.35)
        d = ImageDraw.Draw(im); d.rectangle([0, H - 330, W, H], fill=WHITE); tw = W - 120; fg1, fg2, st = INK, INK, 0
    else:  # dark: photo on the right, black fade to the left
        im = Image.new('RGB', (W, H), INK)
        if ph:
            p = cover(ph, 820, H); a = np.clip(np.linspace(0, 1.6, 820), 0, 1)[None, :] ** 1.5  # fades into the black text side
            arr = (np.asarray(p, dtype=np.float32) * (0.05 + 0.95 * a[..., None])).astype(np.uint8)
            im.paste(Image.fromarray(arr), (W - 820, 0))
        d = ImageDraw.Draw(im); tw = 820; fg1, fg2, st = WHITE, YEL, 10
    l1, l2 = th.get('line1', ''), th.get('line2', '')
    if style == 'split':
        s1 = size_for(l1, tw, 104); s2 = size_for(l2, tw, 132)
        text_line(d, (60, H - 240), l1, s1, fg1, th.get('hi'), stroke=st)
        text_line(d, (60, H - 105), l2, s2, RED if not th.get('hi') else fg2, th.get('hi'), stroke=st)
    else:
        s1 = size_for(l1, tw, 110); s2 = size_for(l2, tw, 136)
        text_line(d, (60, 300), l1, s1, fg1, th.get('hi'), stroke=st)
        text_line(d, (60, 470), l2, s2, fg2, th.get('hi'), stroke=st)
    if th.get('badge'):
        b = th['badge']; f = F('B', 46); bw = _m.textlength(b, font=f)
        d.rounded_rectangle([50, 60, 50 + bw + 56, 140], 40, fill=RED)
        d.text((78, 100), b, font=f, fill=WHITE, anchor='lm')
    if th.get('number'):
        cx, cy, r = W - 170, H - 190 if style != 'split' else 170, 140
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YEL if style != 'yellow' else RED, outline=INK, width=8)
        nc = INK if style != 'yellow' else WHITE
        if th.get('number_label'): d.text((cx, cy - 62), th['number_label'], font=F('B', 44), fill=nc, anchor='mm')
        d.text((cx, cy + 18), th['number'], font=F('B', size_for(th['number'], 230, 110, 50)), fill=nc, anchor='mm')
    foot = th.get('foot', '')
    if foot:
        if style == 'split':
            d.text((W - 40, H - 305), foot, font=F('D', 26), fill=(90, 90, 90), anchor='rm')
        else:
            d.text((60, H - 40), foot, font=F('D', 30), fill=(220, 220, 220) if style == 'dark' else INK, anchor='lm')
    return im


def main():
    card = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    pk = card.get('packages') or [{'title': card['title'], 'thumb': {'line1': card['thumb']['top'], 'line2': card['thumb']['big'],
                                                                       'foot': card['thumb'].get('sub', '')}}]
    ims = []
    for i, p in enumerate(pk):
        im = render(p['thumb']); im.save(f'{out}/thumb_{i + 1}.jpg', quality=92); ims.append(im)
    pick = card.get('package_pick', 0); ims[pick].save(f'{out}/thumb.jpg', quality=92)
    sheet = Image.new('RGB', (360 * len(ims) + 20 * (len(ims) + 1), 260), (245, 245, 245))
    for i, im in enumerate(ims):  # feed size (~360 px wide), how the thumbnail is really seen
        sheet.paste(im.resize((360, 202)), (20 + i * 380, 20))
        ImageDraw.Draw(sheet).text((20 + i * 380, 236), f'{i + 1}. ' + pk[i]['title'][:24], font=F('D', 16), fill=(30, 30, 30), anchor='lm')
    sheet.save(f'{out}/thumbs_sheet.jpg', quality=90)
    print(json.dumps({'thumbs': [f'{out}/thumb_{i + 1}.jpg' for i in range(len(ims))], 'pick': pick, 'title': pk[pick]['title']}, ensure_ascii=False))


if __name__ == '__main__':
    main()

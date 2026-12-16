"""Small motion-graphics helpers shared by the renderers (owner 2026-12-16: "작업 전반에 음성과 모션그래픽 추가").

count_up(text, p)  -> the text with its first number counted up from 0 (p = 0..1, eased). Commas and units are kept.
slide_in(base, full, p, dx=70, dy=0) -> frame where what is new in `full` (vs `base`) slides and fades in over `base`.
"""
import re
import numpy as np
from PIL import Image

NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')


def ease_out(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def count_up(text, p):
    """'최대 300만원' at p=0.5 -> '최대 263만원' (eased). Final frame (p >= 1) is the exact original text."""
    if p >= 1: return text
    m = NUM.search(text or '')
    if not m: return text
    raw = m.group(0); v = float(raw.replace(',', ''))
    cur = v * ease_out(p)
    dec = len(raw.split('.')[1]) if '.' in raw else 0
    s = f'{cur:,.{dec}f}' if ',' in raw else f'{cur:.{dec}f}'
    return text[:m.start()] + s + text[m.end():]


def slide_in(base, full, p, dx=70, dy=0, thresh=10):
    """Blend the pixels that differ between base and full in, shifted by (1-e)*(dx,dy) and faded by e."""
    e = ease_out(p)
    if e >= 1: return full
    a = np.asarray(base.convert('RGB'), dtype=np.int16); b = np.asarray(full.convert('RGB'), dtype=np.int16)
    mask = (np.abs(a - b).max(axis=2) > thresh).astype(np.uint8) * 255
    if not mask.any(): return full
    try:
        import cv2
        mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
    except ImportError:
        pass
    ox, oy = int(round((1 - e) * dx)), int(round((1 - e) * dy))
    m = np.roll(np.roll(mask, oy, axis=0), ox, axis=1).astype(np.float32) / 255 * e
    sh = np.roll(np.roll(b, oy, axis=0), ox, axis=1)
    out = a * (1 - m[..., None]) + sh * m[..., None]
    return Image.fromarray(out.astype(np.uint8), 'RGB')

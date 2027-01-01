"""Second ear for numbers (owner approved 2026-12-15, proposal 3).

The Korean ASR (sherpa) already checks every line. For lines with money, dates or phone numbers, Whisper (faster-whisper
"small", CPU) listens too, because it writes numbers as digits. A line passes the number check when every number in the
caption is among the numbers Whisper heard. Needs a numpy array (passing a file path hits an av version clash).
"""
import re
import numpy as np

_model = None
UNITS = {'억': 10 ** 8, '만': 10 ** 4, '천': 10 ** 3, '백': 100}


def _combine(pieces):
    """[(value, unit)] of one spoken/written amount -> int. 87만 5천 5백 33 -> 875533; 1억 3천만 -> 130000000."""
    total, small = 0, 0
    for v, u in pieces:
        if u in ('천만', '백만'):
            total += (small + v * UNITS[u[0]]) * UNITS['만']; small = 0
        elif u in ('억', '만'):
            total += (small + v) * UNITS[u]; small = 0
        else:
            small += v * UNITS.get(u, 1)
    return int(round(total + small))


def values(text):
    """Digit numbers in a caption or in Whisper's text, with Korean units joined:
    '34만 9,700원' -> {349700}; '87만 5천 5백 33원' -> {875533}; '1544-3388' -> {1544, 3388}; '12월 24일' -> {12, 24}."""
    text = text.replace(',', '')
    out = set()
    for run in re.finditer(r'\d+(?:\.\d+)?\s*(?:천만|백만|억|만|천|백)?(?:\s?\d+(?:\.\d+)?\s*(?:천만|백만|억|만|천|백)?)*', text):
        pieces = re.findall(r'(\d+(?:\.\d+)?)\s*(천만|백만|억|만|천|백)?', run.group(0))
        # plain numbers next to each other without units are separate ("1544 3388")
        if all(not u for _, u in pieces):
            out |= {int(round(float(v))) for v, _ in pieces}
        else:
            out.add(_combine([(float(v), u) for v, u in pieces]))
    return out


DIG = dict(zip('영일이삼사오육칠팔구', range(10)))
SMALL = {'십': 10, '백': 100, '천': 1000}
COUNTER = ('원', '개', '월', '일', '년', '세', '명', '가구', '시', '퍼센트', '프로', '분의')
NUMCH = '영일이삼사오육칠팔구십백천만억'


def _sino(word):
    """'백삼십만' -> 1300000, '십사만팔천' -> 148000, '이천이십칠' -> 2027."""
    total, part, num = 0, 0, 0
    for ch in word:
        if ch in DIG:
            num = DIG[ch]
        elif ch in SMALL:
            part += (num or 1) * SMALL[ch]; num = 0
        else:  # 만 / 억
            total += ((part + num) or 1) * (10 ** 4 if ch == '만' else 10 ** 8); part = num = 0
    return total + part + num


def spoken_values(say):
    """Numbers read out in Korean words: '백삼십만 개' -> {1300000}; '십사만 팔천 개' -> {148000}; '십이월 이십사일' -> {12, 24}.
    Lone '만' ("만 육십오 세" = full age) and particles like '이' before a space are ignored."""
    say = say.replace('가구', '가족')  # 2027-01-01: '장애인 가구만' was read as 구만 = 90,000
    toks = [(m.group(0), m.start(), m.end()) for m in re.finditer('[%s]+' % NUMCH, say)]
    merged = []
    for w, a, b in toks:  # "십사만 팔천", "일억 삼천만": a word ending in 만/억 continues across one space
        if merged and merged[-1][0][-1] in '만억' and merged[-1][0] not in ('만', '억') and say[merged[-1][2]:a] == ' ':
            merged[-1] = (merged[-1][0] + w, merged[-1][1], b)
        else:
            merged.append((w, a, b))
    out = set()
    for w, a, b in merged:
        after = say[b:b + 3]
        if w.endswith('일') and len(w) > 1 and not after.startswith(('월', '억', '만')):
            w = w[:-1]; after = '일' + after  # "이십사일" = the 24th
        if w in ('만', '억'):
            continue
        if not any(u in w for u in '십백천만억') and not after.startswith(('월', '일', '년', '개', '원', '세', '명')):
            continue  # a lone '이', '사', '오' is a word, not a number
        out.add(_sino(w))
    return out


def heard(y, sr):
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel('small', device='cpu', compute_type='int8')
    y = np.asarray(y, dtype=np.float32)
    if sr != 16000:
        idx = np.linspace(0, len(y) - 1, int(len(y) * 16000 / sr))
        y = np.interp(idx, np.arange(len(y)), y).astype(np.float32)
    segs, _ = _model.transcribe(y, language='ko', beam_size=1, vad_filter=False)
    return ''.join(s.text for s in segs).strip()


def check(caption, y, sr, say=''):
    """-> (ok, whisper_text, missing values). The numbers come from the caption's digits, else from the spoken words.
    ok is True when the line has no numbers."""
    want = values(caption) or spoken_values(say or caption)
    if not want:
        return True, '', set()
    try:
        text = heard(y, sr)
    except Exception as e:  # Whisper not installed / no model download: skip the second ear, never block a render
        return True, f'(whisper unavailable: {type(e).__name__})', set()
    missing = want - values(text)
    return not missing, text, missing

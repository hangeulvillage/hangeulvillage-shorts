"""지원금 레이더 long-form videos (16:9, 5-12 min). Owner 2026-12-15: "니가 제시해 준 롱폼에 관련된거 자동으로 올릴수 있는 구성".

Three series (see radar/README.md "Long-form"):
  changes : "2027년부터 달라지는 ○○ 지원금" (one audience per video)
  persona : "이 사람은 얼마 받을까" (one made-up household, every program it can get, added up)
  howto   : "○○ 신청 따라 하기" (drawn screens of the official site, step by step; never real screenshots of a logged-in page)

Usage:
  python3 radar/longform.py validate CARD.json
  python3 radar/longform.py make CARD.json OUT [--voice qwen-sohee] [--style paper]
OUT gets video.mp4 (1920x1080), thumb.jpg (1280x720), copy.txt (title, description with chapters, tags, pinned comment),
manifest.json ({qa_pass, issues, duration, chapters, voice_report}).
Every number on screen or in narration must come from the card's evidence quotes (same rule as the shorts).
"""
import argparse, datetime as dt, json, math, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from validate_card import num_values, squash  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, 'tools')); from motion import count_up, slide_in  # noqa: E402

W, H, SR = 1920, 1080, 44100
AF = 12; ANIM = AF / 30  # motion: frames per entrance (0.4 s at 30 fps)
KINDS = {'changes': '2027 달라지는 지원금', 'persona': '이 사람은 얼마 받을까', 'howto': '신청 따라 하기'}
STYLES = {
    'paper': dict(bg=(250, 240, 232), bg2=(242, 226, 218), fg=(36, 26, 30), sub=(110, 92, 96), card=(52, 40, 44),
                  cardfg=(255, 255, 255), cardsub=(205, 190, 194), acc=(214, 92, 30), bar=(36, 26, 30)),
    'navy': dict(bg=(12, 20, 36), bg2=(22, 36, 64), fg=(255, 255, 255), sub=(160, 172, 196), card=(30, 46, 76),
                 cardfg=(255, 255, 255), cardsub=(170, 182, 206), acc=(255, 196, 60), bar=(6, 10, 20)),
}
S = dict(STYLES['paper'])
ISSUES, NOTES = [], []


def _fonts():
    sysdir = '/usr/share/fonts/opentype/noto/'
    if os.path.exists(sysdir + 'NotoSansCJK-Black.ttc'):
        return {'B': (sysdir + 'NotoSansCJK-Black.ttc', 1), 'D': (sysdir + 'NotoSansCJK-Bold.ttc', 1), 'R': (sysdir + 'NotoSansCJK-Regular.ttc', 1)}
    d = os.path.join(HERE, 'fonts/')
    return {'B': (d + 'NotoSansCJKkr-Black.otf', 0), 'D': (d + 'NotoSansCJKkr-Bold.otf', 0), 'R': (d + 'NotoSansCJKkr-Regular.otf', 0)}
FP = _fonts(); _fc = {}
def F(w, s):
    k = (w, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(FP[w][0], int(s), index=FP[w][1])
    return _fc[k]
_m = ImageDraw.Draw(Image.new('RGB', (8, 8)))
def fit(t, w, size, maxw, minsize=None, where=''):
    minsize = minsize or int(size * 0.55); s = size
    while s > minsize and _m.textlength(t, font=F(w, s)) > maxw: s -= 2
    if _m.textlength(t, font=F(w, s)) > maxw: ISSUES.append(f'text too long ({where}): {t}')
    return s


# ---------------- validation ----------------
def all_slides(card):
    for ci, ch in enumerate(card.get('chapters', [])):
        for si, sl in enumerate(ch.get('slides', [])):
            yield ci, si, ch, sl


def screen_texts(sl):
    out = [sl.get('heading', ''), sl.get('big', ''), sl.get('sub', ''), sl.get('note', '')]
    for k in ('rows', 'steps', 'lines'):
        for r in sl.get(k, []) or []: out += [str(x) for x in r]
    if sl.get('total'): out += [str(x) for x in sl['total']]
    pc = sl.get('person') or {}
    out += [pc.get('name', ''), pc.get('who', '')] + [str(x) for f in pc.get('facts', []) for x in f]
    for k in ('left', 'right'):
        side = sl.get(k)
        if isinstance(side, dict): out += [side.get('title', '')] + [str(x) for x in side.get('items', [])]
        elif isinstance(side, str): out.append(side)  # myth slide: right = the fact
    out += [sl.get('wrong', ''), sl.get('cost', '')] + [str(x) for x in sl.get('checks', [])]
    sc = sl.get('screen') or {}
    out += [sc.get('title', ''), sc.get('button', '')] + [str(x) for f in sc.get('fields', []) for x in f]
    return [t for t in out if t]


def validate(card):
    E, Wn = [], []
    for k in ('id', 'kind', 'title', 'publish_date', 'chapters', 'source_urls', 'verified', 'evidence', 'thumb'):
        if not card.get(k): E.append(f'missing field: {k}')
    if E: return E, Wn
    if card['kind'] not in KINDS: E.append(f'kind must be one of {list(KINDS)}')
    if len(card['chapters']) < 3: E.append('at least 3 chapters (YouTube shows chapters only with 3+)')
    if not card['verified'].get('at'): E.append('verified.at missing')
    if len(card['title']) > 70: Wn.append('title longer than 70 chars: search results cut it')
    for b in ('누구나', '무조건', '100%', '전원 지급'):
        if b in card['title'] + json.dumps(card['chapters'], ensure_ascii=False): E.append(f'exaggeration word: {b}')
    # anti-fabrication: every quote must be in its saved page text, every on-screen number must be quoted
    have = set()
    for i, e in enumerate(card['evidence']):
        if not e.get('url') or not e.get('quote'): E.append(f'evidence[{i}] needs url and quote'); continue
        snap = e.get('snapshot'); path = snap if snap and os.path.isabs(snap) else os.path.join(ROOT, snap or '')
        if not snap or not os.path.exists(path): E.append(f'evidence[{i}] snapshot file missing (save the page text under radar/evidence/<id>/)')
        elif squash(e['quote']) not in squash(open(path, encoding='utf-8').read()):
            E.append(f'evidence[{i}] quote is not word for word in its snapshot')
        have.update(num_values(e['quote']))
    allow = set(num_values(' '.join(card.get('number_ok', []))))  # e.g. years, step numbers, persona's own made-up income
    nslides = 0
    for ci, si, ch, sl in all_slides(card):
        nslides += 1
        if not sl.get('say'): E.append(f'chapter {ci + 1} slide {si + 1}: no narration (say)')
        for line in sl.get('say', []):
            if re.search(r'\d', line): E.append(f'digits in narration (write numbers in Hangul): {line}')
        for t in screen_texts(sl):
            for v in num_values(t):
                if v[0] == 'n' and v[1] < 13 and not re.search(r'만|원|%|세|살|명|개월|천', t):
                    continue  # small counters: step 1, 3 things ...
                if v not in have and v not in allow:
                    E.append(f'number not in any evidence quote: {t}')
    # script guide (radar/LONGFORM_SCRIPT.md, owner 2026-12-20: "숫자 나열식의 뻔한 내용 … 더빙도 자연스럽지 않은")
    if card.get('script_v', 1) >= 2:
        chs = card['chapters']; lines = []
        for ci, ch in enumerate(chs):
            lays = [sl.get('layout', 'rows') for sl in ch['slides']]
            if 0 < ci < len(chs) - 1:
                if 'case' not in lays: E.append(f'chapter {ci + 1} ({ch["title"]}): needs a case slide (one household it follows)')
                if not ({'myth', 'compare'} & set(lays)): E.append(f'chapter {ci + 1} ({ch["title"]}): needs a myth or compare slide')
            run = 0
            for l in lays:
                run = run + 1 if l == 'rows' else 0
                if run > 2: E.append(f'chapter {ci + 1}: more than 2 rows slides in a row (a table read aloud)'); break
            for sl in ch['slides']:
                nums = sum(len(num_values(t)) for t in screen_texts(sl))
                if nums > 4: Wn.append(f'chapter {ci + 1} "{sl.get("heading", "")}": {nums} numbers on one slide (aim for ≤ 3)')
                lines += sl.get('say', [])
        if 'check' not in [sl.get('layout') for sl in chs[-1]['slides']]: E.append('last chapter needs a check slide (self-check)')
        first = ' '.join(chs[0]['slides'][0].get('say', [])[:2])
        for g in ('안녕하세요', '오늘은', '이번 영상'):
            if first.startswith(g): E.append(f'hook starts with a greeting/announcement ({g}): open with a person and the money at stake')
        for line in lines:
            n = len(line.replace(' ', ''))
            if n < 6 or re.fullmatch(r'[^.?!]*,\s*', line): E.append(f'fragment line (join it into a sentence): {line}')
            elif len(line) > 70: Wn.append(f'long line, hard to say in one breath: {line}')
            for b in ('역대 최대', '밝혔어요', '밝혔습니다', '확정됐습니다', '예정입니다', '증액', '편성', '규모로'):
                if b in line: E.append(f'press-release phrase "{b}": {line}')
            if len(re.findall(r'(?:십|백|천|만|억)', line)) > 6: Wn.append(f'many numbers in one line: {line}')
        since = 0
        for line in lines:
            since = 0 if '?' in line else since + 1
            if since > 10: Wn.append('10+ lines without a question to the viewer'); break
        rE, rW = repeats(lines); Wn += rW
        (E if card['publish_date'] >= REPEAT_FROM else Wn).extend(rE)
        rv = card.get('review') or {}
        if not (rv.get('facts', {}).get('pass') and rv.get('critic', {}).get('pass')):
            E.append('review not passed: run the fact-checker and viewer-critic agents (LONGFORM_SCRIPT.md) and save card.review')
    nlines = sum(len(sl.get('say', [])) for _, _, _, sl in all_slides(card))
    if nslides < 8 or nlines < 50: Wn.append(f'{nslides} slides / {nlines} lines: long-form needs ~50+ lines for 5 minutes')
    seen = []
    for e in E:
        if e not in seen: seen.append(e)
    return seen, Wn


# ---------------- repetition (owner 2027-01-01: "같은 말을 반복한다던지") ----------------
REPEAT_FROM = '2027-01-01'  # older cards are already public


def repeats(lines):
    """-> (errors, warnings). The same amount (rounded ones within 2 %: 약 칠십만 / 약 칠십일만) in 3+ lines, a persona named in too many lines,
    a word in over a fifth of the lines, and two lines that share most of their words (the same point said again)."""
    from num_check import spoken_values
    E, Wn = [], []
    amt = []  # [value, [lines]]
    for l in lines:
        for v in sorted(x for x in spoken_values(l) if x >= 10000):
            tol = 0.02 if re.search('약 |넘게|정도', l) else 0
            g = next((g for g in amt if abs(g[0] - v) <= g[0] * tol), None)
            if g is None: amt.append([v, [l]])
            elif g[1][-1] != l: g[1].append(l)
    for v, ls in amt:
        if len(ls) > 2: E.append(f'amount {v:,} said in {len(ls)} lines (max 2): ' + ' / '.join(ls))
    names = Counter(n for l in lines for n in set(re.findall(r'(?<![가-힣])[가-힣]{1,3} (?:씨|할머니|할아버지)', l)))
    for n, c in names.items():
        if c > 6: E.append(f'"{n}" named in {c} lines (max 6): leave the subject out, as people do')
    stems = [{w[:3] for w in re.findall(r'[가-힣]{2,}', l)} for l in lines]
    for w, c in Counter(w for st in stems for w in st).items():
        if c > max(5, len(lines) * 0.2): Wn.append(f'word "{w}…" in {c} of {len(lines)} lines')
    for i in range(len(lines)):
        for j in range(i + 1, len(lines)):
            a, b = stems[i], stems[j]
            if min(len(a), len(b)) >= 4 and len(a & b) / min(len(a), len(b)) >= 0.5:
                Wn.append(f'same point twice? "{lines[i]}" / "{lines[j]}"')
    return E, Wn


# ---------------- voice ----------------
def make_voice(card, voice, work):
    from make import hangulize, lcs_ratio
    import sherpa_onnx
    a = os.path.join(HERE, 'asr', 'sherpa-onnx-zipformer-korean-2024-06-24/')
    rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=a + 'encoder-epoch-99-avg-1.int8.onnx', decoder=a + 'decoder-epoch-99-avg-1.onnx',
                                                        joiner=a + 'joiner-epoch-99-avg-1.int8.onnx', tokens=a + 'tokens.txt', num_threads=2)
    def hear(y):
        s = rec.create_stream(); s.accept_waveform(SR, y.astype(np.float32)); rec.decode_stream(s); return s.result.text.strip()
    qv = None
    if voice.startswith('qwen'):
        try:
            import qwen_voice as qv; qv._model('base' if 'male' in voice else 'custom')
        except Exception as e:
            NOTES.append(f'Qwen voice unavailable ({e}); supertonic M4 used'); qv = None
    if not qv:
        from supertonic import TTS
        tts = TTS(model='supertonic-3'); st = tts.get_voice_style('M4')
    import num_check as nc  # Whisper second ear for numbers (owner approved 2026-12-15)
    mode = card.get('voice_mode', 'line')  # 'slide' (2026-12-20): one take per group of lines -> natural flow between sentences
    instr = card.get('voice_instruct', INSTRUCT) if mode == 'slide' else None  # owner picked sample B (no instruct)
    def take(line):
        if qv:
            return qv.synth(line, voice, tempo=LF_TEMPO if mode == 'slide' else 1.05, instruct=instr, natural=True)
        w, _ = tts.synthesize(line, voice_style=st, lang='ko', speed=1.0, total_steps=32)
        return np.asarray(w, dtype=np.float32).squeeze()
    report = []; n = 0
    for ci, si, ch, sl in all_slides(card):
        sl['wavs'] = []
        pieces = {}
        if mode == 'slide' and qv:  # say up to 3 lines in one breath group, then cut at the quiet spot nearest each line end
            say = sl['say']
            for g0 in range(0, len(say), 3):
                grp = say[g0:g0 + 3]; tgt = hangulize(' '.join(grp)); best = None
                import hashlib
                key = hashlib.sha1(f"{' '.join(grp)}|{voice}|{LF_TEMPO}|{instr}|natural2".encode()).hexdigest()[:16]
                cp = os.path.join(VCACHE, key + '.wav'); retake = [r for r in os.environ.get('LF_RETAKE', '').split('|') if r]
                if os.path.exists(cp) and not any(r in ' '.join(grp) for r in retake):
                    best = (1.0, sf.read(cp)[0].astype(np.float32))  # same words, same voice settings: reuse the take
                for _ in range(0 if best else 3):  # best of up to 3 takes (2027-01-01: 0.88 let "재산이" through as "재선이")
                    y = take(' '.join(grp))
                    if not len(y) or np.abs(y).max() < 0.01: continue
                    sim = lcs_ratio(tgt, hangulize(hear(y)))
                    if best is None or sim > best[0]: best = (sim, y)
                    if sim >= 0.95: break
                if best and best[0] >= 0.8:
                    os.makedirs(VCACHE, exist_ok=True); sf.write(cp, best[1], SR)
                    for k, piece in enumerate(split_lines(best[1], grp)): pieces[g0 + k] = piece
        for li, line in enumerate(sl['say']):
            target = hangulize(line); best = None
            if li in pieces:
                y = pieces[li]; heard = hear(y); best = (lcs_ratio(target, hangulize(heard)), y, heard)
                if best[0] < 0.8: best = None  # a bad cut or a misread: fall back to a take of this line alone
                elif nc.spoken_values(line) and not nc.check('', y, SR, say=line)[0] and best[0] < 0.98:
                    best = None  # a number the second ear did not hear right (2026-12-20: 349,700 heard as 33만): retake the line alone
            for _ in range(0 if best else 2):
                y = take(line)
                if not len(y) or np.abs(y).max() < 0.01: continue
                heard = hear(y); sim = lcs_ratio(target, hangulize(heard))
                if best is None or sim > best[0]: best = (sim, y, heard)
                if sim >= 0.85: break
            if best is None: sys.exit(f'TTS produced only silence: {line}')
            if mode == 'slide':  # pace check: under ~5.5 syllables/s sounds slow (owner 2026-12-20)
                rate = len(re.findall(r'[가-힣]', line)) / max(0.1, len(best[1]) / SR)
                if rate < 4.8: NOTES.append(f'slow line ({rate:.1f} syll/s): {line}')
            sim, y, heard = best
            num = {}
            if nc.spoken_values(line):
                ok, wt, miss = nc.check('', y, SR, say=line)
                if not ok and sim < 0.85:  # both ears unsure about a number line: one more take
                    y2 = take(line); h2 = hear(y2); s2 = lcs_ratio(target, hangulize(h2)); ok2, wt2, miss2 = nc.check('', y2, SR, say=line)
                    if ok2 or s2 > sim: y, heard, sim, ok, wt, miss = y2, h2, s2, ok2, wt2, miss2
                num = {'whisper': wt, 'numbers_ok': ok}
                if not ok:  # Korean ASR fine but Whisper not: Whisper often mishears (339,700 for 349,700), so a note only
                    (ISSUES if sim < 0.85 else NOTES).append(f'number check: said "{line}" whisper heard "{wt}" (missing {sorted(miss)})')
            p = f'{work}/v{n:03d}.wav'; n += 1
            sf.write(p, y / max(1e-6, np.abs(y).max()) * 0.85, SR)
            sl['wavs'].append((p, len(y) / SR))
            report.append({'line': line, 'heard': heard, 'sim': round(sim, 2), **num})
            if sim < 0.75: ISSUES.append(f'voice check weak: said "{line}" heard "{heard}"')
    return report


INSTRUCT = None  # owner 2026-12-20 chose sample B (grouped lines, no instruct) over C (instruct); set card.voice_instruct to try one
VCACHE = os.environ.get('LF_VCACHE', '/tmp/lf_voice_cache')  # reuse group takes across re-renders (edits re-voice only what changed)
# owner 2026-12-20 "좀 느려서 지루한 느낌" -> 1.25; owner 2027-01-01 "발음이 눌리는거" -> 1.2 with rubberband and longer pauses.
# Measured on 4 real takes: words faster than 9.5 syllables/s 14 -> 5-7 of ~70, total length +10 %.
LF_TEMPO = 1.2


def split_lines(y, lines, win=0.7):
    """Cut one take of several lines into one piece per line: expected cut = share of characters, moved to the quietest
    20 ms frame within +-win s."""
    if len(lines) == 1: return [y]
    hop = int(SR * 0.02); e = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
    w = [max(1, len(l.replace(' ', ''))) for l in lines]; tot = sum(w); cuts = []; acc = 0
    for k in range(len(lines) - 1):
        acc += w[k]; c = int(len(e) * acc / tot); r = int(win / 0.02)
        lo, hi = max(1, c - r), min(len(e) - 1, c + r)
        if cuts: lo = max(lo, cuts[-1] + 5)
        cuts.append(lo + int(np.argmin(e[lo:hi])) if hi > lo else c)
    b = [0] + [max(0, c * hop - int(0.04 * SR)) for c in cuts] + [len(y)]  # cut a little early, never into the next word
    out = []
    for i in range(len(lines)):
        seg = y[b[i]:b[i + 1]]; idx = np.where(np.abs(seg) > 0.01)[0]
        if len(idx): seg = seg[max(0, idx[0] - 2200): idx[-1] + 2000]  # 50 ms lead: first syllables were clipped (QA 2026-12-20)
        out.append(seg.astype(np.float32))
    return out


_D = {'일': 1, '이': 2, '삼': 3, '사': 4, '오': 5, '육': 6, '칠': 7, '팔': 8, '구': 9}
_NUMRE = re.compile(r'((?:[일이삼사오육칠팔구십백천]+만\s?)?[일이삼사오육칠팔구십백천]+|[일이삼사오육칠팔구십백천]+만)(\s?)(년|원|세|일|개월|명|분|시간|퍼센트)')


def _sino(t):
    t = t.replace(' ', ''); total = 0
    if '만' in t:
        a, t = t.split('만', 1); total += (_sino(a) if a else 1) * 10000
    n = 0; cur = 0
    for ch in t:
        if ch in _D: cur = _D[ch]
        else:
            n += (cur or 1) * {'십': 10, '백': 100, '천': 1000}[ch]; cur = 0
    return total + n + cur


def _fmt(v, unit):
    if unit == '원' and v >= 10000:
        man, rest = divmod(v, 10000)
        if rest == 0: return f'{man:,}만 원'
        if rest % 1000 == 0: return f'{man:,}만 {rest // 1000}천 원'
        return f'{man:,}만 {rest:,}원'
    return f'{v}{"%" if unit == "퍼센트" else unit}'


def to_digits(line):
    """Subtitles: '이천이십육 년 … 삼십오만 원 … 만 육십오 세' -> '2026년 … 35만 원 … 만 65세'. Only numbers followed by a unit,
    so words like 이거, 사시면, 일단 stay as they are (owner-side QA 2026-12-20: digits read faster and match the screen)."""
    return _NUMRE.sub(lambda m: _fmt(_sino(m.group(1)), m.group(3)), line)


# ---------------- drawing ----------------
_BG = {}


def bg():
    if id(S) in _BG: return _BG[id(S)].copy()
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(S['bg']); b = np.array(S['bg2'])
    arr = (a + (b - a) * y).repeat(W, axis=1).astype(np.uint8)
    im = Image.fromarray(arr, 'RGB'); d = ImageDraw.Draw(im)
    for gy in range(40, H, 56):
        for gx in range(40, W, 56): d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=tuple(max(0, c - 14) for c in S['bg']))
    _BG[id(S)] = im
    return im.copy()


def chrome(im, card, ci):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 96], fill=S['bar'])
    d.text((48, 48), '지원금 레이더', font=F('B', 38), fill=S['acc'], anchor='lm')
    chs = card['chapters']; x = 360; gap = 10; wseg = (W - x - 48 - gap * (len(chs) - 1)) / len(chs)
    for k, ch in enumerate(chs):
        col = S['acc'] if k == ci else ((90, 80, 84) if S is not STYLES['navy'] else (60, 76, 110))
        d.rounded_rectangle([x, 40, x + wseg, 56], 8, fill=col)
        if k == ci:
            t = f'{k + 1}. {ch["title"]}'
            d.text((x + wseg / 2, 78), t, font=F('D', fit(t, 'D', 22, wseg + 120, 16)), fill=(255, 255, 255), anchor='mm')
        x += wseg + gap
    src = '출처: ' + card.get('source', '')
    d.text((W - 48, H - 26), src, font=F('R', fit(src, 'R', 22, 1200, 14, 'source')), fill=S['sub'], anchor='rm')


def heading(d, t, y=170):
    d.text((W / 2, y), t, font=F('B', fit(t, 'B', 72, W - 200, 44, 'heading')), fill=S['fg'], anchor='mm')


def row_box(im, box, k, v, sub=None, hi=False):
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 26, fill=S['card'])
    d.rounded_rectangle([x0, y0, x0 + 300, y1], 26, fill=S['acc'] if hi or True else S['card'])
    d.text((x0 + 150, (y0 + y1) / 2), k, font=F('B', fit(k, 'B', 46, 260, 28, 'row key')), fill=(255, 255, 255), anchor='mm')
    vy = (y0 + y1) / 2 - (18 if sub else 0)
    d.text((x0 + 340, vy), v, font=F('B', fit(v, 'B', 50, x1 - x0 - 380, 28, 'row value')), fill=S['cardfg'], anchor='lm')
    if sub: d.text((x0 + 340, vy + 46), sub, font=F('D', fit(sub, 'D', 30, x1 - x0 - 380, 20, 'row sub')), fill=S['cardsub'], anchor='lm')


def draw_slide(card, ci, sl, reveal, count=1.0):
    im = bg(); chrome(im, card, ci); d = ImageDraw.Draw(im)
    L = sl.get('layout', 'rows')
    if reveal <= 0 and L in ('title', 'big'): return im
    if L == 'title':
        d.text((W / 2, 400), sl['heading'], font=F('B', fit(sl['heading'], 'B', 110, W - 200, 60, 'title')), fill=S['fg'], anchor='mm')
        if sl.get('sub'): d.text((W / 2, 540), sl['sub'], font=F('D', fit(sl['sub'], 'D', 56, W - 260, 34, 'title sub')), fill=S['acc'], anchor='mm')
    elif L == 'big' and sl.get('photo'):  # a real photo behind the key moment (2027-01-01): dark scrim, light text
        ph = Image.open(sl['photo']).convert('RGB'); k = max(W / ph.width, (H - 96) / ph.height)
        ph = ph.resize((math.ceil(ph.width * k), math.ceil(ph.height * k))); x = (ph.width - W) // 2; y = (ph.height - H + 96) // 2
        im.paste(ph.crop((x, y, x + W, y + H - 96)).point(lambda v: int(v * 0.38)), (0, 96)); d = ImageDraw.Draw(im)
        d.text((W / 2, 230), sl['heading'], font=F('B', fit(sl['heading'], 'B', 84, W - 200, 44, 'heading')), fill=(255, 255, 255), anchor='mm')
        d.text((W / 2, 480), count_up(sl['big'], count), font=F('B', fit(sl['big'], 'B', 200, W - 220, 80, 'big')), fill=(255, 214, 64), anchor='mm')
        if sl.get('sub'): d.text((W / 2, 660), sl['sub'], font=F('D', fit(sl['sub'], 'D', 54, W - 260, 32, 'big sub')), fill=(255, 255, 255), anchor='mm')
    elif L == 'big':
        heading(d, sl['heading'])
        big = count_up(sl['big'], count)  # motion: the big number counts up on its first line
        d.text((W / 2, 470), big, font=F('B', fit(sl['big'], 'B', 170, W - 220, 80, 'big')), fill=S['acc'], anchor='mm')
        if sl.get('sub'): d.text((W / 2, 640), sl['sub'], font=F('D', fit(sl['sub'], 'D', 54, W - 260, 32, 'big sub')), fill=S['fg'], anchor='mm')
    elif L in ('rows', 'calc'):
        heading(d, sl['heading'])
        items = sl.get('rows') or sl.get('lines') or []
        n = len(items); gap = min(130, 640 / max(n, 1)); h = min(108, gap - 18); y = 270
        for i, it in enumerate(items[:reveal]):
            row_box(im, [180, y + i * gap, W - 180, y + i * gap + h], it[0], it[1], it[2] if len(it) > 2 else None)
        if L == 'calc' and sl.get('total') and reveal >= n:
            ty = y + n * gap + 10; d = ImageDraw.Draw(im)
            d.rounded_rectangle([180, ty, W - 180, ty + 120], 26, outline=S['acc'], width=6, fill=S['bg'])
            d.text((240, ty + 60), sl['total'][0], font=F('B', 54), fill=S['fg'], anchor='lm')
            d.text((W - 240, ty + 60), sl['total'][1], font=F('B', fit(sl['total'][1], 'B', 66, 1000, 40, 'total')), fill=S['acc'], anchor='rm')
    elif L == 'steps':
        heading(d, sl['heading'])
        st = sl['steps']; n = len(st); gap = min(150, 640 / max(n, 1)); h = min(120, gap - 26); y = 270
        for i, s in enumerate(st[:reveal]):
            yy = y + i * gap
            d.rounded_rectangle([180, yy, W - 180, yy + h], 26, fill=S['card'])
            d.ellipse([210, yy + h / 2 - 40, 290, yy + h / 2 + 40], fill=S['acc'])
            d.text((250, yy + h / 2), str(i + 1), font=F('B', 50), fill=(255, 255, 255), anchor='mm')
            d.text((330, yy + h / 2 - (20 if len(s) > 1 else 0)), s[0], font=F('B', fit(s[0], 'B', 48, W - 560, 28, 'step')), fill=S['cardfg'], anchor='lm')
            if len(s) > 1: d.text((330, yy + h / 2 + 28), s[1], font=F('D', fit(s[1], 'D', 30, W - 560, 20, 'step sub')), fill=S['cardsub'], anchor='lm')
    elif L == 'screen':
        heading(d, sl['heading'], y=150)
        sc = sl['screen']; x0, y0, x1, y1 = 360, 230, W - 360, 900
        d.rounded_rectangle([x0, y0, x1, y1], 28, fill=(255, 255, 255), outline=(200, 200, 205), width=3)
        d.rounded_rectangle([x0, y0, x1, y0 + 80], 28, fill=(40, 96, 200)); d.rectangle([x0, y0 + 50, x1, y0 + 80], fill=(40, 96, 200))
        d.text((x0 + 40, y0 + 40), sc['title'], font=F('B', 36), fill=(255, 255, 255), anchor='lm')
        d.text((x1 - 30, y0 + 40), '그림 예시', font=F('D', 24), fill=(220, 230, 255), anchor='rm')
        fy = y0 + 120
        for i, f in enumerate(sc.get('fields', [])[:reveal]):
            d.text((x0 + 50, fy + 30), f[0], font=F('D', 32), fill=(70, 70, 80), anchor='lm')
            d.rounded_rectangle([x0 + 420, fy, x1 - 50, fy + 60], 12, outline=(180, 180, 190), width=2)
            d.text((x0 + 440, fy + 30), f[1], font=F('D', fit(f[1], 'D', 30, x1 - x0 - 520, 20, 'field')), fill=(30, 30, 40), anchor='lm')
            fy += 90
        if sc.get('button') and reveal >= len(sc.get('fields', [])):
            d.rounded_rectangle([W / 2 - 180, y1 - 110, W / 2 + 180, y1 - 40], 20, fill=S['acc'])
            d.text((W / 2, y1 - 75), sc['button'], font=F('B', 36), fill=(255, 255, 255), anchor='mm')
        if sl.get('note'): d.text((W / 2, 950), sl['note'], font=F('D', fit(sl['note'], 'D', 34, W - 300, 22, 'note')), fill=S['sub'], anchor='mm')
    elif L == 'case':  # a made-up household the chapter follows (2026-12-20 script guide)
        pc = sl['person']; heading(d, sl.get('heading', '이런 분이라면'))
        d.rounded_rectangle([180, 260, 620, 900], 36, fill=S['card'])
        d.ellipse([300, 320, 500, 520], fill=S['acc'])
        d.ellipse([360, 350, 440, 430], fill=(255, 255, 255)); d.pieslice([330, 430, 470, 560], 180, 360, fill=(255, 255, 255))
        d.text((400, 600), pc['name'], font=F('B', fit(pc['name'], 'B', 54, 400, 30, 'case name')), fill=S['cardfg'], anchor='mm')
        if pc.get('who'): d.text((400, 670), pc['who'], font=F('D', fit(pc['who'], 'D', 34, 400, 22, 'case who')), fill=S['cardsub'], anchor='mm')
        d.text((400, 860), '예시 인물', font=F('D', 26), fill=S['cardsub'], anchor='mm')
        facts = pc.get('facts', []); y = 280
        for i, f in enumerate(facts[:reveal]):
            row_box(im, [680, y + i * 130, W - 180, y + i * 130 + 108], f[0], f[1], f[2] if len(f) > 2 else None)
    elif L == 'compare':  # two columns: 받는 분 / 못 받는 분, before / after
        heading(d, sl['heading'])
        for k, side in enumerate(('left', 'right')):
            if reveal < k + 1: break
            sd = sl[side]; x0 = 180 if k == 0 else W / 2 + 30; x1 = W / 2 - 30 if k == 0 else W - 180
            good = sd.get('tone', 'good' if k == 1 else 'bad') == 'good'
            col = S['acc'] if good else (120, 112, 116)
            its = sd.get('items', [])[:4]; bh = 100 + 120 * len(its) + 40; o = max(0, (620 - bh) / 2)
            y1 = 280 + o + bh
            d.rounded_rectangle([x0, 280 + o, x1, y1], 32, fill=S['card'])
            d.rounded_rectangle([x0, 280 + o, x1, 380 + o], 32, fill=col); d.rectangle([x0, 350 + o, x1, 380 + o], fill=col)
            d.text(((x0 + x1) / 2, 330 + o), sd['title'], font=F('B', fit(sd['title'], 'B', 52, x1 - x0 - 60, 30, 'compare title')), fill=(255, 255, 255), anchor='mm')
            for j, it in enumerate(its):
                yy = 440 + o + j * 120; big = j == len(its) - 1  # the last item is the point: larger, accent colour
                d.text(((x0 + x1) / 2, yy), it, font=F('B', fit(it, 'B', 66 if big else 44, x1 - x0 - 80, 26, 'compare item')),
                       fill=S['acc'] if big and good else S['cardfg'], anchor='mm')
    elif L == 'myth':  # 오해 → 사실, and what the mistake costs
        heading(d, sl.get('heading', '이렇게 생각하면 손해예요'))
        d.rounded_rectangle([180, 270, W - 180, 470], 30, fill=(120, 112, 116))
        d.line([222, 342, 278, 398], fill=(255, 255, 255), width=12); d.line([222, 398, 278, 342], fill=(255, 255, 255), width=12)
        d.text((330, 370), sl['wrong'], font=F('B', fit(sl['wrong'], 'B', 52, W - 600, 30, 'myth wrong')), fill=(255, 255, 255), anchor='lm')
        if reveal >= 2:
            d.rounded_rectangle([180, 510, W - 180, 710], 30, fill=S['acc'])
            d.text((250, 610), '✓', font=F('B', 90), fill=(255, 255, 255), anchor='mm')
            d.text((330, 610), sl['right'], font=F('B', fit(sl['right'], 'B', 52, W - 600, 30, 'myth right')), fill=(255, 255, 255), anchor='lm')
            if sl.get('cost'): d.text((W / 2, 790), sl['cost'], font=F('B', fit(sl['cost'], 'B', 50, W - 300, 30, 'myth cost')), fill=S['acc'], anchor='mm')
    elif L == 'check':  # self-check the viewer answers for themself
        heading(d, sl.get('heading', '나도 해당될까? 체크해 보세요'))
        ck = sl['checks']; n = len(ck); gap = min(120, 620 / max(n, 1)); y = 270
        for i, c in enumerate(ck[:reveal]):
            yy = y + i * gap
            d.rounded_rectangle([260, yy, W - 260, yy + gap - 20], 24, fill=S['card'])
            d.rounded_rectangle([290, yy + (gap - 20) / 2 - 30, 350, yy + (gap - 20) / 2 + 30], 10, outline=S['acc'], width=6)
            d.text((320, yy + (gap - 20) / 2), '✓', font=F('B', 46), fill=S['acc'], anchor='mm')
            d.text((390, yy + (gap - 20) / 2), c, font=F('B', fit(c, 'B', 44, W - 720, 26, 'check')), fill=S['cardfg'], anchor='lm')
    return im


def caption(im, text):
    d = ImageDraw.Draw(im); s = fit(text, 'B', 46, W - 260, 30, 'caption'); tw = d.textlength(text, font=F('B', s))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([W / 2 - tw / 2 - 34, 960 - 44, W / 2 + tw / 2 + 34, 960 + 40], 18, fill=(0, 0, 0, 190))
    im = Image.alpha_composite(im.convert('RGBA'), lay); ImageDraw.Draw(im).text((W / 2, 958), text, font=F('B', s), fill=(255, 255, 255), anchor='mm')
    return im.convert('RGB')


def chunks(text, maxlen=26):
    """Subtitles cut by meaning (owner-shared editing tips 2026-12-15): split at commas/endings, never mid-word,
    each chunk <= maxlen chars where possible."""
    text = text.strip()
    if len(text) <= maxlen: return [text]
    parts = [p.strip() for p in re.split(r'(?<=[,.?!])\s+', text) if p.strip()]
    out = []
    for p in parts:
        while len(p) > maxlen:
            cut = p.rfind(' ', 0, maxlen + 1)
            if cut < maxlen * 0.4: cut = p.find(' ', maxlen // 2)
            if cut <= 0: break
            out.append(p[:cut].strip()); p = p[cut:].strip()
        if p: out.append(p)
    merged = []
    for c in out:  # glue tiny tails back
        if merged and len(c) <= 6 and len(merged[-1]) + len(c) + 1 <= maxlen + 6: merged[-1] += ' ' + c
        else: merged.append(c)
    return merged


def make_thumb(card, path):
    th = card['thumb']; im = Image.new('RGB', (1280, 720), S['bg']); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1280, 150], fill=S['acc'])
    d.text((640, 75), th['top'], font=F('B', fit(th['top'], 'B', 70, 1200, 40, 'thumb top')), fill=(255, 255, 255), anchor='mm')
    d.text((640, 360), th['big'], font=F('B', fit(th['big'], 'B', 150, 1200, 70, 'thumb big')), fill=S['fg'], anchor='mm')
    if th.get('sub'): d.text((640, 560), th['sub'], font=F('B', fit(th['sub'], 'B', 70, 1180, 40, 'thumb sub')), fill=S['acc'], anchor='mm')
    d.text((1240, 690), '지원금 레이더', font=F('B', 32), fill=S['sub'], anchor='rm')
    im.save(path, quality=92)


def ts(sec):
    sec = int(round(sec)); return f'{sec // 60}:{sec % 60:02d}'


def make_copy(card, chapters, blog_url=''):
    desc = [card.get('summary', card['title']), '']
    desc += ['⏱ 챕터'] + [f'{ts(t)} {name}' for t, name in chapters] + ['']
    if blog_url: desc += [f'📝 글로 다시 보기: {blog_url}', '']
    desc += ['📚 출처'] + [f'· {u}' for u in card['source_urls']] + ['']
    desc += [f'※ {card["verified"]["at"]} 기준 공식 공고로 확인한 내용이에요. 조건과 일정은 바뀔 수 있으니 신청 전 공고 원문을 꼭 확인하세요.',
             '※ AI 음성(합성)으로 읽었어요. 실제 인물이 아닙니다.',
             '🔔 구독하면 새 지원금과 마감 소식을 먼저 알려드려요. 도움이 됐다면 좋아요도 눌러 주세요!', '',
             ' '.join(card.get('hashtags', ['#지원금', '#정부지원금', '#지원금레이더']))]
    pin = card.get('pinned') or '💬 댓글에 "나이 + 사는 지역"을 남기시면 받을 수 있는 지원금을 찾아 답글로 알려드려요.'
    return '\n'.join(['[YouTube 제목]', card['title'], '', '[YouTube 설명]'] + desc + ['', '[태그]', ', '.join(card.get('tags', [])), '', '[고정 댓글]', pin, ''])


def mix_audio(voice, whooshes, work, seed):
    """Bright music bed under the voice (ducked), one soft whoosh per chapter change: about 1-2 effects a minute, as the shared
    editing tips advise (more only in intro/outro). Synthesized here, no third-party audio."""
    import hashlib
    N = len(voice); rng = np.random.default_rng(int(hashlib.md5(seed.encode()).hexdigest()[:6], 16))
    t = np.arange(N) / SR
    from lf_music import bright_bed  # bright major-key bed (owner 2026-12-15: old pad too gloomy)
    music = bright_bed(N, SR, int(hashlib.md5(seed.encode()).hexdigest()[:6], 16), os.environ.get('LF_MUSIC', 'pluck'))
    sfx = np.zeros(N, np.float32)
    for w in whooshes:
        L = int(0.4 * SR); n = np.convolve(rng.standard_normal(L), np.ones(60) / 60, 'same')
        y = (0.35 * np.sin(np.linspace(0, np.pi, L)) ** 2 * n).astype(np.float32)
        i = max(0, int((w - 0.25) * SR)); j = min(N, i + L); sfx[i:j] += y[: j - i]
    duck = np.convolve(np.abs(voice) > 0.02, np.ones(int(0.3 * SR)) / int(0.3 * SR), 'same')
    mix = voice + music * (1 - 0.6 * np.clip(duck, 0, 1)) + sfx
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.92
    sf.write(f'{work}/mix.wav', mix.astype(np.float32), SR)


def build(card, out, voice):
    os.makedirs(out, exist_ok=True); work = os.path.join(out, 'work'); os.makedirs(work, exist_ok=True)
    report = make_voice(card, voice, work)
    segs, audio, chapters, t, whooshes, lines = [], [], [], 0.0, [], []
    gap = np.zeros(int(SR * 0.35), dtype=np.float32)
    k = 0
    for ci, ch in enumerate(card['chapters']):
        chapters.append((t, ch['title']))
        for sl in ch['slides']:
            n_items = len(sl.get('rows') or sl.get('lines') or sl.get('steps') or (sl.get('screen') or {}).get('fields', [])
                          or (sl.get('person') or {}).get('facts', []) or sl.get('checks', []) or ([0, 0] if sl.get('layout') in ('compare', 'myth') else [0]))
            n_lines = len(sl['say'])
            prev = 0
            for li, (line, (wav, dur)) in enumerate(zip(sl['say'], sl['wavs'])):
                if sl.get('reveal'): reveal = sl['reveal'][min(li, len(sl['reveal']) - 1)]  # explicit: items on screen at each line
                elif n_lines > n_items: reveal = min(n_items, li + 1)  # one item per line, so the screen keeps up with the voice
                else: reveal = max(1, math.ceil((li + 1) / n_lines * n_items))
                base = draw_slide(card, ci, sl, reveal)
                y, _ = sf.read(wav); y = y.astype(np.float32)
                g = gap
                if card.get('voice_mode') == 'slide':  # breath between sentences, a longer rest when the screen changes
                    g = np.zeros(int(SR * (0.35 if li == len(sl['say']) - 1 else 0.1)), dtype=np.float32)
                audio += [y, g]; d = len(y) / SR + len(g) / SR
                if li == 0 and sl is ch['slides'][0] and ci > 0: whooshes.append(t)
                cs = chunks(to_digits(sl['caps'][li] if sl.get('caps') else line))  # subtitles show digits like the screen
                tot = sum(len(c) for c in cs)
                # motion (2026-12-16): what is new on screen slides + fades in over ANIM s; big numbers count up
                anim = 0.0
                if reveal > prev and d * len(cs[0]) / tot > ANIM + 0.3:
                    old = draw_slide(card, ci, sl, prev); L = sl.get('layout', 'rows')
                    for fi in range(AF):
                        pp = (fi + 1) / AF
                        full = draw_slide(card, ci, sl, reveal, count=pp) if (L == 'big' and prev == 0) else base
                        fr = slide_in(old, full, pp, dx=0 if prev == 0 else 80, dy=40 if prev == 0 else 0)
                        p = f'{work}/f{k:04d}.jpg'; caption(fr, cs[0]).save(p, quality=88); k += 1
                        segs.append((p, 1 / 30))
                    anim = AF / 30
                prev = reveal
                for j, c in enumerate(cs):
                    p = f'{work}/f{k:04d}.jpg'; caption(base, c).save(p, quality=90); k += 1
                    segs.append((p, d * len(c) / tot - (anim if j == 0 else 0)))
                lines.append([round(t, 3), round(t + len(y) / SR, 3), ci])  # for radar/recut.py
                t += d
            audio.append(np.zeros(int(SR * 0.4), dtype=np.float32)); segs[-1] = (segs[-1][0], segs[-1][1] + 0.4); t += 0.4
    voice_all = np.concatenate(audio); sf.write(f'{work}/voice.wav', voice_all, SR)
    mix_audio(voice_all, whooshes, work, card['id'])
    with open(f'{work}/list.txt', 'w') as f:
        for p, d in segs: f.write(f"file '{p}'\nduration {d:.3f}\n")
        f.write(f"file '{segs[-1][0]}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{work}/list.txt', '-i', f'{work}/mix.wav',
                    '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-tune', 'stillimage',
                    '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', f'{out}/video.mp4'], check=True)
    make_thumb(card, f'{out}/thumb.jpg')
    # chapters (yt-chapters rule): first at 0:00, >= 3, each >= 10 s
    for (a, _), (b, _) in zip(chapters, chapters[1:] + [(t, '')]):
        if b - a < 10: ISSUES.append(f'chapter shorter than 10 s at {ts(a)}')
    open(f'{out}/copy.txt', 'w').write(make_copy(card, chapters, card.get('blog_url', '')))
    dur = len(voice_all) / SR
    if dur < 240: NOTES.append(f'only {dur / 60:.1f} min: aim for 5+ minutes')
    man = {'qa_pass': not ISSUES, 'issues': ISSUES, 'notes': NOTES, 'duration': round(dur, 1), 'title': card['title'],
           'chapters': [[ts(a), n] for a, n in chapters], 'voice': voice, 'voice_report': report, 'lines': lines}
    json.dump(man, open(f'{out}/manifest.json', 'w'), ensure_ascii=False, indent=1)
    # QA sheet: one frame per chapter
    frames = []; acc = 0; want = [a + 0.6 for a, _ in chapters]  # skip the entrance frames
    for (p, d) in segs:
        if want and acc >= want[0]: frames.append(p); want.pop(0)
        acc += d
    ims = [Image.open(p).resize((640, 360)) for p in frames[:9]]
    sheet = Image.new('RGB', (640 * 3, 360 * math.ceil(len(ims) / 3)), (0, 0, 0))
    for i, x in enumerate(ims): sheet.paste(x, ((i % 3) * 640, (i // 3) * 360))
    sheet.save(f'{out}/qa.jpg', quality=85)
    return man


def blog(card, out, yt_id=''):
    """Tistory article from a long card: summary, video, one section per chapter (rows as a table), sources."""
    import html as H_, blog as B
    e = H_.escape; os.makedirs(out, exist_ok=True)
    lp = os.path.join(B.LONG_DIR, card['id'] + '.json')
    if os.path.exists(lp):   # hand-written long post (README "Long Tistory posts")
        post = json.load(open(lp)); n, issues = B.check_long(card, post)
        title, body = B.long_post(card, post, yt_id)
        meta = {'title': title, 'labels': [t.lstrip('#') for t in card.get('hashtags', [])][:6],
                'category': card.get('blog_category', '생활·복지'), 'qa': {'pass': not issues, 'issues': issues, 'chars': n}}
        open(f'{out}/post.html', 'w').write(f'<div style="font-size:16px;max-width:720px">{body}</div>')
        json.dump(meta, open(f'{out}/post.json', 'w'), ensure_ascii=False, indent=1)
        return meta
    P = 'style="line-height:1.8;color:#1f2937;margin:8px 0"'
    H2 = 'style="font-size:1.3em;color:#1f2937;border-left:5px solid #c2410c;padding-left:10px;margin:32px 0 12px"'
    TH = 'style="text-align:left;white-space:nowrap;padding:10px 14px;background:#fff7ed;color:#c2410c;border-bottom:1px solid #fed7aa;width:26%"'
    TD = 'style="padding:10px 14px;border-bottom:1px solid #fed7aa;color:#1f2937"'
    parts = [f'<div style="font-size:16px;max-width:720px"><p {P}>{e(card["summary"])}</p>']
    if yt_id:
        parts.append(f'<p style="text-align:center;margin:16px 0"><iframe width="640" height="360" src="https://www.youtube.com/embed/{e(yt_id)}" '
                     'title="영상으로 보기" style="max-width:100%;border:0;border-radius:12px" allowfullscreen="true"></iframe></p>')
    for ch in card['chapters']:
        parts.append(f'<h2 {H2}>{e(ch["title"])}</h2>')
        for sl in ch['slides']:
            rows = sl.get('rows') or sl.get('lines') or sl.get('steps')
            if sl.get('layout') == 'title' and ch is card['chapters'][0]: continue
            if rows:
                parts.append(f'<p {P}><b>{e(sl["heading"])}</b></p><table style="width:100%;border-collapse:collapse;border:1px solid #fed7aa;margin:8px 0 20px">')
                for r in rows:
                    v = ' · '.join(str(x) for x in r[1:] if x) if len(r) > 1 else ''
                    parts.append(f'<tr><th {TH}>{e(str(r[0]))}</th><td {TD}>{e(v)}</td></tr>')
                parts.append('</table>')
            elif sl.get('big'):
                parts.append(f'<p {P}><b>{e(sl["heading"])}: {e(sl["big"])}</b>' + (f'<br>{e(sl["sub"])}' if sl.get('sub') else '') + '</p>')
            elif sl.get('sub'):
                parts.append(f'<p {P}>{e(sl.get("heading", ""))} — {e(sl["sub"])}</p>')
    parts.append(f'<h2 {H2}>출처</h2><ul style="line-height:1.8">' + ''.join(
        f'<li><a href="{e(u)}" rel="nofollow noopener" target="_blank">{e(u)}</a></li>' for u in card['source_urls']) + '</ul>')
    parts.append('<div style="margin-top:28px;padding:14px 16px;background:#f9fafb;border-radius:10px;color:#6b7280;font-size:.92em;line-height:1.7">'
                 f'※ {e(card["verified"]["at"])} 기준 공식 자료로 확인한 정보입니다. 조건과 일정은 바뀔 수 있으니 신청 전 공고 원문을 꼭 확인하세요.<br>'
                 '💬 댓글에 "나이 + 사는 지역"을 남기시면 받을 수 있는 지원금을 찾아 답글로 알려드려요.</div></div>')
    html = ''.join(parts)
    title = card.get('blog_title') or card['title'].split(' | ')[0]
    meta = {'title': title, 'labels': [t.lstrip('#') for t in card.get('hashtags', [])][:6], 'category': card.get('blog_category', '생활·복지')}
    open(f'{out}/post.html', 'w').write(html); json.dump(meta, open(f'{out}/post.json', 'w'), ensure_ascii=False, indent=1)
    return meta


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['validate', 'make', 'blog']); ap.add_argument('card'); ap.add_argument('out', nargs='?')
    ap.add_argument('--voice', default='qwen-sohee'); ap.add_argument('--style', default='paper', choices=list(STYLES))
    ap.add_argument('--yt', default='')
    a = ap.parse_args(); card = json.load(open(a.card))
    if a.cmd == 'blog':
        print(json.dumps(blog(card, a.out, a.yt), ensure_ascii=False)); return
    E, Wn = validate(card)
    if a.cmd == 'validate' or E:
        print(json.dumps({'ok': not E, 'errors': E, 'warnings': Wn}, ensure_ascii=False, indent=1)); sys.exit(0 if not E else 1)
    S.clear(); S.update(STYLES[card.get('style', a.style)])
    man = build(card, a.out, card.get('voice', a.voice))
    print(json.dumps({k: man[k] for k in ('qa_pass', 'issues', 'notes', 'duration', 'chapters')}, ensure_ascii=False))
    sys.exit(0 if man['qa_pass'] else 1)


if __name__ == '__main__':
    main()

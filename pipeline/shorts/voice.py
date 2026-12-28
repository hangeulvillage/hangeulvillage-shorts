"""Korean voice for Hangeul Village shorts: Supertonic-3 (OpenRAIL), warm EQ, every take verified by Korean ASR.
Set HV_VOICE=female|male."""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SCR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SCR, 'asr'))
from check import hear
from supertonic import TTS
SR = 44100
import subprocess, tempfile, soundfile as sf
# chosen voices: female = F1 warm (picked 10/30), male = candidate until the user picks
VOICES = {
    'female': ('F1', 'lowshelf=f=220:g=2.5,highshelf=f=2800:g=-6,lowpass=f=6000'),
    'male':   ('M2', 'lowshelf=f=160:g=1.5,highshelf=f=3200:g=-4,lowpass=f=6500'),  # M2 picked 10/30
}
STEPS = 10
# 2026-11-16: the old treble cut made F1 sound muffled -> lighter EQ and more diffusion steps (smoother prosody).
# The owner liked F3 for sentences, but F3 misreads isolated syllables (ASR test: 자 0/8, 바 1/8 vs F1 7/8, 7/8),
# and Hangeul Village speaks single syllables in every video, so HV keeps F1 (radar/promo use F3/M4/M2 for sentences).
# Switched on 2026-11-21, after the one-a-day YouTube test (11/13-11/20), so that test is not confounded.
import datetime as _dt
_today = os.environ.get('HV_TODAY') or _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=9))).date().isoformat()  # HV_TODAY: test override
if _today >= '2026-11-21':
    VOICES = {
        'female': ('F1', 'lowshelf=f=200:g=1.5,highshelf=f=6000:g=-1.5'),
        'male':   ('M2', 'lowshelf=f=150:g=1,highshelf=f=6000:g=-1.5'),
    }
    STEPS = 24
VOICE = os.environ.get('HV_VOICE', 'female')
_tts = None; _styles = {}
def _load():
    global _tts
    if _tts is None: _tts = TTS(model='supertonic-3')
    name = VOICES[VOICE][0]
    if name not in _styles: _styles[name] = _tts.get_voice_style(name)
    return _tts, _styles[name]
def _warm(y):
    chain = VOICES[VOICE][1]
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav'); sf.write(a, y, SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-af', chain, '-ar', str(SR), b], check=True)
        z, _ = sf.read(b)
    return z.astype(np.float32)
def trim(x, sr=SR, thr=0.04, pad=0.03):
    x = np.asarray(x, dtype=np.float32).squeeze()
    hop = int(sr * 0.005); env = np.array([np.sqrt((x[i:i+hop] ** 2).mean()) for i in range(0, len(x), hop)])
    on = np.where(env > env.max() * thr)[0]
    if not len(on): return x
    a = max(0, on[0] * hop - int(pad * sr)); b = min(len(x), (on[-1] + 1) * hop + int(pad * sr))
    y = x[a:b].copy(); f = int(0.008 * sr); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y
_DIG = {'0': '영', '1': '일', '2': '이', '3': '삼', '4': '사', '5': '오', '6': '육', '7': '칠', '8': '팔', '9': '구'}
def _norm(s):
    s = ''.join(_DIG.get(ch, ch) for ch in s)  # the recognizer writes 사 as "4", 일 as "1" ...
    return ''.join(ch for ch in s if '\uac00' <= ch <= '\ud7a3')
_L='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'; _V='ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'; _T=' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ'
def _jamo(s):
    out = []
    for ch in s:
        c = ord(ch) - 0xAC00
        if 0 <= c < 11172:
            out += [_L[c // 588], _V[(c % 588) // 28]]
            t = _T[c % 28].strip()
            if t: out.append(t)
    return out
_GROUPS = ['ㄷㅌㄸ', 'ㅂㅍㅃ', 'ㄱㅋㄲ', 'ㅈㅊㅉ', 'ㅅㅆ', 'ㄴㄹ', 'ㅔㅐㅙㅞㅚ', 'ㅓㅗ', 'ㅜㅡ', 'ㅕㅛ', 'ㅖㅒ', 'ㅢㅣ']
def _cost(a, b):
    if a == b: return 0
    for g in _GROUPS:
        if a in g and b in g: return 0.3 if g not in ('ㅓㅗ', 'ㅜㅡ', 'ㄴㄹ') else 0.5
    return 1
def _sim(a, b):
    """1 - normalized edit distance over jamo."""
    x, y = _jamo(a), _jamo(b)
    if not x or not y: return 0.0
    d = list(range(len(y) + 1))
    for i in range(1, len(x) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(y) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + _cost(x[i - 1], y[j - 1]))
    return 1 - d[len(y)] / max(len(x), len(y))
# 2026-12-15 owner: "다른 컨텐츠도 이걸로 소리 반영해주고" -> Qwen3-TTS first (female = sohee, male = designed male voice,
# tools/qwen_voice.py), checked by the same ASR test; if a Qwen take fails the check or Qwen is unavailable,
# the old supertonic voice is used for that line, so lone syllables still pass the speech check.
_QV = False
def _qwen():
    global _QV
    if _QV is False:
        _QV = None
        if not os.environ.get('QWEN_VOICE_OFF'):
            sys.path.insert(0, os.path.join(os.path.dirname(SCR), 'tools'))
            try:
                import qwen_voice as qv; qv._model('base' if VOICE == 'male' else 'custom'); _QV = qv
            except Exception as e:
                print(f'Qwen voice unavailable ({e}); supertonic used', file=sys.stderr)
    return _QV

def _take(text, speed, use_qwen):
    if use_qwen:
        y = _qwen().synth(text, 'male' if VOICE == 'male' else 'sohee', tempo=1.1)
        return _warm(trim(y))
    tts, st = _load()
    w, _ = tts.synthesize(text, voice_style=st, lang='ko', speed=speed, total_steps=STEPS)
    return _warm(trim(w))

def max_sec(target):
    return 0.8 if len(target) == 1 else 0.7 + 0.28 * len(target)

def onset(y, sr=SR):
    """seconds until the clip is really heard (15% of its peak level)"""
    h = int(sr * 0.005); e = np.array([np.sqrt((y[i:i+h] ** 2).mean()) for i in range(0, max(1, len(y) - h), h)])
    return float(np.argmax(e > e.max() * 0.15) * 0.005)

def _segments(y, sr, gap=0.10, thr=0.03):
    h = int(sr * 0.005); e = np.array([np.sqrt((y[i:i+h] ** 2).mean()) for i in range(0, len(y) - h, h)])
    out, a, last = [], None, 0
    for i, v in enumerate(e > e.max() * thr):
        if v: a, last = (i if a is None else a), i
        elif a is not None and (i - last) * 0.005 > gap: out.append((a * h, (last + 1) * h)); a = None
    if a is not None: out.append((a * h, (last + 1) * h))
    return [o for o in out if (o[1] - o[0]) / sr > 0.06]

def say_word(ko, tries=6):
    """One voice for the whole build: the speaker reads "리. 나. 리나." in one breath and the take is cut at the pauses
    (2026-12-28: lone syllables made one by one came out mumbled, clipped, or in a different voice from the next one).
    Returns (list of syllable clips, word clip, report). Falls back to supertonic for ALL parts, never a mix."""
    syl = list(ko.replace(' ', '')); want = syl + [ko]; slot = [None] * len(want)
    if _qwen() is not None:
        for _ in range(tries):
            try: w, sr = _qwen().raw('. '.join(syl) + '. ' + ko + '.', 'male' if VOICE == 'male' else 'sohee', max_sec=3 + 1.5 * len(want))
            except Exception as e: print(f'Qwen take failed ({e})', file=sys.stderr); break
            seg = _segments(w, sr)
            if len(seg) != len(want): continue
            for i, (a, b) in enumerate(seg):
                t = _norm(want[i]); d = (b - a) / sr
                if d < 0.12 or d > (0.62 if i < len(syl) else max_sec(t)): continue
                y = _resample(w[max(0, a - int(0.025 * sr)): b + int(0.05 * sr)], sr); h = _norm(hear(y, SR))
                sc = 1.0 if h == t else _sim(t, h[:1] if len(t) == 1 and len(h) <= 3 else h)
                if sc >= (0.65 if len(t) == 1 else 0.85) and (slot[i] is None or sc > slot[i][1]): slot[i] = (trim(y), sc, h)
            if all(slot): break
        if all(slot[:-1]) and slot[-1] is None:
            y, _, h, ok = say(ko)
            if ok and 'qwen' in h: slot[-1] = (y, 0.9, h)
    if all(slot):
        return [_warm(c[0]) for c in slot[:-1]], _warm(slot[-1][0]), [(t, f'{c[2]} ({c[1]:.2f} qwen)', True) for t, c in zip(want, slot)]
    global _QV
    keep, _QV = _QV, None
    try: r = [say(t, speed=0.85 if len(t) == 1 else 0.9) for t in want]
    finally: _QV = keep
    return [x[0] for x in r[:-1]], r[-1][0], [(t, x[2], x[3]) for t, x in zip(want, r)]

def _resample(y, sr):
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav'); sf.write(a, y, sr)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-ar', str(SR), b], check=True)
        return sf.read(b)[0].astype(np.float32)

def fit(y, sec):
    """make a clip at most `sec` long: gentle speed-up (max 1.25x), then a faded cut of the tail"""
    d = len(y) / SR
    if d <= sec: return y
    with tempfile.TemporaryDirectory() as t:
        a, b = os.path.join(t, 'a.wav'), os.path.join(t, 'b.wav'); sf.write(a, y, SR)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-af', f'atempo={min(1.25, d / sec):.3f}', b], check=True)
        y = sf.read(b)[0].astype(np.float32)
    n = int(sec * SR)
    if len(y) > n: y = y[:n].copy(); f = int(0.05 * SR); y[-f:] *= np.linspace(1, 0, f)
    return y

def say(text, speed=0.9, tries=None):
    """Return (samples, sr, heard, ok). Exact match wins; otherwise the take whose recognition is closest (jamo similarity)."""
    target = _norm(text)
    single = len(target) == 1
    tries = tries or (10 if single else 5)
    q = _qwen() is not None
    plan = ([True] * 2 if q else []) + [False] * tries
    best = None
    for k, use_q in enumerate(plan):
        if not use_q and best is not None and best[3] and best[0] >= (0.65 if single else 0.75):
            break  # a Qwen take already passed: keep the Qwen voice
        y = _take(text, speed, use_q); h = _norm(hear(y, SR))
        if single and not h:  # recognizer often drops a lone short syllable: try it doubled ("사 사")
            gap = np.zeros(int(0.18 * SR), dtype=np.float32)
            h2 = _norm(hear(np.concatenate([y, gap, y]), SR))
            if h2: h = h2
        cand = h[:1] if single else h
        score = 1.0 if (cand == target or (target in h and len(h) <= len(target) + 1)) else _sim(target, cand)
        # 2026-12-28: Qwen once babbled 16 s for a lone "나" and still passed (the target was somewhere inside)
        if len(y) / SR > max_sec(target) or len(h) > len(target) + 3: score = 0.0
        # prefer a passing Qwen take over a slightly better supertonic one (same voice through the video)
        rank = score + (0.05 if use_q else 0)
        if best is None or rank > best[4]: best = (score, y, h, use_q, rank)
        if score >= 1.0: break
    ok = best[0] >= (0.65 if single else 0.75)
    return best[1], SR, f"{best[2]} ({best[0]:.2f}{' qwen' if best[3] else ''})", ok

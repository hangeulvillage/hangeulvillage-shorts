"""Qwen3-TTS voices shared by every channel (owner 2026-12-15: "목소리 괜찮아 이거 반영해주고 … 다른 컨텐츠도 이걸로").

Model: Qwen3-TTS (Apache-2.0, commercial use allowed), run on CPU.
  sohee : preset Korean female voice of Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice (the sample the owner approved).
  male  : a designed Korean male narrator. The reference clip tools/voices/male_ref.wav was made once with the
          VoiceDesign model from a text description (no real person's voice), then every line is cloned from it
          with Qwen/Qwen3-TTS-12Hz-0.6B-Base so the voice stays the same in every video.
Never clone a real person's voice.

synth(text, voice='sohee', tempo=1.25) -> float32 mono samples at SR (44100).
Raises QwenUnavailable when the package or model cannot be loaded: callers fall back to their old voice and say so.
Speed: about 5x real time on 2 CPU cores (a 30 s short = ~5 min).
"""
import os, subprocess, sys, tempfile
import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
MALE_REF = os.path.join(HERE, 'voices', 'male_ref.wav')
MALE_REF_TEXT = '안녕하세요, 지원금 레이더입니다. 오늘도 놓치기 쉬운 지원금을 쉽고 정확하게 알려 드릴게요.'
# 2026-12-15 owner: "소리가 중간 중간 끊기는 느낌" -> keep a natural 0.25 s of every long pause (only pauses over 0.5 s
# are shortened) and a gentler speed-up (1.12x shorts, 1.05x long-form), with short fades so lines never click.
SHORTS_TEMPO = 1.12
PRONOUNCE = os.path.join(HERE, 'voices', 'pronounce.json')  # words the voice misreads -> how to write them for TTS


class QwenUnavailable(RuntimeError):
    pass


_models = {}
_prompt = {}


def _model(kind):
    if os.environ.get('QWEN_VOICE_OFF'):
        raise QwenUnavailable('QWEN_VOICE_OFF set')
    if kind in _models:
        return _models[kind]
    try:
        import torch
        from qwen_tts import Qwen3TTSModel
        torch.set_num_threads(max(1, os.cpu_count() or 2))
        repo = {'custom': 'Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice', 'base': 'Qwen/Qwen3-TTS-12Hz-0.6B-Base'}[kind]
        # 2026-12-15: float32 sohee (~6 GB) + Whisper was OOM-killed mid-render; bfloat16 needs ~3.5 GB. 'base' (male) untested in it.
        dtype = torch.bfloat16  # 'base' too since 2027-01-01 (checked by ear model on the designed tones)
        # 2026-12-28: one failed download (LocalEntryNotFoundError) put the old voice on a whole short -> fetch first, retry 4x
        from huggingface_hub import snapshot_download
        import time
        for k in range(4):
            try: snapshot_download(repo); break
            except Exception as e:
                if k == 3: raise
                print(f'Qwen download failed ({type(e).__name__}), retry {k + 1}/3', flush=True); time.sleep(30 * (k + 1))
        _models[kind] = Qwen3TTSModel.from_pretrained(repo, device_map='cpu', dtype=dtype)
    except Exception as e:  # missing package, no network, out of memory ...
        raise QwenUnavailable(f'{type(e).__name__}: {e}')
    return _models[kind]


def unload():
    """Free the models (~5 GB) before a renderer forks worker processes: forked copies of a loaded model got OOM-killed
    (2026-12-15, promo render hung)."""
    _models.clear(); _prompt.clear()
    import gc; gc.collect()


def _post(w, sr, tempo, natural=False):
    """Resample to SR, shorten long pauses, speed up, trim the ends. natural (long-form, 2027-01-01): longer pauses stay and
    rubberband does the speed-up, which slurs fewer words than atempo."""
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav')
        import soundfile as sf
        sf.write(a, np.asarray(w, dtype=np.float32), sr)
        stop, keep = (0.55, 0.35) if natural else (0.5, 0.25)
        af = f'silenceremove=stop_periods=-1:stop_duration={stop}:stop_threshold=-45dB:stop_silence={keep}'
        if tempo and abs(tempo - 1) > 0.01:
            af += f',rubberband=tempo={tempo}:formant=preserved' if natural else f',atempo={tempo}'
        af += ',afade=t=in:d=0.015'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-af', af, '-ar', str(SR), '-ac', '1', b], check=True)
        y, _ = sf.read(b)
    y = np.asarray(y, dtype=np.float32)
    idx = np.where(np.abs(y) > 0.01)[0]
    if len(idx):
        y = y[max(0, idx[0] - 600): idx[-1] + 4000]
    f = min(len(y) // 4, int(0.02 * SR))
    if f > 0:
        y[-f:] *= np.linspace(1, 0, f)
    return y


def _pron(text):
    try:
        import json
        for k, v in json.load(open(PRONOUNCE, encoding="utf-8")).items():
            if k.startswith("_"): continue
            text = text.replace(k, v)
    except Exception:
        pass
    return text


_COMPOUND = ('부양의무자', '부양 의무자'), ('생계급여', '생계 급여'), ('의료급여', '의료 급여'), ('주거급여', '주거 급여'), \
    ('교육급여', '교육 급여'), ('중증장애인', '중증 장애인'), ('기준임대료', '기준 임대료'), ('소득인정액', '소득 인정액')


def _space(text):
    """Spacing for the voice only (subtitles unchanged): 부양의무자 -> 부양 의무자. Never split a number: 이백 이십일만 was
    heard as 2021만 (2027-01-01)."""
    for a, b in _COMPOUND: text = text.replace(a, b)
    return text


def raw(text, voice='sohee', max_sec=10):
    """One untouched take (samples, sr), capped at max_sec so a babbling take ends early. Used by pipeline/shorts/voice.say_word."""
    n = int(max_sec * 12.5)
    if voice == 'male':
        m = _model('base')
        if 'male' not in _prompt: _prompt['male'] = m.create_voice_clone_prompt(ref_audio=MALE_REF, ref_text=MALE_REF_TEXT)
        w, sr = m.generate_voice_clone(text=text, language='korean', voice_clone_prompt=_prompt['male'], max_new_tokens=n)
    else:
        w, sr = _model('custom').generate_custom_voice(text=text, speaker='sohee', language='korean', max_new_tokens=n)
    return np.asarray(w[0], dtype=np.float32), sr


def synth(text, voice='sohee', tempo=SHORTS_TEMPO, language='korean', instruct=None, natural=False):
    voice = voice.replace('qwen-', '').replace('qwen:', '')
    text = _space(_pron(text)) if natural else _pron(text)
    if voice == 'male':
        m = _model('base')
        if 'male' not in _prompt:
            if not os.path.exists(MALE_REF):
                raise QwenUnavailable('male reference clip missing: ' + MALE_REF)
            _prompt['male'] = m.create_voice_clone_prompt(ref_audio=MALE_REF, ref_text=MALE_REF_TEXT)
        try:
            w, sr = m.generate_voice_clone(text=text, language=language, voice_clone_prompt=_prompt['male'])
        except Exception as e:
            raise QwenUnavailable(f'generate failed: {e}')
    else:
        m = _model('custom')
        try:
            w, sr = m.generate_custom_voice(text=text, speaker='sohee', language=language, **({'instruct': instruct} if instruct else {}))
        except Exception as e:
            raise QwenUnavailable(f'generate failed: {e}')
    return _post(w[0], sr, tempo, natural)


TONES = os.path.join(HERE, 'voices', 'tones.json')


def cut_at_pauses(y, y16, lines, ear, hangulize, lcs_ratio):
    """One recording (y at SR, y16 at 16 kHz) with all lines -> (parts, score, heard). Used for Qwen takes and for Gemini takes (tools/acted_voice.py)."""
    want = [hangulize(l) for l in lines]
    ws = [x for s in ear.transcribe(y16, language='ko', word_timestamps=True, condition_on_previous_text=False)[0] for x in s.words]
    got = hangulize(''.join(x.word for x in ws)); score = lcs_ratio(''.join(want), got)
    # the word whose running length is closest to each line's end is where that line ends; cut in the middle of the quiet part after it
    cuts, acc, run, k = [], 0, [], 0
    for x in ws: k += len(hangulize(x.word)); run.append(k)
    for l in want[:-1]:
        acc += len(l); i = min(range(len(run)), key=lambda j: abs(run[j] * len(''.join(want)) / max(1, run[-1]) - acc))
        a, b = ws[i].end - 0.15, ws[min(i + 1, len(ws) - 1)].start + 0.15
        seg = y[int(a * SR):max(int(b * SR), int(a * SR) + 2000)]; h = 441; e = [float((seg[j:j + h] ** 2).mean()) for j in range(0, len(seg) - h, h)]
        cuts.append(int(a * SR) + (int(np.argmin(np.convolve(e, np.ones(5) / 5, 'same'))) if len(e) > 4 else 0) * h)
    b = [0] + cuts + [len(y)]
    return [y[b[i]:b[i + 1]] for i in range(len(lines))], score, got


def trim_lines(parts):
    out = []
    for p in parts:
        on = np.where(np.abs(p) > 0.012)[0]
        if len(on): p = p[max(0, on[0] - int(.06 * SR)): on[-1] + int(.22 * SR)].copy()  # keep the breath and the tail of the last syllable
        f = min(len(p) // 4, int(.08 * SR)); p[-f:] *= np.linspace(1, 0, f) ** .7; p[:300] *= np.linspace(0, 1, 300); out.append(p)
    return out


def lines_in_one_take(lines, tone, tries=4):
    """All lines of one speaker read in one breath, then cut at the pauses, so pitch and mood stay the same from line to line.
    (2027-01-01, owner: lines made one by one jumped 225 -> 310 Hz in a quiet letter, and a dialogue sounded chopped.)
    tone: a key of tools/voices/tones.json, or 'sohee'. -> (clips at SR, score 0-1, what the ear model heard)."""
    import json, librosa, soundfile as sf
    # load radar/make.py under its own name: tools/worlds/make.py may already be the module called 'make' (2027-01-01 ImportError)
    import importlib.util
    spec = importlib.util.spec_from_file_location('radar_make', os.path.join(os.path.dirname(HERE), 'radar', 'make.py'))
    rm = sys.modules.get('radar_make') or importlib.util.module_from_spec(spec)
    if 'radar_make' not in sys.modules: sys.modules['radar_make'] = rm; spec.loader.exec_module(rm)
    hangulize, lcs_ratio = rm.hangulize, rm.lcs_ratio
    from faster_whisper import WhisperModel
    key = 'tone-' + tone; m = _model('custom' if tone == 'sohee' else 'base')
    t = None if tone == 'sohee' else json.load(open(TONES, encoding='utf-8'))[tone]
    if t and key not in _prompt: _prompt[key] = m.create_voice_clone_prompt(ref_audio=os.path.join(HERE, 'voices', t['ref']), ref_text=t['text'])
    ear = _models.setdefault('ear', None) or WhisperModel('large-v3-turbo', device='cpu', compute_type='int8'); _models['ear'] = ear
    text = ' '.join(l.rstrip() + ('' if l.rstrip()[-1] in '.?!' else '.') for l in lines); best = None
    for _ in range(tries):
        n = int(12.5 * (4 + 0.34 * len(text)))
        if t: w, sr = m.generate_voice_clone(text=text, language='korean', voice_clone_prompt=_prompt[key], max_new_tokens=n)
        else: w, sr = m.generate_custom_voice(text=text, speaker='sohee', language='korean', max_new_tokens=n)
        y = librosa.resample(np.asarray(w[0], dtype=np.float32), orig_sr=sr, target_sr=SR); y16 = librosa.resample(y, orig_sr=SR, target_sr=16000)
        parts, score, got = cut_at_pauses(y, y16, lines, ear, hangulize, lcs_ratio)
        if best is None or score > best[1]: best = (parts, score, got)
        if score >= 0.95: break
    return trim_lines(best[0]), round(best[1], 2), best[2]


def available():
    try:
        import qwen_tts  # noqa: F401
        return True
    except Exception:
        return False

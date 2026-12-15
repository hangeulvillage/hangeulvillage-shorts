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
import os, subprocess, tempfile
import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
MALE_REF = os.path.join(HERE, 'voices', 'male_ref.wav')
MALE_REF_TEXT = '안녕하세요, 지원금 레이더입니다. 오늘도 놓치기 쉬운 지원금을 쉽고 정확하게 알려 드릴게요.'
# the sample the owner approved: pauses over 0.35 s shortened, then 1.25x
SHORTS_TEMPO = 1.25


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
        _models[kind] = Qwen3TTSModel.from_pretrained(repo, device_map='cpu', dtype=torch.float32)
    except Exception as e:  # missing package, no network, out of memory ...
        raise QwenUnavailable(f'{type(e).__name__}: {e}')
    return _models[kind]


def _post(w, sr, tempo):
    """Resample to SR, shorten long pauses, speed up, trim the ends."""
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav')
        import soundfile as sf
        sf.write(a, np.asarray(w, dtype=np.float32), sr)
        af = 'silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-40dB'
        if tempo and abs(tempo - 1) > 0.01:
            af += f',atempo={tempo}'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-af', af, '-ar', str(SR), '-ac', '1', b], check=True)
        y, _ = sf.read(b)
    y = np.asarray(y, dtype=np.float32)
    idx = np.where(np.abs(y) > 0.01)[0]
    if len(idx):
        y = y[max(0, idx[0] - 600): idx[-1] + 2500]
    return y


def synth(text, voice='sohee', tempo=SHORTS_TEMPO, language='korean'):
    voice = voice.replace('qwen-', '').replace('qwen:', '')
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
            w, sr = m.generate_custom_voice(text=text, speaker='sohee', language=language)
        except Exception as e:
            raise QwenUnavailable(f'generate failed: {e}')
    return _post(w[0], sr, tempo)


def available():
    try:
        import qwen_tts  # noqa: F401
        return True
    except Exception:
        return False

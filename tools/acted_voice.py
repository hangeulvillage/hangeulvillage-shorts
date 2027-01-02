"""Cut one Gemini TTS recording into the lines of a card (owner approved the paid voice for the daily radar and 은빛 videos on 2027-01-02).
  python3 tools/acted_voice.py prompt LINES.json            prints the text to send to Gemini (one speaker per call)
  python3 tools/acted_voice.py cut LINES.json TAKE.wav OUT  writes OUT0.wav, OUT1.wav … (+ .txt with the clean line) and a JSON report
LINES.json = [{"say": "clean line", "speak": "the same line with <breath> … (optional)"}, …], all lines of ONE speaker in order.
Exit code 1 = do not use this take (words lost or an amount misheard): record once more, then fall back to the free voice. Steps: OPERATIONS.md §14.
"""
import json, os, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def main():
    lines = json.load(open(sys.argv[2], encoding='utf-8')); say = [l['say'] for l in lines]
    if sys.argv[1] == 'prompt': print(' <long pause> '.join(l.get('speak', l['say']) for l in lines)); return
    import importlib.util, librosa, num_check as nc, qwen_voice as qv
    from faster_whisper import WhisperModel
    spec = importlib.util.spec_from_file_location('radar_make', os.path.join(os.path.dirname(HERE), 'radar', 'make.py')); rm = importlib.util.module_from_spec(spec); spec.loader.exec_module(rm)
    y, sr = sf.read(open(sys.argv[3], 'rb'), dtype='float32'); y = y if y.ndim == 1 else y.mean(1)
    y, y16 = (librosa.resample(y, orig_sr=sr, target_sr=r) for r in (qv.SR, 16000))
    parts, score, heard = qv.cut_at_pauses(y, y16, say, WhisperModel('large-v3-turbo', device='cpu', compute_type='int8'), rm.hangulize, rm.lcs_ratio)
    bad = [] if score >= 0.9 else [f'score {score:.2f}']
    for i, (t, p) in enumerate(zip(say, qv.trim_lines(parts))):
        v = p[np.abs(p) > 0.02]
        if len(v): p = np.clip(p * (0.11 / np.sqrt((v ** 2).mean())), -0.97, 0.97)
        else: bad.append(f'line {i} is silent')
        if any(n >= 1000 for n in nc.spoken_values(t)):
            _, wt, miss = nc.check('', p, qv.SR, say=t)
            if any(n >= 1000 for n in miss): bad.append(f'line {i}: amount heard as {wt}')
        sf.write(f'{sys.argv[4]}{i}.wav', p, qv.SR); open(f'{sys.argv[4]}{i}.txt', 'w', encoding='utf-8').write(t)
        print(i, round(len(p) / qv.SR, 2), 's', t)
    print(json.dumps({'ok': not bad, 'score': round(float(score), 2), 'heard': heard, 'issues': bad}, ensure_ascii=False)); sys.exit(1 if bad else 0)


if __name__ == '__main__': main()

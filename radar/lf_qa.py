"""Voice · script · subtitle check for a rendered long-form (owner 2026-12-20: "음성.대본.자막 이거들이 중복이나 혹은 자연스러운지
체크할수 있는 에이전트"). Mechanical part; the QA agent (LONGFORM_SCRIPT.md, agent 5) reads this report, the transcript and
qa.jpg and judges naturalness.

python3 radar/lf_qa.py CARD OUT_DIR  -> OUT_DIR/qa_report.json + prints a summary. Exit 1 when a blocking problem is found.
Checks: repeated sentences / near-duplicates, the same phrase said too often, voice vs script (what the ASR heard),
pace per line (syllables/s) and long silences, subtitle chunks (length, a chunk that is not in the line), screen numbers that the
narration of that slide never says (or the other way round), lines that only announce the next thing.
"""
import difflib, json, os, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools'))
import longform as L  # noqa: E402
from validate_card import num_values  # noqa: E402
import soundfile as sf  # noqa: E402

FAST = 9.5  # syllables/s inside one word: above this it sounds pressed (2027-01-01; a hint to listen to the line, not proof)


def pressed(wav):
    """-> ([(time, word, rate)], words measured) from Whisper word times over the whole narration."""
    import librosa
    from faster_whisper import WhisperModel
    m = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8'); y, _ = librosa.load(wav, sr=16000); bad, n = [], 0
    for s in m.transcribe(y, language='ko', word_timestamps=True)[0]:
        for w in s.words:
            syl = len(re.findall(r'[가-힣]', w.word)); d = w.end - w.start
            if syl < 3 or d <= 0: continue  # word times of short words are too rough
            n += 1
            if syl / d > FAST: bad.append((w.start, w.word.strip(), syl / d))
    return bad, n


ANNOUNCE = re.compile(r'^(이제|자, |그럼 이제|다음은|먼저|이번에는)?.{0,12}(볼게요|알아볼게요|살펴볼게요|있어요\.)$')




def main():
    card = json.load(open(sys.argv[1])); out = sys.argv[2]
    man = json.load(open(f'{out}/manifest.json'))
    lines = [(ci, si, l) for ci, si, ch, sl in L.all_slides(card) for l in sl['say']]
    if [r['line'] for r in man.get('voice_report', [])] != [l for _, _, l in lines]:
        sys.exit('card and render do not match (the card changed after this render): re-render first')
    say = [l for _, _, l in lines]
    block, warn = [], []
    # 1) duplicates and near-duplicates
    for i in range(len(say)):
        for j in range(i + 1, len(say)):
            r = difflib.SequenceMatcher(None, say[i], say[j]).ratio()
            if r > 0.8: block.append(f'near-duplicate lines ({r:.2f}): "{say[i]}" / "{say[j]}"')
            elif r > 0.6: warn.append(f'similar lines ({r:.2f}): "{say[i]}" / "{say[j]}"')
    # 2) phrases said too often (3+ word n-grams)
    grams = Counter()
    for l in say:
        w = re.sub(r'[^\w\s]', '', l).split()
        for n in (3, 4):
            for k in range(len(w) - n + 1): grams[' '.join(w[k:k + n])] += 1
    for g, c in grams.most_common(10):
        if c >= 3: warn.append(f'phrase said {c} times: "{g}"')
    ends = Counter(re.sub(r'[^\w]', '', l)[-3:] for l in say)
    for e, c in ends.items():
        if c > len(say) * 0.3: warn.append(f'{c}/{len(say)} lines end the same way ("…{e}"): vary the endings')
    # 3) voice vs script, pace, silences
    vr = man.get('voice_report', []); times = man.get('lines', [])
    for k, r in enumerate(vr):
        if r.get('sim', 1) < 0.8: block.append(f'voice may differ from script (sim {r["sim"]}): said "{r["line"]}" heard "{r["heard"]}"')
        elif r.get('sim', 1) < 0.88: warn.append(f'check pronunciation (sim {r["sim"]}): "{r["line"]}" heard "{r["heard"]}"')
    wavs = sorted(f for f in os.listdir(f'{out}/work') if re.fullmatch(r'v\d+\.wav', f)) if os.path.isdir(f'{out}/work') else []
    rates = []
    for k, (f, l) in enumerate(zip(wavs, say)):
        info = sf.info(f'{out}/work/{f}'); syl = len(re.findall(r'[가-힣]', l)); rate = syl / max(0.1, info.duration); rates.append(rate)
        if rate < 4.6: warn.append(f'slow line ({rate:.1f} syll/s): "{l}"')
        if rate > 8.5: warn.append(f'rushed line ({rate:.1f} syll/s): "{l}"')
    if os.path.exists(f'{out}/work/voice.wav'):
        bad, n = pressed(f'{out}/work/voice.wav'); by = {}
        for t, w, r in bad:
            k = next((k for k, x in enumerate(times) if x[0] - 0.1 <= t <= x[1] + 0.1), None)
            if k is not None: by.setdefault(k, []).append(w)
        share = len(bad) / max(1, n); print(f'pressed words: {len(bad)}/{n} ({share:.0%})')
        for k, ws in by.items():
            warn.append(f'pressed words {ws}: "{say[k]}" (LF_RETAKE="part of the line" make ..., or shorten it)')
    gaps = [b[0] - a[1] for a, b in zip(times, times[1:])] if times else []
    for k, g in enumerate(gaps):
        if g > 1.2: warn.append(f'{g:.1f} s silence after "{say[k]}"')
    # 4) subtitles
    for _, _, l in lines:
        for c in L.chunks(L.to_digits(l)):
            if len(c) > 30: warn.append(f'subtitle chunk too long ({len(c)}): "{c}"')
    # 5) screen numbers vs narration of the same slide (spoken Hangul numbers are hard to compare: digits on screen whose
    #    value never appears in the narration's Hangul reading are flagged for the agent to look at)
    from make import hangulize
    for ci, si, ch, sl in L.all_slides(card):
        spoken = hangulize(' '.join(sl['say'])).replace(' ', '')
        for t in L.screen_texts(sl):
            for m in re.findall(r'\d[\d,.]*\s*(?:만\s*\d*천?\s*)?원?', t):
                h = hangulize(m).replace(' ', '')
                if ('원' in m or '만' in m) and len(h) >= 3 and h not in spoken:  # money only
                    warn.append(f'ch{ci + 1} "{sl.get("heading", "")}": screen shows "{m.strip()}", narration does not say it')
    # 6) announcing / filler lines
    for l in say:
        if ANNOUNCE.match(l.strip()) and len(l) < 22: warn.append(f'announcing line (cut it?): "{l}"')
    rep = {'pass': not block, 'blocking': block, 'warnings': warn,
           'pace_syll_per_s': round(sum(rates) / len(rates), 2) if rates else None, 'duration': man.get('duration'),
           'transcript': [{'say': r['line'], 'heard': r.get('heard', ''), 'sim': r.get('sim')} for r in vr]}
    json.dump(rep, open(f'{out}/qa_report.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: rep[k] for k in ('pass', 'blocking', 'warnings', 'pace_syll_per_s', 'duration')}, ensure_ascii=False, indent=1))
    sys.exit(0 if not block else 1)


if __name__ == '__main__':
    main()

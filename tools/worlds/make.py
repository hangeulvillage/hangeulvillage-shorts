"""Worlds: shorts that look different from each other (owner 2027-01-01: "영상마다 차별점을 더 주어서 만들어줘").

  python3 tools/worlds/make.py CARD.json OUT_DIR

One card = one world. Every picture is drawn by worlds.html from (card, time), so a render always repeats exactly.
  flip    - a Korean word turned upside down is another word (곰 -> 문); the whole poster rotates
  chat    - a phone conversation; explanation cards pop over it
  street  - a walk through a night street with three signs, level 1 to 3
  receipt - the money printed line by line on a receipt, then stamped
  page    - one full page to save (10 words, or 5 benefits); complete from frame 0, the spoken row lights up
  ox      - an O/X quiz show: the right half swallows the screen
  call    - two people on the phone; the half of the one who speaks grows (art a = top, b = bottom; beat who/caps/card)
  toon    - a webtoon strip that scrolls panel by panel with speech bubbles (panels: img, fact; beat p = panel, text, x, y, w)
An acted line (Gemini TTS, already cut) goes in a beat as "take": "tools/worlds/voice/x.wav"; its "say" is then not read again.
Beats: {"v": kind, "say": "한글로 쓴 말" (optional), "word": true (one vetted word, read with voice.say_word),
        "voice": "female"|"male"|a tone (calm, daughter, elder, sohee: read in one breath), "hold": seconds after the voice, "min": minimum seconds, ...picture fields}.
Writes video.mp4, first.jpg (thumbnail), qa.jpg, manifest.json. Exit 1 when a spoken line fails the speech check.
"""
import asyncio, base64, io, json, os, subprocess, sys
import numpy as np, soundfile as sf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SHORTS = os.path.join(ROOT, 'pipeline', 'shorts'); SFX = os.path.join(ROOT, 'pipeline', 'brand', 'sfx')
sys.path.insert(0, SHORTS)
FPS, SR = 30, 44100
POP = {'flip': 'pop_2', 'chat': 'pop_4', 'street': 'reveal', 'receipt': 'pop_1', 'ox': 'pop_3', 'page': 'tick', 'call': 'tick', 'toon': 'pop_2'}
MOOD = {'flip': 'bright', 'chat': 'lofi', 'street': 'lofi', 'receipt': 'marimba', 'ox': 'bright', 'page': 'lofi', 'call': 'lofi', 'toon': 'marimba'}


TONES = ('calm', 'daughter', 'elder', 'sohee')   # read in one breath per speaker: tools/voices/tones.json says when to use which


def speak(card, out):
    """Voice every beat (all lines of one voice together: only one Qwen model fits in memory)."""
    import voice
    sys.path.insert(0, os.path.join(ROOT, 'tools')); import num_check as nc, qwen_voice as qv
    report = []
    for b in card['beats']:
        if b.get('take'): b['wav'] = os.path.join(ROOT, b['take'])
    for who in ('female', 'male') + TONES:
        todo = [(i, b) for i, b in enumerate(card['beats']) if b.get('say') and not b.get('take') and b.get('voice', card.get('voice', 'female')) == who]
        if not todo: continue
        if who in TONES:
            tag = who + '|'.join(b['say'] for _, b in todo); key = f'{out}/take_{who}.txt'; files = [f'{out}/say{i}.wav' for i, _ in todo]
            if os.path.exists(key) and open(key).read().split('\n')[0] == tag and all(map(os.path.exists, files)): heard, score = open(key).read().split('\n')[1:3]
            else:
                clips, score, heard = qv.lines_in_one_take([b['say'] for _, b in todo], who)
                for p, y in zip(files, clips): sf.write(p, y, SR)
                open(key, 'w').write(f'{tag}\n{heard}\n{score}')
            for p, (i, b) in zip(files, todo): b['wav'] = p
            report.append({'beat': [i for i, _ in todo], 'say': ' / '.join(b['say'] for _, b in todo), 'heard': heard, 'sim': float(score), 'ok': float(score) >= 0.9})
            qv.unload(); continue
        voice.VOICE, voice._QV = who, False
        for i, b in todo:
            p = f'{out}/say{i}.wav'; key = f'{out}/say{i}.txt'; tag = who + b['say']
            if os.path.exists(p) and os.path.exists(key) and open(key).read().split('\n')[0] == tag:
                heard, ok = open(key).read().split('\n')[1], True
            elif b.get('word'):
                _, y, rep = voice.say_word(b['say']); sf.write(p, y, SR); _, heard, ok = rep[-1]
            else:
                y, _, heard, ok = voice.say(b['say']); sf.write(p, y, SR)
            if ok and any(v >= 1000 for v in nc.spoken_values(b['say'])):  # an amount the second ear does not hear right is a wrong fact (221만 came out as 22만)
                _, wt, miss = nc.check('', sf.read(p)[0], SR, say=b['say'])
                if any(v >= 1000 for v in miss): ok, heard = False, f'number heard as: {wt}'
            if ok: open(key, 'w').write(f'{tag}\n{heard}')
            b['wav'] = p; report.append({'beat': i, 'say': b['say'], 'heard': heard, 'ok': ok})
        if 'qwen_voice' in sys.modules: sys.modules['qwen_voice'].unload()
    return report


def timeline(card):
    t = 0.0
    for b in card['beats']:
        d = len(sf.read(b['wav'])[0]) / SR if b.get('wav') else 0
        lead = b.get('lead', 0.05) + b.get('typing', 0); b['t0'] = round(t, 3); b['at'] = round(t + lead, 3)
        if b['v'] == 'turn': b.setdefault('rot', round(max(0.2, lead + d - 0.5), 2))
        t += max(b.get('min', 0.6), lead + d + b.get('hold', 0.25)); b['t1'] = round(t, 3)
    return round(t + 0.2, 2)


def envelope(p):
    y = sf.read(p)[0]; k = SR // FPS; e = np.array([np.sqrt((y[i:i + k] ** 2).mean()) for i in range(0, len(y), k)]); return [round(float(v), 2) for v in np.clip(e / max(1e-6, np.percentile(e, 95)), 0, 1)]


def sound(card, dur, out):
    import music
    n = int(dur * SR); mix = np.zeros(n, np.float32); vo = np.zeros(n, np.float32)
    def put(buf, y, t, g):
        i = int(t * SR); j = min(n, i + len(y))
        if 0 <= i < n: buf[i:j] += y[:j - i] * g
    def fx(k):
        y, sr = sf.read(f'{SFX}/{k}.wav', dtype='float32'); y = y.mean(1) if y.ndim > 1 else y
        return np.interp(np.arange(0, len(y), sr / SR), np.arange(len(y)), y).astype(np.float32)
    put(mix, fx('whoosh'), 0.02, 0.35)
    for b in card['beats']:
        if b.get('wav'):
            y = sf.read(b['wav'], dtype='float32')[0]; v = y[np.abs(y) > 0.02 * np.abs(y).max()]
            put(vo, y * min(0.14 / max(1e-6, float(np.sqrt((v ** 2).mean()))), 0.95 / max(1e-6, float(np.abs(y).max()))), b['at'], 1)
        if b['v'] in ('look', 'ask', 'q'):
            for k in range(3): put(mix, fx('tick'), b['t0'] + 0.6 + (b['t1'] - b['t0'] - 0.6) * (k + 1) / 3, 0.3)
            if b.get('i'): put(mix, fx('whoosh'), b['t0'] + 0.1, 0.4)
        elif b['v'] == 'turn': put(mix, fx('whoosh'), b['t0'] + b['rot'] + 0.2, 0.7)
        elif b['v'] in ('card', 'read', 'read2', 'total', 'stamp', 'a'): put(mix, fx('chime'), b['t0'] + 0.05, 0.35)
        else: put(mix, fx(POP[card['world']]), b['t0'] + b.get('typing', 0), 0 if card['world'] == 'call' else 0.16 if b.get('voice') in TONES or b.get('take') else 0.45)
    sf.write(f'{out}/vo.wav', vo, SR); sf.write(f'{out}/fx.wav', mix, SR)
    music.make(f'{out}/mus.wav', dur, seed=sum(map(ord, card['id'])) % 97, mood=card.get('music', MOOD[card['world']]))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{out}/vo.wav', '-i', f'{out}/mus.wav', '-i', f'{out}/fx.wav', '-filter_complex',
                    '[0]asplit[v][k];[1]volume=0.09[m];[m][k]sidechaincompress=threshold=0.02:ratio=3:attack=60:release=900[d];'
                    '[v][d][2]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1:LRA=9,aresample=48000[a]', '-map', '[a]', '-t', str(dur), f'{out}/mix.wav'], check=True)


async def draw(card, dur, out):
    for b in card['beats']:
        if b.get('wav'): b['env'] = envelope(b['wav'])
    for x in card.get('panels', []): x['img'] = 'file://' + os.path.join(ROOT, x['img'])
    card['art'] = {k: 'file://' + os.path.join(ROOT, v) for k, v in card.get('art', {}).items()}
    from playwright.async_api import async_playwright
    N = int(dur * FPS); marks = sorted({0, *[min(N - 1, int((b['t1'] - 0.12) * FPS)) for b in card['beats']]}); shots = []
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', f'{out}/mix.wav', '-c:v', 'libx264',
                           '-preset', 'veryfast', '-crf', '20', '-maxrate', f'{int(3.5 * 8000 / dur - 130)}k', '-bufsize', '3000k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', f'{out}/video.mp4'], stdin=subprocess.PIPE)
    async with async_playwright() as p:
        br = await p.chromium.launch(); pg = await br.new_page(viewport={'width': 1080, 'height': 1920})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file://' + os.path.join(HERE, 'worlds.html')); await pg.evaluate('d=>setData(d)', card)
        await pg.evaluate('seek(0)'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(300)
        cdp = await pg.context.new_cdp_session(pg)
        for f in range(N):
            await pg.evaluate('t=>seek(t)', f / FPS)
            j = base64.b64decode((await cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 93}))['data']); ff.stdin.write(j)
            if f in marks: shots.append(Image.open(io.BytesIO(j)).convert('RGB'))
        await br.close()
    ff.stdin.close()
    if ff.wait() or errs: sys.exit(f'render failed: {errs[:2]}')
    shots[0].save(f'{out}/first.jpg', quality=92)
    c = min(6, len(shots)); r = -(-len(shots) // c); sheet = Image.new('RGB', (270 * c, 480 * r))
    for i, s in enumerate(shots): sheet.paste(s.resize((270, 480)), (270 * (i % c), 480 * (i // c)))
    sheet.save(f'{out}/qa.jpg', quality=88)


def make(card, out):
    os.makedirs(out, exist_ok=True)
    report = speak(card, out); dur = timeline(card); sound(card, dur, out); asyncio.run(draw(card, dur, out))
    bad = [r for r in report if not r['ok']]
    man = {'id': card['id'], 'world': card['world'], 'duration': dur, 'video': f'{out}/video.mp4', 'first': f'{out}/first.jpg', 'qa': {'pass': not bad, 'issues': [f"voice: {r['say']} -> {r['heard']}" for r in bad]}, 'voice_check': report}
    json.dump(man, open(f'{out}/manifest.json', 'w'), ensure_ascii=False, indent=1)
    return man


if __name__ == '__main__':
    m = make(json.load(open(sys.argv[1])), sys.argv[2]); print(json.dumps({k: m[k] for k in ('id', 'duration', 'qa')}, ensure_ascii=False)); sys.exit(0 if m['qa']['pass'] else 1)

"""Long drama (16:9): still scenes + a camera move for every line + acted voices + subtitles + sound. First one: saga/ep01 (owner 2027-01-02).
  python3 saga/make.py saga/ep01 VOICE_DIR OUT_DIR      VOICE_DIR has line<i>.wav for every line of script.txt (tools/acted_voice.py cut)
ep/script.txt: scene|speaker|line.  ep/shots.json: {"scenes": {scene: {"art", "tone": tense|cold|warm|none, "cam": {speaker or "*": [[x, y, zoom], ...]}}}, "lines": {"<i>": {overrides}}}
"""
import json, os, subprocess, sys
import cv2, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SR = 1920, 1080, 24, 44100
FD = '/usr/share/fonts/opentype/noto/'
COL = {'N': (255, 255, 255), 'J': (170, 214, 255), 'M': (255, 222, 150), 'C': (200, 240, 200),
       'T': (170, 214, 255), 'S': (255, 222, 150), 'W': (255, 200, 205), 'H': (200, 240, 200), 'A': (222, 205, 255),
       'G': (255, 222, 150), 'B': (170, 214, 255), 'Y': (255, 170, 150), 'D': (200, 240, 200), 'K': (255, 200, 205), 'X': (222, 205, 255)}


def script(ep):
    return [dict(zip(('scene', 'who', 'say'), l.split('|'))) for l in open(f'{ep}/script.txt', encoding='utf-8').read().splitlines() if l and l[0] != '#']


def chunks(t, n=16):
    """Subtitle pieces, cut at sentence ends and commas, never inside a word."""
    out = []
    for s in t.replace('. ', '.|').replace('? ', '?|').replace('! ', '!|').split('|'):
        while len(s) > n + 4:
            k = [i for i, c in enumerate(s) if c == ' ' and 7 <= i <= n + 2 and len(s) - i > 5]
            i = max(k, key=lambda i: (6 if s[i - 1] in ',…' else 0) - abs(i - min(n, len(s) / 2)) * .5); out.append(s[:i]); s = s[i + 1:]
        if out and len(out[-1]) + len(s) < 16: out[-1] += ' ' + s
        else: out.append(s)
    return out


def text_layer(items):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for t, xy, size, col, font, anchor in items: d.text(xy, t, font=ImageFont.truetype(FD + font, size, index=1), fill=col, anchor=anchor, stroke_width=max(3, size // 11), stroke_fill=(10, 8, 12))
    y0, y1 = min(i[1][1] - i[2] for i in items), max(i[1][1] + i[2] for i in items); a = np.asarray(im)[y0:y1].astype(np.float32)
    return y0, y1, a[..., 2::-1], a[..., 3:] / 255


def put(buf, y, at, g=1.0):
    i = int(at * SR); j = min(len(buf), i + len(y))
    if 0 <= i < len(buf): buf[i:j] += y[:j - i].astype(np.float32) * g


def tone(f, d, dec, h=(1, .35, .12)):
    u = np.arange(int(d * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (k + 1) * u) for k, a in enumerate(h)) * np.exp(-u * dec) * np.clip(u / .008, 0, 1)


def sound(L, S, dur, out):
    n = int(dur * SR); rng = np.random.default_rng(7); vo, mu, fx = (np.zeros(n, np.float32) for _ in range(3))
    for l in L: v = l['y'][np.abs(l['y']) > .02]; put(vo, l['y'] * l.get('gain', 1) * .12 / np.sqrt((v ** 2).mean()), l['at'])
    seg = []                                                     # music follows the tone of the scene
    for l in L:
        t = l['tone']
        if seg and seg[-1][0] == t: seg[-1][2] = l['end']
        else: seg.append([t, l['at'], l['end']])
    for k, (t, a, b) in enumerate(seg):
        b = seg[k + 1][1] if k + 1 < len(seg) else dur
        if t == 'none': continue
        m = np.zeros(int((b - a + 2) * SR), np.float32); u = np.arange(len(m)) / SR
        if t in ('tense', 'cold'):
            f0 = 55 if t == 'tense' else 65.4
            m += sum(np.sin(2 * np.pi * f * u + p) * (1 + .3 * np.sin(u * w)) for f, p, w in ((f0, 0, .31), (f0 * 1.5, 1, .23), (f0 * 2.02, 2, .17))) * .035
            x = 1.5; notes = [220, 261.6, 246.9, 207.7] if t == 'tense' else [196, 233.1, 220, 174.6]; i = 0
            while x < b - a: put(m, tone(notes[i % 4], 3.5, 1.3), x, .05); x += 3.2; i += 1
        else:
            ch = [[261.6, 329.6, 392], [220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7]]; x = .3; i = 0
            while x < b - a:
                c = ch[(i // 6) % 4]; put(m, tone([c[0], c[1], c[2], c[1] * 2, c[2], c[1]][i % 6], 2.6, 1.7), x, .055)
                if i % 6 == 0: put(m, tone(c[0] / 2, 4.5, .6), x, .06)
                x += .68; i += 1
        m *= np.clip(u / 1.5, 0, 1) * np.clip((b - a + 2 - u) / 2, 0, 1); put(mu, m, a)
    boom = tone(46, 2.2, 2.2, (1, .5, .25))
    for l in L:
        s = l.get('sfx')
        if s == 'boom': put(fx, boom, l['at'] + l.get('sfx_at', 0), .32)
        if s == 'printer':
            for r in range(5):
                u = np.arange(int(.5 * SR)) / SR; y = np.sign(np.sin(2 * np.pi * 58 * u)) * .4 + rng.standard_normal(len(u)) * .25; y = np.convolve(y, np.ones(9) / 9, 'same') * np.sin(np.pi * u / .5) ** .3; put(fx, y, l['at'] + l.get('sfx_at', 1) + r * .68, .05)
        if s == 'phone':
            for r in range(3): u = np.arange(int(.55 * SR)) / SR; put(fx, np.sign(np.sin(2 * np.pi * 150 * u)) * np.sin(np.pi * u / .55) ** .4, l['at'] - .2 + r * .95, .035)
        if s == 'bell': put(fx, tone(659, 1.2, 3), l['at'] - 1.6, .12); put(fx, tone(523, 1.6, 2.6), l['at'] - 1.15, .12)
    sf.write(f'{out}/vo.wav', vo, SR); mu += fx; sf.write(f'{out}/bed.wav', mu * .8, SR)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{out}/vo.wav', '-i', f'{out}/bed.wav', '-filter_complex',
                    '[0]highpass=f=70,asplit[a][k];[1][k]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[d];[a][d]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.2:LRA=9,aresample=48000[o]', '-map', '[o]', f'{out}/mix.wav'], check=True)


def main():
    ep, vd, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); L = script(ep); cfg = json.load(open(f'{ep}/shots.json', encoding='utf-8')); S = cfg['scenes']; t = .35; used = {}
    for i, l in enumerate(L):
        s = S[l['scene']]; l['art'], l['tone'] = s['art'], s['tone']; cams = s['cam'].get(l['who'], s['cam'].get('*')); k = (l['scene'], l['who'] if l['who'] in s['cam'] else '*'); l['cam'] = cams[used.get(k, 0) % len(cams)]; used[k] = used.get(k, 0) + 1
        l.update(cfg.get('lines', {}).get(str(i), {})); l['y'] = sf.read(f'{vd}/line{i}.wav', dtype='float32')[0]
        new = i and (L[i - 1]['scene'] != l['scene']); t += (.55 if new else 0) + l.get('before', 0); l['at'] = t; l['end'] = t + len(l['y']) / SR
        t = l['end'] + l.get('gap', .3 if i + 1 < len(L) and L[i + 1]['who'] != l['who'] else .38)
    shots = []                                                   # one camera set-up per line, plus the "cuts" inside a line: [first words, art, cam]
    for i, l in enumerate(L):
        a = l['at'] - .2; shots.append({'at': a, 'art': l['art'], 'cam': l['cam'], 'out': l.get('out'), 'fade': .5 if i and l['scene'] != L[i - 1]['scene'] else 0})
        for w, art, cam in l.get('cuts', []): shots.append({'at': l['at'] + (l['end'] - l['at']) * l['say'].index(w) / len(l['say']) - .1, 'art': art, 'cam': cam, 'out': 0, 'fade': 0})
    dur = t + 2.0; sound(L, S, dur, out)
    art = {a: cv2.imread(f'{ep}/art/{a}.jpg') for a in {c['art'] for c in shots}}
    def bright(a, goal=.46):   # every picture is lifted to the brightness of a TV drama (the owner's viewers watch on phones)
        m = a.mean() / 255; g = min(1, max(.5, np.log(goal) / np.log(m))) if 0 < m < 1 else 1; return (255 * (np.arange(256) / 255) ** g).astype(np.uint8)[a]
    art = {k: bright(v) for k, v in art.items()}
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); vig = (1 - .16 * np.clip((xx / W - .5) ** 2 * 1.5 + (yy / H - .5) ** 2 * 1.7, 0, 1))[..., None]; dark = np.linspace(0, .42, 330)[:, None, None].astype(np.float32)
    subs = []
    for l in L:
        c = chunks(l['say']); a = l['at']; tot = sum(len(x) for x in c)
        for x in c: z = a + (l['end'] - l['at']) * len(x) / tot; subs.append((a, z + (.3 if x is c[-1] else 0), [(x, (W // 2, 960), 100, COL[l['who']], 'NotoSansCJK-Black.ttc', 'mm')])); a = z
    label = text_layer([('지어낸 이야기 · AI 그림과 음성', (44, 1046), 34, (255, 255, 255, 200), 'NotoSansCJK-Medium.ttc', 'lm')])
    y0, y1, c, al = label; x1 = int(np.where(al[..., 0].max(0) > 0)[0].max()) + 16; box = np.zeros_like(al); box[:, 28:x1] = .62; label = (y0, y1, c * al + 14 * (1 - al), np.maximum(al, box))   # a dark plate: readable on any picture
    cards = [(l['at'] + l.get('card_at', 0), l['end'] + .3, text_layer([(x, (W // 2, 250 + 110 * j), 84 if j == 0 else 60, (255, 222, 110) if j == 0 else (255, 255, 255), 'NotoSansCJK-Black.ttc', 'mm') for j, x in enumerate(l['card'])])) for l in L if l.get('card')]
    ease = lambda x: min(1, max(0, x)) ** 2 * (3 - 2 * min(1, max(0, x)))
    def shot(l, t, nxt):
        A = art[l['art']]; ah, aw = A.shape[:2]; x, y, z = l['cam'][:3]; q = (t - l['at']) / max(3, nxt - l['at']); z *= 1 + .07 * q if not l.get('out') else 1.07 - .07 * q; x += .006 * np.sin(t * .5)
        ch = ah / z; cw = ch * W / H
        if cw > aw: cw = aw; ch = cw * H / W
        cx = min(aw - cw / 2, max(cw / 2, x * aw)); cy = min(ah - ch / 2, max(ch / 2, y * ah)); g = W / cw
        return cv2.warpAffine(A, np.float32([[g, 0, W / 2 - cx * g], [0, g, H / 2 - cy * g]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    def over(im, l, a): y0, y1, c, al = l; im[y0:y1] = im[y0:y1] * (1 - al * a) + c * al * a
    N = int(dur * FPS); k = si = 0; cur = (None, None); qa = []; marks = {int((c['at'] + 1) * FPS) for c in shots}
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{out}/mix.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '3500k', '-bufsize', '7000k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', f'{out}/video.mp4'], stdin=subprocess.PIPE)
    for f in range(N):
        t = f / FPS
        while k + 1 < len(shots) and t >= shots[k + 1]['at']: k += 1
        c = shots[k]; nx = shots[k + 1]['at'] if k + 1 < len(shots) else dur; im = shot(c, t, nx).astype(np.float32); q = (t - c['at']) / c['fade'] if c['fade'] else 1
        if q < 1: im = im * ease(q) + shot(shots[k - 1], t, c['at']).astype(np.float32) * (1 - ease(q))
        im *= vig; im[H - 330:] *= 1 - dark
        while si + 1 < len(subs) and t >= subs[si + 1][0] - .05: si += 1
        if cur[0] != si: cur = (si, text_layer(subs[si][2]))   # drawn when needed: all at once does not fit in memory
        if subs[si][0] - .05 <= t < subs[si][1]: over(im, cur[1], ease((t - subs[si][0] + .05) / .1))
        if t < 8: over(im, label, ease((8 - t) / .5))
        for a, b, c in cards:
            if a <= t < b: over(im, c, ease((t - a) / .25))
        if t > dur - 1.2: im *= max(0, (dur - t) / 1.2)
        u8 = np.clip(im, 0, 255).astype(np.uint8); ff.stdin.write(u8.tobytes())
        if f in marks: qa.append(cv2.resize(u8, (384, 216), interpolation=cv2.INTER_AREA))
    ff.stdin.close(); ff.wait(); qa += [np.zeros_like(qa[0])] * (-len(qa) % 5); cv2.imwrite(f'{out}/qa.jpg', np.vstack([np.hstack(qa[i:i + 5]) for i in range(0, len(qa), 5)]))
    json.dump([{'i': i, 'at': round(l['at'], 2), 'end': round(l['end'], 2), 'who': l['who'], 'say': l['say']} for i, l in enumerate(L)], open(f'{out}/times.json', 'w'), ensure_ascii=False, indent=0); print(round(dur, 1), 's', len(L), 'lines')


if __name__ == '__main__': main()

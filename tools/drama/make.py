"""Mini drama: painted scenes + camera moves + one-breath voices + sound design (owner 2027-01-01: "난이도 있는걸로 … 신경 써서 만들어").

  python3 tools/drama/make.py CARD.json OUT_DIR

card: {id, title: [l1, l2], foot, ring_scene, scenes: [{art, fx: rain|phone|car|lamp|sun, cam: [[x, y, zoom], [x, y, zoom]]}],
       beats: [{scene, voice, say, cap, who: "narr"|"talk"|"elder", gap: silence after, cam (optional, overrides the scene), fact: [big, small]}]}
cover: a 1080x1920 picture shown for the first 1.5 s (frame 0 = the thumbnail of the short).
cam x, y = centre of the picture shown (0-1), zoom 1 = the full height. AI pictures: painted style, fictional people, never a real face.
"""
import json, os, subprocess, sys
import cv2, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools'))
W, H, FPS, SR = 1080, 1920, 30, 44100
FD = '/usr/share/fonts/opentype/noto/'
def F(s, serif=False): return ImageFont.truetype(FD + ('NotoSerifCJK-Black.ttc' if serif else 'NotoSansCJK-Black.ttc'), s, index=1)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def voices(card, out):
    import qwen_voice as q
    rep = []
    for b in card['beats']:
        if b.get('take'): b['wav'] = os.path.join(ROOT, b['take'])   # an acted take (Gemini TTS), already cut
    for who in dict.fromkeys(b['voice'] for b in card['beats'] if b.get('say') and not b.get('take')):
        idx = [i for i, b in enumerate(card['beats']) if b.get('say') and not b.get('take') and b['voice'] == who]; tag = '|'.join(card['beats'][i]['say'] for i in idx); key = f'{out}/{who}.json'
        if os.path.exists(key) and json.load(open(key))['tag'] == tag: score, heard = json.load(open(key))['res']
        else:
            clips, score, heard = q.lines_in_one_take([card['beats'][i]['say'] for i in idx], who)
            for i, y in zip(idx, clips): sf.write(f'{out}/b{i}.wav', y, SR)
            json.dump({'tag': tag, 'res': [score, heard]}, open(key, 'w'), ensure_ascii=False); q.unload()
        for i in idx: card['beats'][i]['wav'] = f'{out}/b{i}.wav'
        rep.append({'voice': who, 'score': score, 'heard': heard})
    return rep


def layer(draw):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(im, ImageDraw.Draw(im)); a = np.asarray(im).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255


def wrap(d, t, f, w):
    out, cur = [], ''
    for x in t.split(' '):
        n = (cur + ' ' + x).strip()
        if d.textlength(n, font=f) > w and cur: out.append(cur); cur = x
        else: cur = n
    out.append(cur)
    if len(out) == 2:   # two even lines, never one word alone
        ws = t.split(' '); out = min(([' '.join(ws[:i]), ' '.join(ws[i:])] for i in range(1, len(ws))), key=lambda p: abs(d.textlength(p[0], font=f) - d.textlength(p[1], font=f)) + (0 if p[0][-1] in ',.?!' else 120))
    return out


def caption(b, text):
    col = {'narr': (255, 255, 255), 'talk': (255, 255, 255), 'elder': (255, 221, 150)}[b['who']]
    def go(im, d):
        f = F(60, b['who'] == 'narr'); ls = wrap(d, text, f, 860); y = 1420 - (len(ls) - 1) * 42
        for i, l in enumerate(ls): d.text((W / 2, y + i * 86), l, font=f, fill=col, anchor='mm', stroke_width=7, stroke_fill=(12, 10, 14))
    return layer(go)


def title(card, big):
    def go(im, d):
        g = np.zeros((H, W, 4), np.uint8); g[:640, :, 3] = np.linspace(225 if big else 170, 0, 640).astype(np.uint8)[:, None]; im.alpha_composite(Image.fromarray(g))
        a, b = card['title']
        if big:
            d.text((W / 2, 270), a, font=F(96), fill=(255, 255, 255), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0)); d.text((W / 2, 410), b, font=F(132), fill=(255, 214, 92), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
        else: d.text((W / 2, 205), a + ' ' + b, font=F(52), fill=(255, 240, 205), anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
        d.text((W / 2, 1565), card['foot'], font=ImageFont.truetype(FD + 'NotoSansCJK-Bold.ttc', 27, index=1), fill=(255, 255, 255, 190), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 160))
    return layer(go)


def fact(b):
    def go(im, d):
        big, small = b['fact']; fb = F(78); s = 78
        while d.textlength(big, font=fb) > 820: s -= 2; fb = F(s)
        fs = F(46); ls = wrap(d, small, fs, 820); h = 190 + 62 * len(ls); y = b.get('fact_y', 330)
        d.rounded_rectangle([90, y + 10, W - 90, y + h + 10], 40, fill=(0, 0, 0, 90)); d.rounded_rectangle([90, y, W - 90, y + h], 40, fill=(255, 250, 238, 245)); d.rounded_rectangle([90, y, 112, y + h], 11, fill=(214, 74, 46))
        d.text((W / 2, y + 88), big, font=fb, fill=(190, 52, 30), anchor='mm')
        for i, l in enumerate(ls): d.text((W / 2, y + 182 + 62 * i), l, font=fs, fill=(46, 40, 38), anchor='mm')
    return layer(go)


def sound(card, tl, dur, out):
    n = int(dur * SR); rng = np.random.default_rng(5); t = np.arange(n) / SR; vo = np.zeros(n, np.float32); fx = np.zeros(n, np.float32)
    def put(buf, y, at, g=1):
        i = int(at * SR); j = min(n, i + len(y))
        if 0 <= i < n: buf[i:j] += y[:j - i].astype(np.float32) * g
    def band(x, lo, hi):
        f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= (1 / (1 + (lo / np.maximum(q, 1)) ** 4)) * (1 / (1 + (q / hi) ** 4)); return np.fft.irfft(f, len(x))
    def env(kinds, fade=.5):
        e = np.zeros(n)
        for s in tl['scenes']:
            if s['fx'] in kinds: e = np.maximum(e, np.clip((t - s['t0'] + fade) / fade, 0, 1) * np.clip((s['t1'] + fade - t) / fade, 0, 1))
        return e
    noise = rng.standard_normal(n); rain = band(noise, 900, 7000); rain /= np.abs(rain).max(); drops = band(noise * (rng.random(n) > .9993) * 12, 1200, 5000)
    fx += (rain * .10 + drops * .05) * env(['phone']) + (band(noise, 300, 1600) / 3 * .10 + drops * .09) * env(['car'])
    rumble = band(rng.standard_normal(n), 35, 110); fx += rumble / np.abs(rumble).max() * .22 * env(['car']) * (1 + .25 * np.sin(t * 1.7))
    for s in tl['scenes']:
        if s['fx'] == 'phone':   # a phone buzzing on a wooden counter
            for k in range(4):
                for p in (0, .42):
                    at = s['t0'] + .05 + 1.55 * k + p; L = int(.32 * SR); u = np.arange(L) / SR
                    if at + .3 < s['t1']: put(fx, (np.sign(np.sin(2 * np.pi * 148 * u)) * .5 + np.sin(2 * np.pi * 296 * u) * .3) * np.sin(np.pi * u / .32) ** .4 * (1 + .3 * np.sin(2 * np.pi * 31 * u)), at, .09)
        if s['fx'] == 'lamp' and s.get('tick'):
            k = s['t0'] + .5
            while k < s['t1']: u = np.arange(int(.03 * SR)) / SR; put(fx, np.sin(2 * np.pi * 2300 * u) * np.exp(-u * 260), k, .035); k += 1
        if s.get('door'):
            u = np.arange(int(.5 * SR)) / SR; put(fx, band(rng.standard_normal(len(u)), 200, 1500) * np.sin(np.pi * u / .5) ** 2, s['t0'] - .35, .35); put(fx, np.sin(2 * np.pi * 70 * u) * np.exp(-u * 18), s['t0'] + .1, .5)
    import importlib.util as iu
    sp = iu.spec_from_file_location('silver', os.path.join(ROOT, 'silver', 'make.py')); sm = iu.module_from_spec(sp); sp.loader.exec_module(sm)
    m0 = next(s['t0'] for s in tl['scenes'] if s.get('music')); mus = np.zeros(n, np.float32); y = sm.music(dur - m0 + .1); put(mus, y * np.clip(np.arange(len(y)) / SR / 2.5, 0, 1), m0, .30)
    pad = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((110, 0), (164.8, 1), (220, 2))) / 3 * np.clip((m0 + 1 - t) / 2, 0, 1) * np.clip(t / 1.5, 0, 1) * (1 + .2 * np.sin(t * .9)); mus += pad.astype(np.float32) * .035
    for b in card['beats']:
        if b.get('wav'): y = sf.read(b['wav'])[0]; v = y[np.abs(y) > .02]; put(vo, y * (.13 / float(np.sqrt((v ** 2).mean()))), b['at'])
        if b.get('fact'): u = np.arange(int(.9 * SR)) / SR; put(fx, (np.sin(2 * np.pi * 784 * u) + .5 * np.sin(2 * np.pi * 1175 * u)) * np.exp(-u * 5.5), b['at'], .05)
    sf.write(f'{out}/vo.wav', vo, SR); sf.write(f'{out}/bed.wav', fx + mus, SR)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{out}/vo.wav', '-i', f'{out}/bed.wav', '-filter_complex',
                    '[0]aecho=0.9:0.5:23|41:0.10|0.06[v];[v]asplit[a][k];[1]volume=0.42[b];[b][k]sidechaincompress=threshold=0.03:ratio=2.5:attack=80:release=900[d];[a][d]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1:LRA=11,aresample=48000[o]', '-map', '[o]', f'{out}/mix.wav'], check=True)


def main():
    card = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); rep = voices(card, out)
    t, B = card.get('lead', .5), card['beats']
    for b in B: b['at'] = t; b['end'] = t + (len(sf.read(b['wav'])[0]) / SR if b.get('wav') else 0); t = b['end'] + b.get('gap', .35)
    dur = round(t + card.get('tail', 1.2), 2); S = card['scenes']; tl = {'scenes': S}
    for k, s in enumerate(S): s['t0'] = 0 if k == 0 else min(b['at'] for b in B if b['scene'] == k) - s.get('early', .25)
    for k, s in enumerate(S): s['t1'] = S[k + 1]['t0'] if k + 1 < len(S) else dur
    sound(card, tl, dur, out)
    art = [cv2.imread(os.path.join(ROOT, s['art'])) for s in S]; caps = {i: [(caption(b, x), len(x)) for x in b['cap'].split(' | ')] for i, b in enumerate(B) if b.get('cap')}; facts = {i: fact(b) for i, b in enumerate(B) if b.get('fact')}
    tb, ts = title(card, True), title(card, False); rng = np.random.default_rng(3); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = (1 - .42 * np.clip(((xx / W - .5) ** 2 * 1.6 + (yy / H - .5) ** 2 * 1.5), 0, 1))[..., None]; grain = [rng.normal(0, 2.0, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    streaks = [(rng.random() * W, rng.random() * H, .7 + rng.random() * .6) for _ in range(70)]; motes = [(rng.random() * W, rng.random() * H, rng.random() * 6, 2 + rng.random() * 4) for _ in range(38)]
    def shot(k, t):
        s = S[k]; A = art[k]; ah, aw = A.shape[:2]; seg = [b for b in B if b['scene'] == k and b.get('cam')]; cams, a, z = s['cam'], s['t0'], s['t1']
        for i, b in enumerate(seg):
            if t >= b['at'] - .15: cams, a, z = b['cam'], b['at'] - .15, (seg[i + 1]['at'] - .15 if i + 1 < len(seg) else s['t1'])
        q = ease((t - a) / max(.1, z - a + .4)); x, y, zm = [cams[0][j] + (cams[1][j] - cams[0][j]) * q for j in range(3)]
        x += .0016 * np.sin(t * 1.1); y += .0016 * np.sin(t * 1.7)   # a hand-held breath
        if s['fx'] == 'car': y += .0022 * np.sin(t * 7.3) + .0015 * np.sin(t * 11.9)
        ring = s['fx'] == 'phone' and ((t - s['t0'] - .05) % 1.55) % .42 < .32 and (t - s['t0'] - .05) % 1.55 < .8
        if ring: x += .0009 * np.sin(t * 190)
        ch = ah / zm; cw = ch * W / H; cx = min(aw - cw / 2, max(cw / 2, x * aw)); cy = min(ah - ch / 2, max(ch / 2, y * ah)); g = H / ch
        M = np.float32([[g, 0, W / 2 - cx * g], [0, g, H / 2 - cy * g]]); im = cv2.warpAffine(A, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        if s['fx'] == 'phone':
            px, py = (s['glow'][0] * aw - cx) * g + W / 2, (s['glow'][1] * ah - cy) * g + H / 2; r = np.exp(-(((xx - px) / 360) ** 2 + ((yy - py) / 300) ** 2))[..., None]; im += r * np.float32([95, 78, 30]) * ((.9 if ring else .35) + .08 * np.sin(t * 9))
        if s['fx'] == 'car':
            p = (t * .42) % 1; r = np.exp(-((xx - yy * .25 - (p * 2.1 - .6) * W) / 210) ** 2)[..., None]; im += r * np.float32([38, 88, 140]) * .55 * np.sin(np.pi * p)
            ov = np.zeros((H, W), np.uint8)
            for sx, sy, v in streaks: y1 = (sy + t * 900 * v) % (H + 200) - 100; x1 = sx - (y1 - sy) * .05; cv2.line(ov, (int(x1), int(y1)), (int(x1 - 5), int(y1 + 62 * v)), 120, 2, cv2.LINE_AA)
            im += cv2.GaussianBlur(ov, (3, 3), 0).astype(np.float32)[..., None] * .32
        if s['fx'] in ('lamp', 'sun'):
            im *= 1 + .012 * np.sin(t * 5.1) * np.sin(t * 2.3)
            if s['fx'] == 'sun': r = np.clip(1 - np.abs((xx * .8 + yy * .5) / W - 1.25) * 1.5, 0, 1)[..., None]; im += r * np.float32([60, 110, 140]) * (.22 + .1 * np.sin(t * .8))
            ov = np.zeros((H, W), np.uint8)
            for mx, my, ph, sz in motes: cv2.circle(ov, (int((mx + 26 * np.sin(t * .5 + ph)) % W), int((my - t * 14) % H)), int(sz), int(60 + 50 * np.sin(t * 1.3 + ph)), -1, cv2.LINE_AA)
            im += cv2.GaussianBlur(ov, (0, 0), 2.5).astype(np.float32)[..., None] * np.float32([.45, .75, 1])
        return im
    def over(im, l, a=1, dy=0):
        c, al = l
        if dy: c, al = np.roll(c, dy, 0), np.roll(al, dy, 0).reshape(H, W, 1)
        return im * (1 - al * a) + c * al * a
    N = int(dur * FPS); marks = {min(N - 1, int((b['at'] + min(1, (b['end'] - b['at']) * .6)) * FPS)) for b in B} | {0}; shots = []; T_END = S[1]['t0'] - .1
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', f'{out}/mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '5200k', '-bufsize', '8000k',
                           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', f'{out}/video.mp4'], stdin=subprocess.PIPE)
    cover = cv2.imread(os.path.join(ROOT, card['cover'])) if card.get('cover') else None
    for f in range(N):
        t = f / FPS; k = max(i for i, s in enumerate(S) if t >= s['t0']); im = shot(k, t); q = (t - S[k]['t0']) / S[k].get('fade', .35)
        if k and q < 1: im = im * ease(q) + shot(k - 1, t) * (1 - ease(q))
        im = np.clip(im, 0, 255) * vig + cv2.resize(grain[f % 6], (W, H))[..., None]
        im = over(im, tb, ease((T_END + .3 - t) / .4)) if t < T_END + .3 else over(im, ts, ease((t - T_END - .3) / .4))
        for i, b in enumerate(B):
            e = b['end'] + min(.35, b.get('gap', .35))
            if i in facts and b['at'] - .1 <= t < b.get('fact_end', e): u = (t - b['at'] + .1) / .3; im = over(im, facts[i], ease(u), int(-50 * (1 - ease(u))))
            if i in caps and b['at'] - .08 <= t < e:
                a = b['at']; tot = sum(n for _, n in caps[i])
                for j, (l, n) in enumerate(caps[i]):
                    z = a + (b['end'] - b['at']) * n / tot
                    if a - .08 <= t and (t < z - .08 or j == len(caps[i]) - 1): im = over(im, l, ease((t - a + .08) / .16)); break
                    a = z
        if cover is not None and t < 1.5:
            z = 1 + .03 * t; c = cv2.warpAffine(cover, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .45 * (1 - z)]]), (W, H)); a = ease((1.5 - t) / .2); im = c * a + np.clip(im, 0, 255) * (1 - a)
        if t > dur - .5: im *= max(0, (dur - t) / .5)
        u8 = np.clip(im, 0, 255).astype(np.uint8); ff.stdin.write(u8.tobytes())
        if f in marks: shots.append(cv2.resize(u8, (270, 480), interpolation=cv2.INTER_AREA))
    ff.stdin.close(); ff.wait(); c = 6; shots += [np.zeros_like(shots[0])] * (-len(shots) % c); cv2.imwrite(f'{out}/qa.jpg', np.vstack([np.hstack(shots[i:i + c]) for i in range(0, len(shots), c)]))
    m = {'id': card['id'], 'duration': dur, 'voices': rep, 'qa_pass': all(r['score'] >= .93 for r in rep)}; json.dump(m, open(f'{out}/manifest.json', 'w'), ensure_ascii=False, indent=1); print(json.dumps(m, ensure_ascii=False))


if __name__ == '__main__': main()

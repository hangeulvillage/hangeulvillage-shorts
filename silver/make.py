"""은빛이야기 senior shorts: one licensed stock clip (Pexels) + a calm story narration + action captions + a title on top.

Owner 2026-12-24: make a views-first senior shorts channel on the existing 은빛이야기 channel, modelled on the reference
video's format (calm long takes, plain "what happens" captions, a warm last line, big two-line title on top, 15-25 s).
Only footage we are licensed to use (Pexels / our own); never other creators' videos.

usage: python3 silver/make.py CARD.json OUT_DIR
card: {"id", "clip": path, "start": s, "end": s, "title": [line1, line2_accent], "voice": "sohee", "tempo": 1.0,
       "lines": [{"t": s, "cap": "line a / line b", "say": "spoken text"}], "credit": "Pexels: <author> / video <id>",
       "shift_y": optional px to move the picture down so faces are not under the title}
"""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
W, H, SR = 1080, 1920, 44100
FD = '/usr/share/fonts/opentype/noto/'
FONT = {'B': (FD + 'NotoSansCJK-Black.ttc', 1), 'D': (FD + 'NotoSansCJK-Bold.ttc', 1)}
ACCENT = (255, 214, 102)       # warm yellow for the second title line
CAP_W = 820                    # Shorts safe zone: right-side buttons and bottom 20 % stay clear


def F(k, s): return ImageFont.truetype(FONT[k][0], s, index=FONT[k][1])


def fit(txt, k, size, maxw, minsize):
    d = ImageDraw.Draw(Image.new('RGB', (8, 8)))
    while size > minsize and d.textlength(txt, font=F(k, size)) > maxw: size -= 2
    return size


def title_layer(l1, l2):
    """Top gradient + two-line title (line 2 in the accent colour), y 190-470 (below the search bar)."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = np.zeros((H, W, 4), np.uint8); a = np.clip(np.linspace(215, 0, 620), 0, 255).astype(np.uint8)
    g[:620, :, 3] = a[:, None]; im = Image.alpha_composite(im, Image.fromarray(g))
    d = ImageDraw.Draw(im)
    for txt, y, col, size in ((l1, 255, (255, 255, 255), 84), (l2, 385, ACCENT, 112)):
        s = fit(txt, 'B', size, 960, 48)
        d.text((W / 2, y), txt, font=F('B', s), fill=col, anchor='mm', stroke_width=5, stroke_fill=(0, 0, 0))
    return im


def caption_layer(cap):
    """Two short lines max (split on ' / '), white bold on a soft dark box, centred at y ~1445 (below faces, above the Shorts UI)."""
    lines = [x.strip() for x in cap.split('/')][:2]
    s = min(fit(l, "D", 66, CAP_W, 44) for l in lines); lh = int(s * 1.38)
    d0 = ImageDraw.Draw(Image.new('RGB', (8, 8))); tw = max(d0.textlength(l, font=F('D', s)) for l in lines)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y0 = 1445 - (len(lines) - 1) * lh / 2
    d.rounded_rectangle([W / 2 - tw / 2 - 34, y0 - lh / 2 - 18, W / 2 + tw / 2 + 34, y0 + (len(lines) - 0.5) * lh + 18], 26, fill=(0, 0, 0, 150))
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + i * lh), l, font=F('D', s), fill=(255, 255, 255), anchor='mm')
    return im


def serif(s): return ImageFont.truetype(FD + 'NotoSerifCJK-Bold.ttc', s, index=1)


def letter_layer(lines, k, y=972):
    """Look "letter" (2027-01-01): no title on top; a handwritten-style note on cream paper fills up line by line."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([88, 988, 952, 1528], 14, fill=(0, 0, 0, 70)); d.rounded_rectangle([80, 972, 944, 1512], 14, fill=(255, 250, 236, 244))
    for j in range(6): d.line([130, 1068 + j * 80, 894, 1068 + j * 80], fill=(226, 208, 178, 255), width=3)
    for j, t in enumerate(lines[:k + 1]):
        s = 54
        while d.textlength(t, font=serif(s)) > 750: s -= 2
        d.text((136, 1034 + j * 80), t, font=serif(s), fill=(66, 46, 34) if j < k else (176, 62, 40), anchor='lm')
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); out.paste(im, (0, y - 972))
    return out


def music(dur):
    """Soft, slow original piano-like arpeggio (no third-party music)."""
    n = int(dur * SR); out = np.zeros(n, np.float32); bpm = 66; beat = 60 / bpm
    chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
    t = 0.0; k = 0
    while t < dur:
        ch = chords[(k // 4) % 4]; f = ch[k % 3] * (2 if k % 4 == 3 else 1)
        L = int(beat * 2.2 * SR); tt = np.arange(L) / SR
        tone = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 2.2) * 0.22
        i = int(t * SR); j = min(n, i + L); out[i:j] += tone[:j - i]
        if k % 4 == 0:
            L2 = int(beat * 4 * SR); t2 = np.arange(L2) / SR
            pad = np.sin(2 * np.pi * ch[0] / 2 * t2) * np.exp(-t2 * 0.6) * 0.18
            j2 = min(n, i + L2); out[i:j2] += pad[:j2 - i]
        t += beat / 2; k += 1
    fade = int(1.2 * SR); out[-fade:] *= np.linspace(1, 0, fade); out[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
    return out


def main():
    card = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    import qwen_voice
    # 1) voice per line, laid on the timeline (a line starts at its t or 0.3 s after the previous one ends)
    takes, t_prev_end = [], 0.0
    tone = card.get('voice') if card.get('voice') in ('calm', 'daughter', 'elder') else None
    ready = all(os.path.exists(f'{out}/line{i}.txt') and open(f'{out}/line{i}.txt', encoding='utf-8').read() == l['say'] for i, l in enumerate(card['lines']))  # acted take (tools/acted_voice.py)
    if tone and not ready:  # the whole text in one breath, cut at its pauses (2027-01-01: separate lines jumped in pitch)
        clips, score, heard = qwen_voice.lines_in_one_take([l['say'] for l in card['lines']], tone); qwen_voice.unload()
        if score < 0.9: sys.exit(f'voice check {score}: heard {heard}')
        for i, (l, y) in enumerate(zip(card['lines'], clips)): sf.write(f'{out}/line{i}.wav', y, SR); open(f'{out}/line{i}.txt', 'w', encoding='utf-8').write(l['say'])
    for ln in card['lines']:
        cache = f"{out}/line{len(takes)}.wav"; key = f"{out}/line{len(takes)}.txt"
        if os.path.exists(cache) and os.path.exists(key) and open(key, encoding='utf-8').read() == ln['say']:
            w = sf.read(cache, dtype='float32')[0]
        else:
            w = qwen_voice.synth(ln['say'], voice=card.get('voice', 'sohee'), tempo=card.get('tempo', 1.0))
            sf.write(cache, w, SR); open(key, 'w', encoding='utf-8').write(ln['say'])
        t0 = max(ln['t'], t_prev_end + 0.3); takes.append((t0, w)); t_prev_end = t0 + len(w) / SR
        ln['_t0'], ln['_t1'] = t0, t_prev_end
    seg = card['end'] - card['start']; dur = round(min(seg, max(t_prev_end + 1.3, 12.0)), 2)
    if t_prev_end + 0.8 > seg: print(f'WARN: narration {t_prev_end:.1f}s is longer than the clip segment {seg:.1f}s')
    # 2) overlays
    note = card.get('look') == 'letter'
    (Image.new('RGBA', (W, H), (0, 0, 0, 0)) if note else title_layer(*card['title'])).save(f'{out}/title.png')
    sy = int(card.get('shift_y', 0))  # optional: move the picture down (black band on top) when faces sit under the title
    shift = f',pad=1080:{1920 + sy}:0:{sy}:color=black,crop=1080:1920:0:0' if sy else ''
    filt, inputs = [f'[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920{shift},setsar=1,fps=30[v0]', '[v0][1:v]overlay=0:0:shortest=1[v1]'], ['-loop', '1', '-i', f'{out}/title.png']
    last = 'v1'
    for i, ln in enumerate(card['lines']):
        (letter_layer([x['cap'].replace(' / ', ' ') for x in card['lines']], i, card.get('note_y', 972)) if note else caption_layer(ln['cap'])).save(f'{out}/cap{i}.png'); inputs += ['-loop', '1', '-i', f'{out}/cap{i}.png']
        a = ln['_t0'] - 0.1; b = (card['lines'][i + 1]['_t0'] - 0.1) if i + 1 < len(card['lines']) else dur
        filt.append(f'[{i + 2}:v]format=rgba,fade=in:st={a:.2f}:d=0.25:alpha=1[c{i}]')
        filt.append(f"[{last}][c{i}]overlay=0:0:shortest=1:enable='between(t,{a:.2f},{b:.2f})'[v{i + 2}]"); last = f'v{i + 2}'
    # 3) audio: narration + soft music
    n = int(dur * SR); voice = np.zeros(n, np.float32)
    for t0, w in takes:
        i = int(t0 * SR); j = min(n, i + len(w)); voice[i:j] += w[:j - i]
    mix = voice * 1.0 + music(dur) * card.get('music', 0.34 if tone else 0.55)
    mix = mix / max(1.0, np.abs(mix).max() / 0.95)
    sf.write(f'{out}/mix.wav', mix, SR)
    loop = [] if seg >= dur else ['-stream_loop', '-1']
    cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + loop + ['-ss', str(card['start']), '-t', str(dur), '-i', card['clip']] + inputs + \
          ['-i', f'{out}/mix.wav', '-filter_complex', ';'.join(filt), '-map', f'[{last}]', '-map', f'{len(card["lines"]) + 2}:a',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
           '-t', str(dur), '-movflags', '+faststart', f'{out}/video.mp4']
    subprocess.run(cmd, check=True)
    # 4) QA sheet: one frame per caption
    shots = []
    for i, ln in enumerate(card['lines']):
        p = f'{out}/qa{i}.jpg'; tq = min(dur - 0.1, ln['_t0'] + 0.8)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{tq:.2f}', '-i', f'{out}/video.mp4', '-frames:v', '1', '-vf', 'scale=270:-1', p], check=True)
        shots.append(Image.open(p))
    sheet = Image.new('RGB', (270 * len(shots), 480)); [sheet.paste(s, (270 * i, 0)) for i, s in enumerate(shots)]
    sheet.save(f'{out}/qa.jpg')
    print(json.dumps({'ok': True, 'duration': dur, 'narration_end': round(t_prev_end, 2), 'video': f'{out}/video.mp4'}, ensure_ascii=False))


if __name__ == '__main__':
    main()

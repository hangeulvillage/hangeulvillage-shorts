"""Long-form -> Shorts recut (owner approved 2026-12-15, proposal 2).

Each middle chapter of a finished long-form becomes one 9:16 short (<= 58 s, cut at a sentence end):
the 16:9 video in the middle, the chapter hook on top, "전체 영상" pointer at the bottom. Same voice, music and captions,
so no new facts and no new rendering of the voice.

No repeats (owner 2026-12-15): a chapter whose program already had its own short (radar/cards) is skipped,
unless the run passes --allow-covered (only with the owner's OK).

Usage: python3 radar/recut.py LONGFORM_CARD.json LONGFORM_OUT_DIR RECUT_OUT_DIR [--max 58] [--allow-covered]
Writes short_<n>.mp4 + short_<n>.json ({title, description, chapter, start, end, covered_by}) and recut.json (summary).
"""
import argparse, json, os, re, subprocess, sys
import soundfile as sf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import longform as lf  # noqa: E402
from validate_card import CARDS_DIR, program_key  # noqa: E402

W, H = 1080, 1920


def line_times(card, lf_out):
    """Start/end/chapter of every narration line: from manifest 'lines', or rebuilt from the voice files (renders before 12-15)."""
    man = json.load(open(os.path.join(lf_out, 'manifest.json')))
    if man.get('lines'):
        return man['lines']
    work, out, t, n = os.path.join(lf_out, 'work'), [], 0.0, 0
    for ci, ch in enumerate(card['chapters']):
        for sl in ch['slides']:
            for _ in sl['say']:
                d = sf.info(os.path.join(work, f'v{n:03d}.wav')).duration; n += 1
                out.append([round(t, 3), round(t + d, 3), ci]); t += d + 0.35
            t += 0.4
    return out


def covered_by(chapter):
    """Earlier short-form cards about the same program as this chapter (chapter 'program' field, else its title)."""
    key = program_key({'program': chapter.get('program') or chapter['title']})
    hits = []
    for f in sorted(os.listdir(CARDS_DIR)):
        if f.endswith('.json'):
            c = json.load(open(os.path.join(CARDS_DIR, f)))
            if c.get('format') != 'ranking' and key and key in program_key(c):
                hits.append(c['id'])
    return hits


def frame(card, chapter_title, n):
    lf.S.update(lf.STYLES.get(card.get('style', 'paper'), lf.STYLES['paper']))
    S = lf.S; im = Image.new('RGB', (W, H), S['bg']); d = ImageDraw.Draw(im)
    top = f'2027 달라지는 {chapter_title}'
    d.rectangle([0, 0, W, 520], fill=S['bg2'])
    d.text((W // 2, 250), top, font=lf.F('B', lf.fit(top, 'B', 92, W - 120)), fill=S['fg'], anchor='mm')
    sub = '12월 확정 예산 기준' if card.get('kind') == 'changes' else card.get('title', '')[:24]
    d.text((W // 2, 380), sub, font=lf.F('D', lf.fit(sub, 'D', 52, W - 160)), fill=S['acc'], anchor='mm')
    d.rectangle([0, 1430, W, H], fill=S['card'])
    d.text((W // 2, 1560), '전체 영상은 채널 롱폼에서', font=lf.F('B', 64), fill=S['cardfg'], anchor='mm')
    d.text((W // 2, 1660), f'{n}개 지원금을 한 번에 정리했어요', font=lf.F('D', 46), fill=S['cardsub'], anchor='mm')
    return im


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('card'); ap.add_argument('lf_out'); ap.add_argument('out')
    ap.add_argument('--max', type=float, default=58.0); ap.add_argument('--allow-covered', action='store_true')
    a = ap.parse_args()
    card = json.load(open(a.card)); os.makedirs(a.out, exist_ok=True)
    lines = line_times(card, a.lf_out); video = os.path.join(a.lf_out, 'video.mp4')
    mids = list(range(1, len(card['chapters']) - 1)); summary = []
    for ci in mids:
        ch = card['chapters'][ci]; cov = covered_by(ch)
        row = {'chapter': ch['title'], 'covered_by': cov}
        if cov and not a.allow_covered:
            row['skipped'] = 'program already had its own short (no-repeats rule)'; summary.append(row); continue
        ls = [l for l in lines if l[2] == ci]
        start, end = ls[0][0], ls[0][1]
        for l in ls[1:]:
            if l[1] - start > a.max: break
            end = l[1]
        end = min(end + 0.4, start + a.max + 0.4)
        n = len(summary) + 1
        bgp = os.path.join(a.out, f'bg_{n}.png'); frame(card, ch['title'], len(mids)).save(bgp)
        mp4 = os.path.join(a.out, f'short_{n}.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{start:.3f}', '-t', f'{end - start:.3f}', '-i', video,
                        '-loop', '1', '-i', bgp, '-filter_complex',
                        f'[0:v]scale={W}:-2[v];[1:v][v]overlay=0:{520 + (910 - 608) // 2}:shortest=1,fps=30,format=yuv420p,'
                        f'fade=t=out:st={end - start - 0.3:.3f}:d=0.3[o];[0:a]afade=t=out:st={end - start - 0.3:.3f}:d=0.3[a]',
                        '-map', '[o]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-c:a', 'aac',
                        '-b:a', '160k', '-movflags', '+faststart', mp4], check=True)
        title = f'2027년 {ch["title"]} 이렇게 달라져요 #shorts'
        meta = {'title': title, 'chapter': ch['title'], 'start': start, 'end': round(end, 3), 'covered_by': cov,
                'description': f'{card["title"]} 중 "{ch["title"]}" 부분이에요.\n전체 영상: (LONG_VIDEO_URL)\n출처: {card.get("source", "")}'}
        json.dump(meta, open(os.path.join(a.out, f'short_{n}.json'), 'w'), ensure_ascii=False, indent=1)
        row.update(file=mp4, seconds=round(end - start, 1)); summary.append(row)
    json.dump(summary, open(os.path.join(a.out, 'recut.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()

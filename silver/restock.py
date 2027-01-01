"""Fetch candidate clips for 은빛이야기 from the official Pixabay API. Runs on GitHub Actions (silver-restock.yml), not on the PC.

Candidates land in silver/stock/<px id>.mp4 + .jpg (contact sheet) + stock.json. They are NOT usable yet: a Claude run looks
at the sheet and moves the good ones to silver/clips (see silver/README.md "Automatic restock").
  python3 silver/restock.py                  top up themes that are short of clips
  python3 silver/restock.py --count 1 --theme pet   force
"""
import argparse, json, os, pathlib, re, subprocess, sys, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
STOCK, CLIPS = ROOT / 'stock', ROOT / 'clips' / 'clips.json'
INDEX = STOCK / 'stock.json'
QUERIES = {
    'grandchild': ['grandmother', 'grandfather', 'grandparents', 'grandson', 'granddaughter', 'grandma', 'elderly child'],
    'pet': ['senior dog owner', 'elderly woman dog', 'old man dog', 'elderly cat'],
    'fun': ['senior dancing', 'elderly playing', 'happy senior', 'old man', 'elderly man', 'senior exercise'],
    'mother': ['mother adult daughter', 'mother daughter talking'],
    'daily': ['elderly woman', 'old woman', 'senior woman', 'elderly cooking', 'senior gardening'],
    'couple': ['elderly couple', 'senior couple', 'old couple walking'],
}
SENIOR = re.compile(r'\b(grandm\w*|grandp\w*|grandf\w*|elderly|elder|elders|senior|seniors|pensioners?|old[ -](man|woman|couple|people|age|lady))\b')
NEED = {'pet': re.compile(r'\b(dogs?|cats?|pupp\w+|kittens?)\b'), 'mother': re.compile(r'\bdaughter\b')}   # every other theme needs a senior tag
SKIP = re.compile(r'\b(hospital|medical|dementia|alzheimers?|club|war memorial|funeral)\b')   # not a warm family short
MIN_PER_THEME, MAX_PENDING = 3, 8
MIN_S, MAX_S, KEEP_S = 12, 90, 30


def api(q, key):
    url = 'https://pixabay.com/api/videos/?' + urllib.parse.urlencode(
        dict(key=key, q=q, video_type='film', safesearch='true', per_page=50))
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'silver-restock'}), timeout=60) as r:
            return json.load(r)['hits']
    except urllib.error.HTTPError as e:  # never print the URL: it holds the key
        sys.exit(f'Pixabay API error {e.code}: {e.read(200).decode("utf8", "replace").replace(key, "***")}')


def best_file(hit):
    """Smallest file that still fills 1080x1920 after the centre crop, or None."""
    ok = [v for v in hit['videos'].values() if v.get('url') and v['height'] and min(v['width'] / 1080, v['height'] / 1920) >= 0.66]
    return min(ok, key=lambda v: v['width'] * v['height']) if ok else None


def senior(hit):
    return bool(SENIOR.search(hit['tags'].lower()))


def fits(hit, theme):
    t = hit['tags'].lower()
    return bool(NEED.get(theme, SENIOR).search(t)) and not SKIP.search(t)


def fetch(hit, v, theme):
    pid = f"px{hit['id']}"
    raw, out, sheet = STOCK / f'{pid}.tmp.mp4', STOCK / f'{pid}.mp4', STOCK / f'{pid}.jpg'
    try:
        req = urllib.request.Request(v['url'], headers={'User-Agent': 'silver-restock'})
        with urllib.request.urlopen(req, timeout=300) as r, open(raw, 'wb') as f:
            while chunk := r.read(1 << 20):
                f.write(chunk)
        ff = ['ffmpeg', '-v', 'error', '-y', '-i']
        subprocess.run(ff + [str(raw), '-t', str(KEEP_S), '-an', '-vf',
                       'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30', '-c:v', 'libx264',
                       '-pix_fmt', 'yuv420p', '-crf', '24', '-preset', 'veryfast', '-maxrate', '4M', '-bufsize', '8M',
                       '-movflags', '+faststart', str(out)], check=True)
        subprocess.run(ff + [str(out), '-vf', 'fps=1/3,scale=216:-1,tile=5x2', '-frames:v', '1', str(sheet)], check=True)
    except (subprocess.CalledProcessError, OSError) as e:
        print(f'{pid}: failed ({type(e).__name__})')
        out.unlink(missing_ok=True); sheet.unlink(missing_ok=True)
        return None
    finally:
        raw.unlink(missing_ok=True)
    return dict(id=pid, theme=theme, len=min(hit['duration'], KEEP_S), tags=hit['tags'], author=hit['user'], page=hit['pageURL'],
                portrait=v['height'] > v['width'], source='pixabay', status='pending', senior_tag=senior(hit))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--count', type=int, default=0)
    ap.add_argument('--theme', default='', choices=['', *QUERIES])
    ap.add_argument('--survey', action='store_true', help='only count what Pixabay has per theme, download nothing')
    a = ap.parse_args()
    key = os.environ.get('PIXABAY_API_KEY', '').strip()
    if not key:
        sys.exit('PIXABAY_API_KEY is missing')
    STOCK.mkdir(exist_ok=True)
    idx = json.loads(INDEX.read_text()) if INDEX.exists() else {'clips': []}
    pending = [c for c in idx['clips'] if c['status'] == 'pending']
    have = [c['theme'] for c in json.loads(CLIPS.read_text())['clips'] if not c.get('used_for')] + [c['theme'] for c in pending]
    if a.count:
        plan = [a.theme or min(QUERIES, key=have.count)] * min(a.count, 6)
    else:
        room = max(0, MAX_PENDING - len(pending))
        plan = sorted((t for t in QUERIES for _ in range(MIN_PER_THEME - have.count(t))), key=have.count)[:min(room, 4)]
    if a.survey:
        out = {}
        for theme, qs in QUERIES.items():
            hits = {h['id']: h for q in qs for h in api(q, key)}.values()
            ok = [h for h in hits if MIN_S <= h['duration'] <= MAX_S and not h.get('isAiGenerated')]
            sen = [h for h in ok if senior(h)]
            out[theme] = dict(found=len(hits), length_ok=len(ok), senior=len(sen), senior_sharp=sum(bool(best_file(h)) for h in sen),
                              sample=[[h['id'], h['duration'], max((v['width'], v['height']) for v in h['videos'].values()), h['tags'][:90]] for h in sen[:12]])
        idx['survey'] = out
        INDEX.write_text(json.dumps(idx, ensure_ascii=False, indent=1) + '\n')
        return
    print('plan:', plan or 'nothing to do')
    seen = {c['id'] for c in idx['clips']}
    for theme in dict.fromkeys(plan):
        need, pool = plan.count(theme), {}
        for q in QUERIES[theme]:
            for h in api(q, key):
                v = best_file(h)
                if v and MIN_S <= h['duration'] <= MAX_S and f"px{h['id']}" not in seen and not h.get('isAiGenerated') \
                        and fits(h, theme):
                    pool.setdefault(h['id'], (h, v))
        ranked = sorted(pool.values(), key=lambda x: (not senior(x[0]), x[1]['height'] <= x[1]['width'], -x[0]['likes']))
        print(f'{theme}: {len(ranked)} candidates, {sum(x[1]["height"] > x[1]["width"] for x in ranked)} portrait')
        idx.setdefault('supply', {})[theme] = dict(left=len(ranked), portrait=sum(x[1]['height'] > x[1]['width'] for x in ranked))
        for h, v in ranked[:need + 3]:
            if not need:
                break
            if c := fetch(h, v, theme):
                idx['clips'].append(c); need -= 1
                print('saved', c['id'], c['tags'])
    INDEX.write_text(json.dumps(idx, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main()

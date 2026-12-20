"""Free stock photos (Pexels License) from the HF dataset ujin-song/pexels-image-60k — the workspace can reach huggingface.co
but not pexels.com. Used for long-form thumbnails and promo samples.

python3 tools/pexels_pick.py search "elderly woman" "house" [--n 8]      -> JSON list of {shard, id, caption}
python3 tools/pexels_pick.py get SHARD ID OUT.jpg                         -> saves the photo (max 1600 px)
The caption index (58k rows) is cached at /tmp/pex/meta.json; it is rebuilt from the parquet files if missing (~slow, once).
"""
import io, json, os, sys

META = '/tmp/pex/meta.json'
REPO = 'datasets/ujin-song/pexels-image-60k/data'


def _files():
    from huggingface_hub import HfFileSystem
    fs = HfFileSystem(); return fs, sorted(fs.ls(REPO, detail=False))


def meta():
    if os.path.exists(META): return json.load(open(META))
    import pyarrow.parquet as pq
    fs, fl = _files(); rows = []
    for k, f in enumerate(fl):
        t = pq.ParquetFile(fs.open(f)).read(columns=['id', 'width', 'height', 'scraped_caption', 'queries']).to_pylist()
        rows += [dict(shard=k, **r) for r in t]
    os.makedirs(os.path.dirname(META), exist_ok=True); json.dump(rows, open(META, 'w')); return rows


def search(words, n=8, landscape=True):
    ws = [w.lower() for w in words]; out = []
    for r in meta():
        text = (r.get('scraped_caption') or '').lower() + ' ' + ' '.join(r.get('queries') or []).lower()
        if all(w in text for w in ws) and (not landscape or r['width'] > r['height']):
            out.append({'shard': r['shard'], 'id': r['id'], 'caption': r.get('scraped_caption')})
            if len(out) >= n: break
    return out


def get(shard, pid, out):
    import pyarrow.parquet as pq
    from PIL import Image
    fs, fl = _files(); pf = pq.ParquetFile(fs.open(fl[int(shard)]))
    for g in range(pf.num_row_groups):
        t = pf.read_row_group(g, columns=['id', 'image']).to_pylist()
        for r in t:
            if r['id'] == int(pid):
                im = Image.open(io.BytesIO(r['image']['bytes'])).convert('RGB'); im.thumbnail((1600, 1600)); im.save(out, quality=90)
                return out
    raise SystemExit(f'photo {pid} not in shard {shard}')


if __name__ == '__main__':
    if sys.argv[1] == 'search':
        args = [a for a in sys.argv[2:] if not a.startswith('--')]
        print(json.dumps(search(args), ensure_ascii=False, indent=1))
    elif sys.argv[1] == 'get':
        print(get(sys.argv[2], sys.argv[3], sys.argv[4]))

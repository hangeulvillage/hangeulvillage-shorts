"""Scene pictures for the long drama pilot (saga/ep01), drawn through GitHub like tools/gemini_tts.py.
Owner 2027-01-02: "일단 한편 만들어봐" = one episode, about 16 pictures, paid from his prepaid Google credit only. More episodes need his yes.
GitHub side: python3 tools/gemini_img.py work   reads picture_jobs/*.json = {"out": "saga/ep01/art", "ref": "cast", "pictures": [{"id", "prompt"}]}
"ref" is drawn first and sent along with every other prompt, so the people stay the same. A picture that exists is never drawn again.
"""
import base64, json, os, subprocess, sys, urllib.error, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemini_tts import JOBS as VOICE, ROOT, _today
MODEL, WON, MAX_TOTAL = 'gemini-2.5-flash-image', 57, 79   # $0.039 a picture; all episodes together: ep01 32, ep02 47 incl. 6 drawn again by mistake (owner 2027-01-02: fix until the test is passed; stay inside the prepaid credit)


def draw(prompt, ref, key):
    parts = [{'text': prompt}] + ([{'inlineData': {'mimeType': 'image/jpeg', 'data': base64.b64encode(open(ref, 'rb').read()).decode()}}] if ref else [])
    body = {'contents': [{'parts': parts}], 'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': '16:9'}}}
    req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent', json.dumps(body).encode(),
                                 {'Content-Type': 'application/json', 'x-goog-api-key': key})
    for p in json.load(urllib.request.urlopen(req, timeout=180))['candidates'][0]['content']['parts']:
        if 'inlineData' in p: return base64.b64decode(p['inlineData']['data'])
    raise ValueError('no picture in the answer')


def work():
    key = os.environ.get('GEMINI_API_KEY', '').strip(); sf, cf = f'{VOICE}/spend.json', f'{ROOT}/picture_jobs/count.txt'
    spend = json.load(open(sf)) if os.path.exists(sf) else {}; n = int(open(cf).read()) if os.path.exists(cf) else 0
    for f in sorted(os.listdir(f'{ROOT}/picture_jobs')):
        if not f.endswith('.json'): continue
        j = json.load(open(f'{ROOT}/picture_jobs/{f}', encoding='utf-8')); out = f"{ROOT}/{j['out']}"; os.makedirs(out, exist_ok=True); err = {}
        for p in sorted(j['pictures'], key=lambda p: p['id'] != j['ref']):
            dst, ref = f"{out}/{p['id']}.jpg", f"{out}/{j['ref']}.jpg"
            if os.path.exists(dst): continue
            if n >= MAX_TOTAL: err[p['id']] = 'picture limit reached'; continue
            if p['id'] != j['ref'] and not os.path.exists(ref): err[p['id']] = 'no reference picture'; continue
            try:
                png = draw(p['prompt'], ref if p['id'] != j['ref'] else None, key); n += 1
                spend[_today()[:6]] = round(spend.get(_today()[:6], 0) + WON, 1)
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'pipe:0', '-q:v', '2', dst], input=png, check=True)
            except urllib.error.HTTPError as e: err[p['id']] = f'HTTP {e.code}: ' + e.read().decode('utf-8', 'replace')[:300]
            except Exception as e: err[p['id']] = f'{type(e).__name__}: {e}'[:300]
        json.dump(err, open(f'{out}/errors.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(spend, open(sf, 'w'), indent=1); open(cf, 'w').write(str(n))


if __name__ == '__main__': work() if sys.argv[1:] == ['work'] else sys.exit(__doc__)

"""Google's acted voices (owner 2027-01-01: "새 성우 적용해줘 두 채널만" = 지원금 레이더 shorts and 은빛이야기 only).
Run: python3 tools/gemini_tts.py record VOICE TEXT_FILE OUT.wav [try number]   (needs push access; no PC, browser or Zapier)

The workspaces cannot reach Google, so GitHub does it, like the Pixabay restock: take() pushes voice_jobs/<id>.json,
.github/workflows/voice.yml runs `python3 tools/gemini_tts.py work` with the repository secret GEMINI_API_KEY and pushes back
<id>.ogg or <id>.err, and take() waits for it. Same text + voice + try = same id, so a re-render costs nothing.
"""
import base64, datetime, hashlib, json, os, subprocess, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOBS = os.path.join(ROOT, 'voice_jobs')
MODEL = 'gemini-3.8-flash-tts'
MAX_CHARS, MAX_PER_DAY, KEEP_DAYS = 1500, 12, 14   # a broken loop must not empty the owner's credit
WON_PER_SEC = 25 * 18 / 1e6 * 1450   # 25 audio tokens a second, $18 per million, 1,450 won (estimate of 2027-01-01)
CREDIT, LOW = 8000, 6000   # what the owner charged; warn when the estimate says this much is used


class VoiceUnavailable(RuntimeError):
    pass


def _git(*a):
    return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)


def _today():
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).strftime('%Y%m%d')


def take(text, voice, n=0, wait=480):
    """One recording of the whole text -> (float32 samples, sample rate)."""
    import soundfile as sf
    h = hashlib.sha1(f'{MODEL}|{voice}|{n}|{text}'.encode()).hexdigest()[:12]
    os.makedirs(JOBS, exist_ok=True)
    job = next((f[:-5] for f in sorted(os.listdir(JOBS)) if f.endswith(f'_{h}.json')), f'{_today()}_{h}')
    rel = f'voice_jobs/{job}'
    if not os.path.exists(f'{ROOT}/{rel}.ogg'):
        err = f'{ROOT}/{rel}.err'
        if os.path.exists(err): _git('rm', '-qf', f'{rel}.err', f'{rel}.json')   # ask again
        json.dump({'voice': voice, 'text': text, 'n': n, 'at': time.time()}, open(f'{ROOT}/{rel}.json', 'w'), ensure_ascii=False)
        _git('add', f'{rel}.json'); c = _git('commit', '-qm', f'voice job {job}', '--', f'voice_jobs/{job}.*')
        for _ in range(3):
            _git('fetch', '-q', 'origin', 'main'); r = _git('rebase', '-q', '--autostash', 'origin/main')
            if r.returncode: _git('rebase', '--abort'); raise VoiceUnavailable('git rebase failed: ' + r.stderr[-200:])
            p = _git('push', '-q', 'origin', 'HEAD:main')
            if p.returncode == 0: break
        else:
            raise VoiceUnavailable('git push failed: ' + (p.stderr or c.stderr)[-200:])
        end = time.time() + wait
        while time.time() < end:
            time.sleep(10); _git('fetch', '-q', 'origin', 'main')
            names = _git('ls-tree', '--name-only', 'origin/main', 'voice_jobs/').stdout.split()
            if f'{rel}.ogg' in names or f'{rel}.err' in names:
                _git('rebase', '-q', '--autostash', 'origin/main'); break
        else:
            raise VoiceUnavailable('no answer from the GitHub voice job')
        if not os.path.exists(f'{ROOT}/{rel}.ogg'):
            raise VoiceUnavailable(open(err, encoding='utf-8').read() if os.path.exists(err) else 'voice file missing')
    y, sr = sf.read(f'{ROOT}/{rel}.ogg', dtype='float32')
    return (y if y.ndim == 1 else y.mean(1)), sr


def credit_note():
    """One Korean line for the run message when the owner has to charge again, else ''. Estimate, not Google's own figure."""
    try: used = sum(json.load(open(f'{JOBS}/spend.json')).values())
    except OSError: return ''
    return f'구글 성우 충전금을 약 {round(used, -2):,.0f}원 쓴 것으로 계산돼요(충전 {CREDIT:,}원). 곧 다시 충전해 주세요.' if used >= LOW else ''


# ---------------- GitHub side ----------------
def _voices(j, key):
    """kind 'list' (free): the Korean voice library. kind 'design' (about 30 won): a new voice from a description of age, sound and way of speaking."""
    url = 'https://generativelanguage.googleapis.com/v1beta/voices'; h = {'Content-Type': 'application/json', 'x-goog-api-key': key}
    if j['kind'] == 'list':
        out, tok = [], ''
        while True:
            d = json.load(urllib.request.urlopen(urllib.request.Request(f'{url}?language_code=ko-KR&page_size=100' + (f'&page_token={tok}' if tok else ''), headers=h), timeout=120))
            out += d.get('voices', []); tok = d.get('next_page_token') or d.get('nextPageToken')
            if not tok: return None, {'voices': [{k: v for k, v in x.items() if k != 'sample_audio'} for x in out]}
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps({'store': True, 'voice': {'type': 'prompted', 'display_name': j['name'], 'gender': j['gender'], 'language_code': 'ko-KR', 'prompted': {'input': j['input']}}}).encode(), h), timeout=240))
    a = (d.pop('sample_audio', None) or {}).get('data'); return base64.b64decode(a) if a else None, d


def _call(text, voice, key, turns=None):
    # turns: [{"text", "style"}]: the style is a direction and is not spoken; the text is read word for word
    content = [{'type': 'text', 'text': t['text'], **({'annotations': [{'type': 'speech_metadata', 'style': t['style']}]} if t.get('style') else {})} for t in turns or [{'text': text}]]
    body = {'model': MODEL, 'input': [{'type': 'user_input', 'content': content}],
            'response_format': {'type': 'audio'}, 'generation_config': {'speech_config': [{'voice': voice}]}}
    req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions', json.dumps(body).encode(),
                                 {'Content-Type': 'application/json', 'x-goog-api-key': key})
    for s in json.load(urllib.request.urlopen(req, timeout=240)).get('steps', []):
        for c in s.get('content') or []:
            if c.get('type') == 'audio' and c.get('data'): return base64.b64decode(c['data'])
    raise ValueError('no audio in the answer')


def work():
    key = os.environ.get('GEMINI_API_KEY', '').strip()
    spend_f = f'{JOBS}/spend.json'; spend = json.load(open(spend_f)) if os.path.exists(spend_f) else {}
    old = (datetime.datetime.now() - datetime.timedelta(days=KEEP_DAYS)).strftime('%Y%m%d')
    for f in sorted(os.listdir(JOBS)):
        if f[:8].isdigit() and f[:8] < old: os.remove(f'{JOBS}/{f}')
    done = sum(f.startswith(_today()) and f.endswith('.ogg') for f in os.listdir(JOBS))
    for f in sorted(os.listdir(JOBS)):
        b = f'{JOBS}/{f[:-5]}'
        if not (f[:8].isdigit() and f.endswith('.json')) or os.path.exists(b + '.ogg') or os.path.exists(b + '.err') or os.path.exists(b + '.txt'): continue
        j = json.load(open(f'{JOBS}/{f}', encoding='utf-8'))
        try:
            if not key: raise ValueError('GEMINI_API_KEY secret is missing')
            if len(j.get('text', '')) > MAX_CHARS: raise ValueError('text too long')
            if done >= MAX_PER_DAY + (90 if _today() == '20270102' else 0):   # extra on 2027-01-02 only, for saga (owner: "될때까지")
                 raise ValueError('daily limit of voice jobs reached')
            if sum(spend.values()) >= CREDIT - 150: raise ValueError('the prepaid credit is nearly used up')
            if j.get('kind'):
                wav, info = _voices(j, key); json.dump(info, open(b + '.txt', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
                if not wav: continue
            else: wav = _call(j.get('text'), j['voice'], key, j.get('turns'))
            done += 1; time.sleep(6.5)   # at most 10 recordings a minute
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'pipe:0', '-c:a', 'libvorbis', '-q:a', '6', b + '.ogg'], input=wav, check=True)
            m = _today()[:6]; spend[m] = round(spend.get(m, 0) + (len(wav) - 44) / 48000 * WON_PER_SEC, 1)
        except urllib.error.HTTPError as e:
            open(b + '.err', 'w', encoding='utf-8').write(f'HTTP {e.code}: ' + e.read().decode('utf-8', 'replace')[:600])
        except Exception as e:
            open(b + '.err', 'w', encoding='utf-8').write(f'{type(e).__name__}: {e}'[:600])
    json.dump(spend, open(spend_f, 'w'), indent=1)


if __name__ == '__main__':
    if sys.argv[1:] == ['work']: work()
    elif len(sys.argv) >= 5 and sys.argv[1] == 'record':   # record VOICE TEXT_FILE OUT.wav [try number]
        import soundfile as sf
        try: y, sr = take(open(sys.argv[3], encoding='utf-8').read().strip(), sys.argv[2], int((sys.argv[5:] or [0])[0]))
        except VoiceUnavailable as e: sys.exit(f'NO RECORDING: {e}')
        sf.write(sys.argv[4], y, sr); print(f'{len(y) / sr:.1f} s -> {sys.argv[4]}'); print(credit_note())
    else: sys.exit(__doc__)

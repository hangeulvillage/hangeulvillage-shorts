"""Where each channel stands on the way to 500x. Usage: python3 growth/measure.py SHORTS.txt RADAR_VIDEOS.txt [--today YYYY-MM-DD]
The two files are the as_file output of db_list (collections shorts and radar_videos). 은빛 comes from silver/test.json + silver/log.json.
HV = Facebook views of videos 3-16 days old. Radar = YouTube views_48h, published 3-16 days ago. 은빛 = YouTube views at 40-80 h, same window.
"""
import datetime as D, json, os, statistics as st, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def docs(p):
    for l in open(p, encoding='utf-8'):
        try: d = json.loads(l)
        except ValueError: continue
        if 'id' in d and isinstance(d.get('data'), dict): yield d['id'], d['data']


def main():
    today = D.date.fromisoformat(sys.argv[sys.argv.index('--today') + 1]) if '--today' in sys.argv else (D.datetime.now(D.timezone.utc) + D.timedelta(hours=9)).date()
    age = lambda s: (today - D.date.fromisoformat(s[:10])).days if s else -1
    n = lambda x: (x.get('views') if isinstance(x, dict) else x) or 0
    hv = [(n((d.get('by_platform') or {}).get('fb')), f"{d.get('format')}{'/' + d['world'] if d.get('world') else ''}", d.get('title', '')) for _, d in docs(sys.argv[1])
          if 3 <= age(d.get('scheduled_for')) <= 16 and (d.get('platforms') or {}).get('fb')]
    ra = [(d['views_48h'], d.get('look') or d.get('title_pattern') or '-', d.get('title', '')) for _, d in docs(sys.argv[2])
          if isinstance(d.get('views_48h'), (int, float)) and 3 <= age(d.get('publish_date')) <= 16]
    log = json.load(open(f'{ROOT}/silver/log.json', encoding='utf-8')); log = log if isinstance(log, list) else next(v for v in log.values() if isinstance(v, list))
    seen = json.load(open(f'{ROOT}/silver/test.json', encoding='utf-8'))['views']; si = []
    for e in log:
        r = [x for x in seen.get(e.get('yt_id'), []) if 40 <= x['age_h'] <= 80]
        if r and 2 <= age(e.get('scheduled_for')) <= 16: si.append((r[0]['views'], e.get('look') or e.get('theme') or '-', e['title']))
    base = json.load(open(f'{ROOT}/growth/state.json', encoding='utf-8'))['baseline'] if os.path.exists(f'{ROOT}/growth/state.json') else {}
    for ch, rows in (('hv', hv), ('radar', ra), ('silver', si)):
        v = sorted(r[0] for r in rows)
        if not v: print(ch, 'no data'); continue
        m = st.median(v); b = base.get(ch); print(f"\n== {ch}: {len(v)} videos, median {m:g}, best {v[-1]}, over 500: {sum(x > 500 for x in v)}" + (f", {m / b:.2f}x of {b}, target {b * 500:,}" if b else ''))
        by = {}
        for x, k, _ in rows: by.setdefault(k, []).append(x)
        for k, x in sorted(by.items(), key=lambda t: -st.median(t[1])): print(f'  {k:16} n={len(x)} median {st.median(x):g} best {max(x)}')
        for x, k, t in sorted(rows, reverse=True)[:3]: print('  top', x, k, t[:60])


main()

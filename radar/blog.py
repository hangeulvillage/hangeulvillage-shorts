"""지원금 레이더 blog post: card JSON -> post.html (body for Blogger) + post.json (title, labels, description).

Usage: python3 radar/blog.py CARD.json OUT_DIR [--yt VIDEO_ID]
Inline styles only (Blogger keeps them; <style> blocks can be stripped). Every fact comes from the card,
which already passed the fact gate; nothing here adds numbers.

Long posts (owner 2026-12-29, after AdSense said "가치가 별로 없는 콘텐츠"): the Tistory post is written by hand in
radar/blog_long/<card id>.json and checked by check_long(). Format and rules: radar/README.md "Long Tistory posts".
The short template below stays for the Naver variant and ranking posts.
"""
import argparse, datetime as dt, glob, html, json, os, re

E = html.escape
ACC = '#c2410c'; INK = '#1f2937'; SUB = '#6b7280'; BG = '#fff7ed'; LINE = '#fed7aa'

def ddate(s):
    return dt.date.fromisoformat(s) if s else None

def deadline_text(card, d=None):
    d = d if d is not None else ddate(card.get('deadline'))
    if not d: return '상시 신청'
    t = f' {card["deadline_time"]}' if card.get('deadline_time') else ''
    wd = '월화수목금토일'[d.weekday()]
    return f'{d.year}년 {d.month}월 {d.day}일({wd}){t}까지'

def table(rows):
    tr = ''.join(f'<tr><th style="text-align:left;white-space:nowrap;padding:10px 14px;background:{BG};color:{ACC};'
                 f'border-bottom:1px solid {LINE};width:22%">{E(k)}</th>'
                 f'<td style="padding:10px 14px;border-bottom:1px solid {LINE};color:{INK}">{v}</td></tr>' for k, v in rows)
    return f'<table style="width:100%;border-collapse:collapse;border:1px solid {LINE};border-radius:12px;overflow:hidden;margin:12px 0 24px">{tr}</table>'

def h2(t):
    return f'<h2 style="font-size:1.3em;color:{INK};border-left:5px solid {ACC};padding-left:10px;margin:32px 0 12px">{E(t)}</h2>'

def p(t, color=INK):
    return f'<p style="line-height:1.8;color:{color};margin:0;padding:8px 0">{t}</p>'

NAVER = False
def video(yt):
    if not yt: return ''
    if NAVER:
        return p(f'▶ 30초 요약 영상: https://youtube.com/shorts/{E(yt)}')
    return (f'<p style="text-align:center;margin:16px 0"><iframe width="315" height="560" src="https://www.youtube.com/embed/{E(yt)}" '
            'title="30초 요약 영상" style="max-width:100%;border:0;border-radius:12px" allowfullscreen="true"></iframe></p>')

def footer(card):
    v = card.get('verified', {})
    urls = ''.join(f'<li><a href="{E(u)}" rel="nofollow noopener" target="_blank">{E(u)}</a></li>' for u in card.get('source_urls', []))
    return (h2('출처') + p(f'{E(card["source"])}' + (f' · 확인일 {E(v["at"])}' if v.get('at') else '')) +
            (f'<ul style="line-height:1.8">{urls}</ul>' if urls else '') +
            f'<div style="margin-top:28px;padding:14px 16px;background:#f9fafb;border-radius:10px;color:{SUB};font-size:.92em;line-height:1.7">'
            '※ 정보 제공용 글입니다. 조건과 일정은 바뀔 수 있으니 신청 전 공고 원문을 꼭 확인하세요.<br>'
            '💬 댓글에 "나이 + 사는 지역"을 남기시면 받을 수 있는 지원금을 찾아 답글로 알려드려요.</div>')

def single(card, yt):
    b = card['beats']; d = ddate(card.get('deadline'))
    steps = b.get('steps', [])
    rows = [('대상', E(f'{card["audience"]} · {card["audience_sub"]}')), ('금액', f'<b>{E(card["amount"])}</b>'),
            ('기한', E(deadline_text(card))), ('신청', E(steps[0]['main'] if steps else card['facts'].get('신청', '')))]
    intro = (f'<b>{E(card["program"])}</b> 받을 수 있는지 궁금하셨죠? 공식 공고를 직접 확인해서 대상, 금액, 신청 방법, 마감일만 추려 드려요.'
             if NAVER else f'<b>{E(card["program"])}</b>, 핵심만 정리했어요. 대상과 금액, 신청 방법, 마감일을 공식 공고 기준으로 확인했습니다.')
    out = [p(intro),
           f'<div style="background:{BG};border:1px solid {LINE};border-radius:14px;padding:6px 14px 2px;margin:16px 0">'
           f'<p style="font-weight:700;color:{ACC};margin:10px 0 0">한눈에 보기</p>{table(rows)}</div>', video(yt)]
    checks = b.get('check', [])
    if checks:
        out.append(h2('누가 받을 수 있나요?'))
        li = ''.join(f'<li style="margin:6px 0">{"❌" if c.get("bad") else "✅"} <b>{E(c["main"])}</b>'
                     + (f'<br><span style="color:{SUB}">{E(c["sub"])}</span>' if c.get('sub') else '') + '</li>' for c in checks)
        out.append(f'<ul style="list-style:none;padding-left:0;line-height:1.7">{li}</ul>')
    if steps:
        out.append(h2('신청 방법'))
        li = ''.join(f'<li style="margin:8px 0"><b>{E(s["main"])}</b>' + (f'<br><span style="color:{SUB}">{E(s["sub"])}</span>' if s.get('sub') else '') + '</li>' for s in steps)
        out.append(f'<ol style="line-height:1.7;padding-left:22px">{li}</ol>')
    out.append(h2('자세한 조건'))
    out.append(table([(k, E(v)) for k, v in card['facts'].items()]))
    if d:
        out.append(h2('마감일'))
        out.append(p(f'<b style="color:{ACC}">{E(deadline_text(card))}</b> 신청해야 해요. 마감이 가까우면 접속이 몰릴 수 있으니 미리 신청하세요.'))
    out.append(footer(card))
    dl = f' ({d.month}/{d.day} 마감)' if d else ''
    prog = re.sub(r'\s*\([^)]*\)', '', card['program']).strip()
    title = (f'{prog} 받는 법, 대상·금액·마감 한 번에 확인{dl}' if NAVER else card.get('blog_title') or f'{prog} 신청 방법·대상·금액 총정리{dl}')
    return title, ''.join(out)

HERE = os.path.dirname(os.path.abspath(__file__))
LONG_DIR = os.path.join(HERE, 'blog_long')
LONG_FROM = '2026-12-29'   # cards published from this day need a long post
KINDS = ('example', 'mistakes', 'qa', 'compare')
# 2027-01-01 (owner: no more repeating posts): the first six long posts all ran example -> mistakes -> compare -> qa. Each post now
# takes one shape, different from the three posts before it. shape -> the section kinds it must have.
SHAPES = {'story': ('example',), 'calc': ('example', 'table'), 'versus': ('compare',), 'myth': ('mistakes',), 'steps': ('steps',), 'letter': ('letter',)}
SHAPE_FROM = '2027-01-02'

def rich(t):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', E(t))

def block(b, yt):
    if b == '@video': return video(yt)
    if isinstance(b, str): return p(rich(b))
    (k, v), = b.items()
    if k in ('ul', 'ol'):
        return f'<{k} style="line-height:1.8;padding-left:22px;color:{INK}">' + ''.join(f'<li style="margin:6px 0">{rich(x)}</li>' for x in v) + f'</{k}>'
    if k == 'table': return table([(a, rich(c)) for a, c in v])
    if k == 'qa':
        return ''.join(f'<h3 style="font-size:1.08em;color:{INK};margin:20px 0 4px">Q. {E(q)}</h3>' + p(rich(a)) for q, a in v)
    if k == 'links':
        return '<ul style="line-height:1.8;padding-left:22px">' + ''.join(f'<li><a href="{E(u)}">{E(t)}</a></li>' for t, u in v) + '</ul>'
    raise SystemExit(f'unknown block {k}')

def long_text(post):
    """All the reader's words of a long post, one line per block."""
    out = list(post['lead'])
    for s in post['sections']:
        out.append(s['h'])
        for b in s['blocks']:
            if b == '@video': continue
            if isinstance(b, str): out.append(b); continue
            (k, v), = b.items()
            out += [x if isinstance(x, str) else x[0] if k == 'links' else ' '.join(x) for x in v]
    return '\n'.join(out).replace('**', '')

def shingles(t, n=4):
    w = re.findall(r'[가-힣A-Za-z0-9]+', t)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}

def numbers(t):
    return {re.sub(r'\.0+$', '', x.replace(',', '')) for x in re.findall(r'\d[\d,]*(?:\.\d+)?', t)}

def check_long(card, post):
    issues, t = [], long_text(post)
    n = len(re.sub(r'\s+', ' ', t))
    if n < 2000: issues.append(f'only {n} chars (need 2000)')
    kinds = [s.get('kind') for s in post['sections']]
    day = post.get('checked') or card.get('publish_date', '')
    if day < SHAPE_FROM: issues += [f'missing section kind: {k}' for k in KINDS if k not in kinds]
    else:
        sh = post.get('shape'); need = SHAPES.get(sh)
        if not need: issues.append(f'"shape" must be one of {list(SHAPES)}')
        else: issues += [f'shape {sh} needs a section of kind: {k}' for k in need if k not in kinds]
        prev = sorted((o for o in (dict(json.load(open(f)), _f=f) for f in glob.glob(os.path.join(LONG_DIR, '*.json')))
                       if o.get('shape') and os.path.basename(o['_f']) != card['id'] + '.json'), key=lambda o: o.get('seq', 0))
        if sh in [o['shape'] for o in prev[-3:]]: issues.append(f'shape {sh} was used in the last 3 posts')
        if post.get('seq') != (prev[-1]['seq'] + 1 if prev else 1): issues.append(f'"seq" must be {prev[-1]["seq"] + 1 if prev else 1}')
        if sum(k in KINDS for k in kinds) > 2: issues.append('more than 2 of example/mistakes/qa/compare: that is the old template')
    # every number is in the card or in a saved official page; made-up example values are listed in "assumed"
    src = json.dumps(card, ensure_ascii=False)
    for cid in [card['id']] + post.get('also_cards', []):
        for f in glob.glob(os.path.join(HERE, 'evidence', cid, '*.txt')): src += open(f).read()
        for f in glob.glob(os.path.join(HERE, 'cards', f'*_{cid}.json')): src += open(f).read()
    bad = numbers(t + ' ' + post['title']) - numbers(src) - set(map(str, post.get('assumed', [])))
    if bad: issues.append(f'numbers without a source: {sorted(bad)}')
    mine, heads = shingles(t), {s['h'] for s in post['sections']}
    for f in glob.glob(os.path.join(LONG_DIR, '*.json')):
        if os.path.basename(f) == card['id'] + '.json': continue
        o = json.load(open(f)); sim = len(mine & shingles(long_text(o))) / max(1, len(mine))
        if sim > 0.08: issues.append(f'{sim:.0%} of the wording is in {os.path.basename(f)} (max 8%)')
        same = heads & {s['h'] for s in o['sections']}
        if same: issues.append(f'same headings as {os.path.basename(f)}: {sorted(same)}')
    return n, issues

def long_post(card, post, yt):
    out = [p(rich(x)) for x in post['lead']]
    for s in post['sections']:
        out.append(h2(s['h'])); out += [block(b, yt) for b in s['blocks']]
    v = card.get('verified', {})
    urls = '<br>'.join(f'<a href="{E(u)}" rel="nofollow noopener" target="_blank">{E(u)}</a>' for u in post.get('source_urls') or card.get('source_urls', []))
    out.append(f'<div style="margin-top:32px;padding:14px 16px;background:#f9fafb;border-radius:10px;color:{SUB};font-size:.92em;line-height:1.7;word-break:break-all">'
               f'확인한 자료: {E(post.get("source") or card["source"])}' + (f' ({E(post.get("checked") or v["at"])} 확인)' if v.get('at') or post.get('checked') else '') + f'<br>{urls}</div>')
    body = ''.join(out)
    if 'chapters' in card: body = body.replace('width="315" height="560"', 'width="640" height="360"').replace('30초 요약 영상', '영상으로 보기')
    return post['title'], body

def ranking(card, yt):
    out = [p(f'{E(card["rank_by"])}으로 정리한 <b>{E(card["program"])}</b>입니다. 모두 공식 공고 기준으로 확인했어요.'), video(yt)]
    for it in sorted(card['items'], key=lambda x: x['rank']):
        d = ddate(it.get('deadline'))
        out.append(h2(f'{it["rank"]}위. {it["name"]}'))
        out.append(table([('대상', E(it['who'])), ('금액', f'<b>{E(it["amount"])}</b>'),
                          ('기한', E(deadline_text({}, d)) if d else '상시 신청'), ('신청', E(it.get('apply', '')))]))
        if it['name'] in card['facts']: out.append(p(E(card['facts'][it['name']]), SUB))
    out.append(footer(card))
    t = card.get('title') or card['program']
    return (t + ' (공식 공고 확인)' if NAVER else t), ''.join(out)

def main():
    global NAVER
    ap = argparse.ArgumentParser(); ap.add_argument('card'); ap.add_argument('out'); ap.add_argument('--yt', default=None)
    ap.add_argument('--naver', action='store_true', help='variant for the Naver paste kit: different title/intro, video as a link')
    a = ap.parse_args(); NAVER = a.naver; card = json.load(open(a.card)); os.makedirs(a.out, exist_ok=True)
    yt, issues, chars = a.yt or card.get('yt_id'), [], None
    lp = os.path.join(LONG_DIR, card['id'] + '.json')
    if not NAVER and os.path.exists(lp):
        post = json.load(open(lp)); chars, issues = check_long(card, post)
        title, body = long_post(card, post, yt)
    else:
        title, body = (ranking if card.get('format') == 'ranking' else single)(card, yt)
        if not NAVER and card.get('format') != 'ranking' and card.get('publish_date', '') >= LONG_FROM:
            issues.append(f'no long post: write radar/blog_long/{card["id"]}.json first')
    body = f'<div style="font-size:16px;max-width:720px">{body}</div>'
    labels = list(dict.fromkeys(card.get('tags', [])[:5] + ['지원금', '정부지원금']))
    desc = re.sub(r'\s+', ' ', f'{card["program"]}: ' + ' / '.join(f'{k} {v}' for k, v in list(card['facts'].items())[:2]))[:150]
    if len(title) > 70: issues.append(f'title {len(title)} chars')
    for bad in ('누구나', '무조건', '100%', '전원 지급'):
        # '기준중위소득 100% 이하' / '소득기준 100% 이하' are official income thresholds, not exaggerations
        plain = re.sub(r'중위소득\s*100\s*%', '중위소득 백 퍼센트', title + re.sub(r'<[^>]+>', ' ', body))
        plain = re.sub(r'100\s*%\s*이하', '백 퍼센트 이하', plain)
        plain = re.sub(r'통상임금(의)?\s*100\s*%', '통상임금 백 퍼센트', plain)  # official benefit rate (육아휴직급여)
        if bad in plain: issues.append(f'banned word: {bad}')
    open(os.path.join(a.out, 'post.html'), 'w').write(body)
    json.dump({'title': title, 'labels': labels, 'description': desc, 'qa': {'pass': not issues, 'issues': issues}},
              open(os.path.join(a.out, 'post.json'), 'w'), ensure_ascii=False, indent=1)
    # standalone preview page for proofreading
    open(os.path.join(a.out, 'preview.html'), 'w').write(
        f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{E(title)}</title><body style="margin:0;background:#fff;font-family:system-ui,\'Noto Sans KR\',sans-serif">'
        f'<div style="max-width:760px;margin:0 auto;padding:24px 16px"><h1 style="font-size:1.6em;color:{INK};line-height:1.4">{E(title)}</h1>{body}</div>')
    print(json.dumps({'title': title, 'labels': labels, 'qa_pass': not issues, 'issues': issues, 'chars': chars}, ensure_ascii=False))

if __name__ == '__main__':
    main()

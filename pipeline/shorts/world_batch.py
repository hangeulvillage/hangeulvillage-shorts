"""Hangeul Village shorts in the new looks (tools/worlds), from the vetted bank pipeline/worlds_bank.json.

  python3 shorts/world_batch.py next OUT_DIR [--date YYYY-MM-DD]   -> renders the first bank entry with used: null, writes the
      mp4, the same copy .txt as batch.py, and marks the entry used (commit worlds_bank.json)
  python3 shorts/world_batch.py check                              -> every entry builds a card; prints how many are left
The bank is ordered so that two neighbours never share a look. Add new entries at the end, same rule.
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(PIPE), 'tools', 'worlds'))
BANK = os.path.join(PIPE, 'worlds_bank.json')
TAGS = '#learnkorean #hangul #koreanlanguage #shorts'


def flip(e):
    (ka, ea, ra, pa), (kb, eb, rb, pb) = e['a'], e['b']
    w = lambda k, en, r, p: {'ko': k, 'en': en, 'rom': r, 'pic': p}
    same = ka == kb
    card = {'a': w(*e['a']), 'b': w(*e['b']), 'next': e['next'], 'colors': e['colors'],
            'copy': {'ask': 'Can you read\nthis Korean word?', 'read': 'Easy. But watch this.', 'turn': 'Turn it upside down…',
                     'turned': "It's the same word!" if same else "It's a different word!", 'read2': 'Still yes!' if same else 'Same block, upside down!',
                     'end': 'What does this one become?'},
            'beats': [{'v': 'ask', 'say': '읽을 수 있어요?', 'min': 2.3}, {'v': 'read', 'say': ka, 'word': True, 'min': 1.5},
                      {'v': 'turn', 'say': '거꾸로 돌려 볼까요?', 'min': 2.6}, {'v': 'read2', 'say': kb, 'word': True, 'min': 2.0},
                      {'v': 'end', 'say': '이건 뭐가 될까요?', 'min': 2.6}]}
    return card, f'Turn this Korean word upside down ({ka})', f'{ka} ({ra}) means "{ea}". Turn it upside down and it reads {kb} ({rb}), "{eb}".', f'What does {e["next"]} become upside down? Comment your answer!'


def chat(e):
    beats = [{'v': 'msg', 'who': 'me', 'text': e['open'], 'min': 1.4}]
    for k, x in enumerate(e['words']):
        beats.append({'v': 'msg', 'who': 'them', 'text': x['text'], 'big': len(x['text']) < 7, 'typing': 0.5, 'min': 1.5})
        beats.append({'v': 'card', 'big': x['big'], 'small': x['small'], 'tiny': x.get('tiny', ''), 'say': x['say'], 'min': 2.3})
        if x.get('reply'): beats.append({'v': 'msg', 'who': 'me', 'text': x['reply'], 'min': 1.1})
    beats += [{'v': 'msg', 'who': 'them', 'text': e['tease'], 'big': True, 'typing': 0.4, 'min': 1.2},
              {'v': 'card', 'big': e['tease'] + ' = ?', 'small': 'Your turn. Tell me in the comments!', 'say': '이건 무슨 뜻일까요?', 'min': 2.4}]
    card = {'tone': e.get('tone', 'dark'), 'band': e['band'], 'accent': '#ffe14d', 'title': e['title'], 'contact': e['contact'], 'status': 'online', 'avatar': e['avatar'], 'beats': beats}
    first = e['words'][0]['text']
    return card, f'Your Korean friend texts {first}. What does it mean?', ' · '.join(f"{x['big']}: {x['small']}" for x in e['words']) + '\nKoreans often text with only the first letters of a word.', f'What does {e["tease"]} mean? Comment your guess!'


def street(e):
    signs = [dict(zip(('ko', 'rom', 'en', 'pic'), s)) for s in e['signs']]; beats = []
    for i, s in enumerate(signs):
        beats += [{'v': 'look', 'i': i, 'min': 2.3 + 0.35 * i, **({'say': '읽어 보세요!'} if i == 0 else {})}, {'v': 'ans', 'i': i, 'say': s['ko'], 'word': True, 'min': 1.5}]
    beats.append({'v': 'end', 'i': 2, 'say': '몇 개 맞혔어요?', 'min': 2.0})
    return ({'signs': signs, 'copy': {'top': e['top'], 'level': 'Level', 'end': 'How many did you get?'}, 'beats': beats}, e['yt'],
            ' · '.join(f"{s['ko']} ({s['rom']}) = {s['en']}" for s in signs), 'How many did you read? Comment 1, 2 or 3!')


def page(e):
    """One full page worth saving, complete from the first frame (the form of the Korean-learning shorts that passed 300k in 3-4 days)."""
    beats = [{'v': 'item', 'i': i, 'say': x[1] + ('' if x[1][-1] in '?!' else '.'), 'min': 1.15, 'hold': 0.12} for i, x in enumerate(e['items'])]
    beats.append({'v': 'end', 'text': 'Save this page.\nWhich one did you know?', 'min': 2.2})
    return ({'title': e['title'], 'pal': e['pal'], 'items': e['items'], 'beats': beats}, e['yt'],
            '\n'.join(f'{k} ({r}) = {en}' for en, k, r in e['items']), 'Which one did you already know? Comment it in Hangul!')


def build(e):
    card, title, body, ask = {'flip': flip, 'chat': chat, 'street': street, 'page': page}[e['world']](e)
    return dict(card, id=e['id'], world=e['world'], voice=e.get('voice', 'sohee' if e['world'] == 'page' else 'female')), title, body, ask


def copy_txt(title, body, ask):
    from batch import APP_CTA, APP_FORM
    app = APP_CTA['en'] + APP_FORM; follow = 'Follow for a new Korean word every day, and like it if it helped!'
    return (f'[YouTube Shorts]\nTitle: {title} #shorts\n\nDescription:\n{body}\n\n{ask}\n{follow}\n\n{app}\n\n{TAGS}\n\n'
            f'Tags: learn korean, hangul, korean words, korean for beginners, korean quiz\nAudience: Not made for kids\nPinned comment: {ask}\n\n'
            f'[TikTok]\nCaption: {title} {ask} #learnkorean #hangul #korean\nPinned comment: {ask}\n\n'
            f'[Instagram Reels]\nCaption:\n{title}\n\n{body}\n\n{ask}\n{follow}\n\n{app}\n\n#learnkorean #hangul #koreanlanguage\n\nAlt text: {title}\nPinned comment: {ask}\n\n[Language] video/title language: en\n')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['next', 'check']); ap.add_argument('out', nargs='?'); ap.add_argument('--date', default='')
    a = ap.parse_args(); bank = json.load(open(BANK)); todo = [e for e in bank['entries'] if not e.get('used')]
    bad = [f"{x['id']} and {y['id']} share a look" for x, y in zip(todo, todo[1:]) if x['world'] == y['world']]
    for e in bank['entries']:
        _, title, _, _ = build(e)
        if len(title) > 60: bad.append(f"{e['id']}: title {len(title)} chars")
    if a.cmd == 'check' or bad or not todo: print(json.dumps({'left': len(todo), 'problems': bad}, ensure_ascii=False)); sys.exit(1 if bad or not todo else 0)
    e = todo[0]; card, title, body, ask = build(e); import make
    man = make.make(card, os.path.join(a.out, e['id']))
    if man['qa']['pass']:
        open(os.path.join(a.out, e['id'], 'copy.txt'), 'w').write(copy_txt(title, body, ask))
        e['used'] = a.date or 'made'; json.dump(bank, open(BANK, 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({'id': e['id'], 'world': e['world'], 'title': title, 'dir': os.path.join(a.out, e['id']), 'duration': man['duration'], 'qa': man['qa'], 'left': len(todo) - 1}, ensure_ascii=False))
    sys.exit(0 if man['qa']['pass'] else 1)


if __name__ == '__main__': main()

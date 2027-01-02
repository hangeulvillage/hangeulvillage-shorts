"""지원금 레이더 shorts in the other looks (tools/worlds). run.py calls this when the card has "world_card".

card["world_card"] = {"world": "chat" | "receipt" | "ox", "title": …, "beats": […], …}  (samples: tools/worlds/cards/radar-*.json)
card["look"] = "classic" keeps make.py's card look. check_look() is the rule that no two neighbours look alike (owner 2027-01-01).
"""
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools', 'worlds'))
from validate_card import num_values
LOOK_FROM = '2027-01-02'
LOOKS = ('chat', 'receipt', 'ox', 'page', 'call', 'toon')


def look(card): return (card.get('world_card') or {}).get('world') or 'classic'


def words(wc):
    """Everything the viewer reads in a world card."""
    out = [wc.get('title', '')] if isinstance(wc.get('title'), str) else list(wc.get('title', []))
    for x in wc.get('beats', []) + wc.get('qs', []):
        out += [str(v) for k, v in x.items() if k in ('text', 'big', 'small', 'tiny', 'l', 'r', 'note', 'q', 'why')]
    return out + [str(c) for it in wc.get('items', []) for c in it] + [wc.get('sub', '')]


def check_look(card, cards_dir=os.path.join(HERE, 'cards')):
    pub = card.get('publish_date', '')
    if pub < LOOK_FROM or card.get('format') == 'ranking': return []
    wc, E = card.get('world_card'), []
    if not wc and card.get('look') != 'classic':
        return [f'needs world_card ({" / ".join(LOOKS)}) or "look": "classic"']
    old = sorted((c for c in (json.load(open(f)) for f in glob.glob(os.path.join(cards_dir, '*.json')))
                  if c.get('publish_date', '') < pub and c.get('format') != 'ranking'), key=lambda c: c['publish_date'])
    last = [look(c) for c in old[-3:]]
    if last and last[-1] == look(card): E.append(f'same look as the previous video ({last[-1]}): change it')
    if look(card) == 'classic' and last.count('classic'): E.append('classic at most once in 4 videos')
    if not wc: return E
    if wc.get('world') not in LOOKS: E.append(f'world must be one of {LOOKS}')
    have = {v for e in card.get('evidence', []) for v in num_values(e.get('quote', ''))} | {v for t in wc.get('assumed', []) for v in num_values(t)}
    for t in words(wc):
        for v in num_values(t):
            if v not in have: E.append(f'number in no evidence quote (example figures go in world_card.assumed): {t}')
    for b in wc['beats']:
        if re.search(r'\d', b.get('say', '')): E.append(f'digits in say: {b["say"]}')
    if wc.get('world') in ('chat', 'page', 'receipt') and {b.get('voice', wc.get('voice')) for b in wc['beats'] if b.get('say') and not b.get('take')} - {'calm', 'daughter', 'elder'}:
        E.append('chat, page and receipt speak with a tone voice (daughter, elder, calm), one breath per speaker, or an acted "take"')
    if not any('출처' in str(wc.get(k, '')) for k in ('foot', 'brand')): E.append('the source must be on screen (foot or brand: "출처: …")')
    return E


def main():
    card = json.load(open(sys.argv[1])); out = sys.argv[2]
    import make as W          # tools/worlds/make.py
    wc = dict(card['world_card'], id=card['id']); m = W.make(wc, out)
    sys.modules.pop('make'); sys.path.remove(os.path.join(os.path.dirname(HERE), 'tools', 'worlds'))
    sys.path.insert(0, HERE); import make as R   # radar/make.py: same titles, descriptions and captions as before
    copy = R.make_copy(card); os.replace(f'{out}/first.jpg', f'{out}/thumb.jpg')
    if not 12 <= m['duration'] <= 48: R.ISSUES.append(f'duration {m["duration"]} s outside 12-48')
    with open(f'{out}/copy.txt', 'w') as f:
        f.write(f'[YouTube 제목]\n{copy["yt_title"]} #shorts\n\n[YouTube 설명]\n{copy["description"]}\n\n[태그]\n{", ".join(copy["tags"])}\n\n'
                f'[고정 댓글]\n{copy["pinned_comment"]}\n\n[Instagram]\n{copy["instagram_caption"]}\n\n[TikTok]\n{copy["tiktok_caption"]}\n')
    issues = m['qa']['issues'] + R.ISSUES
    json.dump({'id': card['id'], 'look': look(card), 'format': 'single', 'duration': m['duration'], 'title': copy['yt_title'], 'copy': copy, 'voice_check': m['voice_check'],
               'qa': {'pass': not issues, 'issues': issues, 'review': R.REVIEW},
               'files': {'video': f'{out}/video.mp4', 'thumb': f'{out}/thumb.jpg', 'qa_sheet': f'{out}/qa.jpg'}}, open(f'{out}/manifest.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({'qa_pass': not issues, 'issues': issues, 'duration': m['duration']}, ensure_ascii=False))


if __name__ == '__main__': main()

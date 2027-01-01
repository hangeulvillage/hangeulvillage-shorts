"""Fast checks (no rendering): python3 -m pytest -q tests  (or: python3 tests/test_radar.py)"""
import glob, json, os, sys, copy
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'radar'))
from validate_card import validate
from run import kit_caption

CARDS = sorted(glob.glob(os.path.join(ROOT, 'radar', 'cards', '*.json')))
BASE = json.load(open(next(c for c in CARDS if 'basic-pension' in c)))


def test_all_real_cards_pass():
    for c in CARDS:
        E, _ = validate(json.load(open(c)))
        assert not E, (c, E)


def test_catches_mistakes():
    c = copy.deepcopy(BASE)
    c['beats']['hook'][0]['say'] = '65세 이상'
    c['title'] = '누구나 받는 기초연금'
    c['deadline'] = c['publish_date']
    c['verified'] = {'note': 'x'}
    E, _ = validate(c)
    joined = ' '.join(E)
    for frag in ('Arabic digits', '누구나', 'less than 3 days'):
        assert frag in joined, (frag, E)


def test_past_publish_date():
    import datetime as dt
    E, _ = validate(copy.deepcopy(BASE), today=dt.date(2030, 1, 1))
    assert any('in the past' in e for e in E)


def test_missing_field_stops():
    c = copy.deepcopy(BASE); c.pop('facts')
    E, _ = validate(c)
    assert E == ['missing field: facts']


def test_kit_caption_strips_links_and_limits_tags():
    s = kit_caption('제목\n\n본문 https://example.com/x\n\n#a #b #c #d #e #f #shorts')
    assert 'http' not in s and '#shorts' not in s
    assert s.count('#') == 5


def test_kit_from_copy_file():
    import subprocess
    f = sorted(glob.glob(os.path.join(ROOT, 'radar', 'videos', '*.txt')))[-1]
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'radar', 'run.py'), 'kit', f], capture_output=True, text=True)
    d = json.loads(r.stdout)
    assert d['ok'] and 'http' not in d['ig_caption'] and d['tt_caption'].count('#') <= 5


def test_evidence_required_and_matched():
    c = copy.deepcopy(BASE); c['publish_date'] = '2026-11-17'
    E, _ = validate(c)
    assert any('evidence missing' in e for e in E)
    q = ('2026년 기준연금액 월 349,700원. 단독가구 월 247만원, 부부가구 월 395.2만원. 근로소득 기본공제액 월 116만원. '
         '국민연금 월 524,550원 이하. 부부 각 20% 감액. 만 65세 이상. 1개월 전부터. 매월 25일. 문의 129, 1355. 2026.1~12월')
    c['evidence'] = [{'url': 'https://basicpension.mohw.go.kr/', 'quote': q}]
    assert validate(c)[0] == []
    c['evidence'][0]['quote'] = q.replace('349,700', '339,700')
    assert any('349700' in e for e in validate(c)[0])


def test_number_forms_match():
    from validate_card import num_values
    assert set(num_values('34.97만 원')) == set(num_values('349,700원'))
    assert set(num_values('11월 30일')) == set(num_values('2026.11.30'))
    assert ('n', 3952000.0) in num_values('395만 2천원')


def test_snapshot_blocks_fabricated_quote(tmp=None):
    import tempfile
    c = copy.deepcopy(BASE); c['publish_date'] = '2026-11-18'
    q = ('2026년 기준연금액 월 349,700원. 단독가구 월 247만원, 부부가구 월 395.2만원. 근로소득 기본공제액 월 116만원. '
         '국민연금 월 524,550원 이하. 부부 각 20% 감액. 만 65세 이상. 1개월 전부터. 매월 25일. 문의 129, 1355. 2026.1~12월')
    page = '공지사항 ' * 200 + q.replace('. ', '.\n  ') + ' 끝'
    d = tempfile.mkdtemp(); f = os.path.join(d, '1.txt'); open(f, 'w').write(page)
    c['evidence'] = [{'url': 'https://basicpension.mohw.go.kr/', 'quote': q, 'snapshot': f}]
    assert validate(c)[0] == [], validate(c)[0]
    open(f, 'w').write('공지사항 ' * 200)          # the page does not contain the quote -> fabricated
    assert any('word for word' in e for e in validate(c)[0])
    c['evidence'][0].pop('snapshot')
    assert any('no snapshot' in e for e in validate(c)[0])


def test_roundup_builds_from_open_cards():
    import subprocess, tempfile
    d = tempfile.mkdtemp()
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'radar', 'roundup.py'), d, '--today', '2026-11-17'], capture_output=True, text=True)
    meta = json.load(open(os.path.join(d, 'post.json')))
    assert meta['qa']['pass'] and len(meta['programs']) >= 3, r.stderr
    # a deadline that has passed is never listed
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'radar', 'roundup.py'), d, '--today', '2026-12-02'], capture_output=True, text=True)
    meta = json.load(open(os.path.join(d, 'post.json')))
    assert 'eitc-late-2026' not in meta['programs'] and 'munhwa-nuri-card-2026' not in meta['programs']


def test_duplicate_program_blocked():
    """Owner 2026-12-15: the same program is never posted twice (colour or deadline reminder is not new content)."""
    from validate_card import check_duplicate
    c = json.load(open(os.path.join(ROOT, 'radar/cards/2026-11-14_basic-pension-2026.json')))
    again = dict(c, id='basic-pension-0101', publish_date='2027-01-01', program='2027 기초연금 마감 임박 (보건복지부)')
    assert any('duplicate topic' in e for e in check_duplicate(again))
    assert check_duplicate(c) == []                      # the first post itself is fine
    assert check_duplicate(dict(again, format='ranking')) == []  # weekly TOP 5 may list it again

def test_longform_card_valid():
    """The example long card passes the long-form validator (evidence quotes in snapshots, numbers quoted)."""
    import longform
    c = json.load(open(os.path.join(ROOT, 'radar/longform_cards/2026-12-19_lf-2027-seniors.json')))
    E, _ = longform.validate(c)
    assert E == [], E
    bad = copy.deepcopy(c); bad['chapters'][1]['slides'][0]['big'] = '150만 개'
    assert any('150' in e for e in longform.validate(bad)[0])

if __name__ == '__main__':
    for k, f in list(globals().items()):
        if k.startswith('test_'):
            f(); print('ok', k)


def test_recut_skips_covered_chapters():
    sys.path.insert(0, os.path.join(ROOT, 'radar'))
    import recut
    assert recut.covered_by({'title': '기초연금'})  # basic-pension cards exist
    assert recut.covered_by({'title': '없는지원금테스트'}) == []


def test_number_parsers():
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import num_check as nc
    assert nc.values('34만 9,700원') == {349700}
    assert nc.values('87만 5천 5백 33원') == {875533}
    assert nc.values('1억 3천만 원') == {130000000}
    assert nc.values('12월 24일까지') == {12, 24}
    assert nc.spoken_values('최대 팔십칠만 오천오백삼십삼 원') == {875533}
    assert nc.spoken_values('십사만 팔천 개') == {148000}
    assert nc.spoken_values('만 육십오 세 이상') == {65}
    assert nc.spoken_values('십이월 이십사일까지') == {12, 24}
    assert nc.spoken_values('혼자 사시면 이번 사업') == set()


def test_repeats_and_stuttered_voice():
    import longform
    from make import lcs_ratio
    E, _ = longform.repeats(['한 달 백오십만 원이에요.', '그래서 백오십만 원을 빼요.', '다시 백오십만 원이에요.'])
    assert E and '1,500,000' in E[0]
    assert not longform.repeats(['한 달 백오십만 원이에요.', '그래서 백오십만 원을 빼요.'])[0]
    assert lcs_ratio('이백이십일만원대예요', '이백이십일만원대예요이백이십일만원대예요') < 0.5


def test_looks_rotate(tmp_path):
    import world
    ev = [{'quote': '한 달 71만 7563원을 지급'}]
    mk = lambda day, w: {'id': day, 'publish_date': day, 'evidence': ev, 'world_card': {'world': w, 'voice': 'daughter', 'foot': '출처: 정부24', 'beats': [{'v': 'total', 'r': '71만 7563원', 'say': '매달 나와요'}]}}
    json.dump(mk('2027-01-02', 'chat'), open(tmp_path / 'a.json', 'w'))
    assert world.check_look(mk('2027-01-03', 'chat'), str(tmp_path))
    assert not world.check_look(mk('2027-01-03', 'receipt'), str(tmp_path))
    bad = mk('2027-01-03', 'receipt'); bad['world_card']['beats'][0]['r'] = '99만 원'
    assert world.check_look(bad, str(tmp_path))

"""Motion-graphics version of ANY promo brief (HyperFrames), 2026-12-16 (owner: "작업 전반에 음성과 모션그래픽 추가").

usage: python3 promo/motion/brief_build.py BRIEF.json WORK_DIR PROJECT_DIR [--render OUT.mp4]
  WORK_DIR    = the `work` folder of a make_promo.py run of the same brief (v0.wav … vN.wav voice lines)
  PROJECT_DIR = new HyperFrames project (created/overwritten)

Scenes follow make_promo.scene_plan: hook (tagline) → points → offer → cta. Generic motion per scene:
photo window with slide/blur entrance + slow push + punch-in cut, words arriving one by one (numbers in the accent colour),
numbered badge on points, a number card (counts up for plain numbers, pops for 1+1 / 2~5시), a stamp for the offer,
a map search bar that types the shop name + pin drop + address/hours on the CTA, fixed hook title with a popping number chip,
progress bar and a slow photo filmstrip. Sounds: whoosh on cuts, pop on badges/cards, stamp, typing ticks.
Then: `node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs check --json` and `render --output out.mp4` in PROJECT_DIR.
"""
import argparse, html, json, os, re, shutil, subprocess, sys
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__)); PROMO = os.path.dirname(HERE); ROOT = os.path.dirname(PROMO)
CLI = os.path.expanduser('~/.claude/skills/hyperframes/scripts/plugin-cli.mjs')
W, H = 1080, 1920
NUM = re.compile(r'\d+\+\d+|\d[\d,.]*(?:\s*~\s*\d[\d,.]*)?\s*(?:%|원|분|시간|시|개|명|년|일|평|석|km|kg)?')

ap = argparse.ArgumentParser(); ap.add_argument('brief'); ap.add_argument('work'); ap.add_argument('project'); ap.add_argument('--render')
a = ap.parse_args()
brief = json.load(open(a.brief)); bdir = os.path.dirname(os.path.abspath(a.brief))
ACC = brief.get('accent', '#C8642C'); INK, PAPER = '#1C1714', '#FBF4EC'
P = a.project
for sub in ('compositions', 'assets/img', 'assets/audio', 'assets/fonts'): os.makedirs(os.path.join(P, sub), exist_ok=True)
for f in ('hyperframes.json', 'package.json'): shutil.copy(os.path.join(HERE, 'template', f), P)
json.dump({'id': os.path.basename(P), 'name': os.path.basename(P)}, open(os.path.join(P, 'meta.json'), 'w'))
for f in os.listdir(os.path.join(HERE, 'template', 'sfx')): shutil.copy(os.path.join(HERE, 'template', 'sfx', f), os.path.join(P, 'assets/audio', f))

# fonts: Noto Sans CJK KR Black/Bold pulled out of the system collection once
for wgt in ('Black', 'Bold'):
    dst = os.path.join(P, f'assets/fonts/NotoSansKR-{wgt}.otf')
    if not os.path.exists(dst):
        from fontTools.ttLib import TTCollection
        TTCollection(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{wgt}.ttc').fonts[1].save(dst)
FONT = """@font-face{font-family:'KR';src:url('assets/fonts/NotoSansKR-Black.otf');font-weight:900}
@font-face{font-family:'KR';src:url('assets/fonts/NotoSansKR-Bold.otf');font-weight:700}"""

# photos
photos = []
for i, p in enumerate(brief['photos']):
    ext = os.path.splitext(p)[1].lower() or '.jpg'; name = f'p{i}{ext}'
    shutil.copy(os.path.join(bdir, p), os.path.join(P, 'assets/img', name)); photos.append(name)
PH = lambda i: photos[i % len(photos)]

# scenes (same order as make_promo.scene_plan, so v{i}.wav lines up)
sc = [('hook', brief['tagline'])] + [('point', p) for p in brief['points']] + ([('offer', brief['offer'])] if brief.get('offer') else []) + [('cta', brief['cta'])]
for i in range(len(sc)): shutil.copy(os.path.join(a.work, f'v{i}.wav'), os.path.join(P, f'assets/audio/v{i}.wav'))
vdur = [round(sf.info(os.path.join(P, f'assets/audio/v{i}.wav')).duration, 3) for i in range(len(sc))]
DUR = [round(max(2.8, d + 0.6), 3) for d in vdur]; DUR[-1] = round(DUR[-1] + 1.4, 3)  # the closing info needs ~2 s on screen
START = [round(sum(DUR[:i]), 3) for i in range(len(DUR))]; TOTAL = round(sum(DUR), 3)

sys.path.insert(0, os.path.join(ROOT, 'pipeline', 'shorts')); import music  # noqa: E402
music.make(os.path.join(P, 'assets/audio/music.wav'), TOTAL + 0.5, mood=brief.get('music', 'bright'))

WIN = dict(x=90, y=545, w=900, h=560); SUB_Y = 1120
BASE_CSS = f"""
#root{{position:absolute;inset:0;font-family:'KR',sans-serif;color:{INK}}}
.win{{position:absolute;left:{WIN['x']}px;top:{WIN['y']}px;width:{WIN['w']}px;height:{WIN['h']}px;border-radius:40px;overflow:hidden;box-shadow:0 24px 60px rgba(60,30,10,.22)}}
.cam{{position:absolute;inset:0}}
.cam img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.sub{{position:absolute;left:120px;width:768px;top:{SUB_Y}px;text-align:center;font-weight:900;font-size:54px;line-height:1.18;letter-spacing:-.02em;word-break:keep-all}}
.sub b{{color:{ACC};font-weight:900}}
.w{{display:inline-block}}
.badge{{position:absolute;left:130px;top:530px;width:150px;height:150px;border-radius:75px;background:{ACC};color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:64px}}
.ncard{{position:absolute;right:192px;top:900px;min-width:300px;height:170px;padding:0 40px;border-radius:30px;background:{INK};color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:96px;letter-spacing:-.02em}}
.ncard small{{font-size:48px;margin-left:6px;color:#FFD2B0}}
.stamp{{position:absolute;left:560px;top:590px;width:320px;height:320px;border-radius:160px;background:{ACC};color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:900;font-size:44px;line-height:1;border:8px solid #fff;box-shadow:0 18px 40px rgba(0,0,0,.25);text-align:center}}
.stamp .big{{font-size:96px;margin-top:8px}}
"""


def esc(s): return html.escape(s, quote=True)


def words(text):
    """One span per word; words holding a number are the accent colour."""
    return ' '.join(f'<span class="w">{"<b>" + esc(w) + "</b>" if re.search(r"\d", w) else esc(w)}</span>' for w in text.split())


def scene(sid, body, js):
    return f"""<template>
<style>{FONT}{BASE_CSS}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{sid}"] = tl;
</script>
</template>
"""


ENTER = ["{x:220,filter:'blur(14px)'},{x:0,filter:'blur(0px)'", "{y:180,filter:'blur(14px)'},{y:0,filter:'blur(0px)'",
         "{x:-220,filter:'blur(14px)'},{x:0,filter:'blur(0px)'", "{opacity:0,scale:.94},{opacity:1,scale:1"]


def common_js(sid, i, d):
    e = ENTER[i % len(ENTER)] if i else "{scale:1.04},{scale:1"
    return (f"tl.fromTo('#{sid} .win',{e},duration:.4,ease:'expo.out'}},0);\n"
            f"tl.fromTo('#{sid} .cam',{{scale:{1.0 if i % 2 == 0 else 1.06}}},{{scale:{1.07 if i % 2 == 0 else 1.0},duration:{d},ease:'none'}},0);\n"
            + ('' if sc[i][0] == 'cta' else f"tl.fromTo('#{sid} .sub .w',{{opacity:0,filter:'blur(6px)'}},{{opacity:1,filter:'blur(0px)',duration:.16,stagger:.07,ease:'power4.out'}},.3);\n") +
            f"tl.set('#{sid} .cam img',{{scale:1.28,x:{-50 if i % 2 else 50},y:-30}},{round(d * 0.55, 2)});\n")


FX = []
S = {}
pi = 0
for i, (kind, text) in enumerate(sc):
    sid = f's{i}'; d = DUR[i]; t0 = START[i]
    photo = PH(0) if kind == 'hook' else PH(len(photos) - 1) if kind == 'cta' else PH(i)
    body = f'<div class="win"><div class="cam"><img src="assets/img/{photo}"></div></div>'
    js = common_js(sid, i, d)
    if i: FX.append(('whoosh', t0))
    m = NUM.search(text)
    if kind == 'point':
        pi += 1
        body += f'<div class="badge"><span>{pi:02d}</span></div>'
        js += f"tl.fromTo('#{sid} .badge span',{{scale:0}},{{scale:1,duration:.5,ease:'back.out(1.6)'}},.38);tl.fromTo('#{sid} .badge',{{opacity:0}},{{opacity:1,duration:.1}},.38);\n"
        FX.append(('pop', t0 + .42))
        if m:
            tok = m.group(0).strip(); n = re.match(r'^(\d[\d,]*)(\D*)$', tok)
            if n and int(n.group(1).replace(',', '')) >= 2 and ',' not in n.group(1):
                v = int(n.group(1)); unit = esc(n.group(2).strip())
                body += f'<div class="ncard"><span class="n">0</span><small>{unit}</small></div>'
                js += (f"tl.fromTo('#{sid} .ncard',{{opacity:0,y:40}},{{opacity:1,y:0,duration:.4,ease:'expo.out'}},.55);\n"
                       f"const c{i}={{v:0}};tl.fromTo(c{i},{{v:0}},{{v:{v},duration:.9,ease:'power2.out',onUpdate:()=>{{document.querySelector('#{sid} .n').textContent=Math.round(c{i}.v)}}}},.6);\n")
                FX += [('tick', t0 + .6 + k * .15) for k in range(5)]
            else:
                body += f'<div class="ncard"><span>{esc(tok)}</span></div>'
                js += f"tl.fromTo('#{sid} .ncard',{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.35,ease:'back.out(2)'}},.6);\n"
                FX.append(('pop', t0 + .65))
    elif kind == 'offer':
        tok = m.group(0).strip() if m else '혜택'
        body += f'<div class="stamp"><div>{esc(brief["name"][:8])}</div><div class="big">{esc(tok)}</div></div>'
        js += (f"tl.fromTo('#{sid} .stamp',{{scale:2.4,rotation:-18,opacity:0}},{{scale:1,rotation:-8,opacity:1,duration:.32,ease:'power4.in'}},.55);\n"
               f"tl.fromTo('#{sid} .win',{{y:0}},{{y:10,duration:.06,yoyo:true,repeat:1,ease:'power1.out'}},.87);\n")
        FX.append(('stamp', t0 + .86))
    if kind == 'cta':
        name = brief['name']; letters = ''.join(f'<span class="k">{esc(ch)}</span>' for ch in name)
        info = ' · '.join(v for v in (brief.get('info') or {}).values())
        cw = min(560, 44 * len(name) + 8)
        body = body.replace('class="win"', 'class="win" style="height:470px"')
        body += (f'<div class="search" style="position:absolute;left:130px;top:1035px;width:750px;height:100px;border-radius:50px;background:#fff;box-shadow:0 14px 36px rgba(60,30,10,.18);font-weight:900;font-size:52px">'
                 f'<span style="position:absolute;left:40px;top:28px;width:38px;height:38px;border:7px solid {ACC};border-radius:50%"></span>'
                 f'<span style="position:absolute;left:110px;top:16px">{letters}</span>'
                 f'<span class="caret" style="position:absolute;left:{110 + cw}px;top:22px;width:5px;height:56px;background:{ACC}"></span></div>'
                 f'<div class="pin" style="position:absolute;left:500px;top:730px;width:80px;height:80px;border-radius:50% 50% 50% 0;background:{ACC};transform:rotate(-45deg);box-shadow:0 10px 24px rgba(0,0,0,.3);border:8px solid #fff"></div>'
                 f'<div class="info" style="position:absolute;left:120px;width:768px;top:1150px;text-align:center;font-weight:700;font-size:34px;line-height:1.35">{esc(info)}</div>')
        js += (f"tl.fromTo('#{sid} .search',{{opacity:0,y:40}},{{opacity:1,y:0,duration:.4,ease:'expo.out'}},.2);\n"
               f"tl.set('#{sid} .k',{{opacity:0}},0);tl.to('#{sid} .k',{{opacity:1,duration:.01,stagger:.14}},.6);\n"
               f"tl.fromTo('#{sid} .caret',{{x:-{cw}}},{{x:0,duration:{len(name)}*.14,ease:'steps({len(name)})'}},.6);\n"
               f"tl.fromTo('#{sid} .pin',{{y:-260,opacity:0}},{{y:0,opacity:1,duration:.45,ease:'bounce.out'}},{.6 + .14 * len(name) + .2:.2f});\n"
               f"tl.fromTo('#{sid} .info',{{opacity:0,filter:'blur(6px)'}},{{opacity:1,filter:'blur(0px)',duration:.25}},{.6 + .14 * len(name) + .5:.2f});\n")
        FX += [('tick', t0 + .6 + .14 * k) for k in range(len(name))] + [('pop', t0 + .6 + .14 * len(name) + .5)]
    else:
        body += f'<div class="sub">{words(text)}</div>'
    S[sid] = scene(sid, body, js)

for k, v in S.items(): open(os.path.join(P, f'compositions/{k}.html'), 'w').write(v)

dur = lambda f: round(sf.info(os.path.join(P, f)).duration, 3)
hosts = '\n'.join(f'<div id="{k}" class="clip" data-composition-id="{k}" data-composition-src="compositions/{k}.html" data-start="{START[i]}" data-duration="{DUR[i]}" '
                  f'data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:2"></div>' for i, k in enumerate(S))
voices = '\n'.join(f'<audio id="v{i}" class="clip" src="assets/audio/v{i}.wav" data-start="{round(START[i] + .25, 3)}" data-duration="{vdur[i]}" data-track-index="4" data-volume="1"></audio>' for i in range(len(sc)))
fxs = '\n'.join(f'<audio id="fx{j}" class="clip" src="assets/audio/{n}.wav" data-start="{round(t, 3)}" data-duration="{dur(f"assets/audio/{n}.wav")}" data-track-index="5" data-volume="0.9"></audio>'
                for j, (n, t) in enumerate(FX) if t < TOTAL - .3)
hook = brief.get('hook') or brief['tagline']
title = ' '.join(f'<span class="tw{" chip" if NUM.fullmatch(w.strip("?!.,")) or re.search(r"\d", w) else ""}">{esc(w)}</span>' for w in hook.split())
strip = ''.join(f'<img src="assets/img/{photos[k % len(photos)]}" style="left:{k * 300}px">' for k in range(max(10, len(photos) + 3)))
tag = '<div id="tag" data-layout-ignore>샘플 · 가상 매장</div>' if brief.get('sample') else ''
index = f"""<!doctype html>
<html lang="ko" data-composition-variables='[{{"id":"shop","type":"string","label":"가게 이름","default":{json.dumps(brief["name"], ensure_ascii=False)}}}]'>
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{FONT}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{PAPER}}}
#root{{font-family:'KR',sans-serif;color:{INK}}}
#paper{{position:absolute;inset:0;background:{PAPER}}}
#chip-shop{{position:absolute;left:0;right:0;top:300px;text-align:center}}
#chip-shop span{{display:inline-block;padding:10px 30px;border-radius:30px;background:{ACC};color:#fff;font-weight:700;font-size:34px}}
#title{{position:absolute;left:120px;width:768px;top:368px;text-align:center;font-weight:900;font-size:64px;line-height:1.18;letter-spacing:-.02em;word-break:keep-all}}
#title .chip{{display:inline-block;padding:0 14px;border-radius:16px;background:{ACC};color:#fff}}
#tag{{position:absolute;right:60px;top:200px;font-weight:700;font-size:28px;color:#857261}}
#strip{{position:absolute;left:40px;top:1330px;height:300px;width:4000px}}
#strip img{{position:absolute;top:0;width:280px;height:300px;object-fit:cover;border-radius:28px;opacity:.9}}
#prog{{position:absolute;left:0;top:1276px;height:8px;width:{W}px;background:{ACC};transform-origin:0 50%}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
<div id="paper"></div>
{tag}
<div id="chip-shop"><span data-var-text="shop">{esc(brief['name'])}</span></div>
<div id="title">{title}</div>
<div id="strip" data-layout-ignore>{strip}</div>
<div id="prog"></div>
{hosts}
<audio id="music" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-volume="0.35" data-fade-out="1"></audio>
{voices}
{fxs}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo('#title .chip',{{scale:1.25}},{{scale:1,duration:.55,ease:'back.out(2.2)'}},.15);
tl.fromTo('#strip',{{x:0}},{{x:-1140,duration:{TOTAL},ease:'none'}},0);
tl.fromTo('#prog',{{scaleX:0}},{{scaleX:1,duration:{TOTAL},ease:'none'}},0);
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open(os.path.join(P, 'index.html'), 'w').write(index)
print(json.dumps({'project': P, 'scenes': len(sc), 'total': TOTAL}))
if a.render:
    r = subprocess.run(['node', CLI, 'check', '--json'], cwd=P, capture_output=True, text=True)
    print(r.stdout[-1500:])
    subprocess.run(['node', CLI, 'render', '--output', os.path.abspath(a.render)], cwd=P, check=True)

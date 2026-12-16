"""Writes the HyperFrames project for the 모락 커피 motion-graphics sample (gage-shorts frame layout + motion graphics).
Re-run after editing the copy below; Studio edits to the written HTML are overwritten by a re-run."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

W, H = 1080, 1920
ACC, INK, PAPER = '#C8642C', '#1C1714', '#FBF4EC'
DUR = [3.367, 3.567, 4.167, 3.167, 4.333, 3.900]          # scene slots = the voiced cafe sample's scenes
START = [round(sum(DUR[:i]), 3) for i in range(len(DUR))]
TOTAL = round(sum(DUR), 3)
FONT = """@font-face{font-family:'KR';src:url('assets/fonts/NotoSansKR-Black.otf');font-weight:900}
@font-face{font-family:'KR';src:url('assets/fonts/NotoSansKR-Bold.otf');font-weight:700}"""

# shared look of every scene: the photo window and the line under it
WIN = dict(x=90, y=545, w=900, h=560)                     # photo window (decoration may leave the safe zone)
SUB_Y = 1120                                               # subtitle band, inside the 288-1248 safe zone
BASE_CSS = f"""
#root{{position:absolute;inset:0;font-family:'KR',sans-serif;color:{INK}}}
.win{{position:absolute;left:{WIN['x']}px;top:{WIN['y']}px;width:{WIN['w']}px;height:{WIN['h']}px;border-radius:40px;overflow:hidden;
  box-shadow:0 24px 60px rgba(60,30,10,.22)}}
.cam{{position:absolute;inset:0}}
.cam img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.sub{{position:absolute;left:120px;width:768px;top:{SUB_Y}px;text-align:center;font-weight:900;font-size:54px;line-height:1.18;letter-spacing:-.02em}}
.sub b{{color:{ACC};font-weight:900}}
.w{{display:inline-block}}
"""


def scene(sid, dur, body, css, js):
    return f"""<template>
<style>{FONT}{BASE_CSS}{css}</style>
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


def words(text, cls='w'):
    """One span per word; words wrapped in [] are the accent colour."""
    out = []
    for i, w in enumerate(text.split(' ')):
        hi = w.startswith('[')
        w = w.strip('[]')
        out.append(f'<span class="{cls}">{"<b>" + w + "</b>" if hi else w}</span>')
    return ' '.join(out)


WORDS_IN = "tl.fromTo('#{sid} .sub .w',{{opacity:0,filter:'blur(6px)'}},{{opacity:1,filter:'blur(0px)',duration:.16,stagger:.07,ease:'power4.out'}},{t});"
CAM = ("tl.fromTo('#{sid} .cam',{{scale:{a}}},{{scale:{b},x:{x},duration:{d},ease:'none'}},0);")
PUNCH = "tl.set('#{sid} .cam img',{{scale:{s},x:{x},y:{y}}},{t});"   # a punch-in is a cut: a set, not a tween

S = {}
# 1. hook: latte; the shop's line arrives word by word; the "1+1" in the title is a chip that pops
S['hook'] = scene('hook', DUR[0], f"""
<div class="win"><div class="cam"><img src="assets/img/latte.jpg"></div></div>
<div class="sub">{words('골목 끝, 매일 굽고 내리는 카페')}</div>""", '', """
tl.fromTo('#hook .win',{scale:1.04},{scale:1,duration:.6,ease:'expo.out'},0);
""" + CAM.format(sid='hook', a=1.0, b=1.08, x=0, d=DUR[0]) + WORDS_IN.format(sid='hook', t=0.35) + PUNCH.format(sid='hook', s=1.28, x=-60, y=-40, t=1.9))

# 2. point 1: numbered badge slides in, the barista photo with a punch-in on the tamper
S['p1'] = scene('p1', DUR[1], f"""
<div class="win"><div class="cam"><img src="assets/img/tamp.jpg"></div></div>
<div class="badge"><span>01</span></div>
<div class="sub">{words('바리스타가 내리는 [에스프레소]')}</div>""", f"""
.badge{{position:absolute;left:130px;top:530px;width:150px;height:150px;border-radius:75px;background:{ACC};color:#fff;
  display:flex;align-items:center;justify-content:center;font-weight:900;font-size:64px}}""", """
tl.fromTo('#p1 .win',{x:220,filter:'blur(14px)'},{x:0,filter:'blur(0px)',duration:.4,ease:'expo.out'},0);
tl.fromTo('#p1 .badge span',{scale:0},{scale:1,duration:.5,ease:'back.out(1.6)'},.25);
tl.fromTo('#p1 .badge',{opacity:0},{opacity:1,duration:.1},.25);
""" + CAM.format(sid='p1', a=1.04, b=1.0, x=-30, d=DUR[1]) + WORDS_IN.format(sid='p1', t=0.3) + PUNCH.format(sid='p1', s=1.3, x=60, y=30, t=1.9))

# 3. point 2: croissants; an oven clock card flips 07:58 -> 08:00 and says OPEN
S['p2'] = scene('p2', DUR[2], f"""
<div class="win"><div class="cam"><img src="assets/img/croissant.jpg"></div></div>
<div class="clock"><div class="lbl">오븐 오픈</div><div class="time"><span class="d d1">07:58</span><span class="d d2">07:59</span><span class="d d3">08:00</span></div></div>
<div class="sub">{words('아침 [8시] 갓 구운 크루아상')}</div>""", f"""
.clock{{position:absolute;left:470px;top:935px;width:400px;height:150px;border-radius:28px;background:{INK};color:#fff;overflow:hidden}}
.clock .lbl{{position:absolute;left:28px;top:18px;font-size:30px;font-weight:700;color:#f3c9a8}}
.clock .time{{position:absolute;left:28px;top:52px;width:344px;height:90px}}
.clock .d{{position:absolute;left:0;top:0;font-size:80px;font-weight:900;letter-spacing:.02em;line-height:90px}}
.clock .d3{{color:#FFB37A}}""", """
tl.fromTo('#p2 .win',{y:180,filter:'blur(14px)'},{y:0,filter:'blur(0px)',duration:.4,ease:'expo.out'},0);
tl.fromTo('#p2 .clock',{opacity:0,y:40},{opacity:1,y:0,duration:.45,ease:'expo.out'},.35);
tl.set('#p2 .d2,#p2 .d3',{opacity:0},0);
tl.fromTo('#p2 .d1',{y:0},{y:-90,opacity:0,duration:.18,ease:'power3.in'},1.05);
tl.fromTo('#p2 .d2',{y:90,opacity:0},{y:0,opacity:1,duration:.18,ease:'power3.out'},1.05);
tl.fromTo('#p2 .d2',{y:0},{y:-90,opacity:0,duration:.18,ease:'power3.in'},1.45);
tl.fromTo('#p2 .d3',{y:90,opacity:0},{y:0,opacity:1,duration:.2,ease:'back.out(1.8)'},1.45);
""" + CAM.format(sid='p2', a=1.0, b=1.06, x=-20, d=DUR[2]) + WORDS_IN.format(sid='p2', t=0.3) + PUNCH.format(sid='p2', s=1.3, x=-40, y=-60, t=2.4))

# 4. point 3: the room; 24 seat dots fill in while the number counts up to 24
dots = ''.join(f'<i class="dot" style="left:{(k % 8) * 46}px;top:{(k // 8) * 46}px"></i>' for k in range(24))
S['p3'] = scene('p3', DUR[3], f"""
<div class="win"><div class="cam"><img src="assets/img/room.jpg"></div></div>
<div class="seat"><div class="num"><span class="n">0</span><small>석</small></div><div class="grid">{dots}</div></div>
<div class="sub">{words('넓은 좌석 [24석]')}</div>""", f"""
.seat{{position:absolute;left:130px;top:865px;width:750px;height:230px;border-radius:28px;background:rgba(251,244,236,.94)}}
.seat .num{{position:absolute;left:36px;top:30px;font-size:120px;font-weight:900;color:{ACC};line-height:1}}
.seat .num small{{font-size:50px;margin-left:6px;color:{INK}}}
.seat .grid{{position:absolute;left:350px;top:46px;width:370px;height:140px}}
.dot{{position:absolute;width:34px;height:34px;border-radius:8px;background:{ACC}}}""", """
tl.fromTo('#p3 .win',{opacity:0,scale:.94},{opacity:1,scale:1,duration:.4,ease:'expo.out'},0);
tl.fromTo('#p3 .seat',{opacity:0,y:40},{opacity:1,y:0,duration:.4,ease:'expo.out'},.3);
tl.fromTo('#p3 .dot',{scale:0},{scale:1,duration:.22,stagger:.04,ease:'back.out(2)'},.55);
const c = {v:0};
tl.fromTo(c,{v:0},{v:24,duration:24*.04+.2,ease:'none',onUpdate:()=>{document.querySelector('#p3 .n').textContent=Math.round(c.v)}},.55);
""" + CAM.format(sid='p3', a=1.08, b=1.0, x=30, d=DUR[3]) + WORDS_IN.format(sid='p3', t=0.3))

# 5. offer: the latte 1+1 stamp slams down; a 14:00-17:00 time bar fills
S['offer'] = scene('offer', DUR[4], f"""
<div class="win"><div class="cam"><img src="assets/img/pour.jpg"></div></div>
<div class="stamp"><div>라떼</div><div class="big">1+1</div></div>
<div class="bar"><span class="t0">14:00</span><div class="track"><div class="fill"></div></div><span class="t1">17:00</span></div>
<div class="sub">{words('평일 오후 [2~5시] 라떼 [1+1]')}</div>""", f"""
.stamp{{position:absolute;left:540px;top:590px;width:320px;height:320px;border-radius:160px;background:{ACC};color:#fff;
  display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:900;font-size:46px;line-height:1;
  border:8px solid #fff;box-shadow:0 18px 40px rgba(0,0,0,.25)}}
.stamp .big{{font-size:118px;margin-top:8px}}
.bar{{position:absolute;left:140px;top:1010px;width:740px;height:80px;border-radius:40px;background:rgba(28,23,20,.92);color:#fff;font-weight:900;font-size:34px}}
.bar .t0{{position:absolute;left:30px;top:20px}} .bar .t1{{position:absolute;right:30px;top:20px}}
.bar .track{{position:absolute;left:150px;right:150px;top:34px;height:12px;border-radius:6px;background:rgba(255,255,255,.2);overflow:hidden}}
.bar .fill{{position:absolute;left:0;top:0;bottom:0;width:100%;background:#FFB37A;transform-origin:0 50%}}""", """
tl.fromTo('#offer .win',{x:-220,filter:'blur(14px)'},{x:0,filter:'blur(0px)',duration:.4,ease:'expo.out'},0);
tl.fromTo('#offer .stamp',{scale:2.4,rotation:-18,opacity:0},{scale:1,rotation:-8,opacity:1,duration:.32,ease:'power4.in'},.55);
tl.fromTo('#offer .win',{y:0},{y:10,duration:.06,yoyo:true,repeat:1,ease:'power1.out'},.87);
tl.fromTo('#offer .bar',{opacity:0,y:30},{opacity:1,y:0,duration:.4,ease:'expo.out'},1.2);
tl.fromTo('#offer .fill',{scaleX:0},{scaleX:1,duration:1.1,ease:'power2.inOut'},1.45);
""" + CAM.format(sid='offer', a=1.0, b=1.07, x=0, d=DUR[4]) + WORDS_IN.format(sid='offer', t=0.3))

# 6. CTA: cake photo; a map search bar types the shop name, a pin drops, address and hours
name = '모락 커피'
letters = ''.join(f'<span class="k">{ch}</span>' for ch in name)
S['cta'] = scene('cta', DUR[5], f"""
<div class="win short"><div class="cam"><img src="assets/img/cake.jpg"></div></div>
<div class="search"><span class="glass"></span><span class="q">{letters}</span><span class="caret"></span></div>
<div class="pin"></div>
<div class="info"><div>OO시 OO로 12</div><div>매일 08:00 ~ 21:00</div></div>""", f"""
.win.short{{height:470px}}
.search{{position:absolute;left:130px;top:1035px;width:750px;height:100px;border-radius:50px;background:#fff;
  box-shadow:0 14px 36px rgba(60,30,10,.18);font-weight:900;font-size:52px}}
.search .glass{{position:absolute;left:40px;top:28px;width:38px;height:38px;border:7px solid {ACC};border-radius:50%}}
.search .q{{position:absolute;left:110px;top:16px}}
.search .caret{{position:absolute;left:350px;top:22px;width:5px;height:56px;background:{ACC}}}
.pin{{position:absolute;left:500px;top:730px;width:80px;height:80px;border-radius:50% 50% 50% 0;background:{ACC};transform:rotate(-45deg);
  box-shadow:0 10px 24px rgba(0,0,0,.3);border:8px solid #fff}}
.info{{position:absolute;left:120px;width:768px;top:1142px;text-align:center;font-weight:700;font-size:34px;line-height:1.35}}""", """
tl.fromTo('#cta .win',{opacity:0,scale:1.05},{opacity:1,scale:1,duration:.4,ease:'expo.out'},0);
tl.fromTo('#cta .search',{opacity:0,y:40},{opacity:1,y:0,duration:.4,ease:'expo.out'},.2);
tl.set('#cta .k',{opacity:0},0);
tl.to('#cta .k',{opacity:1,duration:.01,stagger:.14},.6);
tl.fromTo('#cta .caret',{x:-240},{x:0,duration:5*.14,ease:'steps(5)'},.6);
tl.fromTo('#cta .pin',{y:-260,opacity:0},{y:0,opacity:1,duration:.45,ease:'bounce.out'},1.45);
tl.fromTo('#cta .info div',{opacity:0,filter:'blur(6px)'},{opacity:1,filter:'blur(0px)',duration:.2,stagger:.12,ease:'power4.out'},1.75);
""" + CAM.format(sid='cta', a=1.0, b=1.05, x=0, d=DUR[5]))

for k, v in S.items():
    open(f'compositions/{k}.html', 'w').write(v)

# root: the frame (paper, chip, fixed hook title, progress), the scene hosts, voice, music and effects
ids = list(S)
hosts = '\n'.join(f'<div id="{k}" class="clip" data-composition-id="{k}" data-composition-src="compositions/{k}.html" data-start="{START[i]}" '
                  f'data-duration="{DUR[i]}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:2"></div>'
                  for i, k in enumerate(ids))
import soundfile as sf
dur = lambda f: round(sf.info(f).duration, 3)
voices = '\n'.join(f'<audio id="v{i}" class="clip" src="assets/audio/v{i}.wav" data-start="{round(START[i] + .25, 3)}" data-duration="{dur(f"assets/audio/v{i}.wav")}" data-track-index="4" data-volume="1"></audio>'
                   for i in range(6))
fx = [('pop', START[0] + .62), ('whoosh', START[1]), ('pop', START[1] + .3), ('whoosh', START[2]), ('tick', START[2] + 1.06),
      ('tick', START[2] + 1.46), ('whoosh', START[3]), ('pop', START[3] + .6), ('pop', START[3] + 1.2), ('whoosh', START[4]),
      ('stamp', START[4] + .86), ('whoosh', START[5])] + [('tick', START[5] + .6 + .14 * j) for j in range(5)] + [('pop', START[5] + 1.9)]
fxs = '\n'.join(f'<audio id="fx{j}" class="clip" src="assets/audio/{n}.wav" data-start="{round(t, 3)}" data-duration="{dur(f"assets/audio/{n}.wav")}" data-track-index="5" data-volume="0.9"></audio>'
                for j, (n, t) in enumerate(fx))
hook = '평일 오후, 라떼가 <span class="chip">1+1</span>인 카페?'
STRIP = ''.join(f'<img src="assets/img/{n}.jpg" style="left:{i*300}px">' for i, n in enumerate(['latte','tamp','croissant','room','pour','shot','cake','latte','tamp','croissant']))
html = f"""<!doctype html>
<html lang="ko" data-composition-variables='[{{"id":"shop","type":"string","label":"가게 이름","default":"모락 커피"}}]'>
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
#title{{position:absolute;left:120px;width:840px;top:368px;text-align:center;font-weight:900;font-size:64px;line-height:1.18;letter-spacing:-.02em}}
#title .chip{{display:inline-block;padding:0 14px;border-radius:16px;background:{ACC};color:#fff}}
#tag{{position:absolute;right:60px;top:200px;font-weight:700;font-size:28px;color:#857261}}
#strip{{position:absolute;left:40px;top:1330px;height:300px;width:3000px}}
#strip img{{position:absolute;top:0;width:280px;height:300px;object-fit:cover;border-radius:28px;opacity:.9}}
#prog{{position:absolute;left:0;top:1276px;height:8px;width:{W}px;background:{ACC};transform-origin:0 50%}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
<div id="paper"></div>
<div id="tag" data-layout-ignore>샘플 · 가상 매장</div>
<div id="chip-shop"><span data-var-text="shop">모락 커피</span></div>
<div id="title"><span class="tw">평일 오후,</span><br><span class="tw">라떼가</span> <span class="tw chip">1+1</span><span class="tw">인 카페?</span></div>
<div id="strip" data-layout-ignore>{STRIP}</div>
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
open('index.html', 'w').write(html)
print('scenes', START, 'total', TOTAL)

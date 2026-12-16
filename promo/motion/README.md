# Motion-graphics version (HyperFrames, 2026-12-16)

Owner asked for simple motion graphics ("간단한 모션 그래픽 … 해줘"). HyperFrames (HeyGen, Apache-2.0, free, renders locally)
turns an HTML/GSAP project into MP4. Skills are installed in ~/.claude/skills/hyperframes; run the CLI as
`node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs <command>` inside the project.

`cafe_build.py` writes the 모락 커피 sample project (1080×1920, 22.5 s): fixed hook title with a popping "1+1" chip,
photo window with punch-in cuts, numbered badge, oven clock flipping 07:58→08:00, 24-seat counter with dots,
"라떼 1+1" stamp + 14:00–17:00 bar, map search bar typing the shop name + pin drop, a slow photo filmstrip below,
pop/whoosh/tick/stamp sounds on the visible actions. Text stays inside the Shorts/Reels safe zone (y 288–1248).

Rebuild:
1. `node …/plugin-cli.mjs init cafe-mg --skip-skills --skill=hyperframes`, copy `cafe_build.py` in as `build.py`.
2. assets/img ← promo/briefs/samples/cafe_*.jpg (latte tamp croissant room pour shot cake);
   assets/audio ← v0..v5.wav + music.wav from a `make_promo.py briefs/sample_cafe_multi.json` work dir;
   assets/fonts ← Noto Sans CJK KR Black/Bold (fontTools: TTCollection('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc').fonts[1]).
3. `python3 build.py`, then `check --json` (fix every error), `snapshot --at …`, `render --output out.mp4` (~80 s).
Scene times come from the voiced render (DUR list); change them if the voice lines change.

# 지원금 레이더 롱폼 대본 가이드 (2026-12-20)

Why this exists: the owner watched the first long-form (2026-12-19 어르신) and said it felt meaningless — "숫자 나열식의 뻔한 내용",
a press release read aloud, and the dubbing sounded unnatural. That card listed budget figures ("130만 개", "6.8만 개 늘어요",
"역대 최대 규모") with no answer to the viewer's real question: *am I eligible, how much do I get, what do I do, what do I lose if I wait.*

## What the references do (checked 2026-12-20)
- Korean senior-welfare channels that grow (실버로그, 백세추구, 봄꿈실버정보, 백세복지 on vling.net) sell one promise: money people
  "억울하게 놓치는" — and they explain *strategy* (삭감 방지, 같이 받을 수 있는 것, 신청 타이밍), "라디오처럼 편안히" in a calm voice.
  None of them reads a budget table.
- YouTube script guides (StudioBinder, Celtx, vidIQ, Toptal, creatorskills long-form system): open with the payoff, not a greeting;
  promise what the viewer will know by the end; re-hook with an open loop every 45–60 s; each point ends with a mini-payoff;
  show, don't tell — the screen carries half the story; read the script aloud — if it cannot be said smoothly, rewrite it.

## The shape of every video
1. **Hook (0:00–0:20)** — one concrete person and the money at stake. "혼자 사는 72세 김 할머니, 국민연금이 있어서 기초연금은
   못 받는 줄 알았대요. 계산해 보니 매달 이십만 원 넘게 놓치고 있었어요." No greeting, no channel name, no "오늘은".
2. **Promise (0:20–0:40)** — "이 영상 끝나면 세 가지를 아시게 돼요: 내가 대상인지, 얼마인지, 어디서 신청하는지."
3. **Chapters (each 60–120 s)**, every one in this order:
   - *상황* — a made-up but typical household (`case` slide). Its own numbers go in `number_ok`.
   - *규칙 하나* — the one rule that decides it, in plain words (`big` or `compare`).
   - *계산* — that household's money worked out (`calc`).
   - *오해/실수* — what people get wrong and what it costs (`myth`).
   - *다음 예고* — one line that opens the next chapter's question ("그런데 재산이 집 한 채 있으면 어떻게 될까요?").
4. **Self-check (`check`)** — 3–5 yes/no questions the viewer answers for themself.
5. **One action** — the single next step (where, what to bring), then the comment prompt. No "좋아요 구독" sermon.

## Rules the validator enforces (`python3 radar/longform.py validate CARD`)
- Every middle chapter has a `case` slide and a `myth` (or `compare`) slide; the last chapter has a `check` slide.
- No more than 2 `rows` slides in a row; at most 3 numbers on one slide, 2 in one spoken line.
- Spoken lines 8–60 characters; no line that is only a list fragment ("노인일자리," on its own).
- Banned press-release phrases in `say`: 역대 최대, 밝혔어요/밝혔습니다, 확정됐습니다, 예정입니다, 증액, 편성, 규모로.
- A question to the viewer at least every 8 lines.
- `review` block present and passed (see below) before `make`.

## Spoken Korean for the AI voice
- Write how a kind neighbour talks: "~거든요", "~잖아요", "그런데요", "여기서 중요한 건요". Mix short and medium sentences.
- Round in speech, exact on screen: say "약 삼십오만 원", show "349,700원".
- One idea per line; join list items into a sentence ("공익활동, 역량활용, 공동체사업단 세 가지가 있어요").
- Pauses come from punctuation: use commas where a person breathes.

## Never say the same thing twice (owner 2027-01-01: "같은 말을 반복한다던지 … 진짜 사람이 말하는것 처럼 수정해")
`validate` now refuses a card that breaks the first two; the rest come as warnings the writer must fix or judge.
- One amount is spoken in at most 2 lines of the whole video (약 칠십만 and 약 칠십일만 count as the same). On later slides the
  screen shows it and the voice says "화면에 나온 이 금액", "그만큼", "이 기준".
- A persona is named in at most 6 lines. After the first time leave the subject out or say "이 집", "이분".
- Each fact is explained once. The hook raises it, the chapter explains it, the myth slide says what to DO, and the check slide asks
  only the question (no second explanation). Read every `same point twice?` warning and cut one of the two lines.
- Vary the words: a noun in over a fifth of the lines (기준, 소득인정액, 생계급여) is replaced by "그 금액", "이 돈", or dropped.
- Connect lines the way people do: "그럼", "근데요", "그러니까", and let a short line follow a long one.
- The first `big` slide gets a `photo` (Pexels, `tools/pexels_pick.py`; objects or places, never a recognisable face).
  The file must exist when `make` runs: save it in OUT and set the path.

## Review loop (writer + independent checkers)
Run by the long-form scheduled task. Each checker is a separate subagent (Agent tool) that sees only the card and the evidence,
not the writer's reasoning, so the work is not grading itself.
1. **Research agent** — searches the web for 3–5 explainer videos/articles and real questions (네이버 지식iN, 커뮤니티, YouTube comments
   seen in search results) on the topic; writes `angles` into the card: the 3 questions viewers actually ask, the common mistake, the
   best persona. Never copies their wording.
2. **Writer** (main session) — writes the card from `angles` + evidence, following this guide.
3. **Fact checker agent** — for every on-screen number and every claim, quote the evidence line that supports it, or mark FAIL.
   Persona numbers must be in `number_ok`. Output `review.facts: {pass, fails:[…]}`.
4. **Viewer critic agent** — plays a 68-year-old 시청자 and a 35-year-old 자녀 who look it up for parents; scores 1–5 on
   hook, 내 얘기 같음 (relevance), 이해 쉬움, 말이 자연스러움 (read every line aloud in their head), 지루한 곳 없음, and lists the
   3 lines to cut or rewrite. Pass = average ≥ 4.0 and no score < 3.
5. Writer revises; repeat 3–4 up to three more times (4 review passes in all; the 2026-12-20 sample needed 4: fact fails 8→4→1→0, critic 3.67→4.0). Save `review: {facts, critic: {scores, notes}, rounds}` in the card.
   If it still fails after the 4th pass, do not publish: save the card, tell the owner in the report, skip that slot.

## Agent prompts (copy, fill CARD; run 2 and 3 in parallel, background)
**1. Research** — "Research the Korean benefit topic <TOPIC> for a YouTube explainer aimed at <AUDIENCE>. Use WebSearch only.
Find 3–5 explainer videos or articles (titles + what angle they take) and the questions real people ask (네이버 지식iN,
커뮤니티 글, 유튜브 댓글 that appear in search results). Return JSON {questions:[3 most common], mistake: the most costly
misunderstanding, persona: one typical household, angles:[how the good references open and what they show]}. Do not invent facts;
mark anything that would need an official source as 'needs evidence'."
**2. Fact checker** — "You are an independent fact checker … Card: CARD. For EVERY narration line and every on-screen text decide
SUPPORTED (quote the snapshot sentence) / PERSONA (in number_ok) / ARITHMETIC (show the math) / FAIL. grep the snapshots before
failing. No outside knowledge. Do not edit files. Reply ONLY JSON {pass, fails:[{where,text,why,fix}], notes}."
**3. Viewer critic** — "You are a viewer critic … read CARD and radar/LONGFORM_SCRIPT.md. Play (A) the target viewer and (B) an
adult child looking it up for them; read every line aloud in your head. Score 1–5: hook, relevance, clarity, naturalness,
no_boring_parts, professionalism; give up to 5 rewrites and what is missing (say 'needs evidence' for facts). Do not edit files.
Reply ONLY JSON {scores, average, pass (avg ≥ 4.0, none < 3), rewrites, missing}."
Save as `card.review = {facts: <2>, critic: <3>, rounds: n}` (keep the JSON as returned).

## Pace (owner 2026-12-20: "대화 자체가 좀 느려서 지루한 느낌")
- Since 2027-01-01 (owner: "발음이 눌리는거") the voice runs at tempo 1.2 with rubberband and keeps pauses of 0.35 s; gaps 0.1 s between sentences,
  0.35 s at a screen change. `make` notes any line under 4.8 syllables/s.
- Cut every line that only announces the next thing ("이 경우에 가장 먼저 볼 게 있어요", "바로 ○○이에요") or repeats the screen.
- Change the screen at least every 20 s; a slide with more than 4 lines splits into two.

## Title + thumbnail team (owner 2026-12-20: "썸네일과 제목이 롱폼에서는 제일 중요한거 같으니까 이거 따로 해서 전담")
**4. Packaging agent** — after the script passes. Reads the card (what the video really delivers) and the evidence, searches how
strong Korean 복지/연금 videos word titles and thumbnails, and returns 3 packages with different angles (myth-bust, loss,
self-check …) as `card.packages` (format in `radar/lf_thumb.py`). Rules: line1 ≤ 10 chars, line2 ≤ 12, one red highlight word,
badge ≤ 6 chars, numbers only from evidence, title starts with the searched keyword and ≤ 60 chars, persona marked 예시;
never 누구나 / 무조건 / 100% / 공짜 / implying everyone gets the maximum. Photos: Pexels (`tools/pexels_pick.py search …`),
objects/hands/houses, never a stranger's face as the persona.
**5. Thumbnail critic agent** — separate. Gets `thumbs_sheet.jpg` (all variants at feed size, made by
`python3 radar/lf_thumb.py CARD OUT`) and the titles; plays a 68-year-old scrolling the feed and an adult child; checks
readability at 360 px, one focal point, honesty vs the video; scores each 1–5 and picks `package_pick`. A package that
over-promises is dropped, not fixed by the critic. Upload the pick as the thumbnail; if Studio offers "테스트 및 비교"
(Test & Compare), add all variants there with their titles.

## After the render: voice · script · subtitle QA (owner: "음성.대본.자막 … 중복이나 혹은 자연스러운지 체크할수 있는 에이전트")
**6. Render QA agent** — runs `python3 radar/lf_qa.py CARD OUT` (near-duplicate lines, phrases said 3+ times, same endings,
voice vs script from the ASR transcript, pace per line, long silences, subtitle chunk length, money on screen the narration
never says), then reads `qa_report.json`, `qa.jpg` and 4–6 stills (`ffmpeg -ss T -i video.mp4 -frames:v 1`), and answers JSON
{pass, fix: [{line, problem, rewrite}]}. Blocking: a line heard differently from the script (sim < 0.8), a near-duplicate line,
a subtitle that does not match what is said. Fix the card, re-render only if a line changed, re-run lf_qa.
What the first render QA (2026-12-20) caught and the code now does: a checklist that appeared slower than the voice
(now one item per line when a slide has more lines than items, or set `reveal: [1,2,3,4,4,4]` per line), first syllables
clipped at the cuts between lines (50 ms lead now), subtitles in Hangul numbers (now digits like the screen: `to_digits`),
long lists of names that the voice slurs (write "공무원, 군인, 사립학교 교직원 연금" not four compound nouns), the same
amount said 3–4 times (max 2 lines since 2027-01-01, see "Never say the same thing twice").
- The voice model can say a phrase twice by itself (2027-01-01: "이백이십일만 원대예요" ×2 passed the old check). Extra speech now lowers
  the score in `lcs_ratio` (shorts and promos too) and the line is taken again; still read `heard` for repeats.
- On a `calc` slide the answer goes in `total[1]` (the big orange side), the label in `total[0]`.
- `lf_qa` also lists the words that sound pressed (Whisper word times). Retake those lines: `LF_RETAKE="part of line A|part of line B"`
  before `make` (other takes come from the cache), or shorten the line.
- Exact won amounts with many digits ("삼십사만 구천칠백 원") were heard as 33만 by both ears in 3 takes: say the rounded
  amount ("약 삼십오만 원") and leave the exact figure to the screen.

## AI pictures for thumbnails — the default since 2026-12-20 (owner: "생성형으로 만든 이미지로") (Nano Banana, owner 2026-12-20: "나노 바나나 … 맞는 그림 생성해서 썸네일로"; owner paid ₩8,000)
- Zapier app "Google AI Studio (Gemini)", action `generate_image` (tool google_ai_studio_gemini_generate_image),
  model `gemini-2.5-flash-image`, connection 02f0c722-f79e-8193-9d8a-6dea3962fa88. ~US$0.039 (~55원) per picture:
  at most 3 per long-form (one per package), never in a loop, never for Shorts unless the owner asks.
- The packaging agent writes `thumb.photo_prompt` (English): the scene, subject on the right third, dark empty left half for text,
  "no face visible, no text, no letters, no logos, no watermark". Never a recognisable face, a real person, a government logo or a
  fake document. The result is a 1024x1024 PNG; lf_thumb crops it.
- Download: the result is a zapier-dev-files.s3.amazonaws.com URL. The workspace proxy blocks that host unless the owner adds it
  under claude.ai Settings > Capabilities (allowed domains). Until then: open the URL in Chrome (it downloads to the owner's
  Downloads as a .tmp/.png) and stage it with the device bridge (`device_stage_files`). If neither works, fall back to Pexels.
- Save it as OUT/ai_<n>.jpg and set `thumb.photo` to that path, then run lf_thumb. First test 2026-12-20: elderly hands with a
  house key over a passbook — worked well in the dark style.

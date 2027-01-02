# 지원금 레이더 shorts pipeline

Korean info shorts about government/local subsidies (YouTube @jiwongeumradar, channel id UCf_4uh8PjZKkUBU5ncjQJEg).
Separate brand from Hangeul Village; it only shares this repository.

1. `bash radar/setup.sh` (voice model Supertonic-3, Korean ASR checker, fonts if the system has no Noto CJK)
2. Write a card JSON (see `cards/2026-11-07_gg-youth-basic-income-q4.json`), then
   `python3 radar/make.py CARD.json OUT_DIR [--hook target|deadline|check] [--voice M5 (default) | M1-M5 | F1-F5]`
3. OUT_DIR gets `video.mp4` (25–40 s, 1080x1920), `thumb.jpg` (custom Shorts thumbnail), `copy.txt`
   (YouTube title/description/tags/pinned comment, Instagram and TikTok captions), `qa.png`
   (first frame, end of every scene, thumbnail) and `manifest.json` (`qa.pass`, `qa.issues`, voice check).

**Since 2027-01-02 tomorrow's video is made at 16:37 by its own task with the acted voice: `radar/MAKE_DAILY.md`.** The 18:23 run uploads it and makes one itself only when it is missing.

## Run (since 2026-11-16: use the runner, not make.py directly)
**Blog (2026-12-29):** every run also follows "Long Tistory posts" below (long post JSON before 5d, step 5g: 2 rewrites).
**Precedence:** where a scheduled-task prompt still says `python3 radar/make.py CARD OUT …` or `python3 radar/blog.py …`,
run the matching `run.py` command instead (same output files, plus validation and bundle.json). For the phone kit captions
use `python3 radar/run.py kit radar/videos/<date>_<slug>.txt`. If `yt_readback.js` says ok:false but the fields look right
on screen, trust the screen and continue (the dialog DOM can change); note it as a lesson.
1. Write the card (fact gate first), then:
   `python3 radar/run.py make radar/cards/CARD.json /tmp/radar_out --today YYYY-MM-DD`
   - Validates the card first (`validate_card.py`): missing fields, deadline < publish+3 days, Arabic digits in `say`,
     exaggeration words, numbers in title/headline not found in facts, missing `verified.at`. Errors stop it before rendering.
   - Renders (one automatic retry on a non-card failure) and writes `bundle.json`: YouTube title/description/tags/pinned
     comment, phone-kit captions (`kit.ig_caption`, `kit.tt_caption`: links removed, ≤ 5 hashtags), files, QA.
   - Exit 0 = ready to upload. Exit 1 = read the printed JSON (`step`: validate / render / qa) and fix; never upload past it.
2. After the YouTube upload gives the video id:
   `python3 radar/run.py blog radar/cards/CARD.json /tmp/radar_out/blog --yt VIDEO_ID` -> `tistory/` and `naver/` posts.
3. Browser helpers: `tools/browser/tistory_post.js` (body insert + length check), `tools/browser/yt_readback.js`
   (check the upload form really holds the title/description/not-for-kids before 예약).
4. Before any commit: `python3 tests/test_radar.py` and `bash tools/check_secrets.sh`.

## Card rules (the facts are the product: never guess)
- **No repeats (owner 2026-12-15):** a program we already posted (any earlier card in `radar/cards`) is never made again, not as a
  deadline reminder, not in another colour or year. `run.py make`, `make.py` and `validate_card.py` stop with "duplicate topic".
  Only the blog roundup may list covered programs (the weekly TOP 5 ranking stopped 2026-12-15). Before searching, list `radar/cards/*.json` programs
  and pick something new; if no new program passes the fact gate today, make nothing and say so.
- **Remake of our own hit (owner 2026-12-24, "전부 적용해줘"):** the one exception to No repeats. At most ONE a week, and only when
  no new program passes the fact gate or on a day the topic list is thin: pick one of OUR OWN top-3 single cards by `views_48h`
  in radar_videos (now: basic-pension-1215, 1,206 views) whose program is still open, re-check every fact today (new evidence and
  snapshots), and make it with a NEW angle: a different myth, audience slice or question, a new title and headline. Set
  `"remake": {"of": "<earlier card id>", "angle": "<what is new>"}`. `validate_card.py` allows it only if the earlier card is ≥ 21
  days old, not remade in the last 60 days, and no other remake ran in the 6 days before. Never reuse anyone else's video.
- **Evidence (required for cards published from 2026-11-17):** `"evidence": [{"url": "<official page>", "quote": "<the exact
  sentences copied from it>"}]`. `validate_card.py` checks that EVERY number and date in `facts`, `amount`, `deadline`
  (and ranking items) appears in some quote — 349,700원 = 34.97만 원 and 2026.11.30 = 11월 30일 count as the same. A number
  with no quote is an error: copy the official sentence that contains it, or fix the fact. Quote official text only
  (news quotes only when the official page will not open, and then from 2 agreeing reports).
- **Snapshot (required from 2026-11-18, do it already):** for each evidence item save the page's raw text exactly as the
  tool returned it (Chrome `get_page_text` or WebFetch output) to `radar/evidence/<card id>/<n>.txt` and set
  `"snapshot": "radar/evidence/<card id>/<n>.txt"`; commit it with the card. The validator requires the quote to appear
  in that file word for word (spacing ignored) and the file to be the whole page (≥ 800 chars). Never type or edit a
  snapshot by hand: it is the proof that the quote was not invented.
- Every number, date, condition and exclusion must come from the official notice (government/city site,
  복지로, 정부24, 고용24, 잡아바 …) or, if the official page will not open, from at least two news
  reports that agree. Record what was checked in `verified`. If a fact cannot be confirmed, leave the topic.
- Only programs that are open now or open within 7 days, with a deadline at least 3 days after publish_date
  (or 상시 신청). Nationwide or big-region (서울/경기/인천/부산 …) programs first.
- `beats.<scene>[].say` is what the voice reads: write numbers in Hangul (이천일 년, 이십오만 원, 십이월 일일,
  오후 여섯 시). `cap` is the caption with digits. `expect` lists digit strings the speech checker must hear.
- **Shorts format v2 (owner 2026-12-20: "새쇼츠형식으로")** — every new card from 2026-12-21:
  hook (2 beats: a myth/question line, e.g. "집 있으면 기초연금 못 받는다?", then the money at stake in one line) →
  `myth` (2 beats: `{"wrong": …, "say": "아니에요.", …}` then `{"right": …, "sub": …}`; the most common real misunderstanding of
  this program, sourced like any fact) → check (1–3 conditions, the one threshold first) → steps (2: the cost of waiting or the
  deadline, then ONE action) → cta (1 beat). `headline` = the myth as a question (line1 ≤ 10, line2 ≤ 12), `headline_type: question`,
  `myth_title` (default "이거 오해예요"). Aim 28–38 s. No beat that only repeats the hook. When no honest myth exists for the
  program, keep the old order (hook → check → steps) but still open with a question. Sample:
  `radar/longform_samples/sample-v2-basic-pension-short.json`. Before rendering, run ONE checker agent (fact check + viewer
  critic in one, prompt in radar/LONGFORM_SCRIPT.md agents 2–3, Shorts pace) and fix what it finds.
- **Length test (owner 2026-12-24):** top senior shorts run 16–29 s; ours run 28–41 s. From publish_date 2026-12-25 every card
  sets `length_variant`: EVEN day → `"short"` (aim 20–27 s: hook 2 beats, myth 2, check 1–2 items, steps 1 action, cta 1; make.py
  fails a short over 30 s), ODD day → `"std"` (28–38 s as above). The validator enforces the day rule. Daily step 1 compares
  `views_48h` (and YouTube "계속 시청함" when read) median short vs std once each has ≥ 4 videos 48 h old; write
  radar_config.length_test {short: {n, median}, std: {n, median}, winner, decided_at} and, when one wins by ≥ 20 %, use it for
  every card after that (say it in the message). Until then keep alternating.
- Old scenes (still valid): hook (2 beats: audience, then amount), check (2–5 conditions; `bad: true` = exclusion),
  steps (2–4), deadline (1 beat, omit for 상시), cta (2 beats, keep as in the example).
- Hooks (A/B/C test): `target` (audience big), `deadline` (D-N big; give `hook_beats.deadline` voice lines,
  e.g. "마감 이십사 일 전, …"), `check` (3초 체크). Thumbnail and first frame always show audience + amount.
- Title ≤ 60 chars: audience + amount + action + (M/D 마감). No exaggeration ("누구나", "무조건" are banned)
  and no promise that the viewer will be selected.

## Looks (since 2027-01-02, owner: "영상마다 차별점을 더 주어서") — wins over the daily prompt
Each card keeps all its usual fields (facts, evidence, beats: the blog and captions use them) and adds `world_card`, the script of the video.
Pick the look that suits the topic, never yesterday's look (`radar/world.py check_look`). Samples: `tools/worlds/cards/radar-*.json`.
- `chat`: a family text conversation. The parent says the common misunderstanding, the child answers, 2 cards carry the facts. Two voices.
- `receipt`: the money printed line by line. For programs with an amount that can be worked out for one household (example figures in `assumed`).
- `page`: a list for one age or birth year, complete from frame 0; the spoken row lights up. At least 2 of 4 videos (OPERATIONS.md §12).
- `ox`: two or three O/X questions; at least one answer must surprise. For programs with several conditions.
- `call`: a parent and child on the phone, the speaker's half grows; good for correcting a rumour. `toon`: a webtoon strip with bubbles; good for a little-known twist.
  Both need pictures and acted takes (OPERATIONS.md §12): live sessions only.
- `classic`: the old card look, at most once in 4 videos (`"look": "classic"`, no world_card).
Rules: the source on screen (`foot` or `brand`: "출처: …"), "예시" on every made-up household, 15–35 s, one fact said once, last beat = one
action. An exclusion that changes who qualifies (a region, an age) must be on screen, not only in the description. Every number needs an
evidence quote. The checker agent reads the world_card too. thumb.jpg = the first frame.
When three looks all feel used up, draw a new one in `tools/worlds/worlds.html` instead of recolouring.

## Number double-check (owner approved 2026-12-15)
Every line with money, dates or counts is heard twice: the Korean ASR (sherpa, `expect`/similarity) and Whisper (`tools/num_check.py`,
faster-whisper small; numbers from `cap` digits, else from the Korean number words in `say`). Both fail → QA issue (fix the line).
Only Whisper fails → a review note: Whisper itself mishears some amounts (339,700 for 349,700 while sherpa heard 삼십사만 구천칠백),
so read the line in voice_report before posting. Long-form makes one more take when both ears are unsure.

## Audience insights: weekly comment study (owner 2026-12-24)
Every Monday run (before step 3), read-only, ≤ 10 min: YouTube search "기초연금 쇼츠", "노인 지원금", "어르신 혜택" (Shorts
filter) → the 5 most-viewed shorts from the last 30 days by Korean channels about welfare/subsidies. For each read the title and
the top ~40 comments (get_page_text; never like, comment, subscribe or download). Summarise WHY people reacted (the worry, the
myth, the phrase they repeat, questions they ask) and write radar_config.audience_insights = {date, items: [{title, views,
channel, why}], themes: [3–5 short themes], questions: [what viewers asked]}. Use it in step 3: prefer programs that answer those
questions, and build the hook and myth from the themes. Copy no one's video, wording or thumbnail; names of commenters are not
stored.

## Shorts safe zone (owner 2026-12-24)
YouTube covers the bottom ~20 % (title, channel) and the right ~13 % below mid-screen (like/comment/share). make.py keeps captions
≤ 780 px wide and wraps them to two lines (`cap_lines`, break at a " · " separator near the middle), and the big amount ≤ 840 px.
In the proofreading gate check that no caption, number or box reaches the right edge between y 800 and 1540.

## Thumbnail / click design
- Yellow band: who it is for (the viewer recognises themself), huge amount, red deadline + D-N badge.
- The first video frame repeats the same three facts, so a viewer who taps the thumbnail sees them instantly.

## Title hooks (since 2026-11-06)
- Write 5 `title_candidates` per card, one per pattern: `loss` (신청 안 하면 못 받아요 / 지나면 못 받아요), `surprise` (소득·취업 상관없이…),
  `question` (…세요? …받으셨어요?), `countdown` (마감 N일 남았어요), `check` (…면 나와요, 아직 안 받으셨죠?).
  Since 2026-12-14 also `warning` (…하지 마세요 / 그냥 두면 … / 이것 모르면 …), e.g. "기초연금, 그냥 두면 0원입니다", and add one
  concrete, verified detail in brackets at the end when it fits: "(온라인 5분)", "(소득 상관없음)", "(12/24 마감)".
  Source: read-only study of the 'AI 시스메이커' channel (owner's pick, 2026-12-14): its best shorts use a "don't do X / this
  happens if you leave it" opening, a specific number, and a bracketed proof or benefit at the end of the title.
- Pick the strongest as `title` + `title_pattern`: audience in the first ~8 chars, amount in the first ~20, one loss/surprise/urgency element,
  ≤ 40 chars where possible (Shorts cuts the rest). Every word must be true for the verified facts; no 누구나/무조건/100%.
- Rotate patterns so each gets tried; the daily run records `title_pattern` per video and compares 48 h views and "계속 시청함" by pattern.
- `hook_line` (≤ 16 chars) is the same hook in short form: it goes on the thumbnail (yellow line) and should match the first spoken line.

## Title + first frame rules (2027-01-02, owner: "제목 썸네일 무조건 중요")
Checked that day (YouTube search, read only): "기초연금에서 탈락하는 사람들 특징 7가지" 530k in 1 day, "65세 넘어도 기초연금 못 받거나
깎이는 경우 10가지" 420k in 2 days, "65세 넘으면 신청해야 주는 돈 10가지" 260k, "65세 공짜 병원비 3가지" 210k, "몇 년생이 새로
달라지나" 120k. But the same words on other channels got 25-1,000, so the title is needed and not enough. Ours that stayed
under 100 views were story titles ("아버지가 전화를 안 받은 이유", "친구가 알려 준 한 가지") that did not say who it is for.
1. Title starts with WHO: age, birth year or 부모님 / 기초연금 받는 분. Never start with a story or a person's name.
2. Then ONE pull: a loss (못 받는, 깎이는, 떨어지는, 놓치는), an amount, or a question they must answer. A count (5~10가지) for lists.
3. Frame 0 = the thumbnail and says the title again in two lines, line 1 who, line 2 the pull, ≥ 90 px, readable at phone-grid size.
   List looks: `"band": [line1, line2]` in tools/worlds (red band, yellow line 2). Drama/call: the face plus the same two lines.
4. Test: show only frame 0 + title. Is it clear who should stop and what they lose? If not, rewrite before rendering.
5. Every word must be true for everyone the title addresses. Rejected that day: "기초연금 떨어졌어도 다시 신청 안 해도 돼요" (only for
   people who signed up for 이력관리) and "알아서 안 줍니다" (장애인연금 수급자 are automatic from 2027-01-21).

## Opening hold
The video opens on the thumbnail itself (slow zoom-out) while the first hook line is spoken, then cuts to the hook scene.
Length = `intro_s` (default 1.2 s, `--intro` overrides, 0 = off), never longer than the first voice line or 2 s.
Because frame 0 = the thumbnail, "동영상에서 선택 → first frame" in YouTube Studio gives the designed thumbnail even without custom-thumbnail rights.

## Audience and Facebook reach (2026-12-15, Windsor data 11/15–12/14)
- Reach follows the topic: broad audiences (저소득·수급 가구, 60세 이상, 무주택·월세, 아이 키우는 가정, 한부모, 청년) reached 110–255 people
  on Facebook and 300–1,557 YouTube views; narrow ones (소상공인 7/3, 프리랜서 출산 5/74, 상품권 할인 1/111) and repeats (노인일자리 재알림 15,
  문화누리 재알림 1) got almost nothing. Pick a broad, not-yet-covered program first (radar_config.topic_rules); narrow only when no broad one
  passes the fact gate.
- Every daily run: read yesterday's and the day before's Facebook posts with Windsor (`facebook_organic`, account 1325899557282495,
  fields post_id, post_created_time, post_message_oneline, post_impressions_unique; date_preset last_3d) and store
  `radar_videos.<id>.fb_reach_48h` for posts 40–56 h old (match by title). YouTube views per video also come from Windsor (`youtube`,
  account 203909, fields video_title, published_at, views); Studio stays the fallback. Never read Windsor account 203787 (melodynmemory).

## Upload timing (since 2026-11-09, asked by the account owner: find the best upload time/interval from data and switch to it)
State lives in `radar_config.timing_test` (phase, history). The daily run collects data and applies the rules below by itself.
- Data (every run): for each of our public YouTube videos up to 4 days old, append `{at, age_h, views}` to `radar_videos.<id>.yt_views_log`
  (age from `scheduled_for`). Once a video has readings on both sides of 48 h, store `views_48h` (linear interpolation), `slot` (HH:MM KST)
  and `weekday`. Videos made public by hand at an unknown time (gg-youth-basic-income-2026q4) are left out.
- Phase `slot`: `publish_slots_kst` rotates 07:40 / 12:10 / 19:40 (slot_next). When every slot has >= 4 videos with `views_48h`, compare the
  median per slot. If the best median is >= 1.3x every other slot's median: `publish_slots_kst = [best, best, challenger]` (challenger = the
  runner-up slot; slot_next 0) and phase `interval`. No clear winner: keep rotating and decide again after 3 more videos per slot.
- Phase `interval`: `per_day` 2 for 7 days. YouTube gets both videos (both publish_date tomorrow, the two best different times);
  Facebook/TikTok still post one per day (the one in the better slot; the other gets fb_skipped "1 per day"). After 7 days compare the
  median `views_48h` per video and the average views per day (sum of `views_48h` / days) with the 7 days before. Keep `per_day` 2 only if
  the per-video median stayed >= 80 % of before AND views per day rose; otherwise back to 1. Then phase `steady`.
  If two topics cannot pass the fact gate on a day, make one: never lower the fact gate for volume.
- Phase `steady` (and `interval`): every 7 days, if the challenger slot has >= 4 videos and its median is >= 1.3x the best slot's, swap them;
  otherwise try the runner-up or a time 2 h from the best as the next challenger.
- Topic drives views more than time: use medians and the minimum counts above, never decide from one video; note outliers (>= 3x median) in
  `timing_test.notes`. If YouTube Studio 분석 → 시청자 shows "시청자가 YouTube를 이용하는 시간대", use it only as a tie-breaker.
- Every change to `publish_slots_kst` or `per_day`: append `{at, from, to, reason with the numbers}` to `timing_test.history`, say it in the run
  message and send a PushNotification.

## Viral structure (since 2026-11-14, asked by the account owner: "하루에 터지는 쇼츠 구조를 파악하고 같은 구조로")
Read-only study on 2026-11-14 of this week's top subsidy shorts on YouTube (e.g. 4.3만 views in 1 day, 3.2만 in 4 days,
1.8천 in 2 days; only titles, view counts and a few frames were looked at, nothing downloaded or reused). What they share:
a fixed 2-line headline at the top for the whole video, the picture changes every 3–6 s, news/loss framing
("바뀝니다", "오늘부터", "다시 나오기 시작", "15만 원 날려요"), a closing summary screen people can capture, 45–70 s.
Every card now uses it (structure only; our content, facts and design stay ours):
- `"structure": "viral"` (or `--structure viral`): fixed headline banner, background shift per scene, closing
  "한눈에 정리" recap card (+2.6 s, then the video loops). Duration limit 48 s.
- `"headline": [line1, line2]`: line1 = who, ≤ 14 chars (e.g. "만 65세 이상 부모님 계신 분"); line2 = the hook, ≤ 12 chars,
  one of: loss ("신청 안 하면 0원이에요"), news ("11월부터 이렇게 바뀝니다"), opened ("오늘부터 신청 시작"),
  closing ("마감 D-5, 아직 안 하셨나요"). Must be literally true for this program (the fact gate applies to it too);
  rotate the line2 type and record it as `headline_type` (loss|news|opened|closing).
- `"style"`: rotate navy → ember → forest → paper by publish_date (day-of-year % 4) so videos do not all look the same.
  `paper` (2026-12-14) is a light pastel background with dark text and dark cards, the look of the shorts of the channel studied
  that day; compare its views_48h with the dark styles once it has ≥ 3 videos.
- Topic choice: when two programs are equally solid, prefer the one with news value (just changed, opened in the
  last 3 days, or closes within 10 days).
- Weekly snapshot: compare views_48h by headline_type and style once each has ≥ 3 videos; keep the best, still
  try the others once a week.

## Weekly TOP 5 ranking — STOPPED 2026-12-15 (owner approved the recommendation; Mondays now get a normal single-program card)
Why: Windsor data 11/15–12/14: ranking YouTube views 57/59/146/158 vs single-topic median ~220, Facebook reach 15/181/110/64/0, and every
ranking re-lists programs we already covered. The renderer below stays for reference only; do not make ranking cards.
(Old rule:) When the card's publish_date is a **Monday**, make a ranking card instead of a single-program card
(example: see the format below; renderer: `"format": "ranking"`, always uses the viral structure + a closing TOP-N recap).
- 4–5 programs ranked by ONE objective criterion written in `rank_by` ("마감 임박순 · M월 D일 기준" or "금액 큰 순"),
  never by opinion. Rank 1 = most urgent / biggest.
- Every item passes the same fact gate as a normal card, re-checked on its official page in this run (items from earlier
  cards may be reused only after that re-check). Deadline ≥ 3 days after publish_date (or 상시). Mixed regions are fine;
  put the region in `who`.
- `items`: [{rank, name, who, amount, deadline (YYYY-MM-DD or null), apply}]. `facts`: one entry per program + "신청".
- `beats.hook` (2 beats: what the list is, "일 위는 마지막에 공개할게요"), `beats.items` (one beat per item, each with
  `rank`, in PLAYBACK order: shuffled, e.g. 4,2,5,3,1 — #1 always last; make.py refuses otherwise), `beats.cta` as usual.
- `headline`: [line1 ≤ 14 chars, line2 with the key word in {braces}, e.g. "마감 임박 {TOP 5}"] — braces = accent colour.
- Title pattern "countdown"; title ≤ 40 chars, e.g. "이번 달 놓치면 끝, 마감 임박 지원금 TOP 5". Length 45–60 s is fine.
- In radar_videos record format "ranking"; compare its views_48h with the single cards of the same week in the report.


## Weekly roundup post (since 2026-11-16, asked by the account owner: "수익실현이 빠른 순서부터 … 최고의 수율이 되는 구조로")
Extra step **5f** of the daily radar run, every **Thursday** (KST), after 5d/5e:
1. Build `links.json` = {card id: radar_videos.<id>.blog.url} for every video that has a public Tistory post.
2. `python3 radar/roundup.py <OUT>/roundup --today <today> --links links.json` (and again with `--naver` into
   `<OUT>/roundup_naver`). Require qa.pass (it needs ≥ 3 open programs; otherwise skip this week and say so).
3. Post it on Tistory exactly like 5d (category 생활·복지, publish now, labels from post.json), and put the Naver variant into
   the Naver paste kit (doc id `<date>_roundup`). Record radar_config.blog.roundups[] {date, url, programs}.
It adds no new facts (only cards verified ≤ 30 days ago with deadlines still ahead), so it does not go through the fact gate
again. Purpose: one fresh hub post per week for search traffic and AdSense volume, linking every single post.
Google indexing (2026-12-15): Search Console showed 20 real posts "발견됨 - 현재 색인이 생성되지 않음" (found, not crawled yet).
After every new Tistory post (short, long-form, roundup): Search Console (Chrome, l0615p) → top box "URL 검사" → the post URL
(https://jiwongeumradar.tistory.com/N, never /m/N) → "색인 생성 요청" (≈1206,312) → wait ~40 s for "색인 생성 요청됨" → 닫기.
Also request up to 3 older posts a day from 페이지 → "발견됨 - 현재 색인이 생성되지 않음" until that list is empty (Google allows ~10 a day).
Requested on 2026-12-15: /21 /23 /24 /26 /28. Normal, ignore: "/m/N 대체 페이지(표준 태그)" (mobile copies), "/search" robots block,
"/category/…" pages.
Backfill (5d) may now take **up to 3** older videos per run until every qa_pass video has a blog post.

## Long Tistory posts (since 2026-12-29, owner: "그렇게 바꿔줘")
Why: on 2026-12-24 AdSense refused the blog ("가치가 별로 없는 콘텐츠"). Posts were ~1,100 characters from one template with the same
headings and the same footer. **This section wins over the 5d text in the daily prompt.**
**Every new post (5d and long-form):** before `run.py blog`, write `radar/blog_long/<card id>.json` by hand (examples:
`senior-denture-2026`, `dementia-treatment-cost-2026`, `lf-2027-lowincome`). Without it the build fails on purpose.
- Fields: `title`, `lead` (2 paragraphs), `sections` [{`kind`, `h`, `blocks`}], optional `also_cards` (cards whose evidence is also
  used), `assumed` (only the made-up numbers of the example: age, a round price), `source`, `source_urls`, `checked`.
  Blocks: text (`**bold**`), `{"ul"|"ol": []}`, `{"table": [[k, v]]}`, `{"qa": [[q, a]]}`, `{"links": [[title, url]]}`, `"@video"`.
- **Shape (since 2027-01-02, wins over the next line):** set `shape` and `seq` (last seq + 1). A shape may not repeat within 3 posts, and the
  old order example → mistakes → compare → qa is refused. Shapes: `story` (one family's month told in scenes; section kind `example`),
  `calc` (two or three households side by side in tables; kinds `example`, `table`), `versus` (two programs, which one first; `compare`),
  `myth` (what people believe, checked one by one; `mistakes`), `steps` (the application hour by hour with what to say on the phone; `steps`),
  `letter` (to a mother or father, second person; `letter`). Each post adds one thing other blogs do not have: our own worked example, phone
  script or checklist. Title, first sentence and section count differ from the last 3 posts.
- Before 2027-01-02 four kinds were required: `example` (one person in a real situation, worked through to what they get), `mistakes`, `compare` (a similar
  program and how to choose), `qa`. Add what the reader needs that day: documents and where to get them, what to say on the phone.
- 2,000+ characters, usually 2,500–3,000. Write for someone's mother or father, plainly. Never pad.
- Change the order, the headings and the opening every time; do not reuse sentences. `check_long` stops a heading used before,
  more than 8% shared wording, and any number that is in neither the card nor a saved page. Fix the text; never list a real figure in `assumed`.
- Facts only from the card and saved official pages. New facts about a compared program need an official page saved in
  `radar/evidence/`. If the page does not say it, tell the reader what to ask and whom.
- Link 2–3 related public posts, never one listed as hidden in `blog_rewrite.json`.
- The Naver variant keeps the short template (so the two blogs are not copies).
- Posting: 5d as before, or `tools/browser/tistory_edit.js` (uploads the file into the editor; also for edits of old posts).
**Step 5g, every daily run after 5d–5f: rewrite 2 old posts** from `radar/blog_rewrite.json` `todo`, top to bottom (skip "after 1/1" rows
before 2027-01-01, and closed programs). For each: open the official page again today, save it as new evidence, correct the card facts if
they changed, write the long JSON (`checked` = today), build with `--yt`, replace the body and title at
`manage/newpost/<N>?type=post` (URL and date stay), read the public page back, set `done`, ask Search Console to index it, commit.
If Tistory is logged out or it is past 20:50 KST, leave them for the next day and say so. Report "블로그 고쳐쓴 글 N/22".
**Step 5f change:** do not add a new roundup post each Thursday; replace the body and title of post **/56**.
**No near copies:** a reminder or remake of a program that already has a post updates that post; it does not add one. A copy found later is
set to 비공개, never deleted without the owner's yes.
AdSense: ask for a new review around 2027-01-29, only when the list is done. The owner presses the button.

## Naver paste kit: two picks a week (since 2027-01-01, owner: "그렇게 해줘")
**This section wins over step 5e, 7e, 8 and the roundup step 3 wherever they say a Naver kit is made for every video.** Naver has no
official way to post by program, so the owner pastes by hand; he gets **two posts a week, not one a day**.
- **Tuesday and Friday (KST) runs only:** choose ONE program. On every other day make no Naver kit, send no Naver alert and say nothing about it.
- Choose from our programs whose Tistory post is public and which are open now (deadline at least 3 days away, or 상시), never one that already
  has `pick: true`. Prefer, in this order: a deadline within 14 days, then the most YouTube views, then the widest audience. No roundups, no TOP 5.
- Build it fresh that day with `run.py blog` (naver variant; qa.pass), read it in full, and check that the year and the amounts are still right
  (2026 amounts are not posted in 2027 when the 2027 amount is out). Write kits/<publish_date>_<slug> as in 5e plus `pick: true` and
  `picked_at: <ISO time>`. If the doc exists with done false, replace it against its version; never touch one with done true.
- The page shows only `pick: true`. The 35 older unpicked kits are left as they are: never count them as waiting, never ask the owner to post them.
- If the previous pick is still not done, still offer the new one, but do not nag. The push alert on those two days: "네이버에 올릴 글을 골라 뒀어요: <title>".
- If nothing fits, pick nothing and say so in one line.
- If a kit already has `picked_at` of today, do not pick another (2027-01-01:든든전세주택 was picked by hand in the afternoon).

## Long-form (since 2026-12-15, owner: "지원금 레이더에 롱폼 예제를 준것들은 전부 반영해주고 … 자동으로 올릴수 있는 구성")
**Since 2026-12-25: once a week (Tuesday 10:41), owner approved** ("제안한거 그대로 실행해줘") after the long-form mains got
3–12 views while the recut preview shorts got 495–1,000. Keep making the recut previews; they carry the views.
16:9 videos of 5–12 minutes, made by `radar/longform.py` from a long card in `radar/longform_cards/<publish_date>_<id>.json`,
uploaded as normal (not Shorts) videos on the 지원금 레이더 YouTube channel, plus one Tistory post per video.
Three series, in this rotation (`radar_config.longform.next`):
1. `changes` — "2027년부터 달라지는 ○○ 지원금": one audience per video (어르신, 청년, 신혼·출산 가정, 저소득 가구, 자영업자,
   장애인 가구). Only confirmed changes (enacted budget, announced standards); anything still a 정부안 or waiting for a law change is
   said to be "아직 확정 전" with no amount. Priority until 2027-01-15 (search peak for "2027 달라지는").
2. `persona` — "이 사람은 얼마 받을까": one made-up household (e.g. "월 250만 원 버는 4인 가족", "혼자 사는 70세", "첫 직장 26살"),
   every program it can get, each with its rule and amount, added up on a `calc` slide. The persona's own made-up numbers go in
   `number_ok`; every program number must still be in an evidence quote. Comments asking "저는 ○○인데요" become the next persona.
3. `howto` — "○○ 신청 따라 하기": the official application step by step on drawn `screen` slides (labelled "그림 예시");
   never a real screenshot of a logged-in page, never personal data.
Titles (one-time keyword check 2026-12-15, radar_config.keyword_research; the owner decided not to use vidIQ, so do not call it): lead with the searched program name
(기초생활수급자 ~64k/month, 생계급여 ~58k/month in KR) and put "2027 달라지는" after it; "2027 달라지는 지원금" alone is barely searched.
Recut to Shorts (owner approved 2026-12-15): after a long-form is public, run
`python3 radar/recut.py CARD LONG_OUT /tmp/radar_out/recut` → one 9:16 short (≤ 58 s, cut at a sentence end) per middle chapter.
Chapters whose program already had its own short are skipped (no-repeats rule); pass `--allow-covered` only for cards listed in
radar_config.longform.recut.allow_covered (owner OK 2026-12-16 for 2026-12-19_lf-2027-seniors: "예고 쇼츠 3편 올린다").
Run the recut in the SAME long-form run, right after the long video is scheduled (its files are gone after the run), and schedule
the shorts at 19:40 on the 1st, 2nd and 3rd day after the long video goes public, each also as a Facebook reel that day
(radar_config.longform.recut.plan).
Upload a recut instead of that day's new short only when no new program passes the fact gate; otherwise on the next free day.
Replace (LONG_VIDEO_URL) in short_N.json's description with the long video's link; title from short_N.json; record
radar_videos.<id>.recut_of = long-form id. Recuts count as covering that program.

Not used: weekly round-up / summary videos (owner 2026-12-15: "주간 총정리 이런거는 빼주고").
The no-repeat rule applies per series: never the same audience (changes), the same persona, or the same program (howto) twice.

**Owner 2027-01-01:** no repeated statements, no pressed words: tempo 1.2 (was 1.25), rules in LONGFORM_SCRIPT.md "Never say the same thing twice".
**Owner decisions 2026-12-20:** voice = sample B (lines read together per slide, no speaking-style instruction);
thumbnails = Nano Banana AI pictures by default (LONGFORM_SCRIPT.md "AI pictures"), Pexels only as a fallback;
recut preview shorts of 2026-12-19 stay scheduled as they are.
**Script v2 (2026-12-20, owner: "숫자 나열식의 뻔한 내용 … 더빙도 자연스럽지 않은거 같아 … 레퍼런스 … 하위 에이전트나 서로 검산하는 시스템")**
Every new long card follows `radar/LONGFORM_SCRIPT.md` and sets `"script_v": 2, "voice_mode": "slide"`:
one household the video follows (`case`), the one rule (`compare`/`big`), its money (`calc`), the common mistake (`myth`),
an open-loop line into the next chapter, and a self-check (`check`) at the end. Order of work in the long-form run:
1. Research agent (Agent tool, general-purpose) → `angles` in the card (real viewer questions, the common mistake, the persona).
2. Write the card (main session). 3. In parallel, a fact-checker agent and a viewer-critic agent (prompts in LONGFORM_SCRIPT.md;
they read only the card + evidence). 4. Fix, re-run the checkers (max 4 passes), save `review` in the card.
`validate` refuses a v2 card without a passed review, without case/myth per middle chapter, with press-release phrases
(역대 최대, 밝혔어요, 증액, 편성 …), fragments, or 3+ `rows` slides in a row. If the review still fails after 4 passes: no upload
that slot, say so in the report. `voice_mode: slide` reads up to 3 lines in one take (with a calm, warm instruct) and cuts
at the quiet spot after each line, so sentences flow like speech instead of 50 separate clips; gaps 0.2 s in a slide, 0.55 s
at a slide change. Sample: `radar/longform_samples/sample-v2-basic-pension.json`.
Then (same run): packaging agent → `card.packages` (3 title+thumbnail pairs) → `python3 radar/lf_thumb.py CARD OUT`
→ thumbnail critic agent picks `package_pick` → render → `python3 radar/lf_qa.py CARD OUT` + render QA agent (must pass)
→ upload with the picked title and OUT/thumb.jpg (other variants to Studio "테스트 및 비교" when offered). Prompts in LONGFORM_SCRIPT.md (agents 4–6).

Card: `id, kind, publish_date, title (≤ 70 chars; audience + number + bracketed proof, e.g. "(12월 확정 예산)"), summary,
thumb {top, big, sub}, source, source_urls, verified {at}, evidence [{url, quote, snapshot}], number_ok, tags, hashtags,
chapters [{title, slides [{layout: title|big|rows|calc|steps|screen|case|compare|myth|check, heading, …, say: [lines]}]}]`
(case: person {name, who, facts [[k, v, sub]]}; compare: left/right {title, items, tone good|bad}; myth: wrong, right, cost; check: checks [..]) — see
`radar/longform_cards/2026-12-19_lf-2027-seniors.json`. ≥ 4 chapters, 50–80 narration lines (40 lines came out at 3.6 min on 2026-12-15, so aim for 50+ for 5 min). Narration uses Hangul
numbers (same as shorts); screen text may use digits, and every number on screen must be in an evidence quote.
Writing aids (MIT, vendored in `tools/skills/youtube`): `yt-script` (21 hook formulas; score the first line with
`python3 tools/skills/youtube/yt-script/hookscore.py`), `yt-package` (title + thumbnail as one pair; `title.py` lint),
`yt-chapters` (chapter rules), `yt-seo` (description and tags), `yt-shorts` (cut 1–2 Shorts ideas from the long video).
Run: `python3 radar/longform.py validate CARD` → `python3 radar/longform.py make CARD OUT` (voice qwen-sohee; measured 2026-12-15: 40 lines / 3.6 min took ~55 min,
so allow ~15 min per minute of video; start it first in the background, research the blog meanwhile). Require qa_pass; read qa.jpg and copy.txt.
Upload: Studio upload dialog like the Shorts (title, description = "[YouTube 설명]" from copy.txt with the chapter list, tags,
not made for kids, "변경되거나 합성된 콘텐츠" = 예 (AI voice) is not required for a synthetic narrator of no real person, keep the
description line), custom thumbnail thumb.jpg (if it does not stick, pick the first frame), schedule 19:40 KST on publish_date.
Then pin the "[고정 댓글]" (OPERATIONS.md §2e), write the Tistory post (`python3 radar/run.py blog` is for shorts; for long cards use
`python3 radar/longform.py blog CARD OUT --yt VIDEO_ID` → post.html/post.json, posted like 5d; category by audience), and add the long video's link to the description of the
next 3 Shorts on related topics ("자세한 설명은 긴 영상에서").

## Motion graphics (2026-12-16, owner: "작업 전반에 음성과 모션그래픽 추가")
- Shorts: the hook amount counts up from 0 in the first 0.7 s (`tools/motion.py count_up`), on top of the existing pops, pulse and glow.
- Long-form: every new row/step/field slides + fades in over 0.4 s, each slide enters from below, and `big` numbers count up
  (`tools/motion.py slide_in`, AF = 12 frames). The QA sheet skips entrance frames. Voice stays Qwen (sohee / male B).

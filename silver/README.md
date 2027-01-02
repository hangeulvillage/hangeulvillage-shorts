# 은빛이야기 — senior shorts channel (since 2026-12-24)

Owner 2026-12-24: turn the existing low-subscriber channel **은빛이야기** (@은빛이야기-p8j, 2 subscribers) into a views-first
senior shorts channel, modelled on the reference video "40-50대 노후준비 … 시니어 쇼츠 부업" (youtube.com/watch?v=6FbApreaPKo).
The channel keeps its name; old long videos stay as they are unless the owner says otherwise.

## What we take from the reference (and what we do not)
Taken:
- **Audience 50+.** Seniors subscribe more readily and get higher-value ads; they prefer calm videos.
- **Feel-good family scenes.** Empathy, a small twist, quiet care ("무심한 다정함"): grandparents and grandchildren, couples,
  parents. A scene people loved before will be loved again: themes may repeat, footage may not.
- **Editing for seniors:** long calm takes, few cuts. Captions only describe what happens ("어깨 너머로 그릇을 들여다봐요"),
  then one warm last line ("보기만 해도 배부른 할머니 마음"). 15–25 s.
- **Layout:** big two-line title on top (line 2 in the accent colour), plain bold font, captions in two short lines with
  line spacing, nothing at the very bottom (Shorts UI) or the right edge (buttons).
- **Music:** one calm signature track every time (ours is generated in make.py, no third-party music).
- **Topic hunting:** read why people liked a hit (comments), keep a backlog, make in batches.

Not taken (owner told why on 2026-12-24): downloading other creators' videos (TikTok/Douyin/YouTube) and re-uploading them
with captions ("수입 쇼츠"). That is copyright infringement and YouTube's reused-content policy blocks monetisation channel-wide;
a terminated channel can also take the owner's other channels down. **Only footage we may use:** Pexels or Pixabay videos (free licences,
modification and commercial use allowed), or our own/AI pictures. Our narration + story + captions are the added value.

## Making one short
1. Pick a theme from the backlog (family warmth, couples, grandparents, old memories). One clip of 15–35 s from Pexels
   (portrait, people not looking like a famous person), or one long clip cut to one segment.
2. Look at frames every 3 s and write 4–5 lines that match what is visible (never claim something the clip does not show;
   no invented facts like "결혼 50년" stated as true). Last line = the warm one-liner.
3. Card in `silver/cards/<date>_<slug>.json` (see the samples), then `python3 silver/make.py CARD OUT`.
4. Check `qa.jpg` (captions in the safe zone, matching the picture) and listen once.
5. YouTube description: one line of story + "영상: Pexels 무료 영상(작가명) · AI 음성(합성)" + 3–5 hashtags
   (#시니어 #감동 #가족 …). Synthetic-content question: 아니요 (real footage, AI voice only, disclosed).

## Pexels download note
Pexels is not reachable from the cloud workspace; clips are downloaded in the owner's Chrome to ~/Downloads and staged.
Since 2026-12-24 the owner allowed automatic downloads for [*.]pexels.com in Chrome (tested: two clips in a row OK). Still
download one clip at a time and wait until the .mp4 appears; the file may be `<id>-uhd_2160_4096_25fps.mp4` (4K) instead of hd.
2026-12-25 scheduled run: ~/Downloads was NOT a connected folder of the session and the folder-access dialog could not be
shown ("Claude desktop window isn't available") → no clip could be staged, both slots skipped. Check
`get_device_info.connectedFolders` FIRST; if ~/Downloads is missing and the request fails, stop before any download and ask
the owner to open the Claude desktop app (and allow the Downloads folder). Chunking a clip through javascript_tool is not
possible (output ≈1,000 chars).
2026-12-25 17:34 KST run of the re-created task (folder attached in its settings): connectedFolders was still empty and the
access dialog failed again (desktop window not available) → both slots skipped again. The folder grant only applies while
the Claude desktop app window is open on the PC.

## Clip library (since 2026-12-25 evening) — scheduled runs need NOTHING from the PC
Why: scheduled runs can only read ~/Downloads while the Claude desktop app window is open on the PC (failed twice on
2026-12-25). So clips are stocked in the repo: `silver/clips/<pexels id>.mp4` (1080x1920, no audio) + `silver/clips/clips.json`
(scene notes, used_for). A scheduled run takes the first clip with `used_for: null`, looks at its frames, writes the card
with `"clip": "silver/clips/<id>.mp4"`, and sets used_for. Never reuse a used clip.
Restocking: when the PC folder IS connected (get_device_info.connectedFolders has Downloads), also download 4–6 new portrait
Pexels clips (≥ 15 s, warm senior/family scenes; trigger downloads with a page script that clicks
`<a href="/download/video/<id>/">` 3 at a time, 9 s apart — a navigate per download is refused in batches), stage, re-encode
(`-an -vf scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920 -crf 24 -preset veryfast`), add to clips.json.
When fewer than 4 unused clips are left and the PC is not reachable, tell the owner in the final message:
"은빛 영상 재료가 N개 남았어요. PC에서 Claude 앱을 연 채로 '은빛 영상 채워줘'라고 보내 주세요."

## Automatic restock from Pixabay (since 2027-01-01, owner: "내 컴퓨터에 받지 말고 깃허브에 직접 … 승인 없이 자동으로")
GitHub Actions (`.github/workflows/silver-restock.yml`, daily 12:23 KST) runs `silver/restock.py`: themes with fewer than 3 unused
clips get candidates from the official Pixabay API (Pixabay Content License: commercial use and editing allowed, no credit required).
Nothing touches the PC. Key = repository secret PIXABAY_API_KEY: never print it, never ask the owner for it in chat.
Candidates wait in `silver/stock/` (`px<id>.mp4` + `.jpg` contact sheet + stock.json, status "pending").
REVIEW (every daily run, before choosing a clip): Read each pending sheet. Good = people or animal clearly visible, nobody cut off by the
crop, calm, warm, sharp. Good → `git mv` the mp4 to `silver/clips/`, add it to clips.json (id "px…", len, scene, theme, used_for null,
source "pixabay", author), delete the jpg, status "approved". Bad → delete mp4 + jpg, status "rejected" + why. Keep the stock.json entry, so it is not
fetched again. Tags are often wrong: trust only the frames.
Force a fetch: push `silver/stock/request.json` {"count": 2, "theme": "pet"}. {"survey": true} only counts what exists.
LIMIT (survey 2027-01-01): Pixabay has few seniors (1–17 tagged clips per theme, mostly landscape, often medical) but plenty of pets. It supplements Pexels,
it does not replace it. Pexels paused new API keys on 2027-01-01; if they open again, switch restock.py to the Pexels API.
For a px clip the description says "영상: Pixabay 무료 영상(작가명)" instead of Pexels.

## YouTube upload blocked by the vidIQ Chrome extension (2026-12-25)
When the Studio upload dialog opens, the vidIQ extension injects its own panel ("Optimize 점수 …"); from then on every
Claude-in-Chrome action on that tab fails with "Cannot access a chrome-extension:// URL of different extension"
(script, click, screenshot). The listing pages still work. Fix = the owner turns the vidIQ extension off
(chrome://extensions → vidIQ 끄기) or sets its site access to "클릭 시". If a run hits this error, stop the upload, keep
the rendered mp4 + card committed (`silver/ready/<card id>.mp4`, ≤3.5 MB copy), log it with yt_id null, and tell the owner.
2026-12-25 18:55 the owner turned vidIQ off → uploads work again (both 12/26 shorts scheduled). A draft left by a blocked dialog stays in Studio as 초안 — the next run reopens it ("초안 수정") instead of uploading again.

## Theme test (owner 2026-12-28: "손녀 시리즈 말고 영상과 제목이 맞을만한 다른 것들 올려보고 성과가 좋으면 그쪽으로 집중해서 제작")
Grandchild shorts every other day, another theme on the days between. Same slot every day, so the time does not blur the result.
1. VIEWS (every run): on any youtube.com page, `fetch('/watch?v='+id)` and read `"viewCount":"(\d+)"` for every log.json short
   up to 14 days old; append {at, age_h, views} to `test.json.views[yt_id]`. Public page: no channel switch needed.
2. DECIDE (from `decide_on`, then every run). Judge a short only when it is ≥ 48 h old; theme score = median of its shorts
   published from 2026-12-29 on.
   - A theme with ≥ 2 judged shorts, median ≥ 200 and ≥ 2x the median of the rest → status "focus:<theme>": 2 of every 3 days
     that theme, the third day another theme (keep testing).
   - One short of a new theme reaches ≥ 300 at 48 h → give that theme the next free day at once to confirm it (even before
     `decide_on`), and note it in `decisions`.
   - Everything under 50 → the theme is not the cause. Do not raise the number of uploads; tell the owner plainly once and
     propose one next step (title style, opening second, or a longer video).
   - Otherwise extend the alternation 7 more days. Write every change to `decisions` {at, what, numbers} and tell the owner.
3. TITLE: must describe what the clip shows, action first, subject in the first word ("손녀 밥 먹는 걸 지켜보는 …" style, as in the
   two hits). Name the real subject: 강아지, 고양이, 할아버지, 엄마와 딸. Never "손녀" when no girl is visible, never a made-up story.
   Vague titles ("오래된 부부의 온기") are out.
   Since 2027-01-02 (owner: titles and thumbnails first): title line 2 asks or hints at what the LAST story line answers, when the
   clip and story really answer it ("할머니가 매일 창가에 앉는 이유", "강아지가 문 앞을 떠나지 않은 이유"). Same test as radar/README.md
   "Title + first frame rules" 4: frame 0 + title alone must make one want the answer. No fake tragedy.

## Letter look (since 2027-01-01, owner: "영상마다 차별점을 더 주어서")
Every other day the card sets `"look": "letter"`: no title on the picture; a cream note fills up line by line in serif type
(voice `"calm"`, which reads the whole letter in one breath;
`note_y` = top of the paper, default 972; move it so that no face is covered, e.g. 190). Lines: 5, each ≤ 20 characters, no " / " needed.
First line = who it is for ("할머니께"), last line = the warm one. It speaks to the person in the clip about what the clip shows; no invented
biography, and the description says "영상 속 인물과 관계없는 글이에요". Title (YouTube) still follows the Theme-test title rule.
Log `look` in log.json and compare letter vs normal next to the themes.

## Channel
은빛이야기 · @은빛이야기-p8j · Studio channel id **UCd1BVbxldA-97eDHquoVE-g**. Description updated 2026-12-24 (Pexels + AI voice
disclosed). Old long videos (13, 2025) left as they are.

## Daily run (scheduled task "은빛이야기 매일 쇼츠", 15:17 KST)
**ONE short a day at 12:10 KST since 2026-12-29** (was two a day 12/26–12/28; views fell from 1,157 to 0–23 from the evening
of 12/26). Make tomorrow's short. Skip it if silver/log.json already fills that date.
1. `git pull`; read this file, `silver/log.json` (clips already used — never reuse a Pexels id) and the edit-rules skill.
0. FIRST: if `silver/ready/` holds a finished short for an empty slot (made earlier but blocked at upload), upload that
   one (skip steps 2–5 for it; reopen its Studio draft with "초안 수정" if one exists) and delete it from ready/ after upload.
2. CLIP + THEME: first review pending clips ("Automatic restock from Pixabay"). Then `silver/test.json`: first do "Theme test" steps 1–2, then take the `plan` entry for tomorrow's date (theme, clip).
   No entry → pick by the decision rule there. No PC folder and no Pexels download needed. If no clip of the theme is left,
   use the next best theme and tell the owner (see "Clip library"). If the PC's Downloads folder is connected and a leading
   theme has fewer than 3 unused clips, restock THAT theme.
3. (Downloading from Pexels happens only when restocking — see "Clip library".) The clip's scene note is only a hint:
   always look at the frames.
4. LOOK: frames every 3 s (ffmpeg + a contact sheet), Read it. Write the card (title 2 lines: line 2 = the emotional key
   phrase; 4–5 lines, each `cap` = 2 short lines joined by " / ", `say` = the same idea spoken; last line = warm one-liner;
   every line must match what is visible at its time). Run one checker pass yourself: does each caption match the frame,
   is anything claimed that the clip does not show, is it calm and kind? Fix. **Then record the acted voice (owner approved the
   cost 2027-01-02; OPERATIONS.md §14)**: one speaker, one call; cut with `tools/acted_voice.py cut LINES.json TAKE.wav OUT/line`
   into the same OUT that make.py gets, then `python3 silver/make.py` (it uses those lines; `say` must be identical).
   Recording failed → leave the line files out: the free voice reads it, and the message says so.
5. CHECK: Read qa.jpg (captions below faces, inside the safe zone); faster-whisper the audio (convert to 16 kHz wav first)
   and retake/re-word any line it mishears.
6. UPLOAD (YouTube Studio, OPERATIONS §2a): switch Studio to 은빛이야기, upload a ≤ 3.5 MB copy (file_upload limit
   3.8 MB: re-encode with the bitrate that fits, `-preset slow`, 96 kb/s audio) from the session folder, title
   "<title line 1> <title line 2> #shorts", description = 2 story lines + "구독하시면 매일 따뜻한 이야기를 보내 드려요." +
   "영상: Pexels 무료 영상 · 해설: AI 음성(합성)" + 5 hashtags, 아동용 아님, 변경된 콘텐츠 = 아니요, schedule tomorrow at 12:10
   (set the time input by JS: value "오후 12:10" + input/change events), read the confirmation. If the dialog fails with "chrome-extension:// URL of different extension", follow the vidIQ section above. Switch Studio back to Hangeul
   Village and verify `#entity-name`.
7. Append `{date, pexels_id, title, yt_id, scheduled_for}` to `silver/log.json`, set `used_for` in clips.json, commit card + log + clips.json, push.
8. One SendUserMessage (Korean, ≤ 4 lines): title, publish time, link, anything skipped.

**Voice (2027-01-01, owner: the bright voice did not fit a quiet clip):** every new card uses `"voice": "calm"` unless the clip is lively (dance, games): then `sohee`.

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
a terminated channel can also take the owner's other channels down. **Only footage we may use:** Pexels videos (free licence,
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

## Channel
은빛이야기 · @은빛이야기-p8j · Studio channel id **UCd1BVbxldA-97eDHquoVE-g**. Description updated 2026-12-24 (Pexels + AI voice
disclosed). Old long videos (13, 2025) left as they are.

## Daily run (scheduled task "은빛이야기 매일 쇼츠", 15:17 KST)
Since 2026-12-25 (owner: "제안한거 그대로 실행해줘", after the first short reached 1,100 views in 13 h): **TWO shorts per run**,
scheduled tomorrow **12:10** and **20:10** KST, two different clips and themes. Do steps 2–6 once per short (one Qwen
process at a time; render the second after the first finishes). Skip a slot that silver/log.json already fills.
1. `git pull`; read this file, `silver/log.json` (clips already used — never reuse a Pexels id) and the edit-rules skill.
2. FIND: in your own Chrome tab search `https://www.pexels.com/ko-kr/search/videos/<english words>/?orientation=portrait`
   (themes rotate: grandparents & grandchild, old couple, mother & adult child, family meal, countryside/old memories).
   Read ids + titles from `#__NEXT_DATA__` (regex `"id":(\d{6,9}),[^{}]*?"title":"…"`). Pick ONE clip 15–40 s that shows a
   small warm moment (no famous-looking person, no logos/text on screen, no children shown in a way a parent would mind).
3. DOWNLOAD one clip: navigate to `https://www.pexels.com/download/video/<id>/`, wait ~25 s, then stage
   `~/Downloads/<id>-hd_1080_1920_<fps>fps.mp4` (list ~/Downloads if the name differs). If Chrome blocks it (nothing appears
   after 60 s), stop and tell the owner "Chrome 주소창의 '여러 파일 다운로드' 허용 필요". The video's own page title is
   only a hint: the file name can belong to another scene — always look at the frames.
4. LOOK: frames every 3 s (ffmpeg + a contact sheet), Read it. Write the card (title 2 lines: line 2 = the emotional key
   phrase; 4–5 lines, each `cap` = 2 short lines joined by " / ", `say` = the same idea spoken; last line = warm one-liner;
   every line must match what is visible at its time). Run one checker pass yourself: does each caption match the frame,
   is anything claimed that the clip does not show, is it calm and kind? Fix, then `python3 silver/make.py`.
5. CHECK: Read qa.jpg (captions below faces, inside the safe zone); faster-whisper the audio (convert to 16 kHz wav first)
   and retake/re-word any line it mishears.
6. UPLOAD (YouTube Studio, OPERATIONS §2a): switch Studio to 은빛이야기, upload a ≤ 3.5 MB copy (file_upload limit
   3.8 MB: re-encode with the bitrate that fits, `-preset slow`, 96 kb/s audio) from the session folder, title
   "<title line 1> <title line 2> #shorts", description = 2 story lines + "구독하시면 매일 저녁 따뜻한 이야기를 보내 드려요." +
   "영상: Pexels 무료 영상 · 해설: AI 음성(합성)" + 5 hashtags, 아동용 아님, 변경된 콘텐츠 = 아니요, schedule tomorrow at the slot (12:10 or 20:10)
   (set the time input by JS: value "오후 8:10" + input/change events), read the confirmation. Switch Studio back to Hangeul
   Village and verify `#entity-name`.
7. Append `{date, pexels_id, title, yt_id, scheduled_for}` to `silver/log.json`, commit card + log (not the mp4), push.
8. One SendUserMessage (Korean, ≤ 4 lines): title, publish time, link, anything skipped.

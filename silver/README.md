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
Chrome blocks rapid repeated downloads: download one clip at a time and wait until the .mp4 appears.

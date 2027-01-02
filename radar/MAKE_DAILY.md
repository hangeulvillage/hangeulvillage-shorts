# 레이더 영상 만들기 (scheduled task, 16:37 KST, since 2027-01-02)
Makes tomorrow's radar short with the acted voice, before the 18:23 daily run. That run finds it (radar_videos, publish_date = tomorrow, qa_pass true,
platforms.yt false), skips its own steps 3-4 and uploads it. If this task fails, the 18:23 run makes the video itself with the free voice: so stop cleanly, never half-register.
This task never uploads, never posts, never switches an identity and never answers comments.

1. Read OPERATIONS.md (§1 browser, §3 safety, §4 database, §5 lessons: collection radar_lessons, task radar_daily; §11-§15, and brief.radar in growth/state.json) and radar/README.md (Card rules, Looks, Title hooks,
   Viral structure, number check). `bash radar/setup.sh`.
2. STOP silently if radar_videos already has radar_config.per_day docs with publish_date = tomorrow (status made or scheduled).
3. TOPIC + FACT GATE exactly as in README "Card rules" and radar_config.topic_rules: wide audience first, official page (or two agreeing news reports), evidence saved as full text,
   deadline at least 3 days after tomorrow or 상시, no program covered before (radar/cards, radar_topics, and radar_videos.program: 장수축하금 is covered).
   Comment requests (radar_replies) and references.json (age/birth-year lists, 2 of 4 videos) decide the form. Nothing passes → say so and stop.
4. CARD `radar/cards/<tomorrow>_<slug>.json` with world_card (a look different from the last one; `call` and `toon` need pictures: not here).
5. VOICE: OPERATIONS.md §14.
5b. STOP TEST of growth/README.md with a separate agent after step 6, before step 7; log it in growth/state.json `followed`.
6. MAKE with `python3 radar/run.py` as the README says; 4b PROOFREADING GATE: qa_pass true, Read qa and thumb (nothing cut off, every number equals the card), read copy.txt
   fully (it has "[고정 댓글]").
7. SAVE: copy video.mp4, thumb.jpg, copy.txt, manifest.json to radar/videos/<date>_<slug>.*; commit card, evidence, takes, videos; pull --rebase; push. Only after the push:
   radar_videos/<card id> with the same fields as the newest doc (status "made", qa_pass true, platforms all false, pinned false, voice "gemini <names>", look, createdAt);
   radar_topics/<id> {status: "used", program, deadline}; radar_config hook_next +1 (pin the version).
8. Close your tab. MESSAGE (SendUserMessage, Korean, at most 4 lines): tomorrow's title, look, which voices, and that it goes up in the evening run. Nothing else.

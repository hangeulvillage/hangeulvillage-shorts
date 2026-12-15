# 가게쇼츠공방 편집 스타일 가이드 (레퍼런스 학습본)

2026-12-15, the owner asked to learn editing technique from well-performing store shorts and build it into the maker
(based on the "Claude로 영상 편집 자동화" video: give references → learn the style → save it as an MD → edit from it).
`make_promo.py` reads none of this file at run time; the numbers below are already in the code (`layout: "frame"`, the default).
Update this file and the code together when a new reference is added.

## References studied (frames sampled every 1 s in Chrome; no downloads)

| # | Video | Views (12/15) | Length | What it teaches |
|---|---|---|---|---|
| 1 | 마망카페 소금빵붕어빵 youtube.com/shorts/Fby9gmoMdds | 194만 (14.8만 구독) | 15 s | Number hook as a question on frame 1 ("하루에 1,500만원치 팔리는 …??"), queue = social proof, the number pops big in the middle, ends on the food + address with the shop name in red |
| 2 | 9평 카페 사장의 아침 youtube.com/shorts/rITpaekySic | 9.8만 (4.6천 구독, 4.6x) | 118 s | Result first (tray of bread), numbers in the hook ("90개", "9평"), small time-stamp labels ("소금빵 1차 반죽 8:15") |
| 3 | 여수 직화 크림커피 youtube.com/shorts/V8XZjBP3fzQ | 3.7만 (114 구독) | 52 s | **Frame template**: cream paper, fixed title on top ("여수 1등 디저트 직화 크림 커피!"), video window in the middle, shop name fixed at the bottom the whole time, short captions + #키워드 |
| 4 | 디저트카페 업적 youtube.com/shorts/_3ZJJB0XqvM | 4.1만 (75 구독) | 27 s | List format: each item = caption + orange count ("1080회"), black-and-white → colour reveal, 1-2 s per item |
| 5 | 부산 동네 디저트카페의 하루 youtube.com/shorts/Dg2Yk-g3GWk | 1.8만 (4.9x) | 39 s | Sensory close-ups (cut, pour, wrap), almost no text, handwritten title on frame 1 |
| 6 | 인생머리 찾음 (미용실) youtube.com/shorts/4lXv7Ca3rv0 | 111만 (2.9천 구독) | 21 s | **Frame template** on white: question title on top, rounded video window, one short subtitle under it, before → process → after, yellow word stickers |

## Measured rules (what the maker does)

1. **Hook in frame 1**: a number or a question, from the client's own facts only. Brief field `hook`
   (e.g. "출퇴근 바이크, 30분이면 점검 끝?"). Without one the tagline is used and QA leaves a review note.
2. **Frame layout** (refs 3, 6): warm paper background tinted by the brand colour; category chip + hook title fixed on top
   (Black 74 px, max 2 lines); rounded photo window 960×920; subtitle under it (Black 64 px, max 2 lines);
   shop name (+ 구/시 from the address) in a dark bar at the bottom for the whole video.
3. **Cut every ~1.8 s** (refs 1-6: 1-2 s per shot). Inside a point the photo stays the one the subtitle talks about and the
   cut punches in on another part of it (zoom 1.0 / 1.25); the hook and the ending montage through spare photos.
   Order the brief's photos: hook photo first, then one per point, the offer photo, then extras (used in hook/ending).
4. **Numbers in the accent colour** (refs 1, 4): 30분, 20%, 4,500원, 1+1 are drawn in the brand colour.
5. **Pop**: each subtitle enters at 1.15× and settles to 1.0× in 0.22 s with a soft pop sound; a light tick on every shot cut.
6. **Offer** = full accent box (ref 1 price card). **End** = address/hours + one CTA pill under the last photo, name bar still on.
7. Length 15-25 s (refs 1, 4, 6). Voice optional; the text alone must carry the message (most viewers watch muted).

## Not copied
No reference footage, music, logos or wording are reused. Only layout, timing and emphasis patterns.
Facts on screen come only from the client's answers (promo/README.md "주문 처리").

## Old layout
`"layout": "card"` in a brief renders the earlier blurred-background card style (used for the 2026-11 samples).

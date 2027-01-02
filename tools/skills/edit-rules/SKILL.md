---
name: edit-rules
description: The owner's editing taste for every video we make (지원금 레이더 shorts and long-form, Hangeul Village, 가게쇼츠공방). Read before making or changing any video; append a rule whenever the owner corrects one.
---
# 편집 규칙 (owner's taste, grows with every correction)

Source: owner 2026-12-15 shared a video on fully automating editing with Claude ("클로드로 영상 편집 완전 자동화하면
생기는 일"). Its key idea: tools are not enough; a rules file that records the creator's taste and every correction,
read before each edit, is what stops repeated mistakes. Rule format: one line, concrete, with the date and the owner's words.

## How to use
1. Read this file before rendering anything. 2. When the owner gives feedback on a video ("몇 초에 뭐가 어떻다"),
fix it, then append the rule here (and in the run's lessons), so the next video starts from it.
3. Never remove a rule the owner gave; mark it replaced if a newer one contradicts it.

## Voice
- 2026-12-15 Qwen3-TTS: sohee (female) approved ("목소리 괜찮아"). Male voice must sound 신뢰감 있는 (calm, deep, steady);
  "소리가 중간 중간 끊기는 느낌" -> keep natural pauses (only pauses > 0.5 s shortened, 0.25 s kept), speed-up ≤ 1.12x shorts,
  ≤ 1.05x long-form, fades on every line, no hard cuts between words.
- 2026-12-15 owner picked male voice **B** ("끊김줄인버전 b도 … 이걸로 해주고": 50대 시사 프로그램 진행자 톤, smooth
  version) -> tools/voices/male_ref.wav = B (A kept as male_ref_A.wav).
- Never clone a real person's voice (owner declined his own on 2026-12-15).
- Words the voice misreads go in tools/voices/pronounce.json (용어 사전), not in the subtitles.

- Long-form (owner 2027-01-01): must sound like a person talking. Never repeat a statement or an amount (max 2 lines per amount),
  and no pressed words: compound nouns are spaced for the voice only (부양 의무자), tempo 1.2, natural pauses. Do not split numbers.

## Subtitles
- Cut by meaning (at commas / sentence endings), ≤ ~26 characters a chunk, never mid-word (radar/longform.py chunks()).
- Subtitles show the real spelling; the pronunciation dictionary only changes what the voice reads.
- If a cut point is unclear, keep the longer meaning unit rather than splitting a phrase.

## Sound effects and music
- Body: about 1-2 effects a minute (chapter changes); intro/outro may use up to ~5. No effect on every list item in long-form.
- Music stays under the voice (ducked); voice always clear.

## Motion graphics
- Drawn by code from reusable templates (rows, steps, calc, screen, big number, recap). New videos change only numbers and text.
- Reveal items one by one with the narration; one idea per screen.

## Content
- Facts only from official sources with saved evidence; no repeats of a covered program (owner 2026-12-15).
- No weekly round-up videos (owner 2026-12-15: "주간 총정리 이런거는 빼주고").
- Faceless channel: rely on clear graphics, big numbers, and the drawn screens.

- Motion everywhere (owner 2026-12-16): something on screen moves when it appears — numbers count up, new rows slide in,
  stamps/badges pop with a sound. Radar shorts + long-form use `tools/motion.py`; store promos have a HyperFrames motion
  version (`promo/motion/brief_build.py`). Hangeul Village shorts already animate in shorts-studio.html.

## Not adopted (and why)
- CapCut project export for manual touch-up: the owner wants full automation; we publish directly and fix by rules.
- Higgsfield images / Katana style transfer: paid, not connected; our code-drawn graphics cover thumbnails and motion.
- Whisper: our Korean ASR (sherpa-onnx) already checks every narration line; re-recorded human footage is not used.
- 2026-12-24 (owner "전부 적용해줘", senior-shorts lessons): Shorts text stays out of YouTube's covered areas (bottom 20 %, right 13 % below mid-screen); captions max two short lines, clean bold font, one accent colour. Senior audiences want calm, readable shots: speed up talk, not cuts.
- 2027-01-01 (owner: "반복형이 아니라 독창성을 가해서 영상마다 차별점"): every channel rotates looks; never the same look twice in a row (OPERATIONS.md §11). A new colour is not a new look.
- 2027-01-01 (owner: "진짜 ai가 목소리 내는거 같아 좀더 편안하고"): stories and letters are written as speech, not prose, and acted (OPERATIONS.md §12 "Acted voices"). No comma after every word.
- 2027-01-02 (long drama ep01): "주인공 음성이 처음하고 나중이 다르잖아". One person = one voice from the first line to the last. Measure it (saga/README.md, voice check) before showing a video; never say "tested" for something that was not tested.
- 2027-01-02 20:08 (drama ep02): "연령대에 맞는 목소리라고 생각하는거야? 너무 매칭이 안되잖아", "썸네일도 너무 구리잖아 후킹이 들어가야". Cast by age with a description or a Korean library voice, give every line its feeling, test the age blind. A thumbnail shows the cruellest line and two big faces in conflict.

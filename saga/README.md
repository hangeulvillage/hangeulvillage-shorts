# Long dramas (은빛이야기) — the agents, their tests, and who gets replaced
Owner 2027-01-02: "에이전트 별로 자동으로 나눠, 필요없는 에이전트면 해고하고 다시 만들게", "테스트 통과해야 하고 될때까지", "이런식이면 곤란해".
Form: 8-15 min, 16:9, one story, still pictures with camera moves, acted voices. Made by `saga/make.py` from `saga/epNN/` (script.txt, shots.json, art/).
Every episode says it is fiction and that pictures and voices are AI (label in the first 8 s + description + "변경된 콘텐츠" = 예).

## The team. Nobody tests their own work.
| # | Agent | Does | Hands over | Passes only when | Measured by |
|---|---|---|---|---|---|
| 1 | 발굴 (scout) | every Monday: 10 Korean long videos of the last 30 days, channel under 30,000 subscribers, over 300,000 views; transcript and top comments of 3 | saga/refs.json: what happens in the first 60 s, the object, what viewers say about their own life | numbers checked on YouTube | share of its ideas that pass 3 |
| 2 | 작가 (writer) | one story from everyday life | script.txt | rules below | first-try pass rate at 3 |
| 3 | 맞대결 심사 (blind jury) | our script against the real hit of the week, names hidden, 7 viewers | votes, holes, better lines | wins or ties 5 of 7, every score >= 8, no serious hole | do its votes agree with real 7-day views? |
| 4a | 배역 (casting) | writes age, body, job and temper of every person, then auditions 3+ voices per role with two real lines: Korean library voices (`ko-kr-…`) and voices designed from that description | audition reel | 4b and the owner's ear | roles recast after the owner's review |
| 4b | 나이 감별 (blind age judge) | hears clips without names, guesses age, sex, how real; an old rejected clip is always mixed in and must come out worst, otherwise the judge is fired | table | guess within 8 years of the role, real >= 8, next to a real hit's voice | age complaints (must be 0) |
| 4c | 연기 (direction) | a short feeling for EVERY line (`turns: [{text, style}]`), 2 takes of the key lines | takes | the three turning points sound different from the calm lines | |
| 5 | 음성 일관성 | every take against the first take of the same person; words; two people never alike | table | same person >= 0.75, pitch within 10 %, different people < 0.45 | voice complaints by the owner (must be 0) |
| 6 | 그림 (pictures) | cast sheet first, then every scene named in the script | art/ | every object a line names is visible; nobody changes | pictures redrawn |
| 7 | 편집 (edit) | shots.json, render | video.mp4 | no camera set-up over 9 s without a cut or move; no picture shows what comes later | |
| 8 | 최종 검사 (final exam) | a fresh agent: real frames, loudness, reading time | pass or the list of blockers | picture >= 7, nothing a viewer would call a mistake | mistakes the owner still finds (must be 0) |
| 9 | 제목·썸네일 | 3 pairs, judged by a fresh agent next to real hits | thumb.jpg, title | would_stop >= 7.5 | click rate in Studio |
| 10 | 성적표 (scoreboard) | views, click rate, average view time at 48 h and 7 days | saga/scores.json | | |

**Last door (owner, 2027-01-02 22:44 "뭐가 됐다고 결과물을 올려주는거야"):** nothing goes to him, no drama, sample or audition, without `python3 saga/gate.py EP RENDER FINAL.mp4` = PASS.
It checks subtitles on every spoken line, their size, brightness, and that every test in checks.json was really done on this very video. Status 2027-01-02: 4b and 4c are written down but have NOT been run yet (credit empty).
Before an episode starts tell him the expected cost; stop and ask when it would pass 3,000 won.

**Replace (해고) rule**, decided by the scoreboard after every 3rd episode: an agent whose tests passed things the owner or the viewers rejected twice, or whose measure does not
move with real views, is removed or its instructions are rewritten from zero; write it in scores.json `team` with the reason.
Fired so far: 2027-01-02 "대본 확인 1인" (one judge, liked everything after its own notes were applied) -> blind jury 3; "음성은 낱말만 확인" (only words were checked; the heroine's voice changed from 173 to
147 Hz and nobody noticed until the owner did) -> voice check 5.

Fired 2027-01-02 20:08 (owner: "연령대에 맞는 목소리라고 생각하는거야? … 잘라줘"): casting from the 30 multilingual stock voices, with no age, no direction; and the voice check that measured only sameness, never age or acting. Replaced by 4a, 4b, 4c.
Also fired: the quiet thumbnail (two calm faces). New thumbnail rule: the cruellest sentence of the story as a quote, the hurt face and the harsh face very large, bright, two lines of heavy type (white, then yellow) as wide as the picture.

## What gets views (saga/refs.json: all 30 videos of one AI drama channel, read 2027-01-02)
Learning looked down on, then proved in front of everybody: 7 videos, mean 350,000, median 120,000. Everything else: 23 videos, mean 17,000, median 13,000. Four of thirty made 85 % of all views, all four of that kind
("학교는 어디까지 나오셨어요?", "영어 못 하시잖아요", "산수는 하실 줄 아세요?"). Small sample, sorted after seeing the result: test with our own 3 videos. Use the FORM only, never their people, jobs, lines or plot.
From ep03: title starts with the sneer as a quote; the same sentence comes back to the one who said it; public place, witnesses; pictures bright like a TV drama (ours were far too dark: gamma 1.22 was not enough).

## Writer's rules (from the scripts and comments of five hits, 2027-01-02)
1. Show, do not tell. People never say what they feel; they ask "밥은 먹었니". Narration under a third of the text, third person, only what the eye cannot see.
2. The title is an event. The viewer knows the secret inside 60 seconds; the hero says nothing and keeps going.
3. Work and places people know (parcel courier, care worker, night driver). One detail only a person of that job would know.
4. One everyday object changes its meaning at the end (누룽지, 우산, 달걀).
5. Top comments are about the viewer's own life ("내 얘기 같네"). Ask of every story: which memory of their own will people write down?
6. The wrong is made right without a speech. Who took something gives it back.
7. No lecture, no "세 가지만 기억하세요", no long goodbye. Last line under 10 syllables.
8. Every story differs in people, job, object and reason. Never the plot, wording or picture of another channel.

## Voice rules
Narrator and characters are different voices. A take is at most ~70 s (longer takes drift), begins with the speaker's anchor sentence, and is compared with that speaker's first take.
Owner 2027-01-02 18:28: keep the paid Gemini voices for now ("일단은 유료 목소리로 사용하는걸로 해줘"). Cloning his own voice with the free Qwen3 is an option only if he asks.
Steps that worked for ep02 (saga/tools, written for ep02: paths point to a scratch folder, set them first): `rec2.py ask N [groups]` asks for all takes in one push -> `conv.py` moves every
~18 s piece to the colour of the speaker's reference take (OpenVoice v2 converter, MIT; pitch and acting stay; same person 0.50 -> 0.85) -> `segcut.py` cuts at pauses and reports wrong syllables.
Two speakers must also differ from each other: similarity under 0.45, else lower one (ffmpeg rubberband pitch=0.84 made the older colleague 0.56 -> 0.18).
Never delete a picture from art/ while its id is still in picture_jobs/*.json: the worker draws it again and it costs money (2027-01-02: 342 won lost).
Pictures: look at everyone in the background (the aunt sat at the family dinner); write Korean text on pictures by code, never by the picture model.
Credit: his prepaid Google credit only; about 2,000-2,800 won an episode. Say the real cost in the message.

## Where the money is (checked 2027-01-02, say it as it is)
Ads on long videos: about 2,659 won per 1,000 views in Korea (one published source, differs by channel) -> 1억 a month = about 37.6 million views = eleven 3.45-million videos a month.
Join first: 1,000 subscribers and 8,000 watch hours in 365 days (rule for new channels from 2027-02-01). One 11-minute video watched for 5 minutes needs about 96,000 views for 8,000 hours.
Ladder: one video 1,000 in 7 days -> 10,000 -> 100,000 (then 2-3 a week, 15-30 min) -> 1,000,000 (then the same story new in Japanese and English).

## ep03 script, blind jury against a 1,300,000-view video (2027-01-03)
Round 1: 7 of 9 win or tie, 2 serious holes, too close to the hit in form. 2: 8 of 9, 4 serious holes. 3: 8 of 9, no serious hole, believable 7. 4: 7 of 9, no serious hole, believable 6 (the hit got 6 too). Rule "every score >= 8" NOT met;
fixes of round 4 are in the script but not judged again. Every line has its feeling (4th field) for the voice direction. Comments under the hit complain: contrived, the mother too silent, the voice does not fit the role, too long, too many ads.

## Free route (tested 2027-01-03 at the owner's request; sample saga/sample_free, 63 s)
Voices cost nothing: Qwen3-TTS VoiceDesign (Apache-2.0) makes one line from a description of age and manner -> that line is the reference -> Qwen3-TTS Base 1.7B clones every other line of the person (3 tries each, best by similarity).
VoiceDesign alone is useless for a whole role: the same description gives another person every time (0.1-0.6). Cloned: 0.72-0.90. About 6 s of computing per second of speech on 2 cores. References: saga/voices.
Two people too alike: small pitch change (ffmpeg rubberband). Text on screens, paper, comparison cards: drawn by code, never by the picture model.
Pictures: vidIQ free credits, 12 each (54 left on 2027-01-03, refill 01-30). Two rich wide pictures gave 25 camera set-ups. The picture model must be told who already holds what: a prop shown too early was the first blocker.


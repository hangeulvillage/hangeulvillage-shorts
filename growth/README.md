# The growth agent: from today's views to 500x (owner 2027-01-02)
Owner: "현재 보다 500배 조회수가 더 나오게끔 에이전트 만들고 500배 이상 나올때까지 최적화를 진행해".
500x is the direction, not a promise. Say the real multiple every time, also when it went down.

| | start (median, 2027-01-02) | 2x | 5x | 20x | 100x | 500x |
|---|---|---|---|---|---|---|
| Hangeul Village (Facebook) | 230 | 460 | 1,150 | 4,600 | 23,000 | 115,000 |
| 지원금 레이더 (YouTube 48 h) | 137 | 274 | 685 | 2,740 | 13,700 | 68,500 |
| 은빛이야기 (YouTube 48 h) | 11 | 22 | 55 | 220 | 1,100 | 5,500 |

## Who does what
1. **Growth agent** (scheduled, every day 14:03): measures, decides, writes `brief` in growth/state.json. Makes and posts nothing.
2. **Production runs** (은빛 15:17, radar 16:37 and 18:23, HV 21:13): read their brief first, make the video, pass it through the stop test, log.
3. **Stop-test judge**: a separate agent that sees only frame 0 and the title (below). The run that made the video never judges itself.

## Daily loop (growth agent)
1. `git pull`; read this file and growth/state.json. Save the collections `shorts` and `radar_videos` with db_list as_file, then
   `python3 growth/measure.py <shorts file> <radar_videos file>`.
2. CHECK THE HAND-OVER: did yesterday's videos follow their brief (`followed`)? A brief that was not followed is fixed first: find out why, make it clearer.
3. DECIDE, one channel at a time. A change is judged on at least 4 videos that are 3 days old (radar, 은빛: 48 h), or on `decide_on`, never earlier.
   One change per channel at a time, otherwise nobody knows what worked.
   - median ≥ 1.5x the value it is compared with → keep it, make it the rule in the channel README, then start the next change on top of it.
   - between 0.7x and 1.5x → no effect: drop it, start the next one.
   - under 0.7x → drop it at once and go back.
   - one video at 5x the median or more → make a second one of the same form within 3 days (other word, name or topic), before anything else.
   - three changes in a row without effect → the format is the problem, not the detail: propose a different format to the owner with a sample.
4. NEXT CHANGE: take the biggest lever that is still untested, in this order: topic → title and frame 0 → format → first 2 seconds → length → time.
   Base it on our own numbers or on a fast-growing video of the niche (FORM only). Write id, do, dont, why with numbers, metric, decide_on.
5. Write state.json (brief, experiments with result, one `log` line: date, medians, multiples, what was decided), commit, push.
6. MONDAY also: the YouTube searches and references.json block (OPERATIONS §12), the looks table (§11), the grow-again table (§13), and the lessons review
   (§5: merge duplicates, retire, fold rules seen ≥ 2 into the manuals) for `lessons` and `radar_lessons`.

## The stop test (every production run, before upload; replaces nothing, comes after the quality gate)
Start ONE fresh agent (Agent tool, general-purpose). Give it only: the path of the frame-0 picture, the title, the channel's audience in one line, and three titles of fast
videos from tools/references.json. Do not tell it what the video says or that it is ours. Ask for JSON: `would_stop` (0-10), `who_is_it_for`,
`what_do_i_get`, `better_title` (true for the same picture). Audience: HV = people abroad who like K-pop and K-drama; radar = Koreans aged 50-75 and their children;
은빛 = Koreans aged 50+.
- `who_is_it_for` or `what_do_i_get` wrong or empty, or would_stop under 7 → change title or frame 0 and ask a NEW agent once more. At most 2 rounds, then the better one goes up.
- Facts win over the judge: never take a title that is not true. Agent tool missing → do the test yourself and log `"judge": "self"`.
The score is a guess by an AI. Every Monday compare scores with real views; if high scores do not get more views after 15 videos, drop the test and say so.

## Log of every production run
Append to `followed` in growth/state.json: `{"date": publish date, "ch": "hv|radar|silver", "video": id, "brief": brief id, "ok": true|false, "why": "", "judge": score}`
and commit with the video. Touch nothing else in that file. Keep the newest 60.

## Limits
Never without his yes: more videos a day, more money, a new platform or channel, ads. Never: bought views, bots, like or follow exchanges, other people's footage, false or
frightening titles, invented "true" stories. These get the channels closed, and then every view is gone.

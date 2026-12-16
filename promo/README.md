# 홍보 영상 엔진 (사진 → 15~25초 세로 홍보 영상)

크몽·숨고 판매용. `python3 promo/make_promo.py BRIEF.json OUT_DIR` → `video.mp4`, `thumb.jpg`, `qa.png`, `manifest.json`.

- 브리프 형식: `make_promo.py` 맨 위 설명, 예시는 `briefs/sample_*.json`.
- 장면: 한 줄 소개 → 강점 2~4개 → 혜택(선택) → 매장 정보와 행동 유도.
- 편집 스타일 (2026-12-15, 잘된 가게 쇼츠 6편 학습): `STYLE_GUIDE.md`. 기본 레이아웃 `frame` = 상단 고정 훅 제목, 가운데 둥근 사진 창,
  그 아래 자막(숫자는 대표 색), 가게 이름 바 고정, 약 1.8초마다 컷(사진 1장이면 다른 부분을 확대), 자막 팝 + 효과음.
  브리프에 `hook`(숫자나 질문, 고객 답변 속 사실만)을 꼭 적는다. 예전 스타일은 `"layout": "card"`.
- 음성: AI 성우(Supertonic, F1 여성 / M5 남성). 장면마다 음성인식으로 받아써서 검증해요. 숫자는 한글로 읽어요.
  자연스러운 읽기가 필요하면 `say`에 따로 적어요.
- 음악: 직접 생성한 저작권 없는 배경음(`music`: marimba / lofi / bright). 음성이 나올 때 자동으로 작아져요.
- 음량 -14 LUFS (유튜브·인스타 기준).
- QA: 글자 넘침, 2줄 초과, 길이 12~40초, 음성 유사도 0.75 미만이면 실패(exit 1). 사진이 700px 미만이면 원본 요청 메모.
- 라이선스 (2026-11-26 점검): 음성 모델 Supertonic은 OpenRAIL-M(상업 사용 가능, 단 Attachment A 사용 제한). (e)항 때문에
  AI 음성이 들어간 영상은 "AI 음성"임을 밝혀야 해요: caption.txt 끝에 자동으로 "※ 영상 속 목소리는 AI 음성입니다."가 붙고,
  납품 메시지에도 "게시글에 이 문장을 그대로 두세요"라고 안내해요. 실존 인물 목소리 흉내·허위 광고·의료 조언 영상은 만들지 않아요.
  글꼴 Noto Sans CJK(OFL, 상업 가능), 음성 검증 sherpa-onnx(Apache-2.0, 내부 검증용), 배경음악 자체 생성.
  샘플 사진(scikit-image 내장)은 샘플에만 쓰고, 실제 고객 사례가 생기면 그걸로 바꿔요.
- 의뢰인이 준 사진과 문구만 써요. 없는 사실(가격·혜택)을 지어내지 않아요.
- 샘플(`sample: true`)에는 "샘플 · 가상 매장" 표시가 붙어요. 샘플 사진은 scikit-image 내장 공개 이미지예요.

## 주문 처리 (어느 Claude 세션이든 이대로)
1. 운영자가 붙여넣은 질문지 답변과 사진을 받는다. 사진은 작업 폴더의 `orders/<YYYYMMDD>_<가게>/`에 저장한다(저장소에 커밋하지 않음: 고객 자료).
2. 답변으로 브리프를 쓴다. `hook`은 고객 답변 속 숫자·특징으로 만든 질문/숫자 한 줄(예: "핸드드립이 4,500원?").
   사진이 여러 장이면 모두 넣는다(컷마다 돌아가며 쓰임). 강점 2~4개는 화면용 짧은 문구(한 줄 18자 안팎)로 다듬되, 의미를 바꾸거나 없는 사실을 더하지 않는다.
   `say`에는 숫자를 한글로 풀어 쓴다. 분위기는 차분한=lofi, 밝고 경쾌한=bright, 따뜻한=marimba. 대표 색은 `accent`, 음성 없음은 `voice: "none"`.
3. `python3 promo/make_promo.py brief.json OUT` → exit 0이어야 한다. qa.png와 thumb.jpg를 직접 보고, 글자가 사진 위 중요한 부분을 가리지 않는지 확인한다.
4. video.mp4와 thumb.jpg를 운영자에게 보낸다(SendUserFile). 고객 사진이 700px 미만이면 원본을 다시 받으라고 한 줄 덧붙인다.
5. 패키지별 납품물 (2026-11-16 개편):
   - STANDARD: video.mp4 1편 + thumb.jpg
   - DELUXE: 2편 + 편마다 caption.txt(게시글 문구·해시태그 5개 이하, 링크 없음)
   - PREMIUM: 4편 + caption.txt + `--square`로 만든 video_square.mp4(1080x1080 피드용)
   여러 편은 강점 순서와 한 줄 소개를 바꾼 브리프로 만든다. 같은 문구를 반복하지 않는다.
6. 수정 요청은 브리프만 고쳐서 다시 렌더한다.
7. 납품 전 스스로 점검 (2026-11-26, 사장님 확인 전에 세 번 본다):
   - qa.png·thumb.jpg·영상 중간 프레임을 직접 열어 글자가 얼굴·상품·간판을 가리지 않는지
   - 화면과 음성에 고객이 준 사실만 있는지(가격·혜택·주소를 고객 답변과 한 줄씩 대조, 지어낸 것 0)
   - 패키지 납품물이 빠짐없는지(편 수, caption.txt, 정사각형, 썸네일)
   하나라도 걸리면 고쳐서 다시 렌더한 뒤 사장님께 보낸다. 사장님 확인 전에는 고객에게 보내지 않는다.
8. 무료 첫 장면 미리보기(결제 전): 렌더 후 `ffmpeg -y -i OUT/video.mp4 -t 5 -c:v libx264 -preset veryfast -crf 23 -c:a aac OUT/preview.mp4`,
   preview.mp4 + thumb.jpg를 사장님께 먼저 보여 드리고, 사장님이 고객에게 보낸다.

## Marketing aids (since 2026-12-15, owner asked to apply the "클로드 마케팅 스킬 53개" guide)
Before writing a quote, a 크몽/숨고 listing, a flyer or a reply template: read `.agents/brands/store-shorts/product-marketing.md`
(the shared context every marketing skill reads) and the matching skill in `tools/skills/marketing/` (MIT):
`copywriting` and `copy-editing` (quotes, listings), `offers` / `pricing` (packages), `marketing-psychology`, `customer-research`
(what requesters actually ask for), `competitor-profiling` (other 숨고/크몽 sellers, read-only). Log new learnings in that file.

## 숨고 (2026-11-24, owner approved)
- Profile: 가게쇼츠공방, 영상 광고 (+ SNS/바이럴 마케팅, 영상 편집 added 2026-12-16), 활동 지역 인천 남동구, 범위 전국.
- 영상 편집 (2026-12-16, owner "크몽 숨고 이런데도 올려줘"; same terms as 크몽 gig #931964, see `kmong_edit_gig.md`):
  the customer's own footage → 15-60 s vertical short with cuts, big captions, SFX, music, simple motion graphics (HyperFrames).
  기본 19,000 (원본 ≤3분 1개, 수정 1) / 39,000 (원본 ≤5분, 모션그래픽 3 + 정사각형, 수정 2) / 69,000 (원본 ≤5분 3개 → 3편, 수정 2);
  +5,000 per extra 5 min of source; +10,000 for a 60 s-3 min finished video. No filming, no 3D/character animation.
- Concept (2026-11-24): "3시간 가게쇼츠". One-liner on every platform: "사진만 주시면 3시간 안에, 광고 같은 가게 홍보 쇼츠를 만들어 드려요. 결제 전 첫 장면 무료 미리보기." Show quality with proof (free preview, samples), never with superlatives.
- Delivery promise (2026-11-24, owner): work starts the moment materials (or payment after the free preview) are confirmed.
  09:00-22:00 KST: delivered within 3 hours; night: by 11:00 next day. Watch task: 크몽·숨고 주문 감시 hourly, 09:37-22:37.
- Prices on 숨고 (견적 costs ~5,000-6,500 캐시 each, no fee on the deal): 맛보기 49,000원 (1편 + 썸네일) /
  추천 119,000원 (3편 + 게시글 문구 + 정사각형) / 월 정기 199,000원 (주 2편, 8편).
  The first quote (설영진, 노인 욕실의자, 2026-11-24) went out at 29,000원 and is honoured if accepted.
- Quote rules (updated 2026-11-24 16:31, owner: "판단기준을 만들고 니가 알아서 견적서 넣어줘, 하루 최대 5건"):
  - Daily cap (owner 2026-12-13 10:46, "1건으로 줄여"; was 3/day): 스마트견적 1/day (9,000캐시 budget, resets 09:00) runs on its own.
    Manual quotes from chat ("숨고"): none unless the owner says "보내줘" for a specific request. No cash recharge.
    The owner no longer needs to say "숨고". If he does, Claude may add up to 2 hand-picked quotes; over that only with his "보내줘".
    Review conversion on 2026-12-09. Unread-48h quotes are refunded by 숨고 as bonus cash.
  - Manual picks: fresh (< 30 min), ≤ 3 quotes so far, photo-based store/service promo; prefer 119,000 package.
  - 스마트견적 (registered 2026-11-24): 영상 광고, 유튜브+SNS, 영상 제작 필요=네, 기간 1회성/1·3·6개월/상담 후 결정, 전국,
    "49,000원부터" + generic text (3 packages, free preview, no on-site filming).
  - SEND when ALL: (a) result can be made from photos/screenshots as a 15-60 s vertical video (가게·제품·서비스 홍보,
    SNS/릴스/쇼츠, 광고 영상); (b) < 5 quotes so far (지정요청 to us: any count); (c) no stated budget under 50,000원;
    (d) no on-site filming, interviews, long-form (> 3 min) editing, 3D/character animation, or event coverage
    (editing the customer's own footage ≤ 5 min with simple motion graphics IS in scope since 2026-12-16 → 영상 편집 prices);
    (e) the owner said "보내줘" for it (since 2026-12-13 the cap is 1/day, used by 스마트견적). Price: 49,000 if 1편 wanted, 119,000 if several/unclear, 199,000/월 if ongoing ≥ 1 month.
    Tailor the first 2 lines to the request; always offer the free first-scene preview.
  - SKIP: 촬영 필요 (현장/출장/360), 행사(돌잔치·사내 행사) 촬영, 3D·캐릭터 애니메이션, 3분 넘는 롱폼 편집, 5+ quotes, blog/체험단/keyword ads/follower or cafe-comment work, ad-setup lessons, app UI demo series that need screen recording,
    vague SNS-account management with no video.
  - FIRST-3 OFFER (owner 2026-11-26 16:23): "첫 고객 3명 한정 영상 1편 + 썸네일 29,000원" until 3 real orders exist.
    Used so far: 0/3 (update this line when an order uses it). Quote amount field = 29,000 while the offer runs; list the
    regular packages below it. When 3 are used: remove this line, amounts back to 49,000/119,000/199,000.
  - ATTACH to every quote (파일 첨부): samples_3.jpg + cafe_03.jpg + cathotel_06.jpg + bike_03.jpg from
    https://raw.githubusercontent.com/hangeulvillage/hangeulvillage-shorts/main/promo/listing/stills/ (fetch -> DataTransfer -> input[type=file]).
  - Priority: "영상 광고" requests first. "SNS/바이럴 마케팅" only when the request clearly mentions video/릴스/쇼츠/콘텐츠 제작
    or is a store/service that obviously needs promo videos; skip pure account-management/blog/ads requests.
  - FIRST LINE must carry the hook (the card preview shows only the start):
    "사진 1장만 보내 주시면 첫 장면을 무료로 만들어 보여 드려요. 첫 고객 3명은 영상 1편 29,000원!"
  - Quote text template (fill the brackets per 업종; add "아이 얼굴 사진은 보호자 동의가 있는 것만" for kids' businesses,
    "직접 찍었거나 사용 권한이 있는 사진만" when photos may belong to others, "상담은 숨고 채팅으로 바로 답변" if they chose 전화 상담):
    (FIRST LINE above) / 안녕하세요, 가게쇼츠공방입니다. (업종) 홍보를 준비 중이시군요! / (사진 종류) 사진 3~8장과 강점 3가지(예시 3개)만 보내 주시면,
    3시간 안에 인스타 릴스·유튜브 쇼츠·당근 광고에 바로 올릴 광고 같은 세로 영상(15~25초)을 만들어 드려요. 촬영 없이 사진으로 만들고,
    큰 자막·AI 성우·배경음악이 들어가요. / [추천] 119,000원 - 구성이 다른 영상 3편(주제 3개) + 게시글 문구·해시태그 + 정사각형 버전 /
    [먼저 보시려면] 49,000원 - 영상 1편 + 썸네일 / [꾸준히 올리시려면] 월 199,000원 - 매주 2편, 한 달 8편 /
    결제 전에 사진만 보내 주시면 첫 장면 미리보기를 무료로 보내 드려요. 마음에 드실 때 시작하시면 돼요. 프로필에서 샘플 영상도 보실 수 있어요!
  - Form mechanics: amount input[placeholder="금액을 입력해 주세요."], text = textarea; focus → select → document.execCommand('insertText')
    (setting .value is ignored by React). Click "N캐시로 견적 보내기"; URL changing to /pro/chats/ = sent.
  - Over the daily cap: only for an excellent fresh request (0-2 quotes, just posted, clear fit) prefill and ask the owner "보내줘 / 패스".
  - Live chat: when the owner says "숨고", Claude checks, applies the rules, sends or skips, then reports one line each.
  - Scheduled watch tasks still only report and draft (no cash spending from a scheduled run).
  - AUTO-REPLY (owner 2026-11-25 15:42): Claude answers 숨고 customer messages itself (live chat and the hourly watch task),
    from listing facts only; custom price / refund / dispute / unclear -> hold and ask the owner. 크몽 replies stay drafts.
  - Order confirmed -> Claude makes the video(s) at once and sends them to the OWNER first; deliver to the client only after
    the owner confirms. Pre-payment free preview: make it and show the owner, who sends it.
- Kmong: 작업일 2/2/3 -> 1/1/1 and the same 3-hour wording after the first order (editing an approved gig can trigger re-review).
- Kmong keeps 29,000 / 59,000 / 99,000 until 5 reviews, then 39,000 / 79,000 / 129,000.

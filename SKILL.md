---
name: drama-sequence
description: >
  AI 드라마 시퀀스 풀 파이프라인 스킬. 장르/캐릭터/세계관만 입력하면
  8화 시나리오 자동 생성 → 화별 핵심 씬 선정 → 15초 3컷 Seedance 2.0
  프롬프트 + 대사 타임코드까지 원스톱으로 완성한다.

  다음 상황에서 반드시 이 스킬을 사용할 것:
  - "드라마 만들어줘", "AI 드라마 기획해줘", "시나리오 짜줘"
  - "8화 구성", "에피소드 짜줘", "드라마 줄거리"
  - "씬 프롬프트 만들어줘", "대사 포함 영상 프롬프트"
  - "Seedance로 드라마 만들 거야", "숏드라마 제작"
  - 장르 + "드라마" 조합 (예: "학원 드라마", "로맨스 드라마", "스릴러 드라마")
  - 캐릭터 설정 제공 후 시퀀스 요청
  - "시나리오 → 영상 프롬프트로 변환해줘"

  누가 사용해도 완성도 있는 K-드라마 퀄리티 출력이 기본값이다.
---

# AI 드라마 시퀀스 풀 파이프라인 스킬

**입력**: 장르 + 분위기 키워드 (최소 1개)
**출력**: 8화 시나리오 구조 → 화별 핵심씬 → 15초 3컷 Seedance 2.0 프롬프트 → 씬별 이미지 패키지

작업 흐름은 4단계다. 각 단계를 순서대로 실행한다.

---

## STEP 0 — 입력 수집

사용자 입력에서 아래 항목을 추출한다.
**명시되지 않은 항목은 Claude가 자동 생성**하고 사용자에게 확인 없이 진행한다.
(단, 사용자가 "확인해줘" 또는 "수정"을 요청할 경우 해당 단계 재생성)

| 항목 | 추출 방법 | 자동생성 기준 |
|------|----------|--------------|
| 드라마 제목 | 직접 명시 | 장르 + 분위기 조합으로 생성 |
| 장르 | 키워드 추출 | 청춘 로맨스 (기본값) |
| 배경 | 장소 언급 | 현대 한국 고등학교 |
| 주인공 A (여) | 이름/특징 | 장르에 맞는 전형적 여주 |
| 주인공 B (남) | 이름/특징 | 장르에 맞는 전형적 남주 |
| 조연 1~2명 | 언급 시 | 갈등 유발자 + 친구 역할 |
| 핵심 갈등 | 키워드 추출 | 장르별 표준 갈등 구조 |
| 전체 톤 | 분위기 키워드 | 밝음 ↔ 어두움 스펙트럼 |

---

## STEP 1 — 8화 시나리오 생성

아래 구조를 **반드시** 따른다. 이탈하지 말 것.

### 8화 서사 아크 공식

```
EP.01 — 만남/계기     : 두 주인공이 얽히는 사건. 갈등의 씨앗 심기.
EP.02 — 첫 충돌       : 가치관/목표 충돌. 서로를 오해하거나 부딪힘.
EP.03 — 억지 동행     : 원하든 원치 않든 함께해야 하는 상황 발생.
EP.04 — 균열과 틈     : 서로에 대한 인식 변화. 첫 취약한 순간.
EP.05 — 외부 위기     : 외부 사건/인물이 관계에 압력. 선택의 기로.
EP.06 — 감정 폭발     : 억눌렸던 감정 터짐. 고백 or 갈등 최고조.
EP.07 — 위기와 오해   : 관계 붕괴 or 큰 오해. 가장 어두운 지점.
EP.08 — 해소와 여운   : 화해/결말. 열린 결말 or 완결. 감정 여운.
```

### 화별 출력 형식

각 화마다 아래 4가지를 작성한다:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
EP.[N] — [에피소드 제목]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 시놉시스 (3~5줄)
   이 화에서 일어나는 핵심 사건과 감정 변화를 서술.

🎯 핵심 씬
   - 씬 제목: [장소] + [상황] (예: 복도에서의 첫 충돌)
   - 감정 키워드: [3개]
   - 클라이맥스 대사: A: "..." / B: "..."

📐 씬 구조 (3컷)
   CUT 1 (0~5s): [설정 묘사]
   CUT 2 (5~10s): [감정 전환]
   CUT 3 (10~15s): [클라이맥스/여운]

🎬 Seedance 2.0 프롬프트 → STEP 2 참조
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## STEP 2 — 화별 Seedance 2.0 프롬프트 생성

STEP 1에서 각 화의 핵심 씬을 선정한 뒤, 아래 템플릿으로 3컷 프롬프트를 생성한다.

### 기본 원칙

1. **Seedance 2.0은 음성을 생성하지 않는다** — 대사는 자막 오버레이, 입 모양/표정으로 암시
2. **15초 = 3컷** — CUT 1 (설정 0~5s) / CUT 2 (감정 5~10s) / CUT 3 (클라이맥스 10~15s)
3. **캐릭터 묘사 매 컷 반복** — 동일 문장 그대로 복사 (Omni Reference 일관성)
4. **필름 톤 통일** — ARRI Alexa tone, 35mm film grain, teal-amber 기본
5. **감정 → 카메라** — 감정이 카메라 무빙을 결정한다 (아래 테이블 참조)

### 감정별 카메라 무빙 테이블

| 감정 | 카메라 무빙 | 추천 렌즈 |
|------|------------|----------|
| 설렘 / 첫만남 | 슬로우 푸시인 → ECU 얼굴 | 85mm 얕은 피사계심도 |
| 갈등 / 충돌 | 교차 클로즈업 + 핸드헬드 | 35mm |
| 분노 / 폭발 | 로우앵글 → 급격한 줌인 | 28mm 광각 |
| 화해 / 여운 | 슬로 풀백 크레인 | 50mm |
| 스포츠 / 액션 | POV + 슬로모션 클로즈업 | 24mm |
| 고백 / 이별 | 고정샷 + 렌즈플레어 | 85mm 초점 빠짐 |
| 비밀 / 긴장 | 어깨 너머 OTS → 클로즈업 | 50mm |

### 컷 프롬프트 템플릿

```
🎬 [EP.N] CUT [1/2/3] — [컷 제목] ([시작]~[종료]s)
─────────────────────────────────────────────────

[CHARACTER A]: [외형 묘사 — 헤어 → 의상 → 특징. 매 컷 동일하게]
[CHARACTER B]: [외형 묘사 — 헤어 → 의상 → 특징. 매 컷 동일하게]

LOCATION: [장소. 시간대. 날씨/조명 분위기]

ACTION: [이 컷에서 일어나는 구체적 행동과 신체 언어]

DIALOGUE CUE: [대사 암시 — "her lips form the words...", "he mouths silently..."]

CAMERA: [카메라 무빙 + 렌즈 + 구도]

LIGHTING: [조명 방향, 색온도, 분위기]

TECHNICAL: Cinematic 2.35:1 anamorphic. 35mm film grain. Korean drama color grade —
desaturated teal shadows, warm amber highlights. ARRI Alexa tone.
[genre: intimate/action/epic/romance/drama] [mode: std/pro] [1080p]
[슬로모션 여부 — 예: "final 3 seconds 50% slow motion"]
```

### 장르 태그 & 모드 선택 기준

```
감정/내면 씬   → genre: intimate   mode: std
로맨스/설렘    → genre: romance    mode: std
갈등/드라마    → genre: drama      mode: std
액션/경기      → genre: action     mode: pro
클라이맥스     → genre: epic       mode: pro
```

---

## STEP 3 — 대사 타임코드 생성

각 화의 핵심 씬에 대해 아래 형식으로 대사 타임코드를 생성한다.

```
⏱ [EP.N] 대사 타임코드
─────────────────────
00:00 — [캐릭터]: "대사"
00:04 — [캐릭터]: "대사"
00:07 — (침묵 — [눈빛/행동 묘사])
00:10 — [캐릭터]: "대사"
00:13 — [캐릭터]: "대사"
00:15 — (여운 — [마지막 감정 묘사])
```

### 대사 작성 규칙

- **15초에 최대 4~5개 대사** — 많으면 자막이 영상을 방해한다
- **침묵 타임코드 반드시 1개 이상** — 눈빛 교환 구간이 감정선의 핵심
- **대사는 짧고 함축적으로** — 길어도 12자 이내가 이상적
- **감정 톤별 대사 스타일**:
  - 갈등/충돌: 짧고 날카로운 단문 (예: "됐어.", "알아서 해.")
  - 설렘/로맨스: 말을 잇지 못하는 구조 (예: "...그게 아니라", "왜 자꾸")
  - 화해/여운: 간접 표현 (예: "잘 하더라.", "그래.")
  - 클라이맥스: 감정 폭발 후 침묵 (대사 → 3초 이상 침묵 필수)

---

## STEP 4 — Codex 이미지 기반 시나리오 패키지 생성

사용자가 "이미지까지", "영상 생성 준비", "씬별 파일", "프롬프트와 이미지 저장"을 요구하면 이 단계를 반드시 실행한다.

목표는 각 씬마다 **같은 파일명 stem**으로 프롬프트와 이미지가 함께 저장되는 영상 제작 준비 폴더를 만드는 것이다.

중요: `scripts/drama_image_package.py`는 **이미지 생성기가 아니라 패키지 생성기**다. 이 스크립트는 프롬프트, manifest, 요청 목록, 검증용 mock PNG만 만든다. 실제 AI 이미지는 활성 Codex 에이전트가 `imagegen` 스킬의 built-in `image_gen` tool을 직접 호출해서 만들어야 한다.

사용자가 "이미지까지 생성"을 요청한 경우 완료 조건은 아래 둘 중 하나다.
- 실제 이미지 생성: 각 씬마다 built-in `image_gen` tool을 1회씩 호출하고, 생성된 PNG를 같은 stem의 `targetImagePath`로 복사한다.
- 명시적 dry-run/mock 요청: 사용자가 mock/dry-run을 요구한 경우에만 `--mock-images` PNG로 완료할 수 있다.

사용자가 mock/dry-run을 말하지 않았는데 텍스트 파일만 만들고 멈추면 실패다.

### 산출물 구조

기본 출력 위치는 `output/drama-sequence/<slug>/` 이다.

```
output/drama-sequence/<slug>/
  manifest.json
  imagegen_requests.jsonl
  codex_imagegen.todo.md
  ep01/
    ep01-main-scene.prompt.md
    ep01-main-scene.png
  ep02/
    ep02-main-scene.prompt.md
    ep02-main-scene.png
```

규칙:
- 프롬프트 파일과 이미지 파일은 확장자만 다르고 같은 파일명을 사용한다.
  - 예: `ep01-main-scene.prompt.md` + `ep01-main-scene.png`
- `manifest.json`에는 모든 씬의 `promptPath`, `imagePath`, `imagePrompt`, `episode`, `sceneTitle`을 기록한다.
- `imagegen_requests.jsonl`은 Codex 내장 `imagegen` 병렬 실행을 위한 요청 목록이다.
- `codex_imagegen.todo.md`는 Codex가 각 요청을 `image_gen` built-in tool로 생성한 뒤 지정된 workspace 경로로 옮기기 위한 체크리스트다.
- 실제 생성 이미지는 workspace 안에 있어야 한다. `$CODEX_HOME/generated_images/...`에만 남기면 완료로 보지 않는다.

### Python 스크립트

`scripts/drama_image_package.py`를 사용한다.

대표 명령:

```bash
python3 scripts/drama_image_package.py package \
  --input scenario.json \
  --out output/drama-sequence/my-drama \
  --mock-images
```

개발/검증용 샘플:

```bash
python3 scripts/drama_image_package.py package \
  --sample \
  --scene-limit 2 \
  --out tmp/drama-image-package-smoke \
  --mock-images
```

옵션:
- `--input <json>`: 사용자가 만든 시나리오 JSON을 패키징한다.
- `--sample`: 내장 샘플 시나리오로 smoke package를 만든다.
- `--scene-limit <n>`: 앞에서부터 n개 씬만 패키징한다.
- `--mock-images`: API 키 없이 검증 가능한 PNG 이미지를 생성한다.
- `--workers <n>`: mock 이미지 생성과 파일 작업을 병렬 처리한다.
- `--force`: 기존 출력 폴더가 있을 때 덮어쓴다.

### Codex 내장 imagegen 병렬 실행 규칙

실제 최종 이미지가 필요하면 `imagegen_requests.jsonl`의 각 줄을 독립 작업으로 취급한다. 이 단계는 Python 스크립트가 대신할 수 없고, 반드시 활성 Codex 에이전트가 built-in `image_gen` tool call을 수행해야 한다.

1. 각 요청의 `prompt`를 Codex 내장 `image_gen` tool에 전달한다.
2. 생성된 이미지를 요청의 `targetImagePath`로 복사하거나 이동한다.
3. 같은 stem의 `.prompt.md` 파일이 이미 존재해야 한다.
4. 모든 요청이 끝나면 `manifest.json`의 각 `imagePath`가 실제 파일인지 확인한다.
5. 최종 답변에는 저장된 이미지 경로를 씬별로 보고한다.

Codex App이 아닌 환경, 또는 현재 모델/표면에 built-in `image_gen` tool이 없으면 실제 이미지 생성은 불가능하다. 이 경우 텍스트만 생성했다고 완료 처리하지 말고, "`image_gen` built-in tool이 없는 표면이라 이미지 생성은 미완료"라고 보고한다.

여러 씬은 서로 독립이므로 Codex native subagents로 나누어 병렬 생성할 수 있다. 단, 각 subagent는 자신에게 배정된 `targetImagePath`만 소유하고 다른 씬 파일을 수정하지 않는다.

### 이미지 프롬프트 규칙

각 씬 이미지 프롬프트는 `imagegen` 스킬의 built-in mode 기준을 따른다.

```
Use case: illustration-story
Asset type: drama scene keyframe for video generation
Primary request: [해당 에피소드 핵심 씬을 한 장의 시네마틱 스틸로 표현]
Subject: [주요 인물과 행동]
Scene/backdrop: [장소, 시간대, 날씨, 조명]
Style/medium: photorealistic Korean drama still
Composition/framing: cinematic 2.35:1, 16:9 deliverable, clear subject separation
Lighting/mood: ARRI Alexa tone, Korean drama color grade, teal shadows, warm amber highlights
Text (verbatim): none
Constraints: no watermark, no logo, no subtitles, no UI text, keep character descriptions consistent
Avoid: extra characters, distorted hands, duplicated faces, unreadable text
```

### 완료 기준

STEP 4가 완료되려면 아래가 모두 참이어야 한다.

- [ ] `manifest.json`이 생성되어 모든 씬을 참조한다.
- [ ] 각 씬 폴더에 같은 stem의 `.prompt.md`와 `.png`가 있다.
- [ ] 사용자가 mock/dry-run을 요청하지 않았다면 `.png`는 built-in `image_gen`으로 생성한 실제 이미지다.
- [ ] `imagegen_requests.jsonl`의 `targetImagePath`가 실제 이미지 경로와 일치한다.
- [ ] `codex_imagegen.todo.md`가 남아 있어 실제 built-in `imagegen` 생성 절차를 재현할 수 있다.
- [ ] `python3 -m unittest discover -s tests`가 통과한다.

---

## 제작 팁 자동 생성

각 화 프롬프트 하단에 아래 3가지 팁을 추가한다:

```
💡 제작 팁
① 자막: CapCut — 폰트 [나눔명조/본고딕 Bold], 크기 60~70pt, 흰색 + 검정 테두리 2px
② BGM: [감정에 맞는 장르 추천 — 예: "피아노 + 현악 드라마 OST", "신스팝 비트"]
③ 편집 포인트: CUT [N] [시작]~[종료]s 구간 슬로모션 50% 적용 시 감정선 극대화
```

---

## 캐릭터 외형 묘사 자동 생성 가이드

사용자가 캐릭터 이미지를 제공하지 않을 때, 아래 공식으로 텍스트 묘사를 생성한다.

### 여주 공식
```
Korean [나이대] [직업/상황], [헤어스타일 — 길이+색상+질감],
wearing [의상 — 상의, 하의, 신발 순서],
[얼굴 특징 — 눈빛/표정 위주], [체형 특징 1가지].
[성격을 드러내는 신체 언어 1가지]
```

### 남주 공식
```
Korean [나이대] [직업/상황], [헤어스타일 — 길이+색상+스타일],
wearing [의상 — 상의, 하의, 신발 순서],
[체형 — 키, 체격], [얼굴 특징 — 눈빛/표정 위주].
[성격을 드러내는 신체 언어 1가지]
```

**공통 원칙:**
- 의상은 에피소드 내내 통일 (Omni Reference 역할)
- 성격이 외형에서 읽혀야 한다 (단정함 = 꼼꼼한 성격 등)
- "Korean" 반드시 포함
- 화려한 묘사보다 특징적인 디테일 1~2개가 더 효과적

---

## 세계관별 배경 묘사 프리셋

장르에 따라 아래 프리셋을 기본 배경으로 사용한다.

| 장르 | 대표 배경 | 조명 톤 |
|------|---------|--------|
| 학원 로맨스 | 고등학교 교실, 복도, 옥상, 체육관 | 낮 자연광 + 형광등 |
| 스포츠 드라마 | 경기장, 탈의실, 훈련장, 이동 버스 | 경기장 조명 + 새벽빛 |
| 직장 로맨스 | 사무실, 회의실, 엘리베이터, 카페 | 오피스 냉광 + 야경 |
| 의학 드라마 | 병원 복도, 수술실, 옥상 정원 | 형광등 + 황혼 |
| 스릴러 | 옥탑, 지하주차장, 비 오는 거리 | 역광 + 네온사인 |
| 시대극 | 한옥, 저잣거리, 강변 | 촛불 + 일몰 |
| 판타지 | 현실+이세계 경계 공간 | 자연광 + 비현실적 색상 |

---

## 출력 품질 체크리스트

출력 전 반드시 확인:

- [ ] 8화 시나리오 서사 아크 (만남→충돌→동행→균열→위기→폭발→오해→해소) 완성
- [ ] 각 화 시놉시스 3줄 이상
- [ ] 각 화 핵심 씬 1개 + 클라이맥스 대사 명시
- [ ] 각 화 3컷 프롬프트 (영어, 각 컷 CHARACTER DESCRIPTION 동일 반복)
- [ ] 각 화 대사 타임코드 (침묵 구간 포함, 15초 이내)
- [ ] TECHNICAL SPECS (2.35:1, 35mm, teal-amber, ARRI Alexa) 전 컷 포함
- [ ] 슬로모션 구간 명시 (CUT 3 마지막 2~3초)
- [ ] 장르 태그 + mode (std/pro) 명시
- [ ] 제작 팁 3가지 (자막/BGM/편집 포인트)

---

## 확장 레퍼런스

더 상세한 내용이 필요할 때 해당 파일을 로드할 것:

- `references/genre-presets.md` — 장르별 클리셰 회피 & 차별화 포인트
- `references/camera-masterclass.md` — 카메라 워킹 심화 (Top Down, Snorricam, Hyper POV 등)
- `references/dialogue-patterns.md` — K-드라마 대사 패턴 & 감정 톤별 예시 100개
- `references/character-archetypes.md` — 장르별 캐릭터 원형 & 외형 묘사 뱅크

---
name: drama-sequence
description: >
  K-드라마 캐릭터 시트 + 15초 6컷 스토리보드 이미지 생성 스킬.
  장르/캐릭터/세계관/원하는 에피소드를 입력하면 출연 캐릭터별 캐릭터 시트를 먼저 만들고,
  해당 캐릭터 시트를 참조해 사용자가 원하는 에피소드의 16:9 스토리보드 이미지를 생성한다.

  다음 상황에서 반드시 이 스킬을 사용할 것:
  - "드라마 만들어줘", "AI 드라마 기획해줘", "시나리오 짜줘"
  - "캐릭터 시트 뽑아줘", "캐릭터 일관성 있게"
  - "스토리보드 만들어줘", "6컷 스토리보드", "15초 스토리보드"
  - "대사 포함 이미지", "한 장의 16:9 이미지"
  - "Seedance로 만들 거야", "숏드라마 제작"
  - 장르 + "드라마" 조합
  - 캐릭터 설정 제공 후 이미지 기반 시나리오 요청
---

# Drama Sequence Skill

이 스킬의 목적은 두 가지다.

1. 출연 캐릭터 수에 맞는 캐릭터 시트를 먼저 생성한다.
2. 사용자가 원하는 에피소드의 15초 분량을 6개의 상세한 스토리보드 패널로 나누고, 그 6패널을 한 장의 16:9 이미지로 생성한다.

스토리보드 생성 시 해당 컷에 등장하는 모든 캐릭터는 앞에서 만든 캐릭터 시트를 참조해야 한다. 캐릭터 시트 없이 스토리보드부터 만들면 실패다.

## 출력 계약

무조건 출력해야 하는 항목:

- 캐릭터 수에 맞는 캐릭터 시트
- 사용자가 요청한 에피소드의 16:9 스토리보드 이미지
- 스토리보드 이미지와 같은 stem의 `.prompt.md`
- `manifest.json`
- `imagegen_requests.jsonl`
- `codex_imagegen.todo.md`

사용자가 mock/dry-run을 명시하지 않았다면 `.png`는 built-in `image_gen`으로 생성한 실제 이미지여야 한다. 텍스트 파일만 만들고 멈추면 완료가 아니다.

## STEP 0 — 입력 수집

사용자 입력에서 아래 항목을 추출한다. 명시되지 않은 항목은 스킬 실행자가 장르와 톤에 맞게 보완하되, 사용자 확인을 기다리지 않는다.

| 항목 | 추출 방법 | 기본값 |
|------|----------|--------|
| 드라마 제목 | 직접 명시 | 장르 + 핵심 정서 조합 |
| 장르 | 키워드 추출 | 청춘 로맨스 |
| 배경 | 장소/시대 언급 | 현대 한국 고등학교 |
| 캐릭터 | 이름/역할/외형 | 주연 2명 + 필요한 조연 |
| 원하는 에피소드 | 번호/제목/장면 언급 | EP.01 |
| 15초 장면 목표 | 대사/갈등/감정 언급 | 첫 충돌 |
| 전체 톤 | 분위기 키워드 | K-드라마 시네마틱 |

## STEP 1 — 캐릭터 시트 생성

스토리보드보다 먼저 캐릭터별 캐릭터 시트를 만든다.

캐릭터 시트는 캐릭터 1명당 1장이다. 각 시트는 같은 캐릭터가 여러 스토리보드에서 일관되게 보이도록 아래 정보를 포함해야 한다.

- 이름
- 역할
- 나이대
- 얼굴 특징
- 헤어스타일
- 의상
- 체형/실루엣
- 대표 표정 3개
- 대표 포즈 3개
- 캐릭터 고유 소품 또는 디테일

### 캐릭터 시트 이미지 프롬프트

```text
Use case: illustration-story
Asset type: character sheet for drama storyboard consistency
Primary request: Create a clean character sheet for [CHARACTER_NAME].
Subject: [full character description]
Layout: one 16:9 character reference sheet with full-body front view, side view, three-quarter view, three facial expressions, and three hand/body pose references.
Style/medium: photorealistic Korean drama pre-production character sheet, clean studio lighting.
Composition/framing: clear separated views on a neutral background, consistent face, consistent hair, consistent outfit.
Text (verbatim): none
Constraints: no watermark, no logo, no UI text, no extra characters.
Avoid: inconsistent face, different outfits, distorted hands, duplicated bodies, unreadable labels.
```

## STEP 2 — 에피소드 15초 장면 설계

사용자가 원하는 에피소드를 선택하고, 그 에피소드에서 영상화할 15초 구간을 정한다.

15초는 6개의 패널로 나눈다. 각 패널은 약 2.5초의 장면이다.

```text
PANEL 1 (00:00-00:02.5): 상황 설정
PANEL 2 (00:02.5-00:05.0): 첫 행동
PANEL 3 (00:05.0-00:07.5): 반응/오해
PANEL 4 (00:07.5-00:10.0): 감정 상승
PANEL 5 (00:10.0-00:12.5): 핵심 대사
PANEL 6 (00:12.5-00:15.0): 여운/다음 장면 훅
```

각 패널에는 아래 항목을 넣는다.

- 패널 번호와 타임코드
- 등장 캐릭터
- 캐릭터 시트 참조 대상
- 행동
- 표정
- 카메라 구도
- 배경
- 대사 또는 자막

## STEP 3 — 16:9 6컷 스토리보드 이미지 생성

스토리보드는 한 장의 16:9 이미지 안에 6개의 패널을 포함한다. 기본 레이아웃은 3열 x 2행이다.

스토리보드 이미지 생성 전에 해당 에피소드에 등장하는 캐릭터 시트 이미지를 먼저 확인한다. Codex App에서는 스토리보드 생성 직전에 `view_image`로 캐릭터 시트 이미지를 대화 컨텍스트에 올린 뒤 built-in `image_gen`을 호출한다.

### 스토리보드 이미지 프롬프트

```text
Use case: illustration-story
Asset type: 16:9 six-panel drama storyboard image
Primary request: Create one 16:9 storyboard image containing exactly six detailed panels for a 15-second scene from [EPISODE_TITLE].
Reference character sheets: [CHARACTER_SHEET_PATHS]
Characters appearing: [CHARACTER_NAMES]
Scene/backdrop: [LOCATION, TIME, WEATHER, LIGHTING]
Storyboard layout: 3 columns x 2 rows, six clearly separated panels, left-to-right top row then left-to-right bottom row.
Panel details:
1. [00:00-00:02.5] [action, camera, expression, dialogue]
2. [00:02.5-00:05.0] [action, camera, expression, dialogue]
3. [00:05.0-00:07.5] [action, camera, expression, dialogue]
4. [00:07.5-00:10.0] [action, camera, expression, dialogue]
5. [00:10.0-00:12.5] [action, camera, expression, dialogue]
6. [00:12.5-00:15.0] [action, camera, expression, dialogue]
Style/medium: cinematic Korean drama storyboard, photorealistic keyframes, production-ready.
Composition/framing: one 16:9 image, six panels visible, consistent character faces and outfits across all panels.
Text (verbatim): include short Korean dialogue captions inside each relevant panel.
Constraints: use the character sheets as identity references; keep faces, hair, outfit, and body proportions consistent; no watermark; no logo.
Avoid: changed faces, changed outfits, extra characters, missing panels, merged panels, unreadable dialogue, distorted hands.
```

## STEP 4 — 패키지 생성 스크립트

`scripts/drama_image_package.py`는 이미지 생성기가 아니라 패키지 생성기다. 이 스크립트는 캐릭터 시트 프롬프트, 스토리보드 프롬프트, manifest, imagegen 요청 목록, TODO 파일, 검증용 mock PNG를 만든다.

대표 명령:

```bash
python3 scripts/drama_image_package.py package \
  --input scenario.json \
  --episode 1 \
  --out output/drama-sequence/my-drama \
  --mock-images
```

샘플 smoke:

```bash
python3 scripts/drama_image_package.py package \
  --sample \
  --episode 1 \
  --out tmp/drama-storyboard-smoke \
  --mock-images \
  --force
```

### 산출물 구조

```text
output/drama-sequence/<slug>/
  manifest.json
  imagegen_requests.jsonl
  codex_imagegen.todo.md
  character_sheets/
    yunseo-character-sheet.prompt.md
    yunseo-character-sheet.png
    dohyun-character-sheet.prompt.md
    dohyun-character-sheet.png
  storyboards/
    ep01-storyboard.prompt.md
    ep01-storyboard.png
```

## STEP 5 — built-in image_gen 실행 순서

실제 이미지 요청에서는 아래 순서를 지킨다.

1. `imagegen_requests.jsonl`에서 `type: "character_sheet"` 요청을 먼저 실행한다.
2. 각 캐릭터 시트 프롬프트를 built-in `image_gen` tool로 생성한다.
3. 생성된 이미지를 각 `targetImagePath`로 복사한다.
4. 스토리보드 요청 실행 전, 해당 스토리보드의 `characterSheetRefs` 이미지를 `view_image`로 확인해 대화 컨텍스트에 올린다.
5. `type: "storyboard"` 요청의 프롬프트를 built-in `image_gen` tool로 생성한다.
6. 생성된 스토리보드 이미지를 같은 stem의 `targetImagePath`로 복사한다.
7. `manifest.json`의 모든 `imagePath`가 실제 파일인지 확인한다.

Codex App이 아닌 환경, 또는 현재 표면에 built-in `image_gen` tool이 없으면 실제 이미지 생성은 불가능하다. 이 경우 텍스트만 생성했다고 완료 처리하지 말고 이미지 생성 미완료를 명시한다.

## 완료 체크리스트

- [ ] 출연 캐릭터 수에 맞는 캐릭터 시트 프롬프트가 있다.
- [ ] 사용자가 mock/dry-run을 요청하지 않았다면 캐릭터 시트 `.png`가 built-in `image_gen`으로 생성되어 있다.
- [ ] 사용자가 요청한 에피소드의 6컷 스토리보드 프롬프트가 있다.
- [ ] 스토리보드 프롬프트가 해당 캐릭터 시트 경로를 참조한다.
- [ ] 사용자가 mock/dry-run을 요청하지 않았다면 스토리보드 `.png`가 built-in `image_gen`으로 생성되어 있다.
- [ ] 각 `.prompt.md`와 `.png`가 같은 stem을 사용한다.
- [ ] `manifest.json`, `imagegen_requests.jsonl`, `codex_imagegen.todo.md`가 있다.
- [ ] `python3 -m unittest discover -s tests`가 통과한다.

## 확장 레퍼런스

- `references/genre-presets.md` — 장르별 클리셰 회피 & 차별화 포인트
- `references/character-archetypes.md` — 장르별 캐릭터 원형 & 외형 묘사 뱅크
- `references/camera-masterclass.md` — 카메라 워킹 심화
- `references/dialogue-patterns.md` — K-드라마 대사 패턴

# Drama Sequence Codex Skill

K-드라마 숏폼 제작을 위해 사용자의 아이디어에 집중해 견고한 스토리 설계안을 먼저 잡고, 그 설계에서 출연 캐릭터별 캐릭터 시트를 만든 뒤, 원하는 시나리오를 확정하고, 해당 시나리오 순서대로 한 장의 16:9 6컷 스토리보드 이미지를 생성하는 Codex 전용 스킬입니다.

제작 및 배포 크레딧: **여승호(우주먼지)**

## 빠른 설치

macOS / Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/NewTurn2017/drama-sequence/main/install.sh | bash
```

Windows PowerShell:

```powershell
irm https://raw.githubusercontent.com/NewTurn2017/drama-sequence/main/install.ps1 | iex
```

설치 위치:

- macOS / Linux: `~/.codex/skills/drama-sequence`
- Windows: `%USERPROFILE%\.codex\skills\drama-sequence`

## clone 후 설치

```bash
git clone https://github.com/NewTurn2017/drama-sequence.git
cd drama-sequence
bash install.sh
python3 -m unittest discover -s tests
```

Windows:

```powershell
git clone https://github.com/NewTurn2017/drama-sequence.git
cd drama-sequence
powershell -ExecutionPolicy Bypass -File .\install.ps1
py -m unittest discover -s tests
```

## 사용 방식

Codex에서 드라마 기획을 요청할 때 이 스킬이 활성화되도록 말합니다.

예:

```text
drama-sequence 스킬로 학원 로맨스 숏드라마 EP.01의 캐릭터 시트와 15초 6컷 스토리보드 이미지를 만들어줘.
```

실행 순서:

```text
스토리 설계안 작성
-> 캐릭터 관계/욕망/결핍 확정
-> 캐릭터 시트 생성
-> 원하는 시나리오 확정
-> 15초 장면을 6패널로 설계
-> 캐릭터 시트를 참조해 확정된 시나리오 순서대로 스토리보드 이미지 생성
```

중요: 에이전트가 `scenario.json`, manifest, 이미지 프롬프트 파일부터 만들고 있다면 잘못된 흐름입니다. 먼저 로그라인, 장르/톤, 배경, 캐릭터 관계, 에피소드 목표, 15초 장면 요약을 포함한 스토리 설계안이 나와야 합니다. 이어서 캐릭터 시트와 원하는 시나리오 확정안이 준비된 뒤에 스토리보드를 순차 생성해야 합니다.

이미지 기반 영상 준비 패키지 생성:

```bash
python3 scripts/drama_image_package.py package \
  --sample \
  --episode 1 \
  --out output/drama-sequence/smoke \
  --mock-images \
  --force
```

산출물 구조:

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

각 이미지와 프롬프트는 같은 파일명 stem으로 저장됩니다.

```text
yunseo-character-sheet.prompt.md
yunseo-character-sheet.png
ep01-storyboard.prompt.md
ep01-storyboard.png
```

중요: `scripts/drama_image_package.py`는 실제 AI 이미지를 생성하지 않습니다. 또한 이 스크립트는 스토리 작가가 아닙니다. 스토리 설계안과 시나리오 확정안이 끝난 뒤, 그 설계를 구조화한 scenario 입력을 포장하는 패키지 생성기입니다.

실제 최종 이미지는 활성 Codex 에이전트가 `imagegen_requests.jsonl` 또는 `codex_imagegen.todo.md`의 요청을 순서대로 처리해야 합니다. 먼저 `type: "character_sheet"` 요청을 built-in `image_gen` tool로 생성하고, 스토리보드 요청 전에는 `characterSheetRefs`의 캐릭터 시트 이미지를 `view_image`로 확인한 뒤 `type: "storyboard"` 요청을 built-in `image_gen` tool로 생성해야 합니다.

사용자가 mock/dry-run을 요청하지 않았는데 텍스트 파일만 생성되면 완료가 아닙니다. Codex App이 아닌 표면이거나 현재 에이전트에게 built-in `image_gen` tool이 없으면 실제 이미지 생성은 불가능하므로 이미지 생성 미완료를 명시해야 합니다.

## AI 설치 프롬프트

AI 에이전트에게 설치를 맡길 때는 [AI_INSTALL_PROMPT.md](AI_INSTALL_PROMPT.md)를 그대로 전달하세요.

## 포함 파일

- `SKILL.md`: Codex 스킬 본문
- `references/`: 장르, 캐릭터, 대사, 카메라 레퍼런스
- `scripts/drama_image_package.py`: 캐릭터 시트/스토리보드 프롬프트 및 이미지 패키지 생성기
- `tests/`: 설치 후 검증 테스트
- `output/drama-sequence/smoke/`: 오프라인 mock 이미지로 검증한 샘플 패키지

## 검증

```bash
python3 -m unittest discover -s tests
python3 -m py_compile scripts/drama_image_package.py tests/test_drama_image_package.py
```

## 요구 사항

- Python 3.10 이상 권장
- Codex built-in `image_gen` tool은 실제 이미지 생성 시 필수
- `OPENAI_API_KEY`는 기본 설치와 mock 검증에는 필요하지 않음

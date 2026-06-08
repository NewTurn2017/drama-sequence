# Drama Sequence Codex Skill

K-드라마 시나리오를 8화 구조, Seedance 2.0 15초 3컷 프롬프트, 대사 타임코드, 씬별 이미지 패키지까지 정리하는 Codex 전용 스킬입니다.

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
drama-sequence 스킬로 학원 로맨스 숏드라마 8화 구성과 씬별 이미지 패키지까지 만들어줘.
```

이미지 기반 영상 준비 패키지 생성:

```bash
python3 scripts/drama_image_package.py package \
  --sample \
  --scene-limit 2 \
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
  ep01/
    ep01-main-scene.prompt.md
    ep01-main-scene.png
```

각 씬은 같은 파일명 stem으로 저장됩니다.

```text
ep01-main-scene.prompt.md
ep01-main-scene.png
```

중요: `scripts/drama_image_package.py`는 실제 AI 이미지를 생성하지 않습니다. 이 스크립트는 프롬프트 파일, manifest, `imagegen_requests.jsonl`, `codex_imagegen.todo.md`, 검증용 mock PNG를 만드는 패키지 생성기입니다.

실제 최종 이미지는 활성 Codex 에이전트가 `imagegen_requests.jsonl` 또는 `codex_imagegen.todo.md`의 각 프롬프트를 Codex built-in `image_gen` tool로 생성한 뒤 같은 `targetImagePath`에 복사해야 합니다. 사용자가 mock/dry-run을 요청하지 않았는데 텍스트 파일만 생성되면 완료가 아닙니다.

Codex App이 아닌 표면이거나 현재 에이전트에게 built-in `image_gen` tool이 없으면 실제 이미지 생성은 불가능합니다. 이 경우 에이전트는 이미지 생성 미완료를 명시해야 합니다.

## AI 설치 프롬프트

AI 에이전트에게 설치를 맡길 때는 [AI_INSTALL_PROMPT.md](AI_INSTALL_PROMPT.md)를 그대로 전달하세요.

## 포함 파일

- `SKILL.md`: Codex 스킬 본문
- `references/`: 장르, 캐릭터, 대사, 카메라 레퍼런스
- `scripts/drama_image_package.py`: 씬별 프롬프트/이미지 패키지 생성기
- `tests/`: 설치 후 검증 테스트
- `output/drama-sequence/smoke/`: 실제 이미지 생성까지 확인한 샘플 패키지

## 검증

```bash
python3 -m unittest discover -s tests
python3 -m py_compile scripts/drama_image_package.py tests/test_drama_image_package.py
```

## 요구 사항

- Python 3.10 이상 권장
- Codex built-in `image_gen` tool은 실제 이미지 생성 시 필수
- `OPENAI_API_KEY`는 기본 설치와 mock 검증에는 필요하지 않음

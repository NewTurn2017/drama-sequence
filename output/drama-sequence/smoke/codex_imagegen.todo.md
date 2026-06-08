# Codex Imagegen TODO

Run requests in order: character sheets first, storyboards second.
For storyboard requests, inspect the listed character sheet images with `view_image` before calling built-in `image_gen`.
After each generation, copy or move the selected PNG into `targetImagePath`.
Do not leave project-bound images only under `$CODEX_HOME/generated_images`.

## yunseo-character-sheet (character_sheet)

- Prompt file: `character_sheets/yunseo-character-sheet.prompt.md`
- Target image: `character_sheets/yunseo-character-sheet.png`

```text
Use case: illustration-story
Asset type: character sheet for drama storyboard consistency
Primary request: Create a clean character sheet for 윤서.
Subject: 윤서, role: 주인공. Korean high school girl, shoulder-length wavy black hair with wispy bangs, school uniform - white blouse with navy ribbon, navy pleated skirt, white knee socks, black mary jane shoes. Round bright eyes, slight flush on cheeks, guarded but expressive.
Signature detail: navy ribbon tied slightly off-center
Layout: one 16:9 character reference sheet with full-body front view, side view, three-quarter view, three facial expressions, and three hand/body pose references.
Style/medium: photorealistic Korean drama pre-production character sheet, clean studio lighting.
Composition/framing: clear separated views on a neutral background, consistent face, consistent hair, consistent outfit.
Text (verbatim): none
Constraints: no watermark, no logo, no UI text, no extra characters.
Avoid: inconsistent face, different outfits, distorted hands, duplicated bodies, unreadable labels.
```

## dohyun-character-sheet (character_sheet)

- Prompt file: `character_sheets/dohyun-character-sheet.prompt.md`
- Target image: `character_sheets/dohyun-character-sheet.png`

```text
Use case: illustration-story
Asset type: character sheet for drama storyboard consistency
Primary request: Create a clean character sheet for 도현.
Subject: 도현, role: 주인공. Korean high school boy, slightly tousled brown-black hair, school uniform worn casually - blazer open, collar loosened. Athletic build, easy smile that does not always reach his eyes.
Signature detail: loosened collar and dark school blazer
Layout: one 16:9 character reference sheet with full-body front view, side view, three-quarter view, three facial expressions, and three hand/body pose references.
Style/medium: photorealistic Korean drama pre-production character sheet, clean studio lighting.
Composition/framing: clear separated views on a neutral background, consistent face, consistent hair, consistent outfit.
Text (verbatim): none
Constraints: no watermark, no logo, no UI text, no extra characters.
Avoid: inconsistent face, different outfits, distorted hands, duplicated bodies, unreadable labels.
```

## ep01-storyboard (storyboard)

- Prompt file: `storyboards/ep01-storyboard.prompt.md`
- Target image: `storyboards/ep01-storyboard.png`
- Character sheet refs:
  - `character_sheets/yunseo-character-sheet.png`
  - `character_sheets/dohyun-character-sheet.png`

```text
Use case: illustration-story
Asset type: 16:9 six-panel drama storyboard image
Primary request: Create one 16:9 storyboard image containing exactly six detailed panels for a 15-second scene from EP.01 - 복도에서의 첫 충돌.
Drama: 비 오는 복도
Scene title: 비 오는 복도에서 멈춰 선 두 사람
Reference character sheets: character_sheets/yunseo-character-sheet.png, character_sheets/dohyun-character-sheet.png
Characters appearing: 윤서, 도현
Character identity lock: 윤서: Korean high school girl, shoulder-length wavy black hair with wispy bangs, school uniform - white blouse with navy ribbon, navy pleated skirt, white knee socks, black mary jane shoes. Round bright eyes, slight flush on cheeks, guarded but expressive. / 도현: Korean high school boy, slightly tousled brown-black hair, school uniform worn casually - blazer open, collar loosened. Athletic build, easy smile that does not always reach his eyes.
Scene/backdrop: Korean high school hallway, rainy afternoon, fluorescent lights and wet window reflections
Storyboard layout: 3 columns x 2 rows, six clearly separated panels, left-to-right top row then left-to-right bottom row.
Panel details:
1. [00:00-00:02.5] Action: 윤서가 비에 젖은 창가 복도를 빠르게 걷다가 도현과 마주친다. / Camera: wide hallway establishing shot / Expression: 윤서는 당황, 도현은 무심한 표정 / Dialogue caption: 윤서: "비켜."
2. [00:02.5-00:05.0] Action: 도현이 한 발도 물러서지 않고 윤서의 시선을 붙잡는다. / Camera: medium two-shot, slight handheld tension / Expression: 도현은 차분하지만 도발적, 윤서는 눈을 가늘게 뜬다 / Dialogue caption: 도현: "싫어."
3. [00:05.0-00:07.5] Action: 빗방울이 유리창을 타고 흐르고 둘 사이의 거리가 좁아진다. / Camera: over-the-shoulder shot from Yunseo to Dohyun / Expression: 둘 다 먼저 피하지 않는다 / Dialogue caption: (침묵)
4. [00:07.5-00:10.0] Action: 윤서가 가방 끈을 움켜쥐며 옆으로 지나가려 한다. / Camera: close-up on Yunseo's hand gripping the strap / Expression: 분노를 참는 입술 / Dialogue caption: 윤서: "왜 자꾸."
5. [00:10.0-00:12.5] Action: 도현이 한순간 진짜 표정을 보였다가 다시 숨긴다. / Camera: ECU on Dohyun's eyes / Expression: 미묘한 흔들림 / Dialogue caption: 도현: "몰라서 물어?"
6. [00:12.5-00:15.0] Action: 둘이 반대 방향으로 지나가지만 동시에 뒤돌아본다. / Camera: wide reflective window shot / Expression: 오해와 호기심이 동시에 남는다 / Dialogue caption: (빗소리만 남음)
Style/medium: cinematic Korean drama storyboard, photorealistic keyframes, production-ready.
Composition/framing: one 16:9 image, six panels visible, consistent character faces and outfits across all panels.
Text (verbatim): include short Korean dialogue captions inside each relevant panel.
Constraints: use the character sheets as identity references; keep faces, hair, outfit, and body proportions consistent; no watermark; no logo.
Avoid: changed faces, changed outfits, extra characters, missing panels, merged panels, unreadable dialogue, distorted hands.
```

# 카메라 워킹 심화 레퍼런스

## AI 영상에서 카메라 무빙의 원칙

**감정이 카메라를 결정한다.**
카메라 기술을 먼저 고르지 말 것.
감정 → 상황 → 카메라 순서로 설계한다.

---

## 핵심 카메라 기법 & 프롬프트 적용

### 1. Slow Push-in (슬로 푸시인)
**감정**: 설렘, 긴장, 인식의 변화
**시각 효과**: 관객이 캐릭터에게 끌려가는 느낌
**프롬프트 표현**:
```
Slow cinematic push-in from medium shot to close-up on [CHARACTER]'s face.
Camera moves imperceptibly at first, then settles into ECU.
```

### 2. Dolly Zoom / Vertigo Effect
**감정**: 충격, 공포, 세계관 붕괴
**시각 효과**: 배경이 달라지고 인물만 고정되는 왜곡감
**프롬프트 표현**:
```
Subtle dolly zoom — foreground stays fixed as background 
slightly expands/contracts. Disorienting, dreamlike quality.
```

### 3. Over-the-Shoulder (OTS)
**감정**: 긴장된 대화, 권력 관계, 비밀 공유
**시각 효과**: 관객이 한 인물의 시점에서 다른 인물을 바라봄
**프롬프트 표현**:
```
Over-the-shoulder shot — camera placed behind [CHARACTER A], 
shoulder and hair in soft foreground bokeh, 
[CHARACTER B]'s face sharp in mid-ground.
```

### 4. Handheld (핸드헬드)
**감정**: 혼란, 감정 폭발, 추격, 즉흥적 에너지
**시각 효과**: 불안정한 떨림이 현실감과 긴박감 부여
**프롬프트 표현**:
```
Handheld camera with subtle organic tremor — 
not shaky, just alive. Documentary intimacy.
```

### 5. Crane Pull-back / Wide Reveal
**감정**: 여운, 외로움, 감정 정리, 결말
**시각 효과**: 인물이 공간 속으로 작아지며 감정이 승화
**프롬프트 표현**:
```
Camera slowly pulls back and rises — 
[CHARACTER] becomes small against [LOCATION].
Wide establishing. Empty space around them.
```

### 6. POV (Point of View)
**감정**: 몰입, 스포츠 액션, 추격, 탐색
**시각 효과**: 관객이 캐릭터가 되는 경험
**프롬프트 표현**:
```
First-person POV — camera becomes [CHARACTER]'s eyes.
[ACTION] seen from their direct perspective.
Subtle motion blur at edges.
```

### 7. Snorricam (스노리캠)
**감정**: 심리적 압박, 내면 집중, 트라우마 회상
**시각 효과**: 인물은 고정, 배경이 움직임 — 압도당하는 느낌
**프롬프트 표현**:
```
Body-mounted perspective — [CHARACTER]'s face and upper body centered 
and stable as the world moves chaotically behind them.
Intense psychological intimacy.
```

### 8. Top Down (탑다운 부감)
**감정**: 신의 시점, 무력감, 운명, 아이러니
**시각 효과**: 인물이 구조 속 하나의 점으로 보임
**프롬프트 표현**:
```
Direct overhead top-down shot — 
[CHARACTER] seen from directly above, 
[LOCATION] as flat geometry around them.
```

### 9. Extreme Close-Up (ECU)
**감정**: 감정 절정, 디테일 강조, 내면 폭로
**시각 효과**: 눈, 손, 입술 하나가 화면을 채움
**프롬프트 표현**:
```
ECU on [눈/손/입술/소품] — 
fills the entire frame.
Shallow depth of field, everything else dissolved into bokeh.
```

---

## 6패널 15초 카메라 시퀀스 공식

**공식 A — 감정 점층 (가장 기본)**
```
PANEL 1: Wide establishing shot (상황 설정)
PANEL 2: Medium action shot (첫 행동)
PANEL 3: OTS or reaction shot (반응/오해)
PANEL 4: Close-up or handheld two-shot (감정 상승)
PANEL 5: ECU on face, hand, or prop (핵심 대사)
PANEL 6: Wide pull-back or reflective frame (여운/훅)
```

**공식 B — 충돌 시퀀스**
```
PANEL 1: Wide two-shot (두 인물 같은 프레임)
PANEL 2: Push-in on the first provocation
PANEL 3: Reverse OTS reaction
PANEL 4: Handheld crossed close-ups
PANEL 5: ECU 얼굴 하나 + 짧은 핵심 대사
PANEL 6: 고정 샷 + 긴 침묵
```

**공식 C — 스포츠/액션**
```
PANEL 1: Wide action shot (상황 설정)
PANEL 2: POV movement frame (몰입)
PANEL 3: Slow-motion close-up (위험/기대)
PANEL 4: Reaction shot ECU (감정 상승)
PANEL 5: Impact or choice frame (결과)
PANEL 6: Wide reveal (여운/다음 훅)
```

**공식 D — 로맨틱 설렘**
```
PANEL 1: 슬로 푸시인 (한 명이 다른 한 명을 발견)
PANEL 2: OTS 시선 교환
PANEL 3: 역 OTS 반전
PANEL 4: 손/소품/거리감 클로즈업
PANEL 5: 두 인물 같은 프레임 + 짧은 핵심 대사
PANEL 6: Crane pull-back 또는 창 반사 프레임 (결말 여운)
```

---

## 조명 & 컬러 그레이드 가이드

### ARRI Alexa 기본 톤 (모든 씬 기본값)
```
Cinematic 2.35:1 anamorphic. 35mm film grain texture.
Korean drama color grade — desaturated teal in shadows,
warm amber in highlights. Skin tones preserved naturally.
ARRI Alexa digital cinema tone.
```

### 감정별 컬러 변주
| 감정 | 컬러 조정 |
|------|---------|
| 설렘/행복 | Amber 강화, teal 약화 |
| 갈등/불안 | Teal 강화, amber 약화 |
| 클라이맥스 | 대비 최대화 (밝은 amber + 깊은 teal) |
| 이별/슬픔 | 전체 채도 30% 하락, 청회색 기조 |
| 판타지/비현실 | 블루-퍼플 오버레이, 엣지 소프트 글로우 |

### 시간대별 조명 프리셋
```
새벽 (5~7시): Cold blue-grey diffused light, long shadows
오전 (9~12시): Neutral daylight, clean shadows
오후 (2~5시): Warm directional light, slight dust particles
황혼 (6~7시): Deep amber backlight, silhouette-ready
야간 실내: Sodium lamp warmth or fluorescent cold blue
야간 외부: City neon + moonlight, high contrast
```

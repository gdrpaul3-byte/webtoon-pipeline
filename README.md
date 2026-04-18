# Webtoon Pipeline — 시나리오 → 콘티 → 세로 스크롤 웹툰

짧은 시나리오를 입력으로 받아 **솔로 레벨링 스타일의 7컷 세로 스크롤 웹툰**을 자동 생성하는 파이프라인입니다. nano-banana(Gemini 2.5 Flash Image) 모델을 fal.ai 경유로 호출하며, 말풍선·한글 텍스트는 Pillow로 합성합니다.

데모 결과물: `output/final_webtoon.png` (900 × 6716px, 세로 1장)

---

## 1. 전체 구조

```
입력  : story/scenario.md          (사람이 작성)
        story/storyboard.json       (사람이 작성, 패널별 샷/대사 명세)
        prompts/style_guide.txt     (아트 스타일 디스크립터)
        prompts/character_sheet.txt (주인공 외형 스펙)

처리  : 1. 앵커 생성 — character_sheet.png + style_reference.png (1회)
        2. 패널 생성 — 앵커 + 이전 패널을 레퍼런스로 7컷 이미지 생성
        3. 말풍선 합성 — Pillow로 한글 말풍선/시스템창/SFX 오버레이
        4. 세로 조립 — 24px 거터로 7컷을 하나의 세로 이미지로 결합

출력  : output/anchors/             character_sheet.png, style_reference.png
        output/panels/              panel_01.png … panel_07.png  (말풍선 없음)
        output/composed/            panel_01_final.png … panel_07_final.png
        output/final_webtoon.png    최종 세로 1장 PNG
        output/final_webtoon.webp   동일, WebP 최적화
        output/run_log.jsonl        API 호출 로그
```

---

## 2. 사전 준비

### 2.1. 요구 환경
- **Python 3.11+** (테스트: Python 3.13)
- **OS**: Windows / macOS / Linux 모두 가능
- **fal.ai API 키**: https://fal.ai/dashboard 에서 발급
- (선택) Google AI Studio 키도 있으면 `.env`에 함께 두지만 현재 파이프라인은 fal.ai만 사용

> **Google Gemini API 직접 호출로 전환하고 싶다면?** nano-banana는 Google AI Studio의 **유료 티어**에서만 사용 가능합니다 (무료 티어는 `limit: 0`). Google Cloud Console에서 결제 설정 후 `src/nanobanana.py`를 `google-genai` 기반으로 재작성하면 됩니다. 지금은 fal.ai 경유가 훨씬 간단합니다.

### 2.2. 예상 비용
1회 데모 실행 기준 **약 $0.55 ~ $1.00**
- nano-banana 호출 11건 × 약 $0.04~$0.08
- 재생성 버퍼 포함
- 실측값은 `output/run_log.jsonl`과 fal.ai 대시보드에서 확인

---

## 3. 제로부터 재현하기

### 3.1. 저장소 클론 또는 파일 준비
```bash
git clone <this-repo>   # 또는 파일 복사
cd webtoon_project
```

### 3.2. `.env` 생성
프로젝트 루트에 `.env` 파일을 만들고 API 키를 붙여넣기 (따옴표 없이):
```env
# API 키를 여기에 = 뒤에 붙여넣기 (따옴표 없이)
# 이 파일은 .gitignore에 등록되어 외부 유출 안됨

GEMINI_API_KEY=YOUR_GOOGLE_AI_STUDIO_KEY_HERE
FAL_KEY=YOUR_FAL_AI_KEY_HERE
```
- `FAL_KEY`만 있으면 현재 파이프라인은 동작합니다.
- `GEMINI_API_KEY`는 향후 Google 직접 호출 전환용으로 자리만 남겨둡니다.

### 3.3. Python 의존성 설치
```bash
pip install -r requirements.txt
```
설치되는 패키지:
- `fal-client` — fal.ai 호출
- `python-dotenv` — `.env` 로드
- `Pillow` — 이미지 합성

### 3.4. 한글 폰트 다운로드
`assets/fonts/NotoSansKR-Bold.otf`가 커밋되어 있지 않다면 다운로드:
```bash
mkdir -p assets/fonts
curl -fsSL -o assets/fonts/NotoSansKR-Bold.otf \
  https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/Korean/NotoSansCJKkr-Bold.otf
```

### 3.5. 전체 파이프라인 실행
Windows에서는 한글 경로 출력을 위해 `PYTHONIOENCODING=utf-8` 권장:
```bash
# Windows
set PYTHONIOENCODING=utf-8

# macOS / Linux
export PYTHONIOENCODING=utf-8
```

```bash
python -m src.run all
```
또는 단계별로 실행:
```bash
python -m src.run anchors   # character_sheet + style_reference (1회)
python -m src.run panels    # 7컷 이미지
python -m src.run compose   # 말풍선 + 세로 조립
```

실행이 끝나면 `output/final_webtoon.png`를 브라우저로 열어 확인.

---

## 4. 디렉토리 구조

```
webtoon_project/
├── .env                            # API 키 (gitignore됨)
├── .gitignore
├── README.md                       # 이 문서
├── requirements.txt
│
├── docs/superpowers/specs/
│   └── 2026-04-18-webtoon-pipeline-design.md   # 설계 문서
│
├── story/
│   ├── scenario.md                 # 시나리오 (사람이 읽는 버전)
│   └── storyboard.json             # 콘티 (기계가 읽는 버전)
│
├── prompts/
│   ├── style_guide.txt             # 아트 스타일 디스크립터
│   └── character_sheet.txt         # 주인공 외형 스펙
│
├── src/
│   ├── config.py                   # .env 로드, 경로/상수
│   ├── nanobanana.py               # fal.ai nano-banana 래퍼
│   ├── anchor.py                   # character_sheet + style_reference 생성
│   ├── panels.py                   # 패널 이미지 생성
│   ├── compose.py                  # 말풍선 합성 + 세로 조립
│   └── run.py                      # CLI 엔트리포인트
│
├── assets/fonts/
│   └── NotoSansKR-Bold.otf         # 한글 폰트
│
└── output/                         # 전부 gitignore됨
    ├── anchors/
    ├── panels/
    ├── composed/
    ├── final_webtoon.png
    ├── final_webtoon.webp
    └── run_log.jsonl
```

---

## 5. 세부 수정 가이드

각 단계를 독립 실행하도록 설계되어 있어, 수정하고 싶은 범위만 재생성하면 됩니다.

### 5.1. 시나리오 / 스토리를 바꾸고 싶다

**(A) 대사·컷 수만 변경**
1. `story/storyboard.json`의 `panels` 배열 편집:
   - `subject`, `pose`, `setting`, `mood` — 이미지 내용
   - `dialog` — 말풍선 배열 (타입: `speech`, `thought`, `system`, `narration`)
   - `sfx` — 효과음 텍스트
   - `size` — 해당 컷의 목표 비율 (실제 생성물은 가까운 비율로 나옴)
2. 재실행:
   ```bash
   python -m src.run panels --only 3,5 --force    # 3, 5번 컷만 재생성
   python -m src.run compose                      # 말풍선 다시 합성
   ```

**(B) 전혀 새로운 스토리**
1. `story/scenario.md` 재작성 (사람용 설명, 선택)
2. `story/storyboard.json` 완전 재작성 — 스키마는 아래 §6 참고
3. `python -m src.run panels --force && python -m src.run compose`

### 5.2. 그림체를 바꾸고 싶다
`prompts/style_guide.txt` 편집:
- **더 밝고 귀엽게**: `dark urban fantasy` → `bright shonen manga, vibrant colors, cel-shaded`
- **더 사실적으로**: `semi-realistic anatomy` → `photo-realistic rendering`
- **다른 작가 풍**: 직접 지칭은 피하고 특징을 디스크립터로 (예: "flat color blocking, heavy black shadows, minimal gradients" → 만화적 스타일)

변경 후 **앵커를 먼저** 재생성하고 패널도 재생성해야 톤이 맞습니다:
```bash
python -m src.run anchors --force
python -m src.run panels --force
python -m src.run compose
```

### 5.3. 주인공을 바꾸고 싶다
`prompts/character_sheet.txt` 편집 (성별/나이/머리/의상/무기 전부 변경 가능).
이후 앵커 + 패널 모두 재생성:
```bash
python -m src.run anchors --force
python -m src.run panels --force
python -m src.run compose
```

### 5.4. 특정 컷만 마음에 안 든다
가장 자주 쓰는 경로:
```bash
python -m src.run panels --only 3 --force
python -m src.run compose --only 3
```
- `--only`는 콤마 구분 복수 지정 가능: `--only 2,4,6`
- `--force` 없이 `--only`만 주면 기존 이미지가 있으면 스킵됩니다.

### 5.5. 말풍선만 수정 (이미지는 유지)
`story/storyboard.json`의 `dialog`/`sfx`만 변경 후:
```bash
python -m src.run compose
```
이미지 재생성 없이 말풍선만 다시 그립니다 (API 호출 없음, 무료).

### 5.6. 말풍선 스타일 (색·폰트·크기) 수정
`src/compose.py`의 각 렌더 함수:
- `render_speech()` — 일반 대사 (흰 라운디드)
- `render_thought()` — 독백 (연한 구름형)
- `render_system()` — 시스템 창 (푸른 홀로그램)
- `render_narration()` — 나레이션 (상단 검정 배너)
- `render_sfx()` — 효과음 (굵은 흰색 + 검정 스트로크)

각 함수 안에서 `_font(28)` 같은 폰트 크기, 색상 튜플, 박스 두께 등을 조정하면 즉시 반영됩니다. `python -m src.run compose`만 재실행.

### 5.7. 캔버스 폭·거터·배경색 변경
`src/config.py`:
```python
CANVAS_WIDTH = 900       # 웹툰 표준 폭. 720/800/1080 등으로 변경 가능
PANEL_GUTTER = 24        # 컷 사이 간격 (px)
OUTER_MARGIN = 40        # 최상/최하 여백 (px)
BG_COLOR = (10, 10, 10)  # 거터·여백 색 (RGB)
```
변경 후 `python -m src.run compose`.

### 5.8. 캐릭터 일관성이 드리프트한다 (얼굴/의상이 달라진다)
1. `character_sheet.png`을 육안으로 확인 — 마음에 안 들면 `anchors --force`로 재생성. 이 시트가 모든 패널의 기준입니다.
2. 패널 생성 시 **직전 패널**도 레퍼런스로 주입됩니다 (`src/panels.py: previous_panel_path`). 이 체인이 끊기면 일관성이 떨어집니다 — 특정 컷만 `--force`로 재생성할 때는 직전 컷이 이미 저장되어 있어야 합니다.
3. 프롬프트에 "exactly match the reference sheet" 문구를 더 강조하려면 `src/panels.py: build_panel_prompt()` 수정.

### 5.9. 모델을 다른 것으로 바꾸고 싶다
**fal.ai 내 다른 모델 (예: Flux, SDXL)로 교체**:
`src/config.py`:
```python
FAL_NB_TEXT_ROUTE = "fal-ai/flux/dev"
FAL_NB_EDIT_ROUTE = "fal-ai/flux-pro/v1.1-ultra"  # 예시
```
단, 각 모델마다 `arguments` 스키마가 다릅니다. `src/nanobanana.py: generate_image()`의 `arguments` 딕셔너리를 해당 모델 문서에 맞춰 수정 필요.

**Google AI Studio 직접 호출로 전환**:
1. 결제 활성화된 `GEMINI_API_KEY`
2. `pip install google-genai`
3. `src/nanobanana.py`를 `google-genai` 기반으로 재작성 (PIL 이미지를 `contents`에 직접 전달하는 형태 — 초기 시도의 git history 참고)

### 5.10. 컷 수 늘리기 / 줄이기
`story/storyboard.json`의 `panels` 배열 길이만 바꾸면 됩니다. 코드는 반복문이라 자동 대응. 단, 너무 길어지면 API 비용·시간 선형 증가.

---

## 6. storyboard.json 스키마

```json
{
  "title": "스토리 제목",
  "canvas_width": 900,
  "panels": [
    {
      "panel_id": 1,
      "shot": "wide establishing shot | medium | close-up | extreme close-up | low angle | dynamic",
      "camera": "카메라 각도/위치 설명",
      "subject": "이 컷의 주요 피사체와 동작",
      "pose": "주인공의 자세",
      "setting": "배경 묘사",
      "mood": "감정·분위기 태그",
      "dialog": [
        {"type": "speech",    "text": "일반 대사"},
        {"type": "thought",   "text": "내면 독백"},
        {"type": "system",    "text": "[시스템 메시지]"},
        {"type": "narration", "text": "나레이션 (상단 배너)"}
      ],
      "sfx": [
        {"text": "쾅",   "style": "heavy impact"},
        {"text": "쿠웅", "style": "heavy impact"}
      ],
      "size": {"width": 900, "height": 1100}
    }
  ]
}
```

**필드 주의:**
- `panel_id`는 1부터 연속. 파일명이 `panel_{id:02d}.png` 규칙.
- `dialog`의 타입별 렌더링은 §5.6 참고.
- `size.width`는 `canvas_width`와 맞추는 것을 권장 (그래야 조립 시 리사이즈 없이 그대로 쌓임).
- `sfx`의 `style` 필드는 현재 렌더러에서 시각적으로 사용되지 않으며 메모 용도입니다.

---

## 7. 트러블슈팅

### 7.1. `RuntimeError: FAL_KEY missing in .env`
- `.env` 파일이 프로젝트 루트에 있는지 확인
- `FAL_KEY=...` 앞뒤에 따옴표·공백 없는지 확인
- `.env.example`을 복사한 경우 `.env`로 이름 변경 필수

### 7.2. `429 RESOURCE_EXHAUSTED` 또는 `quota exceeded`
- Google AI Studio 무료 티어는 nano-banana를 지원하지 않습니다 → fal.ai 경유가 기본 경로
- fal.ai에서 나온 쿼터 에러라면 대시보드에서 크레딧 확인

### 7.3. `UnicodeEncodeError: 'charmap' codec`
- Windows 터미널 기본 cp1252의 한글 출력 한계
- 해결: `set PYTHONIOENCODING=utf-8` (Windows) 또는 `export PYTHONIOENCODING=utf-8`

### 7.4. 말풍선 글씨가 깨져 보인다 / `□□□`로 나온다
- 폰트 파일이 없거나 경로가 틀림 → `assets/fonts/NotoSansKR-Bold.otf` 존재 확인
- 한자·특수문자(화살표 `→` 등)는 Noto Sans KR이 대부분 커버하지만, 드문 글자는 Noto Sans CJK 풀셋 다운로드 필요

### 7.5. 캐릭터가 컷마다 다르게 나온다
- `character_sheet.png`을 먼저 육안 검수 후 마음에 들 때까지 `anchors --force` 반복
- 프롬프트에 `"MUST match the attached reference sheet exactly"` 강조 강화 (`src/panels.py`)

### 7.6. 생성된 이미지에 영어 텍스트·UI가 박혀 나온다
- `prompts/style_guide.txt` 끝의 `ABSOLUTE RULES` 블록을 더 강하게 (대문자·반복)
- 그래도 남으면 해당 컷만 `--force`로 재생성 (시드가 바뀌며 텍스트 아티팩트 사라지는 경우 많음)

---

## 8. 스택 요약

| 단계 | 도구 | 대체 가능? |
|---|---|---|
| 시나리오 작성 | 사람 + LLM (Claude 등) | 전체 자동화 가능 (LLM으로 storyboard.json까지 생성) |
| 이미지 생성 | fal.ai `nano-banana` (Gemini 2.5 Flash Image) | Flux, SDXL, Imagen 등. `src/nanobanana.py` 교체 |
| 캐릭터 일관성 | nano-banana edit 모드 + 레퍼런스 시트 | LoRA/IP-Adapter (ComfyUI 환경 필요) |
| 말풍선·한글 | Pillow + Noto Sans KR | 수동 합성은 Photoshop/Clip Studio 가능 |
| 세로 조립 | Pillow | 동일 |

---

## 9. 라이선스 / 주의

- `prompts/style_guide.txt`의 스타일 디스크립터는 **특정 작품명을 언급하지 않고** 분위기 특징만 나열합니다. 생성물의 저작권은 fal.ai 서비스 약관에 따릅니다.
- `assets/fonts/NotoSansKR-Bold.otf`는 OFL(Open Font License).
- 생성된 `output/*.png`를 상업 이용하기 전에는 각 API 제공자(fal.ai / Google)의 최신 약관을 반드시 확인하세요.

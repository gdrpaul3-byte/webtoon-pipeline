[4/17/2026 8:35 PM] s kim: 시나리오+콘티만 있으면 한국의 웹툰 형식으로 만화를 그려주는 repo가 있어?
[4/17/2026 8:35 PM] 누렁이: 🔀 delegate_task: "Search for open-source repositories t..."
[4/17/2026 8:37 PM] 누렁이: 결론부터 말하면: 시나리오+콘티 → 웹툰을 풀자동으로 뽑아주는 단일 open-source repo는 아직 없습니다. 아직 연구 중인 영역이에요.

하지만 가장 근접한 프로젝트와 조합 가능한 오픈소스들을 정리해드릴게요:

1. AI Comic Factory (jbilcke-hf/ai-comic-factory) - 가장 가까움
- 시나리오 → 패널 분할 → 이미지 생성(SD) → 말풍선 배치 → comic strip 출력 풀파이프라인
- MIT 라이선스, Hugging Face 데모도 있음
- 단점: 기본이 서양식 가로 패널 레이아웃, 웹툰 세로 스크롤 형식 아님, 한국어 폰트 렌더링 미지원
- fork해서 세로 스트립+한글 폰트로 커스텀하기 좋은 베이스

2. ComfyUI + Manhwa LoRA 워크플로우
- ComfyUI로 SDXL/Flux에 웹툰 스타일 LoRA 적용하면 퀄리티 매우 좋음
- IP-Adapter/InstantID로 캐릭터 일관성 유지 가능
- 단점: 자동 콘티 파싱/말풍선 배선이 없어서 사용자가 직접 노드 조합 필요

3. 학술 프로젝트들 (부분 오픈소스)
- LayoutDiffusion, PanelLayoutGAN: 텍스트→패널 레이아웃 생성
- manga-bubble-detector 계열: 말풍선 감지/생성
- 각각单独로 쓰려면 조립 필요

한국 웹툰 특화 과제들:
- 세로 스크롤 무한 스트림 (대부분 오픈소스는 페이지 단위)
- 한국어 타이포그래피 (음절 쌓임, 줄바꿈, 폰트 크기)
- 패널 간 캐릭터 일관성 (IP-Adapter/LoRA 필수)

추천 조합 파이프라인:
1. 콘티 JSON 파싱 → LLM(Ollama 등)
2. 세로 패널 레이아웃 생성 → AI Comic Factory 로직 수정
3. 이미지 생성 → SDXL/Flux + 웹툰 LoRA
4. 말풍선+한글 텍스트 → Pillow + Noto Sans KR
5. 세로 조립 → PNG/WebP 출력

직접 이 파이프라인 프로토타입을 만들어드릴까요? NVMe 쪽에 scaffold 해드릴 수 있어요.
[4/17/2026 8:37 PM] s kim: 클로드 코드나 코덱스에게 저 리포들을 주고 일을 시켜보면 되는거겠지?
[4/17/2026 8:38 PM] 누렁이: 맞아요, 그게 가장 현실적인 접근입니다.

Claude Code나 Codex에게:
1. jbilcke-hf/ai-comic-factory repo 클론해서 분석하게 하고
2. 세로 웹툰 레이아웃으로 변환 + 한글 말풍선 렌더링 모듈 추가하게 하면
3. 어느 정도 프로토타입이 나오죠

팁:
- 한 번에 다 시키지 말고 단계별로: 레이아웃 엔진 먼저 → 이미지 생성 연동 → 말풍선/한글 렌더링 → 조립
- ComfyUI 워크플로우 API로 연결하면 이미지 퀄리티가 훨씬 좋음 (SD 직접 호출보다)
- 캐릭터 일관성은 IP-Adapter나 LoRA 설정이 핵심인데, 이 부분은 에이전트가 혼자 다 하기 어려울 수 있어서 사용자가 LoRA 찾아서 넣어줘야 할 수도 있음

지금 바로 Codex로 scaffold 시켜볼까요? NVMe에 프로젝트 구조 잡고 AI Comic Factory 베이스로 웹툰 파이프라인 시작하게 할 수 있어요.
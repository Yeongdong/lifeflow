# LifeFlow

개인 맞춤형 AI 어시스턴트 - Python + Claude Agent SDK + Telegram Bot

## 🎯 Phase 1 완료! ✅

텔레그램 봇과 Claude AI를 연결하여 대화형 개인형 AI 구현 완료

### 주요 기능
- ✅ 텔레그램 봇 연동
- ✅ Claude Agent SDK 연결 (ClaudeSDKClient 사용)
- ✅ 사용자별 대화 세션 관리
- ✅ Markdown 메시지 포맷팅
- ✅ 에러 핸들링 및 로깅

## 📦 설치 및 실행

### 1. 프로젝트 클론

```bash
git clone https://github.com/Yeongdong/lifeflow.git
cd lifeflow
```

### 2. 가상환경 생성

```bash
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate  # Windows
```

### 3. 의존성 설치

```bash
pip install -U pip
pip install python-telegram-bot claude-agent-sdk aiosqlite chromadb onnxruntime apscheduler watchdog telegramify-markdown==0.5.4
```

### 4. 환경 설정

**⚠️ 중요: 봇 토큰을 절대 Git에 커밋하지 마세요!**

`.env` 파일을 생성하고 텔레그램 봇 토큰 설정:

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집
nano .env
```

`.env` 파일 내용:
```bash
TELEGRAM_BOT_TOKEN=your-bot-token-here
```

### 5. 실행

```bash
python main.py
```

### 6. 텔레그램에서 테스트

1. 텔레그램 앱에서 봇 검색
2. `/start` 명령어 입력
3. 메시지 전송 (예: "안녕하세요, 운동 루틴 도와줄 수 있어?")
4. Claude의 응답 확인!

## 📁 프로젝트 구조

```
lifeflow/
├── main.py                  # 진입점 - 모든 서비스 시작
├── config.py                # 설정 (경로, 모델명, 봇 토큰)
├── pyproject.toml           # Python 프로젝트 설정
├── CLAUDE.md                # 프로젝트 구현 가이드
│
├── bot/
│   ├── telegram_bot.py      # 텔레그램 봇 핸들러
│   └── formatter.py         # 메시지 포맷팅
│
├── agent/
│   └── claude_agent.py      # Claude Agent SDK 연동
│
├── prompts/
│   └── system.md            # 시스템 프롬프트
│
├── db/                      # (Phase 2) SQLite 관련
├── search/                  # (Phase 4) 벡터 검색
├── indexer/                 # (Phase 4) 파일 감시
├── scheduler/               # (Phase 3) 스케줄링
│
└── data/                    # 로컬 데이터 (gitignore)
    ├── lifeflow.db          # SQLite DB
    ├── chroma/              # ChromaDB 저장소
    └── files/               # 감시 대상 폴더
```

## 🔧 기술 스택

| 구성요소 | 기술 | 용도 |
|---------|------|------|
| AI | Claude Agent SDK (Python) | Claude 호출 + 도구 관리 |
| 메시징 | python-telegram-bot | 텔레그램 봇 |
| DB | SQLite (aiosqlite) | 루틴, 프로필, 피드백, 스케줄 |
| 벡터 검색 | ChromaDB + ONNX | 지식 검색 (로컬 임베딩) |
| 스케줄링 | APScheduler | 프로액티브 알림, 루틴 알림 |
| 파일 감시 | watchdog | 새 파일 자동 인덱싱 |
| 마크다운 | telegramify-markdown | 텔레그램 포맷 변환 |

## 🚀 로드맵

### ✅ Phase 1: 기본 뼈대 (완료)
- [x] 프로젝트 초기화
- [x] 텔레그램 봇 연결
- [x] Agent SDK 연결 (Max 구독 인증)
- [x] 기본 대화 동작 확인

### 📋 Phase 2: 온보딩 + 루틴 엔진
- [ ] SQLite 스키마 (profiles, routines, routine_items, feedback)
- [ ] 온보딩 대화 흐름
- [ ] SDK MCP 도구 구현: get_profile, get_routine, update_routine_feedback
- [ ] 루틴 생성 프롬프트 설계

### 📋 Phase 3: 프로액티브 알림
- [ ] APScheduler 통합
- [ ] 아침 루틴 알림
- [ ] 저녁 피드백 요청
- [ ] SDK MCP 도구: manage_schedule

### 📋 Phase 4: 지식 검색 + 파일 인덱싱
- [ ] ONNX 임베딩
- [ ] ChromaDB 연동
- [ ] watchdog 파일 감시 데몬
- [ ] SDK MCP 도구: search_knowledge

### 📋 Phase 5: 외부 연동
- [ ] Google Calendar 연동
- [ ] Samsung Health CSV 파싱
- [ ] SDK MCP 도구: get_health_data

## 💡 주요 특징

### 단일 프로세스 아키텍처
- 브릿지 없음, 서브프로세스 없음, HTTP API 없음
- 모든 기능이 하나의 Python 프로세스에서 동작

### Claude가 판단
- MCP 패턴으로 도구 사용 시점을 Claude가 결정
- 사용자 의도를 이해하고 적절한 도구 자동 호출

### 로컬 우선
- SQLite + ChromaDB로 모든 데이터 로컬 저장
- 개인정보 보호 및 빠른 응답

## 🔍 로그 예시

```
==================================================
LifeFlow 시작
==================================================
Claude Agent 초기화 중...
Claude Agent 초기화 완료 (모델: claude-sonnet-4-5-20250929)
텔레그램 봇 초기화 중...
텔레그램 봇 설정 완료
✅ LifeFlow 정상 작동 중
Ctrl+C를 눌러 종료하세요

메시지 수신 from 7780765247: 안녕하세요
새 SDK 클라이언트 생성: 7780765247
SDK 클라이언트 연결 완료: 7780765247
Claude에게 메시지 전송 (사용자: 7780765247): 안녕하세요...
응답 수신 (길이: 228)
```

## 🔐 보안 주의사항

### 봇 토큰 관리

**절대 하지 말아야 할 것:**
- ❌ 봇 토큰을 코드에 직접 작성
- ❌ 봇 토큰을 Git에 커밋
- ❌ 봇 토큰을 공개 저장소에 업로드

**해야 할 것:**
- ✅ `.env` 파일에 토큰 저장
- ✅ `.env` 파일을 `.gitignore`에 추가 (이미 되어 있음)
- ✅ 토큰이 노출되면 즉시 revoke

### 토큰 노출 시 조치

1. **즉시 BotFather에서 토큰 revoke**
   - @BotFather → /mybots → API Token → Revoke current token
2. **새 토큰 발급**
3. **`.env` 파일 업데이트**
4. **봇 재시작**

### 개인정보 보호

- 모든 개인정보는 로컬 SQLite DB에만 저장
- 외부 서버로 전송되지 않음
- `data/` 폴더는 `.gitignore`에 포함

## 🛠️ 문제 해결

### Claude Agent SDK 인증 오류

Claude Code에 로그인되어 있는지 확인:
```bash
claude /login
```

### 409 Conflict 오류

- 정상 동작이며, 로그에서 무시됨
- Claude 응답 처리 중 텔레그램 폴링 타이밍 이슈
- 실제 메시지 수신/응답에는 영향 없음

## 💰 비용

- Claude API: $0 (Max 구독, Agent SDK 경유)
- 로컬 임베딩: $0 (ONNX)
- 텔레그램: $0
- **총 월 비용: $0** (기존 Claude Max 구독 외 추가 비용 없음)

## 📄 라이선스

MIT License

## 👨‍💻 개발자

Yeongdong Jung

---

**프로젝트 상태**: Phase 1 완료, Phase 2 개발 예정

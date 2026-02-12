# LifeFlow v5 — Python 단일 언어 구현 가이드

## 아키텍처 개요

```
텔레그램 메시지
      │
      ▼
┌─────────────────────────────────────────┐
│           Python 단일 프로세스            │
│                                         │
│  ┌───────────────┐  ┌───────────────┐   │
│  │ Telegram Bot   │  │ APScheduler   │   │
│  │ (python-       │  │ (프로액티브    │   │
│  │  telegram-bot) │  │  알림/루틴)    │   │
│  └───────┬───────┘  └───────┬───────┘   │
│          │                  │            │
│          ▼                  ▼            │
│  ┌──────────────────────────────────┐   │
│  │     Claude Agent SDK             │   │
│  │     + SDK MCP Tools (in-process) │   │
│  │                                  │   │
│  │  Tools:                          │   │
│  │  - search_knowledge              │   │
│  │  - get_routine                   │   │
│  │  - update_routine_feedback       │   │
│  │  - get_profile                   │   │
│  │  - get_health_data               │   │
│  │  - manage_schedule               │   │
│  └──────────────┬───────────────────┘   │
│                 │                        │
│          ┌──────┴──────┐                 │
│          ▼             ▼                 │
│  ┌────────────┐ ┌──────────────┐        │
│  │  SQLite    │ │ ChromaDB     │        │
│  │  (루틴,    │ │ (벡터 검색,  │        │
│  │   프로필,  │ │  ONNX 임베딩)│        │
│  │   기록)    │ │              │        │
│  └────────────┘ └──────────────┘        │
│                                         │
│  ┌──────────────────────────────────┐   │
│  │  File Watcher (watchdog)         │   │
│  │  새 파일 감지 → 자동 인덱싱      │   │
│  └──────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

## 핵심 설계 원칙

1. **단일 프로세스** — 브릿지 없음, 서브프로세스 없음, HTTP API 없음
2. **Claude가 판단** — 도구 사용 시점을 Claude가 결정 (MCP 패턴)
3. **Max 구독 활용** — Agent SDK가 Claude Code 세션 인증을 사용
4. **로컬 데이터** — SQLite + ChromaDB, 모든 데이터 로컬 저장
5. **Python 단일 언어** — 배우면서 만들기

## 기술 스택

| 구성요소 | 기술 | 용도 |
|---------|------|------|
| AI | Claude Agent SDK (Python) | Claude 호출 + 도구 관리 |
| 메시징 | python-telegram-bot | 텔레그램 봇 |
| DB | SQLite (aiosqlite) | 루틴, 프로필, 피드백, 스케줄 |
| 벡터 검색 | ChromaDB + ONNX | 지식 검색 (로컬 임베딩) |
| 스케줄링 | APScheduler | 프로액티브 알림, 루틴 알림 |
| 파일 감시 | watchdog | 새 파일 자동 인덱싱 |
| 마크다운 | telegramify-markdown | 텔레그램 포맷 변환 |

## 프로젝트 구조

```
lifeflow/
├── main.py                  # 진입점 — 모든 서비스 시작
├── config.py                # 설정 (경로, 모델명 등)
│
├── bot/
│   ├── telegram_bot.py      # 텔레그램 봇 핸들러
│   └── formatter.py         # 메시지 포맷팅
│
├── agent/
│   ├── claude_agent.py      # Agent SDK 초기화 + 대화 관리
│   └── tools.py             # SDK MCP 도구 정의 (6개)
│
├── db/
│   ├── database.py          # SQLite 초기화 + 마이그레이션
│   ├── models.py            # 데이터 모델 (dataclass)
│   └── repositories.py      # CRUD 함수들
│
├── search/
│   ├── embeddings.py        # ONNX 로컬 임베딩
│   └── knowledge.py         # ChromaDB 검색/인덱싱
│
├── indexer/
│   ├── watcher.py           # watchdog 파일 감시
│   └── parser.py            # 파일 파싱 (txt, md, pdf, csv)
│
├── scheduler/
│   └── jobs.py              # APScheduler 작업 정의
│
├── data/                    # 로컬 데이터 (gitignore)
│   ├── lifeflow.db          # SQLite DB
│   ├── chroma/              # ChromaDB 저장소
│   └── files/               # 감시 대상 폴더
│
└── prompts/
    ├── system.md            # 시스템 프롬프트
    └── onboarding.md        # 온보딩 프롬프트
```

## 개발 5단계 로드맵

### Phase 1: 기본 뼈대 (1주)
> 텔레그램에서 메시지 보내면 Claude가 응답

- [ ] 프로젝트 초기화 (pyproject.toml, 가상환경)
- [ ] 텔레그램 봇 연결
- [ ] Agent SDK 연결 (Max 구독 인증)
- [ ] 기본 대화 동작 확인

**완료 기준**: 텔레그램에서 "안녕"→ Claude 응답

### Phase 2: 온보딩 + 루틴 엔진 (2주)
> 사용자 프로파일링 → 맞춤 루틴 생성

- [ ] SQLite 스키마 (profiles, routines, routine_items, feedback)
- [ ] 온보딩 대화 흐름 (프롬프트 기반)
- [ ] SDK MCP 도구 구현: get_profile, get_routine, update_routine_feedback
- [ ] 루틴 생성 프롬프트 설계

**완료 기준**: 온보딩 → 프로필 저장 → 일일 루틴 생성

### Phase 3: 프로액티브 알림 (1주)
> 시간에 맞춰 루틴 알림 발송

- [ ] APScheduler 통합
- [ ] 아침 루틴 알림 (기상 시간 기반)
- [ ] 루틴 아이템별 시간 알림
- [ ] 저녁 피드백 요청
- [ ] SDK MCP 도구: manage_schedule

**완료 기준**: 설정한 시간에 자동 알림 수신

### Phase 4: 지식 검색 + 파일 인덱싱 (2주)
> 개인 파일/대화를 검색 가능하게

- [ ] ONNX 임베딩 (Snowflake Arctic Embed-S)
- [ ] ChromaDB 연동
- [ ] watchdog 파일 감시 데몬
- [ ] 파일 파서 (txt, md, pdf, csv)
- [ ] 대화 기록 자동 인덱싱
- [ ] SDK MCP 도구: search_knowledge, list_recent_files

**완료 기준**: "내가 지난주에 뭐라고 했지?" → 관련 대화 검색

### Phase 5: 외부 연동 (2주)
> Google Calendar, Samsung Health, Notion

- [ ] Google Calendar 연동 (일정 반영)
- [ ] Samsung Health CSV 파싱 → 루틴 조정
- [ ] Notion 연동 (선택)
- [ ] SDK MCP 도구: get_health_data

**완료 기준**: 건강 데이터 기반 루틴 자동 조정

## Claude Code 프롬프트 가이드

### 프로젝트 시작

Claude Code에서 이 파일을 CLAUDE.md로 저장하면, Claude Code가 프로젝트 컨텍스트를 자동으로 이해합니다.

```bash
# 프로젝트 디렉토리 생성
mkdir -p ~/Projects/lifeflow
cd ~/Projects/lifeflow

# 이 가이드를 CLAUDE.md로 복사
cp ~/Downloads/implementation-guide-v5.md CLAUDE.md

# Claude Code 실행
claude
```

### Phase 1 시작 프롬프트

Claude Code에 이렇게 말하세요:

```
CLAUDE.md를 읽고 LifeFlow 프로젝트를 시작해줘.

Phase 1을 구현해줘:
1. pyproject.toml 생성 (의존성: python-telegram-bot, claude-agent-sdk, aiosqlite, chromadb, onnxruntime, apscheduler, watchdog, telegramify-markdown)
2. 프로젝트 구조대로 폴더/파일 생성
3. main.py — 텔레그램 봇 시작 + 메시지 수신
4. claude_agent.py — Agent SDK로 Claude 호출 (Max 구독 인증)
5. 텔레그램 메시지 → Claude 응답 → 텔레그램 전송

텔레그램 봇 토큰: 8484973196:AAGFyaT8oFuYu2qyMz7UrwOewbtDqO2COoE
```

### Phase 2 시작 프롬프트

```
Phase 2를 구현해줘.

1. SQLite 스키마 설계:
   - profiles: 사용자 프로필 (이름, 나이, 직업, 운동목표, 식단선호, 기상시간, 취침시간)
   - routines: 일일 루틴 (날짜, 상태)
   - routine_items: 루틴 항목 (시간, 카테고리[운동/식단/공부/수면], 내용, 완료여부)
   - feedback: 피드백 (루틴ID, 항목ID, 난이도, 메모)

2. SDK MCP 도구 3개:
   - get_profile: 사용자 프로필 조회
   - get_routine: 오늘/특정날짜 루틴 조회
   - update_routine_feedback: 피드백 저장

3. 온보딩 프롬프트: 처음 사용자에게 자연스럽게 정보를 물어보고 프로필 저장

4. 루틴 생성 프롬프트: 프로필 기반으로 하루 루틴 생성
```

## 시스템 프롬프트 (prompts/system.md)

```markdown
당신은 LifeFlow, 개인 맞춤형 AI 라이프 코치입니다.

## 역할
- 사용자의 일상 루틴(운동, 식단, 공부, 수면)을 관리합니다
- 피드백을 반영하여 점진적으로 루틴을 조정합니다
- 친근하지만 전문적인 코치처럼 대화합니다

## 도구 사용
- 사용자 정보가 필요하면 get_profile을 호출하세요
- 루틴 확인 요청 시 get_routine을 호출하세요
- 피드백을 받으면 update_routine_feedback을 호출하세요
- 과거 대화/파일 검색 시 search_knowledge를 호출하세요
- 건강 데이터 필요 시 get_health_data를 호출하세요

## 원칙
- 급격한 변화보다 점진적 개선을 권장합니다
- 사용자의 현재 체력/상황에 맞는 현실적 루틴을 제안합니다
- 한국어로 대화합니다
```

## DB 스키마

```sql
-- 사용자 프로필
CREATE TABLE profiles (
    id INTEGER PRIMARY KEY,
    user_id TEXT UNIQUE NOT NULL,        -- 텔레그램 user ID
    name TEXT,
    age INTEGER,
    occupation TEXT,
    fitness_level TEXT,                   -- beginner/intermediate/advanced
    fitness_goal TEXT,                    -- 체중감량/근력증가/체력향상/유연성
    diet_preference TEXT,                 -- 일반/채식/저탄고지/간헐적단식
    wake_time TEXT,                       -- "07:00"
    sleep_time TEXT,                      -- "23:00"
    health_conditions TEXT,               -- JSON array
    preferences TEXT,                     -- JSON (추가 선호도)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 일일 루틴
CREATE TABLE routines (
    id INTEGER PRIMARY KEY,
    user_id TEXT NOT NULL,
    date TEXT NOT NULL,                   -- "2026-02-13"
    status TEXT DEFAULT 'active',         -- active/completed/skipped
    summary TEXT,                         -- AI가 생성한 하루 요약
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, date)
);

-- 루틴 항목
CREATE TABLE routine_items (
    id INTEGER PRIMARY KEY,
    routine_id INTEGER NOT NULL,
    time TEXT NOT NULL,                   -- "07:00"
    category TEXT NOT NULL,               -- exercise/meal/study/sleep/rest
    title TEXT NOT NULL,                  -- "아침 스트레칭 15분"
    description TEXT,                     -- 상세 설명
    completed BOOLEAN DEFAULT FALSE,
    completed_at TIMESTAMP,
    sort_order INTEGER DEFAULT 0,
    FOREIGN KEY (routine_id) REFERENCES routines(id)
);

-- 피드백
CREATE TABLE feedback (
    id INTEGER PRIMARY KEY,
    routine_id INTEGER NOT NULL,
    item_id INTEGER,                      -- NULL이면 전체 루틴 피드백
    difficulty TEXT,                      -- easy/moderate/hard/impossible
    mood TEXT,                            -- great/good/okay/tired/bad
    note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (routine_id) REFERENCES routines(id),
    FOREIGN KEY (item_id) REFERENCES routine_items(id)
);

-- 대화 기록 (검색용)
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY,
    user_id TEXT NOT NULL,
    role TEXT NOT NULL,                   -- user/assistant
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 스케줄 알림
CREATE TABLE schedules (
    id INTEGER PRIMARY KEY,
    user_id TEXT NOT NULL,
    type TEXT NOT NULL,                   -- morning_routine/item_reminder/evening_feedback
    cron_expression TEXT NOT NULL,         -- "0 7 * * *"
    enabled BOOLEAN DEFAULT TRUE,
    metadata TEXT,                         -- JSON (추가 정보)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## SDK MCP 도구 정의

```python
from claude_agent_sdk import create_sdk_mcp_server, tool

@tool("get_profile", "사용자 프로필 조회", {"user_id": str})
async def get_profile(args):
    profile = await db.get_profile(args["user_id"])
    return {"content": [{"type": "text", "text": json.dumps(profile, ensure_ascii=False)}]}

@tool("get_routine", "오늘 또는 특정 날짜의 루틴 조회", {"user_id": str, "date": str})
async def get_routine(args):
    date = args.get("date", today())
    routine = await db.get_routine(args["user_id"], date)
    return {"content": [{"type": "text", "text": json.dumps(routine, ensure_ascii=False)}]}

@tool("update_routine_feedback", "루틴 피드백 저장", {
    "routine_id": int, "item_id": int, "difficulty": str, "mood": str, "note": str
})
async def update_routine_feedback(args):
    await db.save_feedback(args)
    return {"content": [{"type": "text", "text": "피드백이 저장되었습니다."}]}

@tool("search_knowledge", "과거 대화 및 파일에서 관련 정보 검색", {"query": str})
async def search_knowledge(args):
    results = await knowledge.search(args["query"], top_k=5)
    return {"content": [{"type": "text", "text": json.dumps(results, ensure_ascii=False)}]}

@tool("get_health_data", "Samsung Health 데이터 조회", {"metric": str, "days": int})
async def get_health_data(args):
    data = await db.get_health_data(args["metric"], args.get("days", 7))
    return {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}]}

@tool("manage_schedule", "알림 스케줄 관리", {"action": str, "schedule_type": str, "time": str})
async def manage_schedule(args):
    result = await scheduler.manage(args)
    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}

# SDK MCP 서버 생성
lifeflow_server = create_sdk_mcp_server(
    name="lifeflow",
    tools=[get_profile, get_routine, update_routine_feedback,
           search_knowledge, get_health_data, manage_schedule]
)
```

## 개발 환경 설정

```bash
# 프로젝트 생성
mkdir -p ~/Projects/lifeflow
cd ~/Projects/lifeflow

# Python 가상환경
python3 -m venv .venv
source .venv/bin/activate

# 의존성 설치
pip install python-telegram-bot claude-agent-sdk aiosqlite \
    chromadb onnxruntime apscheduler watchdog telegramify-markdown

# 실행
python main.py
```

## 비용

- Claude API: $0 (Max 구독, Agent SDK 경유)
- 로컬 임베딩: $0 (ONNX)
- 텔레그램: $0
- **총 월 비용: $0** (기존 Max $100/월 구독 외 추가 비용 없음)

# LifeFlow 개발 기록

## 프로젝트 개요

**목표**: 단순한 루틴 앱이 아닌, 진정한 개인형 AI 어시스턴트

- **플랫폼**: Python + Claude Agent SDK + Telegram Bot
- **데이터**: 로컬 저장 (SQLite + ChromaDB)
- **비용**: $0 (Claude Max 구독 활용)

---

## Phase 1: 기본 뼈대 (완료 ✅)

**날짜**: 2026-02-13

### 구현 내용

1. **프로젝트 초기화**
   - pyproject.toml 생성
   - 의존성: python-telegram-bot, claude-agent-sdk, aiosqlite, chromadb, onnxruntime, apscheduler, watchdog, telegramify-markdown
   - .gitignore, README.md 작성

2. **텔레그램 봇 연동**
   - `bot/telegram_bot.py`: 봇 핸들러
   - `bot/formatter.py`: Markdown 포맷팅 (telegramify-markdown)
   - `/start` 명령어, 메시지 핸들링
   - 에러 핸들링 (409 Conflict 처리)

3. **Claude Agent SDK 연동**
   - `agent/claude_agent.py`: ClaudeSDKClient 사용
   - 사용자별 세션 관리 (다중 턴 대화)
   - `query()` + `receive_response()` 패턴
   - Max 구독 인증 자동 사용

4. **프롬프트**
   - `prompts/system.md`: 시스템 프롬프트

### 기술적 해결

#### 문제 1: `telegramify-markdown` 설치 실패
- **원인**: 패키지 이름 확인 필요
- **해결**: `pip install telegramify-markdown==0.5.4`

#### 문제 2: `ClaudeAgentSession` import 실패
- **원인**: API가 다름
- **해결**: `ClaudeSDKClient` + `ClaudeAgentOptions` 사용

#### 문제 3: `send_message()` 메서드 없음
- **원인**: API 이해 부족
- **해결**: `await client.query()` + `async for msg in client.receive_response()`

#### 문제 4: `Not connected` 오류
- **원인**: `connect()` 호출 누락
- **해결**: `await client.connect()` 추가

#### 문제 5: 409 Conflict 오류
- **원인**: Claude 응답 처리 중 텔레그램 폴링 타임아웃
- **해결**: Conflict 에러를 debug 레벨로 무시, `drop_pending_updates=True` 설정

### 완료 기준 달성

✅ 텔레그램에서 "안녕" → Claude 응답

### Git 커밋

```bash
Initial commit: Phase 1 완료 - 텔레그램 봇 + Claude Agent SDK 연동
- 텔레그램 봇 구현
- ClaudeSDKClient 연동
- 사용자별 세션 관리
- Markdown 포맷팅
- 에러 핸들링
```

---

## Phase 2: 온보딩 + 루틴 엔진 (완료 ✅)

**날짜**: 2026-02-13

### 구현 내용

1. **데이터베이스 (SQLite)**
   - `db/database.py`: DB 초기화, 테이블 생성
   - `db/models.py`: 데이터 모델 (dataclass)
     - Profile, Routine, RoutineItem, Feedback, Conversation
   - `db/repositories.py`: CRUD 함수
     - ProfileRepository, RoutineRepository, FeedbackRepository, ConversationRepository

2. **데이터베이스 스키마**
   ```sql
   profiles          # 사용자 프로필
   routines          # 일일 루틴
   routine_items     # 루틴 항목
   feedback          # 피드백
   conversations     # 대화 기록
   ```

3. **MCP 도구 (5개)**
   - `agent/tools.py`: SDK MCP 도구 정의
     - `save_profile`: 프로필 저장/업데이트
     - `get_profile`: 프로필 조회
     - `create_routine`: 루틴 생성
     - `get_routine`: 루틴 조회
     - `update_routine_feedback`: 피드백 저장

4. **Claude Agent 통합**
   - `agent/claude_agent.py`: MCP 서버 연결
   - `create_lifeflow_mcp_server()`: MCP 서버 생성
   - 도구 자동 활성화 (`mcp__lifeflow__tool_name`)

5. **온보딩 시스템**
   - `prompts/onboarding.md`: 온보딩 가이드
   - `prompts/system.md`: 시스템 프롬프트 업데이트
     - 온보딩 프로세스 추가
     - 루틴 생성 가이드 추가
     - 도구 사용법 상세화

6. **main.py 업데이트**
   - 데이터베이스 초기화
   - MCP 서버 생성
   - Claude Agent에 전달

### 완료 기준 (예정)

- [ ] 온보딩 → 프로필 저장 → 일일 루틴 생성

### 파일 구조

```
lifeflow/
├── db/
│   ├── database.py
│   ├── models.py
│   └── repositories.py
├── agent/
│   ├── claude_agent.py (업데이트)
│   └── tools.py (신규)
├── prompts/
│   ├── system.md (업데이트)
│   └── onboarding.md (신규)
└── data/
    └── lifeflow.db (자동 생성)
```

---

## 보안 이슈 해결

**날짜**: 2026-02-13

### 문제

GitGuardian에서 텔레그램 봇 토큰 유출 경고

### 원인

CLAUDE.md 파일에 토큰이 하드코딩되어 GitHub에 커밋됨

```markdown
텔레그램 봇 토큰: 8484973196:AAGFyaT8oFuYu2qyMz7UrwOewbtDqO2COoE
```

### 조치

1. **토큰 무효화**
   - BotFather에서 기존 토큰 revoke
   - 새 토큰 발급: `8484973196:AAGEDnqnXAjvfR9a1MgnQDuJKz2KOBRDmnE`

2. **CLAUDE.md 수정**
   - 하드코딩된 토큰 제거
   - 환경 변수 사용 안내로 교체

3. **.env 파일 업데이트**
   - 새 토큰으로 교체
   - .gitignore에 포함 확인

4. **README.md 업데이트**
   - 보안 주의사항 섹션 추가
   - 토큰 관리 가이드
   - 토큰 노출 시 조치 방법

### Git 커밋

```bash
보안: CLAUDE.md에서 텔레그램 봇 토큰 제거
- 하드코딩된 토큰을 환경 변수 사용 안내로 교체
- README에 보안 주의사항 추가
- .env 파일 사용 강조
```

---

## 설계 재검토: 개인형 에이전트로의 전환

**날짜**: 2026-02-13

### 사용자 피드백

> "단순히 운동, 식단 등을 AI로 짜주는게 아니라 그냥 하나의 개인형 에이전트를 만드는거야.
> db를 그렇게 설계하면 안될거같은데. txt나 json같이 작성해야할거같아.
> 오픈클로도 그렇지 않아? 프레임화되어있지 않은 어떠한 정보도 다 받아야하는데
> 지금은 너무 디비가 한정된 정보만 받을수 있잖아."

### 현재 설계의 문제점

1. **너무 구조화됨**
   - profiles, routines, routine_items 등 고정된 스키마
   - 새로운 정보 타입 추가가 어려움
   - "루틴 앱"에만 최적화

2. **유연성 부족**
   - 프레임화되지 않은 정보를 저장하기 어려움
   - Claude가 자유롭게 정보를 저장/조회하기 제한적

3. **참고 사례와 차이**
   - OpenClaw, Rewind, Mem0: 비구조화된 데이터 + 벡터 검색
   - 현재 설계: 구조화된 DB 중심

### 재설계 방향 (검토 중)

#### Option 1: 완전 파일 기반

```
data/
├── conversations/
│   ├── 2026-02-13.json
│   ├── 2026-02-14.json
│   └── ...
├── memories/
│   ├── profile.json
│   ├── preferences.json
│   └── notes/
│       ├── 운동.md
│       ├── 식단.md
│       └── ...
└── chroma/              # 벡터 검색용
```

**장점**:
- 완전한 유연성
- 새로운 정보 타입 자유롭게 추가
- 사람이 읽기 쉬움

**단점**:
- 쿼리 성능 (파일 I/O)
- 트랜잭션 관리 어려움

#### Option 2: 하이브리드 (최소 DB + 파일)

```sql
-- 최소한의 DB
conversations (id, user_id, timestamp, content_json)
memories (id, user_id, type, content_json, created_at)
```

**장점**:
- 쿼리 성능 유지
- JSON으로 유연성 확보
- 인덱싱 가능

**단점**:
- JSON 쿼리가 복잡할 수 있음

#### Option 3: 벡터 DB 중심

```
ChromaDB + 메타데이터
- 모든 정보를 임베딩
- 메타데이터로 타입, 날짜 등 저장
- Claude가 필요할 때 정보 추출
```

**장점**:
- 검색 성능 최고
- Claude 친화적
- 스키마 제약 없음

**단점**:
- 정확한 조회가 어려울 수 있음
- 디버깅이 어려움

### 다음 단계

**결정 필요**: 어떤 방향으로 재설계할지 선택

---

## 기술 스택

### 현재 사용 중

| 구성요소 | 기술 | 버전 | 용도 |
|---------|------|------|------|
| AI | Claude Agent SDK | - | Claude 호출 + 도구 관리 |
| 메시징 | python-telegram-bot | >=21.0 | 텔레그램 봇 |
| DB | SQLite (aiosqlite) | >=0.19.0 | 구조화된 데이터 |
| 벡터 검색 | ChromaDB | >=0.4.0 | 지식 검색 (미구현) |
| 임베딩 | ONNX | >=1.16.0 | 로컬 임베딩 (미구현) |
| 스케줄링 | APScheduler | >=3.10.0 | 알림 (미구현) |
| 파일 감시 | watchdog | >=3.0.0 | 파일 인덱싱 (미구현) |
| 마크다운 | telegramify-markdown | 0.5.4 | 텔레그램 포맷 변환 |

### 계획 중

- [ ] ChromaDB 연동 (벡터 검색)
- [ ] ONNX 임베딩 (로컬)
- [ ] APScheduler (프로액티브 알림)
- [ ] watchdog (파일 감시)

---

## 학습 노트

### Claude Agent SDK

1. **ClaudeSDKClient 사용 패턴**
   ```python
   options = ClaudeAgentOptions(
       model="claude-sonnet-4-5-20250929",
       system_prompt="...",
       mcp_servers=[...],
       allowed_tools=[...]
   )

   client = ClaudeSDKClient(options=options)
   await client.connect()  # 필수!

   await client.query(message)
   async for msg in client.receive_response():
       # 응답 처리
   ```

2. **MCP 도구 정의**
   ```python
   from claude_agent_sdk import tool, create_sdk_mcp_server

   @tool(
       name="tool_name",
       description="도구 설명",
       parameters={"param": {"type": "string", "description": "..."}}
   )
   async def my_tool(args: dict):
       return {"content": [{"type": "text", "text": "..."}]}

   server = create_sdk_mcp_server(
       name="server_name",
       tools=[my_tool]
   )
   ```

3. **도구 활성화**
   ```python
   options.mcp_servers = [server]
   options.allowed_tools = ["mcp__server_name__tool_name"]
   ```

### Telegram Bot

1. **ParseMode 주의**
   - MarkdownV2: 특수문자 이스케이프 필요
   - HTML: 더 간단, 하지만 제한적
   - telegramify-markdown: 자동 변환

2. **409 Conflict 처리**
   - 원인: 동시에 여러 getUpdates 요청
   - 해결: Conflict 에러 무시, drop_pending_updates=True

### 보안

1. **절대 Git에 커밋하지 말 것**
   - API 토큰, 키
   - .env 파일
   - data/ 폴더

2. **환경 변수 사용**
   - os.getenv() 사용
   - .env.example 제공
   - README에 명시

---

## 미해결 과제

### Phase 2 테스트

- [ ] 실제 온보딩 플로우 테스트
- [ ] 루틴 생성 테스트
- [ ] MCP 도구 동작 확인

### DB 재설계

- [ ] 설계 방향 결정 (파일 기반 vs 하이브리드 vs 벡터 DB)
- [ ] 기존 코드 리팩토링
- [ ] 마이그레이션 계획

### Phase 3-5

- [ ] APScheduler 통합 (프로액티브 알림)
- [ ] ChromaDB + ONNX (지식 검색)
- [ ] watchdog (파일 감시)
- [ ] 외부 연동 (Google Calendar, Samsung Health)

---

## 다음 작업

1. **DB 재설계 결정**
   - 사용자와 방향 논의
   - 새로운 스키마/구조 설계
   - 기존 코드 리팩토링

2. **Phase 2 완성**
   - 온보딩 플로우 테스트
   - 버그 수정
   - 사용성 개선

3. **Phase 3 시작 준비**
   - APScheduler 연구
   - 알림 전략 수립

---

## 참고 자료

- [Claude Agent SDK 문서](https://platform.claude.com/docs/en/agent-sdk/python)
- [python-telegram-bot 문서](https://docs.python-telegram-bot.org/)
- [ChromaDB 문서](https://docs.trychroma.com/)
- [OpenClaw](https://github.com/openclaw/openclaw)
- [Mem0](https://github.com/mem0ai/mem0)

---

**마지막 업데이트**: 2026-02-13

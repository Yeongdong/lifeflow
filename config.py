"""LifeFlow 설정"""
import os
from pathlib import Path

# 프로젝트 루트
PROJECT_ROOT = Path(__file__).parent

# 데이터 디렉토리
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "lifeflow.db"
CHROMA_DIR = DATA_DIR / "chroma"
FILES_DIR = DATA_DIR / "files"

# 프롬프트 디렉토리
PROMPTS_DIR = PROJECT_ROOT / "prompts"
SYSTEM_PROMPT_PATH = PROMPTS_DIR / "system.md"
ONBOARDING_PROMPT_PATH = PROMPTS_DIR / "onboarding.md"

# 텔레그램 설정
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError(
        "TELEGRAM_BOT_TOKEN 환경 변수가 설정되지 않았습니다.\n"
        ".env 파일을 생성하고 봇 토큰을 설정하세요.\n"
        "예: TELEGRAM_BOT_TOKEN=your-bot-token-here"
    )

# Claude 설정
CLAUDE_MODEL = "claude-sonnet-4-5-20250929"

# 디렉토리 생성
DATA_DIR.mkdir(exist_ok=True)
CHROMA_DIR.mkdir(exist_ok=True)
FILES_DIR.mkdir(exist_ok=True)
PROMPTS_DIR.mkdir(exist_ok=True)

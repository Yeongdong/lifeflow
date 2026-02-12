"""LifeFlow 메인 진입점"""
import asyncio
import logging
import signal
import sys

from config import (
    TELEGRAM_BOT_TOKEN,
    CLAUDE_MODEL,
    SYSTEM_PROMPT_PATH,
)
from bot.telegram_bot import LifeFlowBot
from agent.claude_agent import ClaudeAgent

# 로깅 설정
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


class LifeFlowApp:
    """LifeFlow 애플리케이션"""

    def __init__(self):
        self.claude_agent = None
        self.telegram_bot = None
        self.running = False

    async def start(self):
        """애플리케이션 시작"""
        logger.info("=" * 50)
        logger.info("LifeFlow 시작")
        logger.info("=" * 50)

        try:
            # Claude Agent 초기화
            logger.info("Claude Agent 초기화 중...")
            self.claude_agent = ClaudeAgent(
                model=CLAUDE_MODEL,
                system_prompt_path=SYSTEM_PROMPT_PATH,
            )

            # 텔레그램 봇 초기화
            logger.info("텔레그램 봇 초기화 중...")
            self.telegram_bot = LifeFlowBot(
                token=TELEGRAM_BOT_TOKEN,
                claude_agent=self.claude_agent,
            )

            # 텔레그램 봇 시작
            await self.telegram_bot.start()

            self.running = True
            logger.info("✅ LifeFlow 정상 작동 중")
            logger.info("Ctrl+C를 눌러 종료하세요")

            # 실행 유지
            while self.running:
                await asyncio.sleep(1)

        except Exception as e:
            logger.error(f"❌ 시작 중 오류 발생: {e}", exc_info=True)
            await self.stop()
            sys.exit(1)

    async def stop(self):
        """애플리케이션 종료"""
        logger.info("LifeFlow 종료 중...")
        self.running = False

        if self.telegram_bot:
            await self.telegram_bot.stop()

        logger.info("✅ 정상 종료되었습니다")

    def handle_signal(self, sig, frame):
        """시그널 핸들러 (Ctrl+C)"""
        logger.info("\n종료 시그널 수신")
        asyncio.create_task(self.stop())


async def main():
    """메인 함수"""
    app = LifeFlowApp()

    # 시그널 핸들러 등록
    signal.signal(signal.SIGINT, lambda s, f: asyncio.create_task(app.stop()))
    signal.signal(signal.SIGTERM, lambda s, f: asyncio.create_task(app.stop()))

    try:
        await app.start()
    except KeyboardInterrupt:
        await app.stop()


if __name__ == "__main__":
    asyncio.run(main())

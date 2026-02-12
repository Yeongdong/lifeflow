"""텔레그램 봇 핸들러"""
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode

from bot.formatter import format_for_telegram

logger = logging.getLogger(__name__)


class LifeFlowBot:
    """텔레그램 봇"""

    def __init__(self, token: str, claude_agent):
        self.token = token
        self.claude_agent = claude_agent
        self.app = None

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """시작 커맨드 핸들러"""
        user = update.effective_user
        welcome_message = (
            f"안녕하세요, {user.first_name}님! 👋\n\n"
            "저는 LifeFlow, 당신의 개인형 AI 어시스턴트입니다.\n"
            "일상 루틴을 관리하고 더 나은 삶을 살 수 있도록 도와드릴게요.\n\n"
            "무엇이든 편하게 물어보세요!"
        )
        await update.message.reply_text(welcome_message)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """일반 메시지 핸들러"""
        user_message = update.message.text
        user_id = str(update.effective_user.id)

        logger.info(f"메시지 수신 from {user_id}: {user_message}")

        # "입력중..." 표시
        await update.message.chat.send_action("typing")

        try:
            # Claude 에이전트에게 메시지 전달
            response = await self.claude_agent.send_message(user_id, user_message)

            # 텔레그램 마크다운으로 변환
            formatted_response = format_for_telegram(response)

            # 응답 전송
            await update.message.reply_text(
                formatted_response,
                parse_mode=ParseMode.MARKDOWN_V2
            )

        except Exception as e:
            logger.error(f"메시지 처리 중 오류: {e}", exc_info=True)
            await update.message.reply_text(
                "죄송합니다. 응답을 생성하는 중 오류가 발생했습니다. 다시 시도해 주세요."
            )

    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """에러 핸들러"""
        from telegram.error import Conflict

        # Conflict 에러는 무시 (동시 폴링 이슈, 실제 동작에는 영향 없음)
        if isinstance(context.error, Conflict):
            logger.debug(f"Conflict 에러 무시 (동시 폴링): {context.error}")
            return

        logger.error(f"업데이트 처리 중 오류: {context.error}", exc_info=context.error)

    def setup(self):
        """봇 설정"""
        # Application 생성
        self.app = Application.builder().token(self.token).build()

        # 핸들러 등록
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        self.app.add_error_handler(self.error_handler)

        logger.info("텔레그램 봇 설정 완료")

    async def start(self):
        """봇 시작"""
        if not self.app:
            self.setup()

        logger.info("텔레그램 봇 시작...")
        await self.app.initialize()
        await self.app.start()

        # 폴링 시작 - drop_pending_updates로 이전 업데이트 무시
        await self.app.updater.start_polling(
            drop_pending_updates=True,
            allowed_updates=Update.ALL_TYPES
        )

    async def stop(self):
        """봇 중지"""
        if self.app:
            logger.info("텔레그램 봇 중지...")
            await self.app.updater.stop()
            await self.app.stop()
            await self.app.shutdown()

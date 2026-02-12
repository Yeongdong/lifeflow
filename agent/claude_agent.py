"""Claude Agent SDK 연동"""
import logging
from pathlib import Path
from typing import Dict
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions

logger = logging.getLogger(__name__)


class ClaudeAgent:
    """Claude 에이전트 - ClaudeSDKClient 사용"""

    def __init__(self, model: str, system_prompt_path: Path):
        self.model = model
        self.system_prompt = self._load_system_prompt(system_prompt_path)
        # 사용자별 SDK 클라이언트 관리 (다중 턴 대화 세션 유지)
        self.clients: Dict[str, ClaudeSDKClient] = {}
        logger.info(f"Claude Agent 초기화 완료 (모델: {model})")

    def _load_system_prompt(self, path: Path) -> str:
        """시스템 프롬프트 로드"""
        try:
            return path.read_text(encoding="utf-8")
        except Exception as e:
            logger.warning(f"시스템 프롬프트 로드 실패: {e}")
            return "당신은 LifeFlow, 개인 맞춤형 AI 어시스턴트입니다."

    async def _get_or_create_client(self, user_id: str) -> ClaudeSDKClient:
        """사용자별 SDK 클라이언트 가져오기 또는 생성"""
        if user_id not in self.clients:
            logger.info(f"새 SDK 클라이언트 생성: {user_id}")

            # ClaudeAgentOptions 설정
            options = ClaudeAgentOptions(
                model=self.model,
                system_prompt=self.system_prompt,
                # Phase 2에서 MCP 도구 추가 예정
                # mcp_servers=[...],
                # allowed_tools=[...]
            )

            # ClaudeSDKClient 생성
            client = ClaudeSDKClient(options=options)

            # 연결 (중요!)
            await client.connect()

            self.clients[user_id] = client
            logger.info(f"SDK 클라이언트 연결 완료: {user_id}")

        return self.clients[user_id]

    async def send_message(self, user_id: str, message: str) -> str:
        """사용자 메시지를 Claude에게 전달하고 응답 받기"""
        client = await self._get_or_create_client(user_id)

        try:
            logger.info(f"Claude에게 메시지 전송 (사용자: {user_id}): {message[:50]}...")

            # ClaudeSDKClient의 query() 메서드로 메시지 전송
            await client.query(message)

            # receive_response()로 응답 수신
            response_text = ""
            async for msg in client.receive_response():
                # 응답 텍스트 추출
                text = self._extract_text_from_message(msg)
                if text:
                    response_text += text

            logger.info(f"응답 수신 (길이: {len(response_text)})")
            return response_text if response_text else "응답을 받지 못했습니다."

        except Exception as e:
            logger.error(f"Claude 메시지 전송 실패: {e}", exc_info=True)
            raise

    def _extract_text_from_message(self, msg) -> str:
        """Message 객체에서 텍스트 추출"""
        # AssistantMessage 타입 확인
        if hasattr(msg, '__class__') and msg.__class__.__name__ == 'AssistantMessage':
            if hasattr(msg, 'content'):
                content = msg.content
                if isinstance(content, list):
                    text_parts = []
                    for block in content:
                        if hasattr(block, 'text'):
                            text_parts.append(block.text)
                        elif isinstance(block, dict) and 'text' in block:
                            text_parts.append(block['text'])
                    return "\n".join(text_parts)
                elif isinstance(content, str):
                    return content

        # 일반 dict 형식
        if isinstance(msg, dict):
            if "content" in msg:
                content = msg["content"]
                if isinstance(content, list):
                    text_parts = []
                    for block in content:
                        if isinstance(block, dict) and "text" in block:
                            text_parts.append(block["text"])
                    return "\n".join(text_parts)
                elif isinstance(content, str):
                    return content
            if "text" in msg:
                return msg["text"]

        # text 속성 직접 확인
        if hasattr(msg, "text"):
            return msg.text

        return ""

    def clear_session(self, user_id: str):
        """사용자 세션 초기화"""
        if user_id in self.clients:
            del self.clients[user_id]
            logger.info(f"세션 초기화: {user_id}")

"""메시지 포맷팅"""
from telegramify_markdown import markdownify


def format_for_telegram(text: str) -> str:
    """Claude 응답을 텔레그램 마크다운으로 변환"""
    try:
        return markdownify(text)
    except Exception as e:
        # 변환 실패 시 원본 텍스트 반환
        print(f"Markdown 변환 실패: {e}")
        return text

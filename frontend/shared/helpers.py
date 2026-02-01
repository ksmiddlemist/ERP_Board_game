def format_currency(amount: float) -> str:
    """Format currency with Russian ruble symbol"""
    return f"{amount:.2f} руб."


def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text to max_length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


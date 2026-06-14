def truncate_status(text: str, max_length: int = 128) -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - 1] + "\u2026"

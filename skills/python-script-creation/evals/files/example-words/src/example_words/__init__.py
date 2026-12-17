"""Count words in text."""


def count_words(text: str) -> int:
    """Return the number of whitespace-separated words."""
    return len(text.split())

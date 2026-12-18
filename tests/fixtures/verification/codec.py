"""Two base-four digits represent one four-bit word."""

ALPHABET = "0123"


def encode(value: int) -> str:
    return ALPHABET[value // 4] + ALPHABET[value % 4]


def decode(text: str) -> int:
    return 4 * ALPHABET.index(text[0]) + ALPHABET.index(text[1])

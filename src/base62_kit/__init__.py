"""Base62 encoding for short, URL-safe identifiers.

Exports the small public surface of the package.  Keeping the re-exports here
means callers can write ``from base62_kit import encode`` without knowing which
module the functions live in.
"""

from .core import (
    ALPHABET,
    BASE,
    Base62Error,
    InvalidCharacterError,
    OverflowError,
    decode,
    decode_bytes,
    encode,
    encode_bytes,
)

__all__ = [
    "ALPHABET",
    "BASE",
    "Base62Error",
    "InvalidCharacterError",
    "OverflowError",
    "decode",
    "decode_bytes",
    "encode",
    "encode_bytes",
]

__version__ = "1.0.0"

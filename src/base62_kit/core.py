"""Core Base62 implementation.

The alphabet is the canonical 0-9A-Za-z ordering.  That ordering is chosen
because it is the de-facto standard used by URL shorteners and because it
keeps the digit characters in their natural order, which makes debugging
encoded values by eye much easier than a shuffled alphabet.

All public functions work on integers and bytes.  Integer encoding uses a
fixed-width, zero-padded representation when a width is supplied; byte
encoding treats the input as a big-endian magnitude so that leading zero
bytes are preserved as leading '0' characters.
"""

from __future__ import annotations

from typing import Union

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
BASE = len(ALPHABET)

# Reverse lookup table built once at import time.  Building it here avoids a
# per-call dict comprehension, which matters because encode/decode are often
# called in tight loops.
_DECODE_TABLE = {char: index for index, char in enumerate(ALPHABET)}


class Base62Error(ValueError):
    """Base class for errors raised by this package."""


class InvalidCharacterError(Base62Error):
    """Raised when decoding a string that contains a non-Base62 character."""


class OverflowError(Base62Error):
    """Raised when a value does not fit into the requested fixed width."""


Number = Union[int, str]


def _check_alphabet(alphabet: str) -> None:
    """Validate a caller-supplied alphabet.

    A custom alphabet must have exactly 62 unique characters, otherwise the
    positional arithmetic in encode/decode would silently produce values that
    cannot be decoded back.
    """
    if len(alphabet) != BASE:
        raise Base62Error(
            "alphabet must contain exactly %d characters, got %d"
            % (BASE, len(alphabet))
        )
    if len(set(alphabet)) != BASE:
        raise Base62Error("alphabet must not contain duplicate characters")


def encode(number: Number, width: int = 0) -> str:
    """Encode a non-negative integer as a Base62 string.

    ``width`` pads the result with leading '0' characters so short identifiers
    have a predictable length.  If the encoded value is longer than ``width``
    an :class:`OverflowError` is raised rather than silently truncating.

    A string input is accepted for convenience and is parsed as a base-10
    integer; this keeps the API symmetric with :func:`decode`, which returns a
    string.
    """
    if isinstance(number, str):
        number = _parse_decimal(number)
    if not isinstance(number, int) or isinstance(number, bool):
        raise TypeError("number must be an int or a decimal string")
    if number < 0:
        raise ValueError("cannot encode a negative number")
    if width < 0:
        raise ValueError("width must not be negative")

    if number == 0:
        digits = ALPHABET[0]
    else:
        digits_list = []
        value = number
        while value > 0:
            value, remainder = divmod(value, BASE)
            digits_list.append(ALPHABET[remainder])
        digits = "".join(reversed(digits_list))

    if width > 0 and len(digits) > width:
        raise OverflowError(
            "value %r needs %d characters, width is %d"
            % (number, len(digits), width)
        )
    return digits.rjust(width, ALPHABET[0])


def decode(text: str) -> str:
    """Decode a Base62 string into a decimal string.

    Returning a string instead of an int keeps the result exact for values
    larger than 64 bits, which is the whole point of using Base62 for opaque
    identifiers.  Callers who want an int can use ``int(decode(s))``.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if text == "":
        raise InvalidCharacterError("cannot decode an empty string")

    value = 0
    for char in text:
        digit = _DECODE_TABLE.get(char)
        if digit is None:
            raise InvalidCharacterError(
                "character %r is not in the Base62 alphabet" % (char,)
            )
        value = value * BASE + digit
    return str(value)


def encode_bytes(data: bytes) -> str:
    """Encode bytes as Base62 preserving leading zero bytes.

    The byte string is interpreted as a big-endian unsigned integer.  Leading
    zero bytes are kept as leading '0' characters so that ``decode_bytes``
    round-trips the original length.  Without this rule a hash with a leading
    zero byte would decode to a shorter byte string, which breaks callers that
    rely on fixed-length digests.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes or bytearray")
    data = bytes(data)
    if not data:
        return ""

    leading_zeros = 0
    for byte in data:
        if byte == 0:
            leading_zeros += 1
        else:
            break

    value = int.from_bytes(data, "big")
    if value == 0:
        return ALPHABET[0] * len(data)

    encoded = encode(value)
    return ALPHABET[0] * leading_zeros + encoded


def decode_bytes(text: str) -> bytes:
    """Decode a Base62 string back into bytes.

    Leading '0' characters are consumed as leading zero bytes, which makes
    this the exact inverse of :func:`encode_bytes`.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if text == "":
        return b""

    leading_zeros = 0
    for char in text:
        if char == ALPHABET[0]:
            leading_zeros += 1
        else:
            break

    value = int(decode(text))
    if value == 0:
        return b"\x00" * leading_zeros

    body = value.to_bytes((value.bit_length() + 7) // 8, "big")
    return b"\x00" * leading_zeros + body


def _parse_decimal(text: str) -> int:
    """Parse a decimal string, rejecting anything that is not all digits.

    ``int()`` accepts underscores and surrounding whitespace; both would make
    the encode/decode round-trip surprising, so they are rejected here.
    """
    if text == "":
        raise ValueError("cannot parse an empty string")
    for char in text:
        if char < "0" or char > "9":
            raise ValueError("decimal string must contain only digits: %r" % (text,))
    return int(text)

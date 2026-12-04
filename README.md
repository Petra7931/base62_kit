# base62_kit

Encode non-negative integers and byte strings as compact, URL-safe Base62 identifiers, and decode them back losslessly.

```python
from base62_kit import encode, decode, encode_bytes, decode_bytes

encode(125)              # '21'
decode('21')             # '125'
encode(125, width=6)     # '000021'
encode_bytes(b'\x00\xff')  # '0f'
decode_bytes('0f')       # b'\x00\xff'
```

## Why this exists

URL shorteners and opaque identifiers need an alphabet that survives being pasted into a query string without escaping. Base62 uses only `0-9`, `A-Z`, and `a-z`, so an encoded value never needs percent-encoding. The trade-off is that Base62 is less compact than Base64 (about 6 bits per character instead of 8), but the resulting strings are safe in every context a URL can appear in and are easy to read aloud.

The alphabet is the canonical `0-9A-Za-z` ordering rather than a shuffled one. A shuffled alphabet would obscure accidental collisions a little, but it makes hand-debugging encoded values painful and breaks compatibility with the many existing Base62 implementations that use this ordering.

## The awkward edge

Leading zero bytes are ambiguous in a pure integer encoding: `b'\x00\x01'` and `b'\x01'` both have the integer value 1. `encode_bytes` resolves this by emitting one leading `'0'` character per leading zero byte, and `decode_bytes` consumes them symmetrically. If you need a fixed-length digest to round-trip, this is what makes it work. If you only care about the numeric value, use `encode`/`decode` instead, which treat `'00'` and `'0'` as the same value.

## API

- `ALPHABET` — the 62-character string `'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'`.
- `BASE` — `62`.
- `encode(number, width=0)` — encode an `int` (or a decimal string) as Base62. `width` left-pads with `'0'`; if the value does not fit, raises `OverflowError`. Negative values and non-integer inputs raise `ValueError`/`TypeError`.
- `decode(text)` — decode a Base62 string to a decimal string. Empty input or characters outside the alphabet raise `InvalidCharacterError`.
- `encode_bytes(data)` — encode `bytes`/`bytearray` as Base62, preserving leading zero bytes.
- `decode_bytes(text)` — inverse of `encode_bytes`.
- `Base62Error` — base class for `InvalidCharacterError` and `OverflowError`.

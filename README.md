# i_so_8859_1_kit

Decode and encode ISO 8859-1 (Latin-1) text with byte-level control.

```python
from i_so_8859_1_kit import decode, encode, EncodeError

assert decode(b"caf\xe9") == "caf\u00e9"
assert encode("caf\u00e9") == b"caf\xe9"

try:
    encode("\u20ac")
except EncodeError as exc:
    print(exc)  # character '\u20ac' (U+20AC) at index 0 is not representable in ISO 8859-1
```

## Why this exists

Python's built-in `bytes.decode("latin-1")` and `str.encode("latin-1")` do
the job, but they route through the global codec registry.  In long-running
processes, test harnesses, or embedded interpreters where codecs can be
registered, replaced, or restricted, that indirection is a liability.  This
library implements the mapping directly: a byte is its own code point, and a
code point is its own byte.  The trade-off is a little less speed for a codec
that cannot be shadowed and that exposes byte-by-byte helpers the built-ins
do not.

## The awkward edge

Latin-1 decoding is *total*: every byte 0x00..0xFF is valid, so `decode`
never fails on bytes.  Encoding is *partial*: code points above U+00FF have
no Latin-1 form, and `encode` raises `EncodeError` for them.  If you need to
round-trip arbitrary Unicode through Latin-1, this is the wrong codec -- use
UTF-8.  `is_encodable(text)` is provided so you can check before encoding.

## API

- `decode(data: bytes | bytearray | memoryview) -> str` -- decode bytes to a
  string.  Every byte is accepted.
- `encode(text: str) -> bytes` -- encode a string to bytes, raising
  `EncodeError` on any character above U+00FF.
- `decode_byte(value: int) -> str` -- decode a single byte value (0..255) to
  a one-character string.  Raises `DecodeError` outside that range or for
  `bool`.
- `encode_char(ch: str) -> int` -- encode a single character to its byte
  value.  Raises `EncodeError` for multi-character strings or characters
  above U+00FF.
- `is_decodable(value: object) -> bool` -- True if `value` is an int in
  0..255 (excluding `bool`).
- `is_encodable(text: str) -> bool` -- True if every character in `text`
  fits in Latin-1; False for non-strings.
- `DecodeError(ValueError)` -- raised by the decode helpers.
- `EncodeError(ValueError)` -- raised by the encode helpers.

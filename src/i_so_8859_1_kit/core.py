"""Core ISO 8859-1 (Latin-1) codec helpers.

Latin-1 is unusual among the ISO 8859 family: every one of the 256 byte
values maps to a Unicode code point (U+0000..U+00FF).  That means decoding
is total -- no byte sequence can fail -- while encoding is partial, because
Unicode code points above U+00FF have no Latin-1 representation.

We implement the mapping directly rather than delegating to ``bytes.decode``
and ``str.encode`` so that the module behaves identically regardless of the
text codec registry, and so we can offer byte-by-byte helpers.
"""

from __future__ import annotations

from typing import Iterable, Union


class DecodeError(ValueError):
    """Raised when a value cannot be interpreted as Latin-1 bytes.

    Latin-1 decoding itself is total for byte values 0..255; this error is
    reserved for inputs that are not valid byte values (for example, an int
    outside the byte range passed to :func:`decode_byte`).
    """


class EncodeError(ValueError):
    """Raised when a character cannot be represented in Latin-1.

    Only code points U+0000..U+00FF exist in the character set; anything
    else is unrepresentable and raises this error.
    """


BytesLike = Union[bytes, bytearray, memoryview]


def decode(data: BytesLike) -> str:
    """Decode ``data`` as ISO 8859-1.

    Every byte 0x00..0xFF maps to the code point of the same numeric value.
    ``bytes``, ``bytearray`` and ``memoryview`` are accepted so callers do
    not have to copy buffers before decoding.
    """
    if isinstance(data, memoryview):
        # memoryview has no direct iteration-to-int in older Pythons; cast to
        # bytes first so the loop below is uniform.
        data = data.tobytes()
    elif isinstance(data, bytearray):
        data = bytes(data)
    elif not isinstance(data, bytes):
        raise TypeError(
            "decode() expects bytes, bytearray or memoryview, got "
            f"{type(data).__name__}"
        )
    return "".join(chr(b) for b in data)


def encode(text: str) -> bytes:
    """Encode ``text`` as ISO 8859-1.

    Raises :class:`EncodeError` if any character lies outside U+0000..U+00FF.
    The error message names the offending character and its code point so
    callers can locate the problem in the source string.
    """
    if not isinstance(text, str):
        raise TypeError(f"encode() expects str, got {type(text).__name__}")
    out = bytearray(len(text))
    for i, ch in enumerate(text):
        cp = ord(ch)
        if cp > 0xFF:
            raise EncodeError(
                f"character {ch!r} (U+{cp:04X}) at index {i} "
                "is not representable in ISO 8859-1"
            )
        out[i] = cp
    return bytes(out)


def decode_byte(value: int) -> str:
    """Decode a single byte value (0..255) to a one-character string.

    ``bool`` is rejected explicitly because in Python ``True == 1`` and
    silently accepting it would let ``decode_byte(True)`` return ``'\\x01'``,
    which is almost never what the caller meant.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        raise DecodeError(f"decode_byte() expects an int, got {type(value).__name__}")
    if not 0 <= value <= 0xFF:
        raise DecodeError(f"byte value out of range: {value}")
    return chr(value)


def encode_char(ch: str) -> int:
    """Encode a single character to its Latin-1 byte value.

    Returns the integer 0..255.  Raises :class:`EncodeError` for characters
    outside the Latin-1 range and :class:`TypeError` for non-string input.
    """
    if not isinstance(ch, str):
        raise TypeError(f"encode_char() expects str, got {type(ch).__name__}")
    if len(ch) != 1:
        raise EncodeError(f"encode_char() expects exactly one character, got {len(ch)}")
    cp = ord(ch)
    if cp > 0xFF:
        raise EncodeError(
            f"character {ch!r} (U+{cp:04X}) is not representable in ISO 8859-1"
        )
    return cp


def is_decodable(value: object) -> bool:
    """Return True if ``value`` is an int in the byte range 0..255.

    This mirrors :func:`decode_byte`: Latin-1 decoding is total over bytes,
    so the only failure mode is a value that is not a byte at all.
    """
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 0xFF


def is_encodable(text: str) -> bool:
    """Return True if every character in ``text`` fits in Latin-1.

    Non-string input returns False rather than raising, so this is safe to
    use as a guard before calling :func:`encode`.
    """
    if not isinstance(text, str):
        return False
    for ch in text:
        if ord(ch) > 0xFF:
            return False
    return True

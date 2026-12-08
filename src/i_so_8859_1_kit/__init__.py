"""ISO 8859-1 (Latin-1) encoding and decoding helpers.

This package exposes a small, dependency-free surface for converting between
Python ``str`` and Latin-1 ``bytes``.  The public names are re-exported here so
that callers can ``from i_so_8859_1_kit import decode, encode, ...``.
"""

from .core import (
    DecodeError,
    EncodeError,
    decode,
    decode_byte,
    encode,
    encode_char,
    is_decodable,
    is_encodable,
)

__all__ = [
    "DecodeError",
    "EncodeError",
    "decode",
    "decode_byte",
    "encode",
    "encode_char",
    "is_decodable",
    "is_encodable",
]

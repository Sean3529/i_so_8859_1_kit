import unittest

from i_so_8859_1_kit import (
    DecodeError,
    EncodeError,
    decode,
    decode_byte,
    encode,
    encode_char,
    is_decodable,
    is_encodable,
)


class DecodeTests(unittest.TestCase):
    def test_ascii_round_trip(self):
        self.assertEqual(decode(b"Hello"), "Hello")

    def test_high_bytes_map_to_latin1(self):
        # 0xE9 is 'e' with acute; 0xFC is 'u' with diaeresis.
        self.assertEqual(decode(b"caf\xe9"), "caf\u00e9")
        self.assertEqual(decode(b"\xfcber"), "\u00fcber")

    def test_all_256_bytes_are_decodable(self):
        raw = bytes(range(256))
        text = decode(raw)
        self.assertEqual(len(text), 256)
        self.assertEqual(ord(text[0]), 0)
        self.assertEqual(ord(text[255]), 255)

    def test_bytearray_and_memoryview_accepted(self):
        self.assertEqual(decode(bytearray(b"abc")), "abc")
        self.assertEqual(decode(memoryview(b"abc")), "abc")

    def test_non_bytes_rejected(self):
        with self.assertRaises(TypeError):
            decode("not bytes")  # type: ignore[arg-type]


class EncodeTests(unittest.TestCase):
    def test_ascii_round_trip(self):
        self.assertEqual(encode("Hello"), b"Hello")

    def test_latin1_round_trip(self):
        self.assertEqual(encode("caf\u00e9"), b"caf\xe9")

    def test_all_256_code_points_encode(self):
        text = "".join(chr(i) for i in range(256))
        self.assertEqual(encode(text), bytes(range(256)))

    def test_out_of_range_raises_enode_error(self):
        with self.assertRaises(EncodeError):
            encode("\u0100")  # A with macron, just past Latin-1

    def test_error_mentions_index(self):
        with self.assertRaises(EncodeError) as ctx:
            encode("ab\u20ac")
        self.assertIn("index 2", str(ctx.exception))

    def test_non_string_rejected(self):
        with self.assertRaises(TypeError):
            encode(b"bytes")  # type: ignore[arg-type]


class SingleValueTests(unittest.TestCase):
    def test_decode_byte_bounds(self):
        self.assertEqual(decode_byte(0), "\x00")
        self.assertEqual(decode_byte(0xFF), "\xff")

    def test_decode_byte_rejects_out_of_range(self):
        with self.assertRaises(DecodeError):
            decode_byte(256)
        with self.assertRaises(DecodeError):
            decode_byte(-1)

    def test_decode_byte_rejects_bool(self):
        # bool is a subclass of int; accepting it would be a silent bug.
        with self.assertRaises(DecodeError):
            decode_byte(True)  # type: ignore[arg-type]

    def test_encode_char(self):
        self.assertEqual(encode_char("A"), 0x41)
        self.assertEqual(encode_char("\u00ff"), 0xFF)

    def test_encode_char_rejects_multichar_and_out_of_range(self):
        with self.assertRaises(EncodeError):
            encode_char("ab")
        with self.assertRaises(EncodeError):
            encode_char("\u0100")

    def test_encode_char_rejects_non_string(self):
        with self.assertRaises(TypeError):
            encode_char(65)  # type: ignore[arg-type]


class PredicateTests(unittest.TestCase):
    def test_is_decodable(self):
        self.assertTrue(is_decodable(0))
        self.assertTrue(is_decodable(255))
        self.assertFalse(is_decodable(256))
        self.assertFalse(is_decodable(-1))
        self.assertFalse(is_decodable(True))
        self.assertFalse(is_decodable("0"))

    def test_is_encodable(self):
        self.assertTrue(is_encodable("caf\u00e9"))
        self.assertTrue(is_encodable(""))
        self.assertFalse(is_encodable("\u20ac"))
        self.assertFalse(is_encodable(b"bytes"))  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()

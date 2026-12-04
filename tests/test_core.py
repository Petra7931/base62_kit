"""Tests for base62_kit.core.

The suite deliberately exercises the awkward cases: the zero value, leading
zero bytes, width padding, overflow, and invalid input.  Every assertion here
matches a behaviour that core.py actually implements.
"""

import unittest

from base62_kit.core import (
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


class TestConstants(unittest.TestCase):
    def test_base_is_sixty_two(self):
        self.assertEqual(BASE, 62)
        self.assertEqual(len(ALPHABET), 62)

    def test_alphabet_has_no_duplicates(self):
        self.assertEqual(len(set(ALPHABET)), 62)

    def test_alphabet_starts_with_digits(self):
        self.assertEqual(ALPHABET[:10], "0123456789")


class TestEncode(unittest.TestCase):
    def test_zero(self):
        self.assertEqual(encode(0), "0")

    def test_small_values(self):
        self.assertEqual(encode(1), "1")
        self.assertEqual(encode(9), "9")
        self.assertEqual(encode(10), "A")
        self.assertEqual(encode(35), "Z")
        self.assertEqual(encode(36), "a")
        self.assertEqual(encode(61), "z")

    def test_rollover(self):
        self.assertEqual(encode(62), "10")
        self.assertEqual(encode(3843), "zz")
        self.assertEqual(encode(3844), "100")

    def test_width_padding(self):
        self.assertEqual(encode(0, width=5), "00000")
        self.assertEqual(encode(1, width=4), "0001")
        self.assertEqual(encode(62, width=4), "0010")

    def test_width_exact_fit(self):
        self.assertEqual(encode(62, width=2), "10")

    def test_width_overflow(self):
        with self.assertRaises(OverflowError):
            encode(3844, width=2)

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            encode(-1)

    def test_negative_width_rejected(self):
        with self.assertRaises(ValueError):
            encode(1, width=-1)

    def test_bool_rejected(self):
        with self.assertRaises(TypeError):
            encode(True)

    def test_float_rejected(self):
        with self.assertRaises(TypeError):
            encode(1.5)

    def test_decimal_string_input(self):
        self.assertEqual(encode("62"), "10")
        self.assertEqual(encode("0"), "0")

    def test_bad_decimal_string(self):
        with self.assertRaises(ValueError):
            encode("1_0")
        with self.assertRaises(ValueError):
            encode("")
        with self.assertRaises(ValueError):
            encode("12a")

    def test_large_value(self):
        big = 2 ** 128 - 1
        encoded = encode(big)
        self.assertEqual(decode(encoded), str(big))


class TestDecode(unittest.TestCase):
    def test_single_characters(self):
        self.assertEqual(decode("0"), "0")
        self.assertEqual(decode("1"), "1")
        self.assertEqual(decode("A"), "10")
        self.assertEqual(decode("z"), "61")

    def test_rollover(self):
        self.assertEqual(decode("10"), "62")
        self.assertEqual(decode("zz"), "3843")

    def test_leading_zeros_do_not_change_value(self):
        self.assertEqual(decode("0010"), "62")
        self.assertEqual(decode("0000"), "0")

    def test_empty_rejected(self):
        with self.assertRaises(InvalidCharacterError):
            decode("")

    def test_invalid_character(self):
        with self.assertRaises(InvalidCharacterError):
            decode("12!")
        with self.assertRaises(InvalidCharacterError):
            decode("a b")

    def test_non_string_rejected(self):
        with self.assertRaises(TypeError):
            decode(123)

    def test_invalid_character_is_base62_error(self):
        self.assertTrue(issubclass(InvalidCharacterError, Base62Error))


class TestRoundTrip(unittest.TestCase):
    def test_assorted_values(self):
        for value in [0, 1, 61, 62, 63, 3843, 3844, 10 ** 9, 2 ** 64, 2 ** 128]:
            with self.subTest(value=value):
                self.assertEqual(decode(encode(value)), str(value))


class TestEncodeBytes(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(encode_bytes(b""), "")

    def test_single_zero_byte(self):
        self.assertEqual(encode_bytes(b"\x00"), "0")

    def test_multiple_zero_bytes(self):
        self.assertEqual(encode_bytes(b"\x00\x00"), "00")

    def test_leading_zero_preserved(self):
        encoded = encode_bytes(b"\x00\x01")
        self.assertEqual(decode_bytes(encoded), b"\x00\x01")

    def test_plain_bytes(self):
        self.assertEqual(decode_bytes(encode_bytes(b"\x01")), b"\x01")

    def test_bytearray_accepted(self):
        self.assertEqual(encode_bytes(bytearray(b"\x01")), encode_bytes(b"\x01"))

    def test_non_bytes_rejected(self):
        with self.assertRaises(TypeError):
            encode_bytes("abc")

    def test_round_trip_various(self):
        samples = [
            b"\x00",
            b"\x00\x00\x00",
            b"\xff",
            b"\x00\xff",
            b"hello world",
            bytes(range(256)),
        ]
        for sample in samples:
            with self.subTest(sample=sample):
                self.assertEqual(decode_bytes(encode_bytes(sample)), sample)


class TestDecodeBytes(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(decode_bytes(""), b"")

    def test_single_zero(self):
        self.assertEqual(decode_bytes("0"), b"\x00")

    def test_multiple_zeros(self):
        self.assertEqual(decode_bytes("000"), b"\x00\x00\x00")

    def test_round_trip_of_one(self):
        self.assertEqual(decode_bytes("1"), b"\x01")

    def test_invalid_character(self):
        with self.assertRaises(InvalidCharacterError):
            decode_bytes("!")

    def test_non_string_rejected(self):
        with self.assertRaises(TypeError):
            decode_bytes(123)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Unit tests for the protocol core; no serial port is required."""

import unittest

from idec_plc_emulator import ACK, Emulator, xor_bcc


def request(command: str, dtype: str, payload: str, device: str = "FF") -> bytes:
    body = f"{device}0{command}{dtype}{payload}".encode("ascii")
    framed = b"\x05" + body
    return framed + f"{xor_bcc(framed):02X}".encode("ascii") + b"\r"


def response_data(frame: bytes) -> bytes:
    assert frame[0] == ACK
    assert xor_bcc(frame[:-3]) == int(frame[-3:-1], 16)
    return frame[4:-3]


class EmulatorTests(unittest.TestCase):
    def setUp(self):
        self.emulator = Emulator({"registers": {"D100": 250, "X0": 1}})

    def test_word_read_and_write(self):
        result = self.emulator.handle(request("R", "D", "010002"))
        self.assertEqual(response_data(result), b"00FA")
        self.emulator.handle(request("W", "D", "0100021234"))
        result = self.emulator.handle(request("R", "D", "010002"))
        self.assertEqual(response_data(result), b"1234")

    def test_block_round_trip(self):
        self.emulator.handle(request("W", "D", "0200041234ABCD"))
        result = self.emulator.handle(request("R", "D", "020004"))
        self.assertEqual(response_data(result), b"1234ABCD")

    def test_bit_round_trip(self):
        self.assertEqual(response_data(self.emulator.handle(request("R", "x", "0000"))), b"1")
        self.emulator.handle(request("W", "y", "00031"))
        self.assertEqual(response_data(self.emulator.handle(request("R", "y", "0003"))), b"1")

    def test_force_sequence(self):
        self.emulator.handle(request("W", "O", "1"))
        self.emulator.handle(request("W", "]", "00031"))
        self.emulator.handle(request("W", "^", "00031"))
        self.assertTrue(self.emulator.memory.force_enabled)
        self.assertEqual(self.emulator.memory.read_bit("y", 3), 1)


if __name__ == "__main__":
    unittest.main()

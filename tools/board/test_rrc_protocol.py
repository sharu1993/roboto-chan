"""Unit tests for rrc_protocol (no hardware needed)."""

from rrc_protocol import build_frame, crc8_maxim, describe, FrameParser


def test_crc_standard_check_value():
    # Published check value of CRC-8/MAXIM for the ASCII string 123456789.
    assert crc8_maxim(b'123456789') == 0xA1


def test_round_trip_with_noise_and_split_reads():
    battery = build_frame(0, bytes([0x04, 0x10, 0x1F]))  # 0x1F10 = 7952 mV
    key = build_frame(6, bytes([1, 0x20]))
    stream = b'\x00\xaa\x13' + battery + b'\xaa' + key
    parser = FrameParser()
    frames = []
    for i in range(0, len(stream), 3):
        frames += parser.feed(stream[i:i + 3])
    assert frames == [(0, bytes([0x04, 0x10, 0x1F])), (6, bytes([1, 0x20]))]
    assert 'battery 7952 mV' in describe(*frames[0])


def test_bad_crc_is_dropped():
    frame = bytearray(build_frame(0, bytes([0x04, 0x10, 0x1F])))
    frame[-1] ^= 0xFF
    parser = FrameParser()
    assert parser.feed(bytes(frame)) == []
    assert parser.bad_crc == 1

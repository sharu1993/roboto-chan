"""Frame format of the RasAdapter5A expansion board's serial link.

Written from our protocol notes in docs/HARDWARE-REFERENCES.md.
Pure Python, standard library only, no I/O: safe to import anywhere.

Frame (both directions):
    0xAA 0x55 FUNC LEN DATA[LEN] CRC
CRC is CRC-8/MAXIM (Dallas 1-Wire) over FUNC, LEN and DATA.
"""

import struct

HEADER = b'\xaa\x55'

FUNC_NAMES = {
    0: 'SYS',
    1: 'LED',
    2: 'BUZZER',
    3: 'MOTOR',
    4: 'PWM_SERVO',
    5: 'BUS_SERVO',
    6: 'KEY',
    7: 'IMU',
    8: 'GAMEPAD',
    9: 'SBUS',
    10: 'OLED',
    11: 'RGB',
}
FUNC_LIMIT = 12  # function bytes at or above this are not valid

SYS_BATTERY = 0x04


def crc8_maxim(data):
    """Return the CRC-8/MAXIM of data (reflected poly 0x8C, init 0)."""
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x01:
                crc = (crc >> 1) ^ 0x8C
            else:
                crc >>= 1
    return crc


def build_frame(func, data):
    """Return the bytes of one frame for function func with payload data."""
    data = bytes(data)
    if not 0 <= func < FUNC_LIMIT:
        raise ValueError('bad function %r' % func)
    if len(data) > 255:
        raise ValueError('payload too long')
    body = bytes([func, len(data)]) + data
    return HEADER + body + bytes([crc8_maxim(body)])


class FrameParser:
    """Turn a stream of bytes from the board into (func, payload) frames."""

    def __init__(self):
        self._buf = bytearray()
        self.bad_crc = 0

    def feed(self, chunk):
        """Add bytes; return a list of complete, CRC-checked frames."""
        self._buf.extend(chunk)
        frames = []
        while True:
            start = self._buf.find(HEADER)
            if start < 0:
                # keep a trailing 0xAA in case the 0x55 is still coming
                del self._buf[:-1 if self._buf.endswith(b'\xaa') else None]
                return frames
            del self._buf[:start]
            if len(self._buf) < 4:
                return frames
            func, length = self._buf[2], self._buf[3]
            if func >= FUNC_LIMIT:
                del self._buf[:1]
                continue
            end = 4 + length + 1
            if len(self._buf) < end:
                return frames
            body = bytes(self._buf[2:end - 1])
            if crc8_maxim(body) == self._buf[end - 1]:
                frames.append((func, bytes(self._buf[4:end - 1])))
                del self._buf[:end]
            else:
                self.bad_crc += 1
                del self._buf[:1]


def describe(func, payload):
    """Return a short human-readable line for a received frame."""
    name = FUNC_NAMES.get(func, '?')
    text = '%s(%d) len=%d %s' % (name, func, len(payload), payload.hex(' '))
    if func == 0 and len(payload) == 3 and payload[0] == SYS_BATTERY:
        millivolts = struct.unpack('<H', payload[1:])[0]
        text += '  -> battery %d mV' % millivolts
    elif func == 6 and len(payload) == 2:
        text += '  -> key %d event 0x%02x' % (payload[0], payload[1])
    return text

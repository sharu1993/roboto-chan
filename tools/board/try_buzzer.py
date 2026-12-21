#!/usr/bin/env python3
"""Stage 2 part test: one short beep from the expansion board's buzzer.

Sends exactly ONE frame (function 2, BUZZER) and nothing else, so it
cannot move a motor or servo. Safe in USB mode (board switch OFF).
Standard library only. Named try_*.py so pytest never runs it.

Usage (inside scripts/pi-hw-shell.sh, from /Blackbox/tools/board):
    python3 try_buzzer.py [frequency_hz] [on_ms]
Defaults: 2000 Hz for 100 ms, played once.
"""

import os
import struct
import sys
import termios

from rrc_protocol import build_frame

DEVICE = '/dev/ttyAMA0'
BAUD = termios.B1000000
FUNC_BUZZER = 2


def open_write_only(device):
    """Open device write-only in raw mode at 1,000,000 baud, 8N1."""
    fd = os.open(device, os.O_WRONLY | os.O_NOCTTY)
    attrs = termios.tcgetattr(fd)
    attrs[0] = 0                                        # iflag: raw
    attrs[1] = 0                                        # oflag: raw
    attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL  # 8N1
    attrs[3] = 0                                        # lflag: raw
    attrs[4] = BAUD                                     # ispeed
    attrs[5] = BAUD                                     # ospeed
    termios.tcsetattr(fd, termios.TCSANOW, attrs)
    return fd


def main():
    freq = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    on_ms = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    if not 100 <= freq <= 5000:
        sys.exit('frequency must be 100-5000 Hz')
    if not 10 <= on_ms <= 1000:
        sys.exit('on time must be 10-1000 ms')
    off_ms, repeat = 100, 1
    payload = struct.pack('<HHHH', freq, on_ms, off_ms, repeat)
    frame = build_frame(FUNC_BUZZER, payload)
    print('sending %s  (BUZZER %d Hz, %d ms, once)'
          % (frame.hex(' '), freq, on_ms))
    fd = open_write_only(DEVICE)
    try:
        os.write(fd, frame)
        termios.tcdrain(fd)                             # wait until sent
    finally:
        os.close(fd)
    print('sent. Did you hear a beep?')


if __name__ == '__main__':
    main()

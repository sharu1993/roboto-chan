#!/usr/bin/env python3
"""Listen to the expansion board's serial link and print what it sends.

READ ONLY: the port is opened for reading and nothing is ever written,
so this cannot move a motor or servo. Standard library only.

Usage (inside scripts/pi-hw-shell.sh):
    python3 tools/board/board_listen.py [seconds] [device]
Defaults: 10 seconds, /dev/ttyAMA0, 1,000,000 baud, 8N1.
"""

import os
import sys
import termios
import time

from rrc_protocol import describe, FrameParser

BAUD = termios.B1000000


def open_read_only(device):
    """Open device read-only in raw mode at 1,000,000 baud, 8N1."""
    fd = os.open(device, os.O_RDONLY | os.O_NOCTTY)
    attrs = termios.tcgetattr(fd)
    attrs[0] = 0                                        # iflag: raw
    attrs[1] = 0                                        # oflag: raw
    attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL  # 8N1
    attrs[3] = 0                                        # lflag: raw
    attrs[4] = BAUD                                     # ispeed
    attrs[5] = BAUD                                     # ospeed
    attrs[6][termios.VMIN] = 0
    attrs[6][termios.VTIME] = 1                         # 0.1 s read timeout
    termios.tcsetattr(fd, termios.TCSANOW, attrs)
    termios.tcflush(fd, termios.TCIFLUSH)
    return fd


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
    device = sys.argv[2] if len(sys.argv) > 2 else '/dev/ttyAMA0'
    fd = open_read_only(device)
    parser = FrameParser()
    total = 0
    frames = 0
    print('listening on %s for %.0f s (read only)' % (device, seconds))
    end = time.monotonic() + seconds
    try:
        while time.monotonic() < end:
            chunk = os.read(fd, 256)
            if not chunk:
                continue
            total += len(chunk)
            for func, payload in parser.feed(chunk):
                frames += 1
                print('%8.3f  %s' % (seconds - (end - time.monotonic()),
                                     describe(func, payload)))
    finally:
        os.close(fd)
    print('done: %d bytes, %d good frames, %d bad CRC'
          % (total, frames, parser.bad_crc))


if __name__ == '__main__':
    main()

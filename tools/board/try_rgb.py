#!/usr/bin/env python3
"""Stage 2 part test: cycle the expansion board's two RGB LEDs.

Sends only RGB frames (function 11): red, green, blue on both LEDs,
then each LED alone, then OFF. Nothing else is sent, so no motor or
servo can move. Safe in USB mode. Standard library only.
Named try_*.py so pytest never runs it.

Usage (inside scripts/pi-hw-shell.sh, from /Blackbox/tools/board):
    python3 try_rgb.py
"""

import os
import termios
import time

from rrc_protocol import build_frame
from try_buzzer import DEVICE, open_write_only

FUNC_RGB = 11
SUB_SET = 0x01
LEVEL = 100          # 0-255; moderate brightness
STEP_SECONDS = 1.0


def rgb_frame(pixels):
    """Build one RGB frame. pixels: list of (led 1 or 2, r, g, b)."""
    payload = [SUB_SET, len(pixels)]
    for led, r, g, b in pixels:
        if led not in (1, 2):
            raise ValueError('led must be 1 or 2')
        payload += [led - 1, r, g, b]  # LED index is 0-based on the wire
    return build_frame(FUNC_RGB, payload)


STEPS = [
    ('both red', [(1, LEVEL, 0, 0), (2, LEVEL, 0, 0)]),
    ('both green', [(1, 0, LEVEL, 0), (2, 0, LEVEL, 0)]),
    ('both blue', [(1, 0, 0, LEVEL), (2, 0, 0, LEVEL)]),
    ('LED 1 white, LED 2 off', [(1, LEVEL, LEVEL, LEVEL), (2, 0, 0, 0)]),
    ('LED 1 off, LED 2 white', [(1, 0, 0, 0), (2, LEVEL, LEVEL, LEVEL)]),
]
ALL_OFF = [(1, 0, 0, 0), (2, 0, 0, 0)]


def send(fd, frame):
    os.write(fd, frame)
    termios.tcdrain(fd)


def main():
    fd = open_write_only(DEVICE)
    try:
        for name, pixels in STEPS:
            frame = rgb_frame(pixels)
            print('%-24s %s' % (name, frame.hex(' ')))
            send(fd, frame)
            time.sleep(STEP_SECONDS)
    finally:
        send(fd, rgb_frame(ALL_OFF))        # always end with the LEDs off
        print('%-24s sent' % 'both off')
        os.close(fd)
    print('done. Note which LED lit for "LED 1" and "LED 2".')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Stage 2 part test: print K1 and K2 button presses.

K1 = GPIO13, K2 = GPIO23 on /dev/gpiochip4 (found with gpiomon, Dec 21).
The pins are requested as INPUTS with the Pi's internal pull-up, so
nothing is driven. Pressed reads 0. A change must hold for 20 ms before
it counts (debouncing). Works with python3-libgpiod version 1 or 2.
Named try_*.py so pytest never runs it.

Usage (inside scripts/pi-hw-shell.sh, from /Blackbox/tools/board):
    python3 try_buttons.py [seconds]
"""

import sys
import time

import gpiod

CHIP = '/dev/gpiochip4'
BUTTONS = {13: 'K1', 23: 'K2'}
DEBOUNCE_S = 0.020
POLL_S = 0.005
CONSUMER = 'roboto-try-buttons'


def open_inputs():
    """Request the button lines as pulled-up inputs; return a reader."""
    offsets = list(BUTTONS)
    if hasattr(gpiod, 'request_lines'):                 # libgpiod v2
        settings = gpiod.LineSettings(
            direction=gpiod.line.Direction.INPUT,
            bias=gpiod.line.Bias.PULL_UP)
        request = gpiod.request_lines(
            CHIP, consumer=CONSUMER, config={tuple(offsets): settings})

        def read():
            values = request.get_values(offsets)
            return [int(v == gpiod.line.Value.ACTIVE) for v in values]
        return read, request.release
    chip = gpiod.Chip(CHIP)                             # libgpiod v1
    lines = chip.get_lines(offsets)
    lines.request(consumer=CONSUMER, type=gpiod.LINE_REQ_DIR_IN,
                  flags=gpiod.LINE_REQ_FLAG_BIAS_PULL_UP)

    def release():
        lines.release()
        chip.close()
    return lines.get_values, release


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 15.0
    read, release = open_inputs()
    names = list(BUTTONS.values())
    stable = read()                 # 1 = released (pulled up), 0 = pressed
    candidate = list(stable)
    since = [time.monotonic()] * len(stable)
    print('press K1 and K2 for %.0f s (1 = released, 0 = pressed)' % seconds)
    print('start: ' + ', '.join('%s=%d' % p for p in zip(names, stable)))
    try:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            now = time.monotonic()
            for i, value in enumerate(read()):
                if value != candidate[i]:
                    candidate[i], since[i] = value, now
                elif value != stable[i] and now - since[i] >= DEBOUNCE_S:
                    stable[i] = value
                    print('%8.3f  %s %s' % (seconds - (end - now), names[i],
                                            'pressed' if value == 0
                                            else 'released'))
            time.sleep(POLL_S)
    finally:
        release()
    print('done.')


if __name__ == '__main__':
    main()

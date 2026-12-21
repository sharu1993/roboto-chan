#!/usr/bin/env python3
"""Stage 2 part test: read the glowing ultrasonic sensor over I2C.

Reads the distance about 4 times a second for 10 seconds and colors the
sensor's two eyes by distance: red under 15 cm, yellow under 40 cm,
green beyond. Ends with the eyes off. Talks only to I2C address 0x77 on
/dev/i2c-1; nothing on the serial link, so nothing can move.
Standard library only. Named try_*.py so pytest never runs it.

Usage (inside scripts/pi-hw-shell.sh, from /Blackbox/tools/board):
    python3 try_sonar.py [seconds]
"""

import fcntl
import os
import sys
import time

BUS = '/dev/i2c-1'
ADDRESS = 0x77
I2C_SLAVE = 0x0703           # Linux ioctl: set the device address

REG_DISTANCE = 0             # 2 bytes, little-endian, millimeters
REG_RGB_MODE = 2             # 0 = solid color, 1 = breathing
REG_LED_A = 3                # R, G, B in registers 3, 4, 5
REG_LED_B = 6                # R, G, B in registers 6, 7, 8
MAX_MM = 5000                # Hiwonder's code caps readings here

LEVEL = 80
RED = (LEVEL, 0, 0)
YELLOW = (LEVEL, LEVEL, 0)
GREEN = (0, LEVEL, 0)
OFF = (0, 0, 0)


def open_sonar():
    fd = os.open(BUS, os.O_RDWR)
    fcntl.ioctl(fd, I2C_SLAVE, ADDRESS)
    return fd


def read_distance_mm(fd):
    """Select the distance register, then read its 2 bytes."""
    os.write(fd, bytes([REG_DISTANCE]))
    low, high = os.read(fd, 2)
    return min(low | (high << 8), MAX_MM)


def set_eyes(fd, color):
    """Set both eyes to one solid color, one register at a time."""
    os.write(fd, bytes([REG_RGB_MODE, 0]))
    for start in (REG_LED_A, REG_LED_B):
        for offset, value in enumerate(color):
            os.write(fd, bytes([start + offset, value]))


def color_for(mm):
    if mm < 150:
        return RED, 'red'
    if mm < 400:
        return YELLOW, 'yellow'
    return GREEN, 'green'


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
    fd = open_sonar()
    last = None
    try:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            mm = read_distance_mm(fd)
            color, name = color_for(mm)
            if color != last:
                set_eyes(fd, color)
                last = color
            print('%5d mm  (%5.1f cm)  eyes %s' % (mm, mm / 10, name))
            time.sleep(0.25)
    finally:
        set_eyes(fd, OFF)                   # always end with the eyes off
        os.close(fd)
    print('done. Move your hand in front of the sensor to see it change.')


if __name__ == '__main__':
    main()

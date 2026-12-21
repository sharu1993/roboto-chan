#!/usr/bin/env python3
"""Stage 2 part test: discover how the 4-channel line follower reports.

*** NOT TESTED YET *** (Dec 21): needs white paper and black tape.
See TODO.md, "Hardware discovery".

The sensor answers at I2C address 0x78, but its register layout isn't in
Hiwonder's public docs. So this only READS: for registers 0-3 it sends
the register number (to choose what to read), reads one byte back and
prints it in binary. Slide the sensor, about 1 cm above white paper,
across a dark line: the bits that flip, one per sensor, show the layout.
No other writes, nothing on the serial link, nothing can move.
Standard library only. Named try_*.py so pytest never runs it.

Usage (inside scripts/pi-hw-shell.sh, from /Blackbox/tools/board):
    python3 try_line_follower.py [seconds]
"""

import fcntl
import os
import sys
import time

BUS = '/dev/i2c-1'
ADDRESS = 0x78
I2C_SLAVE = 0x0703           # Linux ioctl: set the device address
REGISTERS = range(4)


def read_register(fd, register):
    """Choose a register, then read one byte from it."""
    os.write(fd, bytes([register]))
    return os.read(fd, 1)[0]


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 15.0
    fd = os.open(BUS, os.O_RDWR)
    fcntl.ioctl(fd, I2C_SLAVE, ADDRESS)
    print('reg:  ' + '  '.join('%8d' % r for r in REGISTERS))
    last = None
    try:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            values = tuple(read_register(fd, r) for r in REGISTERS)
            if values != last:              # print only when something changes
                print('bits: ' + '  '.join('{:08b}'.format(v) for v in values))
                last = values
            time.sleep(0.05)
    finally:
        os.close(fd)
    print('done. Which bits changed as each sensor crossed the line?')


if __name__ == '__main__':
    main()

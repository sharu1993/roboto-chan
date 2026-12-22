#!/usr/bin/env bash
# Run ON THE PI. Opens a shell in the dev container with access to the
# expansion board's serial port, the I2C bus, the header GPIO and the USB
# camera, and nothing else.
#   /dev/ttyAMA0  serial link to the expansion board (GPIO 14/15, UART0)
#   /dev/i2c-1    I2C bus for the sonar and line follower
#   /dev/gpiochip4  Pi 5 header GPIO (buttons K1 = GPIO13, K2 = GPIO23)
#   /dev/video0   USB camera (icSpring 32e6:9005)
# The container user ryu is added, by number, to whatever groups own these
# devices on the Pi (dialout for serial and GPIO, i2c for I2C, video for the camera),
# read from the devices themselves. No --privileged, no network ports.
# Usage: ./scripts/pi-hw-shell.sh
set -euo pipefail

REPO="$HOME/roboto-chan"
DEVICES=(/dev/ttyAMA0 /dev/i2c-1 /dev/gpiochip4 /dev/video0)

ARGS=()
for dev in "${DEVICES[@]}"; do
    ARGS+=(--device "$dev")
done
for gid in $(stat -c %g "${DEVICES[@]}" | sort -u); do
    ARGS+=(--group-add "$gid")
done

sudo docker run --rm -it --name roboto-hw \
    "${ARGS[@]}" \
    -v "$REPO:/Blackbox" \
    roboto-chan-dev \
    bash

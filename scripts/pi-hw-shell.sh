#!/usr/bin/env bash
# Run ON THE PI. Opens a shell in the dev container with access to the
# expansion board's serial port and the I2C bus, and nothing else.
#   /dev/ttyAMA0  serial link to the expansion board (GPIO 14/15, UART0)
#   /dev/i2c-1    I2C bus for the sonar and line follower
# Both are group "dialout" (gid 20) on the Pi, so the container user ryu is
# added to that group by number. No --privileged, no network ports.
# Usage: ./scripts/pi-hw-shell.sh
set -euo pipefail

REPO="$HOME/roboto-chan"
DIALOUT_GID="$(getent group dialout | cut -d: -f3)"

sudo docker run --rm -it --name roboto-hw \
    --device /dev/ttyAMA0 \
    --device /dev/i2c-1 \
    --group-add "$DIALOUT_GID" \
    -v "$REPO:/Blackbox" \
    roboto-chan-dev \
    bash

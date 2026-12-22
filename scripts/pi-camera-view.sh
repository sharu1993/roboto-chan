#!/usr/bin/env bash
# Run ON THE PI. Live camera view for Lichtblick on the Mac.
# Starts our camera node (roboto_camera) plus foxglove_bridge, exactly as
# locked down as scripts/pi-debug.sh: port 8765 published only on BIND_IP
# (the Ethernet link to the Mac by default), and the bridge is read-only.
# Only the camera (/dev/video0) is passed into the container.
# In Lichtblick: open ws://<BIND_IP>:8765, add an Image panel on
# /camera/image/compressed and a Plot panel on /camera/sharpness/data.
# Usage: ./scripts/pi-camera-view.sh [BIND_IP]   (default 192.168.2.2)
set -euo pipefail

BIND_IP="${1:-192.168.2.2}"
REPO="$HOME/roboto-chan"
CAMERA=/dev/video0

sudo docker run --rm -it --name roboto-camera \
    -p "$BIND_IP:8765:8765" \
    --device "$CAMERA" \
    --group-add "$(stat -c %g "$CAMERA")" \
    -v "$REPO:/Blackbox" \
    roboto-chan-dev \
    bash -c '
        source /opt/ros/jazzy/setup.bash
        cd /Blackbox/ros2_ws
        colcon build
        source install/setup.bash
        ros2 run roboto_camera camera_node &
        exec ros2 run foxglove_bridge foxglove_bridge --ros-args \
            -p port:=8765 \
            -p address:=0.0.0.0 \
            -p "capabilities:=[connectionGraph]"
    '

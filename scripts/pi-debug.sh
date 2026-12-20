#!/usr/bin/env bash
# Run ON THE PI. Starts the hello node plus foxglove_bridge so the Mac can
# watch ROS topics in Lichtblick at ws://<BIND_IP>:8765.
# Security: the port is published only on BIND_IP (the Ethernet link to the
# Mac by default), and the bridge is read-only: viewers can see topics and
# the node graph, but cannot publish, call services or change parameters.
# Usage: ./scripts/pi-debug.sh [BIND_IP]   (default 192.168.2.2)
set -euo pipefail

BIND_IP="${1:-192.168.2.2}"
REPO="$HOME/roboto-chan"

sudo docker run --rm -it --name roboto-debug \
    -p "$BIND_IP:8765:8765" \
    -v "$REPO:/Blackbox" \
    roboto-chan-dev \
    bash -c '
        source /opt/ros/jazzy/setup.bash
        cd /Blackbox/ros2_ws
        colcon build
        source install/setup.bash
        ros2 run roboto_hello hello_node &
        exec ros2 run foxglove_bridge foxglove_bridge --ros-args \
            -p port:=8765 \
            -p address:=0.0.0.0 \
            -p "capabilities:=[connectionGraph]"
    '

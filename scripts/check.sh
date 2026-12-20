#!/usr/bin/env bash
# Clean build of the ROS 2 workspace plus every test (unit + lint).
# Runs INSIDE the dev container. Builds into /tmp so your own
# ros2_ws/build, install and log folders are never touched.
set -eo pipefail

WS=/Blackbox/ros2_ws
OUT=/tmp/roboto-check
rm -rf "$OUT"

# ROS's setup script trips over strict mode, so source it before set -u.
source /opt/ros/jazzy/setup.bash
set -u

export PYTHONDONTWRITEBYTECODE=1
cd "$WS"

echo "==> colcon build"
colcon --log-base "$OUT/log" build \
    --build-base "$OUT/build" --install-base "$OUT/install"

echo "==> colcon test"
colcon --log-base "$OUT/log" test \
    --build-base "$OUT/build" --install-base "$OUT/install" \
    --pytest-args -p no:cacheprovider

echo "==> results"
colcon --log-base "$OUT/log" test-result --test-result-base "$OUT/build" --verbose
echo "==> all checks passed"

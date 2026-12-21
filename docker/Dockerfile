# Roboto-chan dev image: ROS 2 Jazzy on Ubuntu 24.04.
# The official image is multi-arch, so this builds natively for ARM64
# on an Apple silicon Mac and on the Raspberry Pi 5.
# Pinned by digest so the base never changes silently. Update it on purpose.
FROM ros:jazzy-ros-base-noble@sha256:72ddfbf080e5aa3f12270626523dbfd8f38a2becb494ef19d40850196bf33adb

ENV DEBIAN_FRONTEND=noninteractive

# Keep ROS 2 discovery on this machine only. Open it up deliberately when
# the Mac and the robot need to talk.
ENV ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-colcon-common-extensions \
        python3-pytest \
        python3-opencv \
        ros-jazzy-foxglove-bridge \
        build-essential \
        cmake \
        git \
    && rm -rf /var/lib/apt/lists/*

# GPIO access (buttons K1/K2), added in Stage 2. Kept as its own layer so
# adding it doesn't re-download the packages above.
RUN apt-get update && apt-get install -y --no-install-recommends \
        python3-libgpiod \
    && rm -rf /var/lib/apt/lists/*

# Rename the base image's non-root "ubuntu" user (uid 1000) to "ryu",
# and create the workspace folder owned by that user. No password, no sudo:
# the base user comes in groups like sudo and adm, so strip every extra
# group and lock the password. Hardware groups are added at run time,
# by number, only for the devices a script passes in.
RUN usermod -l ryu -d /home/ryu -m ubuntu \
 && groupmod -n ryu ubuntu \
 && usermod -G '' ryu \
 && passwd -l ryu \
 && mkdir -p /Blackbox \
 && chown ryu:ryu /Blackbox

USER ryu
WORKDIR /Blackbox

# Source ROS in every interactive shell, plus our workspace once it's built.
RUN echo 'source /opt/ros/jazzy/setup.bash' >> ~/.bashrc \
 && echo '[ -f /Blackbox/ros2_ws/install/setup.bash ] && source /Blackbox/ros2_ws/install/setup.bash' >> ~/.bashrc

CMD ["bash"]

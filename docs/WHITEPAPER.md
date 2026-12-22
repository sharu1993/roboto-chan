# Roboto-chan White Paper

A running record of the decisions behind Roboto-chan: what we chose, why, and when.
Update this file in the same commit as any change that makes or reverses a decision.

## 1. Goal and hardware
- **Goal:** build a robot on the Hiwonder TurboPi kit, writing everything ourselves with ROS 2, Python, C++ and OpenCV. Personal use only; not shared or sold.
- **Brain:** Raspberry Pi 5, 8 GB, on Hiwonder's **RasAdapter5A V1.1** expansion board. Kit edition: **Standard** (no voice module). Parts list in `INVENTORY.md`. *(Dec 20)*
- **ROS version:** ROS 2 Jazzy on Ubuntu 24.04. ROS 1 does not support the Pi 5. *(Dec 19, 2026)*
- **Navigation:** 2D lidar plus an IMU for roaming (Stage 7), rather than camera-only SLAM. *(Dec 19)*

## 2. Product requirements *(Dec 19)*
- One git repo holds everything.
- Build output flashes simply to an SD card; updates are a copy of new build output.
- Power on and everything works.
- A debug mode for unit and targeted tests.
- Updates over the LAN.
- Docker for packaging.

## 3. Repository and workflow
- **Host:** private GitHub repo `sharu1993/roboto-chan`, using SHA-256 commit IDs. *(Dec 19)*
- **Branches:** all work happens on `work-branch`. Nothing is committed to `main` directly; `main` changes only through pull requests. *(Dec 19)*
- **Authorship:** commits name only the owner. No AI co-author lines. *(Dec 19)*
- **Review:** changes are written into the local folder for review in VS Code. Every commit and its exact message is approved before committing. Downloads and installs need approval first. *(Dec 19)*
- **License:** Proprietary. *(Dec 19)*
- **Roadmap:** seven stages, each ending in a test on the real robot. See `ROADMAP.md`. *(Dec 19)*

## 4. Development environment (Stage 1)
- **Docker image** (`docker/Dockerfile`), same image on the Mac and the Pi:
  - Base `ros:jazzy-ros-base-noble`, **pinned by digest** so it never changes silently. Bump it on purpose, as a reviewed commit.
  - Non-root user **`ryu`**, no password, no sudo.
  - Workspace mounted at **`/Blackbox`** inside the container.
  - `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`: ROS traffic stays on the machine unless deliberately opened.
- **VS Code dev container** (`.devcontainer/devcontainer.json`): opens the repo inside the image. Git credentials, SSH and GPG agents are not shared into the container; commits and pushes happen on the Mac.
- **`.dockerignore`** keeps `.git`, secrets, build output and images out of every build.
- **Tests:** pytest unit tests plus the `flake8` and `pep257` linters. No copyright-header check (personal project).
- **No GitHub CI for now.** `scripts/check.sh` does a clean build and runs every test; a git **pre-push hook** (`.githooks/pre-push`, enabled with `core.hooksPath`) runs it in the container and blocks failed pushes. GitHub CI is revisited at Stage 4. *(Dec 19)*
- **First package:** `roboto_hello`, a hello-world node publishing on `/hello`, used to prove the toolchain end to end.

## 5. Raspberry Pi setup (manual, until the Stage 4 image) *(Dec 20)*
- **OS:** Ubuntu Server 24.04 LTS (64-bit), flashed with Raspberry Pi Imager to a 256 GB microSD.
- **Hostname** `miniryu`, user `ryu`.
- **SSH:** a dedicated key (`~/.ssh/roboto_pi` on the Mac, with a passphrase). Password and keyboard-interactive login are off and root login is disabled, in `/etc/ssh/sshd_config.d/01-hardening.conf`. Verified that password logins are refused.
- **Networking:** extra Wi-Fi networks in `/etc/netplan/60-extra-wifi.yaml` (root-only permissions). Ethernet DHCP in `/etc/netplan/70-ethernet.yaml`. Bench setup uses the Mac's Internet Sharing over an Ethernet adapter, with the Pi at `192.168.2.2`. Networks with client isolation can't be used, because the Mac can't reach the Pi on them.
- **Power on the bench:** USB-C supply, with the robot's battery switched off.
- **Docker:** installed from Docker's official apt repository. `ryu` is **not** in the `docker` group, because that group is root-equivalent; Docker is run with `sudo`.
- **Deploying code:** `git archive work-branch | ssh ... tar -x` from the Mac. Only committed files go over, and no GitHub credentials ever live on the Pi.

## 6. Debugging the Pi from the Mac *(Dec 20)*
- **Choice:** a visual bridge. `foxglove_bridge` runs on the Pi and serves ROS topics over one WebSocket port (8765). The Mac views them in **Lichtblick**, an open-source desktop viewer that needs no account.
- **Why:** Docker Desktop runs containers inside a hidden VM on the Mac, which blocks the Pi's replies to ROS's default DDS traffic. A single TCP connection avoids that and needs no ROS install on the Mac.
- **Rejected for now:** Zenoh middleware (more setup, changes the base image) and DDS static peers (likely blocked by Docker Desktop's networking).
- **Security:** the bridge has no login, so it is exposed only on the Ethernet link to the Mac, and set to read-only (no publishing, services or parameter changes from the viewer) unless deliberately enabled.
- **How to use:** copy the code to the Pi, rebuild the image there, then run `./scripts/pi-debug.sh` on the Pi. In Lichtblick on the Mac, open a connection to `ws://192.168.2.2:8765`. Pass a different address as the script's first argument if the Pi's Ethernet address changes.

## 7. Bench safety, power and Pi interfaces (Stage 2) *(Dec 20)*
- **USB mode (default):** the Pi runs from a USB-C supply (a 45W charger; the Pi reports `max_current` 5000, so its USB ports get full current) and the expansion board's switch is **OFF**. Used for software, sensor, camera and protocol work. Motors and servos don't move.
- **Battery mode (motor and servo tests only):** unplug the USB-C supply first, then switch the board **ON**.
- **Never both at once** until Hiwonder's docs show how the board shares power with the Pi. Two sources at once could back-feed one into the other.
- **Motor tests:** the chassis sits on a box with the wheels in the air, servo arms are clear, and a hand stays near the switch, which is the emergency stop. Low speeds and short runs.
- **Found on the bench (Dec 20):** with USB-C unplugged and the switch ON, the board powers the Pi from the battery (it boots and SSH works). The I2C sensor ports also work on USB-C power alone (sonar and line follower both answer), so sensor and camera work stays in USB mode. Battery mode is only needed for motors and servos.
- **Batteries:** 2x 18650 cells, 3.7V 2200mAh each (about 8.4V full, 7.4V nominal). Charged with the kit charger, never unattended.
- **Stop at once** if anything gets hot, smells, or the Pi reports undervoltage.
- **Why:** nothing is known yet about how the board handles power, so the safe default is one source at a time and nothing able to move off the bench.

- **Pi interfaces:** I2C was already on (`dtparam=i2c_arm=on`, `/dev/i2c-1`). For the board's serial link, `dtparam=uart0=on` was added to `/boot/firmware/config.txt`, so GPIO 14/15 is `/dev/ttyAMA0`. The Linux console moved off those pins to the Pi 5's separate debug port (`console=ttyAMA10,115200` in `cmdline.txt`), so nothing but our code talks to the board, and a rescue console stays available. Backups: `*.bak` next to both files. `i2c-tools` installed on the Pi for bus scans.
- **Container hardware access:** `scripts/pi-hw-shell.sh` passes in only `/dev/ttyAMA0`, `/dev/i2c-1` and `/dev/gpiochip4` (header GPIO, for the buttons) and `/dev/video0` (USB camera), both added Dec 21, and adds the container user, by number, to the groups that own those devices on the Pi (`dialout` for serial, `i2c` for I2C, the GPIO chip's group). `python3-libgpiod` is in the image for GPIO (user choice, Dec 21). No `--privileged`. The image strips the container user of every extra group it inherits from the base image (including `sudo` and `adm`) and locks its password. More devices (camera, GPIO) are added one by one as each is needed.

## 8. Live camera view (Stage 2) *(Dec 21)*
- **Choice:** our own small ROS 2 node, `roboto_camera`, reads the USB camera with OpenCV and publishes JPEG images on `camera/image/compressed`, plus a focus score on `camera/sharpness`. Lichtblick on the Mac shows them through the same `foxglove_bridge` setup as section 6.
- **Why:** reuses the viewer we already have, needs no new packages (OpenCV and ROS are in the image), and JPEG keeps the Ethernet traffic small. An OpenCV window can't open over SSH because the Pi has no display.
- **Focus score:** the variance of the Laplacian (how strong the edges are). Higher is sharper; only compare numbers for the same scene. The lens is believed to be fixed-focus, so the score is used to find the distances where the picture is sharp.
- **Security:** `scripts/pi-camera-view.sh` passes in only `/dev/video0`, publishes port 8765 only on the Ethernet address, and keeps the bridge read-only.
- **Stage 3:** this node is the start of the camera driver.

## 9. Open items
- Replace the placeholder maintainer email in `package.xml` and `setup.py`.
- Mount the Pi and expansion board on the assembled chassis before the battery-mode tests.

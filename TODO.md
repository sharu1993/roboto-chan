# Roboto-chan TODO

Build checklist in order. Tick items off as they're done.

## 0. Decisions
- [ ] Repo host (GitHub?) and name
- [ ] Base OS: Ubuntu 24.04 or Raspberry Pi OS
- [ ] Update method: file on SD card, LAN push, or both
- [ ] Home network only, or other networks too

## 1. Foundation
- [ ] Create repo with folder layout, license, README
- [ ] Dockerfile for ROS 2 Jazzy on ARM64
- [ ] Dev container so code and tests run on your Mac
- [ ] CI that builds the image and runs tests on every push

## 2. Hardware discovery
- [ ] Read Hiwonder's SDK to learn the expansion board protocol
- [ ] Confirm camera works on Pi 5 via libcamera
- [ ] Map every sensor and actuator to its port and bus
- [ ] Test the line follower (`tools/board/try_line_follower.py`, not tested yet): needs white paper and black electrical tape (or a thick black marker line about 2 cm wide); hold the sensor about 1 cm above it
- [ ] Check sonar accuracy with a ruler (book at 20 cm should read about 200 mm)
- [ ] Check the battery voltage reading against a multimeter (battery mode)

## 3. Drivers, one ROS node each
- [ ] Motors with mecanum math, listening on cmd_vel
- [ ] Pan-tilt servos
- [ ] Camera publisher
- [ ] Ultrasonic sensor and its RGB lights
- [ ] Line sensor
- [ ] Battery voltage, buzzer, buttons
- [ ] Safety watchdog that stops motors on lost commands

## 4. Boot and image
- [ ] SD card image build in CI
- [ ] Systemd service that starts the robot on power-on
- [ ] Wi-Fi and settings from a file on the boot partition
- [ ] Read-only root filesystem against power cuts
- [ ] Safe shutdown on low battery

## 5. Updates
- [ ] Load a new image dropped on the SD card
- [ ] Secure LAN update with a key
- [ ] Health check and automatic rollback

## 6. Debug mode
- [ ] Toggle by flag file or LAN command
- [ ] Per-component hardware tests
- [ ] Live view of camera and sensors from your Mac

## 7. Behaviors
- [ ] Teleop from keyboard or phone
- [ ] Color tracking with OpenCV
- [ ] Line following
- [ ] Obstacle avoidance
- [ ] Face, QR and AprilTag detection

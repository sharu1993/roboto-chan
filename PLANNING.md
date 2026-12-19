# Roboto-chan Planning

Robot built on the Hiwonder TurboPi kit with a Raspberry Pi 5 (8GB), written from scratch with ROS 2 (Jazzy), Python, C++ and OpenCV.

## Requirements
- One git repo holds everything.
- Build output flashes simply to an SD card.
- Updates are a copy/paste of new build output.
- Boots and everything works on power-on.
- Debug mode for unit and targeted tests.
- Updates over LAN.
- Docker preferred.

## Design
- **One repo, two outputs.** A Docker image holding all the ROS 2 code, and a flashable SD card image built around it.
- **Thin base OS.** Ubuntu 24.04 or Raspberry Pi OS with Docker, plus a systemd service that starts the robot container on boot. Power on and it drives.
- **SD card image built in CI** from the repo (e.g. GitHub Actions with pi-gen or rpi-image-gen). Flash once with Raspberry Pi Imager.
- **Updates are a new container image.** Drop `roboto.tar` onto the card's boot partition and the Pi loads it on next boot. Over LAN, push the same file with one command or pull from a registry.
- **Keep the last good image.** If the new one fails a health check, roll back automatically so a bad update can't brick the robot.
- **Debug mode** via a flag file on the boot partition or a LAN command. Starts the container with tests, verbose logs, and tools like Foxglove for live camera and sensor views. Each part (motors, servos, camera, sonar, line sensor) gets its own test target.
- **Develop on the Mac.** Code and unit tests run in the same container on the Mac with hardware mocked, so most work never touches the robot.

## Pitfalls
- **Hardware access from Docker.** The container needs serial, I2C, GPIO and the camera. Pi 5 cameras use libcamera, which is fiddly inside containers.
- **ARM builds.** The Pi is ARM64. Building on Apple silicon is fine; x86 CI needs emulation, which is slow for C++.
- **Pi 5 vs Hiwonder's board.** Read or reverse-engineer Hiwonder's Python SDK to learn the motor and servo protocol, since drivers are written from scratch.
- **SD card wear and power cuts.** Robots lose power abruptly. A read-only root filesystem prevents corruption; logs and config go on a separate partition.
- **Battery brownouts.** Pi 5 is power hungry and motor spikes can reset it. Low-battery detection and safe shutdown matter.
- **Safety.** Motors must stop if the control node crashes or the LAN link drops. A watchdog on cmd_vel handles that.
- **LAN security.** Network updates should need a key so nobody else on the Wi-Fi can push code.
- **Headless Wi-Fi setup.** A config file on the boot partition handles first boot without a screen.

## Open questions
- Repo host (GitHub?) and name.
- Robot on home network only, or elsewhere too?
- TurboPi edition: Standard or Advanced?

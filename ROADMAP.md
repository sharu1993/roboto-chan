# Roboto-chan Roadmap

Each stage ends with something we can test on the real robot before moving on. Stages 1 and 2 can run side by side.

## Stage 1: Dev environment
Docker image with ROS 2 Jazzy, a VS Code dev container on the Mac, and a local check script that a git pre-push hook runs before every push. GitHub CI is deferred to Stage 4.
**Done when** a hello-world ROS node runs on the Mac and on the Pi.

## Stage 2: Hardware discovery
Study Hiwonder's board protocol, and check the camera, sensors and battery readings with small scripts.
**Done when** each part responds to a test script.

## Stage 3: Core drivers
ROS nodes for motors, servos, camera, sonar, line sensor and battery, plus the safety watchdog.
**Done when** we can drive it from the keyboard and see the camera feed.

## Stage 4: Boot and image
Flashable SD image, auto-start on power-on, Wi-Fi from a config file, read-only root filesystem.
**Done when** we flash a card, power on, and it works hands-free.

## Stage 5: Updates and debug mode
Drop-in and LAN updates with rollback, plus a debug mode for per-part tests.
**Done when** we update over Wi-Fi and a bad update rolls back by itself.

## Stage 6: Vision behaviors
Color tracking, line following, and face, QR and AprilTag detection with OpenCV.
**Done when** it follows a line and tracks a colored ball.

## Stage 7: Autonomous roaming
Lidar and IMU drivers, mapping, and Nav2 navigation.
**Done when** it maps a room and drives to a point we pick.

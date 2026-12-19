# Roboto-chan Inventory

Hiwonder TurboPi kit, ordered Nov 24, 2025, with a Raspberry Pi 5 (8GB).
Tick each item once it's unboxed and checked. Items marked *(verify)* depend on the kit edition (Standard or Advanced, not confirmed yet) or need checking against what arrived.

## What we have

### Compute
- [ ] Raspberry Pi 5, 8GB
- [ ] microSD card *(verify: included with kit or not)*
- [ ] Raspberry Pi 5 Active Cooler

### Chassis and drive
- [ ] TurboPi chassis frame and mounting hardware
- [ ] 4x mecanum wheels
- [ ] 4x DC gear motors

### Electronics
- [ ] Hiwonder expansion board (motor, servo, sensor and power control)
- [ ] Buzzer, RGB LEDs and buttons (on the expansion board)

### Vision
- [ ] HD wide-angle camera *(verify: USB or CSI ribbon cable)*
- [ ] 2-servo pan-tilt mount with servos

### Sensors
- [ ] Ultrasonic distance sensor with built-in RGB lights
- [ ] 4-channel infrared line-following sensor

### Power
- [ ] 18650 rechargeable battery pack
- [ ] Battery charger

### Advanced edition only
- [ ] Voice module for speech and LLM interaction *(verify: only if Advanced)*

### Misc
- [ ] Cables, screws, screwdriver and other kit tools *(verify: list against the packing slip)*

## To acquire

- [ ] **2-3 extra microSD cards (32GB+, A2 rated).** One for the robot, one to test new images and rollback, and a known-good backup to fall back on.
- [ ] **Official Raspberry Pi 27W USB-C power supply.** To power the Pi on the bench without the battery, and to rule out power problems while debugging.
- [ ] **USB-to-serial adapter (3.3V).** To read the Pi's boot console when it won't come up on Wi-Fi, and to sniff the expansion board's protocol.
- [ ] **Spare 18650 cells.** To swap packs while one charges, and in case a cell ages. Match the kit's cell type and protection.
- [ ] **Pi 5 camera cable (22-pin to 15-pin)** *(verify: only if the camera uses a CSI ribbon)*. The Pi 5 has a smaller camera connector than the Pi 4, and older cameras ship with the wrong cable.
- [ ] **microSD card reader** *(if your Mac doesn't have one)*. To flash images and drop update files onto the card.

### For lidar navigation
- [ ] **2D lidar: Slamtec RPLIDAR C1 (or LDROBOT LD19).** Measures distance 360 degrees around the robot, works in the dark and on blank walls, and plugs straight into ROS 2 mapping (slam_toolbox) and Nav2. The C1 connects over USB with its included adapter. The LD19 is cheaper but needs a 3.3V UART or USB-to-serial adapter.
- [ ] **Lidar mounting plate, M2.5/M3 standoffs and screws.** The lidar has to sit on top of the robot, level and above the camera and pan-tilt mount, so nothing blocks its 360 degree view.
- [ ] **Short right-angle USB cable** (if the lidar's cable is too long or stiff). Keeps the wiring tidy on a small chassis and away from the wheels.
- [ ] **IMU breakout: BNO085.** Gives accurate heading and turn rate. Mecanum wheels slip, so wheel odometry alone drifts, and lidar SLAM works much better with an IMU. Connects over I2C.
- [ ] **Qwiic/STEMMA QT to female jumper cable.** To wire the IMU to the Pi's I2C pins without soldering.

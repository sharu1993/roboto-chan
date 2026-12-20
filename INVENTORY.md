# Roboto-chan Inventory

Hiwonder TurboPi kit, ordered Nov 24, 2025, with a Raspberry Pi 5 (8GB).
Tick each item once it's unboxed and checked. Items marked *(verify)* still need checking against what arrived.
Source: the kit's printed "Raspberry Pi 5 Packing List" (page 01 of the manual).

**Edition:** Standard. No voice module (mic and speaker) arrived, which is the Advanced edition's extra part.

## What we have

### Compute
- [x] Raspberry Pi 5, 8GB (bought separately)
- [x] 256GB microSD card running Ubuntu Server 24.04 (bought separately)
- [x] Raspberry Pi 5 Active Cooler, attached (bought separately)
- Note: the kit's optional 32GB card, card reader and heat sink come only in the "TurboPi with Raspberry Pi" kit, so we don't have them.

### Chassis and drive
- [ ] Bracket set (chassis frame and mounting plates)
- [ ] 4x mecanum wheels
- [ ] 4x TT gear motors (DC)

### Electronics
- [x] Raspberry Pi 5 expansion board, silkscreen **"RasAdapter5A V1.1"** (motor, servo, sensor and power control)
  - Seen on the board (photo, Dec 20): 48-pin microcontroller (marking not readable yet), buzzer, 2 RGB LEDs, 2 buttons, 2 status LEDs (LED1, LED2), servo headers, 4 two-pin motor connectors (M1-M4), 4-pin ports labeled SCL/SDA/GND/5V (I2C), 4-pin ports labeled IO22 and IO24, ON/OFF switch, DC barrel jack.
  - Pin roles and the protocol get confirmed in Stage 2 steps 3-6.

### Vision
- [x] HD wide-angle camera, **USB** (connects with the USB camera cable, not a CSI ribbon)
- [ ] USB camera cable
- [ ] 2x anti-blocking servos (camera pan-tilt)

### Sensors
- [ ] Glowy ultrasonic distance sensor (built-in RGB lights)
- [ ] 4-channel infrared line follower

### Power
- [x] 2x 18650 lithium cells, 3.7V 2200mAh each (label checked Dec 20; the packing list calls them "Lipo batteries")
- [ ] Battery holder case
- [ ] Battery charger + USB cable

### Misc
- [ ] EVA balls (red, green, blue), targets for color tracking
- [ ] 4-pin wires (20cm), sensor cables
- [ ] Accessory bag (screws, standoffs, screwdriver)

## To acquire

- [ ] **2-3 extra microSD cards (32GB+, A2 rated).** One for the robot, one to test new images and rollback, and a known-good backup to fall back on.
- [ ] **Official Raspberry Pi 27W USB-C power supply.** To power the Pi on the bench without the battery, and to rule out power problems while debugging.
- [ ] **USB-to-serial adapter (3.3V).** To read the Pi's boot console when it won't come up on Wi-Fi, and to sniff the expansion board's protocol.
- [ ] **Spare 18650 cells (3.7V).** To swap while one pair charges, and in case a cell ages. Match the kit's cell type and protection.

### For lidar navigation
- [ ] **2D lidar: Slamtec RPLIDAR C1 (or LDROBOT LD19).** Measures distance 360 degrees around the robot, works in the dark and on blank walls, and plugs straight into ROS 2 mapping (slam_toolbox) and Nav2. The C1 connects over USB with its included adapter. The LD19 is cheaper but needs a 3.3V UART or USB-to-serial adapter.
- [ ] **Lidar mounting plate, M2.5/M3 standoffs and screws.** The lidar has to sit on top of the robot, level and above the camera and pan-tilt mount, so nothing blocks its 360 degree view.
- [ ] **Short right-angle USB cable** (if the lidar's cable is too long or stiff). Keeps the wiring tidy on a small chassis and away from the wheels.
- [ ] **IMU breakout: BNO085.** Gives accurate heading and turn rate. Mecanum wheels slip, so wheel odometry alone drifts, and lidar SLAM works much better with an IMU. Connects over I2C.
- [ ] **Qwiic/STEMMA QT to female jumper cable.** To wire the IMU to the Pi's I2C pins without soldering.

## Future wishes

- **Voice module (microphone and speaker).** Add later for voice commands and talking (user, Dec 20).
- **Longer-lasting power source.** Stay open to a bigger battery than the 2x 2200mAh cells; check the expansion board's input voltage range first (user, Dec 20).

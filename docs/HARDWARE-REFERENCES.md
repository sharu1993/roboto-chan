# Hardware references (Stage 2, step 3)

What Hiwonder's public docs say about our hardware, read only to learn how to talk to it.
We don't install Hiwonder's software or image. Everything below is **unverified until probed on our robot** (steps 5-6).

## Sources
- Raspberry Pi 5 Expansion Board, introduction: https://wiki.hiwonder.com/projects/Raspberry-Pi-5-Expansion-Board/en/latest/docs/1_Raspberry_Pi_Expansion_Board_Introduction.html
- Raspberry Pi 5 Expansion Board, control lesson: https://wiki.hiwonder.com/projects/Raspberry-Pi-5-Expansion-Board/en/latest/docs/2_Expansion_Board_Control_Lesson.html
- Raspberry Pi 5 Expansion Board, downloads (a Google Drive folder, contents and size not listed): https://wiki.hiwonder.com/projects/Raspberry-Pi-5-Expansion-Board/en/latest/docs/resources_download.html
- ROS Robot Control Board, program analysis (related STM32 board, bus servo protocol): https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/docs/3_RosRobot_Controller_Program_Analysis.html
- Glowing ultrasonic sensor, Raspberry Pi tutorial: https://wiki.hiwonder.com/projects/Glowing-Ultrasonic-Sensor/en/latest/docs/3.Raspberry_Pi_Development_Tutorial.html
- TurboPi manual (mecanum lesson): https://wiki.hiwonder.com/projects/TurboPi/en/advanced/docs/3.mecanum_wheel_control.html

## Expansion board (our RasAdapter5A V1.1 = variant "A")
- Hiwonder sells three Pi 5 boards. Variant **A** has: 4 DC motor ports (SA8339 motor driver), 2 bus servo ports, 6 PWM servo ports, 3 I2C ports, 2 GPIO ports, 2 RGB LEDs, buzzer, 2 buttons, 3 indicator LEDs, **no IMU**. This matches what's on our board.
- An on-board microcontroller (STM32 or MM32) does the real-time work. The Pi talks to it over **serial (UART)**.
- Pi config the docs ask for in `/boot/firmware/config.txt`: `enable_uart=1` and `dtparam=uart0=on`.
- **Packet format:** `0xAA 0x55 <length> <function> <data...> <CRC8>`.
- Function names seen: `PACKET_FUNC_LED`, `PACKET_FUNC_BUZZER`, `PACKET_FUNC_PWM_SERVO` (numbers not on the page yet).
- Stock Python file: `ros_robot_controller_sdk.py`, which runs a receive thread on the serial port.
- **Not yet known:** serial device name, baud rate, function numbers, payload layouts, battery voltage reading, power-path behavior (USB-C and battery together).

### Behavior described by the stock API
- Motors: duty -100..100 per motor (M1-M4), positive = clockwise.
- PWM servos: pulse width 500-2500 us for 0-180 degrees (`11.1 * angle + 500`), with a move time.
- Buzzer: frequency, on time, off time, repeat count.
- RGB LEDs: two, each R, G, B 0-255.
- Buttons: plain GPIO lines read by the Pi (not through the microcontroller).

## Glowing ultrasonic sensor (I2C)
- I2C bus 1, address **0x77**.
- Register 0: distance, read 2 bytes, little-endian, millimeters (stock code caps it at 5000).
- Register 2: RGB mode (0 = solid color, 1 = breathing).
- Registers 3-5 and 6-8: R, G, B of the two LEDs. Registers 9-14: breathing cycle per channel.

## Port map (our names, from the board photo, Dec 20)
Board seen from above, with the Pi's USB and Ethernet ports at the top. Names are ours; Hiwonder's silkscreen is in quotes where readable. Items marked `?` still need checking on the board.

```
              Pi USB / Ethernet ports (top)
 +-------------------------------------------------------+
 | BUZZER        PWM servo pins "1 2 3 4"   (K2 button)   |
 | (RGB-A)                         BUS-1 BUS-2  LED1 LED2  |
 |                PWM pins "S + -" ?           (K1 button)|
 |   [MCU]                                                |
 |                         MOTOR block "M1-M4"   ON/OFF   |
 |                         (2 x 2, order ?)      switch   |
 |               GPIO-24 "IO24"  GPIO-22 "IO22"           |
 | (RGB-B)                                       DC jack  |
 |  I2C-A           I2C-B           I2C-C                 |
 |  "SCL SDA GND 5V" "SCL SDA GND 5V" (label hidden)      |
 +-------------------------------------------------------+
  40-pin header runs down the left edge, under the board
```

| Our name | Where | What it is | Status |
|---|---|---|---|
| I2C-A, I2C-B, I2C-C | bottom edge, left to right | I2C bus 1 + 5V, labeled "SCL SDA GND 5V" (C's label hidden) | B and C confirmed: sonar and line follower answer there |
| GPIO-22, GPIO-24 | vertical 4-pin connectors above the bottom row | Pi GPIO 22 / 24 ports, **not I2C** | plugging I2C sensors here gives empty scans and dark sensors (happened Dec 20) |
| MOTOR block | right of center, 2 x 2 two-pin connectors | M1-M4 motor outputs | order `?` |
| BUS-1, BUS-2 | top right, white 3-pin | bus servo ports | `?` |
| PWM pins | top, pin headers | PWM servo outputs | `?` |

## Probed on our robot (Dec 20)
- USB camera: icSpring, USB ID `32e6:9005`, at `/dev/video0` and `/dev/video1` (`/dev/video19` and up are the Pi 5's own image processor).
- Power: the board runs the Pi from the battery. The I2C sensor ports are powered in USB mode too.
- I2C bus 1 (sensors in the correct ports; same result on battery and on USB-C): sonar at **0x77**, line follower at **0x78**. 0x78 is above the range `i2cdetect` scans by default, so use `i2cdetect -y -a 1`. The bus also acknowledges the general-call address 0x00 (one of the sensors answers it); not a device.
- Wiring now: sonar and line follower in I2C-B and I2C-C. First scans found nothing because they were in GPIO-22 and GPIO-24 by mistake.

## Still to find
- 4-channel line follower: I2C address and register.
- USB camera: model and supported resolutions (we'll read this from the Pi in step 5).
- Board schematic, power input range, and whether battery and Pi USB-C power may be connected together.

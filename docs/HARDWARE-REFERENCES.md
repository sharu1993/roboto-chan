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

## Board serial protocol (step 6, from Hiwonder's `ros_robot_controller_sdk.py`, Dec 20)
Read from Hiwonder's SDK file to learn the protocol; none of their code is copied here. Our own implementation is `tools/board/rrc_protocol.py`.
**Never run Hiwonder's file directly:** its `__main__` spins all four motors at 50% duty.

### Link
- `/dev/ttyAMA0`, **1,000,000 baud**, 8 data bits, no parity, 1 stop bit, no flow control.
- Same frame in both directions: `AA 55 FUNC LEN DATA... CRC`.
  (Hiwonder's comment says "Length, Function", but the code sends FUNC first, then LEN.)
- CRC: **CRC-8/MAXIM** (Dallas 1-Wire: reflected polynomial 0x8C, start 0) over FUNC, LEN and DATA.
- Multi-byte numbers are little-endian. Floats are 32-bit IEEE.

### Functions
| FUNC | Name | Direction | Payload |
|---|---|---|---|
| 0 | SYS | board -> Pi | `04` + uint16 battery voltage (probably mV) |
| 1 | LED | Pi -> board | uint8 led id (1-based), uint16 on ms, uint16 off ms, uint16 repeat |
| 2 | BUZZER | Pi -> board | uint16 frequency Hz, uint16 on ms, uint16 off ms, uint16 repeat |
| 3 | MOTOR | Pi -> board | `05` (duty) or `01` (speed), uint8 count, then per motor: uint8 motor index (**0-based**: M1 = 0), float32 value. Duty is -100..100. Speed needs wheel encoders, which our TT motors don't have, so we use duty. |
| 4 | PWM_SERVO | both | Set: `01`, uint16 move time ms, uint8 count, then per servo: uint8 id (**1-based**), uint16 pulse us (500-2500). Read position: `05 id`, reply id, cmd, uint16. Offset: set `07 id int8`, read `09 id`. Hiwonder numbers the PWM ports 1-4 "from the inside out". |
| 5 | BUS_SERVO | both | Not used on our robot (no bus servos). Sub-commands exist for move, stop, torque, id, offset and limits. |
| 6 | KEY | board -> Pi | uint8 key id, uint8 event bits (0x01 pressed, 0x20 click, 0x40 double click, 0x02 long press, others) |
| 7 | IMU | board -> Pi | 6 x float32 (ax, ay, az, gx, gy, gz). Board variant A has no IMU. |
| 8 | GAMEPAD | board -> Pi | Not used. |
| 9 | SBUS | board -> Pi | Not used. |
| 10 | OLED | Pi -> board | Not used. |
| 11 | RGB | Pi -> board | `01`, uint8 count, then per LED: uint8 index (**0-based**), R, G, B |

### Confirmed on the robot (Dec 21, `board_listen.py`, 10 s)
- Baud rate, frame layout and CRC are right: 819 bytes, 91 good frames, 0 bad CRC.
- The board sends a battery report **on its own, about every 110 ms**, with no request from the Pi.
- The value is probably mV, but it is **not validated**: with **no battery connected** (USB-C only, Dec 21) the board still reported 7554-7728 mV, with dips and slow recoveries. So this number can't yet tell whether a battery is present or how charged it is. Check it against a multimeter in battery mode later.
- **Buttons are not sent over serial:** K1 and K2 were pressed during 10 s and 30 s runs and no KEY frame arrived (every byte was a battery frame). They are plain Pi GPIO pins (below).

### Part tests (step 7)
- **Buzzer** (`tools/board/try_buzzer.py`, Dec 21): beeped in USB mode with no battery connected. This is the first command we sent, so the Pi-to-board direction (frame layout and CRC) works, and the buzzer runs on USB power.
- **RGB LEDs** (`tools/board/try_rgb.py`, Dec 21): red, green, blue on both, then each alone in white, all correct in USB mode. The LED index on the wire is 0-based (LED 1 = 0). **LED 1 is the one on the same side as the K2 button**, which on our port map is the top half, so most likely RGB-A (by the buzzer); LED 2 is the other.
- **Sonar** (`tools/board/try_sonar.py`, Dec 21): distance reads and the eye colors follow it (red, yellow and green all seen), in USB mode. Register map from Hiwonder's page works as written. Distance **accuracy not yet checked** against a ruler.
- **Buttons** (`tools/board/try_buttons.py`, Dec 21): inside the container (`/dev/gpiochip4`, `python3-libgpiod`), 3 presses each on K1 and K2 all reported once, with no bounce after the 20 ms debounce. Confirms K1 = GPIO13, K2 = GPIO23, active low with pull-up.
- **Camera** (`tools/board/try_camera.py`, Dec 21): one picture saved and copied to the Mac. **640x480 is the largest size we could get:** asking OpenCV for 1280x720 or 1920x1080, in MJPG or YUYV, always gave 640x480 (YUYV, 30 fps reported), even though the manual calls it an "HD wide angle camera". The first picture looked dark and out of focus with objects a few cm away. The lens is believed to be **fixed-focus (unconfirmed)**; the driver offers **no focus control** (OpenCV reports autofocus = -1, focus = -1, Dec 21), which supports fixed focus. Live view in Lichtblick works (Dec 21). Fine detail (palm lines) only showed with a hand brought quite close; the sharp distance range wasn't measured.
- **Line follower** (`tools/board/try_line_follower.py`): **NOT TESTED YET** (needs white paper and black tape; on the TODO list). Its register layout isn't in Hiwonder's public docs, so the script is a read-only discovery tool: it prints the bits of the first 4 registers at address 0x78 so we can see which bits flip over a dark line.

### Buttons (Dec 21, `gpiomon` on the Pi)
- **K1 = GPIO13, K2 = GPIO23**, on `gpiochip4` (the Pi 5 header chip under Ubuntu's kernel). K1 vs K2 assumes K1 was pressed first.
- **Active low:** pressed = 0. The lines float without a pull-up, so our code must request them as inputs **with the internal pull-up** (`--bias=pull-up`). Without it, no presses showed.
- **Contact bounce** of a few tens of microseconds was seen, so the driver needs debouncing (ignore changes within about 20 ms).
- Read command used (inputs only, nothing driven):
  `sudo gpiomon --bias=pull-up gpiochip4 13 23`

### Things to confirm on the robot
- What the battery value really measures (compare with a multimeter, battery mode).
- Whether the board stops the motors by itself if the Pi stops sending (a watchdog). Assume **no** until proven: our code must always send a stop.
- Motor direction sign per wheel, and which PWM port is pan vs tilt.

## Still to find
- 4-channel line follower: I2C address and register.
- USB camera: model and supported resolutions (we'll read this from the Pi in step 5).
- Board schematic, power input range, and whether battery and Pi USB-C power may be connected together.

#!/usr/bin/env python3
"""Stage 2 part test: take one picture with the USB camera.

Opens /dev/video0 with OpenCV (already in the image), lets auto exposure
settle for a few frames, then saves one JPEG to /Blackbox/captures/
(ignored by git). Reads only from the camera; nothing can move.
Named try_*.py so pytest never runs it.

Usage (inside scripts/pi-hw-shell.sh, from /Blackbox/tools/board):
    python3 try_camera.py [width height]
Default: the camera's own default size. Example: python3 try_camera.py 1280 720
"""

import os
import sys
import time

import cv2

DEVICE = '/dev/video0'
OUT_DIR = '/Blackbox/captures'
WARMUP_FRAMES = 15           # let auto exposure and white balance settle


def main():
    cam = cv2.VideoCapture(DEVICE, cv2.CAP_V4L2)
    if not cam.isOpened():
        sys.exit('could not open %s' % DEVICE)
    try:
        if len(sys.argv) == 3:
            cam.set(cv2.CAP_PROP_FRAME_WIDTH, int(sys.argv[1]))
            cam.set(cv2.CAP_PROP_FRAME_HEIGHT, int(sys.argv[2]))
        for _ in range(WARMUP_FRAMES):
            cam.read()
        ok, frame = cam.read()
        if not ok or frame is None:
            sys.exit('camera opened but returned no frame')
        fourcc = int(cam.get(cv2.CAP_PROP_FOURCC))
        codec = ''.join(chr((fourcc >> (8 * i)) & 0xFF) for i in range(4))
        print('frame %dx%d, format %s, %.0f fps reported'
              % (frame.shape[1], frame.shape[0], codec,
                 cam.get(cv2.CAP_PROP_FPS)))
    finally:
        cam.release()
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, time.strftime('camera-%Y%m%d-%H%M%S.jpg'))
    if not cv2.imwrite(path, frame):
        sys.exit('could not save %s' % path)
    print('saved %s' % path)


if __name__ == '__main__':
    main()

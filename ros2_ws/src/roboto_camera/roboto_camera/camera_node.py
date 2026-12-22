"""
Publishes the USB camera as JPEG images, plus a focus (sharpness) score.

Topics:
  camera/image/compressed  sensor_msgs/CompressedImage, JPEG
  camera/sharpness         std_msgs/Float32, higher = sharper focus

Parameters: device (/dev/video0), width (640), height (480),
fps (10.0), jpeg_quality (80).
"""

import cv2
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CompressedImage
from std_msgs.msg import Float32


def sharpness(gray):
    """
    Return the variance of the Laplacian of a grayscale image.

    Edges give large Laplacian values, so a well-focused picture scores
    higher than a blurry one of the same scene. Compare numbers only for
    the same scene and lighting.
    """
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


class CameraNode(Node):
    """Reads frames from a V4L2 camera and publishes them."""

    def __init__(self):
        super().__init__('camera_node')
        device = self.declare_parameter('device', '/dev/video0').value
        width = self.declare_parameter('width', 640).value
        height = self.declare_parameter('height', 480).value
        fps = float(self.declare_parameter('fps', 10.0).value)
        self.quality = int(self.declare_parameter('jpeg_quality', 80).value)

        self.cam = cv2.VideoCapture(device, cv2.CAP_V4L2)
        if not self.cam.isOpened():
            raise RuntimeError('could not open camera %s' % device)
        self.cam.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cam.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cam.set(cv2.CAP_PROP_FPS, fps)
        self.get_logger().info('camera %s open at %dx%d' % (
            device,
            self.cam.get(cv2.CAP_PROP_FRAME_WIDTH),
            self.cam.get(cv2.CAP_PROP_FRAME_HEIGHT)))
        # Read-only check: does the driver offer focus controls? (-1 = no)
        self.get_logger().info('driver focus controls: autofocus=%s focus=%s' % (
            self.cam.get(cv2.CAP_PROP_AUTOFOCUS), self.cam.get(cv2.CAP_PROP_FOCUS)))

        self.image_pub = self.create_publisher(
            CompressedImage, 'camera/image/compressed', qos_profile_sensor_data)
        self.sharp_pub = self.create_publisher(Float32, 'camera/sharpness', 10)
        self.timer = self.create_timer(1.0 / fps, self.tick)

    def tick(self):
        """Grab one frame and publish it with its sharpness."""
        ok, frame = self.cam.read()
        if not ok or frame is None:
            self.get_logger().warning('no frame from camera', throttle_duration_sec=5.0)
            return
        ok, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, self.quality])
        if not ok:
            return
        msg = CompressedImage()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera'
        msg.format = 'jpeg'
        msg.data = jpeg.tobytes()
        self.image_pub.publish(msg)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        self.sharp_pub.publish(Float32(data=sharpness(gray)))

    def destroy_node(self):
        """Release the camera before shutting down."""
        self.cam.release()
        super().destroy_node()


def main(args=None):
    """Run the camera node until Ctrl+C."""
    rclpy.init(args=args)
    node = CameraNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

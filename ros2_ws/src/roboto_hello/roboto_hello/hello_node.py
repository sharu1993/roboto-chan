"""Publishes a greeting on /hello once a second."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


def make_greeting(count: int) -> str:
    """Build the greeting text. Kept separate so it can be unit tested without ROS."""
    return f'Hello from Roboto-chan #{count}'


class HelloNode(Node):
    def __init__(self):
        super().__init__('hello_node')
        self.publisher = self.create_publisher(String, 'hello', 10)
        self.count = 0
        self.timer = self.create_timer(1.0, self.tick)

    def tick(self):
        msg = String()
        msg.data = make_greeting(self.count)
        self.publisher.publish(msg)
        self.get_logger().info(msg.data)
        self.count += 1


def main(args=None):
    rclpy.init(args=args)
    node = HelloNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

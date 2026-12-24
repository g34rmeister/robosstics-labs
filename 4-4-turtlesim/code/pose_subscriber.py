#!/usr/bin/env python3
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from turtlesim_msgs.msg import Pose   # On Jazzy: from turtlesim.msg import Pose


class PoseSubscriberNode(Node):
    def __init__(self):
        super().__init__('pose_subscriber_node')

        # Create a subscription to /turtle1/pose
        self.pose_sub_ = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.pose_callback,
            10)
        self.get_logger().info('Pose Subscriber Node has started.')

    def pose_callback(self, msg: Pose):
        self.get_logger().info(
            f'Coordinates: x={msg.x:.2f}, y={msg.y:.2f}, heading={msg.theta:.2f} rad')


def main(args=None):
    try:
        with rclpy.init(args=args):
            node = PoseSubscriberNode()
            rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from geometry_msgs.msg import Twist


class DrawCircleNode(Node):
    def __init__(self):
        # 1. Initialize the parent Node class with the node name
        super().__init__('draw_circle_node')

        # 2. Create a publisher on topic /turtle1/cmd_vel with queue size 10
        self.cmd_vel_pub_ = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        # 3. Create a timer that calls send_velocity_command every 0.5 s (2 Hz)
        self.timer_ = self.create_timer(0.5, self.send_velocity_command)
        self.get_logger().info('Draw Circle Node has started.')

    def send_velocity_command(self):
        msg = Twist()
        msg.linear.x = 2.0   # forward speed
        msg.angular.z = 1.0  # turning rate (rad/s)
        self.cmd_vel_pub_.publish(msg)


def main(args=None):
    try:
        with rclpy.init(args=args):      # initialize ROS 2, shut down on exit
            node = DrawCircleNode()      # create our node
            rclpy.spin(node)             # process timer callbacks until stopped
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Publish a short stamped velocity sequence to the simulated diff-drive robot."""

import time

import rclpy
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node
from rclpy.parameter import Parameter


class VelocitySequence(Node):
    def __init__(self):
        super().__init__(
            "library_robot_velocity_test",
            parameter_overrides=[
                Parameter("use_sim_time", value=True)
            ],
        )
        self.publisher = self.create_publisher(
            TwistStamped,
            "/diff_drive_controller/cmd_vel",
            10,
        )

    def publish_for(self, linear_x: float, angular_z: float,
                    duration: float, label: str) -> None:
        self.get_logger().info(
            f"{label}: linear.x={linear_x:.2f} m/s, "
            f"angular.z={angular_z:.2f} rad/s for {duration:.1f}s"
        )
        end_time = time.monotonic() + duration

        while rclpy.ok() and time.monotonic() < end_time:
            message = TwistStamped()
            message.header.stamp = self.get_clock().now().to_msg()
            message.header.frame_id = "base_link"
            message.twist.linear.x = linear_x
            message.twist.angular.z = angular_z
            self.publisher.publish(message)
            rclpy.spin_once(self, timeout_sec=0.0)
            time.sleep(0.1)


def main():
    rclpy.init()
    node = VelocitySequence()

    node.get_logger().info("Waiting for Gazebo simulation clock...")
    while rclpy.ok() and node.get_clock().now().nanoseconds == 0:
        rclpy.spin_once(node, timeout_sec=0.1)

    if rclpy.ok():
        node.publish_for(0.15, 0.0, 2.0, "Forward")
        node.publish_for(-0.15, 0.0, 2.0, "Reverse")
        node.publish_for(0.0, 0.5, 2.0, "Rotate")
        node.publish_for(0.0, 0.0, 1.0, "Stop")
        node.get_logger().info(
            "Command sequence sent. Verify the robot's movement in Gazebo."
        )

    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()

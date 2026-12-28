cmake_minimum_required(VERSION 3.10)
project(g2_robot_navigation)

find_package(ament_cmake REQUIRED)

# Install the launch description and Gazebo world.
install(
  DIRECTORY
    launch
    worlds
    config
  DESTINATION share/${PROJECT_NAME}
)

# Install the repeatable ROS 2 movement-test publisher.
install(
  PROGRAMS
    scripts/publish_test_cmd.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()

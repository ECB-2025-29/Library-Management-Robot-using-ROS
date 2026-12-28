cmake_minimum_required(VERSION 3.10)
project(g2_robot_navigation)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
    add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# Find ROS 2 build system
find_package(ament_cmake REQUIRED)

# Find ROS 2 dependencies
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(tf2 REQUIRED)
find_package(tf2_ros REQUIRED)

# Include directories
include_directories(include)

# Install header files
install(
    DIRECTORY include/
    DESTINATION include
)

# Install robot configuration and resource folders
install(
    DIRECTORY launch urdf meshes config worlds rviz
    DESTINATION share/${PROJECT_NAME}
)

# Install scripts
install(
    DIRECTORY scripts/
    DESTINATION lib/${PROJECT_NAME}
)

#Launching worlds
install(
  DIRECTORY
    urdf
    meshes
    launch
    config
    worlds
    rviz
    scripts
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
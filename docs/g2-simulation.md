# G2: Gazebo simulation and differential-drive validation

This guide covers the simulated four-wheel library robot, its Gazebo world,
ROS 2 control setup, and a repeatable movement check.

## 1. Prerequisites

The workspace is intended for ROS 2 Lyrical and Gazebo Sim. Install the
dependencies declared by the packages before building:

```bash
cd ~/ros/Library-Management-Robot-using-ROS/ros2_ws
source /opt/ros/lyrical/setup.bash
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

The simulation requires the ROS-Gazebo integration, `gz_ros2_control`,
`ros2_control`, the joint-state broadcaster, the differential-drive
controller, Xacro, and the ROS-Gazebo clock bridge.

## 2. Build

```bash
cd ~/ros/Library-Management-Robot-using-ROS/ros2_ws
source /opt/ros/lyrical/setup.bash
colcon build --symlink-install
source install/setup.bash
```

If the build fails, keep the complete terminal output and resolve that error
before attempting the simulation.

## 3. Launch the world and robot

```bash
ros2 launch g2_robot_navigation gazebo.launch.py
```

The launch file starts Gazebo, bridges simulation time, publishes the robot
description, spawns the robot, and then loads the joint-state broadcaster and
differential-drive controller.

The robot is spawned with its wheel bottoms at the ground plane. The model's
wheel geometry and controller configuration share these values:

| Parameter | Value |
|---|---:|
| Wheel radius | 0.05 m |
| Wheel separation | 0.34 m |
| Front/rear wheelbase | 0.28 m |
| Left wheel joints | `front_left_wheel_joint`, `rear_left_wheel_joint` |
| Right wheel joints | `front_right_wheel_joint`, `rear_right_wheel_joint` |

## 4. Check that the control stack is active

In a second terminal:

```bash
source /opt/ros/lyrical/setup.bash
source ~/ros/Library-Management-Robot-using-ROS/ros2_ws/install/setup.bash
ros2 control list_controllers -c /controller_manager
ros2 topic list
ros2 topic info /diff_drive_controller/cmd_vel
ros2 topic info /diff_drive_controller/odom
```

Expected controller states are `active` for both
`joint_state_broadcaster` and `diff_drive_controller`. The command topic
uses `geometry_msgs/msg/TwistStamped`; the odometry topic uses
`nav_msgs/msg/Odometry`.

## 5. Run the repeatable movement sequence

With Gazebo still running, execute:

```bash
ros2 run g2_robot_navigation publish_test_cmd.py
```

The test publisher sends stamped commands for forward, reverse, rotation, and
stop. Watch the robot in Gazebo while the sequence runs. This script verifies
that commands are published; visual movement and odometry must still be
checked in the running simulation.

For manual keyboard control, install the `teleop_twist_keyboard` package and
run:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args \
  -p stamped:=true \
  -r cmd_vel:=/diff_drive_controller/cmd_vel
```

## 6. Inspect odometry and transforms

```bash
ros2 topic echo /diff_drive_controller/odom
ros2 run tf2_ros tf2_echo odom base_link
ros2 topic echo /joint_states
```

Confirm that odometry changes while the robot moves, the `odom -> base_link`
transform is available, and wheel joint states update.

## 7. Validation evidence record

Do not mark a test as passed from a successful build alone. Record the actual
result after running the simulation on a ROS 2 Lyrical machine.

| Check | Result | Evidence |
|---|---|---|
| Workspace builds | Pending local run | Build terminal output |
| Gazebo world starts | Pending local run | Gazebo screenshot / launch log |
| Robot spawns on ground | Pending local run | Gazebo screenshot |
| Both controllers become active | Pending local run | `ros2 control list_controllers` output |
| Forward and reverse commands move robot | Pending local run | Video or screenshots |
| Rotation and stop commands work | Pending local run | Video or screenshots |
| Odometry and TF update | Pending local run | Topic / TF terminal output |

## 8. Known scope and limitations

- This is a simulation-only validation; it does not validate physical motors,
  encoders, battery behaviour, or real-world wheel slip.
- The movement test publisher sends commands but does not measure displacement.
  Gazebo observation and odometry inspection are required to confirm motion.
- The world currently provides a ground plane and lighting; library shelves
  and navigation obstacles are not part of this control-validation setup.
- Attach screenshots or terminal logs under `docs/evidence/` after the local
  test. Replace the pending entries above only with observed results.

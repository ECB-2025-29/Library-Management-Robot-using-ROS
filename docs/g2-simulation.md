# G2: Gazebo simulation and differential-drive validation

This guide covers the simulated four-wheel library robot, its Gazebo world,
ROS 2 control setup, and a repeatable movement check.

The simulation uses the four-wheel `ros2_control` / Gazebo differential-drive
architecture established during Sprint 1. This Sprint 2 work integrates and
validates that existing architecture; it does not introduce a second drive
controller or a separate velocity-command system. The original foundation
was contributed by CatLady, and the changes documented here build on it.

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

The workspace build and dependency check completed successfully in the
validation environment. Five packages built successfully.

## 3. Launch the world and robot

```bash
ros2 launch g2_robot_navigation gazebo.launch.py
```

The launch file starts Gazebo, bridges simulation time, publishes the robot
description, spawns the robot, and then loads the joint-state broadcaster and
differential-drive controller. The differential-drive spawner is explicitly
given the controller parameter file with `--param-file`; this ensures the
controller receives its wheel geometry and operating parameters during
automatic startup.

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
ros2 control list_hardware_interfaces -c /controller_manager
```

Both `joint_state_broadcaster` and `diff_drive_controller` should be
`active`. The command topic uses `geometry_msgs/msg/TwistStamped`; the
odometry topic uses `nav_msgs/msg/Odometry`. The four wheel velocity command
interfaces should be claimed by the differential-drive controller.

## 5. Run the repeatable movement sequence

With Gazebo still running, execute:

```bash
ros2 run g2_robot_navigation publish_test_cmd.py
```

The test publisher waits for simulation time and sends stamped commands for
forward, reverse, rotation, and stop. Observe the robot in Gazebo to confirm
the corresponding motion. The recorded run showed all four actions.

For manual keyboard control, install the `teleop_twist_keyboard` package and
run:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args \
  -p stamped:=true \
  -r cmd_vel:=/diff_drive_controller/cmd_vel
```

## 6. Inspect odometry and transforms

```bash
ros2 topic echo /diff_drive_controller/odom --once
ros2 run tf2_ros tf2_echo odom base_link
ros2 topic echo /joint_states
```

The validated odometry message used `odom` as its parent frame and
`base_link` as its child frame. The `odom -> base_link` transform became
available and returned repeated samples. The initial TF waiting message in
the captured log occurred before the first transform sample; subsequent
samples confirm that the transform was available.

The captured odometry command also printed one ROS CLI message-loss warning.
A valid odometry message followed, with near-zero linear and angular velocity
after the stop command. This warning is retained in the evidence rather than
being presented as a controller failure or silently omitted.

## 7. Validation results and evidence

Validation was performed locally with ROS 2 Lyrical and Gazebo Sim.

| Check | Result | Evidence |
|---|---|---|
| Workspace dependencies | Passed; rosdep reported dependencies satisfied | Local dependency check |
| Workspace build | Passed; five packages built | Local `colcon build --symlink-install` |
| Gazebo world and robot launch | Passed; robot spawned and simulation ran | `docs/evidence/robot_movement.mp4` |
| Joint-state broadcaster and differential-drive controller | Passed; both reported `active` | `docs/evidence/control-validation.txt` |
| Wheel command interfaces | Passed; all four wheel velocity interfaces were claimed | `docs/evidence/control-validation.txt` |
| Velocity command and odometry topics | Passed; expected message types and controller subscription/publication observed | `docs/evidence/control-validation.txt` |
| Forward and reverse movement | Passed; visually observed | `docs/evidence/robot_movement.mp4` |
| Rotation and stop | Passed; visually observed | `docs/evidence/robot_movement.mp4` |
| Odometry and TF | Passed; valid odometry and repeated transform samples observed | `docs/evidence/control-validation.txt`, `docs/evidence/tf-validation.txt` |

The evidence directory contains:
- `control-validation.txt`: controller states, hardware interfaces, topic
  types, controller-manager update rate, and a captured odometry message.
- `tf-validation.txt`: the initial wait followed by repeated successful
  `odom -> base_link` transform samples.
- `robot_movement.mp4`: recorded visual evidence of the movement sequence.

No Gazebo screenshot was captured. The movement video is the visual evidence
for robot spawning and motion; the terminal logs provide the control and TF
evidence.

## 8. Integration changes and scope

The Sprint 2 integration work retains the existing four-wheel differential
drive design and makes the following targeted corrections:

- The launch file passes `controllers.yaml` explicitly to the
  differential-drive controller spawner. This resolved the controller
  startup configuration issue observed during integration.
- The controller configuration uses stamped velocity commands, matching the
  `TwistStamped` command topic used by the controller and test publisher.
- The unsupported `publish_rate` entry was removed; the controller manager
  runs at the configured 100 Hz update rate.
- The repeatable movement publisher uses simulation time and is executable
  through `ros2 run`.

This is a simulation-only validation. It does not validate physical motors,
encoders, battery behaviour, or real-world wheel slip. The movement test
publisher sends commands but does not independently measure displacement.
The world currently provides a ground plane and lighting; library shelves
and navigation obstacles are not part of this control-validation setup.

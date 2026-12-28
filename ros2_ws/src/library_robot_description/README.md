# Robot State Publisher and RViz2 Configuration

## What is robot_state_publisher?

`robot_state_publisher` is a ROS 2 node that takes a robot's description (URDF/Xacro) and publishes the spatial relationships between its links as TF transforms.

Think of it as the component that tells ROS where every part of your robot is located and how it is oriented.

For example, your robot might have:

- `base_link` – main chassis.
- `left_wheel_link` – left wheel.
- `right_wheel_link` – right wheel.
- `laser_link` – LiDAR mounting point, if present.

Your URDF describes how these components are connected. `robot_state_publisher` uses this information to publish the corresponding transformations.

### How the components work together

1. **URDF:** Defines the robot's physical description, including link dimensions, masses, visual and collision geometries, and how joints connect the links.

2. **`/joint_states`:** Provides the current states of movable joints, including their positions, velocities and efforts. These values can come from physical sensors and encoders, simulation, or a manually controlled joint-state publisher. In our standalone RViz setup, they are generated using `joint_state_publisher_gui`.

3. **`robot_state_publisher`:** Combines the URDF description with incoming joint states to calculate the robot's link transformations using forward kinematics. It publishes the resulting coordinate frames through `/tf` and `/tf_static`. Without the URDF, it would not know how the joints and links are connected.

4. **RViz2:** The 3D visualisation tool that uses the robot description and TF transforms to display the robot model and reflect changes in its joint positions.

5. **Nav2:** Nav2 consumes TF information to understand the spatial relationships between the robot's chassis and sensors. For example, `robot_state_publisher` publishes the transformation between `base_link` and a LiDAR frame. Nav2 and other navigation components can use this information alongside sensor data for localisation, obstacle mapping and path planning.

---

## Improvement made to `display.launch.py`

The Xacro command in `display.launch.py` was simplified by combining the command string and the path substitution.

**FROM:**

```python
Command([
    'xacro ',
    '"',
    xacro_file,
    '"'
]),
```

**TO:**

```python
robot_description = ParameterValue(
    Command([
        'xacro "',
        xacro_file,
        '"'
    ]),
    value_type=str
)
```

### What does this do?

The quotation marks ensure that the Xacro file path is handled correctly, particularly when the path contains spaces.

The `Command` substitution executes the Xacro command and obtains the generated URDF description. Wrapping it in `ParameterValue` with `value_type=str` explicitly tells ROS 2 to treat the resulting robot description as a string parameter.

This also resolves the issue encountered when processing the Xacro file through the launch system.

---

## Personal improvement: RViz2 graphics flickering

Due to graphics driver conflicts and continuous flickering in the RViz2 window, a change was made to the RViz2 `Node()` configuration in `display.launch.py`.

The following environment variable was added:

```python
Node(
    package='rviz2',
    executable='rviz2',
    name='rviz2',
    output='screen',
    additional_env={
        'QT_ENABLE_HIGHDPI_SCALING': '0'
    }
)
```

Setting `QT_ENABLE_HIGHDPI_SCALING` to `0` disables Qt high-DPI scaling for the RViz2 process. This was used as a workaround for the graphics flickering issue encountered in the system.

---

## Improvement made to `package.xml`

The original formatting was inconsistent, and the package description was still marked as `TO DO`.

The package dependencies were reorganised for better readability, and the description was updated to reflect the purpose of the package.

The `joint_state_publisher_gui` package provides the joint-state source for our standalone RViz visualisation setup. The regular `joint_state_publisher` dependency was retained.

**FROM:**

```xml
<description>TO DO </description>

<test_depend>ament_lint_auto</test_depend>
<test_depend>ament_lint_common</test_depend>

<export>
    <build_type>ament_cmake</build_type>
</export>

<exec_depend>robot_state_publisher</exec_depend>
<exec_depend>joint_state_publisher</exec_depend>
<exec_depend>joint_state_publisher_gui</exec_depend>
<exec_depend>xacro</exec_depend>
<exec_depend>rviz2</exec_depend>
```

**TO:**

```xml
<description>
    Robot description and RViz visualisation for the Library Management Robot.
</description>

<exec_depend>robot_state_publisher</exec_depend>
<exec_depend>joint_state_publisher</exec_depend>
<exec_depend>joint_state_publisher_gui</exec_depend>
<exec_depend>xacro</exec_depend>
<exec_depend>rviz2</exec_depend>

<test_depend>ament_lint_auto</test_depend>
<test_depend>ament_lint_common</test_depend>

<export>
    <build_type>ament_cmake</build_type>
</export>
```

---

## Conclusion

The robot description and visualisation infrastructure for the Library Management Robot was successfully configured using ROS 2 Lyrical.

The existing Xacro-based robot model was validated, containing a chassis, four wheel links, continuous wheel joints, visual and collision geometries, and inertial properties.

The `robot_state_publisher` node was configured to publish the robot's transformations using the robot description and incoming joint states. The `joint_state_publisher_gui` node was configured as the joint-state source for standalone visualisation and testing.

RViz2 was successfully configured to display the robot model, including its chassis and four wheels. The joint-state GUI was tested by manually changing wheel joint positions, and the corresponding changes were reflected in the visualisation.

The TF structure was generated and verified using `tf2_tools view_frames`. The resulting hierarchy confirmed that all four wheel links were correctly connected to the root frame, `base_link`.

Therefore, the robot description, joint-state publishing and TF visualisation setup has been implemented and functionally tested, providing a foundation for subsequent Gazebo simulation, differential-drive control and navigation development.

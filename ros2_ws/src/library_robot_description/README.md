What is robot_state_publisher?

robot_state_publisher is a ROS 2 node that takes your robot's description (URDF/Xacro) and publishes the spatial relationships between its links as TF transforms.

Think of it as the component that tells ROS where every part of your robot is located and how it is oriented.

For example, your robot might have:
- base_link – main chassis.
- left_wheel_link – left wheel.
- right_wheel_link – right wheel.
- laser_link – LiDAR mounting point, if present.
Your URDF describes how these components are connected.

robot_state_publisher uses that information to publish the corresponding transformations.

1. URDF: Defines the static physical blueprint—link dimensions, masses, visual meshes, and how joints are attached (including fixed offsets).
2. /joint_states: Measures the dynamic changes—live sensor/encoder readings reporting the current angles or linear positions of movable joints.
3. robot_state_publisher: It’s not just a transformed version of /joint_states; it combines both the URDF and /joint_states to run forward kinematics and broadcast the resulting 3D coordinate frames (/tf and /tf_static). Without the URDF, it wouldn't know where the joints are relative to each other.
4. RViz2: The 3D visualizer/renderer that reads those /tf frames and URDF meshes to draw the robot moving in real time.
5. Nav2: Nav2 doesn't tell you where the sensors are—robot_state_publisher (via /tf) tells Nav2 where the sensors are relative to the chassis (base_link). Nav2 consumes that transform data so it can convert raw sensor readings (like a LiDAR scan) into accurate obstacle maps, localize the robot, and plan paths around the environment.



Improvement made to display.launch.py
The current Xacro command uses manually inserted quotation mark. This is simplified by using Command Substitution directly with path substitution. 
From: Command([

            'xacro ',

            '"',

            xacro_file,

            '"'

        ]),
To: Command([
            'xacro "',
            xacro_file,
            '"'
        ]),
        value_type=str
    )

What does this do? In a terminal, the quotes acts as quotes, but in ROS 2 python files, they become literal characters stuck onto the filename and wrapping it in Parameter value prevents ROS2 from guessing what type of file it is, and makes sure the output is treated as plain text. 

PERSONAL: Due to graphics driver conflicts, and constant flickering of the rviz screen, made a few changes to the node() in display.launch.py
Node(
    package='rviz2',
    executable='rviz2',
    name='rviz2',
    output='screen',
    additional_env={
        'QT_ENABLE_HIGHDPI_SCALING': '0'
    }
)


Improvement made to package.xml
The formatting is inconsistent, and the package description is still TO DO. The GUI package is the joint-state source for our standalone RViz launch. The regular joint_state_publisher dependency is retained because the GUI package uses its functionality. 

FROM: <description>TO DO </description>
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

TO: 
<description>Robot description and RViz visualisation for the Library Management Robot.</description>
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


CONCLUSION:
The robot description and visualisation infrastructure for the Library Management Robot was successfully configured using ROS 2 Lyrical.

The existing Xacro-based robot model was validated, containing a chassis, four wheel links, continuous wheel joints, visual and collision geometries, and inertial properties.

The robot_state_publisher node was configured to publish the robot's transformations using the robot description and incoming joint states. The joint_state_publisher_gui node was configured as the joint-state source for standalone visualisation and testing.

RViz2 was successfully configured to display the robot model, including its chassis and four wheels. The joint-state GUI was tested by manually changing wheel joint positions, and the corresponding changes were reflected in the visualisation.

The TF structure was generated and verified using tf2_tools view_frames. The resulting hierarchy confirmed that all four wheel links were correctly connected to the root frame, base_link.

Therefore, the robot description, joint-state publishing and TF visualisation setup has been implemented and functionally tested, providing a foundation for subsequent Gazebo simulation, differential-drive control and navigation development.

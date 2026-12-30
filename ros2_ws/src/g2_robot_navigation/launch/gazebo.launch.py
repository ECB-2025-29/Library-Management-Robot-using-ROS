import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import ExecuteProcess, RegisterEventHandler, TimerAction
from launch.event_handlers import OnProcessExit
from launch.substitutions import Command, FindExecutable
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    nav_share = get_package_share_directory("g2_robot_navigation")
    description_share = get_package_share_directory(
        "library_robot_description"
    )

    world_file = os.path.join(nav_share, "worlds", "library_world.sdf")
    robot_xacro = os.path.join(
        description_share, "urdf", "library_robot.urdf.xacro"
    )
    controllers_file = os.path.join(
        description_share, "config", "controllers.yaml"
    )

    robot_description = ParameterValue(
    Command([
        FindExecutable(name="xacro"),
        ' "',
        robot_xacro,
        '" controllers_file:="',
        controllers_file,
        '"',
    ]),
    value_type=str,
)
    gazebo = ExecuteProcess(
        cmd=["gz", "sim", "-r", world_file],
        output="screen",
    )

    # Gazebo simulation time must be available to ROS nodes and stamped
    # velocity commands.
    clock_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock"],
        output="screen",
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        parameters=[
            {
                "robot_description": robot_description,
                "use_sim_time": True,
            }
        ],
        output="screen",
    )

    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=[
            "-name",
            "library_robot",
            "-topic",
            "/robot_description",
            "-x",
            "0.0",
            "-y",
            "0.0",
            # With wheel centres 0.10 m below base_link and 0.05 m
            # wheel radius, this places the wheel bottoms at ground level.
            "-z",
            "0.15",
        ],
        output="screen",
    )

    joint_state_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "60",
        ],
        output="screen",
    )

    diff_drive_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "diff_drive_controller",
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "60",
            "--param-file",
            controllers_file,
        ],
        output="screen",
    )

    load_joint_state_broadcaster = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_robot,
            on_exit=[joint_state_spawner],
        )
    )

    load_diff_drive_controller = RegisterEventHandler(
        OnProcessExit(
            target_action=joint_state_spawner,
            on_exit=[diff_drive_spawner],
        )
    )

    return LaunchDescription(
        [
            gazebo,
            clock_bridge,
            robot_state_publisher,
            TimerAction(period=5.0, actions=[spawn_robot]),
            load_joint_state_broadcaster,
            load_diff_drive_controller,
        ]
    )

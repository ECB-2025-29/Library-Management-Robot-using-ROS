


import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import (
    ExecuteProcess,
    TimerAction,
    RegisterEventHandler,
)
from launch.event_handlers import OnProcessExit
from launch_ros.actions import Node
from launch.substitutions import Command


def generate_launch_description():

    # Package directories
    nav_share = get_package_share_directory(
        'g2_robot_navigation'
    )

    description_share = get_package_share_directory(
        'library_robot_description'
    )

    # Existing Gazebo world
    world_file = os.path.join(
        nav_share,
        'worlds',
        'library_world.sdf'
    )

    # Robot description
    robot_xacro = os.path.join(
        description_share,
        'urdf',
        'library_robot.urdf.xacro'
    )

    # Controller configuration
    controllers_file = os.path.join(
        description_share,
        'config',
        'controllers.yaml'
    )

    robot_description = Command([
    'xacro ',
    '"',
    robot_xacro,
    '"'
    ])

    # Start Gazebo
    gazebo = ExecuteProcess(
        cmd=[
            'gz',
            'sim',
            '-r',
            world_file
        ],
        output='screen'
    )

    # Publish robot description and TF
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            {
                'robot_description': robot_description
            }
        ]
    )

    # Spawn robot into Gazebo
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'library_robot',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.2'
        ],
        output='screen'
    )

    # Load Joint State Broadcaster
    joint_state_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'joint_state_broadcaster',
            '--controller-manager',
            '/controller_manager',
            '--param-file',
            controllers_file
        ],
        output='screen'
    )

    # Load Differential Drive Controller
    diff_drive_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'diff_drive_controller',
            '--controller-manager',
            '/controller_manager',
            '--param-file',
            controllers_file
        ],
        output='screen'
    )

    
    # Start keyboard teleoperation in a separate terminal
    workspace_dir = os.path.abspath(
    os.path.join(nav_share, '..', '..', '..', '..')
    )

    
    # Start keyboard teleoperation in a separate xterm
    workspace_dir = os.path.abspath(
        os.path.join(nav_share, '..', '..', '..', '..')
    )

    teleop_keyboard = ExecuteProcess(
        cmd=[
            'xterm',
            '-e',
            'bash',
            '-lc',
            'source /opt/ros/lyrical/setup.bash && '
            'source install/setup.bash && '
            'ros2 run teleop_twist_keyboard teleop_twist_keyboard '
            '--ros-args '
            '-p stamped:=true '
            '-p frame_id:=base_link '
            '-r cmd_vel:=/diff_drive_controller/cmd_vel; '
            'echo "Teleoperation exited. Press Enter to close."; '
            'read'
        ],
        cwd=workspace_dir,
        output='screen'
    )



    # Load controllers only after robot spawning completes
    load_joint_state = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_robot,
            on_exit=[joint_state_spawner]
        )
    )

    # Load differential drive after joint state broadcaster
    load_diff_drive = RegisterEventHandler(
        OnProcessExit(
            target_action=joint_state_spawner,
            on_exit=[diff_drive_spawner]
        )
    )

        # Start teleoperation after controller spawner exits
    start_teleop = RegisterEventHandler(
        OnProcessExit(
            target_action=diff_drive_spawner,
            on_exit=[teleop_keyboard]
        )
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,

        # Allow Gazebo to initialize before spawning
        TimerAction(
            period=5.0,
            actions=[spawn_robot]
        ),

        load_joint_state,
        load_diff_drive,
        start_teleop
    ])


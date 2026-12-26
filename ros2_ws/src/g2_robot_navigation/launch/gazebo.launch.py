

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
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

    # Gazebo world
    world_file = os.path.join(
        nav_share,
        'worlds',
        'library_world.sdf'
    )

    # Robot Xacro file
    robot_xacro = os.path.join(
        description_share,
        'urdf',
        'library_robot.urdf.xacro'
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

    return LaunchDescription([
        gazebo,
        robot_state_publisher,

        # Allow Gazebo server to initialize
        TimerAction(
            period=5.0,
            actions=[spawn_robot]
        )
    ])

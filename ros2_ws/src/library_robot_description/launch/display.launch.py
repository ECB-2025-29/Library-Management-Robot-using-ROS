import os
from launch.actions import SetEnvironmentVariable
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    xacro_file = PathJoinSubstitution([
        FindPackageShare('library_robot_description'),
        'urdf',
        'library_robot.urdf.xacro'
    ])

    robot_description = ParameterValue(
        Command([
            'xacro "',
            xacro_file,
            '"'
        ]),
        value_type=str
    )

    return LaunchDescription([

        SetEnvironmentVariable(
    name='QT_ENABLE_HIGHDPI_SCALING',
    value='0'
),

        # Publishes robot link transformations
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description
            }]
        ),

        # Publishes movable joint states
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            output='screen',
            parameters=[{
                'robot_description': robot_description
            }]
        ),

        # Opens RViz2
        Node(
    package='rviz2',
    executable='rviz2',
    name='rviz2',
    output='screen',
    additional_env={
        'QT_ENABLE_HIGHDPI_SCALING': '0'
    }
)
    ])
"""Lab 3: start the unicycle simulator and the figure-eight command generator.

Usage:
  ros2 launch unicycle_sim figure_eight.launch.py
  ros2 launch unicycle_sim figure_eight.launch.py a:=2.0 T:=20.0
"""
import math

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    a = LaunchConfiguration('a')
    T = LaunchConfiguration('T')

    return LaunchDescription([
        DeclareLaunchArgument('a', default_value='1.0',
                              description='Figure-eight amplitude [m]'),
        DeclareLaunchArgument('T', default_value='10.0',
                              description='Time for one lap [s]'),

        Node(
            package='unicycle_sim',
            executable='unicycle_simulator',
            name='unicycle_simulator',
            output='screen',
            parameters=[{
                'initial_x': 0.0,
                'initial_y': 0.0,
                # The trajectory starts heading along (x_dot, y_dot) = (a*w0, a*w0), i.e. 45 deg.
                'initial_theta': math.pi / 4,
                'odom_frequency': 50.0,
                'clock_frequency': 100.0,
            }],
        ),

        Node(
            package='unicycle_sim',
            executable='cmd_generator',
            name='command_generator',
            output='screen',
            parameters=[{
                # Launch arguments arrive as strings. Without value_type, "a:=2" would become
                # an int, and declaring a double parameter with an int value fails at startup.
                'a_coeff': ParameterValue(a, value_type=float),
                'T_period': ParameterValue(T, value_type=float),
            }],
        ),
    ])

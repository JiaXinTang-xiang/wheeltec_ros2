#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction, LogInfo
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.conditions import IfCondition

def generate_launch_description():
    # Launch configuration variables
    use_rviz = LaunchConfiguration('use_rviz', default='true')
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')

    # Robot description for TF tree
    robot_description = '''<?xml version="1.0"?>
<robot name="lsn10_robot">
  <link name="base_link">
    <visual>
      <geometry>
        <box size="0.5 0.5 0.2"/>
      </geometry>
    </visual>
  </link>
  <link name="laser"/>
  <joint name="laser_joint" type="fixed">
    <parent link="base_link"/>
    <child link="laser"/>
    <origin xyz="0.0 0.0 0.1" rpy="0.0 0.0 0.0"/>
  </joint>
</robot>'''

    # LSN10 Driver Node - using YAML config
    lslidar_driver_node = Node(
        package='lslidar_driver',
        executable='lslidar_driver_node',
        name='lslidar_driver_node',
        parameters=[os.path.join(
            get_package_share_directory('lslidar_driver'),
            'params/lidar_uart_ros2/lsn10.yaml'
        )],
        output='screen'
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': use_sim_time,
        }],
        output='screen'
    )

    # Cartographer Node with LSN10 config
    cartographer_node = Node(
        package='cartographer_ros',
        executable='cartographer_node',
        name='cartographer_node',
        arguments=[
            '-configuration_directory', '/tmp',
            '-configuration_basename', 'lsn10_complete.lua'
        ],
        parameters=[{
            'use_sim_time': use_sim_time,
            'tracking_frame': 'laser',
            'published_frame': 'base_link',
            'num_laser_scans': 1,
            'num_multi_echo_laser_scans': 0,
            'imu_sampling_ratio': 0,
        }],
        remappings=[
            ('scan', 'scan')
        ],
        output='screen'
    )

    # Occupancy Grid Node
    cartographer_occupancy_grid_node = Node(
        package='cartographer_ros',
        executable='cartographer_occupancy_grid_node',
        name='cartographer_occupancy_grid_node',
        parameters=[{
            'use_sim_time': use_sim_time,
            'resolution': 0.05,
            'publish_period_sec': 1.0,
        }],
        output='screen'
    )

    # RViz Node - simple startup
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz',
        parameters=[{
            'use_sim_time': use_sim_time,
        }],
        condition=IfCondition(use_rviz),
        output='screen'
    )

    return LaunchDescription([
        # Launch arguments
        DeclareLaunchArgument(
            'use_rviz',
            default_value='true',
            description='启动RViz可视化'
        ),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='使用仿真时间'
        ),

        # Log startup sequence
        LogInfo(msg='启动LSN10雷达驱动...'),
        lslidar_driver_node,

        TimerAction(
            period=3.0,
            actions=[
                LogInfo(msg='启动机器人状态发布器...'),
                robot_state_publisher
            ]
        ),

        TimerAction(
            period=6.0,
            actions=[
                LogInfo(msg='启动Cartographer建图节点...'),
                cartographer_node
            ]
        ),

        TimerAction(
            period=9.0,
            actions=[
                LogInfo(msg='启动地图网格节点...'),
                cartographer_occupancy_grid_node
            ]
        ),

        TimerAction(
            period=12.0,
            actions=[
                LogInfo(msg='启动RViz可视化...'),
                rviz_node
            ]
        ),
    ])

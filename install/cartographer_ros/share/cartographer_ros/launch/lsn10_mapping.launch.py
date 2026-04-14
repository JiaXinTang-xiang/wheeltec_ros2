"""
  LSN10激光雷达使用Cartographer进行2D建图的启动文件
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node, SetRemap
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource
import os

def generate_launch_description():

    ## ***** Launch arguments *****
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value = 'False',
        description = 'Use simulation time'
    )

    ## ***** File paths ******
    pkg_share = FindPackageShare('cartographer_ros').find('cartographer_ros')

    # 创建简单的机器人描述
    robot_desc = """
    <?xml version="1.0"?>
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
    </robot>
    """

    ## ***** Nodes *****
    # 启动LSN10激光雷达驱动
    lsn10_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            FindPackageShare('lslidar_driver').find('lslidar_driver'),
            '/launch/lsn10_launch.py'
        ])
    )

    robot_state_publisher_node = Node(
        package = 'robot_state_publisher',
        executable = 'robot_state_publisher',
        parameters = [
            {'robot_description': robot_desc},
            {'use_sim_time': LaunchConfiguration('use_sim_time')}
        ],
        output = 'screen'
    )

    cartographer_node = Node(
        package = 'cartographer_ros',
        executable = 'cartographer_node',
        parameters = [{'use_sim_time': LaunchConfiguration('use_sim_time')}],
        arguments = [
            '-configuration_directory', FindPackageShare('cartographer_ros').find('cartographer_ros') + '/configuration_files',
            '-configuration_basename', 'lsn10_2d.lua'
        ],
        remappings = [
            ('scan', 'scan')  # 确保scan话题正确映射
        ],
        output = 'screen'
    )

    cartographer_occupancy_grid_node = Node(
        package = 'cartographer_ros',
        executable = 'cartographer_occupancy_grid_node',
        parameters = [
            {'use_sim_time': LaunchConfiguration('use_sim_time')},
            {'resolution': 0.05}
        ],
    )

    # RViz可视化
    rviz_node = Node(
        package = 'rviz2',
        executable = 'rviz2',
        arguments = ['-d', FindPackageShare('cartographer_ros').find('cartographer_ros') + '/configuration_files/demo_2d.rviz'],
        parameters = [{'use_sim_time': LaunchConfiguration('use_sim_time')}],
        output = 'screen'
    )

    return LaunchDescription([
        use_sim_time_arg,
        # 启动LSN10雷达
        lsn10_launch,
        # Cartographer节点
        robot_state_publisher_node,
        cartographer_node,
        cartographer_occupancy_grid_node,
        # RViz可视化
        rviz_node
    ])
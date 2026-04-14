"""
LSN10激光雷达使用Cartographer和PointCloud2进行2D建图的启动文件
"""

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():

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
            {'use_sim_time': False}
        ],
        output = 'screen'
    )

    # 使用自定义的LSN10配置文件
    cartographer_node = Node(
        package = 'cartographer_ros',
        executable = 'cartographer_node',
        parameters = [{'use_sim_time': False}],
        arguments = [
            '-configuration_directory', '/home/jiaxintang/wheeltec_ros2/src/cartographer_ros/cartographer_ros/configuration_files',
            '-configuration_basename', 'lsn10_3d.lua'
        ],
        remappings = [
            ('points2', 'lslidar_point_cloud')  # 重映射到点云话题
        ],
        output = 'screen'
    )

    cartographer_occupancy_grid_node = Node(
        package = 'cartographer_ros',
        executable = 'cartographer_occupancy_grid_node',
        parameters = [
            {'use_sim_time': False},
            {'resolution': 0.05}
        ],
    )

    # RViz可视化
    rviz_node = Node(
        package = 'rviz2',
        executable = 'rviz2',
        arguments = ['-d', '/opt/ros/humble/share/cartographer_ros/configuration_files/demo_2d.rviz'],
        parameters = [{'use_sim_time': False}],
        output = 'screen'
    )

    return LaunchDescription([
        # 启动LSN10雷达
        lsn10_launch,
        # Cartographer节点
        robot_state_publisher_node,
        cartographer_node,
        cartographer_occupancy_grid_node,
        # RViz可视化
        rviz_node
    ])
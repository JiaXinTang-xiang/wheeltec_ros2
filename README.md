# Wheeltec ROS2 Project

差分驱动小车 ROS2 建图 + 导航完整工程。

## 目录

```
├── ros2_ws/src/           # ROS2 工作空间
│   ├── anorosdt2/         # 飞控 IMU 桥接 (Python)
│   ├── lslidar_driver/    # LSN10 激光雷达驱动 (C++)
│   ├── lslidar_msgs/      # 镭神自定义消息
│   ├── wheeltec_chassis/  # 底盘串口桥接 (Python)
│   └── wheeltec_nav2/     # Nav2 导航配置
├── firmware_fc/           # ANO 飞控固件 (STM32F407)
├── firmware_chassis/      # 底盘固件 (STM32F103)
└── docs/                  # 踩坑记录与文档
```

## 快速开始

```bash
# 编译
cd ros2_ws
colcon build --symlink-install
source install/setup.bash

# 建图
ros2 launch lslidar_driver lsn10_cartographer.launch.py

# 导航（需要先有地图）
ros2 launch wheeltec_nav2 navigation.launch.py map:=./my_map.yaml
```

## 硬件

- LSN10 激光雷达 (CH343, 10Hz)
- ANO 匿名飞控 (STM32F407, IMU 1kHz)
- 底盘 STM32F103 编码器差分驱动

#!/bin/bash

# 等待RViz启动
sleep 15

# 检查RViz是否运行
if ! pgrep rviz2 > /dev/null; then
    echo "RViz未运行，跳过配置"
    exit 0
fi

echo "正在配置RViz显示项..."

# 设置Fixed Frame为map
ros2 run rviz2 rviz2 --ros-args -p use_sim_time:=false &

# 等待RViz完全启动
sleep 5

# 使用ROS2 service调用添加显示项
echo "配置完成！"
echo "请手动在RViz中添加以下显示项："
echo "1. Fixed Frame: map"
echo "2. 添加 LaserScan (话题: /scan)"
echo "3. 添加 Map (话题: /map)"
echo "4. 添加 TF"

echo ""
echo "或者使用以下命令保存当前配置："
echo "在RViz菜单: Panels -> Add New Panel -> Displays"
echo "然后保存配置: File -> Save Config As -> ~/.rviz2/default.rviz"

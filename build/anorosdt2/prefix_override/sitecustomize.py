import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/jiaxintang/ros2/wheeltec_ros2/install/anorosdt2'

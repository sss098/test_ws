from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    run_arm_control = LaunchConfiguration('run_arm_control')
    use_inspire_bridge = LaunchConfiguration('use_inspire_bridge')
    udp_ip = LaunchConfiguration('udp_ip')
    udp_port = LaunchConfiguration('udp_port')
    left_hand_port = LaunchConfiguration('left_hand_port')
    right_hand_port = LaunchConfiguration('right_hand_port')

    return LaunchDescription([
        DeclareLaunchArgument(
            'run_arm_control',
            default_value='true',
            description='是否启动机械臂遥操作节点'
        ),
        DeclareLaunchArgument(
            'use_inspire_bridge',
            default_value='true',
            description='是否使用 inspire 桥接节点（统一使用 inspire 协议控制手部）'
        ),
        DeclareLaunchArgument(
            'udp_ip',
            default_value='192.168.101.58',
            description='动捕/UDP 数据源 IP（覆盖 base_config.yml）'
        ),
        DeclareLaunchArgument(
            'udp_port',
            default_value='7000',
            description='动捕/UDP 数据源端口（覆盖 base_config.yml）'
        ),
        DeclareLaunchArgument(
            'left_hand_port',
            default_value='/dev/ttyUSB0',
            description='左手串口设备'
        ),
        DeclareLaunchArgument(
            'right_hand_port',
            default_value='/dev/ttyUSB1',
            description='右手串口设备'
        ),
        # 动捕重定向节点
        Node(
            package='linkhand_retarget',
            executable='handretarget_node',
            name='handretarget_node',
            output='screen',
            emulate_tty=True,
            parameters=[{'udp_ip': udp_ip, 'udp_port': udp_port}],
        ),
        # 桥接节点：将 linkhand 的 JointState 转换为 inspire 的 UInt16x6
        Node(
            condition=IfCondition(use_inspire_bridge),
            package='inspire_bridge',
            executable='hand_bridge_node',
            name='hand_bridge_node',
            output='screen',
            emulate_tty=True,
        ),
        # Inspire 左手节点
        Node(
            condition=IfCondition(use_inspire_bridge),
            package='inspire',
            executable='hand',
            name='left_hand',
            namespace='/inspire/left_hand',
            output='screen',
            emulate_tty=True,
            parameters=[{'port': left_hand_port}],
        ),
        # Inspire 右手节点
        Node(
            condition=IfCondition(use_inspire_bridge),
            package='inspire',
            executable='hand',
            name='right_hand',
            namespace='/inspire/right_hand',
            output='screen',
            emulate_tty=True,
            parameters=[{'port': right_hand_port}],
        ),
        # 旧版 485 协议手部控制（已废弃，保留用于兼容）
        # 当 use_inspire_bridge=false 时启用
        Node(
            condition=UnlessCondition(use_inspire_bridge),
            package='linkhand_teleop',
            executable='hand_control_node',
            name='hand_control_node',
            output='screen',
            emulate_tty=True,
        ),
        # 机械臂遥操作节点
        Node(
            condition=IfCondition(run_arm_control),
            package='linkhand_teleop',
            executable='arm_control_node',
            name='arm_control_node',
            output='screen',
            emulate_tty=True,
        ),
    ])

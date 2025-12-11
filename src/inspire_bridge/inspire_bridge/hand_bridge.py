#!/usr/bin/env python3
"""
桥接节点：将 linkhand_retarget 发布的 JointState 转换为 inspire 节点的 UInt16x6 消息

功能：
- 订阅 /cb_left_hand_control_cmd 和 /cb_right_hand_control_cmd (sensor_msgs/JointState)
- 转换为 inspire_interfaces/UInt16x6
- 发布到 /inspire/left_hand/set_angle 和 /inspire/right_hand/set_angle
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from inspire_interfaces.msg import UInt16x6


class HandBridgeNode(Node):
    def __init__(self):
        super().__init__('inspire_hand_bridge')
        
        # 声明参数
        self.declare_parameter('left_hand_namespace', '/inspire/left_hand')
        self.declare_parameter('right_hand_namespace', '/inspire/right_hand')
        self.declare_parameter('enable_left', True)
        self.declare_parameter('enable_right', True)
        
        left_ns = self.get_parameter('left_hand_namespace').get_parameter_value().string_value
        right_ns = self.get_parameter('right_hand_namespace').get_parameter_value().string_value
        enable_left = self.get_parameter('enable_left').get_parameter_value().bool_value
        enable_right = self.get_parameter('enable_right').get_parameter_value().bool_value
        
        # 发布器
        if enable_left:
            self.left_pub = self.create_publisher(
                UInt16x6,
                f'{left_ns}/set_angle',
                10
            )
            self.get_logger().info(f'Left hand bridge: /cb_left_hand_control_cmd -> {left_ns}/set_angle')
        
        if enable_right:
            self.right_pub = self.create_publisher(
                UInt16x6,
                f'{right_ns}/set_angle',
                10
            )
            self.get_logger().info(f'Right hand bridge: /cb_right_hand_control_cmd -> {right_ns}/set_angle')
        
        # 订阅器
        if enable_left:
            self.left_sub = self.create_subscription(
                JointState,
                '/cb_left_hand_control_cmd',
                self.left_callback,
                10
            )
        
        if enable_right:
            self.right_sub = self.create_subscription(
                JointState,
                '/cb_right_hand_control_cmd',
                self.right_callback,
                10
            )
        
        self.get_logger().info('Inspire hand bridge node started')
    
    def convert_joint_state_to_uint16x6(self, msg: JointState) -> UInt16x6:
        """
        将 JointState 转换为 UInt16x6
        
        参数映射：
        - JointState.position 是 0-255 范围（来自 linkhand_retarget）
        - UInt16x6.data 需要 0-1000 范围（inspire 协议）
        """
        result = UInt16x6()

        if len(msg.position) >= 6:
            # 将 0-255 映射到 0-1000（固定长度数组不能 append，直接整体赋值）
            mapped = []
            for i in reversed(range(6)):
                val = float(msg.position[i])
                val = max(0.0, min(255.0, val))
                mapped_val = int((val / 255.0) * 1000.0)
                mapped.append(max(0, min(1000, mapped_val)))
            mapped[5] = 0
            mapped[4] = mapped[4]*3
            mapped[0] = mapped[2]
            mapped[1] = mapped[2]
            mapped[3] = mapped[2]
            # max_val = max(mapped[0], mapped[1], mapped[2], mapped[3])

            # # 将最大值赋给所有四个指头
            # mapped[0] = max_val
            # mapped[1] = max_val
            # mapped[2] = max_val
            # mapped[3] = max_val

            result.data = mapped
        else:
            self.get_logger().warn(f'Insufficient joint data: {len(msg.position)}/6, padding with zeros')
            result.data = [0] * 6

        return result
    
    def left_callback(self, msg: JointState):
        """处理左手控制命令"""
        try:
            converted = self.convert_joint_state_to_uint16x6(msg)
            self.left_pub.publish(converted)
            self.get_logger().debug(f'Left hand: {converted.data}')
        except Exception as e:
            self.get_logger().error(f'Error in left callback: {e}')
    
    def right_callback(self, msg: JointState):
        """处理右手控制命令"""
        try:
            converted = self.convert_joint_state_to_uint16x6(msg)
            self.right_pub.publish(converted)
            self.get_logger().debug(f'Right hand: {converted.data}')
        except Exception as e:
            self.get_logger().error(f'Error in right callback: {e}')


def main(args=None):
    rclpy.init(args=args)
    node = HandBridgeNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Bridge node interrupted')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
